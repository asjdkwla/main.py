"""Knowledge base management API — wires bm25 add_document and vector_store delete_by_source."""
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from app.core.dependencies import get_db
from app.schemas.common import HealthResponse

router = APIRouter(prefix="/admin", tags=["knowledge"])


class KnowledgeDocResponse(BaseModel):
    id: str
    title: str
    source_file: str
    chunk_count: int
    created_at: str | None = None


class KnowledgeListResponse(BaseModel):
    documents: list[KnowledgeDocResponse]
    total: int


class KnowledgeGapResponse(BaseModel):
    id: str
    query: str
    category: str
    frequency: int
    status: str


class KnowledgeGapListResponse(BaseModel):
    gaps: list[KnowledgeGapResponse]


@router.get("/knowledge/list", response_model=KnowledgeListResponse)
async def list_documents(db: AsyncSession = Depends(get_db)):
    from sqlalchemy import select
    from app.models.knowledge_doc import KnowledgeDoc

    result = await db.execute(select(KnowledgeDoc).order_by(KnowledgeDoc.created_at.desc()))
    docs = result.scalars().all()
    return {
        "documents": [
            KnowledgeDocResponse(id=d.id, title=d.title or d.source_file, source_file=d.source_file or "",
                                 chunk_count=d.chunk_index or 0,
                                 created_at=d.created_at.isoformat() if d.created_at else None)
            for d in docs
        ],
        "total": len(docs),
    }


@router.post("/knowledge/upload")
async def upload_document(file: UploadFile = File(...), db: AsyncSession = Depends(get_db)):
    """Upload a knowledge document and incrementally index it into BM25 + ChromaDB."""
    import uuid
    from pathlib import Path
    from app.models.knowledge_doc import KnowledgeDoc
    from app.rag.loader import load_and_split
    from app.rag.vector_store import get_vector_store, add_documents
    from app.rag.bm25_index import BM25Index

    # Save file to disk
    upload_dir = Path("data/knowledge")
    upload_dir.mkdir(parents=True, exist_ok=True)
    file_path = upload_dir / file.filename
    content = await file.read()
    file_path.write_bytes(content)

    # Split into chunks
    docs = load_and_split(str(file_path))
    if not docs:
        raise HTTPException(status_code=400, detail="文档解析失败，无法生成有效内容块")

    # Add to vector store (ChromaDB)
    add_documents(docs)

    # Incrementally add to BM25 index (was dead code, now wired)
    bm25 = BM25Index()  # __init__ already calls _load()
    for doc in docs:
        bm25.add_document({"id": str(uuid.uuid4()), "content": doc.page_content})

    # Record in MySQL
    doc_record = KnowledgeDoc(
        id=str(uuid.uuid4()),
        title=file.filename,
        source_file=file.filename,
        chunk_index=len(docs),
    )
    db.add(doc_record)
    await db.commit()

    return {"id": doc_record.id, "title": file.filename, "chunk_count": len(docs)}


@router.delete("/knowledge/{doc_id}")
async def delete_document(doc_id: str, db: AsyncSession = Depends(get_db)):
    """Delete a knowledge document from vector store, BM25 index, and MySQL."""
    from sqlalchemy import select
    from app.models.knowledge_doc import KnowledgeDoc
    from app.rag.vector_store import get_vector_store, delete_by_source

    result = await db.execute(select(KnowledgeDoc).where(KnowledgeDoc.id == doc_id))
    doc = result.scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=404, detail="文档不存在")

    # Remove from ChromaDB vector store (was dead code, now wired)
    if doc.source_file:
        delete_by_source(doc.source_file)

    # Rebuild BM25 index without this document
    from pathlib import Path
    from app.rag.bm25_index import BM25Index
    from app.rag.loader import load_and_split
    bm25 = BM25Index()  # __init__ already calls _load()
    # Rebuild from all remaining source files
    remaining = []
    for source in Path("data/knowledge").glob("*.md"):
        if source.name != doc.source_file:
            for chunk in load_and_split(str(source)):
                remaining.append({"id": chunk.metadata.get("chunk_id", str(hash(chunk.page_content))),
                                  "content": chunk.page_content})
    bm25.build(remaining)  # build() calls _save() internally

    # Remove from MySQL
    await db.delete(doc)
    await db.commit()

    return {"message": "文档已删除", "id": doc_id}


@router.get("/knowledge/gaps", response_model=KnowledgeGapListResponse)
async def list_knowledge_gaps(db: AsyncSession = Depends(get_db)):
    from sqlalchemy import text
    result = await db.execute(text("SELECT id, query, category, frequency, status FROM knowledge_gaps ORDER BY frequency DESC"))
    rows = result.fetchall()
    return {
        "gaps": [
            KnowledgeGapResponse(id=r[0], query=r[1], category=r[2] or "general", frequency=r[3], status=r[4] or "open")
            for r in rows
        ]
    }


@router.post("/knowledge/reindex")
async def reindex_knowledge(db: AsyncSession = Depends(get_db)):
    """Full reindex of all knowledge documents into BM25 + ChromaDB. Also syncs MySQL records."""
    import uuid
    from pathlib import Path
    from sqlalchemy import select
    from app.rag.loader import load_and_split
    from app.rag.vector_store import get_vector_store
    from app.rag.vector_store import add_documents as vs_add
    from app.rag.bm25_index import BM25Index
    from app.models.knowledge_doc import KnowledgeDoc

    all_docs = []
    files_processed = {}
    for md_file in Path("data/knowledge").glob("*.md"):
        chunks = load_and_split(str(md_file))
        all_docs.extend(chunks)
        files_processed[md_file.name] = len(chunks)

    # Rebuild vector store
    vs_add(all_docs)

    # Rebuild BM25
    bm25 = BM25Index()
    bm25.build([{"id": d.metadata.get("chunk_id", str(hash(d.page_content))),
                  "content": d.page_content} for d in all_docs])

    # Sync MySQL KnowledgeDoc records
    for filename, chunk_count in files_processed.items():
        result = await db.execute(select(KnowledgeDoc).where(KnowledgeDoc.source_file == filename))
        existing = result.scalar_one_or_none()
        if existing:
            existing.chunk_index = chunk_count
        else:
            doc_record = KnowledgeDoc(
                id=str(uuid.uuid4()), title=filename,
                source_file=filename, chunk_index=chunk_count,
            )
            db.add(doc_record)
    await db.commit()

    return {"message": f"已重建索引", "document_count": len(all_docs)}

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.rag.loader import load_and_split
from app.rag.vector_store import add_documents
from app.rag.bm25_index import BM25Index

DATA_DIR = Path(__file__).parent.parent / "data" / "knowledge"


def ingest():
    if not DATA_DIR.exists():
        print(f"Data directory not found: {DATA_DIR}")
        return

    all_docs = []
    for file_path in DATA_DIR.glob("*"):
        if file_path.suffix.lower() in (".md", ".txt"):
            print(f"Loading: {file_path}")
            docs = load_and_split(str(file_path))
            all_docs.extend(docs)

    if not all_docs:
        print("No documents found to ingest.")
        return

    # Ingest to ChromaDB
    print(f"Ingesting {len(all_docs)} chunks to ChromaDB...")
    add_documents(all_docs)

    # Build BM25 index
    print("Building BM25 index...")
    bm25_docs = [
        {
            "id": doc.metadata.get("chunk_id", str(i)),
            "content": doc.page_content,
            "metadata": doc.metadata,
        }
        for i, doc in enumerate(all_docs)
    ]
    index = BM25Index()
    index.build(bm25_docs)
    print(f"Ingestion complete. {len(all_docs)} chunks indexed.")


if __name__ == "__main__":
    ingest()

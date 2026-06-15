import hashlib
import re
from pathlib import Path
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document


def _load_markdown(file_path: Path) -> list[Document]:
    """Load a markdown file using TextLoader (works without 'unstructured' package)."""
    loader = TextLoader(str(file_path), encoding="utf-8")
    return loader.load()


def load_and_split(file_path: str, chunk_size: int = 250, chunk_overlap: int = 40) -> list[Document]:
    path = Path(file_path)
    suffix = path.suffix.lower()

    if suffix in (".md", ".txt"):
        raw_docs = _load_markdown(path)
    else:
        raise ValueError(f"Unsupported file type: {suffix}")

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n### Q:", "\n## ", "\n# ", "\n\n", "\n", "。", "！", "？", "；", ".", "!", "?", ";", " "],
    )
    docs = splitter.split_documents(raw_docs)

    for i, doc in enumerate(docs):
        doc.metadata["source"] = str(path)
        doc.metadata["chunk_index"] = i
        doc.metadata["chunk_id"] = hashlib.sha256(
            f"{doc.metadata['source']}_{i}".encode()
        ).hexdigest()[:16]

    return docs

from langchain_core.embeddings import Embeddings
from app.llm.bailian import get_embeddings


def get_embedding_model() -> Embeddings:
    return get_embeddings()

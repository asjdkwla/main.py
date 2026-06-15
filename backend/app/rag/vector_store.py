from langchain_community.vectorstores import Chroma
from app.core.dependencies import get_chroma_client
from app.rag.embedding import get_embedding_model


COLLECTION_NAME = "cs_knowledge"


def get_vector_store() -> Chroma:
    client = get_chroma_client()
    embeddings = get_embedding_model()
    return Chroma(
        client=client,
        collection_name=COLLECTION_NAME,
        embedding_function=embeddings,
    )


def add_documents(docs: list) -> None:
    store = get_vector_store()
    store.add_documents(docs)


def similarity_search(query: str, k: int = 20) -> list[tuple]:
    store = get_vector_store()
    return store.similarity_search_with_relevance_scores(query, k=k)


def delete_by_source(source_file: str) -> None:
    store = get_vector_store()
    collection = store._collection
    results = collection.get(where={"source": source_file})
    if results["ids"]:
        collection.delete(ids=results["ids"])

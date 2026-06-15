from app.core.dependencies import get_chroma_client
from app.rag.embedding import get_embedding_model


USER_COLLECTION = "user_profiles"


class LongTermMemory:
    def __init__(self):
        self.client = get_chroma_client()
        self.collection = self.client.get_or_create_collection(name=USER_COLLECTION)
        self.embeddings = get_embedding_model()

    def upsert_user_profile(self, user_id: str, summary: str, metadata: dict | None = None) -> None:
        embedding = self.embeddings.embed_query(summary)
        self.collection.upsert(
            ids=[user_id],
            embeddings=[embedding],
            documents=[summary],
            metadatas=[metadata or {}],
        )

    def get_user_context(self, user_id: str) -> str | None:
        results = self.collection.get(ids=[user_id])
        if results["documents"]:
            return results["documents"][0]
        return None

    def query_similar_users(self, query: str, k: int = 5) -> list[dict]:
        embedding = self.embeddings.embed_query(query)
        results = self.collection.query(query_embeddings=[embedding], n_results=k)
        return [
            {"id": results["ids"][0][i], "content": results["documents"][0][i]}
            for i in range(len(results["ids"][0]))
        ]

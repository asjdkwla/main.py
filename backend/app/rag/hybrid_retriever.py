from langchain_core.documents import Document
from langchain_core.retrievers import BaseRetriever
from app.rag.vector_store import similarity_search
from app.rag.bm25_index import BM25Index
from app.core.config import settings


class HybridRetriever(BaseRetriever):
    bm25_index: BM25Index | None = None
    top_k: int = 5
    rrf_k: int = 60

    class Config:
        arbitrary_types_allowed = True

    def _get_relevant_documents(self, query: str) -> list[Document]:
        if self.bm25_index is None:
            self.bm25_index = BM25Index()

        # 1. Vector search
        vector_results = similarity_search(query, k=20)  # list of (Document, score)

        # 2. BM25 search
        bm25_results = self.bm25_index.search(query, k=20)  # list of (doc_id, score)

        # 3. RRF Fusion
        fused = self._rrf_fuse(vector_results, bm25_results)

        # 4. Return top_k
        return [doc for doc, _ in fused[: self.top_k]]

    def _rrf_fuse(
        self,
        vector_results: list[tuple[Document, float]],
        bm25_results: list[tuple[str, float]],
    ) -> list[tuple[Document, float]]:
        scores: dict[str, float] = {}
        doc_map: dict[str, Document] = {}

        # Build doc map from vector results
        for rank, (doc, vec_score) in enumerate(vector_results):
            if doc.page_content not in doc_map:
                doc_map[doc.page_content] = doc
            key = doc.page_content
            scores[key] = scores.get(key, 0) + 1.0 / (self.rrf_k + rank + 1)

        # Add BM25 scores
        for rank, (bm25_id, _bm25_score) in enumerate(bm25_results):
            # Match BM25 doc by id to vector doc if possible
            # BM25 may have different IDs; use content as key
            found = False
            for doc, _ in vector_results:
                if doc.metadata.get("chunk_id") == bm25_id:
                    scores[doc.page_content] = scores.get(doc.page_content, 0) + 1.0 / (self.rrf_k + rank + 1)
                    found = True
                    break
            if not found:
                # Use bm25_id directly as key
                scores[bm25_id] = scores.get(bm25_id, 0) + 1.0 / (self.rrf_k + rank + 1)

        # Sort and return
        ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        result: list[tuple[Document, float]] = []
        for key, score in ranked:
            if key in doc_map:
                result.append((doc_map[key], score))

        return result

    def get_top_similarity(self, query: str) -> float:
        """Returns max similarity, used for knowledge gap detection."""
        docs = self._get_relevant_documents(query)
        if not docs:
            return 0.0
        # Vector similarity is embedded in the Document; approximate via the search
        vector_results = similarity_search(query, k=1)
        if vector_results:
            return vector_results[0][1]
        return 0.0

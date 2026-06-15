"""RAG service unit tests — embedding, vector search, BM25, hybrid retrieval."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import pytest
from app.rag.embedding import get_embedding_model
from app.rag.vector_store import similarity_search, get_vector_store
from app.rag.bm25_index import BM25Index
from app.rag.hybrid_retriever import HybridRetriever
from app.rag.loader import load_and_split


class TestEmbedding:
    def test_embed_query_returns_vector(self):
        emb = get_embedding_model()
        vec = emb.embed_query("如何申请发票")
        assert isinstance(vec, list)
        assert len(vec) == 1024
        assert all(isinstance(v, float) for v in vec)

    def test_embed_documents_batch(self):
        emb = get_embedding_model()
        texts = ["测试文本1", "测试文本2", "测试文本3"]
        vecs = emb.embed_documents(texts)
        assert len(vecs) == 3
        assert all(len(v) == 1024 for v in vecs)

    def test_embed_documents_large_batch(self):
        """Batch > 10 (Bailian limit) should still work via internal batching."""
        emb = get_embedding_model()
        texts = [f"测试文本{i}" for i in range(15)]
        vecs = emb.embed_documents(texts)
        assert len(vecs) == 15


class TestVectorStore:
    def test_collection_exists(self):
        store = get_vector_store()
        assert store._collection is not None

    def test_similarity_search_returns_results(self):
        results = similarity_search("如何申请发票", k=3)
        assert len(results) >= 1
        docs, scores = zip(*results)
        assert all(hasattr(d, 'page_content') for d in docs)

    def test_similarity_search_empty_query(self):
        results = similarity_search("", k=3)
        # Should return results or empty list without error
        assert isinstance(results, list)


class TestBM25Index:
    def test_index_loaded(self):
        index = BM25Index()
        assert len(index.documents) > 0
        assert index.bm25 is not None

    def test_search_returns_results(self):
        index = BM25Index()
        results = index.search("如何申请发票", k=3)
        assert len(results) > 0
        assert all(isinstance(r[0], str) for r in results)  # doc_id
        assert all(isinstance(r[1], float) for r in results)  # score

    def test_empty_query_returns_results(self):
        index = BM25Index()
        results = index.search("", k=3)
        assert isinstance(results, list)


class TestHybridRetriever:
    def setup_method(self):
        self.retriever = HybridRetriever()

    def test_invoice_query(self):
        docs = self.retriever._get_relevant_documents("如何申请发票")
        assert len(docs) >= 1
        # Top result should contain invoice-related content
        combined = "".join(d.page_content for d in docs)
        assert "发票" in combined

    def test_refund_query(self):
        docs = self.retriever._get_relevant_documents("我要退款")
        assert len(docs) >= 1
        combined = "".join(d.page_content for d in docs)
        assert any(kw in combined for kw in ["退款", "退货", "退换货"])

    def test_password_query(self):
        docs = self.retriever._get_relevant_documents("忘记密码怎么办")
        assert len(docs) >= 1
        combined = "".join(d.page_content for d in docs)
        assert "密码" in combined

    def test_order_status_query(self):
        docs = self.retriever._get_relevant_documents("如何查看订单状态")
        assert len(docs) >= 1
        combined = "".join(d.page_content for d in docs)
        assert "订单" in combined

    def test_logistics_query(self):
        docs = self.retriever._get_relevant_documents("物流怎么查询")
        assert len(docs) >= 1
        combined = "".join(d.page_content for d in docs)
        assert any(kw in combined for kw in ["物流", "快递", "包裹", "配送"])

    def test_top_similarity_threshold(self):
        """Knowledge gap detection: unknown topics should score low."""
        top_sim = self.retriever.get_top_similarity("如何申请发票")
        assert top_sim > 0.3, f"Invoice query should score > 0.3, got {top_sim}"

    def test_unknown_topic_scores_low(self):
        top_sim = self.retriever.get_top_similarity("火星上有生命吗")
        # Irrelevant topic should score below knowledge gap threshold
        assert top_sim < 0.5, f"Irrelevant topic should score < 0.5, got {top_sim}"

    def test_hybrid_returns_documents(self):
        """Hybrid retriever should return Document objects."""
        docs = self.retriever._get_relevant_documents("如何申请发票")
        assert len(docs) >= 1
        assert hasattr(docs[0], 'page_content')


class TestLoader:
    def test_load_and_split_md(self):
        docs = load_and_split(str(Path(__file__).parent.parent / "data" / "knowledge" / "faq.md"))
        assert len(docs) >= 3  # Should produce multiple chunks
        for doc in docs:
            assert hasattr(doc, 'page_content')
            assert 'source' in doc.metadata
            assert 'chunk_id' in doc.metadata
            assert 'chunk_index' in doc.metadata

    def test_load_and_split_txt(self):
        import tempfile, os
        tmp = tempfile.NamedTemporaryFile(suffix='.txt', delete=False, mode='w', encoding='utf-8')
        try:
            tmp.write("这是一段测试文本。" * 50)
            tmp.close()
            docs = load_and_split(tmp.name)
            assert len(docs) >= 1
        finally:
            os.unlink(tmp.name)

    def test_unsupported_type_raises(self):
        with pytest.raises(ValueError, match="Unsupported"):
            load_and_split("test.pdf")


class TestRRFFusion:
    def test_rrf_fusion_ranks_consensus_higher(self):
        """A document appearing in both vector and BM25 should rank higher
        than documents appearing in only one."""
        from app.rag.hybrid_retriever import HybridRetriever
        from langchain_core.documents import Document

        retriever = HybridRetriever()

        # Simulate: doc A in both, doc B in vector only, doc C in BM25 only
        doc_a = Document(page_content="共同的文档", metadata={"chunk_id": "a"})
        doc_b = Document(page_content="仅向量的文档", metadata={"chunk_id": "b"})
        doc_c = Document(page_content="仅BM25的文档", metadata={"chunk_id": "c"})

        vector_results = [(doc_a, 0.5), (doc_b, 0.3)]
        bm25_results = [("a", 0.5), ("c", 0.3)]

        fused = retriever._rrf_fuse(vector_results, bm25_results)
        assert len(fused) > 0
        # doc_a should be ranked first
        assert fused[0][0].page_content == "共同的文档"

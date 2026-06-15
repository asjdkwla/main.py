import pickle
from pathlib import Path
from rank_bm25 import BM25Okapi
import jieba

INDEX_PATH = Path(__file__).parent.parent.parent / "data" / "bm25_index.pkl"


class BM25Index:
    def __init__(self):
        self.bm25: BM25Okapi | None = None
        self.documents: list[dict] = []  # [{id, content, metadata}]
        self._tokenized_corpus: list[list[str]] = []
        self._load()

    def _tokenize(self, text: str) -> list[str]:
        return list(jieba.cut(text))

    def build(self, documents: list[dict]) -> None:
        self.documents = documents
        self._tokenized_corpus = [self._tokenize(d["content"]) for d in documents]
        self.bm25 = BM25Okapi(self._tokenized_corpus)
        self._save()

    def search(self, query: str, k: int = 20) -> list[tuple[str, float]]:
        if not self.bm25:
            return []
        tokenized = self._tokenize(query)
        scores = self.bm25.get_scores(tokenized)
        # Return top-k (doc_id, score)
        indexed = list(enumerate(scores))
        indexed.sort(key=lambda x: x[1], reverse=True)
        return [(self.documents[i]["id"], scores[i]) for i, _ in indexed[:k]]

    def add_document(self, doc: dict) -> None:
        self.documents.append(doc)
        self._tokenized_corpus.append(self._tokenize(doc["content"]))
        self.bm25 = BM25Okapi(self._tokenized_corpus)
        self._save()

    def _save(self) -> None:
        INDEX_PATH.parent.mkdir(parents=True, exist_ok=True)
        with open(INDEX_PATH, "wb") as f:
            pickle.dump({"documents": self.documents, "corpus": self._tokenized_corpus}, f)

    def _load(self) -> None:
        if INDEX_PATH.exists():
            with open(INDEX_PATH, "rb") as f:
                data = pickle.load(f)
                self.documents = data["documents"]
                self._tokenized_corpus = data["corpus"]
                self.bm25 = BM25Okapi(self._tokenized_corpus)

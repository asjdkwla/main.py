from typing import List
import requests
from langchain_openai import ChatOpenAI
from langchain_core.embeddings import Embeddings
from app.core.config import settings

_chat_llm: ChatOpenAI | None = None
_embeddings: Embeddings | None = None

# Bailian embedding endpoint (NOT OpenAI-compatible, uses native API)
BAILIAN_EMBED_URL = "https://dashscope.aliyuncs.com/api/v1/services/embeddings/text-embedding/text-embedding"


class BailianEmbeddings(Embeddings):
    """Custom embeddings for Alibaba Bailian text-embedding-v4.
    Uses Bailian's native API (not the compatible-mode endpoint) because
    Bailian's embedding API uses input.texts format, not the OpenAI input format."""

    def __init__(self, model: str = "text-embedding-v4", api_key: str | None = None):
        self.model = model
        self.api_key = api_key or settings.BAILIAN_API_KEY

    def _call_api(self, texts: List[str], text_type: str = "document") -> List[List[float]]:
        body = {
            "model": self.model,
            "input": {"texts": texts},
            "parameters": {"text_type": text_type},
        }
        resp = requests.post(
            BAILIAN_EMBED_URL,
            headers={"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"},
            json=body,
            timeout=30,
        )
        resp.raise_for_status()
        data = resp.json()
        return [e["embedding"] for e in data["output"]["embeddings"]]

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        results = []
        # Bailian text-embedding-v4 limit is 10 texts per call
        for i in range(0, len(texts), 10):
            batch = texts[i:i + 10]
            results.extend(self._call_api(batch, text_type="document"))
        return results

    def embed_query(self, text: str) -> List[float]:
        return self._call_api([text], text_type="query")[0]


def get_chat_llm(temperature: float = 0.2, streaming: bool = True) -> ChatOpenAI:
    global _chat_llm
    if _chat_llm is None:
        _chat_llm = ChatOpenAI(
            model="qwen-max",
            api_key=settings.BAILIAN_API_KEY,
            base_url=settings.BAILIAN_BASE_URL,
            temperature=temperature,
            streaming=streaming,
            timeout=60,
            max_retries=2,
        )
    return _chat_llm


def get_embeddings() -> Embeddings:
    global _embeddings
    if _embeddings is None:
        _embeddings = BailianEmbeddings()
    return _embeddings

from collections.abc import AsyncGenerator
from langchain_core.messages import HumanMessage, SystemMessage
from app.llm.bailian import get_chat_llm
from app.rag.hybrid_retriever import HybridRetriever
from app.rag.templates import render_prompt
from app.memory.manager import MemoryManager


async def handle_tier1(
    message: str,
    session_id: str,
    classification: dict,
    memory: MemoryManager,
    customer_id: str | None = None,
    user_context: str | None = None,
) -> AsyncGenerator[dict, None]:
    intent = classification.get("intent", "general")

    # 1. Hybrid retrieval
    yield {"event": "thinking", "data": {"step": "retrieving", "message": "正在检索相关知识..."}}
    retriever = HybridRetriever()
    docs = retriever._get_relevant_documents(message)
    context = "\n\n".join([d.page_content for d in docs])

    # 1.5 Enrich with long-term memory if available
    if user_context:
        context = f"[客户历史偏好]\n{user_context}\n\n[知识库]\n{context}"

    # 2. Render prompt
    prompt = render_prompt(intent, context, message)

    # 3. LLM call
    yield {"event": "thinking", "data": {"step": "generating", "message": "正在生成回复..."}}
    llm = get_chat_llm()
    response = llm.invoke([
        SystemMessage(content=prompt),
        HumanMessage(content=message),
    ])

    # 4. Save & yield
    await memory.save_message(session_id, "assistant", response.content, {"tier": "tier1", "intent": intent})
    yield {"event": "message", "data": {"content": response.content, "tier": "tier1"}}

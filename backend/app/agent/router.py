from collections.abc import AsyncGenerator
from app.agent.classifier import classify, is_pure_handoff
from app.agent.sentiment import analyze_sentiment
from app.agent.handoff import should_handoff
from app.agent.tier1_simple import handle_tier1
from app.agent.tier2_medium import handle_tier2
from app.agent.tier3_complex import handle_tier3
from app.memory.manager import MemoryManager
from app.core.config import settings


class RouteDispatcher:
    def __init__(self, memory_manager: MemoryManager):
        self.memory = memory_manager

    async def dispatch(
        self, message: str, session_id: str, customer_id: str | None = None
    ) -> AsyncGenerator[dict, None]:
        # 0. Pure handoff check (only for messages that are exclusively about handoff)
        if is_pure_handoff(message):
            yield {"event": "thinking", "data": {"step": "handoff", "message": "正在为您转接人工客服..."}}
            yield {"event": "handoff", "data": {"reason": "user_request", "message": "已为您转接人工客服，请稍候"}}
            yield {"event": "done", "data": {"session_id": session_id, "handoff": True}}
            return

        # 1. Load session context (including long-term memory if customer_id present)
        session = await self.memory.load_session(session_id, customer_id)
        history = session["history"]
        user_context = session.get("user_context")  # long-term memory for this customer
        history_text = "\n".join(
            [f"{m['role']}: {m['content'][:200]}" for m in history[-6:]]
        )

        # 2. Classify
        yield {"event": "thinking", "data": {"step": "classifying", "message": "正在分析您的问题..."}}
        classification = classify(message, history_text)
        sentiment = analyze_sentiment(message)

        # 3. Save user message
        await self.memory.save_message(session_id, "user", message, classification)

        # 4. Handoff check (pre-agent) — check knowledge gap via vector similarity
        top_similarity = _get_knowledge_similarity(message)
        do_handoff, reason = should_handoff(classification, sentiment, top_similarity=top_similarity)
        if do_handoff:
            yield {"event": "thinking", "data": {"step": "handoff", "message": "正在为您转接人工客服..."}}
            yield {"event": "handoff", "data": {"reason": reason, "classification": classification}}
            # Create ticket with classification data (was dead code — auto-handoff never created tickets)
            handoff_data = {
                "session_id": session_id,
                "handoff": True,
                "reason": reason,
                "category": classification.get("category"),
                "complexity": classification.get("complexity"),
                "sentiment": sentiment,
                "confidence": classification.get("confidence"),
            }
            yield {"event": "done", "data": handoff_data}
            return

        # 5. Route by complexity
        complexity = classification.get("complexity", "tier1")

        if complexity == "tier1":
            handler = handle_tier1
        elif complexity == "tier2":
            handler = handle_tier2
        else:
            handler = handle_tier3

        async for event in handler(message, session_id, classification, self.memory, customer_id, user_context):
            yield event

        yield {"event": "done", "data": {"session_id": session_id, "tier": complexity, "category": classification.get("category"), "sentiment": sentiment}}


def _get_knowledge_similarity(query: str) -> float:
    """Get the max vector similarity between query and knowledge base.
    Returns 1.0 if retrieval fails (don't handoff on transient errors)."""
    try:
        from app.rag.hybrid_retriever import HybridRetriever
        retriever = HybridRetriever()
        return retriever.get_top_similarity(query)
    except Exception:
        return 1.0

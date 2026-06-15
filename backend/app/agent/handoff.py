from app.core.config import settings


def should_handoff(
    classification: dict,
    sentiment: str,
    top_similarity: float = 1.0,
    agent_iteration: int = 0,
    llm_handoff_signal: bool = False,
) -> tuple[bool, str | None]:
    """Returns (should_handoff, reason)."""

    # 1. Complaint detected
    if classification.get("category") == "complaint":
        return True, "complaint"

    # 2. Strong negative sentiment
    if sentiment == "strong_negative":
        return True, "strong_negative"

    # 3. Low confidence
    if classification.get("confidence", 0) < settings.CLASSIFIER_CONFIDENCE_THRESHOLD:
        return True, "low_confidence"

    # 4. Knowledge gap
    if top_similarity < settings.RAG_SIMILARITY_THRESHOLD:
        return True, "knowledge_gap"

    # 5. Agent Loop HANDOFF signal
    if llm_handoff_signal:
        return True, "agent_handoff"

    # 6. Max iterations exceeded
    if agent_iteration >= settings.AGENT_MAX_ITERATIONS:
        return True, "iteration_limit"

    return False, None

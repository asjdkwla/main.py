import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.knowledge_doc import HumanFeedback


async def collect_feedback(
    db: AsyncSession,
    ticket_id: str,
    agent_id: str,
    conversation_json: dict,
    ai_response: str,
    human_response: str,
) -> HumanFeedback:
    feedback = HumanFeedback(
        id=str(uuid.uuid4()),
        ticket_id=ticket_id,
        agent_id=agent_id,
        conversation_json=conversation_json,
        ai_response=ai_response,
        human_response=human_response,
    )
    db.add(feedback)
    await db.commit()
    await db.refresh(feedback)
    return feedback

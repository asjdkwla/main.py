from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.dependencies import get_db
from app.models.knowledge_doc import HumanFeedback, KnowledgeGap
from app.schemas.feedback import FeedbackItem, FeedbackDetail, FeedbackReport

router = APIRouter(prefix="/admin", tags=["feedback"])


@router.get("/feedback/list")
async def feedback_list(limit: int = 50, offset: int = 0, db: AsyncSession = Depends(get_db)):
    from app.models.ticket import ServiceTicket
    result = await db.execute(
        select(HumanFeedback).order_by(HumanFeedback.created_at.desc()).offset(offset).limit(limit)
    )
    items = result.scalars().all()
    # Enrich with category from ticket
    enriched = []
    for f in items:
        item = FeedbackItem.model_validate(f).model_dump()
        if f.ticket_id:
            ticket_result = await db.execute(select(ServiceTicket).where(ServiceTicket.id == f.ticket_id))
            ticket = ticket_result.scalar_one_or_none()
            item["category"] = ticket.category if ticket else None
        else:
            item["category"] = None
        enriched.append(item)
    return {"feedback": enriched, "total": len(items)}


@router.get("/feedback/report", response_model=FeedbackReport)
async def feedback_report(db: AsyncSession = Depends(get_db)):
    from app.feedback.improver import identify_weak_categories
    from sqlalchemy import text
    weak = await identify_weak_categories(db)
    # Compute aggregate stats for the report
    result = await db.execute(text("SELECT COUNT(*) FROM human_feedback WHERE scores IS NOT NULL AND JSON_LENGTH(scores) > 0"))
    total_evaluated = result.scalar() or 0
    result = await db.execute(text("""
        SELECT AVG(JSON_EXTRACT(scores, '$.accuracy')),
               AVG(JSON_EXTRACT(scores, '$.completeness')),
               AVG(JSON_EXTRACT(scores, '$.friendliness')),
               AVG(JSON_EXTRACT(scores, '$.efficiency'))
        FROM human_feedback WHERE scores IS NOT NULL AND JSON_LENGTH(scores) > 0
    """))
    row = result.fetchone()
    avg_scores = {}
    if row and row[0] is not None:
        avg_scores = {"accuracy": round(float(row[0]), 2), "completeness": round(float(row[1]), 2),
                      "friendliness": round(float(row[2]), 2), "efficiency": round(float(row[3]), 2)}
    return {"total_evaluated": total_evaluated, "avg_scores": avg_scores, "weak_categories": weak}


@router.get("/feedback/{feedback_id}", response_model=FeedbackDetail)
async def feedback_detail(feedback_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(HumanFeedback).where(HumanFeedback.id == feedback_id))
    item = result.scalar_one_or_none()
    if not item:
        raise HTTPException(status_code=404, detail="反馈记录不存在")
    return FeedbackDetail.model_validate(item)


@router.post("/feedback/evaluate")
async def batch_evaluate(db: AsyncSession = Depends(get_db)):
    """Trigger batch evaluation of all unevaluated human tickets."""
    from app.feedback.evaluator import evaluate_response
    from app.feedback.improver import record_knowledge_gap, extract_user_query
    from app.models.ticket import ServiceTicket
    result = await db.execute(
        select(HumanFeedback).where(HumanFeedback.scores.is_(None)).limit(50)
    )
    items = result.scalars().all()
    evaluated = 0
    for item in items:
        conv_text = str(item.conversation_json) if item.conversation_json is not None else ""
        ai_text = (item.ai_response or "").strip()
        human_text = (item.human_response or "").strip()
        # Skip only if ALL content is genuinely empty (nothing to evaluate)
        if not conv_text.strip() and not ai_text and not human_text:
            continue
        # Skip if conversation_json is just an empty dict and no responses exist
        if not ai_text and not human_text:
            try:
                import json as _json
                conv_data = _json.loads(conv_text) if conv_text.strip() else {}
            except Exception:
                conv_data = {}
            if isinstance(conv_data, dict) and len(conv_data) == 0:
                continue
        eval_result = evaluate_response(conv_text, ai_text, human_text)
        item.scores = eval_result.get("scores")
        kg = eval_result.get("knowledge_gap", "")
        item.knowledge_gaps = {"gap": kg} if kg else None

        # Record knowledge gap if identified
        knowledge_gap = eval_result.get("knowledge_gap", "")
        if knowledge_gap:
            ticket = await db.get(ServiceTicket, item.ticket_id)
            await record_knowledge_gap(
                db,
                query=extract_user_query(conv_text),
                category=ticket.category if ticket else "general",
                similarity=0.0,
            )
        evaluated += 1
    await db.commit()
    return {"evaluated": evaluated, "total": len(items)}

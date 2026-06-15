import json as _json

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.knowledge_doc import HumanFeedback, KnowledgeGap


def extract_user_query(conv_data) -> str:
    """Extract the last user message from conversation data for knowledge gap recording."""
    try:
        if isinstance(conv_data, str):
            data = _json.loads(conv_data)
        else:
            data = conv_data
        if isinstance(data, dict):
            messages = data.get("messages", [])
        elif isinstance(data, list):
            messages = data
        else:
            return ""
        user_msgs = [m.get("content", "") for m in messages
                     if isinstance(m, dict) and m.get("role") == "user"]
        return user_msgs[-1][:200] if user_msgs else ""
    except Exception:
        return ""


async def identify_weak_categories(db: AsyncSession) -> list[dict]:
    """Find categories where AI scores lowest."""
    from sqlalchemy import text
    result = await db.execute(text("""
        SELECT t.category,
               AVG(JSON_EXTRACT(hf.scores, '$.accuracy')) as avg_accuracy,
               AVG(JSON_EXTRACT(hf.scores, '$.completeness')) as avg_completeness,
               AVG(JSON_EXTRACT(hf.scores, '$.friendliness')) as avg_friendliness,
               AVG(JSON_EXTRACT(hf.scores, '$.efficiency')) as avg_efficiency,
               COUNT(*) as count
        FROM human_feedback hf
        JOIN service_tickets t ON hf.ticket_id = t.id
        WHERE hf.scores IS NOT NULL AND JSON_LENGTH(hf.scores) > 0
        GROUP BY t.category
        ORDER BY avg_accuracy ASC
    """))
    rows = result.fetchall()
    categories = []
    for row in rows:
        d = dict(row._mapping)
        dims = {k: float(v) for k, v in d.items() if k.startswith("avg_") and v is not None}
        # Compute overall average score across all dimensions
        d["avg_score"] = round(sum(dims.values()) / len(dims), 1) if dims else 0
        # Suggest improvement for the lowest dimension
        if dims:
            lowest = min(dims, key=dims.get)
            suggestions = {
                "avg_accuracy": "增强知识库覆盖，优化检索精度",
                "avg_completeness": "补充FAQ细节，增加多轮对话上下文",
                "avg_friendliness": "优化客服语气模板，增加共情表达",
                "avg_efficiency": "简化回答流程，减少冗余步骤",
            }
            d["suggestion"] = suggestions.get(lowest, f"提升{lowest}维度表现")
        else:
            d["suggestion"] = "暂无足够数据"
        categories.append(d)
    return categories


async def record_knowledge_gap(db: AsyncSession, query: str, category: str, similarity: float) -> None:
    import uuid
    # Upsert: increase frequency if exists
    from sqlalchemy import text
    existing = await db.execute(
        text("SELECT id, frequency FROM knowledge_gaps WHERE query = :query"),
        {"query": query}
    )
    row = existing.fetchone()
    if row:
        await db.execute(
            text("UPDATE knowledge_gaps SET frequency = frequency + 1 WHERE id = :id"),
            {"id": row[0]}
        )
    else:
        gap = KnowledgeGap(
            id=str(uuid.uuid4()),
            query=query,
            category=category,
            max_similarity=similarity,
        )
        db.add(gap)
    await db.commit()

import json
import uuid
from fastapi import APIRouter, Depends
from sse_starlette.sse import EventSourceResponse
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.dependencies import get_db, get_redis
from app.memory.manager import MemoryManager
from app.agent.router import RouteDispatcher
from app.schemas.chat import ChatRequest
from pydantic import BaseModel

router = APIRouter()


@router.post("/chat/stream")
async def chat_stream(
    request: ChatRequest,
    db: AsyncSession = Depends(get_db),
    redis: Redis = Depends(get_redis),
):
    memory_manager = MemoryManager(redis, db=db)
    dispatcher = RouteDispatcher(memory_manager)

    async def event_generator():
        try:
            # Check if session is in handoff state — if so, don't route to AI
            is_handoff = await redis.sismember(HANDFOFF_SESSIONS_KEY, request.session_id)
            if is_handoff:
                await memory_manager.save_message(request.session_id, "user", request.message)
                yield {
                    "event": "done",
                    "data": json.dumps({"session_id": request.session_id, "handoff": True}, ensure_ascii=False),
                }
                return

            async for event in dispatcher.dispatch(
                message=request.message,
                session_id=request.session_id,
                customer_id=request.customer_id,
            ):
                # If auto-handoff triggered, create a ticket with classification data
                if event["event"] == "done" and event["data"].get("handoff"):
                    try:
                        from app.services.ticket_service import create_ticket
                        from app.services.queue_service import enqueue_ticket
                        reason = event["data"].get("reason", "auto")
                        ticket = await create_ticket(
                            db,
                            conversation_id=request.session_id,
                            customer_id=request.customer_id,
                            handoff_reason=reason,
                            category=event["data"].get("category"),
                            complexity=event["data"].get("complexity"),
                            sentiment=event["data"].get("sentiment"),
                            classifier_confidence=event["data"].get("confidence"),
                            summary=request.message[:200],
                        )
                        await enqueue_ticket(redis, ticket.id)
                        await redis.sadd(HANDFOFF_SESSIONS_KEY, request.session_id)
                        event["data"]["ticket_id"] = ticket.id
                    except Exception:
                        pass  # ticket creation failed but don't break the SSE stream
                elif event["event"] == "done":
                    # AI successfully handled the message — create a resolved ticket
                    try:
                        from app.services.ticket_service import create_ticket
                        await create_ticket(
                            db,
                            conversation_id=request.session_id,
                            customer_id=request.customer_id,
                            category=event["data"].get("category"),
                            complexity=event["data"].get("tier"),
                            sentiment=event["data"].get("sentiment"),
                            summary=request.message[:200],
                            resolution_type="ai",
                        )
                    except Exception:
                        pass
                yield {
                    "event": event["event"],
                    "data": json.dumps(event["data"], ensure_ascii=False),
                }
        except Exception as e:
            yield {
                "event": "error",
                "data": json.dumps({"code": "INTERNAL_ERROR", "message": str(e)}, ensure_ascii=False),
            }

    return EventSourceResponse(event_generator())


class CreateSessionBody(BaseModel):
    customer_id: str | None = None


@router.post("/chat/session")
async def create_session(body: CreateSessionBody | None = None, db: AsyncSession = Depends(get_db)) -> dict:
    customer_id = body.customer_id if body else None
    from app.models.conversation import Conversation
    from app.services.customer_service import find_or_create_customer

    # Ensure customer record exists in DB (required for long-term memory)
    customer = await find_or_create_customer(db, customer_id=customer_id)
    session_id = str(uuid.uuid4())
    conv = Conversation(id=session_id, session_id=session_id, customer_id=customer.id, status="active")
    db.add(conv)
    await db.commit()
    return {"session_id": session_id, "customer_id": customer.id}


@router.get("/chat/history/{session_id}")
async def get_history(session_id: str, redis: Redis = Depends(get_redis)) -> dict:
    memory = MemoryManager(redis)
    session = await memory.load_session(session_id)
    history = session.get("history", [])
    is_handoff = await redis.sismember(HANDFOFF_SESSIONS_KEY, session_id)
    return {"session_id": session_id, "history": history, "handoff_active": bool(is_handoff)}


class HandoffRequest(BaseModel):
    session_id: str
    message: str = ""


HANDFOFF_SESSIONS_KEY = "handoff_sessions"  # Redis set of session_ids in handoff state


@router.post("/chat/handoff")
async def request_handoff(
    body: HandoffRequest,
    redis: Redis = Depends(get_redis),
    db: AsyncSession = Depends(get_db),
) -> dict:
    from app.services.ticket_service import create_ticket
    from app.services.queue_service import enqueue_ticket, auto_dispatch
    from app.models.conversation import Conversation
    from sqlalchemy.exc import IntegrityError
    from sqlalchemy import select
    from app.agent.classifier import classify, is_pure_handoff
    from app.agent.sentiment import analyze_sentiment

    # Look up customer_id from Conversation record (needed for repeat-rate tracking)
    conv_result = await db.execute(select(Conversation).where(Conversation.id == body.session_id))
    conv = conv_result.scalar_one_or_none()
    customer_id = conv.customer_id if conv else None

    # Classify based on conversation history (not the handoff keyword itself)
    memory_manager = MemoryManager(redis)
    session = await memory_manager.load_session(body.session_id)
    history = session.get("history", [])
    history_text = "\n".join(
        [f"{m['role']}: {m['content'][:200]}" for m in history[-6:]]
    )
    # Use the last user message for classification, or fall back to the handoff message
    classify_message = body.message
    for m in reversed(history):
        if m.get("role") == "user" and not is_pure_handoff(m.get("content", "")):
            classify_message = m["content"]
            break
    classification = classify(classify_message, history_text)
    sentiment = analyze_sentiment(classify_message)

    try:
        ticket = await create_ticket(
            db,
            conversation_id=body.session_id,
            customer_id=customer_id,
            handoff_reason="user_request",
            category=classification.get("category"),
            complexity=classification.get("complexity"),
            sentiment=sentiment,
            classifier_confidence=classification.get("confidence"),
            summary=body.message or classify_message[:200],
        )
    except IntegrityError:
        await db.rollback()
        # Backfill Conversation record for sessions created before the fix
        conv = Conversation(id=body.session_id, session_id=body.session_id, status="active")
        customer_id = conv.customer_id if conv else None
        db.add(conv)
        await db.commit()
        ticket = await create_ticket(
            db,
            conversation_id=body.session_id,
            customer_id=customer_id,
            handoff_reason="user_request",
            category=classification.get("category"),
            complexity=classification.get("complexity"),
            sentiment=sentiment,
            classifier_confidence=classification.get("confidence"),
            summary=body.message or classify_message[:200],
        )
    await enqueue_ticket(redis, ticket.id)
    # Mark session as in-handoff so chat/stream routes to human instead of AI
    await redis.sadd(HANDFOFF_SESSIONS_KEY, body.session_id)

    # Try auto-dispatch: assign to an online agent with spare capacity
    dispatch_result = await auto_dispatch(db, redis)

    return {
        "ticket_id": ticket.id,
        "status": "pending_human",
        "message": "已转接人工客服，请稍候",
        "auto_assigned": dispatch_result,
    }

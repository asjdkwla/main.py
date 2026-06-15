from fastapi import APIRouter, Depends, HTTPException, Body
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.dependencies import get_db, get_redis
from app.core.security import create_access_token
from app.schemas.employee import EmployeeLogin, EmployeeResponse, TokenResponse
from app.services.employee_service import authenticate, get_by_id
from app.services import ticket_service, queue_service
router = APIRouter(prefix="/agent", tags=["agent"])


from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.core.security import decode_access_token

security_scheme = HTTPBearer()


async def get_current_agent(
    credentials: HTTPAuthorizationCredentials = Depends(security_scheme),
    db: AsyncSession = Depends(get_db),
) -> EmployeeResponse:
    payload = decode_access_token(credentials.credentials)
    if not payload:
        raise HTTPException(status_code=401, detail="无效的认证令牌")
    emp = await get_by_id(db, payload["sub"])
    if not emp:
        raise HTTPException(status_code=404, detail="员工不存在")
    return EmployeeResponse(
        id=emp.id, name=emp.name, role=emp.role,
        status=emp.status, current_load=emp.current_load, max_load=emp.max_load,
    )


@router.post("/login", response_model=TokenResponse)
async def agent_login(data: EmployeeLogin, db: AsyncSession = Depends(get_db)):
    emp = await authenticate(db, data.employee_id, data.password)
    if not emp:
        raise HTTPException(status_code=401, detail="工号或密码错误")
    token = create_access_token({"sub": emp.id, "role": emp.role})
    return TokenResponse(
        access_token=token,
        employee=EmployeeResponse(
            id=emp.id, name=emp.name, role=emp.role,
            status=emp.status, current_load=emp.current_load, max_load=emp.max_load,
        ),
    )


@router.get("/me", response_model=EmployeeResponse)
async def agent_me(current_agent: EmployeeResponse = Depends(get_current_agent)):
    return current_agent


@router.get("/tickets")
async def my_tickets(
    status: str | None = None,
    db: AsyncSession = Depends(get_db),
    current_agent: EmployeeResponse = Depends(get_current_agent),
):
    tickets = await ticket_service.get_tickets(db, assigned_agent_id=current_agent.id, status=status)
    if not status:
        tickets = [t for t in tickets if t.status not in ("resolved", "closed")]
    return {"tickets": tickets}


@router.get("/tickets/queue")
async def ticket_queue(
    db: AsyncSession = Depends(get_db),
    redis: Redis = Depends(get_redis),
    current_agent: EmployeeResponse = Depends(get_current_agent),
):
    tickets = await ticket_service.get_tickets(db, status="pending_human")
    queue_len = await queue_service.get_queue_length(redis)
    return {"tickets": tickets, "queue_length": queue_len}


@router.post("/tickets/{ticket_id}/claim")
async def claim_ticket(
    ticket_id: str,
    db: AsyncSession = Depends(get_db),
    redis: Redis = Depends(get_redis),
    current_agent: EmployeeResponse = Depends(get_current_agent),
):
    ticket = await ticket_service.update_ticket(db, ticket_id, {
        "assigned_agent_id": current_agent.id,
        "status": "in_progress",
    })
    if not ticket:
        raise HTTPException(status_code=404, detail="工单不存在")
    await queue_service.claim_ticket(redis, ticket_id)
    return {"ticket": ticket, "message": "已接单"}


@router.get("/tickets/{ticket_id}")
async def ticket_detail(
    ticket_id: str,
    db: AsyncSession = Depends(get_db),
    redis: Redis = Depends(get_redis),
    current_agent: EmployeeResponse = Depends(get_current_agent),
):
    ticket = await ticket_service.get_ticket(db, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="工单不存在")

    # Load conversation history from Redis (using session_id stored on ticket)
    messages = []
    if ticket.conversation_id:
        from app.memory.manager import MemoryManager
        memory = MemoryManager(redis)
        session = await memory.load_session(ticket.conversation_id)
        messages = session.get("history", [])

    return {"ticket": ticket, "messages": messages}


@router.post("/tickets/{ticket_id}/reply")
async def reply_to_ticket(
    ticket_id: str,
    message: str = Body(..., embed=True),
    db: AsyncSession = Depends(get_db),
    redis: Redis = Depends(get_redis),
    current_agent: EmployeeResponse = Depends(get_current_agent),
):
    from app.memory.manager import MemoryManager
    ticket = await ticket_service.get_ticket(db, ticket_id)
    if not ticket or ticket.assigned_agent_id != current_agent.id:
        raise HTTPException(status_code=403, detail="无权操作此工单")

    # Save agent message to conversation history (if conversation_id exists)
    if ticket.conversation_id:
        memory = MemoryManager(redis, db=db)
        await memory.save_message(ticket.conversation_id, "agent", message, {"employee_id": current_agent.id, "agent_name": current_agent.name})

    return {"message": "回复已发送", "ticket_id": ticket_id}


@router.patch("/tickets/{ticket_id}/resolve")
async def resolve_ticket(
    ticket_id: str,
    resolution: str = "",
    db: AsyncSession = Depends(get_db),
    redis: Redis = Depends(get_redis),
    current_agent: EmployeeResponse = Depends(get_current_agent),
):
    from app.memory.manager import MemoryManager
    from app.feedback.evaluator import evaluate_response
    from app.feedback.improver import record_knowledge_gap, extract_user_query

    ticket = await ticket_service.get_ticket(db, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="工单不存在")

    ticket = await ticket_service.update_ticket(db, ticket_id, {
        "status": "resolved",
        "resolution_type": "human",
        "resolution": resolution,
    })

    # Build real conversation context from Redis short-term memory
    memory = MemoryManager(redis, db=db)
    session = await memory.load_session(ticket.conversation_id, ticket.customer_id)
    history = session.get("history", [])
    conversation_json = {"messages": history}

    # Find the last AI response for comparison with human reply
    ai_response = ""
    for m in reversed(history):
        if m.get("role") == "assistant":
            ai_response = m.get("content", "")
            break

    # Collect feedback with real data
    from app.feedback.collector import collect_feedback
    feedback = await collect_feedback(
        db=db,
        ticket_id=ticket_id,
        agent_id=current_agent.id,
        conversation_json=conversation_json,
        ai_response=ai_response,
        human_response=resolution,
    )

    # Evaluate AI vs human response immediately
    if ai_response and resolution:
        try:
            eval_result = evaluate_response(
                str(conversation_json),
                ai_response,
                resolution,
            )
            feedback.scores = eval_result.get("scores")
            kg = eval_result.get("knowledge_gap", "")
            feedback.knowledge_gaps = {"gap": kg} if kg else None

            # Record knowledge gap if identified
            knowledge_gap = eval_result.get("knowledge_gap", "")
            if knowledge_gap:
                await record_knowledge_gap(
                    db,
                    query=extract_user_query(conversation_json),
                    category=ticket.category or "general",
                    similarity=0.0,
                )
        except Exception:
            pass  # Evaluation is best-effort, don't block resolution

    await db.commit()

    # Persist conversation summary to long-term memory for this customer
    if ticket.customer_id and history:
        try:
            recent = history[-6:]
            summary_parts = []
            for m in recent:
                role_label = "客户" if m.get("role") == "user" else "客服" if m.get("role") in ("assistant", "agent") else m.get("role", "")
                content = str(m.get("content", ""))[:200]
                summary_parts.append(f"[{role_label}] {content}")
            summary = " | ".join(summary_parts)
            await memory.end_session(
                session_id=ticket.conversation_id,
                user_id=ticket.customer_id,
                summary=summary,
            )
        except Exception:
            pass  # long-term memory is best-effort, don't break resolution

    return {"message": "工单已解决", "ticket_id": ticket_id}


@router.get("/queue/status")
async def queue_status(redis: Redis = Depends(get_redis)):
    """Queue status — wires queue_service.get_queue_length (was get_queue_count dead code)."""
    from app.services.queue_service import get_queue_length
    from app.services.ticket_service import get_queue_count as db_queue_count
    length = await get_queue_length(redis)
    return {"queue_length": length, "status": "active"}


@router.patch("/tickets/{ticket_id}/transfer")
async def transfer_ticket(
    ticket_id: str,
    target_agent_id: str = Body(..., embed=True),
    db: AsyncSession = Depends(get_db),
    current_agent: EmployeeResponse = Depends(get_current_agent),
):
    ticket = await ticket_service.update_ticket(db, ticket_id, {"assigned_agent_id": target_agent_id})
    if not ticket:
        raise HTTPException(status_code=404, detail="工单不存在")
    return {"message": "已转接", "ticket_id": ticket_id, "assigned_to": target_agent_id}


@router.patch("/status")
async def update_status(
    status: str = Body(..., embed=True),
    current_agent: EmployeeResponse = Depends(get_current_agent),
    db: AsyncSession = Depends(get_db),
):
    emp = await get_by_id(db, current_agent.id)
    if not emp:
        raise HTTPException(status_code=404, detail="员工不存在")
    emp.status = status
    await db.commit()
    return {"message": "状态已更新", "status": status}

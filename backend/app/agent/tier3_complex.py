from collections.abc import AsyncGenerator
from langchain_core.messages import HumanMessage
from app.agent.graph import build_tier3_graph
from app.memory.manager import MemoryManager


async def handle_tier3(
    message: str,
    session_id: str,
    classification: dict,
    memory: MemoryManager,
    customer_id: str | None = None,
    user_context: str | None = None,
) -> AsyncGenerator[dict, None]:
    graph = build_tier3_graph()

    yield {"event": "thinking", "data": {"step": "planning", "message": "正在分析您的复杂请求..."}}

    initial_state = {
        "messages": [HumanMessage(content=message)],
        "session_id": session_id,
        "plan": [],
        "execution_results": [],
        "current_step_index": 0,
        "iteration_count": 0,
        "max_iterations": 10,
        "handoff_requested": False,
        "handoff_reason": "",
    }

    final_state = None
    plan_steps = 0
    async for chunk in graph.astream(initial_state, stream_mode="values"):
        final_state = chunk

        # Yield tool_call events when executor runs a step
        new_plan = chunk.get("plan", [])
        new_idx = chunk.get("current_step_index", 0)

        # If we just executed a step, emit tool_call event
        if new_idx > plan_steps and new_idx > 0:
            plan_steps = new_idx
            step = new_plan[new_idx - 1] if new_idx - 1 < len(new_plan) else {}
            yield {
                "event": "tool_call",
                "data": {
                    "tool": step.get("tool", "unknown"),
                    "args": step.get("args", {}),
                    "step": new_idx,
                    "total": len(new_plan),
                }
            }

    if final_state is None:
        final_state = {}

    # Check if handoff happened
    if final_state.get("handoff_requested"):
        yield {"event": "handoff", "data": {"reason": final_state.get("handoff_reason", "agent_loop")}}
        yield {"event": "done", "data": {"session_id": session_id, "handoff": True}}
        return

    # Get final message
    messages = final_state.get("messages", [])
    if messages:
        last_msg = messages[-1]
        content = last_msg.content if hasattr(last_msg, "content") else str(last_msg)
        await memory.save_message(session_id, "assistant", content, {"tier": "tier3"})
        yield {"event": "message", "data": {"content": content, "tier": "tier3"}}

from collections.abc import AsyncGenerator
from langchain_core.messages import HumanMessage, SystemMessage
from app.llm.bailian import get_chat_llm
from app.agent.tools import ALL_TOOLS
from app.memory.manager import MemoryManager

# Intent -> tool mapping (hint for tool selection, LLM has final say via function calling)
INTENT_TOOL_MAP = {
    "address_change": "update_shipping_address",
    "refund_request": "initiate_refund",
    "order_status": "lookup_order",
    "return_policy": "check_return_policy",
}

TOOL_SYSTEM_PROMPT = """你是客服助手。用户需要执行一个操作。你必须调用合适的工具来完成任务，不要直接回答。

调用规则:
- 用户提供了订单号并要求查询物流/状态 → 调用 lookup_order 或 get_order_status
- 用户要求修改收货地址 → 调用 update_shipping_address
- 用户要求退款 → 调用 initiate_refund
- 用户询问特定商品类目的退换货政策 → 调用 check_return_policy

先调用工具获取结果，再根据结果给用户友好的回复。不要跳过工具调用直接回答。"""


async def handle_tier2(
    message: str,
    session_id: str,
    classification: dict,
    memory: MemoryManager,
    customer_id: str | None = None,
    user_context: str | None = None,
) -> AsyncGenerator[dict, None]:
    intent = classification.get("intent", "")
    entities = classification.get("entities", {})

    # 1. Try mapping intent to tool
    tool_name = INTENT_TOOL_MAP.get(intent)
    yield {"event": "thinking", "data": {"step": "tool_selection", "message": "正在处理您的请求..."}}

    # 2. LLM with tool calling
    llm = get_chat_llm(temperature=0.1)
    llm_with_tools = llm.bind_tools(ALL_TOOLS)

    response = llm_with_tools.invoke([
        SystemMessage(content=TOOL_SYSTEM_PROMPT),
        HumanMessage(content=f"用户请求: {message}\n已知实体: {entities}"),
    ])

    # 3. Execute tool if called
    tool_result = None
    if hasattr(response, "tool_calls") and response.tool_calls:
        tool_call = response.tool_calls[0]
        tool_name_called = tool_call.get("name", "")
        tool_args = tool_call.get("args", {})

        for tool in ALL_TOOLS:
            if tool.name == tool_name_called:
                yield {"event": "tool_call", "data": {"tool": tool_name_called, "args": tool_args}}
                tool_result = tool.invoke(tool_args)
                break

    # 4. Summarize with LLM
    if tool_result:
        summary_llm = get_chat_llm(temperature=0.2)
        summary_response = summary_llm.invoke([
            SystemMessage(content="根据工具执行结果，用友好专业的语气回复用户。"),
            HumanMessage(content=f"用户请求: {message}\n工具执行结果: {tool_result}"),
        ])
        final_content = summary_response.content
    else:
        final_content = response.content or "已收到您的请求，正在处理。"

    await memory.save_message(session_id, "assistant", final_content, {"tier": "tier2", "intent": intent})
    yield {"event": "message", "data": {"content": final_content, "tier": "tier2"}}

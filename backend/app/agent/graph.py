"""
Plan & Execute architecture for tier3 complex queries.

Flow:
  plan_node → executor_node → check_node → executor_node → ... → summarize_node
                ↑                                    |
                +---- (more steps pending) ----------+

The plan_node breaks the user request into discrete steps.
The executor_node runs ONE step at a time (calls the right tool).
The check_node decides: more steps? → loop back. all done? → summarize.

This ensures the agent ALWAYS completes all tasks — it cannot skip steps
because the plan is an explicit checklist that must be exhausted.
"""
import json
from typing import TypedDict, Annotated
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage, ToolMessage
from app.llm.bailian import get_chat_llm
from app.agent.tools import ALL_TOOLS
from app.core.config import settings


# ---------------------------------------------------------------------------
# Prompts
# ---------------------------------------------------------------------------

PLANNER_PROMPT = """你是电商客服的任务规划器。分析用户消息，将其拆解为具体的执行步骤。

输出格式（严格JSON，不要输出其他内容）:
{
  "is_customer_service": true/false,
  "reasoning": "简要分析",
  "plan": [
    {"step": 1, "task": "任务描述", "tool": "工具名", "args": {"参数": "值"}},
    {"step": 2, ...}
  ]
}

规则:
- 如果用户消息包含多个任务（如"查订单+改地址+退款"），每个任务拆成一个步骤
- 如果用户要求转人工，将 transfer_to_human 放在最后一个步骤。transfer_to_human 需要 args: {"summary": "问题摘要", "reason": "转人工原因"}
- 如果消息不是客服相关（天文、编程等），设置 is_customer_service=false，plan 为空数组
- 工具名必须是以下之一及所需参数:
  * lookup_order: {"order_id": "订单号"}
  * get_order_status: {"order_id": "订单号"}
  * update_shipping_address: {"order_id": "订单号", "new_address": "新地址"}
  * initiate_refund: {"order_id": "订单号", "reason": "退款原因"}
  * check_return_policy: {"product_category": "商品类目"}
  * create_support_ticket: {"summary": "问题摘要", "priority": "high/medium/low"}
  * transfer_to_human: {"summary": "问题摘要", "reason": "转人工原因"}
- 从用户消息中提取实体（订单号、地址、退款原因等）填入 args
- 如果用户没有提供某个必要参数，args 中使用 "未提供" 作为占位值"""

SUMMARIZE_PROMPT = """你是电商客服助手。以下是已完成的任务执行结果，请用友好专业的语气给用户一个综合性回复。

用户原始请求: {user_message}

已完成的任务:
{completed_tasks}

要求:
- 逐个汇报每项任务的结果
- 如果有任务未完成或失败，如实告知
- 语气友好专业
- 如果是拒绝服务（非客服问题），礼貌解释原因"""


# ---------------------------------------------------------------------------
# State
# ---------------------------------------------------------------------------

class AgentState(TypedDict):
    messages: Annotated[list, add_messages]
    session_id: str
    plan: list[dict]                    # [{"step":1, "task":"...", "tool":"...", "args":{...}, "status":"pending/done"}]
    execution_results: list[str]        # accumulated tool results
    current_step_index: int             # which plan step to execute next
    iteration_count: int
    max_iterations: int
    handoff_requested: bool
    handoff_reason: str


# ---------------------------------------------------------------------------
# Graph builder
# ---------------------------------------------------------------------------

def build_tier3_graph() -> StateGraph:
    llm = get_chat_llm(temperature=0.1, streaming=False)
    llm_with_tools = llm.bind_tools(ALL_TOOLS)
    tool_node = ToolNode(ALL_TOOLS)

    # ---- plan_node ----
    # Analyses user message and creates a structured plan. Runs ONCE at entry.
    def plan_node(state: AgentState) -> dict:
        messages = state["messages"]
        user_msg = messages[0].content if messages else ""

        response = llm.invoke([
            SystemMessage(content=PLANNER_PROMPT),
            HumanMessage(content=user_msg),
        ])

        plan = []
        is_cs = True
        try:
            content = response.content
            # Strip markdown code fences if present
            if "```" in content:
                content = content.split("```")[1]
                if content.startswith("json"):
                    content = content[4:]
            data = json.loads(content)
            is_cs = data.get("is_customer_service", True)
            plan = data.get("plan", [])
        except (json.JSONDecodeError, AttributeError, IndexError):
            plan = []

        # Mark all steps as pending
        for s in plan:
            s["status"] = "pending"

        # If not customer service, create a single rejection "plan"
        if not is_cs:
            plan = []
            rejection_msg = "抱歉，我是客服助手，只能处理与订单、售后、物流等相关的问题。请问有什么客服问题可以帮您？"
            return {
                "plan": [],
                "execution_results": [rejection_msg],
                "current_step_index": 0,
                "iteration_count": 1,
                "messages": [AIMessage(content=rejection_msg)],
            }

        return {
            "plan": plan,
            "execution_results": [],
            "current_step_index": 0,
            "iteration_count": 0,
        }

    # ---- executor_node ----
    # Executes ONE step from the plan using the appropriate tool.
    def executor_node(state: AgentState) -> dict:
        plan = state.get("plan", [])
        idx = state.get("current_step_index", 0)
        iteration = state.get("iteration_count", 0) + 1

        if idx >= len(plan):
            return {"iteration_count": iteration}

        step = plan[idx]
        tool_name = step.get("tool", "")
        tool_args = step.get("args", {})

        # Find and invoke the tool
        result = None
        for tool in ALL_TOOLS:
            if tool.name == tool_name:
                try:
                    result = tool.invoke(tool_args)
                except Exception as e:
                    result = f"工具调用失败: {str(e)}"
                break

        if result is None:
            result = f"未找到工具 '{tool_name}'"

        # Mark step as done
        plan[idx]["status"] = "done"
        plan[idx]["result"] = str(result)

        results = list(state.get("execution_results", []))
        results.append(f"[{step.get('task', tool_name)}] {result}")

        return {
            "plan": plan,
            "execution_results": results,
            "current_step_index": idx + 1,
            "iteration_count": iteration,
            "messages": [
                AIMessage(content=f"执行步骤{step.get('step', idx+1)}: {step.get('task', '')}",
                         tool_calls=[{"name": tool_name, "args": tool_args, "id": f"plan_step_{idx}"}]),
                ToolMessage(content=str(result), tool_call_id=f"plan_step_{idx}"),
            ],
        }

    # ---- check_node ----
    # After each execution: more steps? handoff? done?
    def check_node(state: AgentState) -> str:
        plan = state.get("plan", [])
        idx = state.get("current_step_index", 0)

        # Check iteration limit
        if state.get("iteration_count", 0) >= state.get("max_iterations", settings.AGENT_MAX_ITERATIONS):
            return "summarize"

        # Check if any step triggered handoff
        results = state.get("execution_results", [])
        for r in results:
            if "HANDOFF" in str(r):
                return "handoff"

        # More steps pending?
        if idx < len(plan):
            return "executor"

        return "summarize"

    # ---- summarize_node ----
    # Compiles all completed results into a final response.
    def summarize_node(state: AgentState) -> dict:
        messages = state["messages"]
        user_msg = messages[0].content if messages else ""
        results = state.get("execution_results", [])
        plan = state.get("plan", [])

        # If planner rejected (non-CS), pass through the rejection message directly
        if not plan and results:
            return {"messages": [AIMessage(content=results[0])]}

        # Build completed tasks summary
        tasks_text = ""
        for i, r in enumerate(results):
            tasks_text += f"{i+1}. {r}\n"

        pending = [s for s in plan if s.get("status") != "done"]
        if pending:
            tasks_text += f"\n未完成的任务: {len(pending)} 项"

        response = llm.invoke([
            SystemMessage(content=SUMMARIZE_PROMPT.format(
                user_message=user_msg,
                completed_tasks=tasks_text,
            )),
        ])

        return {
            "messages": [AIMessage(content=response.content)],
        }

    # ---- handoff_node ----
    def handoff_node(state: AgentState) -> dict:
        return {
            "messages": [AIMessage(content="HANDOFF: 已转接人工客服")],
            "handoff_requested": True,
            "handoff_reason": "agent_loop_handoff",
        }

    # ---- build workflow ----
    workflow = StateGraph(AgentState)

    workflow.add_node("plan", plan_node)
    workflow.add_node("executor", executor_node)
    workflow.add_node("summarize", summarize_node)
    workflow.add_node("handoff", handoff_node)

    workflow.set_entry_point("plan")

    # plan → (no plan means reject/empty) → summarize/END, otherwise → executor
    def after_plan(state: AgentState) -> str:
        plan = state.get("plan", [])
        results = state.get("execution_results", [])
        if not plan and results:
            # Non-CS rejection or empty plan with pre-filled result
            return "summarize"
        if not plan:
            return "summarize"
        return "executor"

    workflow.add_conditional_edges("plan", after_plan, {
        "executor": "executor",
        "summarize": "summarize",
    })

    workflow.add_conditional_edges("executor", check_node, {
        "executor": "executor",
        "summarize": "summarize",
        "handoff": "handoff",
    })

    workflow.add_edge("summarize", END)
    workflow.add_edge("handoff", END)

    return workflow.compile()

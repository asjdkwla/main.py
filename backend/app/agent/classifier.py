import json
from langchain_core.messages import HumanMessage, SystemMessage
from app.llm.bailian import get_chat_llm

CLASSIFIER_PROMPT = """你是一个客服意图分类器。分析用户消息，输出JSON:

{
  "category": "refund|logistics|account|complaint|product|invoice|other",
  "complexity": "tier1|tier2|tier3",
  "intent": "具体意图描述",
  "confidence": 0.0-1.0,
  "entities": {}
}

分类说明:
- refund: 退款申请、退款进度、退款政策
- logistics: 物流查询、修改地址、丢件
- account: 账号注册、登录问题、修改信息
- complaint: 投诉建议、服务不满
- product: 商品咨询、规格参数、库存
- invoice: 发票申请、发票重开
- other: 其他杂项

复杂度（关键判断标准）:
- tier1: 通用FAQ问法（"如何/怎么/什么是..."）、无具体实体的政策咨询、无订单号的泛泛查询。仅需检索知识库+回复，无需调用业务工具。
- tier2: 带有具体实体的操作请求 — 含订单号的查询/修改、含明确商品类目的退换政策查询、发起退款/重开发票等单次工具调用。
  重要：只要用户提供了订单号并要求执行查询或操作，就是tier2。
- tier3: 多步骤操作、投诉处理、需要多次推理或多次工具调用。

如果有明确的订单号、商品名等实体，填入entities字段。"""

HANDOFF_KEYWORDS = ["转人工", "人工客服", "转接人工", "找人工", "我要人工", "真人客服", "human agent", "人工"]


def is_handoff_keyword(message: str) -> bool:
    return any(kw in message.lower() for kw in HANDOFF_KEYWORDS)


def is_pure_handoff(message: str) -> bool:
    """Check if message is purely a handoff request (not mixed with other tasks).

    '转人工' → True (pure handoff)
    '查订单、转人工、改地址' → False (mixed — has other tasks to process first)
    """
    if not is_handoff_keyword(message):
        return False
    remaining = message
    for kw in HANDOFF_KEYWORDS:
        remaining = remaining.replace(kw, "")
    # Strip punctuation and whitespace
    import re
    remaining = re.sub(r'[\s，。,、！!？?；;：:]+', '', remaining)
    return len(remaining) <= 3  # Very short residue means pure handoff


def classify(message: str, history_text: str = "") -> dict:
    llm = get_chat_llm(temperature=0, streaming=False)

    context = ""
    if history_text:
        context = f"\n对话历史（最近几轮）:\n{history_text}"

    response = llm.invoke([
        SystemMessage(content=CLASSIFIER_PROMPT),
        HumanMessage(content=f"{context}\n用户消息: {message}"),
    ])

    try:
        result = json.loads(response.content)
        return {
            "category": result.get("category", "other"),
            "complexity": result.get("complexity", "tier1"),
            "intent": result.get("intent", ""),
            "confidence": result.get("confidence", 0.5),
            "entities": result.get("entities", {}),
        }
    except (json.JSONDecodeError, AttributeError):
        return {
            "category": "other",
            "complexity": "tier1",
            "intent": "general",
            "confidence": 0.3,
            "entities": {},
        }

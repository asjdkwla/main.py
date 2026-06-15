import json
from langchain_core.messages import HumanMessage, SystemMessage
from app.llm.bailian import get_chat_llm

EVAL_PROMPT = """你是一个客服回复质量评估器。对比AI回复和人工回复，对AI回复在以下四个维度评分(1-5):

1. accuracy(准确性): AI回复是否正确解决了用户问题
2. completeness(完整性): AI回复信息是否充分完整
3. friendliness(友好度): AI回复语气是否友好得体
4. efficiency(效率): AI回复是否简洁不冗余

同时指出AI回复的不足和知识缺口。

输出JSON:
{
  "scores": {"accuracy": 4, "completeness": 3, "friendliness": 5, "efficiency": 4},
  "weaknesses": ["未提及退货运费承担方"],
  "knowledge_gap": "缺少退货运费政策",
  "improvement": "建议在知识库中补充退货运费承担说明"
}
"""


def evaluate_response(conversation_context: str, ai_response: str, human_response: str) -> dict:
    llm = get_chat_llm(temperature=0, streaming=False)
    prompt = f"""对话上下文:
{conversation_context}

AI回复:
{ai_response}

人工回复:
{human_response}

请评估AI回复质量。"""
    response = llm.invoke([
        SystemMessage(content=EVAL_PROMPT),
        HumanMessage(content=prompt),
    ])
    try:
        return json.loads(response.content)
    except (json.JSONDecodeError, AttributeError):
        return {"scores": {}, "weaknesses": [], "knowledge_gap": "", "improvement": ""}

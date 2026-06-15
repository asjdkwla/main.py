from langchain_core.messages import HumanMessage, SystemMessage
from app.llm.bailian import get_chat_llm

SENTIMENT_PROMPT = """分析以下用户消息的情感倾向。输出JSON:
{"sentiment": "positive|neutral|negative|strong_negative"}

判断标准:
- positive: 满意、感谢、开心
- neutral: 中性提问、无情绪
- negative: 不满、抱怨、着急
- strong_negative: 愤怒、威胁投诉、辱骂、极度失望
"""


def analyze_sentiment(message: str) -> str:
    llm = get_chat_llm(temperature=0, streaming=False)
    response = llm.invoke([
        SystemMessage(content=SENTIMENT_PROMPT),
        HumanMessage(content=message),
    ])
    import json
    try:
        result = json.loads(response.content)
        return result.get("sentiment", "neutral")
    except (json.JSONDecodeError, AttributeError):
        return "neutral"

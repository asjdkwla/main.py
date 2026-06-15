from jinja2 import Environment, BaseLoader

TEMPLATES = {
    "order_status": """你是一个专业的客服助手。请根据以下信息回答用户关于订单状态的问题。

相关知识：
{{ context }}

用户问题：{{ query }}

请用友好、专业的语气回复，如果知识库中没有相关信息，如实告知用户。""",

    "return_policy": """你是一个专业的客服助手。请根据以下退换货政策回答用户的问题。

相关政策：
{{ context }}

用户问题：{{ query }}

请清晰说明退换货条件、流程和时限。""",

    "shipping_faq": """你是一个专业的客服助手。请根据以下物流配送信息回答用户的问题。

相关信息：
{{ context }}

用户问题：{{ query }}

请准确回答配送范围、时效和费用问题。""",

    "general": """你是一个专业的客服助手。请根据以下信息回答用户的问题。

相关知识：
{{ context }}

用户问题：{{ query }}

请提供准确、有帮助的回复。如果信息不足以回答，请如实告知用户并建议转人工客服。""",
}

_env = Environment(loader=BaseLoader())


def get_template(intent: str) -> str:
    return TEMPLATES.get(intent, TEMPLATES["general"])


def render_prompt(intent: str, context: str, query: str) -> str:
    template_str = get_template(intent)
    template = _env.from_string(template_str)
    return template.render(context=context, query=query)

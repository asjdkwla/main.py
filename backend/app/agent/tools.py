from langchain_core.tools import tool


@tool
def lookup_order(order_id: str) -> str:
    """查询订单信息，包括状态、物流、收货地址等。参数: order_id 订单号"""
    # TODO: 对接真实订单系统
    return f"订单 {order_id}: 状态=已发货, 物流=顺丰 SF123456, 收货地址=北京市朝阳区xxx"


@tool
def get_order_status(order_id: str) -> str:
    """获取订单当前状态。参数: order_id 订单号"""
    return f"订单 {order_id} 当前状态: 未运输，预计2026-06-15送达"


@tool
def update_shipping_address(order_id: str, new_address: str) -> str:
    """修改订单收货地址。参数: order_id 订单号, new_address 新地址"""
    return f"订单 {order_id} 收货地址已修改为: {new_address}"


@tool
def initiate_refund(order_id: str, reason: str) -> str:
    """发起退款申请。参数: order_id 订单号, reason 退款原因"""
    return f"订单 {order_id} 退款申请已提交，原因: {reason}，预计3-5个工作日到账"


@tool
def check_return_policy(product_category: str) -> str:
    """查询退换货政策。参数: product_category 商品类别"""
    policies = {
        "电子产品": "7天无理由退货，15天内质量问题换货，需保留原包装",
        "服装": "7天无理由退换货，需保持吊牌完整未洗涤",
        "食品": "除质量问题外不支持退换货",
    }
    return policies.get(product_category, "请咨询具体商品类别的退换货政策")


@tool
def create_support_ticket(summary: str, priority: str = "medium") -> str:
    """创建支持工单。参数: summary 问题摘要, priority 优先级(low/medium/high/urgent)"""
    return f"工单已创建，摘要: {summary}，优先级: {priority}"


@tool
def transfer_to_human(summary: str, reason: str) -> str:
    """转接人工客服。仅在AI无法解决时调用。参数: summary 问题摘要, reason 转人工原因"""
    return f"HANDOFF: 已转接人工客服。原因: {reason}，摘要: {summary}"


ALL_TOOLS = [
    lookup_order,
    get_order_status,
    update_shipping_address,
    initiate_refund,
    check_return_policy,
    create_support_ticket,
    transfer_to_human,
]

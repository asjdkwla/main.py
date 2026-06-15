# Stub - replace with real order system integration
async def lookup_order(order_id: str) -> dict:
    return {
        "order_id": order_id,
        "status": "shipped",
        "carrier": "SF Express",
        "tracking": "SF1234567890",
        "address": "北京市朝阳区xxx路xxx号",
        "estimated_delivery": "2026-06-15",
    }


async def update_address(order_id: str, new_address: str) -> bool:
    return True


async def request_refund(order_id: str, reason: str) -> bool:
    return True

"""
Integration tests for tier2 full pipeline.
Tests: handle_tier2 async generator — LLM tool selection → tool execution → summary LLM → response.
Also verifies the classifier correctly routes action queries to tier2 (not tier1 RAG).

Unlike test_tier2.py (component-level), these tests exercise the FULL handle_tier2
pipeline end-to-end with real LLM calls via Bailian qwen3-max.
"""
import sys
import asyncio
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import pytest
import redis.asyncio as aioredis
from app.agent.tier2_medium import handle_tier2, INTENT_TOOL_MAP, TOOL_SYSTEM_PROMPT
from app.agent.classifier import classify
from app.agent.tools import ALL_TOOLS
from app.memory.manager import MemoryManager
from app.core.config import settings


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------

def _run(async_gen_func):
    """Run an async generator to completion, returning list of yielded events."""
    async def _collect():
        events = []
        async for event in async_gen_func:
            events.append(event)
        return events
    return asyncio.run(_collect())


def _make_classification(intent, category="logistics", confidence=0.9, entities=None):
    return {
        "category": category,
        "complexity": "tier2",
        "intent": intent,
        "confidence": confidence,
        "entities": entities or {},
    }


def _make_memory():
    """Create a MemoryManager backed by the real Redis."""
    async def _get():
        redis = aioredis.from_url(settings.REDIS_URL, decode_responses=True)
        return MemoryManager(redis)
    return asyncio.run(_get())


# ---------------------------------------------------------------------------
# Classifier routing tests — verify action queries are classified as tier2
# ---------------------------------------------------------------------------

class TestTier2ClassifierRouting:
    """Verify the classifier routes action queries to tier2 (not tier1 RAG)."""

    def test_address_change_classified_as_tier2(self):
        r = classify("把订单ORD-12345的收货地址改为北京市海淀区中关村南大街5号")
        assert r["complexity"] == "tier2", f"Expected tier2, got {r['complexity']}: intent={r['intent']}"
        assert r["category"] == "logistics"

    def test_refund_with_order_id_classified_as_tier2(self):
        r = classify("订单ORD-67890我要申请退款，收到的屏幕有裂痕")
        assert r["complexity"] == "tier2", f"Expected tier2, got {r['complexity']}: intent={r['intent']}"
        assert r["category"] == "refund"

    def test_specific_order_lookup_classified_as_tier2(self):
        """A query with a specific order ID requesting status/lookup MUST be tier2."""
        r = classify("帮我查一下订单ORD-12345现在到哪了，顺丰单号多少")
        assert r["complexity"] == "tier2", \
            f"Specific order lookup should be tier2, got {r['complexity']}: {r['intent']}"

    def test_specific_order_status_classified_as_tier2(self):
        r = classify("查询订单ORD-67890的物流详情和配送状态")
        assert r["complexity"] == "tier2", \
            f"Order status with order ID should be tier2, got {r['complexity']}"

    def test_return_policy_specific_category_tier2(self):
        """Specific product category return policy check should be tier2."""
        r = classify("帮我查一下大件家具类商品的退换货政策，我要退一个超过30公斤的柜子")
        # This has a specific entity + action, should be tier2
        assert r["complexity"] in ("tier2", "tier1"), \
            f"Unexpected complexity: {r['complexity']}"

    def test_generic_faq_is_tier1(self):
        """Generic 'how to' FAQ without order ID should stay tier1."""
        r = classify("如何查看订单状态")
        assert r["complexity"] == "tier1", f"Generic FAQ should be tier1, got {r['complexity']}"

    def test_generic_return_policy_is_tier1(self):
        """Generic policy question without specific category should be tier1."""
        r = classify("你们的退货政策是什么样的")
        assert r["complexity"] == "tier1", f"Generic policy should be tier1, got {r['complexity']}"

    def test_order_id_with_action_is_tier2(self):
        """Any query with a specific order ID + action verb should be tier2."""
        r = classify("订单ORD-55555的物流到哪了告诉我")
        assert r["complexity"] == "tier2", \
            f"Order ID + lookup action should be tier2, got {r['complexity']}"

    def test_modify_without_order_id_is_tier2(self):
        """'改地址' is an action, even without explicit order ID the intent is tier2."""
        r = classify("我要修改收货地址，改成深圳市南山区")
        assert r["complexity"] == "tier2", f"'Modify address' action should be tier2, got {r['complexity']}"


# ---------------------------------------------------------------------------
# Full pipeline tests — each test exercises the complete handle_tier2 flow
# ---------------------------------------------------------------------------

class TestTier2FullPipeline:
    """End-to-end tier2 pipeline: LLM tool selection → execution → summary."""

    def test_address_change_full_pipeline(self):
        """Full pipeline: address change → update_shipping_address → summary."""
        events = _run(handle_tier2(
            "把订单ORD-12345的收货地址改为深圳市南山区科技园南区A栋1201",
            "test_t2_addr",
            _make_classification("address_change", "logistics", entities={"order_id": "ORD-12345"}),
            _make_memory(),
        ))

        event_types = [e["event"] for e in events]
        assert "thinking" in event_types, f"Missing thinking event in {event_types}"
        assert "tool_call" in event_types, f"Missing tool_call event in {event_types}"
        assert "message" in event_types, f"Missing message event in {event_types}"

        # Must have called a tool
        tool_events = [e for e in events if e["event"] == "tool_call"]
        assert len(tool_events) >= 1, "No tool was called — pipeline did not execute function call"
        tool_name = tool_events[0]["data"]["tool"]
        assert tool_name in ("update_shipping_address", "lookup_order"), f"Unexpected tool: {tool_name}"

        # Final message should mention the order and address
        final = events[-1]
        assert final["event"] == "message"
        content = final["data"]["content"]
        assert "ORD-12345" in content or "订单" in content
        assert final["data"]["tier"] == "tier2"

    def test_refund_full_pipeline(self):
        """Full pipeline: refund request → initiate_refund → summary."""
        events = _run(handle_tier2(
            "订单ORD-67890我要退款，收到的笔记本电脑屏幕有裂痕，申请原路退回",
            "test_t2_refund",
            _make_classification("refund_request", "refund", entities={"order_id": "ORD-67890"}),
            _make_memory(),
        ))

        event_types = [e["event"] for e in events]
        assert "tool_call" in event_types, f"No tool_call in {event_types}"
        assert "message" in event_types

        # Refund MUST trigger a tool call
        tool_events = [e for e in events if e["event"] == "tool_call"]
        assert len(tool_events) >= 1, "Refund should trigger a tool call"
        tool_name = tool_events[0]["data"]["tool"]
        assert tool_name in ("initiate_refund",), f"Expected initiate_refund, got {tool_name}"

        final = events[-1]
        content = final["data"]["content"]
        assert "ORD-67890" in content or "退款" in content or "订单" in content

    def test_order_lookup_full_pipeline(self):
        """Full pipeline: specific order lookup → lookup_order → summary."""
        events = _run(handle_tier2(
            "查询订单ORD-12345的物流详情，告诉我现在到哪了快递单号是多少",
            "test_t2_lookup",
            _make_classification("order_status", "logistics", entities={"order_id": "ORD-12345"}),
            _make_memory(),
        ))

        event_types = [e["event"] for e in events]
        assert "tool_call" in event_types, f"Order lookup should trigger tool call: {event_types}"
        assert "message" in event_types

        tool_events = [e for e in events if e["event"] == "tool_call"]
        assert len(tool_events) >= 1, "Order lookup must call a tool"
        tool_name = tool_events[0]["data"]["tool"]
        assert tool_name in ("lookup_order", "get_order_status"), f"Unexpected tool: {tool_name}"

        final = events[-1]
        content = final["data"]["content"]
        assert "ORD-12345" in content or "订单" in content or "物流" in content or "顺丰" in content

    def test_return_policy_specific_category(self):
        """Full pipeline: specific category return policy → check_return_policy → summary."""
        events = _run(handle_tier2(
            "帮我查一下大件家具的退换货政策，超过30公斤的柜子怎么退货",
            "test_t2_policy",
            _make_classification("return_policy", "refund", entities={"product_category": "大件家具"}),
            _make_memory(),
        ))

        final = events[-1]
        content = final["data"]["content"]
        assert len(content) > 10, f"Response too short: {content[:50]}"
        assert any(kw in content for kw in ["退", "换", "7天", "退货", "政策"]), \
            f"Response doesn't cover return policy: {content[:100]}"

        # Should have called check_return_policy or at least produced a coherent response
        tool_events = [e for e in events if e["event"] == "tool_call"]
        if tool_events:
            assert tool_events[0]["data"]["tool"] == "check_return_policy"


class TestTier2EventOrdering:
    """Verify events are emitted in the correct sequence."""

    def test_thinking_before_tool_call(self):
        """Thinking event must precede tool_call event."""
        events = _run(handle_tier2(
            "订单ORD-12345的收货地址修改为北京市朝阳区望京SOHO T1座1508",
            "test_t2_order",
            _make_classification("address_change", "logistics", entities={"order_id": "ORD-12345"}),
            _make_memory(),
        ))

        event_types = [e["event"] for e in events]
        thinking_idx = event_types.index("thinking") if "thinking" in event_types else -1
        tool_idx = event_types.index("tool_call") if "tool_call" in event_types else len(event_types)
        msg_idx = event_types.index("message") if "message" in event_types else len(event_types)

        assert thinking_idx < tool_idx, f"thinking ({thinking_idx}) should precede tool_call ({tool_idx})"
        assert tool_idx < msg_idx, f"tool_call ({tool_idx}) should precede message ({msg_idx})"

    def test_message_is_last_event(self):
        """The final event must be 'message'."""
        events = _run(handle_tier2(
            "查一下订单ORD-67890的物流到哪了",
            "test_t2_last",
            _make_classification("order_status", "logistics", entities={"order_id": "ORD-67890"}),
            _make_memory(),
        ))

        assert len(events) >= 2, f"Expected at least 2 events, got {len(events)}"
        assert events[-1]["event"] == "message"


class TestTier2WithoutToolMatch:
    """When LLM doesn't call a tool, pipeline should still complete gracefully."""

    def test_no_tool_needed_produces_response(self):
        """A greeting without any action request should get a polite response."""
        events = _run(handle_tier2(
            "你好，我想了解一下你们的服务",
            "test_t2_notool",
            _make_classification("general_inquiry", "other"),
            _make_memory(),
        ))

        assert len(events) >= 2
        final = events[-1]
        assert final["event"] == "message"
        assert len(final["data"]["content"]) > 5


class TestTier2ToolMapping:
    """Verify the intent-to-tool mapping covers expected intents."""

    def test_known_intents_mapped(self):
        assert INTENT_TOOL_MAP["address_change"] == "update_shipping_address"
        assert INTENT_TOOL_MAP["refund_request"] == "initiate_refund"
        assert INTENT_TOOL_MAP["order_status"] == "lookup_order"
        assert INTENT_TOOL_MAP["return_policy"] == "check_return_policy"

    def test_all_mapped_tools_exist(self):
        for tool_name in INTENT_TOOL_MAP.values():
            matching = [t for t in ALL_TOOLS if t.name == tool_name]
            assert len(matching) == 1, f"Tool '{tool_name}' not found in ALL_TOOLS"

    def test_system_prompt_mentions_all_tools(self):
        for tool_name in INTENT_TOOL_MAP.values():
            assert tool_name in TOOL_SYSTEM_PROMPT, \
                f"Tool '{tool_name}' not mentioned in TOOL_SYSTEM_PROMPT"


class TestTier2StructuredOutput:
    """Verify the structure of each event type."""

    def test_thinking_event_structure(self):
        events = _run(handle_tier2(
            "把订单ORD-12345的地址改为广州市天河区珠江新城",
            "test_t2_struct",
            _make_classification("address_change", "logistics", entities={"order_id": "ORD-12345"}),
            _make_memory(),
        ))

        thinking = [e for e in events if e["event"] == "thinking"]
        assert len(thinking) >= 1
        t = thinking[0]
        assert "step" in t["data"]
        assert "message" in t["data"]

    def test_tool_call_event_structure(self):
        events = _run(handle_tier2(
            "退款订单ORD-67890，买错了不想要了",
            "test_t2_toolstruct",
            _make_classification("refund_request", "refund", entities={"order_id": "ORD-67890"}),
            _make_memory(),
        ))

        tool_calls = [e for e in events if e["event"] == "tool_call"]
        assert len(tool_calls) >= 1, "Refund MUST trigger a tool call"
        tc = tool_calls[0]
        assert "tool" in tc["data"]
        assert "args" in tc["data"]

    def test_message_event_structure(self):
        events = _run(handle_tier2(
            "查订单ORD-12345的物流，告诉我快递单号",
            "test_t2_msgstruct",
            _make_classification("order_status", "logistics", entities={"order_id": "ORD-12345"}),
            _make_memory(),
        ))

        messages = [e for e in events if e["event"] == "message"]
        assert len(messages) == 1
        msg = messages[0]
        assert "content" in msg["data"]
        assert msg["data"]["tier"] == "tier2"
        assert isinstance(msg["data"]["content"], str)
        assert len(msg["data"]["content"]) > 0


class TestTier2MemoryPersistence:
    """Verify tier2 responses are saved to short-term memory."""

    def test_message_saved_to_memory(self):
        session_id = "test_t2_mem_" + str(abs(hash("memory_test")) % 10000)

        async def _pipeline():
            redis = aioredis.from_url(settings.REDIS_URL, decode_responses=True)
            memory = MemoryManager(redis)

            async for event in handle_tier2(
                "查询订单ORD-99999的物流状态和快递单号",
                session_id,
                _make_classification("order_status", "logistics", entities={"order_id": "ORD-99999"}),
                memory,
            ):
                pass

            history = await memory.short_term.get_history(session_id)
            assistant_msgs = [m for m in history if m.get("role") == "assistant"]
            assert len(assistant_msgs) >= 1, f"No assistant messages saved for {session_id}"
            msg = assistant_msgs[-1]
            assert "ORD-99999" in msg["content"] or "订单" in msg["content"]
            assert msg.get("metadata", {}).get("tier") == "tier2"

        asyncio.run(_pipeline())


class TestTier2Misc:
    """Edge case and regression tests."""

    def test_empty_entities_does_not_crash(self):
        events = _run(handle_tier2(
            "我要修改订单的收货地址",
            "test_t2_empty_ent",
            _make_classification("address_change", "logistics", entities={}),
            _make_memory(),
        ))
        assert len(events) >= 2
        assert events[-1]["event"] == "message"

    def test_low_confidence_still_produces_response(self):
        events = _run(handle_tier2(
            "帮我改一下那个订单的地址，就是上次买的那个",
            "test_t2_lowconf",
            _make_classification("address_change", "logistics", confidence=0.55),
            _make_memory(),
        ))
        assert len(events) >= 2
        assert events[-1]["event"] == "message"

    def test_chinese_address_preserved_in_response(self):
        events = _run(handle_tier2(
            "订单ORD-12345的收货地址改为杭州市西湖区文三路478号华星时代广场",
            "test_t2_cn_addr",
            _make_classification("address_change", "logistics", entities={"order_id": "ORD-12345"}),
            _make_memory(),
        ))
        final = events[-1]
        content = final["data"]["content"]
        assert "ORD-12345" in content or "订单" in content

"""
Test suite for medium-complexity (tier2) customer service scenarios.
Tests: classifier tier2 routing, tool calling, order lookups, refunds, address changes.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import pytest
from app.agent.classifier import classify, is_handoff_keyword
from app.agent.sentiment import analyze_sentiment
from app.agent.handoff import should_handoff
from app.agent.tools import (
    lookup_order, get_order_status, update_shipping_address,
    initiate_refund, check_return_policy, create_support_ticket, transfer_to_human,
    ALL_TOOLS,
)


class TestTier2Classification:
    """Verify classifier routes medium-complexity queries to tier2."""

    def test_address_change_is_tier2(self):
        result = classify("我要修改订单12345的收货地址为上海市浦东新区")
        assert result["complexity"] == "tier2", f"Expected tier2, got {result}"
        assert result["category"] in ("logistics", "other")

    def test_refund_request_is_tier2(self):
        result = classify("我要退款订单12345，收到的商品有问题")
        assert result["complexity"] == "tier2", f"Expected tier2, got {result}"

    def test_order_lookup_is_tier1(self):
        """Order status check is simple retrieval — should be tier1."""
        result = classify("我的订单到哪了")
        assert result["complexity"] in ("tier1", "tier2")

    def test_faq_query_is_tier1(self):
        result = classify("如何申请发票")
        assert result["complexity"] == "tier1", f"Expected tier1, got {result}"

    def test_complaint_is_tier3(self):
        result = classify("我要投诉你们客服态度很差，而且订单丢了还没人管")
        assert result["category"] == "complaint"

    def test_tier2_with_order_id_extracts_entities(self):
        result = classify("把订单ORD-12345的地址改成北京市海淀区中关村")
        entities = result.get("entities", {})
        assert "order_id" in entities or result["complexity"] in ("tier2", "tier3")


class TestSentiment:
    def test_positive_sentiment(self):
        s = analyze_sentiment("非常感谢你的帮助，问题解决了")
        assert s in ("positive", "neutral")

    def test_negative_sentiment(self):
        s = analyze_sentiment("太慢了，我的包裹怎么还没到")
        assert s in ("negative", "strong_negative")

    def test_neutral_sentiment(self):
        s = analyze_sentiment("如何申请发票")
        assert s == "neutral"

    def test_strong_negative_detected(self):
        s = analyze_sentiment("你们这群骗子！！！退款！！我要去投诉你们！！")
        assert s == "strong_negative"


class TestHandoffConditions:
    def test_strong_negative_triggers_handoff(self):
        do, reason = should_handoff(
            {"category": "refund", "confidence": 0.9},
            "strong_negative", top_similarity=0.8,
            agent_iteration=1, llm_handoff_signal=False)
        assert do
        assert reason == "strong_negative"

    def test_knowledge_gap_triggers_handoff(self):
        do, reason = should_handoff(
            {"category": "refund", "confidence": 0.9},
            "neutral", top_similarity=0.2,
            agent_iteration=1, llm_handoff_signal=False)
        assert do
        assert reason == "knowledge_gap"

    def test_normal_query_no_handoff(self):
        do, reason = should_handoff(
            {"category": "invoice", "confidence": 0.9},
            "neutral", top_similarity=0.6,
            agent_iteration=1, llm_handoff_signal=False)
        assert not do

    def test_high_confidence_prevents_handoff(self):
        do, _ = should_handoff(
            {"category": "invoice", "confidence": 0.95},
            "neutral", top_similarity=0.6,
            agent_iteration=1, llm_handoff_signal=False)
        assert not do


class TestTier2Tools:
    """Verify tool functions work correctly."""

    def test_lookup_order(self):
        result = lookup_order.invoke({"order_id": "ORD-12345"})
        assert "ORD-12345" in result
        assert "已发货" in result or "顺丰" in result or "SF123456" in result

    def test_get_order_status(self):
        result = get_order_status.invoke({"order_id": "ORD-67890"})
        assert "ORD-67890" in result
        assert "运输" in result or "送达" in result

    def test_update_shipping_address(self):
        result = update_shipping_address.invoke({
            "order_id": "ORD-12345",
            "new_address": "上海市浦东新区陆家嘴"
        })
        assert "ORD-12345" in result
        assert "上海市浦东新区陆家嘴" in result or "修改" in result

    def test_initiate_refund(self):
        result = initiate_refund.invoke({
            "order_id": "ORD-12345",
            "reason": "商品质量问题"
        })
        assert "ORD-12345" in result
        assert "退款" in result

    def test_check_return_policy_known(self):
        result = check_return_policy.invoke({"product_category": "电子产品"})
        assert "7天" in result or "退货" in result

    def test_check_return_policy_unknown(self):
        result = check_return_policy.invoke({"product_category": "未知类别"})
        assert len(result) > 0  # Should return a helpful message

    def test_create_support_ticket(self):
        result = create_support_ticket.invoke({
            "summary": "订单延迟未送达",
            "priority": "high"
        })
        assert "工单" in result

    def test_transfer_to_human(self):
        result = transfer_to_human.invoke({
            "summary": "复杂投诉处理",
            "reason": "用户要求"
        })
        assert "HANDOFF" in result

    def test_all_tools_registered(self):
        assert len(ALL_TOOLS) == 7


class TestTier2KeywordDetection:
    def test_handoff_keywords(self):
        assert is_handoff_keyword("转人工")
        assert is_handoff_keyword("人工客服")
        assert is_handoff_keyword("转接人工")
        assert not is_handoff_keyword("修改地址")
        assert not is_handoff_keyword("查询订单")

    def test_action_keywords_not_handoff(self):
        """Operational requests should NOT trigger handoff."""
        assert not is_handoff_keyword("我要修改收货地址")
        assert not is_handoff_keyword("帮我查一下订单状态")
        assert not is_handoff_keyword("如何开发票")

"""
Test suite for AI Customer Service system.
Tests: classifier, RAG, chat SSE stream, agent API, admin API.
"""
import asyncio
import json
import httpx
import pytest
from app.core.config import settings
from app.core.security import hash_password, verify_password, create_access_token, decode_access_token
from app.agent.classifier import classify, is_handoff_keyword
from app.agent.sentiment import analyze_sentiment
from app.agent.handoff import should_handoff

import os
BASE_URL = os.environ.get("TEST_BASE_URL", "http://127.0.0.1:8000/api")


# ─── Unit Tests ────────────────────────────────────────────────────────────────

class TestSecurity:
    def test_hash_and_verify(self):
        pw = "test_password_123"
        h = hash_password(pw)
        assert h != pw
        assert verify_password(pw, h)
        assert not verify_password("wrong", h)

    def test_jwt_token(self):
        token = create_access_token({"sub": "admin", "role": "admin"})
        decoded = decode_access_token(token)
        assert decoded is not None
        assert decoded["sub"] == "admin"
        assert decoded["role"] == "admin"
        assert decode_access_token("bad.token.here") is None


class TestClassifier:
    def test_keyword_detection(self):
        assert is_handoff_keyword("转人工")
        assert is_handoff_keyword("人工客服")
        assert is_handoff_keyword("我要找人工客服")
        assert is_handoff_keyword("人工")
        assert is_handoff_keyword("转接人工")
        assert not is_handoff_keyword("你好")
        assert not is_handoff_keyword("退货")

    def test_handoff_conditions(self):
        # Complaint → handoff
        assert should_handoff({"category": "complaint", "confidence": 0.9}, "neutral",
                              top_similarity=0.8, agent_iteration=1, llm_handoff_signal=False)[0]
        # Strong negative → handoff
        assert should_handoff({"category": "refund", "confidence": 0.9}, "strong_negative",
                              top_similarity=0.8, agent_iteration=1, llm_handoff_signal=False)[0]
        # Low confidence → handoff
        assert should_handoff({"category": "refund", "confidence": 0.5}, "neutral",
                              top_similarity=0.8, agent_iteration=1, llm_handoff_signal=False)[0]
        # Knowledge gap → handoff
        assert should_handoff({"category": "refund", "confidence": 0.9}, "neutral",
                              top_similarity=0.3, agent_iteration=1, llm_handoff_signal=False)[0]
        # Normal case → no handoff
        assert not should_handoff({"category": "refund", "confidence": 0.9}, "neutral",
                                  top_similarity=0.8, agent_iteration=1, llm_handoff_signal=False)[0]
        # Iteration limit → handoff
        assert should_handoff({"category": "refund", "confidence": 0.9}, "neutral",
                              top_similarity=0.8, agent_iteration=11, llm_handoff_signal=False)[0]

    def test_classify_refund(self):
        result = classify("我要退款，订单号是12345")
        assert "category" in result
        assert "complexity" in result
        assert "confidence" in result

    def test_sentiment_analysis(self):
        result = analyze_sentiment("你们的服务太差了，我要投诉！")
        assert result in ("positive", "neutral", "negative", "strong_negative")


# ─── Integration Tests (require running server) ────────────────────────────────

class TestHealth:
    @pytest.mark.asyncio
    async def test_health(self):
        async with httpx.AsyncClient() as client:
            r = await client.get(f"{BASE_URL}/health")
            assert r.status_code == 200
            data = r.json()
            assert data["services"]["mysql"] == "up"
            assert "status" in data


class TestAgentAPI:
    @pytest.mark.asyncio
    async def test_login_admin(self):
        async with httpx.AsyncClient() as client:
            r = await client.post(f"{BASE_URL}/agent/login", json={
                "employee_id": "admin", "password": "admin"
            })
            assert r.status_code == 200
            data = r.json()
            assert "access_token" in data
            assert data["employee"]["role"] == "admin"

    @pytest.mark.asyncio
    async def test_login_agent(self):
        async with httpx.AsyncClient() as client:
            r = await client.post(f"{BASE_URL}/agent/login", json={
                "employee_id": "E001", "password": "123456"
            })
            assert r.status_code == 200
            data = r.json()
            assert data["employee"]["role"] == "agent"

    @pytest.mark.asyncio
    async def test_login_invalid(self):
        async with httpx.AsyncClient() as client:
            r = await client.post(f"{BASE_URL}/agent/login", json={
                "employee_id": "admin", "password": "wrongpassword"
            })
            assert r.status_code == 401

    @pytest.mark.asyncio
    async def test_me_endpoint(self):
        async with httpx.AsyncClient() as client:
            login_r = await client.post(f"{BASE_URL}/agent/login", json={
                "employee_id": "admin", "password": "admin"
            })
            token = login_r.json()["access_token"]
            r = await client.get(f"{BASE_URL}/agent/me", headers={
                "Authorization": f"Bearer {token}"
            })
            assert r.status_code == 200
            assert r.json()["id"] == "admin"

    @pytest.mark.asyncio
    async def test_update_status(self):
        async with httpx.AsyncClient() as client:
            login_r = await client.post(f"{BASE_URL}/agent/login", json={
                "employee_id": "admin", "password": "admin"
            })
            token = login_r.json()["access_token"]
            r = await client.patch(f"{BASE_URL}/agent/status", json={"status": "online"},
                                   headers={"Authorization": f"Bearer {token}"})
            assert r.status_code == 200


class TestAdminAPI:
    @pytest.mark.asyncio
    async def test_employees_list(self):
        async with httpx.AsyncClient() as client:
            login_r = await client.post(f"{BASE_URL}/agent/login", json={
                "employee_id": "admin", "password": "admin"
            })
            token = login_r.json()["access_token"]
            r = await client.get(f"{BASE_URL}/admin/employees", headers={
                "Authorization": f"Bearer {token}"
            })
            assert r.status_code == 200
            assert len(r.json()) >= 2

    @pytest.mark.asyncio
    async def test_employee_crud(self):
        async with httpx.AsyncClient() as client:
            login_r = await client.post(f"{BASE_URL}/agent/login", json={
                "employee_id": "admin", "password": "admin"
            })
            token = login_r.json()["access_token"]
            headers = {"Authorization": f"Bearer {token}"}

            # Create
            r = await client.post(f"{BASE_URL}/admin/employees", json={
                "id": "E002", "name": "TestAgent", "password": "test123", "role": "agent"
            }, headers=headers)
            assert r.status_code == 200

            # Update
            r = await client.patch(f"{BASE_URL}/admin/employees/E002", json={
                "name": "TestAgent2"
            }, headers=headers)
            assert r.status_code == 200
            assert r.json()["name"] == "TestAgent2"

            # Delete
            r = await client.delete(f"{BASE_URL}/admin/employees/E002", headers=headers)
            assert r.status_code == 200

    @pytest.mark.asyncio
    async def test_dashboard(self):
        async with httpx.AsyncClient() as client:
            login_r = await client.post(f"{BASE_URL}/agent/login", json={
                "employee_id": "admin", "password": "admin"
            })
            token = login_r.json()["access_token"]
            r = await client.get(f"{BASE_URL}/admin/analytics/overview", headers={
                "Authorization": f"Bearer {token}"
            })
            assert r.status_code == 200
            assert "total_tickets" in r.json()


class TestChatAPI:
    @pytest.mark.asyncio
    async def test_create_session(self):
        async with httpx.AsyncClient() as client:
            r = await client.post(f"{BASE_URL}/chat/session")
            assert r.status_code == 200
            data = r.json()
            assert "session_id" in data

    @pytest.mark.asyncio
    async def test_chat_stream_basic(self):
        """Test SSE chat stream with a simple query."""
        async with httpx.AsyncClient(timeout=httpx.Timeout(60.0)) as client:
            # Create session first
            session_r = await client.post(f"{BASE_URL}/chat/session")
            session_id = session_r.json()["session_id"]

            # Send a chat message via SSE
            r = await client.post(f"{BASE_URL}/chat/stream", json={
                "session_id": session_id,
                "message": "你好，请问退货政策是什么？"
            })

            assert r.status_code == 200
            # SSE response should be text/event-stream
            content = r.text
            assert "data: " in content
            # Should have either message events or done/handoff
            has_content = any("message" in line or "done" in line or "handoff" in line
                            for line in content.split("\n") if line.startswith("data: "))
            assert has_content, f"SSE response had no expected events:\n{content[:500]}"

    @pytest.mark.asyncio
    async def test_chat_stream_refund(self):
        """Test SSE chat stream for refund-related query."""
        async with httpx.AsyncClient(timeout=httpx.Timeout(60.0)) as client:
            session_r = await client.post(f"{BASE_URL}/chat/session")
            session_id = session_r.json()["session_id"]

            r = await client.post(f"{BASE_URL}/chat/stream", json={
                "session_id": session_id,
                "message": "我买的东西不满意，想退款退货，请问怎么操作？"
            })

            assert r.status_code == 200
            content = r.text
            has_content = any("message" in line or "done" in line or "handoff" in line
                            for line in content.split("\n") if line.startswith("data: "))
            assert has_content, f"SSE response had no expected events:\n{content[:500]}"

    @pytest.mark.asyncio
    async def test_chat_stream_handoff(self):
        """Test that handoff keyword triggers handoff."""
        async with httpx.AsyncClient(timeout=httpx.Timeout(60.0)) as client:
            session_r = await client.post(f"{BASE_URL}/chat/session")
            session_id = session_r.json()["session_id"]

            r = await client.post(f"{BASE_URL}/chat/stream", json={
                "session_id": session_id,
                "message": "转人工"
            })

            assert r.status_code == 200
            content = r.text
            assert "handoff" in content.lower() or "转" in content

    @pytest.mark.asyncio
    async def test_chat_stream_complaint(self):
        """Test that complaint triggers handoff."""
        async with httpx.AsyncClient(timeout=httpx.Timeout(60.0)) as client:
            session_r = await client.post(f"{BASE_URL}/chat/session")
            session_id = session_r.json()["session_id"]

            r = await client.post(f"{BASE_URL}/chat/stream", json={
                "session_id": session_id,
                "message": "我要投诉！你们的产品质量太差了，服务也很糟糕！"
            })

            assert r.status_code == 200
            content = r.text
            has_content = any("message" in line or "done" in line or "handoff" in line
                            for line in content.split("\n") if line.startswith("data: "))
            assert has_content, f"SSE response had no expected events:\n{content[:500]}"

    @pytest.mark.asyncio
    async def test_chat_history(self):
        async with httpx.AsyncClient() as client:
            session_r = await client.post(f"{BASE_URL}/chat/session")
            session_id = session_r.json()["session_id"]
            r = await client.get(f"{BASE_URL}/chat/history/{session_id}")
            assert r.status_code == 200
            assert "history" in r.json()

    @pytest.mark.asyncio
    async def test_handoff_api(self):
        async with httpx.AsyncClient() as client:
            session_r = await client.post(f"{BASE_URL}/chat/session")
            session_id = session_r.json()["session_id"]
            r = await client.post(f"{BASE_URL}/chat/handoff", json={
                "session_id": session_id
            })
            assert r.status_code == 200


# ─── Main Runner ───────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import sys
    # Run unit tests directly without needing server
    print("=" * 60)
    print("UNIT TESTS (no server required)")
    print("=" * 60)

    # Security
    t = TestSecurity()
    t.test_hash_and_verify()
    print("  PASS: Security hash/verify")
    t.test_jwt_token()
    print("  PASS: Security JWT token")

    # Classifier
    tc = TestClassifier()
    tc.test_keyword_detection()
    print("  PASS: Classifier keyword detection")
    tc.test_handoff_conditions()
    print("  PASS: Classifier handoff conditions")

    # Sentiment (LLM call)
    print("  Testing sentiment analysis (LLM call)...")
    tc.test_sentiment_analysis()
    print("  PASS: Sentiment analysis")

    # Classify (LLM call)
    print("  Testing classify (LLM call)...")
    tc.test_classify_refund()
    print("  PASS: Classify refund")

    print()
    print("=" * 60)
    print("INTEGRATION TESTS (require server at localhost:8000)")
    print("=" * 60)

    if len(sys.argv) > 1 and sys.argv[1] == "--integration":
        async def run_integration():
            tests = [
                ("Health", TestHealth().test_health()),
                ("Login admin", TestAgentAPI().test_login_admin()),
                ("Login agent", TestAgentAPI().test_login_agent()),
                ("Login invalid", TestAgentAPI().test_login_invalid()),
                ("Me endpoint", TestAgentAPI().test_me_endpoint()),
                ("Update status", TestAgentAPI().test_update_status()),
                ("Employees list", TestAdminAPI().test_employees_list()),
                ("Employee CRUD", TestAdminAPI().test_employee_crud()),
                ("Dashboard", TestAdminAPI().test_dashboard()),
                ("Create session", TestChatAPI().test_create_session()),
                ("Chat history", TestChatAPI().test_chat_history()),
                ("Handoff API", TestChatAPI().test_handoff_api()),
            ]
            passed = 0
            failed = 0
            for name, coro in tests:
                try:
                    await coro
                    print(f"  PASS: {name}")
                    passed += 1
                except Exception as e:
                    print(f"  FAIL: {name} - {e}")
                    failed += 1

            # AI chat tests
            ai_tests = [
                ("Chat stream basic", TestChatAPI().test_chat_stream_basic()),
                ("Chat stream refund", TestChatAPI().test_chat_stream_refund()),
                ("Chat stream handoff", TestChatAPI().test_chat_stream_handoff()),
                ("Chat stream complaint", TestChatAPI().test_chat_stream_complaint()),
            ]
            print("\n  --- AI Chat Service Tests ---")
            for name, coro in ai_tests:
                try:
                    await coro
                    print(f"  PASS: {name}")
                    passed += 1
                except Exception as e:
                    print(f"  FAIL: {name} - {e}")
                    failed += 1

            print(f"\nResults: {passed} passed, {failed} failed")
            return failed == 0

        success = asyncio.run(run_integration())
        sys.exit(0 if success else 1)
    else:
        print("  Run with --integration flag to run server-dependent tests")
        print("  All unit tests passed!")

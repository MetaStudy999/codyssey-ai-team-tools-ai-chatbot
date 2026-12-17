"""Isolated response fallback tests; no external network or production data."""
import json
import os
import tempfile
import unittest
import uuid
from pathlib import Path
from unittest.mock import patch

import httpx
from fastapi.testclient import TestClient

from chatbot.app import LOG, create_app
from chatbot.provider import automatic_response
from chatbot.settings import Settings
from chatbot.store import connect


class ResponseFallbackTests(unittest.TestCase):
    def setUp(self):
        self.root = self.enterContext(tempfile.TemporaryDirectory())
        self.path = Path(self.root) / "fixture.db"
        self.attempts = []

    def provider(self, request):
        body = json.loads(request.content)
        question = body["messages"][-1]["content"]
        self.attempts.append(question)
        if question == "invalid key":
            return httpx.Response(401)
        if question == "quota":
            return httpx.Response(429)
        if question == "timeout":
            raise httpx.ReadTimeout("synthetic fixture", request=request)
        if question == "bad content":
            return httpx.Response(200, content=b"not JSON")
        return httpx.Response(200, json={"choices": [{"message": {"content": "fixture live answer"}}]})

    def settings(self, **changes):
        values = dict(mode="live", endpoint="https://api.openai.com/v1/chat/completions",
                      model="gpt-6-luna", key="fixture-only", live_max_calls=10,
                      live_user_ids=(1,), fallback_enabled=True)
        return Settings(self.path, **(values | changes))

    def client(self, **changes):
        return TestClient(create_app(self.settings(**changes), transport=httpx.MockTransport(self.provider)))

    def account(self, client, name="fixture", register=True):
        body = {"name": name, "password": "fixture-password-only"}
        if register:
            self.assertEqual(client.post("/api/auth/register", json=body).status_code, 201)
        login = client.post("/api/auth/login", json=body)
        self.assertEqual(login.status_code, 200)
        return {"Authorization": "Bearer " + login.json()["access_token"]}

    def ask(self, client, headers, question, submission_id=None):
        data = {"question": question}
        if submission_id:
            data["submission_id"] = submission_id
        response = client.post("/api/chat", headers=headers, json=data)
        return response

    def test_failure_modes_label_and_recovery_without_retries(self):
        with self.client() as client:
            headers = self.account(client)
            self.assertTrue(client.get("/api/me", headers=headers).json()["ai_fallback_enabled"])
            for question, code in [("invalid key", "AI_UNAVAILABLE"), ("quota", "AI_RATE_LIMIT"),
                                   ("timeout", "AI_TIMEOUT"), ("bad content", "AI_UNAVAILABLE")]:
                with self.subTest(question=question), self.assertLogs(LOG, level="INFO") as logs:
                    response = self.ask(client, headers, question)
                    self.assertEqual(response.status_code, 200)
                    body = response.json()
                    self.assertEqual(body["response_source"], "automatic")
                    self.assertTrue(body["answer"].startswith("[자동 응답]\n"))
                    self.assertNotIn(question, body["answer"])
                    events = [json.loads(record.getMessage()) for record in logs.records]
                    self.assertTrue(any(e.get("event") == "automatic_response" and e.get("code") == code for e in events))
                    self.assertFalse(any(e.get("event") == "ai_call_success" for e in events))
            recovered = self.ask(client, headers, "recovered").json()
            self.assertEqual(recovered["response_source"], "ai")
            self.assertEqual(recovered["answer"], "[인공지능 응답]\nfixture live answer")
            self.assertEqual(len(self.attempts), 5)
            history = client.get("/api/me/chats", headers=headers).json()
            self.assertEqual(history[-1]["answer"], recovered["answer"])

    def test_replay_preserves_label_and_cap_without_another_paid_call(self):
        submission = str(uuid.uuid4())
        with self.client(live_max_calls=1) as client:
            headers = self.account(client)
            first = self.ask(client, headers, "invalid key", submission).json()
            replay = self.ask(client, headers, "invalid key", submission).json()
            self.assertEqual(replay["response_source"], "saved")
            self.assertEqual(first["chat"], replay["chat"])
            capped = self.ask(client, headers, "next").json()
            self.assertEqual(capped["response_source"], "automatic")
            other = self.account(client, "unapproved")
            self.assertEqual(self.ask(client, other, "blocked").status_code, 403)
            self.assertEqual(client.get("/api/me/chats", headers=other).json(), [])
            self.assertEqual(len(self.attempts), 1)
        with self.client(live_max_calls=1) as restarted:
            headers = self.account(restarted, register=False)
            self.assertEqual(restarted.get("/api/me/chats", headers=headers).json()[0]["answer"], first["answer"])
        with connect(self.path) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM live_call_reservations").fetchone(), (1,))
            self.assertEqual(db.execute("PRAGMA integrity_check").fetchone(), ("ok",))

    def test_missing_key_auto_does_not_reserve_or_contact_provider(self):
        with self.client(key="") as client:
            headers = self.account(client)
            answer = self.ask(client, headers, "hours").json()
            self.assertEqual(answer["response_source"], "automatic")
            blocked = self.account(client, "other")
            self.assertEqual(self.ask(client, blocked, "blocked").status_code, 403)
            self.assertEqual(self.attempts, [])
        with connect(self.path) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM live_call_reservations").fetchone(), (0,))

    def test_mock_opt_in_is_automatic_not_simulated_ai(self):
        settings = Settings(self.path, fallback_enabled=True)
        with TestClient(create_app(settings, transport=httpx.MockTransport(self.provider))) as client:
            headers = self.account(client)
            answer = self.ask(client, headers, "question").json()
            self.assertEqual(answer["response_source"], "automatic")
            self.assertTrue(answer["answer"].startswith("[자동 응답]"))
            self.assertEqual(self.attempts, [])

    def test_environment_explicit_opt_in_preserves_live_approval(self):
        env = {"AI_MODE":"live", "AI_API_URL":"https://api.openai.com/v1/chat/completions",
               "AI_MODEL":"gpt-6-luna", "AI_API_KEY":"", "AI_LIVE_APPROVED":"YES",
               "AI_LIVE_MAX_CALLS":"1", "AI_LIVE_USER_IDS":"1", "AI_FALLBACK_ENABLED":"YES",
               "CHAT_DB_PATH":str(self.path)}
        with patch.dict(os.environ, env, clear=True):
            settings = Settings.from_env()
            self.assertTrue(settings.fallback_enabled)
            self.assertFalse(settings.key_ready)
        with patch.dict(os.environ, env | {"AI_LIVE_APPROVED":"NO"}, clear=True):
            with self.assertRaises(ValueError):
                Settings.from_env()
        with patch.dict(os.environ, env | {"AI_FALLBACK_ENABLED":"NO"}, clear=True):
            with self.assertRaises(ValueError):
                Settings.from_env()

    def test_public_facts_only_and_unknown_action(self):
        context = {"name":"fixture", "hours":"10:00-18:00", "address":"registered address",
                   "phone":"02-0000-0000", "faq":[{"question":"주차 가능?", "answer":"주차장 없음"}],
                   "menu":[{"name":"tea","price":3000}]}
        self.assertIn("10:00-18:00", automatic_response("영업시간 알려 주세요", context))
        self.assertIn("registered address", automatic_response("주소 알려 주세요", context))
        self.assertIn("주차장 없음", automatic_response("주차 가능?", context))
        self.assertIn("3,000원", automatic_response("메뉴", context))
        self.assertIn("처리하지 않습니다", automatic_response("예약해 주세요", context))
        self.assertNotIn("10:00-18:00", automatic_response("영업시간", None))
        self.assertIn("확인할 수 없습니다", automatic_response("unrelated", context))


if __name__ == "__main__":
    unittest.main()

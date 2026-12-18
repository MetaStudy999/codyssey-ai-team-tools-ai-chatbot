import asyncio
import json
import sqlite3
import threading
import unittest
import uuid
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from datetime import datetime, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory

import httpx
from fastapi.testclient import TestClient

from chatbot.app import LOG, create_app
from chatbot.provider import build_messages, mock_response
from chatbot.settings import Settings

PASSWORD = "synthetic-password-only"


class ChatAppTests(unittest.TestCase):
    def setUp(self):
        root = self.enterContext(TemporaryDirectory())
        self.path = Path(root) / "chat.sqlite3"
        self.calls = []
        self.provider_started = threading.Event()
        self.release_provider = threading.Event()
        settings = Settings(self.path, deadline=0.5)
        self.client = self.enterContext(
            TestClient(create_app(settings, transport=httpx.MockTransport(self.provider))),
        )

    async def provider(self, request):
        body = json.loads(request.content)
        self.calls.append((request, body))
        question = body["messages"][-1]["content"]
        if question == "timeout":
            await asyncio.sleep(10)
        if question == "limited":
            return httpx.Response(429, headers={"Retry-After": "7"})
        if question == "unavailable":
            return httpx.Response(503)
        if question == "bad-json":
            return httpx.Response(200, content=b"malformed")
        if question == "bad-text":
            payload = json.dumps({"choices": [{"message": {"content": "\ud800"}}]})
            return httpx.Response(200, content=payload)
        if question == "hold":
            self.provider_started.set()
            await asyncio.to_thread(self.release_provider.wait, 1)
        return mock_response(request)

    def login(self, name, password=PASSWORD):
        response = self.client.post("/api/auth/login", json={"name": name, "password": password})
        self.assertEqual(response.status_code, 200, response.text)
        return {"Authorization": "Bearer " + response.json()["access_token"]}

    def account(self, name="alice"):
        response = self.client.post("/api/auth/register", json={"name": name, "password": PASSWORD})
        self.assertEqual(response.status_code, 201, response.text)
        return self.login(name)

    def send(self, headers, question, submission_id=None):
        body = {"question": question}
        if submission_id is not None:
            body["submission_id"] = submission_id
        return self.client.post("/api/chat", headers=headers, json=body)

    def history(self, headers):
        response = self.client.get("/api/me/chats", headers=headers)
        self.assertEqual(response.status_code, 200, response.text)
        return response.json()

    def test_web_shell_health_and_cache(self):
        for path in ("/", "/chat.css", "/chat.js", "/healthz", "/readyz", "/missing"):
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 404 if path == "/missing" else 200)
                self.assertEqual(response.headers["cache-control"], "no-store")
                self.assertIn("script-src 'self'", response.headers["content-security-policy"])
                self.assertNotIn("offline-fixture", response.text)
        response = self.client.get("/")
        for marker in ('lang="ko"', 'og:title', 'rel="icon"', 'aria-live="polite"'):
            self.assertIn(marker, response.text)
        self.assertFalse(self.calls)

    def test_auth_validation_and_sensitive_fields(self):
        self.assertEqual(self.send({}, "unauthenticated").status_code, 401)
        self.assertEqual(self.client.get("/api/me/chats").status_code, 401)
        headers = self.account()
        result = self.client.post("/api/auth/register", json={"name": "alice", "password": PASSWORD})
        self.assertEqual(result.status_code, 409)
        result = self.client.post("/api/auth/login", json={"name": "alice", "password": "wrong"})
        self.assertEqual(result.status_code, 401)
        for question in ("", " " * 4, "z" * 2001):
            self.assertEqual(self.send(headers, question).status_code, 422)
        extra = self.client.post("/api/chat", headers=headers, json={"question": "hello", "user_id": 2})
        self.assertEqual(extra.status_code, 422)
        self.assertNotIn("user_id", extra.text)
        self.assertFalse(self.calls)
        with closing(sqlite3.connect(self.path)) as db:
            salt, digest = db.execute("SELECT salt, digest FROM credentials").fetchone()
            self.assertEqual((len(salt), len(digest)), (16, 32))
            self.assertNotEqual(digest, PASSWORD.encode())
            stored_token = db.execute("SELECT token_hash FROM sessions").fetchone()[0]
            self.assertNotIn(stored_token, headers["Authorization"])
            self.assertNotIn(headers["Authorization"].split()[1], stored_token)

    def test_sessions_are_independent_revocable_and_expire(self):
        first = self.account()
        second = self.login("alice")
        self.assertNotEqual(first, second)
        modified = {"Authorization": first["Authorization"] + "x"}
        self.assertEqual(self.send(modified, "unauthorized").status_code, 401)
        self.assertEqual(self.client.post("/api/auth/logout", headers=first).status_code, 204)
        self.assertEqual(self.send(first, "logged out").status_code, 401)
        self.assertEqual(self.history(second), [])
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("UPDATE sessions SET expires_at = 0")
        self.assertEqual(self.client.get("/api/me/chats", headers=second).status_code, 401)

    def test_context_history_isolation_and_persistence(self):
        alice = self.account()
        bob = self.account("bob")
        for number in range(4):
            result = self.send(alice, f"alice-{number}")
            self.assertEqual(result.status_code, 200, result.text)
        follow = self.send(alice, "이전 질문은?")
        self.assertIn("직전 질문은 ‘alice-3’", follow.json()["answer"])
        messages = self.calls[-1][1]["messages"]
        self.assertEqual([m["content"] for m in messages[1:-1:2]], ["alice-1", "alice-2", "alice-3"])
        self.assertEqual(self.history(bob), [])
        self.assertEqual(self.send(bob, "bob-first").status_code, 200)
        self.assertEqual(len(self.calls[-1][1]["messages"]), 2)
        self.assertEqual(len(self.history(alice)), 5)
        with TestClient(create_app(Settings(self.path))) as restarted:
            rows = restarted.get("/api/me/chats", headers=alice).json()
        self.assertEqual(len(rows), 5)
        self.assertEqual(rows[-1], follow.json()["chat"])
        self.assertEqual(datetime.fromisoformat(rows[-1]["created_at"]).utcoffset(), timedelta(0))
        with closing(sqlite3.connect(self.path)) as db:
            self.assertEqual(db.execute("SELECT COUNT(DISTINCT user_id) FROM chats").fetchone()[0], 2)

    def test_provider_failures_and_recovery(self):
        headers = self.account()
        cases = (("timeout", 504, "AI_TIMEOUT"), ("limited", 429, "AI_RATE_LIMIT"),
                 ("unavailable", 502, "AI_UNAVAILABLE"), ("bad-json", 502, "AI_UNAVAILABLE"),
                 ("bad-text", 502, "AI_UNAVAILABLE"))
        for question, status, code in cases:
            with self.subTest(question=question), self.assertLogs(LOG, level="INFO") as captured:
                response = self.send(headers, question)
                self.assertEqual(response.status_code, status)
                self.assertEqual(response.json()["detail"], code)
                if status == 429:
                    self.assertEqual(response.headers["retry-after"], "7")
            events = self.events(captured, response)
            self.assertEqual(events, ["request_received", "ai_call_start", "ai_call_failure", "request_finished"])
        self.assertEqual(self.history(headers), [])
        self.assertEqual(len(self.calls), len(cases))
        self.assertEqual(self.send(headers, "recovered").status_code, 200)

    def test_db_write_failure_rolls_back_and_retry_recovers(self):
        headers = self.account()
        submission = str(uuid.uuid4())
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("CREATE TRIGGER fixture_failure BEFORE INSERT ON chat_submissions "
                       "BEGIN SELECT RAISE(ABORT, 'fixture write failure'); END;")
        with self.assertLogs(LOG, level="INFO") as captured:
            failed = self.send(headers, "retry", submission)
        self.assertEqual(failed.status_code, 503)
        self.assertEqual(failed.json()["detail"], "DB_UNAVAILABLE")
        self.assertEqual(self.history(headers), [])
        self.assertEqual(self.events(captured, failed), [
            "request_received", "ai_call_start", "ai_call_success", "db_save_failure", "request_finished",
        ])
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("DROP TRIGGER fixture_failure")
        self.assertEqual(self.send(headers, "retry", submission).status_code, 200)
        self.assertEqual(len(self.history(headers)), 1)

    def test_db_unavailable_marks_readiness_only(self):
        headers = self.account()
        saved = self.path.with_suffix(".fixture")
        self.path.rename(saved)
        try:
            self.assertEqual(self.client.get("/healthz").status_code, 200)
            self.assertEqual(self.client.get("/readyz").status_code, 503)
            self.assertEqual(self.client.get("/api/me/chats", headers=headers).status_code, 503)
            self.assertFalse(self.path.exists())
        finally:
            saved.rename(self.path)
        self.assertEqual(self.client.get("/readyz").status_code, 200)
        self.assertEqual(self.history(headers), [])

    def test_completed_submission_replay_is_scoped_and_avoids_provider(self):
        alice = self.account()
        bob = self.account("bob")
        submission = str(uuid.uuid4())
        with self.assertLogs(LOG, level="INFO") as captured:
            first = self.send(alice, "secret-fixture", submission)
            replay = self.send(alice, "secret-fixture", submission)
        self.assertEqual(first.json()["chat"], replay.json()["chat"])
        self.assertEqual(len(self.calls), 1)
        self.assertEqual(self.events(captured, first), [
            "request_received", "ai_call_start", "ai_call_success", "db_save_success", "request_finished",
        ])
        self.assertEqual(self.events(captured, replay), ["request_received", "chat_replayed", "request_finished"])
        self.assertNotIn("secret-fixture", str(captured.output))
        self.assertEqual(self.send(alice, "different question", submission).status_code, 409)
        self.assertEqual(len(self.calls), 1)
        result = self.send(bob, "bob-fixture", submission)
        self.assertEqual(result.status_code, 200)
        self.assertNotEqual(first.json()["chat_id"], result.json()["chat_id"])
        self.assertEqual(len(self.history(alice)), 1)
        self.assertEqual(len(self.history(bob)), 1)

    def test_inflight_user_is_serialized_while_other_user_is_served(self):
        alice = self.account()
        bob = self.account("bob")
        submission = str(uuid.uuid4())
        with ThreadPoolExecutor(max_workers=1) as thread:
            pending = thread.submit(self.send, alice, "hold", submission)
            try:
                self.assertTrue(self.provider_started.wait(1))
                self.assertEqual(self.send(alice, "hold", submission).json()["detail"], "CHAT_IN_PROGRESS")
                self.assertEqual(self.send(bob, "independent").status_code, 200)
            finally:
                self.release_provider.set()
            self.assertEqual(pending.result().status_code, 200)
        self.assertEqual(len(self.calls), 2)

    def test_logout_before_save_prevents_write(self):
        headers = self.account()
        with ThreadPoolExecutor(max_workers=1) as thread:
            pending = thread.submit(self.send, headers, "hold")
            try:
                self.assertTrue(self.provider_started.wait(1))
                self.assertEqual(self.client.post("/api/auth/logout", headers=headers).status_code, 204)
            finally:
                self.release_provider.set()
            self.assertEqual(pending.result().status_code, 401)
        self.assertEqual(self.history(self.login("alice")), [])

    def events(self, captured, response):
        request_id = response.headers["x-request-id"]
        self.assertEqual(request_id, response.json()["request_id"])
        rows = [json.loads(record.getMessage()) for record in captured.records]
        return [row["event"] for row in rows if row["request_id"] == request_id]


class SettingsAndContextTests(unittest.TestCase):
    def test_live_configuration_rejects_invalid_destination_and_credentials(self):
        good = {"endpoint": "https://service.example.invalid:8443/v1/chat", "key": "fixture"}
        Settings(Path("unused"), mode="live", model="fixture", **good)
        for overrides in (
            {"endpoint": "https://service.example.invalid:bad/v1/chat"},
            {"endpoint": "https://service.example.invalid:65536/v1/chat"},
            {"endpoint": "https://service.example.invalid:0/v1/chat"},
            {"endpoint": "https://service.example.invalid/v1/chat?"},
            {"endpoint": "https://service.example.invalid/v1/chat#"},
            {"key": "fixture key"},
        ):
            with self.subTest(overrides=overrides), self.assertRaises(ValueError):
                Settings(Path("unused"), mode="live", model="fixture", **(good | overrides))

    def test_live_adapter_contract_with_isolated_http_transport(self):
        requests = []

        def provider(request):
            requests.append(request)
            return mock_response(request)

        with TemporaryDirectory() as directory:
            key = "synthetic-credential-for-test"
            settings = Settings(Path(directory) / "chat.db", mode="live", key=key,
                                model="synthetic-model", endpoint="https://service.example.invalid/v1/chat")
            self.assertNotIn(key, repr(settings))
            with TestClient(create_app(settings, transport=httpx.MockTransport(provider))) as client:
                account = {"name": "fixture", "password": PASSWORD}
                self.assertEqual(client.post("/api/auth/register", json=account).status_code, 201)
                token = client.post("/api/auth/login", json=account).json()["access_token"]
                result = client.post("/api/chat", json={"question": "fixture"},
                                     headers={"Authorization": "Bearer " + token})
                self.assertEqual(result.status_code, 200)
                self.assertNotIn(key, result.text)
                self.assertNotIn(key, client.get("/chat.js").text)
        self.assertEqual(len(requests), 1)
        self.assertEqual(str(requests[0].url), "https://service.example.invalid/v1/chat")
        self.assertEqual(json.loads(requests[0].content)["model"], "synthetic-model")
        self.assertEqual(requests[0].headers["authorization"], "Bearer " + key)

    def test_invalid_live_options_and_context_boundaries(self):
        with self.assertRaises(ValueError):
            Settings(Path("unused"), mode="live")
        with self.assertRaises(ValueError):
            Settings(Path("unused"), deadline=float("nan"))
        rows = [(1, "", "old question", "old answer"), (2, "", "q", "a")]
        self.assertEqual(len(build_messages("next", rows, history_chars=2)), 4)
        self.assertEqual(len(build_messages("next", rows, history_chars=1)), 2)
        self.assertEqual(len(build_messages("next", rows, recent=0)), 2)

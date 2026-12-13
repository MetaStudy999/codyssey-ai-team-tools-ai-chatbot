import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

import httpx
from fastapi.testclient import TestClient

from chatbot.app import create_app
from chatbot.settings import Settings
from chatbot.store import connect

TOKEN = "admin-overview-fixture-only-token-32chars"
PASSWORD = "admin-overview-fixture-password"


class AdminOverviewTests(unittest.TestCase):
    def setUp(self):
        tmp = self.enterContext(TemporaryDirectory())
        self.path = Path(tmp) / "admin.sqlite3"
        self.calls = []
        def provider(request):
            self.calls.append(request)
            raise AssertionError("overview must not call the provider")
        self.settings = Settings(self.path, admin_managed=True, admin_setup_token=TOKEN)
        self.client = self.enterContext(TestClient(create_app(self.settings, transport=httpx.MockTransport(provider))))
        self.accounts = {}
        for name in ("admin", "owner", "customer"):
            body = {"name": name, "password": PASSWORD}
            result = self.client.post("/api/auth/register", json=body)
            self.assertEqual(result.status_code, 201)
            login = self.client.post("/api/auth/login", json=body)
            self.assertEqual(login.status_code, 200)
            self.accounts[name] = (result.json()["user_id"], {"Authorization": "Bearer " + login.json()["access_token"]})
        self.admin = self.accounts["admin"][1]
        self.assertEqual(self.client.post("/api/admin/claim", headers=self.admin, json={"setup_token": TOKEN}).status_code, 200)
        self.assertEqual(self.client.post("/api/admin/stores", headers=self.admin,
                         json={"owner_user_id": self.accounts["owner"][0], "name": "Fixture store"}).status_code, 201)

    def test_server_authorization_and_safe_fields(self):
        c = self.client
        self.assertEqual(c.get("/api/admin/overview").status_code, 401)
        for role in ("owner","customer"):
            self.assertEqual(c.get("/api/admin/overview", headers=self.accounts[role][1]).status_code, 403)
        response = c.get("/api/admin/overview", headers=self.admin)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers["cache-control"], "no-store")
        self.assertNotIn(TOKEN, response.text)
        self.assertNotIn(PASSWORD, response.text)
        for forbidden in ("token_hash", "password", "api_key", "digest", "owner_user_id"):
            self.assertNotIn(forbidden, response.text)
        self.assertEqual(response.json()["metrics"]["users"], 3)
        self.assertEqual(response.json()["metrics"]["stores"], 1)
        self.assertEqual(response.json()["system"]["ai_connection"], "MOCK_MODE")
        self.assertIsNone(response.json()["metrics"]["ai_response_rate"])
        self.assertIsNone(response.json()["usage"]["cost"])
        self.assertEqual(len(self.calls), 0)

    def test_kst_aggregate_is_saved_pairs_not_attempt_rate(self):
        kst = timezone(timedelta(hours=9))
        today = datetime.now(kst).replace(hour=0, minute=0, second=0, microsecond=0)
        uid = self.accounts["customer"][0]
        def stamp(days, hours=1):
            return (today + timedelta(days=days, hours=hours)).astimezone(timezone.utc).isoformat()
        with connect(self.path) as db:
            for when in (stamp(-7), stamp(-6), stamp(-1), stamp(0), stamp(0, 2)):
                db.execute("INSERT INTO chats(user_id,created_at,question,answer) VALUES (?,?,?,?)",
                           (uid, when, "private fixture question", "private fixture answer"))
            db.execute("INSERT INTO live_call_reservations(user_id,created_at) VALUES (?,?)", (uid, stamp(0)))
            db.execute("INSERT INTO ai_access VALUES (?,1)", (uid,))
        res = self.client.get("/api/admin/overview", headers=self.admin)
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["timezone"], "Asia/Seoul")
        self.assertEqual([x["date"] for x in data["daily_saved_chats"]],
                         [(today.date()-timedelta(days=i)).isoformat() for i in range(6,-1,-1)])
        self.assertEqual([x["count"] for x in data["daily_saved_chats"]], [1,0,0,0,0,1,2])
        self.assertEqual(data["metrics"]["saved_chats_today"], 2)
        self.assertEqual(data["usage"]["attempts"], 1)
        self.assertEqual(data["usage"]["approved_users"], 1)
        self.assertIsNone(data["metrics"]["ai_response_rate"])
        self.assertNotIn("private fixture", res.text)
        self.assertEqual(len(self.calls), 0)

    def test_member_roles_and_live_mode_no_external_probe(self):
        r = self.client.get("/api/admin/users", headers=self.admin)
        self.assertEqual({u["name"]:u["role"] for u in r.json()["users"]},
                         {"admin":"system_admin","owner":"store_owner","customer":"customer"})
        settings = Settings(self.path, mode="live", endpoint="https://api.openai.com/v1/chat/completions",
                            model="gpt-6-luna", key="fixture-key-not-real", live_max_calls=3,
                            admin_managed=True, admin_setup_token=TOKEN)
        def provider(request):
            raise AssertionError("no paid probe")
        with TestClient(create_app(settings, transport=httpx.MockTransport(provider))) as live:
            result = live.get("/api/admin/overview", headers=self.admin)
            self.assertEqual(result.status_code, 200)
            self.assertEqual(result.json()["system"]["ai_connection"], "NOT_CHECKED")
            self.assertEqual(result.json()["usage"]["cap"], 3)
            self.assertNotIn("fixture-key-not-real", result.text)
        with TestClient(create_app(Settings(self.path))) as disabled:
            self.assertEqual(disabled.get("/api/admin/overview", headers=self.admin).status_code, 403)
        self.assertEqual(self.client.post("/api/auth/logout", headers=self.admin).status_code, 204)
        self.assertEqual(self.client.get("/api/admin/overview", headers=self.admin).status_code, 401)

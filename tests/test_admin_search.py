"""Operational searches use synthetic data only, never the Railway database."""

import hashlib
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import time
import unittest

from fastapi.testclient import TestClient

from chatbot.admin_search import PRESETS, open_readonly
from chatbot.app import create_app
from chatbot.auth import Auth
from chatbot.settings import Settings
from chatbot.store import connect


class AdminSearchTests(unittest.TestCase):
    def setUp(self):
        tmp = self.enterContext(TemporaryDirectory())
        self.path = Path(tmp) / "search.sqlite3"
        self.client = self.enterContext(TestClient(create_app(Settings(
            self.path, admin_managed=True
        ))))
        self.headers = {}
        self.tokens = {}
        now = time.time()
        stamp = "2026-12-17T16:00:00+00:00"
        roles = ["super_admin", "system_admin", "customer", "store_owner", "pending", "expired"]
        with connect(self.path) as db:
            for uid, role in enumerate(roles, 1):
                token = "fixture-only-admin-search-token-" + role
                self.tokens[role] = token
                self.headers[role] = {"Authorization": "Bearer " + token}
                db.execute("INSERT INTO users VALUES (?,?)", (uid, "private-" + role))
                db.execute("INSERT INTO member_accounts(user_id,role,status) VALUES (?,?,?)",
                           (uid, "customer" if role in {"pending", "expired"} else role,
                            "pending" if role == "pending" else "approved"))
                db.execute("INSERT INTO sessions VALUES (?,?,?)",
                           (Auth._token_hash(token), uid, now - 1 if role == "expired" else now + 3600))
                db.execute("INSERT INTO browser_sessions VALUES (?,?,?,?)",
                           (Auth._token_hash(token), now, now + 7200, now))
            db.execute("INSERT INTO stores(id,owner_user_id,name) VALUES (1,4,?)",
                       ("<script>fixture</script>",))
            db.execute("INSERT INTO member_requests(user_id,requested_role,store_id,state,created_at) "
                       "VALUES (5,'customer',1,'pending',?)", (stamp,))
            db.execute("INSERT INTO chats(user_id,created_at,question,answer) VALUES (3,?,?,?)",
                       (stamp, "private-chat-question", "private-chat-answer"))
            for kind in ("order", "reservation"):
                db.execute("INSERT INTO store_requests(store_id,user_id,request_key,kind,state,"
                           "payload,snapshot,created_at,updated_at) VALUES (1,3,?,?,'pending',?,?,?,?)",
                           (kind, kind, "private-payload", "private-snapshot", stamp, stamp))
            db.execute("INSERT INTO live_call_reservations(user_id,created_at) VALUES (3,?)", (stamp,))
            db.execute("INSERT INTO ai_access VALUES (3,1)")
            db.execute("INSERT INTO member_audit(actor_id,target_id,action,previous,current,reason,"
                       "request_id,created_at) VALUES (1,5,'approve',?,?,?,?,?)",
                       ("private-previous", "private-current", "private-reason", "private-id", stamp))
        self.url = "/api/admin/data-search"
        self.admin = self.headers["super_admin"]

    def test_all_ten_queries_and_database_unchanged(self):
        before = hashlib.sha256(self.path.read_bytes()).hexdigest()
        catalog = self.client.get(self.url, headers=self.admin)
        self.assertEqual(catalog.status_code, 200)
        self.assertEqual(len(catalog.json()["presets"]), 10)
        for preset in PRESETS:
            with self.subTest(preset=preset):
                res = self.client.get(self.url, params={"preset": preset}, headers=self.admin)
                self.assertEqual(res.status_code, 200)
                self.assertEqual(res.headers["cache-control"], "no-store")
                data = res.json()
                self.assertGreater(len(data["rows"]), 0)
                self.assertLessEqual(len(data["rows"]), data["limit"])
                self.assertTrue(data["sql"].startswith("SELECT"))
                self.assertNotIn("private-", res.text)
                self.assertNotIn("token_hash", res.text)
                self.assertNotIn("password", res.text)
        daily = self.client.get(self.url, params={"preset":"daily_chats"}, headers=self.admin).json()
        self.assertEqual(daily["rows"], [["2026-12-18", 1]])
        self.assertEqual(hashlib.sha256(self.path.read_bytes()).hexdigest(), before)

    def test_roles_and_disabled_admin_mode(self):
        for route in (self.url, self.url + "/page"):
            self.assertEqual(self.client.get(route).status_code, 401)
            for role in ("customer", "store_owner", "pending", "expired"):
                with self.subTest(role=role, route=route):
                    self.assertEqual(self.client.get(route, headers=self.headers[role]).status_code,
                                     401 if role == "expired" else 403)
        headers = self.headers["system_admin"]
        data = self.client.get(self.url, headers=headers).json()
        self.assertEqual({p["id"] for p in data["presets"]}, {"members_by_role", "daily_chats"})
        for preset in PRESETS:
            self.assertEqual(self.client.get(self.url, params={"preset":preset}, headers=headers).status_code,
                             200 if PRESETS[preset].aggregate else 403)
        with TestClient(create_app(Settings(self.path))) as disabled:
            self.assertEqual(disabled.get(self.url, headers=self.admin).status_code, 403)

    def test_injection_and_method_rejected(self):
        for query in ("?preset=DROP%20TABLE%20users", "?preset=stores%27%3BDELETE%20FROM%20stores",
                      "?preset=stores&sql=DELETE", "?preset=stores&preset=ai_access"):
            self.assertEqual(self.client.get(self.url + query, headers=self.admin).status_code, 400)
        self.assertEqual(self.client.post(self.url, headers=self.admin, json={"sql":"DELETE"}).status_code, 405)
        db = open_readonly(self.path)
        try:
            self.assertEqual(db.execute("PRAGMA query_only").fetchone(), (1,))
            with self.assertRaises(sqlite3.OperationalError):
                db.execute("DELETE FROM stores")
            db.execute("PRAGMA query_only=OFF")
            with self.assertRaises(sqlite3.OperationalError):
                db.execute("DELETE FROM stores")
        finally:
            db.close()

    def test_page_cookie_and_escaping(self):
        before = hashlib.sha256(self.path.read_bytes()).hexdigest()
        page = self.client.get(self.url + "/page?preset=stores", headers={
            "Cookie": "b71_session=" + self.tokens["super_admin"],
            "X-B71-Activity": "1",
        })
        self.assertEqual(page.status_code, 200)
        self.assertIn("상황별 검색", page.text)
        self.assertIn("매장명", page.text)
        self.assertIn("&lt;script&gt;fixture&lt;/script&gt;", page.text)
        self.assertNotIn("<script>", page.text)
        self.assertIn("script-src 'self'", page.headers["content-security-policy"])
        self.assertEqual(self.client.get("/admin-data-search.css").status_code, 200)
        self.assertEqual(hashlib.sha256(self.path.read_bytes()).hexdigest(), before)

    def test_limit_and_no_new_database(self):
        with connect(self.path) as db:
            db.executemany("INSERT INTO live_call_reservations(user_id,created_at) VALUES (?,?)",
                           [(3, "2026-12-18") for _ in range(120)])
            db.executemany("INSERT INTO users(name) VALUES (?)", [(f"fixture-{i}",) for i in range(105)])
            db.execute("INSERT INTO ai_access SELECT id,1 FROM users WHERE id>6")
        res = self.client.get(self.url + "?preset=ai_access", headers=self.admin)
        self.assertEqual(len(res.json()["rows"]), 100)
        missing = self.path.parent / "missing.sqlite3"
        with self.assertRaises(sqlite3.OperationalError):
            open_readonly(missing)
        self.assertFalse(missing.exists())

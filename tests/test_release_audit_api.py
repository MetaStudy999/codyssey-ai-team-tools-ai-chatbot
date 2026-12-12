"""Additional release acceptance checks on the unmodified P05 product."""
import importlib.util
import os
import sqlite3
import unittest
import uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory

from fastapi.testclient import TestClient

from chatbot.app import create_app
from chatbot.settings import Settings
from chatbot.store import connect, initialize

TOKEN = "release-audit-synthetic-setup-token-32chars"
PASSWORD = "release-audit-synthetic-password"


class ReleaseAuditTests(unittest.TestCase):
    def setUp(self):
        root = self.enterContext(TemporaryDirectory())
        self.path = Path(root) / "audit.sqlite3"
        self.c = self.enterContext(TestClient(create_app(Settings(self.path, admin_managed=True,
                                   admin_setup_token=TOKEN)), raise_server_exceptions=False))
        self.accounts = {}
        for name in ("admin", "owner", "customer", "other"):
            body = {"name": name, "password": PASSWORD}
            r = self.c.post("/api/auth/register", json=body)
            self.assertEqual(r.status_code, 201)
            login = self.c.post("/api/auth/login", json=body)
            self.assertEqual(login.status_code, 200)
            self.accounts[name] = (r.json()["user_id"], {"Authorization": "Bearer " + login.json()["access_token"]})
        self.admin = self.accounts["admin"][1]
        self.owner = self.accounts["owner"][1]
        self.customer = self.accounts["customer"][1]
        self.assertEqual(self.c.post("/api/admin/claim", headers=self.admin, json={"setup_token": TOKEN}).status_code, 200)
        r = self.c.post("/api/admin/stores", headers=self.admin, json={"owner_user_id":self.accounts["owner"][0],"name":"Audit store"})
        self.assertEqual(r.status_code, 201)
        self.sid = r.json()["store_id"]

    def test_restricted_routes_and_bearer_only(self):
        checks = [
            ("GET","/api/admin/overview",None),("GET","/api/admin/users",None),
            ("GET","/api/admin/stores",None),("GET","/api/owner/store",None),
            ("GET","/api/owner/catalog",None),("GET","/api/owner/requests",None),
            ("GET","/api/owner/activity",None),("PUT","/api/owner/catalog",{"revision":0}),
            ("PUT","/api/owner/requests/1",{"state":"accepted"}),
            ("POST","/api/admin/limit",{"cap":0}),
            ("POST","/api/admin/stores",{"owner_user_id":self.accounts["other"][0],"name":"Other"})
        ]
        for method,url,body in checks:
            with self.subTest(method=method,url=url):
                for headers,expected in (({},401),(self.customer,403)):
                    r = self.c.request(method,url,headers=headers,json=body)
                    self.assertEqual(r.status_code,expected)
                    self.assertEqual(r.headers.get("cache-control"),"no-store")
                    self.assertNotIn(TOKEN,r.text)
                    self.assertNotIn(PASSWORD,r.text)
        token=self.admin["Authorization"].split()[1]
        self.assertEqual(self.c.get("/api/admin/overview",headers={"Cookie":"session="+token}).status_code,401)
        self.assertEqual(self.c.get("/api/admin/overview",headers={"Authorization":"Bearer "+token+"x"}).status_code,401)
        for name in ("admin","owner","customer"):
            self.assertEqual(self.c.get("/api/me",headers=self.accounts[name][1]).status_code,200)

    def test_concurrent_order_replay_is_one_database_record(self):
        r=self.c.put("/api/owner/catalog",headers=self.owner,json={"revision":0,"menu":[{"id":"coffee","name":"Coffee","price":2000}]})
        self.assertEqual(r.status_code,200,r.text)
        key=str(uuid.uuid4())
        body={"kind":"order","request_key":key,"menu_id":"coffee","quantity":2,"expected_price":2000}
        url=f"/api/stores/{self.sid}/requests"
        def send(_):
            return self.c.post(url,headers=self.customer,json=body)
        with ThreadPoolExecutor(max_workers=4) as pool:
            responses=list(pool.map(send,range(4)))
        self.assertEqual([r.status_code for r in responses],[201]*4)
        self.assertEqual(len({r.json()["id"] for r in responses}),1)
        with connect(self.path) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM store_requests").fetchone()[0],1)
        self.assertEqual(self.c.get("/api/owner/activity",headers=self.owner).json()["orders_today"],1)

    def test_large_admin_cursor_is_client_error(self):
        r=self.c.get("/api/admin/users?after="+str(2**63),headers=self.admin)
        self.assertEqual(r.status_code,422,"Admin cursor must be bounded to SQLite integer range")

    def test_large_admin_target_is_client_error(self):
        r=self.c.post("/api/admin/users/"+str(2**63)+"/approval",headers=self.admin,json={"allowed":True})
        self.assertEqual(r.status_code,422,"Admin target must be bounded to SQLite integer range")

    def test_actual_legacy_schema_upgrade_preserves_records(self):
        legacy_file=os.environ.get("B71_LEGACY_STORE")
        self.assertTrue(legacy_file,"Pinned legacy schema must be provided")
        spec=importlib.util.spec_from_file_location("b71_legacy_store",legacy_file)
        module=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        path=self.path.with_name("legacy.sqlite3")
        module.initialize(path)
        with module.connect(path) as db:
            uid=db.execute("INSERT INTO users(name) VALUES ('legacy user')").lastrowid
            db.execute("INSERT INTO chats(user_id,created_at,question,answer) VALUES (?,?,?,?)",
                       (uid,"2026-12-12T00:00:00+00:00","legacy question","legacy answer"))
            db.execute("INSERT INTO stores(owner_user_id,name) VALUES (?,?)",(uid,"Legacy store"))
        initialize(path)
        initialize(path)
        with connect(path) as db:
            self.assertEqual(db.execute("SELECT name FROM users").fetchall(),[("legacy user",)])
            self.assertEqual(db.execute("SELECT question,answer FROM chats").fetchall(),[("legacy question","legacy answer")])
            self.assertEqual(db.execute("SELECT name FROM stores").fetchall(),[("Legacy store",)])
            self.assertEqual(db.execute("PRAGMA integrity_check").fetchone()[0],"ok")
            self.assertEqual(db.execute("PRAGMA foreign_key_check").fetchall(),[])
            for table in ("store_catalogs","store_chat_context","store_requests"):
                self.assertEqual(db.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0],0)

    def test_admin_boundary_and_normal_approval(self):
        for cursor in (-1,2**63,10**40):
            self.assertEqual(self.c.get("/api/admin/users?after="+str(cursor),headers=self.admin).status_code,422)
        result=self.c.get("/api/admin/users?after="+str(2**63-1),headers=self.admin)
        self.assertEqual(result.status_code,200)
        self.assertEqual(result.json()["users"],[])
        for target in (0,-1,2**63,10**40):
            self.assertEqual(self.c.post(f"/api/admin/users/{target}/approval",headers=self.admin,json={"allowed":True}).status_code,422)
        uid=self.accounts["customer"][0]
        r=self.c.post(f"/api/admin/users/{uid}/approval",headers=self.admin,json={"allowed":True})
        self.assertEqual(r.status_code,200)
        self.assertTrue(r.json()["live_allowed"])
        self.assertEqual(self.c.post(f"/api/admin/users/{2**63-1}/approval",headers=self.admin,json={"allowed":True}).status_code,404)

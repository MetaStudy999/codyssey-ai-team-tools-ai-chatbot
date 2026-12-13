import sqlite3
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from fastapi.testclient import TestClient
from chatbot.app import create_app
from chatbot.settings import Settings
from chatbot.store import connect, initialize

TOKEN = "synthetic-store-setup-token-only-32chars"
PASSWORD = "synthetic-store-password"


class StoreAccessTests(unittest.TestCase):
    def setUp(self):
        self.tmp = self.enterContext(TemporaryDirectory())
        self.path = Path(self.tmp) / "test.db"
        self.settings = Settings(db_path=self.path, admin_managed=True, admin_setup_token=TOKEN)
        self.c = self.enterContext(TestClient(create_app(self.settings)))
        self.admin, self.admin_id = self.account("admin")
        self.one, self.one_id = self.account("owner-one")
        self.two, self.two_id = self.account("owner-two")
        self.customer, self.customer_id = self.account("customer")
        self.assertEqual(self.c.post("/api/admin/claim", headers=self.admin,
                                    json={"setup_token": TOKEN}).status_code, 200)

    def account(self, name):
        body = {"name": name, "password": PASSWORD}
        r = self.c.post("/api/auth/register", json=body)
        self.assertEqual(r.status_code, 201)
        uid = r.json()["user_id"]
        login = self.c.post("/api/auth/login", json=body)
        self.assertEqual(login.status_code, 200)
        return {"Authorization": "Bearer " + login.json()["access_token"]}, uid

    def assign(self, uid, name="매장"):
        return self.c.post("/api/admin/stores", headers=self.admin,
                           json={"owner_user_id": uid, "name": name, "description": "공개 정보"})

    def test_customer_cannot_self_promote_or_access_owner_admin(self):
        c = self.c
        self.assertEqual(c.get("/api/me", headers=self.customer).json()["role"], "customer")
        self.assertEqual(c.get("/api/admin/stores").status_code, 401)
        self.assertEqual(c.get("/api/stores").status_code, 401)
        self.assertEqual(c.get("/api/admin/stores", headers=self.customer).status_code, 403)
        self.assertEqual(c.post("/api/admin/stores", headers=self.customer,
                                json={"owner_user_id": self.customer_id, "name": "X"}).status_code, 403)
        self.assertEqual(c.get("/api/owner/store", headers=self.customer).status_code, 403)
        self.assertEqual(c.put("/api/owner/store", headers=self.customer,
                               json={"name": "X"}).status_code, 403)

    def test_assignment_and_distinct_roles(self):
        c = self.c
        r = self.assign(self.one_id, "첫 매장")
        self.assertEqual(r.status_code, 201)
        sid = r.json()["store_id"]
        owner = c.get("/api/me", headers=self.one).json()
        self.assertEqual((owner["role"], owner["store_id"], owner["is_admin"]), ("store_owner", sid, False))
        a = c.get("/api/me", headers=self.admin).json()
        self.assertEqual((a["role"], a["store_id"], a["is_admin"]), ("system_admin", None, True))
        self.assertEqual(self.assign(self.one_id).status_code, 409)
        self.assertEqual(self.assign(self.admin_id).status_code, 409)
        self.assertEqual(self.assign(999999).status_code, 404)
        self.assertEqual(c.get("/api/owner/store", headers=self.admin).status_code, 403)
        self.assertEqual(c.get("/api/admin/stores", headers=self.one).status_code, 403)

    def test_owner_isolation_and_public_fields(self):
        c = self.c
        sid1 = self.assign(self.one_id, "첫 매장").json()["store_id"]
        sid2 = self.assign(self.two_id, "둘째 매장").json()["store_id"]
        self.assertEqual(c.get("/api/owner/store", headers=self.one).json()["store_id"], sid1)
        self.assertEqual(c.put("/api/owner/store", headers=self.one,
                               json={"name": "변경", "description": "설명", "store_id": sid2}).status_code, 422)
        self.assertEqual(c.put("/api/owner/store", headers=self.one,
                               json={"name": "변경", "owner_user_id": self.two_id}).status_code, 422)
        self.assertEqual(c.put("/api/owner/store", headers=self.one,
                               json={"name": "새 이름", "description": "새 설명"}).status_code, 200)
        self.assertEqual(c.get("/api/owner/store", headers=self.two).json()["name"], "둘째 매장")
        rows = c.get("/api/stores", headers=self.customer).json()["stores"]
        self.assertEqual({r["store_id"]: r["name"] for r in rows}, {sid1: "새 이름", sid2: "둘째 매장"})
        self.assertTrue(all(set(r) == {"store_id", "name", "description"} for r in rows))
        admin_rows = c.get("/api/admin/stores", headers=self.admin).json()["stores"]
        self.assertEqual({r["owner_user_id"] for r in admin_rows}, {self.one_id, self.two_id})

    def test_validation_and_logout(self):
        c = self.c
        self.assertEqual(self.assign(self.one_id, "   ").status_code, 422)
        self.assertEqual(self.assign(self.one_id, "a" * 101).status_code, 422)
        self.assertEqual(c.post("/api/admin/stores", headers=self.admin,
                               json={"owner_user_id": True, "name": "X"}).status_code, 422)
        self.assertEqual(self.assign(self.one_id).status_code, 201)
        self.assertEqual(c.get("/api/stores?after=-1", headers=self.one).status_code, 422)
        self.assertEqual(c.post("/api/auth/logout", headers=self.one).status_code, 204)
        self.assertEqual(c.get("/api/owner/store", headers=self.one).status_code, 401)

    def test_existing_schema_reinitialize_and_persistence(self):
        self.assertEqual(self.assign(self.one_id, "저장 매장").status_code, 201)
        initialize(self.path)
        self.assertEqual(self.c.get("/api/owner/store", headers=self.one).json()["name"], "저장 매장")
        with connect(self.path) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM users").fetchone()[0], 4)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM stores").fetchone()[0], 1)
            with self.assertRaises(sqlite3.IntegrityError):
                db.execute("INSERT INTO stores(owner_user_id,name) VALUES (?,?)", (self.one_id, "중복"))
        with TestClient(create_app(Settings(db_path=self.path))) as disabled:
            self.assertEqual(disabled.get("/api/owner/store", headers=self.one).status_code, 403)
            self.assertEqual(disabled.get("/api/me", headers=self.one).json()["role"], "customer")


if __name__ == "__main__":
    unittest.main()

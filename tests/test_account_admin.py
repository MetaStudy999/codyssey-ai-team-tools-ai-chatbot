import json
import os
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import httpx
from fastapi.testclient import TestClient
from chatbot.app import create_app
from chatbot.settings import Settings

TOKEN = "synthetic-fixture-only-setup-token-32chars"
PASSWORD = "synthetic-fixture-password"
class AdminTests(unittest.TestCase):
    def setUp(self):
        self.tmp = self.enterContext(TemporaryDirectory())
        self.path = Path(self.tmp) / "admin.db"
        self.calls = []
        self.env = dict(AI_MODE="live", AI_API_URL="https://api.openai.com/v1/chat/completions",
                        AI_MODEL="gpt-6-luna", AI_API_KEY="fixture-only", AI_LIVE_APPROVED="YES",
                        AI_LIVE_MAX_CALLS="3", CHAT_ADMIN_MANAGED="YES", CHAT_ADMIN_SETUP_TOKEN=TOKEN,
                        CHAT_DB_PATH=str(self.path))
    def client(self, **overrides):
        with patch.dict(os.environ, {**self.env, **overrides}, clear=True):
            s = Settings.from_env()
        def fixture(request):
            self.calls.append(json.loads(request.content))
            return httpx.Response(200, json={"choices":[{"message":{"content":"fixture"}}]})
        return TestClient(create_app(s, transport=httpx.MockTransport(fixture)))
    def account(self, c, name, register=True):
        body={"name":name,"password":PASSWORD}
        if register:
            r=c.post("/api/auth/register",json=body)
            self.assertEqual(r.status_code,201)
        r=c.post("/api/auth/login",json=body)
        self.assertEqual(r.status_code,200)
        h={"Authorization":"Bearer "+r.json()["access_token"]}
        profile=c.get("/api/me",headers=h).json()
        self.assertEqual(profile["name"],name)
        return h,profile["user_id"]
    def test_profile_and_exclusive_claim(self):
        with self.client() as c:
            h,u=self.account(c,"owner")
            other,v=self.account(c,"other")
            self.assertEqual(c.get("/api/me").status_code,401)
            self.assertEqual(c.get("/api/admin/users",headers=h).status_code,403)
            self.assertEqual(c.post("/api/admin/claim",headers=h,json={"setup_token":"wrong"}).status_code,403)
            self.assertEqual(c.post("/api/admin/claim",headers=h,json={"setup_token":TOKEN}).status_code,200)
            self.assertEqual(c.post("/api/admin/claim",headers=other,json={"setup_token":TOKEN}).status_code,409)
            p=c.get("/api/me",headers=h).json()
            self.assertTrue(p["is_admin"])
            self.assertFalse(p["live_allowed"])
            self.assertFalse(p["setup_available"])
            self.assertFalse(c.get("/api/me",headers=other).json()["is_admin"])
            self.assertEqual(c.get("/api/admin/users",headers=other).status_code,403)
            self.assertNotIn(TOKEN,c.get("/api/admin/users",headers=h).text)
            self.assertNotIn(PASSWORD,c.get("/api/admin/users",headers=h).text)
            self.assertEqual(c.post("/api/admin/users/"+str(v)+"/approval",headers=other,json={"allowed":True}).status_code,403)
    def test_grant_revoke_and_durable_limit(self):
        with self.client() as c:
            h,u=self.account(c,"owner")
            other,v=self.account(c,"member")
            self.assertEqual(c.post("/api/admin/claim",headers=h,json={"setup_token":TOKEN}).status_code,200)
            ask=lambda hdr: c.post("/api/chat",headers=hdr,json={"question":"hello"})
            self.assertEqual(ask(other).status_code,403)
            self.assertEqual(c.post(f"/api/admin/users/{v}/approval",headers=h,json={"allowed":True}).status_code,200)
            self.assertEqual(c.post("/api/admin/limit",headers=other,json={"cap":3}).status_code,403)
            self.assertEqual(c.post("/api/admin/limit",headers=h,json={"cap":4}).status_code,422)
            self.assertEqual(c.post("/api/admin/limit",headers=h,json={"cap":2}).status_code,200)
            self.assertEqual(ask(other).status_code,200)
            self.assertEqual(c.post(f"/api/admin/users/{v}/approval",headers=h,json={"allowed":False}).status_code,200)
            self.assertEqual(ask(other).status_code,403)
            self.assertEqual(c.post(f"/api/admin/users/{v}/approval",headers=h,json={"allowed":True}).status_code,200)
        with self.client(CHAT_ADMIN_SETUP_TOKEN="") as c:
            h,u=self.account(c,"owner",False)
            other,v=self.account(c,"member",False)
            self.assertTrue(c.get("/api/me",headers=h).json()["is_admin"])
            self.assertEqual(c.get("/api/admin/users",headers=h).json()["cap"],2)
            self.assertEqual(c.post("/api/chat",headers=other,json={"question":"second"}).status_code,200)
            self.assertEqual(c.post("/api/chat",headers=other,json={"question":"third"}).status_code,429)
            self.assertEqual(len(self.calls),2)
            self.assertEqual(c.get("/api/admin/users",headers=h).json()["used"],2)
    def test_mock_and_invalid_config(self):
        with patch.dict(os.environ,{"CHAT_DB_PATH":str(self.path)},clear=True):
            s=Settings.from_env()
        with TestClient(create_app(s)) as c:
            h,u=self.account(c,"ordinary")
            self.assertEqual(c.post("/api/admin/claim",headers=h,json={"setup_token":TOKEN}).status_code,403)
            self.assertEqual(c.post("/api/chat",headers=h,json={"question":"mock"}).status_code,200)
        with patch.dict(os.environ,{**self.env,"CHAT_ADMIN_SETUP_TOKEN":"short"},clear=True):
            with self.assertRaises(ValueError): Settings.from_env()
if __name__=="__main__": unittest.main()

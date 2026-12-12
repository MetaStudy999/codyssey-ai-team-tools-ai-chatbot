import json
import os
import sqlite3
import unittest
import uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import httpx
from fastapi.testclient import TestClient
from chatbot.app import create_app
from chatbot.settings import Settings
from chatbot.store import initialize, connect, reserve_live_call


class GuardTests(unittest.TestCase):
    def setUp(self):
        self.root = self.enterContext(TemporaryDirectory())
        self.path = Path(self.root) / "guard.db"
        self.calls = []
        self.env = dict(AI_MODE="live", AI_API_URL="https://api.openai.com/v1/chat/completions",
                        AI_MODEL="gpt-6-luna", AI_API_KEY="fixture-only",
                        AI_LIVE_APPROVED="YES", AI_LIVE_MAX_CALLS="2", AI_LIVE_USER_IDS="1",
                        CHAT_DB_PATH=str(self.path))
        self.password = "synthetic-guard-password"

    def settings(self):
        with patch.dict(os.environ, self.env, clear=True):
            return Settings.from_env()

    def fixture(self, request):
        p = json.loads(request.content)
        self.calls.append(p)
        self.assertEqual(p["max_completion_tokens"], 256)
        self.assertEqual(p["reasoning_effort"], "none")
        if p["messages"][-1]["content"] == "fail":
            return httpx.Response(503)
        return httpx.Response(200, json={"choices":[{"message":{"content":"fixture reply"}}]})

    def client(self):
        return TestClient(create_app(self.settings(), transport=httpx.MockTransport(self.fixture)))

    def account(self, c, name, register=True):
        body = {"name":name,"password":self.password}
        if register:
            self.assertEqual(c.post("/api/auth/register", json=body).status_code, 201)
        r = c.post("/api/auth/login", json=body)
        self.assertEqual(r.status_code, 200)
        return {"Authorization":"Bearer " + r.json()["access_token"]}

    def test_explicit_approval_required_and_exact_provider(self):
        for key, val in [("AI_LIVE_APPROVED","NO"), ("AI_LIVE_MAX_CALLS","0"),
                         ("AI_LIVE_MAX_CALLS","101"), ("AI_LIVE_USER_IDS",""),
                         ("AI_API_URL","https://example.invalid"), ("AI_MODEL","other")]:
            with self.subTest(key=key,val=val), patch.dict(os.environ, {**self.env,key:val}, clear=True):
                with self.assertRaises(ValueError): Settings.from_env()

    def test_access_attempt_cap_failure_replay_and_restart(self):
        submission = str(uuid.uuid4())
        with self.client() as c:
            owner = self.account(c,"owner")
            other = self.account(c,"other")
            self.assertEqual(c.post("/api/chat",headers=other,json={"question":"no"}).status_code,403)
            self.assertEqual(len(self.calls),0)
            self.assertEqual(c.post("/api/chat",headers=owner,json={"question":"yes","submission_id":submission}).status_code,200)
            self.assertEqual(c.post("/api/chat",headers=owner,json={"question":"fail"}).status_code,502)
            self.assertEqual(len(self.calls),2)
            self.assertEqual(c.post("/api/chat",headers=owner,json={"question":"third"}).status_code,429)
            self.assertEqual(c.post("/api/chat",headers=owner,json={"question":"yes","submission_id":submission}).status_code,200)
        with self.client() as c:
            owner = self.account(c,"owner",False)
            self.assertEqual(c.post("/api/chat",headers=owner,json={"question":"after restart"}).status_code,429)
            self.assertEqual(len(c.get("/api/me/chats",headers=owner).json()),1)
        self.assertEqual(len(self.calls),2)

    def test_atomic_reservation(self):
        initialize(self.path)
        with connect(self.path) as db:
            db.execute("INSERT INTO users(id,name) VALUES (1,'owner')")
        with ThreadPoolExecutor(max_workers=8) as pool:
            results=list(pool.map(lambda _:reserve_live_call(self.path,1,2),range(12)))
        self.assertEqual(sum(results),2)
        with sqlite3.connect(self.path) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM live_call_reservations").fetchone()[0],2)

    def test_input_bound(self):
        with self.client() as c:
            h=self.account(c,"owner")
            r=c.post("/api/chat",headers=h,json={"question":"😀"*2000})
            self.assertEqual(r.status_code,422)
            self.assertEqual(len(self.calls),0)

if __name__ == "__main__":
    unittest.main()

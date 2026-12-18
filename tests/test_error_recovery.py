"""Reproduce real SQLite faults in a disposable DB without external AI."""
import json
import os
import sqlite3
import subprocess
import sys
import unittest
import uuid
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

from fastapi.testclient import TestClient

from chatbot.app import create_app
from chatbot.http_support import LOG
from chatbot.settings import Settings
from chatbot.store import connect

ROOT = Path(__file__).resolve().parents[1]
PARENT = "d94c680ea2e0ebefd6aa83fdf84c6b09f7ec237d"


class ErrorRecoveryTests(unittest.TestCase):
    def setUp(self):
        temp = self.enterContext(TemporaryDirectory())
        self.path = Path(temp) / "synthetic.sqlite3"
        self.client = self.enterContext(
            TestClient(create_app(Settings(self.path, fallback_enabled=True)))
        )
        self.credentials = {
            "name": "fixture-only",
            "password": "fixture-password-only",
        }
        self.assertEqual(
            self.client.post("/api/auth/register", json=self.credentials)
            .status_code, 201
        )
        response = self.client.post("/api/auth/login", json=self.credentials)
        self.assertEqual(response.status_code, 200)
        self.headers = {
            "Authorization": "Bearer " + response.json()["access_token"]
        }

    def assert_error(self, response, captured, name, category, stage=None):
        self.assertEqual(response.status_code, 503)
        body = response.json()
        self.assertEqual(body["detail"], "DB_UNAVAILABLE")
        self.assertEqual(response.headers["X-Request-ID"], body["request_id"])
        self.assertEqual(response.headers["Cache-Control"], "no-store")
        self.assertIn("Content-Security-Policy", response.headers)
        events = [json.loads(record.getMessage()) for record in captured.records]
        related = [e for e in events if e["request_id"] == body["request_id"]]
        failure = [e for e in related if e["event"] == name]
        self.assertEqual(len(failure), 1, related)
        self.assertEqual(failure[0]["db_error_kind"], category)
        self.assertIsInstance(failure[0]["sqlite_error_code"], int)
        if stage:
            self.assertEqual(failure[0]["stage"], stage)
        self.assertTrue(any(e["event"] == "request_finished" and
                            e["status"] == 503 for e in related))
        self.assertFalse(any(e["event"] == "db_save_success" for e in related))
        self.assertNotIn(self.credentials["password"], str(related))
        self.assertNotIn(self.headers["Authorization"].split()[1], str(related))
        self.assertNotIn("database is locked", str(related))
        self.assertNotIn("synthetic-private-question", str(related))
        self.assertNotIn("fixture-secret-trigger", str(related))
        return failure[0]

    def ask(self, body):
        return self.client.post("/api/chat", headers=self.headers, json=body)

    def assert_clean(self, count):
        with connect(self.path) as db:
            self.assertEqual(db.execute("SELECT count(*) FROM chats")
                             .fetchone(), (count,))
            self.assertEqual(db.execute("SELECT count(*) FROM chat_submissions")
                             .fetchone(), (count,))
            self.assertEqual(db.execute("PRAGMA integrity_check").fetchone(),
                             ("ok",))
            self.assertEqual(db.execute("PRAGMA foreign_key_check").fetchall(),
                             [])
            self.assertEqual(db.execute(
                "SELECT count(*) FROM live_call_reservations"
            ).fetchone(), (0,))

    def test_real_write_lock_503_and_explicit_recovery(self):
        body = {"question": "synthetic-private-question",
                "submission_id": str(uuid.uuid4())}
        # A separate real connection reserves SQLite's single writer.
        with closing(sqlite3.connect(self.path)) as blocker:
            blocker.execute("BEGIN IMMEDIATE")
            try:
                with self.assertLogs(LOG, level="INFO") as captured:
                    failure = self.ask(body)
                event = self.assert_error(
                    failure, captured, "db_save_failure", "BUSY"
                )
                self.assertEqual(event["sqlite_error_code"] & 255,
                                 sqlite3.SQLITE_BUSY)
            finally:
                blocker.rollback()
        self.assert_clean(0)
        recovered = self.ask(body)
        self.assertEqual(recovered.status_code, 200)
        self.assertEqual(recovered.json()["response_source"], "automatic")
        replay = self.ask(body)
        self.assertEqual(replay.json()["chat_id"], recovered.json()["chat_id"])
        self.assert_clean(1)

    def test_constraint_failure_is_not_mislabeled_as_lock(self):
        body = {"question": "synthetic-private-question",
                "submission_id": str(uuid.uuid4())}
        with connect(self.path) as db:
            db.execute(
                "CREATE TRIGGER fixture_abort BEFORE INSERT ON chat_submissions "
                "BEGIN SELECT RAISE(ABORT, 'fixture-secret-trigger'); END;"
            )
        with self.assertLogs(LOG, level="INFO") as captured:
            failed = self.ask(body)
        event = self.assert_error(failed, captured, "db_save_failure",
                                  "CONSTRAINT")
        self.assertEqual(event["sqlite_error_code"] & 255,
                         sqlite3.SQLITE_CONSTRAINT)
        self.assert_clean(0)
        with connect(self.path) as db:
            db.execute("DROP TRIGGER fixture_abort")
        self.assertEqual(self.ask(body).status_code, 200)
        self.assert_clean(1)

    def test_route_read_lock_returns_503_with_request_id(self):
        with closing(sqlite3.connect(self.path)) as blocker:
            blocker.execute("BEGIN EXCLUSIVE")
            try:
                with self.assertLogs(LOG, level="INFO") as captured:
                    failure = self.client.get("/api/me", headers=self.headers)
                self.assert_error(
                    failure, captured, "db_failure", "BUSY", "route"
                )
            finally:
                blocker.rollback()
        self.assertEqual(self.client.get("/api/me", headers=self.headers)
                         .status_code, 200)

    def test_cookie_session_read_lock_preserves_session_and_returns_503(self):
        login = self.client.post(
            "/api/auth/login", json=self.credentials,
            headers={"X-B71-Session": "cookie",
                     "Origin": "http://testserver"},
        )
        self.assertEqual(login.status_code, 200)
        with closing(sqlite3.connect(self.path)) as blocker:
            blocker.execute("BEGIN EXCLUSIVE")
            try:
                with self.assertLogs(LOG, level="INFO") as captured:
                    failure = self.client.get("/api/me")
                self.assert_error(
                    failure, captured, "db_failure", "BUSY", "browser_session"
                )
                self.assertNotIn("set-cookie", failure.headers)
            finally:
                blocker.rollback()
        self.assertEqual(self.client.get("/api/me").status_code, 200)


class ErrorCandidateBoundaryTests(unittest.TestCase):
    def test_exact_parent_and_api_schema_routes_preserved(self):
        source = os.environ.get("B71_ERROR_BASE")
        if not source:
            self.skipTest("exact parent is checked out by KP acceptance CI")
        old = Path(source).resolve()
        def git(root, *args):
            return subprocess.check_output(["git", *args], cwd=root)
        self.assertEqual(git(old, "rev-parse", "HEAD").decode().strip(), PARENT)
        def tracked(root):
            return set(git(root, "ls-files", "-z").decode().strip("\0").split("\0"))
        previous, current = tracked(old), tracked(ROOT)
        changes = {
            "src/backend/chatbot/http_support.py",
            "src/backend/chatbot/http_middleware.py",
            "src/backend/chatbot/chat_routes.py",
            "README.md",
            "harness/tasks.json",
            "harness/records/B71-ERROR-RECOVERY-20261218.md",
            "tests/test_error_recovery.py",
            ".github/workflows/b71-kp-acceptance.yml",
        }
        self.assertFalse(previous - current)
        self.assertEqual(current - previous, changes - previous)
        for path in previous - changes:
            self.assertEqual((ROOT / path).read_bytes(),
                             (old / path).read_bytes(), path)
        def contract(root):
            code = (
                "import json; from pathlib import Path; "
                "from chatbot.app import create_app; "
                "from chatbot.settings import Settings; from chatbot.store import SCHEMA; "
                "app=create_app(Settings(Path('unused.db'))); "
                "print(json.dumps([app.openapi(),SCHEMA,[(r.path,sorted(r.methods or [])) "
                "for r in app.routes]],sort_keys=True))"
            )
            return subprocess.check_output([sys.executable, "-c", code], cwd=root)
        self.assertEqual(contract(old), contract(ROOT))
        def ledger(root):
            return json.loads((root / "harness/tasks.json").read_text())
        prior, new = ledger(old), ledger(ROOT)
        self.assertTrue(set(prior["approved_write_paths"]) <=
                        set(new["approved_write_paths"]))
        self.assertEqual(new["tasks"][:-1], prior["tasks"])
        self.assertEqual(new["tasks"][-1]["id"], "B71-ERROR-RECOVERY-20261218")


if __name__ == "__main__":
    unittest.main()

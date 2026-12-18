"""Use real HTTPS sockets with a local, deterministic provider fixture."""
import json
import logging
import ssl
import subprocess
import threading
import time
import unittest
from datetime import datetime, timedelta, timezone
from email.utils import format_datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory

import httpx
from fastapi.testclient import TestClient

from chatbot.app import LOG, create_app
from chatbot.settings import Settings

FIXTURE_KEY = "loopback-provider-fixture"
ACCOUNT = {"name": "loopback-test", "password": "loopback-test-password"}


class LiveTransportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        directory = cls.enterClassContext(TemporaryDirectory())
        cls.root = Path(directory)
        cls.cert = cls.root / "provider.pem"
        key = cls.root / "provider.key"
        subprocess.run([
            "openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "1",
            "-subj", "/CN=127.0.0.1", "-addext", "subjectAltName=IP:127.0.0.1",
            "-out", str(cls.cert), "-keyout", str(key),
        ], check=True, capture_output=True)
        cls.calls = []

        class ProviderHandler(BaseHTTPRequestHandler):
            def do_POST(self):
                data = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                cls.calls.append((self.path, self.headers.get("Authorization"), data))
                question = data["messages"][-1]["content"]
                if question == "rate limit":
                    retry_at = datetime.now(timezone.utc) + timedelta(seconds=45)
                    self.send_response(429)
                    self.send_header("Retry-After", format_datetime(retry_at, usegmt=True))
                    self.end_headers()
                    return
                if question == "deadline":
                    time.sleep(2)
                payload = json.dumps({"choices": [{"message": {"content": "HTTPS fixture reply"}}]}).encode()
                try:
                    self.send_response(200)
                    self.send_header("Content-Type", "application/json")
                    self.send_header("Content-Length", str(len(payload)))
                    self.end_headers()
                    self.wfile.write(payload)
                except (ConnectionError, ssl.SSLError):
                    # The timeout case closes the client connection before the fixture replies.
                    pass

            def log_message(self, _format, *_args):
                pass

        context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        context.load_cert_chain(cls.cert, key)
        server = cls.enterClassContext(ThreadingHTTPServer(("127.0.0.1", 0), ProviderHandler))
        server.socket = context.wrap_socket(server.socket, server_side=True)
        cls.endpoint = f"https://127.0.0.1:{server.server_port}/v1/chat/completions"
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        cls.addClassCleanup(thread.join, 5)
        cls.addClassCleanup(server.shutdown)

    def settings(self):
        return Settings(
            self.root / (self._testMethodName + ".db"), mode="live", deadline=1,
            endpoint=self.endpoint, model="loopback-model", key=FIXTURE_KEY,
        )

    def sign_in(self, client):
        self.assertEqual(client.post("/api/auth/register", json=ACCOUNT).status_code, 201)
        login = client.post("/api/auth/login", json=ACCOUNT)
        self.assertEqual(login.status_code, 200)
        return {"Authorization": "Bearer " + login.json()["access_token"]}

    def test_https_round_trip_handles_rate_limit_timeout_and_persistence(self):
        before = len(self.calls)
        trust = ssl.create_default_context(cafile=str(self.cert))
        transport = httpx.AsyncHTTPTransport(verify=trust, trust_env=False)
        with TestClient(create_app(self.settings(), transport=transport)) as client:
            headers = self.sign_in(client)
            self.assertEqual(client.post("/api/chat", json={"question": "first"}).status_code, 401)
            with self.assertLogs(LOG, level="INFO") as log:
                first = client.post("/api/chat", headers=headers, json={"question": "first"})
                limited = client.post("/api/chat", headers=headers, json={"question": "rate limit"})
                timeout = client.post("/api/chat", headers=headers, json={"question": "deadline"})
                recovered = client.post("/api/chat", headers=headers, json={"question": "follow-up"})
            self.assertEqual(first.status_code, 200)
            self.assertEqual(limited.status_code, 429)
            self.assertEqual(limited.json()["detail"], "AI_RATE_LIMIT")
            self.assertGreater(int(limited.headers["Retry-After"]), 0)
            self.assertLessEqual(int(limited.headers["Retry-After"]), 45)
            self.assertEqual(timeout.status_code, 504)
            self.assertEqual(timeout.json()["detail"], "AI_TIMEOUT")
            self.assertEqual(recovered.status_code, 200)
            rows = client.get("/api/me/chats", headers=headers).json()
            self.assertEqual([row["question"] for row in rows], ["first", "follow-up"])
            self.assertEqual([row["answer"] for row in rows], ["HTTPS fixture reply"] * 2)
            self.assertNotIn(FIXTURE_KEY, first.text + client.get("/chat.js").text)

        calls = self.calls[before:]
        self.assertEqual(len(calls), 4)
        for path, authorization, body in calls:
            self.assertEqual(path, "/v1/chat/completions")
            self.assertEqual(authorization, "Bearer " + FIXTURE_KEY)
            self.assertEqual(body["model"], "loopback-model")
        self.assertEqual([entry["content"] for entry in calls[-1][2]["messages"][1:]], [
            "first", "HTTPS fixture reply", "follow-up",
        ])

        records = [json.loads(record.getMessage()) for record in log.records]
        for response in (first, recovered):
            events = [row["event"] for row in records if row["request_id"] == response.headers["X-Request-ID"]]
            self.assertEqual(events, [
                "request_received", "ai_call_start", "ai_call_success", "db_save_success", "request_finished",
            ])
        for response in (limited, timeout):
            events = [row for row in records if row["request_id"] == response.headers["X-Request-ID"]]
            self.assertEqual([row["event"] for row in events], [
                "request_received", "ai_call_start", "ai_call_failure", "request_finished",
            ])
            self.assertGreaterEqual(events[2]["elapsed_ms"], 0)
        self.assertNotIn(FIXTURE_KEY, str(log.output))

    def test_default_client_rejects_untrusted_local_certificate(self):
        before = len(self.calls)
        with TestClient(create_app(self.settings())) as client:
            headers = self.sign_in(client)
            with self.assertLogs(LOG, level=logging.WARNING):
                failed = client.post("/api/chat", headers=headers, json={"question": "first"})
            self.assertEqual(failed.status_code, 502)
            self.assertEqual(failed.json()["detail"], "AI_UNAVAILABLE")
            self.assertEqual(client.get("/api/me/chats", headers=headers).json(), [])
        self.assertEqual(len(self.calls), before)

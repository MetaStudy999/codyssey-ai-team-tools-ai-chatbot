"""Swagger UI smoke test with an isolated database and unchanged API authorization."""

import threading
import time
import socket
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import uvicorn
from fastapi.testclient import TestClient
from playwright.sync_api import expect, sync_playwright

from chatbot.app import create_app
from chatbot.settings import Settings
from chatbot.swagger_docs import ASSETS


class SwaggerTests(unittest.TestCase):
    def test_docs_and_protected_api(self):
        with TemporaryDirectory() as root:
            with TestClient(create_app(Settings(Path(root) / "chat.sqlite3"))) as client:
                docs = client.get("/docs")
                self.assertEqual(docs.status_code, 200)
                self.assertIn("Swagger UI", docs.text)
                self.assertIn("script-src 'self'", docs.headers["Content-Security-Policy"])
                self.assertNotIn("unsafe-inline", docs.headers["Content-Security-Policy"])
                init = client.get("/docs-assets/init.js")
                self.assertEqual(init.status_code, 200)
                self.assertIn('supportedSubmitMethods: ["get"]', init.text)
                self.assertIn("validatorUrl: null", init.text)
                self.assertIn('docExpansion: "list"', init.text)
                spec = client.get("/openapi.json").json()
                self.assertIn("/api/chat", spec["paths"])
                self.assertIn("/api/auth/login", spec["paths"])
                self.assertNotIn("/docs", spec["paths"])
                self.assertEqual(client.get("/api/me/chats").status_code, 401)

    @unittest.skipUnless((ASSETS / "swagger-ui-bundle.js").is_file(), "install pinned Swagger assets first")
    def test_ui_loads_and_health_query_executes(self):
        with TemporaryDirectory() as root, socket.socket() as listener, sync_playwright() as pw:
            listener.bind(("127.0.0.1", 0))
            url = f"http://127.0.0.1:{listener.getsockname()[1]}"
            app = create_app(Settings(Path(root) / "chat.sqlite3"))
            server = uvicorn.Server(uvicorn.Config(app, log_config=None, access_log=False))
            worker = threading.Thread(target=server.run, kwargs={"sockets": [listener]}, daemon=True)
            worker.start()
            try:
                deadline = time.monotonic() + 10
                while not server.started and worker.is_alive() and time.monotonic() < deadline:
                    time.sleep(0.02)
                self.assertTrue(server.started)
                with pw.chromium.launch() as browser:
                    page = browser.new_page()
                    errors = []
                    page.on("pageerror", lambda e: errors.append(str(e)))
                    self.assertEqual(page.goto(url + "/docs").status, 200)
                    expect(page.locator(".swagger-ui .info .title")).to_contain_text("B7-1 AI Chatbot")
                    expect(page.locator(".opblock-summary-path").filter(has_text="/healthz")).to_be_visible()
                    block = page.locator(".opblock").filter(has=page.locator(".opblock-summary-path", has_text="/healthz"))
                    block.locator(".opblock-summary").click()
                    block.get_by_role("button", name="Try it out").click()
                    with page.expect_response("**/healthz") as result:
                        block.get_by_role("button", name="Execute").click()
                    self.assertEqual(result.value.status, 200)
                    self.assertEqual(result.value.json(), {"status": "ok"})
                    self.assertEqual(errors, [])
            finally:
                server.should_exit = True
                worker.join(timeout=5)

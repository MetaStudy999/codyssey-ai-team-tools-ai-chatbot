"""Real Chromium editor interaction; CI uses an isolated loopback server."""

import hashlib
import os
from pathlib import Path
import socket
from tempfile import TemporaryDirectory
import threading
import time
import unittest

from playwright.sync_api import expect, sync_playwright
import uvicorn

from chatbot.app import create_app
from chatbot.auth import Auth
from chatbot.settings import Settings
from chatbot.store import connect


class AdminSqlBrowserTests(unittest.TestCase):

    def test_editor_cookie_query_and_error_are_rendered_safely(self):
        directory = self.enterContext(TemporaryDirectory())
        path = Path(directory) / "editor.sqlite3"
        listener = self.enterContext(socket.socket())
        listener.bind(("127.0.0.1", 0))
        base = f"http://127.0.0.1:{listener.getsockname()[1]}"
        server = uvicorn.Server(uvicorn.Config(
            create_app(Settings(path, admin_managed=True)),
            log_config=None, access_log=False
        ))
        thread = threading.Thread(target=server.run, kwargs={"sockets": [listener]}, daemon=True)
        thread.start()

        def stop():
            server.should_exit = True
            thread.join(timeout=5)

        self.addCleanup(stop)
        deadline = time.monotonic() + 5
        while not server.started and thread.is_alive() and time.monotonic() < deadline:
            time.sleep(.01)
        self.assertTrue(server.started)
        token = "fixture-only-sql-browser-super-admin"
        now = time.time()
        with connect(path) as db:
            db.execute("INSERT INTO users VALUES (1,'fixture-super')")
            db.execute("INSERT INTO member_accounts(user_id,role,status) VALUES "
                       "(1,'super_admin','approved')")
            db.execute("INSERT INTO users VALUES (2,'fixture-owner')")
            db.execute("INSERT INTO stores(id,owner_user_id,name) VALUES (1,2,?)",
                       ("<img src=x onerror=alert(1)>",))
            db.execute("INSERT INTO sessions VALUES (?,?,?)",
                       (Auth._token_hash(token), 1, now + 3600))
            db.execute("INSERT INTO browser_sessions VALUES (?,?,?,?)",
                       (Auth._token_hash(token), now, now + 7200, now))
        before = hashlib.sha256(path.read_bytes()).hexdigest()
        pw = self.enterContext(sync_playwright())
        browser = self.enterContext(pw.chromium.launch())
        page = self.enterContext(browser.new_page(viewport={"width": 1280, "height": 900}))
        page.context.add_cookies([{"url": base, "name": "b71_session", "value": token}])
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        self.assertEqual(page.goto(base + "/api/admin/data-search/page").status, 200)
        page.get_by_role("link", name="SQL 직접 입력 편집기").click()
        expect(page.get_by_role("heading", name="읽기 전용 SQL 편집기")).to_be_visible()
        page.locator("#sql-input").fill("SELECT id,name FROM stores")
        page.locator("#run-sql").click()
        expect(page.locator("#query-status")).to_have_text("조회 결과 1건")
        expect(page.locator("#query-result")).to_contain_text("<img src=x onerror=alert(1)>")
        expect(page.locator("#query-result img")).to_have_count(0)
        expect(page.locator("#query-result th")).to_have_count(2)
        self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth"))
        folder = os.environ.get("B71_EVIDENCE_DIR")
        if folder:
            target = Path(folder)
            target.mkdir(parents=True, exist_ok=True)
            page.screenshot(path=str(target / "admin-sql-editor-desktop.png"), full_page=True)
        page.set_viewport_size({"width": 375, "height": 800})
        self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth"))
        if folder:
            page.screenshot(path=str(target / "admin-sql-editor-mobile.png"), full_page=True)
        page.locator("#sql-input").fill("SELECT token_hash FROM sessions")
        page.locator("#run-sql").click()
        expect(page.locator("#query-status")).to_contain_text("SQL 문법 또는 조회 권한")
        expect(page.locator("#query-result table")).to_have_count(0)
        self.assertEqual(errors, [])
        self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), before)

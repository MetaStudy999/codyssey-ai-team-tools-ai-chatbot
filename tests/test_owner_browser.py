import json
import os
import socket
import threading
import time
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import httpx
import uvicorn
from playwright.sync_api import expect, sync_playwright

from chatbot.app import create_app
from chatbot.provider import mock_response
from chatbot.settings import Settings
from chatbot.store import connect

PASSWORD = "owner-browser-fixture-password"
TOKEN = "owner-browser-fixture-setup-token-32chars"


class OwnerBrowserTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        directory = cls.enterClassContext(TemporaryDirectory())
        cls.path = Path(directory) / "owner.sqlite3"
        cls.ai_calls = []
        def provider(request):
            cls.ai_calls.append(json.loads(request.content))
            return mock_response(request)
        app = create_app(Settings(cls.path, admin_managed=True, admin_setup_token=TOKEN),
                         transport=httpx.MockTransport(provider))
        listener = cls.enterClassContext(socket.socket())
        listener.bind(("127.0.0.1", 0))
        cls.url = f"http://127.0.0.1:{listener.getsockname()[1]}"
        server = uvicorn.Server(uvicorn.Config(app, log_config=None, access_log=False))
        thread = threading.Thread(target=server.run, kwargs={"sockets": [listener]}, daemon=True)
        thread.start()
        def stop():
            server.should_exit = True
            thread.join(timeout=5)
        cls.addClassCleanup(stop)
        deadline = time.monotonic() + 5
        while not server.started and thread.is_alive() and time.monotonic() < deadline:
            time.sleep(0.01)
        if not server.started:
            raise RuntimeError("owner loopback server did not start")
        cls.http = cls.enterClassContext(httpx.Client(base_url=cls.url, trust_env=False))
        cls.accounts = {}
        for name in ("system-fixture", "owner-one", "owner-two", "customer-fixture"):
            body = {"name": name, "password": PASSWORD}
            result = cls.http.post("/api/auth/register", json=body)
            assert result.status_code == 201, result.text
            login = cls.http.post("/api/auth/login", json=body)
            assert login.status_code == 200, login.text
            cls.accounts[name] = (result.json()["user_id"], {"Authorization": "Bearer " + login.json()["access_token"]})
        cls.admin = cls.accounts["system-fixture"][1]
        assert cls.http.post("/api/admin/claim", headers=cls.admin, json={"setup_token": TOKEN}).status_code == 200
        cls.stores = {}
        for user, title in (("owner-one", "첫째 시험 매장"), ("owner-two", "둘째 시험 매장")):
            response = cls.http.post("/api/admin/stores", headers=cls.admin, json={
                "owner_user_id": cls.accounts[user][0], "name": title, "description": "공개 시험 매장 소개"})
            assert response.status_code == 201, response.text
            cls.stores[user] = response.json()["store_id"]
        playwright = cls.enterClassContext(sync_playwright())
        cls.browser = cls.enterClassContext(playwright.chromium.launch())
        print(f"Owner Chromium {cls.browser.version} via Uvicorn IPv4 loopback", flush=True)

    def setUp(self):
        self.page = self.enterContext(self.browser.new_page(viewport={"width": 1672, "height": 941}))
        self.errors = []
        self.page.on("pageerror", lambda error: self.errors.append(str(error)))
        self.assertEqual(self.page.goto(self.url).status, 200)

    def tearDown(self):
        self.assertEqual(self.errors, [])

    def login(self, username):
        self.page.locator("#auth #name").fill(username)
        self.page.locator("#auth #password").fill(PASSWORD)
        self.page.locator("#login").click()
        expect(self.page.get_by_role("status")).to_have_text("로그인했습니다.")

    def view(self, name):
        self.page.locator("#owner-sidebar").get_by_role("button", name=name, exact=True).click()

    def screenshot(self, name):
        evidence = os.environ.get("B71_EVIDENCE_DIR")
        if evidence:
            target = Path(evidence)
            target.mkdir(parents=True, exist_ok=True)
            self.page.screenshot(path=str(target / name), full_page=True)

    def test_dashboard_responsive_no_fake_metrics_or_actions(self):
        page = self.page
        self.login("owner-one")
        expect(page.locator("#owner-dashboard")).to_be_visible()
        expect(page.locator("#chat")).to_be_hidden()
        expect(page.locator("#owner-header-name")).to_have_text("첫째 시험 매장")
        expect(page.locator("#owner-sidebar")).to_be_visible()
        expect(page.locator(".owner-metric strong")).to_have_text(["0건", "0건", "0건", "—"])
        self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth"))
        self.screenshot("owner-desktop.png")
        before = len(self.ai_calls)
        for label in ("고객 대화", "메뉴 관리", "예약 관리", "주문 관리", "FAQ 관리", "AI 설정", "통계"):
            self.view(label)
            expect(page.locator("#owner-notice")).to_be_visible()
            expect(page.locator("#owner-notice-title")).to_have_text(label)
        self.assertEqual(len(self.ai_calls), before)
        self.view("대시보드")
        page.set_viewport_size({"width": 375, "height": 800})
        expect(page.locator("#owner-sidebar")).to_be_hidden()
        expect(page.locator(".owner-bottom-nav")).to_be_visible()
        # Returning home loads activity asynchronously and temporarily disables
        # navigation. Exercise the keyboard after that visible state is ready.
        expect(page.locator("#owner-nav-toggle")).to_be_enabled()
        page.locator("#owner-nav-toggle").focus()
        page.keyboard.press("Enter")
        expect(page.locator("#owner-sidebar")).to_be_visible()
        page.keyboard.press("Enter")
        expect(page.locator("#owner-sidebar")).to_be_hidden()
        self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth"))
        self.screenshot("owner-mobile.png")

    def test_edit_persists_and_does_not_change_other_store(self):
        self.login("owner-one")
        self.view("매장 정보")
        expect(self.page.locator("#owner-name")).to_have_value("첫째 시험 매장")
        self.page.locator("#owner-name").fill("새 시험 매장")
        self.page.locator("#owner-description").fill("<b>공개 소개</b>")
        with self.page.expect_response(lambda r: r.url.endswith("/api/owner/store") and r.request.method == "PUT") as event:
            self.page.locator("#owner-save").click()
        self.assertEqual(event.value.status, 200)
        self.assertEqual(set(event.value.request.post_data_json), {"name", "description"})
        try:
            expect(self.page.get_by_role("status")).to_have_text("매장 정보를 저장했습니다.")
            expect(self.page.locator("#owner-header-name")).to_have_text("새 시험 매장")
            self.page.locator("#owner-reload").click()
            expect(self.page.locator("#owner-description")).to_have_value("<b>공개 소개</b>")
            other = self.http.get("/api/owner/store", headers=self.accounts["owner-two"][1])
            self.assertEqual(other.json()["name"], "둘째 시험 매장")
            public = self.http.get("/api/stores", headers=self.accounts["customer-fixture"][1]).json()["stores"]
            self.assertEqual(next(s for s in public if s["store_id"] == self.stores["owner-one"])["description"], "<b>공개 소개</b>")
            self.screenshot("owner-profile.png")
        finally:
            result = self.http.put("/api/owner/store", headers=self.accounts["owner-one"][1],
                                   json={"name": "첫째 시험 매장", "description": "공개 시험 매장 소개"})
            self.assertEqual(result.status_code, 200)

    def test_customer_admin_separation_and_owner_session_cleanup(self):
        self.login("owner-two")
        self.view("매장 정보")
        expect(self.page.locator("#owner-name")).to_have_value("둘째 시험 매장")
        self.page.locator("#owner-logout").click()
        expect(self.page.get_by_role("status")).to_have_text("로그아웃했습니다.")
        expect(self.page.locator("#owner-dashboard")).to_be_hidden()
        expect(self.page.locator("#owner-name")).to_have_value("")
        self.login("customer-fixture")
        expect(self.page.locator("#chat")).to_be_visible()
        expect(self.page.locator("#owner-return")).to_be_hidden()
        expect(self.page.locator("#owner-dashboard")).to_be_hidden()
        self.assertEqual(self.http.get("/api/owner/store", headers=self.accounts["customer-fixture"][1]).status_code, 403)
        self.assertEqual(self.http.get("/api/owner/store", headers=self.admin).status_code, 403)
        self.page.locator("#logout").click()
        expect(self.page.get_by_role("status")).to_have_text("로그아웃했습니다.")
        self.login("system-fixture")
        expect(self.page.locator("#system-dashboard")).to_be_visible()
        expect(self.page.locator("#owner-dashboard")).to_be_hidden()
        expect(self.page.locator("#chat")).to_be_hidden()
        self.page.locator("#system-sidebar").get_by_role("button", name="회원 관리", exact=True).click()
        expect(self.page.locator("#admin")).to_be_visible()

    def test_owner_can_use_existing_customer_chat_and_return(self):
        self.login("owner-one")
        self.page.locator("#owner-customer").click()
        expect(self.page.locator("#chat")).to_be_visible()
        expect(self.page.locator("#owner-dashboard")).to_be_hidden()
        expect(self.page.locator("#owner-return")).to_be_visible()
        self.page.locator("#question").fill("점주 고객 화면 시험")
        self.page.locator("#send").click()
        expect(self.page.get_by_role("status")).to_have_text("답변을 저장했습니다.")
        expect(self.page.locator("#history")).to_contain_text("[모의 AI]")
        self.page.locator("#owner-return").click()
        expect(self.page.locator("#owner-dashboard")).to_be_visible()
        expect(self.page.locator("#owner-header-name")).to_have_text("첫째 시험 매장")
        expect(self.page.locator("#chat")).to_be_hidden()

    def test_server_revocation_clears_stale_owner_ui(self):
        self.login("owner-two")
        self.view("매장 정보")
        expect(self.page.locator('#owner-profile-panel')).to_be_visible()
        expect(self.page.locator('#owner-reload')).to_be_enabled()
        with connect(self.path) as db:
            db.execute("DELETE FROM stores WHERE id=?", (self.stores["owner-two"],))
        try:
            with self.page.expect_response(lambda r: r.url.endswith("/api/owner/store") and r.request.method == "GET") as event:
                self.page.locator("#owner-reload").click()
            self.assertEqual(event.value.status, 403)
            expect(self.page.locator("#owner-dashboard")).to_be_hidden()
            expect(self.page.locator("#auth")).to_be_hidden()
            expect(self.page.locator("#chat")).to_be_visible()
            expect(self.page.locator("#owner-name")).to_have_value("")
            expect(self.page.get_by_role("status")).to_contain_text("현재 회원 상태와 권한")
        finally:
            with connect(self.path) as db:
                db.execute("INSERT INTO stores(id,owner_user_id,name,description) VALUES (?,?,?,?)",
                           (self.stores["owner-two"], self.accounts["owner-two"][0], "둘째 시험 매장", "공개 시험 매장 소개"))

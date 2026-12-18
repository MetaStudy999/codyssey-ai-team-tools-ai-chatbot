import asyncio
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


class BrowserTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        directory = cls.enterClassContext(TemporaryDirectory())
        cls.calls = []

        async def provider(request):
            question = json.loads(request.content)["messages"][-1]["content"]
            cls.calls.append(question)
            if question == "slow":
                await asyncio.sleep(0.75)
            if question == "timeout":
                raise httpx.ReadTimeout("fixture", request=request)
            return mock_response(request)

        cls.db_path = Path(directory) / "chat.sqlite3"
        settings = Settings(cls.db_path, deadline=2)
        app = create_app(settings, transport=httpx.MockTransport(provider))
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
            raise RuntimeError("Loopback test server did not start")

        playwright = cls.enterClassContext(sync_playwright())
        cls.browser = cls.enterClassContext(playwright.chromium.launch())
        print(f"Chromium {cls.browser.version} via Uvicorn IPv4 loopback", flush=True)

    def setUp(self):
        self.page = self.enterContext(self.browser.new_page(viewport={"width": 375, "height": 800}))
        self.errors = []
        self.page.on("pageerror", lambda error: self.errors.append(str(error)))
        self.assertEqual(self.page.goto(self.url).status, 200)

    def tearDown(self):
        self.assertEqual(self.errors, [])

    def account(self, name):
        self.page.locator("#auth").get_by_label("사용자 이름", exact=True).fill(name)
        self.page.locator("#password").fill("browser-fixture-password")
        self.page.get_by_role("button", name="회원가입").click()
        self.page.locator("#signup-password").fill("browser-fixture-password")
        self.page.locator("#signup-confirm").fill("browser-fixture-password")
        self.page.get_by_role("button", name="가입 완료").click()
        expect(self.page.get_by_role("status")).to_contain_text("가입 완료")
        self.page.locator("#password").fill("browser-fixture-password")
        self.page.get_by_role("button", name="로그인", exact=True).click()
        expect(self.page.get_by_role("status")).to_have_text("로그인했습니다.")

    def send(self, question):
        self.page.locator("#ask").get_by_label("질문", exact=True).fill(question)
        self.page.get_by_role("button", name="보내기").click()

    def test_keyboard_mobile_and_logout(self):
        page = self.page
        expect(page.locator("#chat")).to_be_hidden()
        for selector in ("#name", "#password", "#auth button[type=submit]", "#register"):
            page.keyboard.press("Tab")
            expect(page.locator(selector)).to_be_focused()
        self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth"))
        self.account("keyboard")
        expect(page.locator("#question")).to_be_focused()
        page.keyboard.press("Tab")
        expect(page.locator("#send")).to_be_focused()
        page.locator("#nav-toggle").focus()
        page.keyboard.press("Enter")
        expect(page.locator("#sidebar")).to_be_visible()
        expect(page.locator("#nav-toggle")).to_have_attribute("aria-expanded", "true")
        page.keyboard.press("Enter")
        expect(page.locator("#sidebar")).to_be_hidden()
        self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth"))
        page.locator("#logout").focus()
        with page.expect_response("**/api/auth/logout") as logout:
            page.keyboard.press("Enter")
        self.assertEqual(logout.value.status, 204)
        expect(page.get_by_role("status")).to_have_text("로그아웃했습니다.")
        expect(page.locator("#chat")).to_be_hidden()

    def test_same_page_context_isolation_and_text_rendering(self):
        page = self.page
        self.account("same-page")
        self.send("slow")
        expect(page.get_by_role("status")).to_have_text("답변을 기다리는 중입니다.")
        expect(page.get_by_role("button", name="보내기")).to_be_disabled()
        expect(page.locator("#history")).to_contain_text("[모의 AI] 질문을 받았습니다. slow")
        self.send("<b>직전 질문은?</b>")
        expect(page.locator("#history")).to_contain_text("직전 질문은 ‘slow’입니다.")
        expect(page.locator("#history")).to_contain_text("<b>직전 질문은?</b>")
        expect(page.locator("#history b")).to_have_count(0)
        evidence_dir = os.environ.get("B71_EVIDENCE_DIR")
        if evidence_dir:
            destination = Path(evidence_dir) / "mission-next-20261212-02-browser.png"
            destination.parent.mkdir(parents=True, exist_ok=True)
            page.screenshot(path=str(destination), full_page=True)
        before_refresh = len(self.calls)
        page.get_by_role("button", name="기록 새로고침").click()
        expect(page.locator("#history li")).to_have_count(2)
        expect(page.get_by_role("status")).to_have_text("기록을 확인했습니다.")
        self.assertEqual(len(self.calls), before_refresh)
        page.get_by_role("button", name="로그아웃", exact=True).click()
        expect(page.get_by_role("status")).to_have_text("로그아웃했습니다.")
        self.account("isolated")
        expect(page.locator("#history li")).to_have_count(0)
        self.send("separate")
        expect(page.locator("#history")).to_contain_text("질문을 받았습니다. separate")
        expect(page.locator("#history")).not_to_contain_text("slow")

    def test_timeout_feedback_preserves_question(self):
        page = self.page
        self.account("timeout-ui")
        with page.expect_response("**/api/chat") as failed:
            self.send("timeout")
        self.assertEqual(failed.value.status, 504)
        expect(page.get_by_role("status")).to_contain_text("AI 응답이 지연됐습니다")
        expect(page.get_by_role("status")).to_contain_text(failed.value.headers["x-request-id"])
        expect(page.locator("#question")).to_have_value("timeout")
        expect(page.locator("#history li")).to_have_count(0)

    def test_lost_response_retries_without_repeating_ai(self):
        page = self.page
        self.account("replay-ui")
        before = len(self.calls)
        seen = []

        def lose_first_response(route):
            seen.append(route.request.post_data_json["submission_id"])
            if len(seen) == 1:
                self.assertEqual(route.fetch().status, 200)
                route.abort("failed")
            else:
                route.continue_()

        page.route("**/api/chat", lose_first_response)
        self.send("retry-after-network")
        expect(page.get_by_role("status")).to_contain_text("응답을 확인하지 못했습니다")
        expect(page.locator("#question")).to_have_value("retry-after-network")
        self.send("retry-after-network")
        expect(page.locator("#history li")).to_have_count(1)
        expect(page.get_by_role("status")).to_have_text("답변을 저장했습니다.")
        self.assertEqual(len(seen), 2)
        self.assertEqual(seen[0], seen[1])
        self.assertEqual(len(self.calls), before + 1)

    def test_customer_desktop_mobile_and_unconnected_actions(self):
        page = self.page
        self.account("customer-layout")
        page.set_viewport_size({"width": 1672, "height": 941})
        expect(page.locator("#sidebar")).to_be_visible()
        expect(page.locator(".top-nav")).to_be_visible()
        expect(page.locator("#store-info")).to_be_visible()
        expect(page.locator("#mode-label")).to_have_text("모의 AI")
        expect(page.locator("#store-name")).to_have_text("등록 매장을 선택하세요")
        self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth"))
        self.assertTrue(page.evaluate("document.querySelector('.conversation').getBoundingClientRect().right < document.querySelector('.details').getBoundingClientRect().left"))
        before = len(self.calls)
        page.get_by_role("button", name="예약하기", exact=True).click()
        expect(page.locator("#service-message")).to_contain_text("실제 예약이 생성되지 않습니다")
        page.get_by_role("button", name="주문하기", exact=True).click()
        expect(page.locator("#service-message")).to_contain_text("실제 주문이 생성되지 않습니다")
        self.assertEqual(len(self.calls), before)
        page.locator("#notice-close").click()
        page.get_by_role("button", name="주차가 가능한가요?").click()
        expect(page.locator("#question")).to_have_value("주차 안내를 확인하려면 어떻게 하나요?")
        self.assertEqual(len(self.calls), before)
        page.locator("#question").fill("화면 시험")
        page.locator("#question").press("Shift+Enter")
        expect(page.locator("#question")).to_have_value("화면 시험\n")
        page.locator("#question").press("Enter")
        expect(page.locator("#history")).to_contain_text("[모의 AI]")
        self.assertEqual(len(self.calls), before + 1)
        evidence_dir = os.environ.get("B71_EVIDENCE_DIR")
        if evidence_dir:
            target = Path(evidence_dir)
            target.mkdir(parents=True, exist_ok=True)
            page.screenshot(path=str(target / "customer-desktop.png"), full_page=True)
        page.set_viewport_size({"width": 375, "height": 800})
        expect(page.locator("#nav-toggle")).to_be_visible()
        expect(page.locator("#sidebar")).to_be_hidden()
        page.locator("#nav-toggle").click()
        expect(page.locator("#sidebar")).to_be_visible()
        page.locator(".side-nav").get_by_role("button", name="FAQ", exact=True).click()
        expect(page.locator("#sidebar")).to_be_hidden()
        expect(page.locator("#service-title")).to_have_text("자주 묻는 질문")
        page.locator("#notice-close").click()
        self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth"))
        if evidence_dir:
            page.screenshot(path=str(target / "customer-mobile.png"), full_page=True)

    def test_store_list_uses_server_data_and_renders_text(self):
        from chatbot.store import connect
        self.account("public-store-browser")
        with connect(self.db_path) as db:
            uid = db.execute("SELECT id FROM users WHERE name=?", ("public-store-browser",)).fetchone()[0]
            sid = db.execute("INSERT INTO stores(owner_user_id,name,description) VALUES (?,?,?)",
                             (uid, "브라우저 시험 매장", "<b>공개 매장 설명</b>")).lastrowid
        try:
            self.page.locator("#logout").click()
            expect(self.page.get_by_role("status")).to_have_text("로그아웃했습니다.")
            self.page.locator("#name").fill("public-store-browser")
            self.page.locator("#password").fill("browser-fixture-password")
            self.page.locator("#login").click()
            expect(self.page.locator("#store-select")).to_have_value(str(sid))
            expect(self.page.locator("#store-name")).to_have_text("브라우저 시험 매장")
            expect(self.page.locator("#store-description")).to_have_text("<b>공개 매장 설명</b>")
            expect(self.page.locator("#store-description b")).to_have_count(0)
            expect(self.page.locator("#header-store-name")).to_have_text("브라우저 시험 매장")
        finally:
            with connect(self.db_path) as db:
                db.execute("DELETE FROM stores WHERE id=?", (sid,))

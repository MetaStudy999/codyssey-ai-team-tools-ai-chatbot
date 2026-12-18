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

TOKEN = "system-browser-fixture-only-token-32chars"
PASSWORD = "system-browser-fixture-password"


class SystemAdminBrowserTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        directory = cls.enterClassContext(TemporaryDirectory())
        cls.path = Path(directory) / "system.sqlite3"
        cls.calls = []
        def provider(request):
            cls.calls.append(request)
            return mock_response(request)
        app = create_app(Settings(cls.path, admin_managed=True, admin_setup_token=TOKEN),
                         transport=httpx.MockTransport(provider))
        listener = cls.enterClassContext(socket.socket())
        listener.bind(("127.0.0.1", 0))
        cls.url = f"http://127.0.0.1:{listener.getsockname()[1]}"
        server = uvicorn.Server(uvicorn.Config(app, log_config=None, access_log=False))
        thread = threading.Thread(target=server.run, kwargs={"sockets":[listener]}, daemon=True)
        thread.start()
        def stop():
            server.should_exit=True
            thread.join(timeout=5)
        cls.addClassCleanup(stop)
        end=time.monotonic()+5
        while not server.started and thread.is_alive() and time.monotonic()<end:
            time.sleep(.01)
        if not server.started:
            raise RuntimeError("system loopback server did not start")
        cls.http=cls.enterClassContext(httpx.Client(base_url=cls.url,trust_env=False))
        cls.accounts={}
        for name in ("system-admin","system-owner","system-customer","system-new-owner"):
            body={"name":name,"password":PASSWORD}
            result=cls.http.post("/api/auth/register",json=body)
            assert result.status_code==201,result.text
            login=cls.http.post("/api/auth/login",json=body)
            assert login.status_code==200,login.text
            cls.accounts[name]=(result.json()["user_id"],{"Authorization":"Bearer "+login.json()["access_token"]})
        cls.admin=cls.accounts["system-admin"][1]
        pw=cls.enterClassContext(sync_playwright())
        cls.browser=cls.enterClassContext(pw.chromium.launch())
        # Exercise the existing first-administrator setup through the actual customer UI.
        with cls.browser.new_page(viewport={"width":1672,"height":941}) as page:
            page.goto(cls.url)
            page.locator("#name").fill("system-admin")
            page.locator("#password").fill(PASSWORD)
            page.locator("#login").click()
            expect(page.locator("#claim")).to_be_visible()
            page.locator("#setup-token").fill(TOKEN)
            page.locator("#claim button[type=submit]").click()
            expect(page.get_by_role("status")).to_have_text("최초 관리자로 등록되었습니다.")
            expect(page.locator("#system-dashboard")).to_be_visible()
        r=cls.http.post("/api/admin/stores",headers=cls.admin,json={"owner_user_id":cls.accounts["system-owner"][0],"name":"기존 시험 매장"})
        assert r.status_code==201,r.text
        cls.store_id=r.json()["store_id"]
        print(f"System admin Chromium {cls.browser.version} via Uvicorn IPv4 loopback",flush=True)

    def setUp(self):
        self.page=self.enterContext(self.browser.new_page(viewport={"width":1672,"height":941}))
        self.errors=[]
        self.page.on("pageerror",lambda e:self.errors.append(str(e)))
        self.assertEqual(self.page.goto(self.url).status,200)

    def tearDown(self):
        self.assertEqual(self.errors,[])

    def login(self,name):
        self.page.locator("#auth #name").fill(name)
        self.page.locator("#auth #password").fill(PASSWORD)
        self.page.locator("#login").click()
        expect(self.page.get_by_role("status")).to_have_text("로그인했습니다.")

    def view(self,name):
        self.page.locator("#system-sidebar").get_by_role("button",name=name,exact=True).click()

    def capture(self,name):
        if os.environ.get("B71_EVIDENCE_DIR"):
            target=Path(os.environ["B71_EVIDENCE_DIR"])
            target.mkdir(parents=True,exist_ok=True)
            self.page.screenshot(path=str(target/name),full_page=True)

    def test_dashboard_metrics_and_mobile(self):
        p=self.page
        before=len(self.calls)
        self.login("system-admin")
        expect(p.locator("#system-dashboard")).to_be_visible()
        expect(p.locator("#chat")).to_be_hidden()
        expect(p.locator("#owner-dashboard")).to_be_hidden()
        expect(p.locator("#system-user-count")).to_have_text("4명")
        expect(p.locator("#system-store-count")).to_have_text("1개")
        expect(p.locator("#system-chat-count")).to_have_text("0건")
        expect(p.locator("#system-response-rate")).to_have_text("미측정")
        expect(p.locator("#system-web")).to_have_text("응답 확인")
        expect(p.locator("#system-db")).to_have_text("조회 확인")
        expect(p.locator("#system-ai")).to_have_text("모의 AI 모드")
        expect(p.locator("#system-chart circle")).to_have_count(7)
        self.assertTrue(p.evaluate("document.documentElement.scrollWidth <= innerWidth"))
        self.capture("system-admin-desktop.png")
        p.set_viewport_size({"width":375,"height":800})
        expect(p.locator("#system-sidebar")).to_be_hidden()
        expect(p.locator(".system-bottom-nav")).to_be_visible()
        p.locator("#system-nav-toggle").focus()
        p.keyboard.press("Enter")
        expect(p.locator("#system-sidebar")).to_be_visible()
        p.keyboard.press("Enter")
        expect(p.locator("#system-sidebar")).to_be_hidden()
        self.assertTrue(p.evaluate("document.documentElement.scrollWidth <= innerWidth"))
        self.capture("system-admin-mobile.png")
        self.assertEqual(len(self.calls),before)

    def test_member_approval_and_usage_controls(self):
        self.login("system-admin")
        self.view("회원 관리")
        p=self.page
        customer=p.locator("#members li").filter(has_text="system-customer")
        expect(customer).to_contain_text("고객")
        expect(p.locator("#members li").filter(has_text="system-owner")).to_contain_text("점주")
        customer.get_by_role("button",name="실제 AI 승인",exact=True).click()
        expect(p.get_by_role("status")).to_have_text("권한을 변경했습니다.")
        expect(customer.get_by_role("button",name="승인 해제",exact=True)).to_be_visible()
        self.view("사용량 관리")
        expect(p.locator("#system-approved-count")).to_have_text("AI 사용 승인 회원 1명")
        expect(p.locator("#limit")).to_have_value("0")
        p.locator("#limit-form button").click()
        expect(p.get_by_role("status")).to_have_text("호출 한도를 변경했습니다.")
        self.view("회원 관리")
        customer.get_by_role("button",name="승인 해제",exact=True).click()
        expect(p.get_by_role("status")).to_have_text("권한을 변경했습니다.")

    def test_store_create_assignment_and_public_data(self):
        self.login("system-admin")
        self.view("매장 관리")
        p=self.page
        expect(p.locator("#system-store-list")).to_contain_text("기존 시험 매장")
        uid=self.accounts["system-new-owner"][0]
        p.locator("#system-store-owner").fill(str(uid))
        p.locator("#system-store-name").fill("신규 시험 매장")
        p.locator("#system-store-description").fill("<b>공개 소개</b>")
        try:
            p.locator("#system-store-create").click()
            expect(p.get_by_role("status")).to_have_text("매장을 등록하고 점주를 배정했습니다.")
            expect(p.locator("#system-store-list")).to_contain_text("<b>공개 소개</b>")
            expect(p.locator("#system-store-list b")).to_have_count(0)
            owner=self.http.get("/api/me",headers=self.accounts["system-new-owner"][1]).json()
            self.assertEqual(owner["role"],"store_owner")
            self.view("대시보드")
            expect(p.locator("#system-store-count")).to_have_text("2개")
            self.view("매장 관리")
            self.capture("system-admin-stores.png")
        finally:
            with connect(self.path) as db:
                db.execute("DELETE FROM stores WHERE owner_user_id=?",(uid,))

    def test_role_separation_and_admin_session_cleanup(self):
        self.login("system-admin")
        self.view("회원 관리")
        expect(self.page.locator("#members li")).to_have_count(4)
        self.page.locator("#system-logout").click()
        expect(self.page.get_by_role("status")).to_have_text("로그아웃했습니다.")
        expect(self.page.locator("#system-dashboard")).to_be_hidden()
        expect(self.page.locator("#members li")).to_have_count(0)
        expect(self.page.locator("#system-user-count")).to_have_text("—")
        self.login("system-customer")
        expect(self.page.locator("#chat")).to_be_visible()
        expect(self.page.locator("#system-return")).to_be_hidden()
        expect(self.page.locator("#system-dashboard")).to_be_hidden()
        self.assertEqual(self.http.get("/api/admin/overview",headers=self.accounts["system-customer"][1]).status_code,403)
        self.page.locator("#logout").click()
        expect(self.page.get_by_role("status")).to_have_text("로그아웃했습니다.")
        self.login("system-owner")
        expect(self.page.locator("#owner-dashboard")).to_be_visible()
        expect(self.page.locator("#system-dashboard")).to_be_hidden()
        self.assertEqual(self.http.get("/api/admin/overview",headers=self.accounts["system-owner"][1]).status_code,403)

    def test_read_only_panels_customer_return_and_no_ai_call(self):
        before=len(self.calls)
        self.login("system-admin")
        for label,panel in (("AI 시스템","system-ai-panel"),("보안 및 로그","system-security-panel"),("시스템 설정","system-settings-panel")):
            self.view(label)
            expect(self.page.locator("#"+panel)).to_be_visible()
        expect(self.page.locator("#system-session-seconds")).to_have_text("브라우저 미사용 30분 / 최대 8시간 · 기존 API 900초")
        self.page.locator("#system-customer").click()
        expect(self.page.locator("#chat")).to_be_visible()
        expect(self.page.locator("#system-dashboard")).to_be_hidden()
        expect(self.page.locator("#system-return")).to_be_visible()
        self.page.locator("#system-return").click()
        expect(self.page.locator("#system-dashboard")).to_be_visible()
        self.assertEqual(len(self.calls),before)

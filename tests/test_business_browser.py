import os
import socket
import threading
import time
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

import httpx
import uvicorn
from playwright.sync_api import expect, sync_playwright

from chatbot.app import create_app
from chatbot.provider import mock_response
from chatbot.settings import Settings

TOKEN = "business-browser-fixture-token-32chars"
PASSWORD = "business-browser-fixture-password"


class BusinessBrowserTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        folder=cls.enterClassContext(TemporaryDirectory())
        cls.path=Path(folder)/"business.sqlite3"
        cls.calls=[]
        def provider(req):
            cls.calls.append(req)
            return mock_response(req)
        app=create_app(Settings(cls.path,admin_managed=True,admin_setup_token=TOKEN),transport=httpx.MockTransport(provider))
        listener=cls.enterClassContext(socket.socket())
        listener.bind(("127.0.0.1",0))
        cls.url=f"http://127.0.0.1:{listener.getsockname()[1]}"
        server=uvicorn.Server(uvicorn.Config(app,log_config=None,access_log=False))
        thread=threading.Thread(target=server.run,kwargs={"sockets":[listener]},daemon=True)
        thread.start()
        def stop():
            server.should_exit=True
            thread.join(timeout=5)
        cls.addClassCleanup(stop)
        deadline=time.monotonic()+5
        while not server.started and thread.is_alive() and time.monotonic()<deadline:
            time.sleep(.01)
        if not server.started:
            raise RuntimeError("loopback failed")
        cls.http=cls.enterClassContext(httpx.Client(base_url=cls.url,trust_env=False))
        cls.accounts={}
        for name in ("admin","owner","customer"):
            body={"name":name,"password":PASSWORD}
            r=cls.http.post("/api/auth/register",json=body)
            assert r.status_code==201,r.text
            login=cls.http.post("/api/auth/login",json=body)
            cls.accounts[name]=(r.json()["user_id"],{"Authorization":"Bearer "+login.json()["access_token"]})
        admin=cls.accounts["admin"][1]
        assert cls.http.post("/api/admin/claim",headers=admin,json={"setup_token":TOKEN}).status_code==200
        r=cls.http.post("/api/admin/stores",headers=admin,json={"owner_user_id":cls.accounts["owner"][0],"name":"통합 시험 매장"})
        assert r.status_code==201,r.text
        cls.sid=r.json()["store_id"]
        pw=cls.enterClassContext(sync_playwright())
        cls.browser=cls.enterClassContext(pw.chromium.launch())
        print(f"Business Chromium {cls.browser.version} via Uvicorn IPv4 loopback",flush=True)

    def setUp(self):
        self.page=self.enterContext(self.browser.new_page(viewport={"width":1672,"height":941}))
        self.errors=[]
        self.page.on("pageerror",lambda e:self.errors.append(str(e)))
        self.assertEqual(self.page.goto(self.url).status,200)

    def tearDown(self):
        self.assertEqual(self.errors,[])

    def login(self,name):
        p=self.page
        p.locator("#name").fill(name)
        p.locator("#password").fill(PASSWORD)
        p.locator("#login").click()
        expect(p.get_by_role("status")).to_have_text("로그인했습니다.")

    def owner_view(self,label):
        self.page.locator("#owner-sidebar").get_by_role("button",name=label,exact=True).click()

    def capture(self,name):
        path=os.environ.get("B71_EVIDENCE_DIR")
        if path:
            p=Path(path);p.mkdir(parents=True,exist_ok=True)
            self.page.screenshot(path=str(p/name),full_page=True)

    def test_end_to_end_catalog_chat_reservation_order(self):
        p=self.page
        self.login("owner")
        self.owner_view("메뉴 관리")
        p.locator("#owner-item-name").fill("시험 라떼")
        p.locator("#owner-item-price").fill("4500")
        p.locator("#owner-menu-form button[type=submit]").click()
        expect(p.get_by_role("status")).to_have_text("매장 설정을 저장했습니다.")
        expect(p.locator("#owner-menu-list")).to_contain_text("시험 라떼")
        self.owner_view("FAQ 관리")
        p.locator("#owner-faq-question").fill("주차?")
        p.locator("#owner-faq-answer").fill("공개 주차 안내")
        p.locator("#owner-faq-form button[type=submit]").click()
        expect(p.get_by_role("status")).to_have_text("매장 설정을 저장했습니다.")
        self.owner_view("AI 설정")
        p.locator("#owner-tone").select_option("formal")
        p.locator("#owner-ai-form button[type=submit]").click()
        expect(p.get_by_role("status")).to_have_text("매장 설정을 저장했습니다.")
        self.owner_view("매장 정보")
        p.locator("#owner-hours").fill("10:00-21:00")
        p.locator("#owner-contact-form button[type=submit]").click()
        expect(p.get_by_role("status")).to_have_text("매장 설정을 저장했습니다.")
        p.locator("#owner-logout").click()
        expect(p.get_by_role("status")).to_have_text("로그아웃했습니다.")
        self.login("customer")
        expect(p.locator("#public-menu")).to_contain_text("시험 라떼")
        expect(p.locator("#public-hours")).to_have_text("10:00-21:00")
        p.locator("#question").fill("일반 비공개 시험")
        p.locator("#send").click()
        expect(p.get_by_role("status")).to_have_text("답변을 저장했습니다.")
        p.locator("#share-store").check()
        expect(p.get_by_role("status")).to_contain_text("매장 상담으로")
        expect(p.locator("#history li")).to_have_count(0)
        p.locator("#question").fill("공유 상담 시험")
        p.locator("#send").click()
        expect(p.get_by_role("status")).to_have_text("답변을 저장했습니다.")
        p.locator(".quick-actions").get_by_role("button",name="FAQ 보기",exact=True).click()
        expect(p.locator("#customer-catalog-list")).to_contain_text("공개 주차 안내")
        p.locator(".quick-actions").get_by_role("button",name="예약하기",exact=True).click()
        when=(datetime.now(timezone(timedelta(hours=9)))+timedelta(days=2)).strftime("%Y-%m-%dT%H:%M")
        p.locator("#reservation-when").fill(when)
        p.locator("#customer-reservation-form button").click()
        expect(p.get_by_role("status")).to_contain_text("접수 대기")
        expect(p.locator("#customer-request-list")).to_contain_text("접수 대기")
        p.locator(".quick-actions").get_by_role("button",name="주문하기",exact=True).click()
        p.locator("#order-menu").select_option(label="시험 라떼 · 4,500원")
        p.locator("#order-quantity").fill("2")
        p.locator("#customer-order-form button").click()
        expect(p.get_by_role("status")).to_contain_text("접수 대기")
        expect(p.locator("#customer-request-list")).to_contain_text("9,000원")
        self.capture("business-customer-order.png")
        p.locator("#logout").click()
        expect(p.get_by_role("status")).to_have_text("로그아웃했습니다.")
        self.login("owner")
        expect(p.locator("#owner-chats-today")).to_have_text("1건")
        expect(p.locator("#owner-reservations-today")).to_have_text("1건")
        expect(p.locator("#owner-orders-today")).to_have_text("1건")
        expect(p.locator("#owner-recent")).to_contain_text("공유 상담 시험")
        expect(p.locator("#owner-recent")).not_to_contain_text("일반 비공개 시험")
        self.owner_view("예약 관리")
        p.locator("#owner-request-list").get_by_role("button",name="점주 승인",exact=True).click()
        expect(p.get_by_role("status")).to_have_text("신청 상태를 변경했습니다.")
        self.owner_view("주문 관리")
        p.locator("#owner-request-list").get_by_role("button",name="점주 승인",exact=True).click()
        expect(p.get_by_role("status")).to_have_text("신청 상태를 변경했습니다.")
        self.capture("business-owner-order.png")
        p.locator("#owner-logout").click()
        expect(p.get_by_role("status")).to_have_text("로그아웃했습니다.")
        self.login("customer")
        p.locator(".quick-actions").get_by_role("button",name="주문하기",exact=True).click()
        expect(p.locator("#customer-request-list")).to_contain_text("점주 승인")
        self.assertEqual(len(self.calls),2)

"""Live-web findings reproduced with mock AI and disposable local data only."""
import json
import unittest

from playwright.sync_api import expect

import test_business_browser as fixture
from chatbot.store import connect


class WebReviewTests(unittest.TestCase):
    setUpClass = classmethod(fixture.BusinessBrowserTests.setUpClass.__func__)
    setUp = fixture.BusinessBrowserTests.setUp
    tearDown = fixture.BusinessBrowserTests.tearDown
    login = fixture.BusinessBrowserTests.login

    def test_valid_login_survives_role_initialization_failure_and_retry(self):
        cases = [("customer", "/api/me"), ("customer", "/api/stores?after=0"),
                 ("customer", "/api/me/chats"), ("owner", "/api/owner/activity"),
                 ("admin", "/api/admin/overview")]
        for name, endpoint in cases:
            with self.subTest(role=name, endpoint=endpoint):
                p = self.page
                p.goto(self.url)
                pattern = self.url + endpoint
                p.route(pattern, lambda route: route.fulfill(status=503,
                    content_type="application/json", body=json.dumps({"detail": "DB_UNAVAILABLE"})))
                p.locator("#name").fill(name)
                p.locator("#password").fill(fixture.PASSWORD)
                p.locator("#login").click()
                expect(p.get_by_role("status")).to_contain_text("저장소")
                try:
                    expect(p.locator("#auth")).to_be_hidden()
                    expect(p.locator("#workspace-error")).to_be_visible()
                    for selector in ("#chat", "#owner-dashboard", "#system-dashboard"):
                        expect(p.locator(selector)).to_be_hidden()
                    expect(p.locator("#password")).to_have_value("")
                    p.unroute(pattern)
                    p.locator('#workspace-retry').click()
                    expect(p.locator('#workspace-error')).to_be_hidden()
                    logout = {"customer": "logout", "owner": "owner-logout", "admin": "system-logout"}[name]
                    p.locator("#" + logout).click()
                    expect(p.locator("#auth")).to_be_visible()
                finally:
                    p.unroute(pattern)

    def test_customer_navigation_focus_moves_after_controls_are_enabled(self):
        self.page.set_viewport_size({"width": 390, "height": 800})
        self.login("customer")
        p = self.page
        p.locator("#nav-toggle").click()
        p.locator("#sidebar").get_by_role("button", name="메뉴", exact=True).click()
        expect(p.locator("#sidebar")).to_be_hidden()
        expect(p.locator("#notice-close")).to_be_focused(timeout=1000)
        p.locator("#notice-close").click()
        expect(p.locator("#question")).to_be_focused()
        p.get_by_role("button", name="매장 위치", exact=True).click()
        expect(p.locator("#store-select")).to_be_focused(timeout=1000)

    def test_initial_history_opens_at_latest_turn(self):
        uid = self.accounts["customer"][0]
        with connect(self.path) as db:
            for i in range(12):
                db.execute("INSERT INTO chats(user_id,created_at,question,answer) VALUES (?,?,?,?)",
                    (uid, "2026-12-13T05:18:00+00:00", f"scroll-review-{i}", "모의 시험 답변"))
        self.login("customer")
        self.assertTrue(self.page.locator("#messages").evaluate(
            "el => el.scrollHeight - el.clientHeight - el.scrollTop < 2"),
            "Initial history should show the latest saved turn")

    def test_customer_history_uses_explicit_korean_time_in_utc_browser(self):
        context = self.enterContext(self.browser.new_context(timezone_id="UTC"))
        p = self.enterContext(context.new_page())
        uid = self.accounts["customer"][0]
        with connect(self.path) as db:
            row = db.execute("INSERT INTO chats(user_id,created_at,question,answer) VALUES (?,?,?,?)",
                (uid, "2026-12-13T05:18:00+00:00", "timezone-review", "모의 시험 답변")).lastrowid
        p.goto(self.url)
        p.locator("#name").fill("customer")
        p.locator("#password").fill(fixture.PASSWORD)
        p.locator("#login").click()
        expect(p.get_by_role("status")).to_have_text("로그인했습니다.")
        time = p.locator(f"#turn-{row} time")
        expect(time).to_contain_text("오후 2:18", timeout=1000)
        expect(time).to_contain_text("한국 시간")
        expect(time).to_have_attribute("datetime", "2026-12-13T05:18:00+00:00")

    def test_role_previews_fit_small_screens_with_long_store_name(self):
        owner = self.accounts["owner"][1]
        previous = self.http.get("/api/owner/store", headers=owner).json()
        self.assertEqual(self.http.put("/api/owner/store", headers=owner,
            json={"name": "긴이름매장" * 12, "description": "합성 반응형 시험"}).status_code, 200)
        try:
            for name in ("customer", "owner", "admin"):
                self.page.goto(self.url)
                self.login(name)
                if name != "customer":
                    self.page.locator("#" + ("owner-customer" if name == "owner" else "system-customer")).click()
                    expect(self.page.locator("#chat")).to_be_visible()
                for width in (320, 375, 390, 768, 1024, 1440):
                    with self.subTest(role=name, width=width):
                        self.page.set_viewport_size({"width": width, "height": 800})
                        self.assertTrue(self.page.evaluate("document.documentElement.scrollWidth <= innerWidth"))
                        for selector in ("#logout", "#owner-return" if name == "owner" else "#system-return" if name == "admin" else "#send"):
                            self.assertTrue(self.page.locator(selector).evaluate(
                                "el => {const r=el.getBoundingClientRect(); return r.left>=0 && r.right<=innerWidth;}"))
                self.page.locator('#workspace-logout').click()
                expect(self.page.locator('#auth')).to_be_visible()
        finally:
            self.http.put("/api/owner/store", headers=owner,
                json={"name": previous["name"], "description": previous["description"]})


if __name__ == "__main__":
    unittest.main(verbosity=2)

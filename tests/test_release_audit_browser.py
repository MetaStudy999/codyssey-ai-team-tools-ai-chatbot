"""Targeted browser failure checks; synthetic accounts and isolated loopback only."""
import unittest
from playwright.sync_api import expect
import test_business_browser as fixture
from chatbot.store import connect


class ReleaseBrowserAudit(unittest.TestCase):
    setUpClass = classmethod(fixture.BusinessBrowserTests.setUpClass.__func__)
    setUp = fixture.BusinessBrowserTests.setUp
    tearDown = fixture.BusinessBrowserTests.tearDown
    login = fixture.BusinessBrowserTests.login

    def test_admin_chart_has_distinct_axis_labels(self):
        self.login("admin")
        labels=self.page.locator("#system-chart text[x='37']").all_text_contents()
        self.assertEqual(len(labels),5)
        self.assertEqual(len(set(labels)),len(labels),"Axis ticks should not repeat integer labels")

    def test_lost_order_response_same_page_reuses_request_key(self):
        owner=self.accounts["owner"][1]
        catalog=self.http.get("/api/owner/catalog",headers=owner).json()
        catalog.pop("store_id")
        catalog["menu"]=[{"id":"audit-coffee","name":"Audit coffee","price":2000,"available":True}]
        self.assertEqual(self.http.put("/api/owner/catalog",headers=owner,json=catalog).status_code,200)
        self.login("customer")
        p=self.page
        p.locator(".quick-actions").get_by_role("button",name="주문하기",exact=True).click()
        p.locator("#order-menu").select_option("audit-coffee")
        keys=[]
        def lose_first(route):
            keys.append(route.request.post_data_json["request_key"])
            if len(keys)==1:
                self.assertEqual(route.fetch().status,201)
                route.abort("failed")
            else:
                route.continue_()
        p.route(f"**/api/stores/{self.sid}/requests",lose_first)
        p.locator("#customer-order-form button").click()
        expect(p.get_by_role("status")).to_contain_text("응답을 확인하지 못했습니다")
        p.locator("#customer-order-form button").click()
        expect(p.get_by_role("status")).to_contain_text("접수 대기")
        self.assertEqual(len(keys),2)
        self.assertEqual(keys[0],keys[1])
        data=self.http.get(f"/api/me/store-requests?sid={self.sid}",headers=self.accounts["customer"][1]).json()
        self.assertEqual(len([r for r in data["requests"] if r["details"].get("menu_id")=="audit-coffee"]),1)

    def test_catalog_failure_does_not_leave_hidden_shared_history(self):
        with connect(self.path) as db:
            for i in range(100):
                uid=db.execute("INSERT INTO users(name) VALUES (?)",(f"audit-pagination-{i}",)).lastrowid
                db.execute("INSERT INTO stores(owner_user_id,name) VALUES (?,?)",(uid,f"Audit pagination {i}"))
        self.login("customer")
        p=self.page
        expect(p.locator("#store-more")).to_be_visible()
        p.locator("#share-store").check()
        expect(p.get_by_role("status")).to_contain_text("매장 상담으로")
        p.locator("#question").fill("AUDIT_SHARED_HISTORY")
        p.locator("#send").click()
        expect(p.get_by_role("status")).to_have_text("답변을 저장했습니다.")
        expect(p.locator("#history")).to_contain_text("AUDIT_SHARED_HISTORY")
        p.route(f"**/api/stores/{self.sid}/catalog",lambda route:route.abort("failed"))
        p.locator("#store-more").click()
        expect(p.get_by_role("status")).to_contain_text("응답을 확인하지 못했습니다")
        state=p.evaluate("""() => ({
            visible: !document.getElementById('share-store-label').hidden,
            consent: document.getElementById('share-store').checked,
            scope: chatScope(),
            history: document.getElementById('history').textContent.includes('AUDIT_SHARED_HISTORY')
        })""")
        safe=(state["visible"] and state["consent"] and state["scope"]==self.sid) or (not state["consent"] and not state["history"])
        self.assertTrue(safe,"Catalog failure must not silently switch scope while keeping shared conversation visible: "+str(state))

    def test_owner_line_chart_and_integer_axis(self):
        self.login("owner")
        chart=self.page.locator("#owner-trend svg")
        expect(chart).to_be_visible()
        expect(chart.locator("polyline")).to_have_count(1)
        expect(chart.locator("circle")).to_have_count(7)
        labels=chart.locator("text[x='37']").all_text_contents()
        self.assertEqual(len(labels),5)
        self.assertEqual(len(set(labels)),5)
        expect(self.page.locator("#owner-trend .owner-trend-summary")).to_contain_text("건")

    def test_failed_store_switch_clears_previous_scope(self):
        with connect(self.path) as db:
            uid=db.execute("INSERT INTO users(name) VALUES (?)",("audit-switch-other-owner",)).lastrowid
            other=db.execute("INSERT INTO stores(owner_user_id,name) VALUES (?,?)",(uid,"Audit other store")).lastrowid
        self.login("customer")
        p=self.page
        p.locator("#share-store").check()
        expect(p.get_by_role("status")).to_contain_text("매장 상담으로")
        p.locator("#question").fill("AUDIT_OLD_SCOPE_ONLY")
        p.locator("#send").click()
        expect(p.get_by_role("status")).to_have_text("답변을 저장했습니다.")
        expect(p.locator("#history")).to_contain_text("AUDIT_OLD_SCOPE_ONLY")
        # Other tests seed 100 stores. Load the real next page before
        # injecting a failure for the target store, rather than timing out.
        option=p.locator(f'#store-select option[value="{other}"]')
        for _ in range(3):
            if option.count():
                break
            expect(p.locator("#store-more")).to_be_visible()
            p.locator("#store-more").click()
            expect(p.locator("#store-select")).to_be_enabled()
        expect(option).to_have_count(1)
        expect(p.locator("#share-store")).to_be_checked()
        expect(p.locator("#history")).to_contain_text("AUDIT_OLD_SCOPE_ONLY")
        pattern=f"**/api/stores/{other}/catalog"
        p.route(pattern,lambda route:route.abort("failed"))
        p.locator("#store-select").select_option(str(other))
        expect(p.get_by_role("status")).to_contain_text("응답을 확인하지 못했습니다")
        expect(p.locator("#share-store-label")).to_be_hidden()
        expect(p.locator("#share-store")).not_to_be_checked()
        expect(p.locator("#history")).not_to_contain_text("AUDIT_OLD_SCOPE_ONLY")
        self.assertIsNone(p.evaluate("chatScope()"))
        p.unroute(pattern)
        p.locator("#store-select").select_option(str(self.sid))
        expect(p.locator("#share-store-label")).to_be_visible()
        expect(p.locator("#share-store")).not_to_be_checked()
        p.locator("#share-store").check()
        expect(p.locator("#history")).to_contain_text("AUDIT_OLD_SCOPE_ONLY")


class VisualRefinementAudit(unittest.TestCase):
    setUpClass = classmethod(fixture.BusinessBrowserTests.setUpClass.__func__)
    setUp = fixture.BusinessBrowserTests.setUp
    tearDown = fixture.BusinessBrowserTests.tearDown
    login = fixture.BusinessBrowserTests.login

    def test_customer_visual_layout_and_real_menu_tiles(self):
        catalog=self.http.get("/api/owner/catalog",headers=self.accounts["owner"][1]).json()
        catalog.pop("store_id")
        catalog["menu"]=[{"id":"visual-coffee","name":"실제 시험 메뉴","price":3500,"available":True}]
        self.assertEqual(self.http.put("/api/owner/catalog",headers=self.accounts["owner"][1],json=catalog).status_code,200)
        self.login("customer")
        p=self.page
        expect(p.locator("#chat .hero-robot")).to_be_visible()
        expect(p.locator("#chat .hero-cafe")).to_be_visible()
        expect(p.locator("#public-menu li")).to_have_count(1)
        expect(p.locator("#public-menu li")).to_contain_text("실제 시험 메뉴")
        expect(p.locator("#public-menu li")).to_contain_text("3,500원")
        for width,height in [(1672,941),(375,800)]:
            p.set_viewport_size({"width":width,"height":height})
            p.evaluate("window.scrollTo(0,0)")
            self.assertTrue(p.evaluate("document.documentElement.scrollWidth <= innerWidth"))
            self.assertTrue(p.evaluate("document.querySelector('#ask').getBoundingClientRect().bottom <= innerHeight + 2"))
        expect(p.locator("#chat .hero-cafe")).to_be_hidden()

    def test_owner_visual_real_recent_and_line_chart(self):
        r=self.http.post("/api/chat",headers=self.accounts["customer"][1],json={"question":"시각 검증 문의","store_id":self.sid,"share_with_store":True})
        self.assertEqual(r.status_code,200,r.text)
        self.login("owner")
        p=self.page
        expect(p.locator("#owner-dashboard .hero-robot")).to_be_visible()
        expect(p.locator("#owner-recent")).to_contain_text("시각 검증 문의")
        expect(p.locator("#owner-recent time")).to_have_count(1)
        expect(p.locator("#owner-trend svg polyline")).to_have_count(1)
        p.set_viewport_size({"width":375,"height":800})
        self.assertTrue(p.evaluate("document.documentElement.scrollWidth <= innerWidth"))
        self.assertTrue(p.evaluate("document.querySelector('#owner-recent').getBoundingClientRect().top < document.querySelector('#owner-trend').getBoundingClientRect().top"))

    def test_system_visual_and_real_status(self):
        self.login("admin")
        p=self.page
        expect(p.locator("#system-dashboard .hero-robot")).to_be_visible()
        expect(p.locator("#system-dashboard .hero-server")).to_be_visible()
        expect(p.locator("#system-response-rate")).to_have_text("미측정")
        expect(p.locator("#system-ai")).to_have_text("모의 AI 모드")
        p.set_viewport_size({"width":375,"height":800})
        expect(p.locator("#system-dashboard .hero-server")).to_be_hidden()
        self.assertTrue(p.evaluate("document.documentElement.scrollWidth <= innerWidth"))

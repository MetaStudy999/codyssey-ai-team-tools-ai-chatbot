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

"""Focused keyboard and accessible-name checks, isolated synthetic data only."""
import unittest
from playwright.sync_api import expect
import test_business_browser as fixture

class KeyboardAccessibilityAudit(unittest.TestCase):
    setUpClass = classmethod(fixture.BusinessBrowserTests.setUpClass.__func__)
    setUp = fixture.BusinessBrowserTests.setUp
    tearDown = fixture.BusinessBrowserTests.tearDown

    def tab_to(self, selector):
        p = self.page
        for _ in range(100):
            p.keyboard.press("Tab")
            if p.evaluate("(s) => document.activeElement.matches(s)", selector):
                self.assertTrue(p.evaluate("document.activeElement.matches(':focus-visible')"))
                self.assertTrue(p.evaluate("""() => {
                    const s=getComputedStyle(document.activeElement);
                    return s.outlineStyle !== 'none' && parseFloat(s.outlineWidth) > 0;
                }"""), selector + " focus indicator")
                return
        self.fail("Tab could not reach " + selector)

    def keyboard_login(self, name, width=1440):
        p=self.page
        p.set_viewport_size({"width":width,"height":800})
        expect(p.locator("#auth").get_by_label("사용자 이름", exact=True)).to_be_visible()
        expect(p.locator("#auth").get_by_label("비밀번호", exact=True)).to_be_visible()
        self.tab_to("#name")
        p.keyboard.type(name)
        self.tab_to("#password")
        p.keyboard.type(fixture.PASSWORD)
        self.tab_to("#login")
        p.keyboard.press("Enter")
        expect(p.get_by_role("status")).to_have_text("로그인했습니다.")

    def layout(self, root):
        p=self.page
        for width in (320, 375, 390, 1440):
            p.set_viewport_size({"width":width,"height":800})
            self.assertTrue(p.evaluate("document.documentElement.scrollWidth <= innerWidth"),
                            root + " horizontal overflow at " + str(width))
        p.set_viewport_size({"width":390,"height":800})
        self.assertEqual(p.locator("html").get_attribute("lang"), "ko")

    def menu_keyboard(self, toggle, sidebar):
        p=self.page
        self.tab_to(toggle)
        expect(p.locator(toggle)).to_have_attribute("aria-expanded","false")
        p.keyboard.press("Enter")
        expect(p.locator(sidebar)).to_be_visible()
        expect(p.locator(toggle)).to_have_attribute("aria-expanded","true")
        p.keyboard.press("Enter")
        expect(p.locator(sidebar)).to_be_hidden()
        expect(p.locator(toggle)).to_have_attribute("aria-expanded","false")

    def test_customer_keyboard_question_and_logout(self):
        self.keyboard_login("customer",390)
        p=self.page
        expect(p.locator("#chat")).to_be_visible()
        self.layout("customer")
        self.menu_keyboard("#nav-toggle","#sidebar")
        expect(p.get_by_role("textbox",name="질문",exact=True)).to_be_visible()
        expect(p.get_by_role("button",name="보내기",exact=True)).to_be_visible()
        self.tab_to("#question")
        p.keyboard.type("keyboard accessibility fixture")
        self.tab_to("#send")
        p.keyboard.press("Enter")
        expect(p.get_by_role("status")).to_have_text("답변을 저장했습니다.")
        expect(p.locator("#history")).to_contain_text("keyboard accessibility fixture")
        self.tab_to("#logout")
        p.keyboard.press("Enter")
        expect(p.locator("#auth")).to_be_visible()
        print("A11Y customer keyboard login/menu/question/send/logout PASS",flush=True)

    def test_owner_keyboard_profile_and_logout(self):
        self.keyboard_login("owner",390)
        p=self.page
        expect(p.locator("#owner-dashboard")).to_be_visible()
        self.layout("owner")
        self.menu_keyboard("#owner-nav-toggle","#owner-sidebar")
        self.tab_to("#owner-nav-toggle")
        p.keyboard.press("Enter")
        self.tab_to('#owner-sidebar [data-owner-view="store"]')
        p.keyboard.press("Enter")
        expect(p.locator("#owner-profile-panel")).to_be_visible()
        expect(p.locator("#owner-form").get_by_label("매장 이름",exact=True)).to_be_visible()
        expect(p.locator("#owner-form").get_by_label("매장 소개",exact=True)).to_be_visible()
        self.tab_to("#owner-name")
        self.tab_to("#owner-description")
        self.tab_to("#owner-save")
        p.keyboard.press("Enter")
        expect(p.get_by_role("status")).to_have_text("매장 정보를 저장했습니다.")
        self.tab_to("#owner-logout")
        p.keyboard.press("Enter")
        expect(p.locator("#auth")).to_be_visible()
        print("A11Y owner keyboard login/menu/profile/save/logout PASS",flush=True)

    def test_admin_keyboard_members_stores_and_logout(self):
        self.keyboard_login("admin",390)
        p=self.page
        expect(p.locator("#system-dashboard")).to_be_visible()
        self.layout("admin")
        self.menu_keyboard("#system-nav-toggle","#system-sidebar")
        self.tab_to('.system-bottom-nav [data-system-view="users"]')
        p.keyboard.press("Enter")
        expect(p.locator("#system-members-panel")).to_be_visible()
        self.tab_to('.system-bottom-nav [data-system-view="stores"]')
        p.keyboard.press("Enter")
        expect(p.locator("#system-stores-panel")).to_be_visible()
        expect(p.locator("#system-store-form").get_by_label("점주 회원 ID",exact=True)).to_be_visible()
        expect(p.locator("#system-store-form").get_by_label("매장 이름",exact=True)).to_be_visible()
        self.tab_to("#system-store-owner")
        self.tab_to("#system-store-name")
        self.tab_to("#system-store-description")
        self.tab_to("#system-store-create")
        self.tab_to("#system-logout")
        p.keyboard.press("Enter")
        expect(p.locator("#auth")).to_be_visible()
        print("A11Y admin keyboard login/menu/members/store-form/logout PASS",flush=True)

if __name__ == "__main__":
    unittest.main(verbosity=2)

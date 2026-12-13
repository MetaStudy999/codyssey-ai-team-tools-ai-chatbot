"""Real Chromium: persistent login, role navigation and recoverable errors."""
import json
import time
import unittest
from datetime import datetime, timezone

from playwright.sync_api import expect

import test_membership_browser as fixture
from chatbot.auth import Auth
from chatbot.store import connect


class WorkspaceBrowserTests(unittest.TestCase):
    setUpClass = classmethod(fixture.MembershipBrowserTests.setUpClass.__func__)
    setUp = fixture.MembershipBrowserTests.setUp
    tearDown = fixture.MembershipBrowserTests.tearDown
    login = fixture.MembershipBrowserTests.login
    capture = fixture.MembershipBrowserTests.capture

    def new_page(self):
        context=self.enterContext(self.browser.new_context(viewport={'width':1440,'height':900}))
        page=self.enterContext(context.new_page())
        page.on('pageerror',lambda error:self.errors.append(str(error)))
        self.assertEqual(page.goto(self.url).status,200)
        expect(page.get_by_role('button',name='고객 회원가입',exact=True)).to_be_visible()
        return page

    def test_reload_direct_link_and_new_tab_restore_without_password(self):
        p=self.page
        p.clock.set_fixed_time(datetime(2036,1,1,tzinfo=timezone.utc))
        p.goto(self.url+'/#profile')
        self.login('최고관리자')
        expect(p.locator('#member-profile-panel')).to_be_visible()
        expect(p.locator('#workspace-navigation')).to_be_visible()
        p.reload()
        expect(p.locator('#member-profile-panel')).to_be_visible()
        expect(p.locator('#auth')).to_be_hidden()
        q=self.enterContext(p.context.new_page())
        q.goto(self.url+'/#api-catalog')
        expect(q.locator('#api-count')).to_have_text('36개')
        expect(q.locator('#workspace-account')).to_contain_text('최고관리자')
        expect(q.locator('body')).to_have_attribute('data-role','super_admin')
        self.assertEqual(q.locator('#workspace-navigation .sidebar').evaluate('(e)=>getComputedStyle(e).backgroundColor'),'rgb(124, 45, 18)')
        self.assertEqual(q.evaluate('Object.keys(localStorage).length+Object.keys(sessionStorage).length'),0)
        self.assertNotIn('b71_session',q.evaluate('document.cookie'))
        self.assertEqual(q.locator('#password').input_value(),'')

    def test_all_four_roles_keep_navigation_on_profile_and_managed_pages(self):
        p=self.page
        for name,role in [('고객','customer'),('점주','store_owner'),('시스템','system_admin'),('최고관리자','super_admin')]:
            self.login(name)
            expect(p.locator('#workspace-account')).to_contain_text(name)
            nav=p.locator('#workspace-navigation')
            expect(nav).to_be_visible()
            nav.get_by_role('button',name='내 정보 수정',exact=True).click()
            expect(p.locator('#member-profile-panel')).to_be_visible()
            expect(nav).to_be_visible()
            p.reload()
            expect(p.locator('#member-profile-panel')).to_be_visible()
            expect(p.locator('body')).to_have_attribute('data-role',role)
            if role in ('system_admin','super_admin'):
                nav.get_by_role('button',name='API 목록',exact=True).click()
                expect(p.locator('#api-count')).to_have_text('36개')
                expect(nav).to_be_visible()
                p.reload()
                expect(p.locator('#api-count')).to_have_text('36개')
                expect(p.locator('body')).to_have_attribute('data-role',role)
            nav.get_by_role('button',name='내 업무 홈',exact=True).click()
            expect(p.locator('#member-profile-panel')).to_be_hidden()
            p.locator('#workspace-logout').click()
            expect(p.locator('#auth')).to_be_visible()

    def test_menu_from_detached_page_opens_owner_and_system_destination(self):
        p=self.page
        self.login('점주')
        nav=p.locator('#workspace-navigation')
        nav.get_by_role('button',name='내 정보 수정',exact=True).click()
        nav.locator('[data-owner-view="menu"]').click()
        expect(p.locator('#owner-menu-form')).to_be_visible()
        self.assertTrue(p.url.endswith('#owner/menu'))
        p.reload()
        expect(p.locator('#owner-menu-form')).to_be_visible()
        p.locator('#workspace-logout').click()
        self.login('시스템')
        nav.get_by_role('button',name='API 목록',exact=True).click()
        nav.locator('[data-system-view="stores"]').click()
        expect(p.locator('#system-stores-panel')).to_be_visible()
        p.reload()
        expect(p.locator('#system-stores-panel')).to_be_visible()
        nav.get_by_role('button',name='실제 AI 사용 승인',exact=True).click()
        expect(p.locator('#admin')).to_be_visible()
        p.reload()
        expect(p.locator('#admin')).to_be_visible()
        expect(p.locator('#member-management-panel')).to_be_hidden()

    def test_logout_in_one_tab_clears_other_tab_and_reload_stays_signed_out(self):
        p=self.page;self.login('최고관리자')
        q=self.enterContext(p.context.new_page());q.goto(self.url+'/#api-catalog')
        expect(q.locator('#api-count')).to_have_text('36개')
        p.locator('#workspace-logout').click()
        expect(q.locator('#auth')).to_be_visible()
        expect(q.locator('#api-catalog-panel')).to_be_hidden()
        self.assertNotIn('#',p.url)
        self.assertNotIn('#',q.url)
        q.reload();expect(q.locator('#auth')).to_be_visible()

    def test_server_error_after_login_keeps_session_and_retry_recovers(self):
        p=self.page
        url=self.url+'/api/admin/overview'
        p.route(url,lambda route:route.fulfill(status=503,content_type='application/json',body=json.dumps({'detail':'DB_UNAVAILABLE'})))
        p.locator('#name').fill('시스템');p.locator('#password').fill('happy1004');p.locator('#login').click()
        expect(p.locator('#workspace-error')).to_be_visible()
        expect(p.locator('#auth')).to_be_hidden()
        expect(p.locator('#workspace-navigation')).to_be_visible()
        p.unroute(url);p.locator('#workspace-retry').click()
        expect(p.locator('#system-dashboard')).to_be_visible()
        expect(p.locator('#workspace-error')).to_be_hidden()

    def test_forbidden_refreshes_role_without_logging_out_valid_session(self):
        p=self.page;self.login('시스템')
        p.locator('#workspace-navigation [data-system-view="users"]').click()
        expect(p.locator('#membership-list .member-card').first).to_be_visible()
        p.locator('#workspace-navigation').get_by_role('button',name='API 목록',exact=True).click()
        expect(p.locator('#api-count')).to_have_text('36개')
        with connect(self.path) as db:
            db.execute("UPDATE member_accounts SET status='suspended' WHERE user_id=?",(self.ids['system_admin'],))
        try:
            p.locator('#api-reload').click()
            expect(p.locator('#membership-pending')).to_be_visible()
            expect(p.locator('#auth')).to_be_hidden()
            expect(p.locator('#api-catalog-panel')).to_be_hidden()
            self.assertEqual(p.locator('#api-groups tbody tr').count(),0)
            self.assertEqual(p.locator('#membership-list').locator('li').count(),0)
        finally:
            with connect(self.path) as db:
                db.execute("UPDATE member_accounts SET status='approved' WHERE user_id=?",(self.ids['system_admin'],))

    def test_idle_warning_activity_renewal_and_expiry_return_to_requested_page(self):
        p=self.page;self.login('최고관리자')
        cookie=next(c['value'] for c in p.context.cookies() if c['name']=='b71_session')
        key=Auth._token_hash(cookie)
        with connect(self.path) as db:db.execute('UPDATE sessions SET expires_at=? WHERE token_hash=?',(time.time()+240,key))
        p.goto(self.url+'/#profile')
        p.reload()  # hash-only navigation retains the document; reload the simulated server clock state
        expect(p.locator('#member-profile-panel')).to_be_visible()
        expect(p.locator('#workspace-session-warning')).to_be_visible()
        q=self.enterContext(p.context.new_page());q.goto(self.url+'/#profile')
        expect(q.locator('#workspace-session-warning')).to_be_visible()
        p.locator('#workspace-extend').click()
        expect(p.locator('#workspace-session-warning')).to_be_hidden()
        expect(q.locator('#workspace-session-warning')).to_be_hidden()
        with connect(self.path) as db:
            self.assertGreater(db.execute('SELECT expires_at FROM sessions WHERE token_hash=?',(key,)).fetchone()[0],time.time()+1700)
            db.execute('UPDATE sessions SET expires_at=0 WHERE token_hash=?',(key,))
        p.reload();expect(p.locator('#auth')).to_be_visible()
        self.login('최고관리자');expect(p.locator('#member-profile-panel')).to_be_visible()

    def test_responsive_navigation_toggle_theme_and_no_overflow(self):
        p=self.page
        for name,role in [('고객','customer'),('점주','store_owner'),('시스템','system_admin'),('최고관리자','super_admin')]:
            p.set_viewport_size({'width':1440,'height':900});self.login(name)
            p.locator('#workspace-navigation').get_by_role('button',name='내 정보 수정',exact=True).click()
            for width in [320,375,768,1024,1440]:
                p.set_viewport_size({'width':width,'height':900})
                if width<=800:
                    p.locator('#workspace-toggle').click();expect(p.locator('#workspace-navigation .sidebar')).to_be_visible()
                    p.keyboard.press('Escape');expect(p.locator('#workspace-toggle')).to_be_focused()
                    expect(p.locator('#workspace-navigation .sidebar')).to_be_hidden()
                else:expect(p.locator('#workspace-navigation .sidebar')).to_be_visible()
                self.assertTrue(p.evaluate('document.documentElement.scrollWidth<=innerWidth'),(role,width))
            self.capture(role+'-common-menu-desktop.png')
            p.set_viewport_size({'width':375,'height':900});p.locator('#workspace-toggle').click()
            self.capture(role+'-common-menu-mobile.png')
            p.locator('#workspace-logout').click();expect(p.locator('#auth')).to_be_visible()

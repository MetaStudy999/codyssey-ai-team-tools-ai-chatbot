"""Real Chromium UI tests against a loopback mock server and disposable demo DB."""
import os
import socket
import threading
import time
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import httpx
import uvicorn
from playwright.sync_api import expect, sync_playwright

from chatbot.app import create_app
from chatbot.membership_admin import seed_demo
from chatbot.settings import Settings

PASSWORD = 'membership-browser-password-12'


class MembershipBrowserTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        folder = cls.enterClassContext(TemporaryDirectory())
        cls.path = Path(folder) / 'browser.sqlite3'
        with patch.dict(os.environ, {'APP_ENV': 'test', 'AI_MODE': 'mock', 'B71_DEMO_SEED': 'YES'}, clear=True):
            cls.ids = seed_demo(cls.path)
        app = create_app(Settings(cls.path, admin_managed=True, membership_enabled=True, demo_mode=True))
        listener = cls.enterClassContext(socket.socket())
        listener.bind(('127.0.0.1', 0))
        cls.url = f'http://127.0.0.1:{listener.getsockname()[1]}'
        server = uvicorn.Server(uvicorn.Config(app, log_config=None, access_log=False))
        thread = threading.Thread(target=server.run, kwargs={'sockets': [listener]}, daemon=True)
        thread.start()
        def stop():
            server.should_exit = True
            thread.join(timeout=5)
        cls.addClassCleanup(stop)
        deadline = time.monotonic() + 5
        while not server.started and thread.is_alive() and time.monotonic() < deadline:
            time.sleep(.01)
        if not server.started:
            raise RuntimeError('loopback server did not start')
        cls.http = cls.enterClassContext(httpx.Client(base_url=cls.url, trust_env=False))
        cls.headers = {}
        for role, name in [('customer', '고객'), ('store_owner', '점주'), ('system_admin', '시스템'), ('super_admin', '최고관리자')]:
            r = cls.http.post('/api/auth/login', json={'name': name, 'password': 'happy1004'})
            assert r.status_code == 200, r.text
            cls.headers[role] = {'Authorization': 'Bearer ' + r.json()['access_token']}
        cls.sid = cls.http.get('/api/me', headers=cls.headers['store_owner']).json()['store_id']
        pw = cls.enterClassContext(sync_playwright())
        cls.browser = cls.enterClassContext(pw.chromium.launch())
        print('Membership Chromium', cls.browser.version, 'loopback mock only', flush=True)

    def setUp(self):
        self.errors = []
        self.page = self.new_page()

    def new_page(self):
        context = self.enterContext(self.browser.new_context(viewport={'width': 1440, 'height': 900}))
        page = self.enterContext(context.new_page())
        page.on('pageerror', lambda e: self.errors.append(str(e)))
        self.assertEqual(page.goto(self.url).status, 200)
        expect(page.get_by_role('button', name='고객 회원가입', exact=True)).to_be_visible()
        return page

    def tearDown(self):
        self.assertEqual(self.errors, [])

    def login(self, name, password='happy1004', page=None):
        p = page or self.page
        p.locator('#name').fill(name)
        p.locator('#password').fill(password)
        p.locator('#login').click()
        expect(p.get_by_role('status')).to_have_text('로그인했습니다.')

    def manage(self, name, page=None):
        p = page or self.page
        if name == '점주':
            p.locator('#owner-sidebar').get_by_role('button', name='회원 관리', exact=True).click()
        elif name == '시스템':
            p.locator('#system-sidebar').get_by_role('button', name='회원 관리', exact=True).click()
        else:
            p.locator('#super-review').click()
        expect(p.locator('#member-management-panel')).to_be_visible()

    def capture(self, name):
        folder = os.environ.get('B71_EVIDENCE_DIR')
        if folder:
            target = Path(folder)
            target.mkdir(parents=True, exist_ok=True)
            self.page.screenshot(path=str(target/name), full_page=True)

    def test_three_signup_forms_pending_status_and_upper_approval(self):
        for name, label, role, approver in [('ui-customer', '고객', 'customer', '점주'),
                ('ui-owner', '점주', 'store_owner', '시스템'), ('ui-system', '시스템 관리자', 'system_admin', '최고관리자')]:
            with self.subTest(role=role):
                p = self.page
                p.goto(self.url)
                p.get_by_role('button', name=label+' 회원가입', exact=True).click()
                expect(p.locator('#signup-title')).to_have_text(label+' 회원가입 신청')
                self.assertEqual(p.locator('#signup-role option').count(), 3)
                p.locator('#signup-name').fill(name)
                p.locator('#signup-password').fill(PASSWORD)
                p.locator('#signup-confirm').fill(PASSWORD)
                if role == 'customer':
                    p.locator('#signup-store').select_option(str(self.sid))
                elif role == 'store_owner':
                    p.locator('#signup-store-name').fill('UI 신규 매장')
                else:
                    p.locator('#signup-reason').fill('운영 지원 신청')
                p.locator('#signup button[type=submit]').click()
                expect(p.get_by_role('status')).to_contain_text('가입 신청 완료')
                self.login(name, PASSWORD)
                expect(p.locator('#membership-pending')).to_be_visible()
                expect(p.locator('#member-pending-status')).to_contain_text('승인 대기')
                expect(p.locator('#chat')).to_be_hidden()
                actor = self.new_page()
                self.login(approver, page=actor)
                self.manage(approver, actor)
                actor.locator('#member-query').fill(name)
                actor.locator('#member-search button').click()
                row = actor.locator('#membership-list .member-card').filter(has=actor.get_by_role('heading', name=name+' (#', exact=False))
                row.get_by_role('button', name='가입 승인', exact=True).click()
                expect(actor.get_by_role('status')).to_have_text('가입 신청을 처리했습니다.')
                p.locator('#member-status-refresh').click()
                expect(p.locator('#membership-pending')).to_be_hidden()
                expect(p.locator({'customer':'#chat','store_owner':'#owner-dashboard','system_admin':'#system-dashboard'}[role])).to_be_visible()
                actor.close()
                p.locator('#workspace-logout').click()
                expect(p.locator('#auth')).to_be_visible()

    def test_pending_customer_automatically_observes_owner_approval(self):
        p = self.page
        name = 'ui-auto-approval'
        p.get_by_role('button', name='고객 회원가입', exact=True).click()
        p.locator('#signup-name').fill(name)
        p.locator('#signup-password').fill(PASSWORD)
        p.locator('#signup-confirm').fill(PASSWORD)
        p.locator('#signup-store').select_option(str(self.sid))
        p.locator('#signup button[type=submit]').click()
        expect(p.get_by_role('status')).to_contain_text('가입 신청 완료')
        self.login(name, PASSWORD)
        expect(p.locator('#membership-pending')).to_be_visible()
        expect(p.locator('#member-approval-watch')).to_contain_text('10초마다')
        # Pending polls must not count as activity or change the screen.
        with p.expect_request(lambda req: req.url.endswith('/api/me/membership'), timeout=18000) as poll:
            pass
        self.assertEqual(poll.value.method, 'GET')
        self.assertNotIn('x-b71-activity', poll.value.headers)
        expect(p.locator('#membership-pending')).to_be_visible()
        expect(p.locator('#chat')).to_be_hidden()
        actor = self.new_page()
        self.login('점주', page=actor)
        self.manage('점주', actor)
        actor.locator('#member-query').fill(name)
        actor.locator('#member-search button').click()
        row = actor.locator('#membership-list .member-card').filter(has=actor.get_by_role('heading', name=name+' (#', exact=False))
        row.get_by_role('button', name='가입 승인', exact=True).click()
        expect(actor.get_by_role('status')).to_have_text('가입 신청을 처리했습니다.')
        actor.close()
        p.bring_to_front()
        # No manual refresh, navigation or second login.
        expect(p.locator('#membership-pending')).to_be_hidden(timeout=20000)
        expect(p.locator('#chat')).to_be_visible()
        expect(p.locator('#workspace-navigation #sidebar')).to_be_visible()
        self.assertTrue(p.evaluate('memberApprovalTimer === null'))
        p.locator('#workspace-logout').click()
        expect(p.locator('#auth')).to_be_visible()
        self.assertTrue(p.evaluate('memberApprovalTimer === null'))

    def test_pending_poll_recovers_from_network_error_and_stops_on_rejection(self):
        p = self.page
        name = 'ui-auto-rejected'
        p.get_by_role('button', name='고객 회원가입', exact=True).click()
        p.locator('#signup-name').fill(name)
        p.locator('#signup-password').fill(PASSWORD)
        p.locator('#signup-confirm').fill(PASSWORD)
        p.locator('#signup-store').select_option(str(self.sid))
        p.locator('#signup button[type=submit]').click()
        expect(p.get_by_role('status')).to_contain_text('가입 신청 완료')
        self.login(name, PASSWORD)
        expect(p.locator('#membership-pending')).to_be_visible()
        p.route('**/api/me/membership', lambda route: route.fulfill(
            status=503, json={'detail': 'DB_UNAVAILABLE'}), times=1)
        expect(p.locator('#member-approval-watch')).to_contain_text('확인하지 못했습니다', timeout=18000)
        expect(p.locator('#membership-pending')).to_be_visible()
        expect(p.locator('#chat')).to_be_hidden()
        actor = self.new_page()
        self.login('점주', page=actor)
        self.manage('점주', actor)
        actor.locator('#member-query').fill(name)
        actor.locator('#member-search button').click()
        row = actor.locator('#membership-list .member-card').filter(has=actor.get_by_role('heading', name=name+' (#', exact=False))
        row.locator('textarea').fill('Synthetic rejection test')
        row.get_by_role('button', name='가입 반려', exact=True).click()
        expect(actor.get_by_role('status')).to_have_text('가입 신청을 처리했습니다.')
        actor.close()
        p.bring_to_front()
        expect(p.locator('#member-pending-status')).to_contain_text('가입 반려', timeout=20000)
        expect(p.locator('#chat')).to_be_hidden()
        expect(p.locator('#member-approval-watch')).to_be_hidden()
        self.assertTrue(p.evaluate('memberApprovalTimer === null'))
        p.locator('#member-pending-logout').click()
        expect(p.locator('#auth')).to_be_visible()

    def test_pending_logout_cancels_scheduled_check(self):
        p = self.page
        name = 'ui-pending-logout'
        p.get_by_role('button', name='고객 회원가입', exact=True).click()
        p.locator('#signup-name').fill(name)
        p.locator('#signup-password').fill(PASSWORD)
        p.locator('#signup-confirm').fill(PASSWORD)
        p.locator('#signup-store').select_option(str(self.sid))
        p.locator('#signup button[type=submit]').click()
        expect(p.get_by_role('status')).to_contain_text('가입 신청 완료')
        self.login(name, PASSWORD)
        expect(p.locator('#membership-pending')).to_be_visible()
        self.assertTrue(p.evaluate('memberApprovalTimer !== null'))
        p.locator('#member-pending-logout').click()
        expect(p.locator('#auth')).to_be_visible()
        self.assertTrue(p.evaluate('memberApprovalTimer === null'))
        expect(p.locator('#member-approval-watch')).to_be_hidden()

    def pending_test_customer(self, name):
        p = self.page
        p.get_by_role('button', name='고객 회원가입', exact=True).click()
        p.locator('#signup-name').fill(name)
        p.locator('#signup-password').fill(PASSWORD)
        p.locator('#signup-confirm').fill(PASSWORD)
        p.locator('#signup-store').select_option(str(self.sid))
        p.locator('#signup button[type=submit]').click()
        expect(p.get_by_role('status')).to_contain_text('가입 신청 완료')
        self.login(name, PASSWORD)
        expect(p.locator('#membership-pending')).to_be_visible()
        return p

    def decide_test_customer(self, name, decision):
        actor = self.new_page()
        self.login('점주', page=actor)
        self.manage('점주', actor)
        actor.locator('#member-query').fill(name)
        actor.locator('#member-search button').click()
        row = actor.locator('#membership-list .member-card').filter(has=actor.get_by_role('heading', name=name+' (#', exact=False))
        if decision == '가입 반려':
            row.locator('textarea').fill('Synthetic rejection')
        row.get_by_role('button', name=decision, exact=True).click()
        expect(actor.get_by_role('status')).to_have_text('가입 신청을 처리했습니다.')
        actor.close()
        self.page.bring_to_front()

    def test_automatic_approval_followup_failure_offers_repeated_recovery(self):
        p = self.pending_test_customer('ui-auto-recovery')
        p.route('**/api/stores?after=*', lambda route: route.fulfill(
            status=503, json={'detail': 'DB_UNAVAILABLE'}))
        self.decide_test_customer('ui-auto-recovery', '가입 승인')
        expect(p.locator('#workspace-error')).to_be_visible(timeout=20000)
        expect(p.locator('#auth')).to_be_hidden()
        expect(p.locator('#chat')).to_be_hidden()
        # Wait for the failed retry itself, not the already-visible recovery panel.
        with p.expect_response(lambda response: '/api/stores?after=' in response.url and response.status == 503):
            p.locator('#workspace-retry').click()
        p.wait_for_function('!busy')
        expect(p.locator('#workspace-error')).to_be_visible()
        expect(p.locator('#workspace-retry')).to_be_enabled()
        p.unroute('**/api/stores?after=*')
        p.locator('#workspace-retry').click()
        expect(p.locator('#chat')).to_be_visible()
        expect(p.locator('#workspace-error')).to_be_hidden()
        p.locator('#workspace-logout').click()
        expect(p.locator('#auth')).to_be_visible()

    def test_late_followup_after_cross_tab_logout_cannot_reopen_pending_screen(self):
        p = self.pending_test_customer('ui-auto-late-logout')
        q = self.enterContext(p.context.new_page())
        q.goto(self.url)
        expect(q.locator('#membership-pending')).to_be_visible()
        p.bring_to_front()
        held = []
        def intercept(route):
            response = route.fetch()
            data = response.json()
            if data.get('status') == 'rejected' and not held and not route.request.headers.get('x-b71-activity'):
                # The first rejected response is the passive polling read; allow it.
                held.append('poll')
                route.fulfill(response=response)
            elif data.get('status') == 'rejected' and held == ['poll']:
                # Keep the actual follow-up response until the other tab logs out.
                held.append((route, response))
            else:
                route.fulfill(response=response)
        p.route('**/api/me/membership', intercept)
        self.decide_test_customer('ui-auto-late-logout', '가입 반려')
        expect(p.locator('#membership-pending')).to_be_hidden(timeout=20000)
        deadline = time.monotonic() + 5
        while len(held) < 2 and time.monotonic() < deadline:
            p.wait_for_timeout(50)
        self.assertEqual(len(held), 2)
        q.locator('#workspace-logout').click()
        expect(p.locator('#auth')).to_be_visible()
        held[1][0].fulfill(response=held[1][1])
        p.wait_for_function('!busy')
        expect(p.locator('#auth')).to_be_visible()
        expect(p.locator('#membership-pending')).to_be_hidden()
        expect(p.locator('#workspace-header')).to_be_hidden()
        expect(p.locator('#workspace-navigation')).to_be_hidden()
        expect(p.locator('#workspace-error')).to_be_hidden()
        self.assertTrue(p.evaluate('memberApprovalTimer === null'))
        self.assertEqual(p.locator('#member-pending-history li').count(), 0)

    def test_four_role_colors_and_small_screen_navigation(self):
        for name, role, color, dashboard, logout in [
                ('고객','customer','#2563eb','#chat','#workspace-logout'),
                ('점주','store_owner','#15803d','#owner-dashboard','#workspace-logout'),
                ('시스템','system_admin','#7c3aed','#system-dashboard','#workspace-logout'),
                ('최고관리자','super_admin','#c2410c','#super-dashboard','#workspace-logout')]:
            p = self.page
            p.goto(self.url)
            self.login(name)
            expect(p.locator(dashboard)).to_be_visible()
            expect(p.locator('body')).to_have_attribute('data-role', role)
            self.assertEqual(p.locator('body').evaluate("el=>getComputedStyle(el).getPropertyValue('--blue').trim()"), color)
            self.capture(role+'-desktop.png')
            for width in (320, 375, 768, 1440):
                with self.subTest(role=role, width=width):
                    p.set_viewport_size({'width': width, 'height': 850})
                    self.assertTrue(p.evaluate('document.documentElement.scrollWidth<=innerWidth'), role)
                    self.assertTrue(p.locator(logout).evaluate('el=>{const r=el.getBoundingClientRect();return r.left>=0&&r.right<=innerWidth}'))
            p.set_viewport_size({'width': 375, 'height': 850})
            self.capture(role+'-mobile.png')
            if role == 'store_owner':
                p.locator('.owner-bottom-nav').get_by_role('button', name='회원 관리', exact=True).click()
                expect(p.locator('#member-management-panel')).to_be_visible()
                self.assertTrue(p.evaluate('document.documentElement.scrollWidth<=innerWidth'))
                p.locator('#member-back').click()
                expect(p.locator('#owner-dashboard')).to_be_visible()
            p.set_viewport_size({'width': 1440, 'height': 900})
            p.locator(logout).click()

    def test_owner_edit_suspend_restore_and_audit_render_safe_text(self):
        r = self.http.post('/api/auth/register', json={'name':'ui-edit-customer','password':PASSWORD,'role':'customer','store_id':self.sid})
        self.assertEqual(r.status_code, 201)
        uid = r.json()['user_id']
        h = {'Authorization':'Bearer '+self.http.post('/api/auth/login', json={'name':'ui-edit-customer','password':PASSWORD}).json()['access_token']}
        p = self.page
        self.login('점주')
        self.manage('점주')
        p.locator('#member-query').fill('ui-edit-customer')
        p.locator('#member-search button').click()
        row = p.locator(f'[data-member-id="{uid}"]')
        row.get_by_role('button', name='가입 승인', exact=True).click()
        expect(p.get_by_role('status')).to_have_text('가입 신청을 처리했습니다.')
        literal = '<img src=x onerror=window.badMemberRender=true>'
        row.locator(f'#member-name-{uid}').fill(literal)
        row.locator(f'#member-state-{uid}').select_option('suspended')
        row.locator(f'#member-reason-{uid}').fill('확인을 위한 정지')
        row.get_by_role('button', name='회원 정보 저장', exact=True).click()
        expect(p.get_by_role('status')).to_have_text('회원 정보를 수정했습니다.')
        expect(row).to_contain_text(literal)
        self.assertIsNone(p.evaluate('window.badMemberRender'))
        self.assertEqual(self.http.get('/api/me/chats', headers=h).status_code, 403)
        row.locator(f'#member-state-{uid}').select_option('approved')
        row.locator(f'#member-reason-{uid}').fill('정상 확인 후 복구')
        row.get_by_role('button', name='회원 정보 저장', exact=True).click()
        expect(p.get_by_role('status')).to_have_text('회원 정보를 수정했습니다.')
        self.assertEqual(self.http.get('/api/me/chats', headers=h).status_code, 200)
        row.get_by_role('button', name='변경 이력', exact=True).click()
        expect(row.locator('.member-audit')).to_contain_text('정상 확인 후 복구')
        self.capture('owner-member-management.png')

    def test_system_membership_and_actual_ai_approval_have_separate_controls(self):
        p = self.page
        self.login('시스템')
        self.manage('시스템')
        expect(p.locator('#member-management-panel')).to_contain_text('실제 AI 사용 승인은 서로 다릅니다')
        expect(p.locator('#admin')).to_be_hidden()
        p.locator('#member-back').click()
        p.locator('#system-sidebar').get_by_role('button', name='실제 AI 사용 승인', exact=True).click()
        expect(p.locator('#admin')).to_be_visible()
        expect(p.locator('#admin h3')).to_have_text('실제 AI 사용 승인')
        expect(p.locator('#member-management-panel')).to_be_hidden()

    def test_profile_edit_and_role_application_wait_for_upper_approval(self):
        p = self.page
        self.login('고객')
        p.locator('#workspace-navigation').get_by_role('button', name='내 정보 수정', exact=True).click()
        p.locator('#member-self-name').fill('시연 고객 수정')
        p.get_by_role('button', name='내 정보 저장', exact=True).click()
        expect(p.get_by_role('status')).to_have_text('내 정보를 저장했습니다.')
        expect(p.locator('#member-new-role option[value=customer]')).to_have_text('고객 · 가입 매장 변경')
        p.locator('#member-new-role').select_option('system_admin')
        p.locator('#member-new-reason').fill('시연 운영자 변경 신청')
        p.get_by_role('button', name='유형 변경 신청', exact=True).click()
        expect(p.get_by_role('status')).to_contain_text('상위 승인자의 승인을 기다리세요')
        self.assertEqual(self.http.get('/api/me', headers=self.headers['customer']).json()['role'], 'customer')
        p.locator('#member-profile-back').click()
        expect(p.locator('#chat')).to_be_visible()


if __name__ == '__main__':
    unittest.main()

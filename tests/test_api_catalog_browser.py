"""API catalogue workflows using actual Chromium and disposable mock data."""
import json
import unittest

from playwright.sync_api import expect

import test_membership_browser as fixture


class ApiCatalogBrowserTests(unittest.TestCase):
    setUpClass = classmethod(fixture.MembershipBrowserTests.setUpClass.__func__)
    setUp = fixture.MembershipBrowserTests.setUp
    tearDown = fixture.MembershipBrowserTests.tearDown
    new_page = fixture.MembershipBrowserTests.new_page
    login = fixture.MembershipBrowserTests.login
    capture = fixture.MembershipBrowserTests.capture

    def open_catalog(self, name='시스템'):
        self.login(name)
        self.page.get_by_role('button', name='API 목록', exact=True).click()
        expect(self.page.locator('#api-count')).to_have_text('36개')

    def test_search_combined_filters_group_controls_and_empty_results(self):
        p = self.page
        self.open_catalog()
        self.assertEqual(p.locator('#api-groups tbody tr').count(), 36)
        self.assertEqual(p.locator('.api-group').count(), 6)
        p.locator('#api-category').select_option('members')
        p.locator('#api-method').select_option('PATCH')
        p.locator('#api-role').select_option('store_owner')
        p.locator('#api-state').select_option('documented')
        p.locator('#api-query').fill('이용')
        expect(p.locator('#api-results')).to_have_text('검색 결과 1개 / 전체 36개')
        expect(p.locator('#api-groups')).to_contain_text('/api/members/{uid}')
        p.locator('#api-query').fill('없는기능-<script>')
        expect(p.locator('#api-empty')).to_be_visible()
        p.locator('#api-search-clear').click()
        expect(p.locator('#api-query')).to_be_focused()
        expect(p.locator('#api-results')).to_have_text('검색 결과 1개 / 전체 36개')
        p.locator('#api-reset-filters').click()
        expect(p.locator('#api-results')).to_have_text('검색 결과 36개 / 전체 36개')
        p.locator('#api-collapse').click()
        self.assertEqual(p.locator('.api-group[open]').count(), 0)
        p.locator('#api-expand').click()
        self.assertEqual(p.locator('.api-group[open]').count(), 6)
        p.locator('#api-state').select_option('unused')
        expect(p.locator('#api-results')).to_have_text('검색 결과 1개 / 전체 36개')
        expect(p.locator('#api-groups')).to_contain_text('/api/admin/claim')

    def test_details_copy_and_no_business_requests(self):
        p = self.page
        self.open_catalog()
        p.context.grant_permissions(['clipboard-read', 'clipboard-write'])
        calls = []
        p.on('request', lambda r: calls.append((r.method, r.url)))
        p.locator('#api-query').fill('/api/auth/register')
        button = p.get_by_role('button', name='회원가입 신청 상세 보기', exact=True)
        button.click()
        detail = p.locator('#api-detail')
        expect(detail).to_contain_text('12~128자')
        expect(detail).to_contain_text('<12자_이상_비밀번호>')
        expect(detail).to_contain_text('합성 자료')
        detail.get_by_role('button', name='주소 복사', exact=True).click()
        expect(p.locator('#status')).to_have_text('복사했습니다.')
        self.assertEqual(p.evaluate('navigator.clipboard.readText()'), self.url+'/api/auth/register')
        detail.get_by_role('button', name='요청 예시 복사', exact=True).click()
        copied = p.evaluate('navigator.clipboard.readText()')
        self.assertIn('curl --request POST', copied)
        self.assertIn('<12자_이상_비밀번호>', copied)
        self.assertNotIn('happy1004', copied)
        detail.get_by_role('button', name='목록으로 돌아가기', exact=True).click()
        expect(button).to_be_focused()
        expect(p.locator('#api-query')).to_have_value('/api/auth/register')
        self.assertEqual(calls, [], 'Search, details and copy should perform no requests')

    def test_direct_link_login_and_role_boundaries(self):
        p = self.page
        p.goto(self.url+'/#api-catalog')
        self.login('최고관리자')
        expect(p.locator('#api-count')).to_have_text('36개')
        expect(p.locator('body')).to_have_attribute('data-role', 'super_admin')
        p.locator('#api-home').click()
        expect(p.locator('#super-dashboard')).to_be_visible()
        self.assertNotIn('#api-catalog', p.url)
        p.locator('#super-logout').click()
        expect(p.locator('#auth')).to_be_visible()
        for name, dashboard in [('고객','#chat'), ('점주','#owner-dashboard')]:
            p.goto(self.url+'/#api-catalog')
            p.locator('#name').fill(name)
            p.locator('#password').fill('happy1004')
            p.locator('#login').click()
            expect(p.locator(dashboard)).to_be_visible()
            expect(p.locator('#status')).to_contain_text('시스템 관리자와 최고관리자만')
            expect(p.locator('#api-catalog-panel')).to_be_hidden()
            self.assertEqual(p.get_by_role('button',name='API 목록',exact=True).count(),0)
            p.locator('#logout' if name=='고객' else '#owner-logout').click()
            expect(p.locator('#auth')).to_be_visible()

    def test_document_load_failure_retry_and_revocation_clear_cached_content(self):
        p = self.page
        self.login('시스템')
        url = self.url+'/api/admin/api-catalog'
        p.route(url, lambda route: route.fulfill(status=503,content_type='application/json',body=json.dumps({'detail':'DB_UNAVAILABLE'})))
        p.get_by_role('button', name='API 목록', exact=True).click()
        expect(p.locator('#api-load-error')).to_be_visible()
        expect(p.locator('#api-retry')).to_be_enabled()
        p.unroute(url)
        p.locator('#api-retry').click()
        expect(p.locator('#api-count')).to_have_text('36개')
        p.route(url, lambda route: route.fulfill(status=403,content_type='application/json',body=json.dumps({'detail':'ACCOUNT_NOT_APPROVED'})))
        p.locator('#api-reload').click()
        expect(p.locator('#auth')).to_be_hidden()
        expect(p.locator('#system-dashboard')).to_be_visible()
        expect(p.locator('#api-catalog-panel')).to_be_hidden()
        self.assertEqual(p.locator('#api-groups tbody tr').count(),0)
        self.assertNotIn('API 목록',p.title())
        p.unroute(url)

    def test_responsive_role_themes_detail_keyboard_and_focus_return(self):
        p = self.page
        for name, role, color in [('시스템','system_admin','#7c3aed'), ('최고관리자','super_admin','#c2410c')]:
            p.goto(self.url)
            self.open_catalog(name)
            expect(p.locator('body')).to_have_attribute('data-role',role)
            self.assertEqual(p.locator('body').evaluate("e=>getComputedStyle(e).getPropertyValue('--blue').trim()"),color)
            p.locator('#api-category').select_option('members')
            self.capture(role+'-api-desktop.png')
            for width in (320,375,768,1440):
                with self.subTest(role=role,width=width):
                    p.set_viewport_size({'width':width,'height':850})
                    self.assertTrue(p.evaluate('document.documentElement.scrollWidth<=innerWidth'))
                    button=p.get_by_role('button',name='가입·변경 신청 승인·반려 상세 보기',exact=True)
                    button.click()
                    expect(p.locator('#api-detail-title')).to_be_focused()
                    self.assertTrue(p.evaluate('document.documentElement.scrollWidth<=innerWidth'))
                    if width<=900:
                        expect(p.locator('#api-detail')).to_have_attribute('aria-modal','true')
                        p.keyboard.press('Tab')
                        expect(p.locator('#api-detail-close')).to_be_focused()
                    p.keyboard.press('Escape')
                    expect(button).to_be_focused()
                    expect(p.locator('#api-category')).to_have_value('members')
            p.set_viewport_size({'width':375,'height':850})
            p.evaluate('window.scrollTo(0,0)')
            self.capture(role+'-api-mobile.png')
            p.locator('#api-home').click()
            p.locator('#workspace-logout').click()
            p.set_viewport_size({'width':1440,'height':900})

    def test_required_query_parameter_is_present_in_copied_example(self):
        p = self.page
        self.open_catalog('최고관리자')
        p.context.grant_permissions(['clipboard-read','clipboard-write'])
        p.locator('#api-query').fill('/api/me/store-requests')
        p.locator('#api-method').select_option('GET')
        p.get_by_role('button',name='내 예약·주문 내역 상세 보기',exact=True).click()
        expect(p.locator('#api-detail')).to_contain_text('sid · 조회 조건')
        p.locator('#api-detail').get_by_role('button',name='요청 예시 복사',exact=True).click()
        expect(p.locator('#status')).to_have_text('복사했습니다.')
        example = p.evaluate('navigator.clipboard.readText()')
        self.assertIn('/api/me/store-requests?sid=10',example)
        self.assertIn('Bearer <로그인_토큰>',example)


if __name__ == '__main__':
    unittest.main()

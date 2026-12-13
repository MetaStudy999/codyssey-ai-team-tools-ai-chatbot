"""Protected documentation coverage and absence of business side effects."""
import unittest

from fastapi.testclient import TestClient

import test_membership as fixture
from chatbot.api_catalog import DOCS
from chatbot.app import create_app
from chatbot.settings import Settings
from chatbot.store import connect


class ApiCatalogTests(unittest.TestCase):
    setUp = fixture.MembershipTests.setUp
    login = fixture.MembershipTests.login

    def get_catalog(self, role='super_admin'):
        response = self.c.get('/api/admin/api-catalog', headers=self.h[role])
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.headers['cache-control'], 'no-store')
        return response.json()

    def test_all_routes_are_documented_with_actual_constraints_and_policy(self):
        data = self.get_catalog()
        actual = {(m.upper(), p) for p, ops in self.c.app.openapi()['paths'].items() if p.startswith('/api/')
                  for m in ops if m in ('get', 'post', 'put', 'patch', 'delete', 'head', 'options')}
        entries = {(e['method'], e['path']): e for e in data['entries']}
        self.assertEqual(set(entries), actual)
        self.assertEqual(set(DOCS), actual)
        self.assertEqual(data['summary'], {'operations': 36, 'paths': 32, 'categories': 6})
        self.assertEqual(sum(c['count'] for c in data['categories']), 36)
        self.assertTrue(all(e['metadata_complete'] for e in entries.values()))
        self.assertEqual(entries['POST', '/api/admin/claim']['status'], 'unused')
        self.assertEqual([e['code'] for e in entries['POST', '/api/admin/claim']['errors']], ['MEMBER_BOOTSTRAP_REQUIRED'])
        decision = entries['POST', '/api/member-requests/{rid}/decision']
        rid = decision['request']['parameters'][0]
        self.assertEqual((rid['name'], rid['location'], rid['required']), ('rid', 'path', True))
        self.assertEqual(decision['request']['schema']['properties']['action']['enum'], ['approve', 'reject'])
        sid = entries['GET', '/api/me/store-requests']['request']['parameters'][0]
        self.assertEqual((sid['name'], sid['required']), ('sid', True))
        self.assertEqual(entries['POST', '/api/auth/logout']['response']['status'], 204)
        self.assertNotIn('super_admin', entries['POST', '/api/me/role-request']['roles'])

    def test_only_approved_administrators_can_read_with_bearer_auth(self):
        url = '/api/admin/api-catalog'
        self.assertEqual(self.c.get(url).status_code, 401)
        self.assertEqual(self.c.get(url, headers={'Cookie':'session='+self.h['super_admin']['Authorization'].split()[1]}).status_code, 401)
        for role in ('customer', 'store_owner'):
            self.assertEqual(self.c.get(url, headers=self.h[role]).status_code, 403)
        self.get_catalog('system_admin')
        self.get_catalog('super_admin')
        for state in ('pending', 'rejected', 'suspended'):
            with connect(self.path) as db:
                db.execute('UPDATE member_accounts SET status=? WHERE user_id=?', (state, self.ids['system_admin']))
            r = self.c.get(url, headers=self.h['system_admin'])
            self.assertEqual((r.status_code, r.json()['detail']), (403, 'ACCOUNT_NOT_APPROVED'))

    def test_reading_catalogue_does_not_write_rows_or_touch_provider(self):
        def snapshot():
            with connect(self.path) as db:
                tables = [r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")]
                return {t: db.execute('SELECT * FROM "'+t+'"').fetchall() for t in tables}
        class ForbiddenProvider:
            def __getattribute__(self, name):
                raise AssertionError('Documentation must not access the AI provider')
        before = snapshot()
        provider = self.c.app.state.provider
        self.c.app.state.provider = ForbiddenProvider()
        try:
            data = self.get_catalog()
            self.get_catalog('system_admin')
        finally:
            self.c.app.state.provider = provider
        self.assertEqual(snapshot(), before)
        serialized = str(data)
        for value in ('happy1004', fixture.PASSWORD, str(self.path), *[h['Authorization'].split()[1] for h in self.h.values()]):
            self.assertNotIn(value, serialized)
        self.assertEqual(data['ai_mode'], 'mock')

    def test_new_route_is_counted_and_missing_explanation_is_visible(self):
        @self.c.app.get('/api/future-feature')
        def future():
            return {'example': True}
        self.c.app.openapi_schema = None
        data = self.get_catalog()
        future = next(e for e in data['entries'] if e['path']=='/api/future-feature')
        self.assertEqual(data['summary']['operations'], 37)
        self.assertEqual(future['status'], 'incomplete')
        self.assertFalse(future['metadata_complete'])

    def test_legacy_policy_is_described_without_enabling_membership(self):
        settings = Settings(self.path.with_name('legacy.sqlite3'), admin_managed=True, admin_setup_token='catalog-synthetic-setup-token-32chars')
        with TestClient(create_app(settings)) as c:
            body = {'name':'legacy-admin', 'password':fixture.PASSWORD}
            self.assertEqual(c.post('/api/auth/register', json=body).status_code, 201)
            token = c.post('/api/auth/login', json=body).json()['access_token']
            h = {'Authorization':'Bearer '+token}
            self.assertEqual(c.post('/api/admin/claim', headers=h, json={'setup_token':settings.admin_setup_token}).status_code, 200)
            data = c.get('/api/admin/api-catalog', headers=h).json()
            entries = {(e['method'], e['path']):e for e in data['entries']}
            self.assertEqual(entries['POST', '/api/admin/claim']['status'], 'documented')
            self.assertEqual(entries['GET', '/api/me/membership']['status'], 'unused')
            self.assertFalse(c.get('/api/auth/registration-options').json()['enabled'])

    def test_revoked_session_is_rejected_and_generated_examples_are_synthetic(self):
        data = self.get_catalog()
        register = next(e for e in data['entries'] if e['path']=='/api/auth/register')
        self.assertEqual(register['request']['example']['store_id'], 10)
        self.assertEqual(register['request']['example']['password'], '<12자_이상_비밀번호>')
        self.assertEqual(self.c.post('/api/auth/logout', headers=self.h['super_admin']).status_code, 204)
        self.assertEqual(self.c.get('/api/admin/api-catalog', headers=self.h['super_admin']).status_code, 401)


if __name__ == '__main__':
    unittest.main()

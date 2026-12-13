"""Cookie continuity, bounded renewal, CSRF, revocation and additive migration."""
import hashlib
import time
import unittest

from fastapi.testclient import TestClient

import test_membership as fixture
from chatbot.app import create_app
from chatbot.auth import Auth
from chatbot.browser_sessions import browser_session
from chatbot.settings import Settings
from chatbot.store import connect, initialize


class BrowserSessionTests(unittest.TestCase):
    setUp = fixture.MembershipTests.setUp
    login = fixture.MembershipTests.login

    def cookie_login(self, name='최고관리자'):
        response = self.c.post('/api/auth/login', json={'name': name, 'password': 'happy1004'},
                               headers={'X-B71-Session': 'cookie', 'Origin': 'http://testserver'})
        self.assertEqual(response.status_code, 200, response.text)
        return response

    def test_cookie_restores_identity_without_revealing_session_token(self):
        response = self.cookie_login()
        cookie = response.headers['set-cookie']
        self.assertIn('HttpOnly', cookie)
        self.assertIn('SameSite=lax', cookie)
        self.assertIn('Max-Age=28800', cookie)
        info = response.json()
        self.assertNotIn('access_token', info)
        self.assertEqual((info['idle_seconds'], info['absolute_seconds']), (1800, 28800))
        self.assertEqual(self.c.get('/api/me').json()['role'], 'super_admin')
        self.assertEqual(self.c.get('/api/auth/session').json()['csrf_token'], info['csrf_token'])
        # Another client with just the browser cookie has the same identity.
        other = self.enterContext(TestClient(self.c.app))
        other.cookies.update(self.c.cookies)
        self.assertEqual(other.get('/api/me').json()['user_id'], self.ids['super_admin'])

    def test_public_https_cookie_secure_host_prefix_and_origin_required(self):
        c = self.enterContext(TestClient(create_app(Settings(self.path.parent / 'public.sqlite3')),
                                         base_url='https://app.example.test'))
        body = {'name': 'public-example', 'password': 'public-browser-password'}
        self.assertEqual(c.post('/api/auth/register', json=body).status_code, 201)
        for origin in [None, 'https://other.example.test', 'http://app.example.test']:
            headers = {'X-B71-Session': 'cookie', **({'Origin': origin} if origin else {})}
            self.assertEqual(c.post('/api/auth/login', json=body, headers=headers).status_code, 403)
        r = c.post('/api/auth/login', json=body, headers={'X-B71-Session': 'cookie', 'Origin': 'https://app.example.test'})
        self.assertEqual(r.status_code, 200)
        self.assertIn('__Host-b71_session=', r.headers['set-cookie'])
        self.assertIn('Secure', r.headers['set-cookie'])
        self.assertNotIn('Domain=', r.headers['set-cookie'])
        self.assertEqual(c.get('/api/me').status_code, 200)

    def test_csrf_missing_wrong_origin_and_non_ascii_are_denied_without_writes(self):
        info = self.cookie_login().json()
        url = '/api/me/member-profile'
        with connect(self.path) as db:
            before = db.execute('SELECT * FROM member_accounts').fetchall()
        for headers in [{}, {'Origin':'http://testserver'},
                        {'Origin':'http://other.test','X-B71-CSRF':info['csrf_token']},
                        {'Origin':'http://testserver','X-B71-CSRF':'wrong'},
                        {'Origin':'http://testserver','X-B71-CSRF':info['csrf_token'],'Sec-Fetch-Site':'cross-site'}]:
            r = self.c.put(url, json={'display_name':'blocked'}, headers=headers)
            self.assertEqual((r.status_code,r.json()['detail']), (403,'CSRF_FORBIDDEN'))
        with connect(self.path) as db:
            self.assertEqual(db.execute('SELECT * FROM member_accounts').fetchall(), before)
        self.assertEqual(self.c.put(url,json={'display_name':'blocked'},headers=[(b'Origin',b'http://testserver'),(b'X-B71-CSRF',b'\xff')]).status_code,403)
        r = self.c.post('/api/auth/session', json={}, headers={'Origin':'http://testserver','X-B71-CSRF':info['csrf_token'],'X-B71-Activity':'1'})
        self.assertEqual(r.status_code, 200)

    def test_background_reads_do_not_renew_and_activity_is_absolute_bounded(self):
        self.cookie_login()
        token = self.c.cookies.get('b71_session')
        settings = Settings(self.path)
        with connect(self.path) as db:
            key = Auth._token_hash(token)
            db.execute('UPDATE sessions SET expires_at=? WHERE token_hash=?', (2000,key))
            db.execute('UPDATE browser_sessions SET absolute_expires_at=? WHERE token_hash=?',(3000,key))
        first = browser_session(self.path, token, settings, now=1900)
        self.assertEqual(first['idle_expires_at'], 2000)
        second = browser_session(self.path, token, settings, now=1901, touch=True)
        self.assertEqual(second['idle_expires_at'], 3000)
        self.assertIsNone(browser_session(self.path, token, settings, now=3000, touch=True))
        self.assertIsNone(browser_session(self.path, 'invalid', settings, now=1900))

    def test_idle_expiry_cannot_be_revived_and_clears_cookie(self):
        self.cookie_login()
        with connect(self.path) as db:
            db.execute('UPDATE sessions SET expires_at=0 WHERE token_hash=?', (Auth._token_hash(self.c.cookies.get('b71_session')),))
        r = self.c.get('/api/auth/session')
        self.assertEqual(r.status_code, 401)
        self.assertIn('Max-Age=0', r.headers['set-cookie'])
        self.assertEqual(self.c.get('/api/me').status_code, 401)

    def test_logout_revokes_cookie_in_other_client_but_preserves_bearer(self):
        info = self.cookie_login().json()
        other = self.enterContext(TestClient(self.c.app));other.cookies.update(self.c.cookies)
        r = self.c.post('/api/auth/logout', json={}, headers={'Origin':'http://testserver','X-B71-CSRF':info['csrf_token']})
        self.assertEqual(r.status_code, 204)
        self.assertEqual(other.get('/api/me').status_code, 401)
        self.assertEqual(self.c.get('/api/me', headers=self.h['super_admin']).status_code, 200)

    def test_approval_revocation_stops_protected_reads_without_destroying_identity(self):
        self.cookie_login('시스템')
        with connect(self.path) as db:
            db.execute("UPDATE member_accounts SET status='suspended' WHERE user_id=?", (self.ids['system_admin'],))
        self.assertEqual(self.c.get('/api/admin/api-catalog').status_code, 403)
        self.assertEqual(self.c.get('/api/me').json()['membership_status'], 'suspended')
        self.assertEqual(self.c.get('/api/auth/session').status_code, 200)

    def test_additive_initialize_preserves_existing_rows_and_credentials(self):
        with connect(self.path) as db:
            db.execute('DROP TABLE browser_sessions')  # disposable pre-upgrade schema
            tables = [r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")]
            before = {t: db.execute('SELECT * FROM "'+t+'"').fetchall() for t in tables}
        initialize(self.path)
        with connect(self.path) as db:
            self.assertEqual({t: db.execute('SELECT * FROM "'+t+'"').fetchall() for t in tables}, before)
            self.assertEqual(db.execute('SELECT count(*) FROM browser_sessions').fetchone()[0],0)
        self.assertEqual(self.c.get('/api/me', headers=self.h['customer']).status_code, 200)

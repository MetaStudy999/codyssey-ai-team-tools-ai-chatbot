"""Membership authorization and migration with disposable SQLite and mock AI only."""
import json
import os
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import httpx
from fastapi.testclient import TestClient

from chatbot.app import create_app
from chatbot.auth import Auth
from chatbot.membership_admin import bootstrap, seed_demo
from chatbot.provider import mock_response
from chatbot.settings import Settings
from chatbot.store import connect, initialize

PASSWORD = 'membership-test-password-12'
SEED_ENV = {'APP_ENV': 'test', 'AI_MODE': 'mock', 'B71_DEMO_SEED': 'YES'}


class MembershipTests(unittest.TestCase):
    def setUp(self):
        self.path = Path(self.enterContext(TemporaryDirectory())) / 'members.sqlite3'
        with patch.dict(os.environ, SEED_ENV, clear=True):
            self.ids = seed_demo(self.path)
        self.c = self.enterContext(TestClient(create_app(Settings(self.path, admin_managed=True,
            membership_enabled=True, demo_mode=True))))
        self.h = {role: self.login(name, 'happy1004') for name, role in
                  [('고객', 'customer'), ('점주', 'store_owner'), ('시스템', 'system_admin'), ('최고관리자', 'super_admin')]}
        self.sid = self.c.get('/api/me', headers=self.h['customer']).json()['store_id']

    def login(self, name, password=PASSWORD):
        r = self.c.post('/api/auth/login', json={'name': name, 'password': password})
        self.assertEqual(r.status_code, 200, r.text)
        return {'Authorization': 'Bearer ' + r.json()['access_token']}

    def signup(self, name, role='customer', **fields):
        if role == 'customer':
            fields.setdefault('store_id', self.sid)
        elif role == 'store_owner':
            fields.setdefault('store_name', 'New store ' + name)
        else:
            fields.setdefault('reason', '운영 업무 담당 신청')
        r = self.c.post('/api/auth/register', json={'name': name, 'password': PASSWORD, 'role': role, **fields})
        self.assertEqual(r.status_code, 201, r.text)
        return r.json(), self.login(name)

    def decide(self, application, role, action='approve', reason='검증 확인'):
        return self.c.post('/api/member-requests/' + str(application['application_id']) + '/decision',
            headers=self.h[role], json={'action': action, 'reason': reason})

    def test_three_signup_types_are_pending_and_public_root_is_rejected(self):
        for name, role, approver in [('new-c', 'customer', 'store_owner'), ('new-o', 'store_owner', 'system_admin'),
                                     ('new-s', 'system_admin', 'super_admin')]:
            app, h = self.signup(name, role)
            self.assertEqual(app['membership_status'], 'pending')
            me = self.c.get('/api/me', headers=h).json()
            self.assertEqual((me['role'], me['membership_status'], me['is_admin']), (role, 'pending', False))
            for url in ('/api/me/chats', '/api/owner/store', '/api/admin/overview', '/api/members'):
                self.assertEqual(self.c.get(url, headers=h).status_code, 403)
            self.assertEqual(self.c.post('/api/chat', headers=h, json={'question': 'deny'}).status_code, 403)
            self.assertEqual(self.decide(app, approver).status_code, 200)
            me = self.c.get('/api/me', headers=h).json()
            self.assertEqual(me['membership_status'], 'approved')
            self.assertFalse(me['live_allowed'])
        self.assertEqual(self.c.post('/api/auth/register', json={'name': 'forged', 'password': PASSWORD,
            'role': 'super_admin'}).status_code, 422)
        self.assertEqual(self.c.post('/api/admin/claim', headers=self.h['customer'],
            json={'setup_token': 'x'*32}).status_code, 403)

    def test_signup_validates_role_fields_and_keeps_password_minimum(self):
        cases = [{'role': 'customer'}, {'role': 'customer', 'store_id': 999},
                 {'role': 'store_owner', 'store_name': ' '}, {'role': 'system_admin', 'reason': ' '},
                 {'role': 'system_admin', 'reason': 'ok', 'store_id': self.sid},
                 {'role': 'customer', 'store_id': self.sid, 'password': 'happy1004'},
                 {'role': 'customer', 'store_id': True}, {'role': 'customer', 'store_id': 2**63}]
        for extra in cases:
            with self.subTest(extra=extra):
                r = self.c.post('/api/auth/register', json={'name': 'invalid', 'password': PASSWORD, **extra})
                self.assertEqual(r.status_code, 422, r.text)
        with connect(self.path) as db:
            self.assertEqual(db.execute('SELECT COUNT(*) FROM users').fetchone()[0], 4)
            self.assertEqual(db.execute('SELECT COUNT(*) FROM member_requests').fetchone()[0], 0)

    def test_approval_chain_cannot_be_skipped_or_self_approved(self):
        for role, correct in [('customer', 'store_owner'), ('store_owner', 'system_admin'), ('system_admin', 'super_admin')]:
            app, h = self.signup('chain-' + role, role)
            for actor in self.h:
                if actor != correct:
                    self.assertEqual(self.decide(app, actor).status_code, 403, actor)
            self.assertEqual(self.c.post('/api/member-requests/' + str(app['application_id']) + '/decision',
                headers=h, json={'action': 'approve'}).status_code, 403)
            self.assertEqual(self.decide(app, correct).status_code, 200)

    def test_owner_scope_applies_to_listing_edits_approvals_chats_and_orders(self):
        owner, oh = self.signup('other-owner', 'store_owner')
        self.assertEqual(self.decide(owner, 'system_admin').status_code, 200)
        sid2 = self.c.get('/api/me', headers=oh).json()['store_id']
        app, ch = self.signup('other-customer', store_id=sid2)
        self.assertEqual(self.decide(app, 'store_owner').status_code, 403)
        self.assertNotIn(app['user_id'], [m['user_id'] for m in self.c.get('/api/members', headers=self.h['store_owner']).json()['members']])
        r = self.c.post(f"/api/member-requests/{app['application_id']}/decision", headers=oh, json={'action': 'approve'})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(self.c.get('/api/me/chats?store_id='+str(self.sid), headers=ch).status_code, 403)
        self.assertEqual(self.c.post('/api/chat', headers=ch,
            json={'question': 'other store', 'store_id': self.sid, 'share_with_store': True}).status_code, 403)
        self.assertEqual(self.c.get('/api/members/'+str(app['user_id'])+'/audit', headers=self.h['store_owner']).status_code, 403)
        self.assertEqual(self.c.post(f'/api/stores/{self.sid}/requests', headers=ch,
            json={'kind': 'reservation', 'request_key': '00000000-0000-4000-8000-000000000001',
                  'requested_at': '2030-01-01T01:00:00+09:00', 'guests': 2}).status_code, 403)
        self.assertEqual(self.c.get('/api/me/chats?store_id='+str(sid2), headers=ch).status_code, 200)
        self.assertEqual([s['store_id'] for s in self.c.get('/api/stores', headers=ch).json()['stores']], [sid2])
        move = self.c.post('/api/me/role-request', headers=ch, json={'role': 'customer', 'store_id': self.sid})
        self.assertEqual(move.status_code, 201, move.text)
        visible = self.c.get('/api/members?q=other-customer&status=pending', headers=self.h['store_owner']).json()['members']
        self.assertEqual([m['user_id'] for m in visible], [app['user_id']])
        self.assertTrue(visible[0]['can_decide'])
        self.assertFalse(visible[0]['can_manage'])
        self.assertEqual(self.c.get('/api/me', headers=ch).json()['store_id'], sid2)
        self.assertEqual(self.decide(move.json(), 'store_owner').status_code, 200)
        self.assertEqual(self.c.get('/api/me', headers=ch).json()['store_id'], self.sid)

    def test_reject_requires_reason_and_does_not_enable_service(self):
        app, h = self.signup('rejected')
        self.assertEqual(self.decide(app, 'store_owner', 'reject', '').status_code, 422)
        self.assertEqual(self.decide(app, 'store_owner', 'reject', '매장 확인 필요').status_code, 200)
        result = self.c.get('/api/me/membership', headers=h).json()
        self.assertEqual(result['status'], 'rejected')
        self.assertEqual(result['requests'][0]['decision_reason'], '매장 확인 필요')
        self.assertEqual(self.c.get('/api/me/chats', headers=h).status_code, 403)
        self.assertEqual(self.c.post('/api/auth/logout', headers=h).status_code, 204)

    def test_store_scope_is_rechecked_after_provider_before_saving(self):
        owner, oh = self.signup('race-owner', 'store_owner')
        self.assertEqual(self.decide(owner, 'system_admin').status_code, 200)
        second = self.c.get('/api/me', headers=oh).json()['store_id']
        called = []
        def provider(req):
            called.append(req)
            with connect(self.path) as db:
                db.execute('UPDATE member_accounts SET store_id=? WHERE user_id=?', (second, self.ids['customer']))
            return mock_response(req)
        app = create_app(Settings(self.path, admin_managed=True, membership_enabled=True, demo_mode=True),
                         transport=httpx.MockTransport(provider))
        with TestClient(app) as c:
            r = c.post('/api/chat', headers=self.h['customer'], json={'question':'검증용 모의 질문',
                'store_id':self.sid, 'share_with_store':True})
            self.assertEqual(r.status_code, 403, r.text)
        self.assertEqual(len(called), 1)
        with connect(self.path) as db:
            self.assertEqual(db.execute('SELECT COUNT(*) FROM chats').fetchone()[0], 0)

    def test_membership_approval_is_independent_of_ai_approval(self):
        app, h = self.signup('ai-independent')
        self.assertEqual(self.c.post(f"/api/admin/users/{app['user_id']}/approval", headers=self.h['system_admin'],
            json={'allowed': True}).status_code, 200)
        self.assertEqual(self.c.get('/api/me/chats', headers=h).status_code, 403)
        self.assertEqual(self.decide(app, 'store_owner').status_code, 200)
        self.assertTrue(self.c.get('/api/me', headers=h).json()['live_allowed'])
        self.assertEqual(self.c.get('/api/me', headers=h).json()['ai_mode'], 'mock')
        with connect(self.path) as db:
            self.assertEqual(db.execute('SELECT COUNT(*) FROM chats').fetchone()[0], 0)

    def test_edit_suspend_restore_conflicts_audit_and_no_escalation(self):
        uid = self.ids['customer']
        url = f'/api/members/{uid}'
        payload = {'display_name': '고객 수정', 'status': 'suspended', 'revision': 1, 'reason': '중복 등록 확인'}
        self.assertEqual(self.c.patch(url, headers=self.h['customer'], json=payload).status_code, 403)
        self.assertEqual(self.c.patch(url, headers=self.h['store_owner'], json={**payload, 'role': 'super_admin'}).status_code, 422)
        r = self.c.patch(url, headers=self.h['store_owner'], json=payload)
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self.c.patch(url, headers=self.h['store_owner'], json=payload).status_code, 409)
        self.assertEqual(self.c.get('/api/me/chats', headers=self.h['customer']).status_code, 403)
        self.assertEqual(self.c.get('/api/me', headers=self.h['customer']).json()['membership_status'], 'suspended')
        r = self.c.patch(url, headers=self.h['store_owner'], json={**payload, 'status': 'approved', 'revision': 2, 'reason': '확인 완료'})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(self.c.get('/api/me/chats', headers=self.h['customer']).status_code, 200)
        events = self.c.get(url+'/audit', headers=self.h['store_owner']).json()['events']
        self.assertEqual(len(events), 2)
        self.assertEqual(events[0]['actor_id'], self.ids['store_owner'])
        self.assertEqual(json.loads(events[0]['current'])['status'], 'approved')
        self.assertTrue(events[0]['request_id'])
        for forbidden in ('happy1004', 'digest', 'salt', 'Bearer '):
            self.assertNotIn(forbidden, json.dumps(events))

    def test_pending_member_cannot_be_activated_by_basic_edit(self):
        app, h = self.signup('no-patch-approval')
        self.assertEqual(self.c.patch(f"/api/members/{app['user_id']}", headers=self.h['store_owner'],
            json={'display_name': 'no', 'status': 'approved', 'revision': 1, 'reason': 'bypass'}).status_code, 409)
        self.assertEqual(self.c.get('/api/me', headers=h).json()['membership_status'], 'pending')

    def test_role_change_keeps_old_role_until_correct_upper_approval(self):
        h = self.h['customer']
        r = self.c.post('/api/me/role-request', headers=h, json={'role': 'system_admin', 'reason': '운영 업무 전환'})
        self.assertEqual(r.status_code, 201, r.text)
        self.assertEqual(self.c.post('/api/me/role-request', headers=h,
            json={'role': 'store_owner', 'store_name': 'Wait'}).status_code, 409)
        self.assertEqual(self.c.get('/api/admin/overview', headers=h).status_code, 403)
        self.assertEqual(self.c.get('/api/me', headers=h).json()['role'], 'customer')
        self.assertEqual(self.decide(r.json(), 'system_admin').status_code, 403)
        self.assertEqual(self.decide(r.json(), 'super_admin').status_code, 200)
        self.assertEqual(self.c.get('/api/me', headers=h).json()['role'], 'system_admin')
        self.assertEqual(self.c.get('/api/admin/overview', headers=h).status_code, 200)
        self.assertEqual(self.c.post('/api/me/role-request', headers=self.h['store_owner'],
            json={'role': 'system_admin', 'reason': 'keep store'}).status_code, 409)

    def test_concurrent_approval_creates_exactly_one_store_and_audit(self):
        app, _ = self.signup('parallel-owner', 'store_owner')
        with ThreadPoolExecutor(max_workers=4) as pool:
            responses = list(pool.map(lambda _: self.decide(app, 'system_admin'), range(4)))
        self.assertEqual([r.status_code for r in responses], [200]*4)
        self.assertEqual(sum(not r.json()['replayed'] for r in responses), 1)
        self.assertEqual(self.decide(app, 'system_admin', 'reject').status_code, 409)
        with connect(self.path) as db:
            self.assertEqual(db.execute('SELECT COUNT(*) FROM stores WHERE owner_user_id=?', (app['user_id'],)).fetchone()[0], 1)
            self.assertEqual(db.execute('SELECT COUNT(*) FROM member_audit WHERE target_id=?', (app['user_id'],)).fetchone()[0], 1)
            self.assertEqual(db.execute('PRAGMA foreign_key_check').fetchall(), [])

    def test_search_filters_and_root_management_boundaries(self):
        app, _ = self.signup('찾을 회원', 'store_owner')
        r = self.c.get('/api/members?q=찾을&role=store_owner&status=pending', headers=self.h['system_admin'])
        self.assertEqual([m['user_id'] for m in r.json()['members']], [app['user_id']])
        self.assertEqual(self.c.get('/api/members', headers=self.h['customer']).status_code, 403)
        self.assertEqual(self.c.get('/api/members?after='+str(2**63), headers=self.h['super_admin']).status_code, 422)
        root = self.ids['super_admin']
        self.assertEqual(self.c.patch(f'/api/members/{root}', headers=self.h['super_admin'],
            json={'display_name': 'root', 'status': 'suspended', 'revision': 1, 'reason': 'self'}).status_code, 403)
        r = self.c.put('/api/me/member-profile', headers=self.h['customer'], json={'display_name': '<script>literal</script>'})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(self.c.get('/api/me', headers=self.h['customer']).json()['display_name'], '<script>literal</script>')


class MembershipOperatorTests(unittest.TestCase):
    def setUp(self):
        self.path = Path(self.enterContext(TemporaryDirectory())) / 'migration.sqlite3'

    def test_bootstrap_is_atomic_and_never_elevates_existing_admin(self):
        initialize(self.path)
        with connect(self.path) as db:
            old = Auth(db).register('legacy-admin', PASSWORD)
            db.execute('INSERT INTO admin_owner VALUES (1,?)', (old,))
            before = db.execute('SELECT * FROM credentials').fetchall()
        for name, password in [('newroot', 'short'), ('legacy-admin', PASSWORD)]:
            with self.assertRaises((ValueError, __import__('sqlite3').IntegrityError)):
                bootstrap(self.path, name, password)
            with connect(self.path) as db:
                self.assertEqual(db.execute('SELECT * FROM member_settings').fetchall(), [])
                self.assertEqual(db.execute('SELECT * FROM member_accounts').fetchall(), [])
        root = bootstrap(self.path, 'protected-root', PASSWORD)
        with self.assertRaises(ValueError):
            bootstrap(self.path, 'second-root', PASSWORD)
        with connect(self.path) as db:
            self.assertEqual(db.execute('SELECT role FROM member_accounts WHERE user_id=?', (old,)).fetchone()[0], 'system_admin')
            self.assertEqual(db.execute('SELECT role FROM member_accounts WHERE user_id=?', (root,)).fetchone()[0], 'super_admin')
            self.assertEqual(db.execute('SELECT * FROM credentials WHERE user_id=?', (old,)).fetchall(), before)

    def test_enable_is_additive_idempotent_and_persisted(self):
        initialize(self.path)
        with connect(self.path) as db:
            admin = Auth(db).register('old admin', PASSWORD)
            owner = Auth(db).register('old owner', PASSWORD)
            customer = Auth(db).register('old customer', PASSWORD)
            db.execute('INSERT INTO admin_owner VALUES (1,?)', (admin,))
            db.execute('INSERT INTO stores(owner_user_id,name) VALUES (?,?)', (owner, 'Existing store'))
            db.execute('INSERT INTO chats(user_id,created_at,question,answer) VALUES (?,?,?,?)', (customer, '2026-12-12T00:00:00+00:00', 'Keep', 'Mock'))
            db.execute('INSERT INTO ai_access VALUES (?,?)', (customer, 1))
            tables = ['users', 'credentials', 'chats', 'stores', 'ai_access', 'admin_owner']
            snapshots = {t: db.execute('SELECT * FROM '+t).fetchall() for t in tables}
        for flag in (True, False):
            with TestClient(create_app(Settings(self.path, admin_managed=True, membership_enabled=flag))) as c:
                h = {'Authorization': 'Bearer '+c.post('/api/auth/login', json={'name': 'old customer', 'password': PASSWORD}).json()['access_token']}
                me = c.get('/api/me', headers=h).json()
                self.assertEqual((me['role'], me['membership_status'], me['live_allowed']), ('customer', 'approved', True))
                self.assertTrue(c.get('/api/auth/registration-options').json()['enabled'])
                self.assertEqual(c.get('/api/me/chats', headers=h).json()[0]['question'], 'Keep')
        with connect(self.path) as db:
            for t in tables:
                self.assertEqual(db.execute('SELECT * FROM '+t).fetchall(), snapshots[t], t)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM member_accounts WHERE role='super_admin'").fetchone()[0], 0)
            self.assertEqual(db.execute('PRAGMA integrity_check').fetchone()[0], 'ok')

    def test_demo_seed_guards_and_rerun_preserve_identity_password_and_state(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(ValueError): seed_demo(self.path)
        with patch.dict(os.environ, SEED_ENV, clear=True):
            ids = seed_demo(self.path)
            with connect(self.path) as db:
                before = db.execute('SELECT * FROM credentials ORDER BY user_id').fetchall()
                db.execute("UPDATE member_accounts SET display_name='Keep custom name',status='suspended' WHERE user_id=?", (ids['customer'],))
            self.assertEqual(seed_demo(self.path), ids)
            with connect(self.path) as db:
                self.assertEqual(db.execute('SELECT * FROM credentials ORDER BY user_id').fetchall(), before)
                self.assertEqual(db.execute('SELECT display_name,status FROM member_accounts WHERE user_id=?', (ids['customer'],)).fetchone(), ('Keep custom name', 'suspended'))
            with self.assertRaises(ValueError): seed_demo(Path('/app/data/forbidden.sqlite3'))
        with self.assertRaises(ValueError):
            with TestClient(create_app(Settings(self.path, admin_managed=True))): pass
        with TestClient(create_app(Settings(self.path, admin_managed=True, demo_mode=True)), client=('203.0.113.10', 1000)) as c:
            self.assertEqual(c.get('/').status_code, 403)
        with TestClient(create_app(Settings(self.path, admin_managed=True, demo_mode=True)), client=('127.0.0.1', 1000), base_url='https://public.example') as c:
            self.assertEqual(c.get('/').status_code, 403)

    def test_seed_refuses_real_accounts_and_invalid_config_before_mutation(self):
        initialize(self.path)
        with connect(self.path) as db: Auth(db).register('real data', PASSWORD)
        with patch.dict(os.environ, SEED_ENV, clear=True):
            with self.assertRaises(ValueError): seed_demo(self.path)
        with self.assertRaises(ValueError): Settings(self.path, membership_enabled=True)
        with self.assertRaises(ValueError): Settings(self.path, demo_mode=True, mode='live')
        with connect(self.path) as db:
            self.assertEqual(db.execute('SELECT name FROM users').fetchall(), [('real data',)])
            self.assertEqual(db.execute('SELECT * FROM member_settings').fetchall(), [])


if __name__ == '__main__':
    unittest.main()

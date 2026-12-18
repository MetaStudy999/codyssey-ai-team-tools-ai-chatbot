"""Approved live acceptance using private QA credentials; mock AI only.

Run only for the named staging rollout. Creates three explicitly named QA users
and one QA store, never changes existing users or resets passwords.
"""
import json
import os
import sys
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen


def main():
    base = Path(sys.argv[1])
    accounts = json.loads((base / 'b71-membership-private.json').read_text())
    origin = 'https://b7-1-chatbot-staging.up.railway.app'
    state, checks = {}, []

    def send(method, url, headers=None, body=None):
        headers = dict(headers or {})
        data = None
        if body is not None:
            data = json.dumps(body, ensure_ascii=False).encode()
            headers['Content-Type'] = 'application/json'
        request = Request(origin + url, method=method, headers=headers, data=data)
        try:
            response = urlopen(request, timeout=30)
        except HTTPError as exc:
            response = exc
        with response:
            raw = response.read()
            return response.code, json.loads(raw) if raw else None

    def expect(method, url, code, role=None, body=None):
        status, data = send(method, url, state[role]['headers'] if role else None, body)
        assert status == code, (method, url, status, data)
        checks.append({'method': method, 'path': url, 'status': status, 'actor': role})
        return data

    def login(role):
        status, data = send('POST', '/api/auth/login', body=accounts[role])
        assert status == 200, 'Login failed for ' + role
        state.setdefault(role, {})['headers'] = {'Authorization': 'Bearer ' + data['access_token']}
        me = expect('GET', '/api/me', 200, role)
        assert me['ai_mode'] == 'mock'
        state[role].update(user_id=me['user_id'], profile=me)

    def signup(role, extra):
        status, data = send('POST', '/api/auth/register', body={**accounts[role], 'role': role, **extra})
        assert status in (201, 409), (role, status, data)
        login(role)
        info = expect('GET', '/api/me/membership', 200, role)
        pending = next((r for r in info['requests'] if r['state'] == 'pending'), None)
        state[role]['application_id'] = pending['id'] if pending else None
        assert info['role'] == role
        return info

    def approve(role, actor):
        rid = state[role]['application_id']
        assert rid
        result = expect('POST', f'/api/member-requests/{rid}/decision', 200, actor,
            {'action': 'approve', 'reason': '[시험] 승인 관계와 가입 상태 검증'})
        assert result['state'] == 'approved'
        profile = expect('GET', '/api/me', 200, role)
        assert profile['membership_status'] == 'approved' and not profile['live_allowed']
        state[role]['profile'] = profile

    login('super_admin')
    assert state['super_admin']['profile']['role'] == 'super_admin'
    admin = signup('system_admin', {'reason': '[시험] 단계별 가입 승인과 화면 검증'})
    assert admin['status'] == 'pending'
    expect('GET', '/api/admin/overview', 403, 'system_admin')
    owner = signup('store_owner', {'store_name': '[시험] 회원가입 승인 검증 매장',
        'description': '회원가입·승인 전용 합성 데이터'})
    assert owner['status'] == 'pending'
    expect('GET', '/api/owner/store', 403, 'store_owner')
    # Highest operator cannot bypass system-admin -> owner approval.
    expect('POST', f"/api/member-requests/{state['store_owner']['application_id']}/decision", 403,
        'super_admin', {'action': 'approve'})
    approve('system_admin', 'super_admin')
    approve('store_owner', 'system_admin')
    sid = state['store_owner']['profile']['store_id']
    assert sid and sid != 1
    customer = signup('customer', {'store_id': sid})
    assert customer['status'] == 'pending'
    expect('GET', '/api/me/chats', 403, 'customer')
    expect('POST', f"/api/member-requests/{state['customer']['application_id']}/decision", 403,
        'system_admin', {'action': 'approve'})
    approve('customer', 'store_owner')
    expect('GET', '/api/admin/overview', 403, 'customer')
    expect('GET', '/api/me/chats?store_id=1', 403, 'customer')
    stores = expect('GET', '/api/stores', 200, 'customer')
    assert [s['store_id'] for s in stores['stores']] == [sid]
    uid = state['customer']['user_id']
    member = expect('GET', '/api/me/membership', 200, 'customer')
    payload = {'display_name': '[시험] 회원가입 검증 고객', 'status': 'suspended',
        'revision': member['revision'], 'reason': '[시험] 이용 정지 및 즉시 접근 차단 검증'}
    changed = expect('PATCH', f'/api/members/{uid}', 200, 'store_owner', payload)
    expect('GET', '/api/me/chats', 403, 'customer')
    payload.update(status='approved', revision=changed['revision'], reason='[시험] 정상 이용 복구')
    expect('PATCH', f'/api/members/{uid}', 200, 'store_owner', payload)
    expect('GET', '/api/me/chats', 200, 'customer')
    history = expect('GET', f'/api/members/{uid}/audit', 200, 'store_owner')
    assert len(history['events']) == 3
    overview = expect('GET', '/api/admin/overview', 200, 'system_admin')
    assert overview['system']['ai_mode'] == 'mock' and overview['usage']['attempts'] == 9
    assert overview['metrics']['users'] == 11 and overview['metrics']['stores'] == 2
    record = {'site': origin, 'test_users': {r: {'id': x['user_id'], 'role': r, 'approved': True}
        for r, x in state.items()}, 'test_store_id': sid, 'checks': checks,
        'audit_events': len(history['events']), 'ai_attempts_before_and_after': 9,
        'ai_mode': 'mock', 'new_users': 3, 'new_stores': 1}
    Path('docs/evidence/b71-membership-live-api-20261213.json').write_text(
        json.dumps(record, ensure_ascii=False, indent=2))
    private = base / 'b71-membership-live-state.json'
    private.write_text(json.dumps(state, ensure_ascii=False))
    os.chmod(private, 0o600)
    print(json.dumps({'result': 'PASS', 'live_checks': len(checks),
        'test_user_ids': {r: s['user_id'] for r, s in state.items()}, 'test_store_id': sid,
        'audit_events': len(history['events']), 'ai_mode': 'mock', 'actual_ai_calls': 9}, ensure_ascii=False))


if __name__ == '__main__':
    main()

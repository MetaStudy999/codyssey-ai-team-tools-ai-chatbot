"""Opt-in, additive membership workflow. AI approval remains a separate contract."""
# 회원: 가입·역할 변경 신청, 단계별 담당자 승인, 감사 이력. AI 사용 승인은 별개.
import json
from datetime import datetime, timezone
from typing import Literal, NamedTuple

from fastapi import Header, Query, Request, Path as ApiPath
from pydantic import BaseModel, ConfigDict, Field

from .auth import Auth, AccountStateError
from .store import connect

Role = Literal['customer', 'store_owner', 'system_admin']
Status = Literal['pending', 'approved', 'rejected', 'suspended']
MAX_ID = 9223372036854775807


class MemberError(Exception):
    def __init__(self, code, status=403):
        """회원 업무 오류 코드와 HTTP 상태를 함께 보관한다."""
        self.code, self.status = code, status


class Signup(BaseModel):
    model_config = ConfigDict(extra='forbid')
    name: str = Field(min_length=1, max_length=64)
    password: str = Field(min_length=1, max_length=128)
    role: Role = 'customer'
    store_id: int | None = Field(default=None, strict=True, gt=0, le=MAX_ID)
    store_name: str = Field(default='', max_length=100)
    description: str = Field(default='', max_length=1000)
    reason: str = Field(default='', max_length=500)


class RoleApplication(BaseModel):
    model_config = ConfigDict(extra='forbid')
    role: Role
    store_id: int | None = Field(default=None, strict=True, gt=0, le=MAX_ID)
    store_name: str = Field(default='', max_length=100)
    description: str = Field(default='', max_length=1000)
    reason: str = Field(default='', max_length=500)


class Decision(BaseModel):
    model_config = ConfigDict(extra='forbid')
    action: Literal['approve', 'reject']
    reason: str = Field(default='', max_length=500)


class MemberEdit(BaseModel):
    model_config = ConfigDict(extra='forbid')
    display_name: str = Field(min_length=1, max_length=64)
    status: Literal['approved', 'suspended']
    revision: int = Field(strict=True, ge=1, le=MAX_ID)
    reason: str = Field(min_length=1, max_length=500)


class ProfileEdit(BaseModel):
    model_config = ConfigDict(extra='forbid')
    display_name: str = Field(min_length=1, max_length=64)


def now():
    """회원 신청 및 감사 기록용 UTC 시각 문자열을 만든다."""
    return datetime.now(timezone.utc).isoformat()


def enable_members(db):
    # Caller owns the transaction, including protected operator creation.
    """기존 계정의 역할·소속을 보존하며 회원 기능을 추가로 활성화한다."""
    db.execute("INSERT OR IGNORE INTO member_accounts(user_id,role,status,store_id,display_name,legacy) "
               "SELECT u.id,CASE WHEN a.user_id IS NOT NULL THEN 'system_admin' "
               "WHEN s.id IS NOT NULL THEN 'store_owner' ELSE 'customer' END,'approved',s.id,u.name,1 "
               "FROM users u LEFT JOIN admin_owner a ON a.user_id=u.id "
               "LEFT JOIN stores s ON s.owner_user_id=u.id")
    db.execute("INSERT OR REPLACE INTO member_settings VALUES ('enabled','YES')")


def initialize_members(path, enabled, demo):
    """저장된 회원 활성화·시연 설정을 읽고 보호 조건을 유지한다."""
    with connect(path) as db:
        db.execute('BEGIN IMMEDIATE')
        saved = dict(db.execute('SELECT key,value FROM member_settings'))
        if saved.get('demo') == 'YES' and not demo:
            raise ValueError('A demo database cannot run in a non-demo application')
        enabled = enabled or saved.get('enabled') == 'YES'
        if enabled:
            # Existing accounts retain working roles; never infer membership from ai_access.
            enable_members(db)
        return enabled, saved.get('demo') == 'YES'


def account(db, uid):
    """사용자 ID로 현재 회원 역할·상태·소속·개정 정보를 조회한다."""
    row = db.execute('SELECT user_id,role,status,store_id,display_name,legacy,revision FROM member_accounts WHERE user_id=?', (uid,)).fetchone()
    if not row:
        raise MemberError('MEMBER_NOT_FOUND', 404)
    return dict(zip(('user_id','role','status','store_id','display_name','legacy','revision'), row))


def ensure_store_access(db, uid, sid):
    """미승인 회원 및 다른 매장 고객의 접근을 거부한다. 기존 호환 계정은 기존 정책을 따른다."""
    row = db.execute('SELECT role,status,store_id,legacy FROM member_accounts WHERE user_id=?', (uid,)).fetchone()
    if row and (row[1] != 'approved' or (row[0] == 'customer' and not row[3] and row[2] != sid)):
        raise MemberError('STORE_MEMBERSHIP_REQUIRED')


def validate_application(db, body):
    """고객의 신청 매장, 점주의 매장명, 시스템 관리자의 신청 사유를 검사한다."""
    if body.role == 'customer':
        row = db.execute("SELECT 1 FROM stores s JOIN member_accounts m ON m.user_id=s.owner_user_id "
                         "WHERE s.id=? AND m.role='store_owner' AND m.status='approved'", (body.store_id,)).fetchone()
        if not row:
            raise MemberError('SIGNUP_STORE_REQUIRED', 422)
    elif body.role == 'store_owner' and not body.store_name.strip():
        raise MemberError('SIGNUP_STORE_NAME_REQUIRED', 422)
    elif body.role == 'system_admin' and not body.reason.strip():
        raise MemberError('SIGNUP_REASON_REQUIRED', 422)
    if body.role != 'customer' and body.store_id is not None:
        raise MemberError('INVALID_INPUT', 422)


def add_application(db, uid, body):
    """가입 또는 역할 변경 신청을 승인 대기 상태로 저장한다."""
    return db.execute("INSERT INTO member_requests(user_id,requested_role,store_id,store_name,description,reason,state,created_at) "
                      "VALUES (?,?,?,?,?,?,'pending',?)", (uid, body.role, body.store_id,
                      body.store_name.strip(), body.description.strip(), body.reason.strip(), now())).lastrowid


def apply_signup(db, body):
    """사용자·인증정보·회원·가입 신청을 한 트랜잭션으로 생성한다."""
    db.execute('BEGIN IMMEDIATE')
    validate_application(db, body)
    user_id = Auth(db).register(body.name, body.password, manage_transaction=False)
    db.execute("INSERT INTO member_accounts(user_id,role,status,store_id,display_name) VALUES (?,?,'pending',?,?)",
               (user_id, body.role, body.store_id, body.name.strip()))
    application_id = add_application(db, user_id, body)
    return {'user_id': user_id, 'membership_status': 'pending', 'application_id': application_id}


def request_rows(db, uid):
    """해당 회원의 최근 가입·역할 신청 이력을 읽는다."""
    return [dict(zip(('id','requested_role','store_id','store_name','reason','state','created_at','decided_at','decision_reason'), r))
            for r in db.execute('SELECT id,requested_role,store_id,store_name,reason,state,created_at,decided_at,decision_reason '
                                'FROM member_requests WHERE user_id=? ORDER BY id DESC LIMIT 20', (uid,))]


def can_manage(actor, target):
    """자기 계정 수정 금지와 상위 역할별 관리 범위를 판단한다."""
    if actor['status'] != 'approved' or actor['user_id'] == target['user_id']:
        return False
    if actor['role'] == 'super_admin':
        return target['role'] != 'super_admin'
    if actor['role'] == 'system_admin':
        return target['role'] == 'store_owner'
    return actor['role'] == 'store_owner' and target['role'] == 'customer' and actor['store_id'] == target['store_id']


class MembershipApplicationRow(NamedTuple):
    """승인에 필요한 신청 행의 필드에 이름을 붙인다."""
    id: int
    user_id: int
    requested_role: str
    store_id: int | None
    store_name: str
    description: str
    state: str


def can_decide(actor: dict, row: tuple) -> bool:
    """승인 담당자의 역할과 매장 범위, 자기 승인 금지를 판단한다."""
    application = MembershipApplicationRow(*row)
    if actor['status'] != 'approved' or actor['user_id'] == application.user_id:
        return False
    if application.requested_role == 'system_admin':
        return actor['role'] == 'super_admin'
    if application.requested_role == 'store_owner':
        return actor['role'] == 'system_admin'
    return actor['role'] == 'store_owner' and actor['store_id'] == application.store_id


def audit(db, actor, target, action, previous, current, reason, request_id):
    """회원 변경 전후 값과 수행자·대상자·요청 추적 ID를 감사 이력에 남긴다."""
    db.execute((
        'INSERT INTO '
        'member_audit(actor_id,target_id,action,previous,current,reason,request_id,created_at) '
        'VALUES (?,?,?,?,?,?,?,?)'
    ),
               (actor, target, action, json.dumps(previous, ensure_ascii=False), json.dumps(current, ensure_ascii=False), reason, request_id, now()))


def approve_member_application(db, application: MembershipApplicationRow):
    """승인된 역할과 소속을 반영한다. 호출자가 트랜잭션을 관리한다."""
    store_id = application.store_id
    if application.requested_role == 'store_owner':
        # 점주 승인 시 새 매장을 만들고 그 매장에 점주를 연결한다.
        store_id = db.execute(
            'INSERT INTO stores(owner_user_id,name,description) VALUES (?,?,?)',
            (application.user_id, application.store_name, application.description),
        ).lastrowid
    if application.requested_role == 'customer':
        # 신청 이후 매장 운영 상태가 바뀌었을 수 있으므로 다시 검사한다.
        validate_application(db, RoleApplication(role='customer', store_id=store_id))
    db.execute(
        "UPDATE member_accounts SET "
        "role=?,status='approved',store_id=?,legacy=0,revision=revision+1 WHERE "
        "user_id=?",
        (application.requested_role, store_id, application.user_id),
    )


def reject_member_application(db, application: MembershipApplicationRow, previous_account, reason):
    """거절 사유는 필수이며, 기존 승인 회원의 역할은 유지한다."""
    if not reason.strip():
        raise MemberError('DECISION_REASON_REQUIRED', 422)
    if previous_account['status'] == 'pending':
        db.execute(
            "UPDATE member_accounts SET status='rejected',revision=revision+1 WHERE user_id=?",
            (application.user_id,),
        )


def register_membership_routes(app, path, settings, session_token, error):
    """회원 신청·승인·정지·조회 등 회원 역할 API를 등록한다."""
    @app.exception_handler(MemberError)
    async def member_error(request, exc):
        # 회원 업무 오류를 기존 공통 오류 응답으로 변환한다.
        return error(request, exc.code, exc.status)

    @app.exception_handler(AccountStateError)
    async def state_error(request, exc):
        # 보호 기능에서 미승인 회원의 접근을 거부한다.
        return error(request, 'ACCOUNT_NOT_APPROVED', 403)

    def enabled():
        """회원 관리 기능을 사용할 수 있는 상태인지 확인한다."""
        if not app.state.membership_enabled:
            raise MemberError('MEMBERSHIP_DISABLED', 404)

    def actor(db, authorization, pending=False):
        """요청자의 인증·회원 상태와 현재 계정 정보를 확인한다."""
        enabled()
        user_id = Auth(db).require_user(session_token(authorization), allow_pending=pending)
        return account(db, user_id)

    @app.get('/api/auth/registration-options')
    def options(after: int = Query(default=0, ge=0, le=MAX_ID)):
        # 가입 가능한 승인 점주의 매장을 페이지 단위로 제공한다.
        if not app.state.membership_enabled:
            return {'enabled': False, 'stores': [], 'next_after': None}
        with connect(path) as db:
            rows = db.execute("SELECT s.id,s.name FROM stores s JOIN member_accounts m ON m.user_id=s.owner_user_id "
                              "WHERE s.id>? AND m.role='store_owner' AND m.status='approved' ORDER BY s.id LIMIT 101", (after,)).fetchall()
            return {'enabled': True, 'stores': [{'store_id': r[0], 'name': r[1]} for r in rows[:100]],
                    'next_after': rows[99][0] if len(rows)>100 else None}

    @app.get('/api/me/membership')
    def my_membership(authorization: str | None = Header(default=None)):
        # 본인 회원 상태와 신청 이력을 조회한다.
        with connect(path) as db:
            current_member = actor(db, authorization, True)
            return {**current_member, 'requests': request_rows(db, current_member['user_id'])}

    @app.put('/api/me/member-profile')
    def my_profile(body: ProfileEdit, request: Request, authorization: str | None = Header(default=None)):
        # 본인 표시 이름을 변경하고 감사 기록을 저장한다.
        if not body.display_name.strip():
            raise MemberError('INVALID_INPUT', 422)
        with connect(path) as db:
            db.execute('BEGIN IMMEDIATE')
            current_member = actor(db, authorization, True)
            db.execute('UPDATE member_accounts SET display_name=?,revision=revision+1 WHERE user_id=?', (body.display_name.strip(), current_member['user_id']))
            audit(db, current_member['user_id'], current_member['user_id'], 'profile', current_member, account(db, current_member['user_id']), '', request.state.request_id)
        return {'saved': True}

    @app.post('/api/me/role-request', status_code=201)
    def role_request(body: RoleApplication, authorization: str | None = Header(default=None)):
        # 기존 역할을 바로 변경하지 않고 승인 대상 신청을 생성한다.
        with connect(path) as db:
            db.execute('BEGIN IMMEDIATE')
            me = actor(db, authorization)
            same_customer_new_store = body.role == me['role'] == 'customer' and (body.store_id != me['store_id'] or me['legacy'])
            if (body.role == me['role'] and not same_customer_new_store) or me['role'] == 'super_admin':
                raise MemberError('ROLE_CHANGE_INVALID', 409)
            if db.execute('SELECT 1 FROM stores WHERE owner_user_id=?', (me['user_id'],)).fetchone():
                raise MemberError('STORE_REASSIGN_REQUIRED', 409)
            if db.execute("SELECT 1 FROM member_requests WHERE user_id=? AND state='pending'", (me['user_id'],)).fetchone():
                raise MemberError('APPLICATION_PENDING', 409)
            validate_application(db, body)
            return {'application_id': add_application(db, me['user_id'], body), 'state': 'pending'}

    @app.get('/api/members')
    def members(after: int = Query(default=0, ge=0, le=MAX_ID), q: str = Query(default='', max_length=64),
                role: Literal['','customer','store_owner','system_admin','super_admin'] = '',
                status: Literal['','pending','approved','rejected','suspended'] = '',
                authorization: str | None = Header(default=None)):
        # 담당자 권한 범위 안에서 검색·필터·페이지 조건으로 회원 및 신청을 조회한다.
        with connect(path) as db:
            me = actor(db, authorization)
            conditions, args = ['m.user_id>?'], [after]
            if me['role'] == 'store_owner':
                conditions += ["((m.role='customer' AND m.store_id=?) OR EXISTS(SELECT 1 FROM member_requests r WHERE r.user_id=m.user_id AND r.state='pending' AND r.requested_role='customer' AND r.store_id=?))"]
                args.extend([me['store_id'], me['store_id']])
            elif me['role'] == 'system_admin':
                conditions += ["(m.role='store_owner' OR EXISTS(SELECT 1 FROM member_requests r WHERE r.user_id=m.user_id AND r.state='pending' AND r.requested_role='store_owner'))"]
            elif me['role'] != 'super_admin':
                raise MemberError('MEMBER_FORBIDDEN')
            if q:
                conditions.append('(u.name LIKE ? OR m.display_name LIKE ?)')
                args.extend(['%'+q+'%']*2)
            if role:
                conditions.append('(m.role=? OR EXISTS(SELECT 1 FROM member_requests r WHERE r.user_id=m.user_id AND r.state=\'pending\' AND r.requested_role=?))')
                args.extend([role, role])
            if status:
                conditions.append("(m.status=? OR (?='pending' AND EXISTS(SELECT 1 FROM member_requests r WHERE r.user_id=m.user_id AND r.state='pending')))")
                args.extend([status, status])
            ids = db.execute('SELECT m.user_id,u.name FROM member_accounts m JOIN users u ON u.id=m.user_id WHERE '+
                             ' AND '.join(conditions)+' ORDER BY m.user_id LIMIT 51', args).fetchall()
            result=[]
            for uid, name in ids[:50]:
                target=account(db, uid)
                requests=request_rows(db, uid)
                pending=next((r for r in requests if r['state']=='pending'), None)
                decision=False
                if pending:
                    decision=can_decide(me, (pending['id'],uid,pending['requested_role'],pending['store_id'],'','','pending'))
                access=db.execute('SELECT allowed FROM ai_access WHERE user_id=?', (uid,)).fetchone()
                result.append({**target, 'name':name,'requests':requests,'can_manage':can_manage(me,target),
                               'can_decide':decision, 'live_allowed': access == (1,)})
            return {'members':result, 'next_after':ids[49][0] if len(ids)>50 else None}

    @app.post('/api/member-requests/{rid}/decision')
    def decide(body: Decision, request: Request, rid: int = ApiPath(gt=0, le=MAX_ID),
               authorization: str | None = Header(default=None)):
        # 승인권·신청 상태를 검사한 후 회원과 신청, 감사 기록을 한 트랜잭션에서 변경한다.
        with connect(path) as db:
            db.execute('BEGIN IMMEDIATE')
            current_member = actor(db, authorization)
            application_row = db.execute(
                'SELECT id,user_id,requested_role,store_id,store_name,description,state '
                'FROM member_requests WHERE id=?',
                (rid,),
            ).fetchone()
            if not application_row:
                raise MemberError('APPLICATION_NOT_FOUND',404)
            application = MembershipApplicationRow(*application_row)
            # 1. 담당자의 승인 권한을 확인한다. 자기 승인은 허용하지 않는다.
            if not can_decide(current_member, application):
                raise MemberError('MEMBER_FORBIDDEN')
            # 2. 이미 완료된 요청을 재전송한 경우 중복 변경을 차단한다.
            decision_state = 'approved' if body.action == 'approve' else 'rejected'
            if application.state != 'pending':
                if application.state == decision_state:
                    return {'state':decision_state, 'replayed':True}
                raise MemberError('MEMBER_CONFLICT',409)
            previous_account = account(db, application.user_id)
            if previous_account['status'] == 'suspended':
                raise MemberError('ACCOUNT_NOT_APPROVED')
            # 3. 승인 또는 거절 업무를 처리한다. 신청·감사 기록과 같은 트랜잭션이다.
            if decision_state == 'rejected':
                reject_member_application(db, application, previous_account, body.reason)
            else:
                approve_member_application(db, application)

            # 4. 결정과 변경 전후 이력을 남긴다.
            db.execute(
                'UPDATE member_requests SET state=?,decided_at=?,decided_by=?,decision_reason=? '
                'WHERE id=?',
                (decision_state, now(), current_member['user_id'], body.reason.strip(), rid),
            )
            audit(
                db, current_member['user_id'], application.user_id, decision_state,
                previous_account, account(db, application.user_id), body.reason.strip(),
                request.state.request_id,
            )
            return {'state': decision_state, 'replayed': False}

    @app.patch('/api/members/{uid}')
    def edit(body: MemberEdit, request: Request, uid: int = ApiPath(gt=0, le=MAX_ID),
             authorization: str | None = Header(default=None)):
        # 상위 담당자가 관리 가능한 회원만 개정 번호 충돌 없이 수정·정지한다.
        with connect(path) as db:
            db.execute('BEGIN IMMEDIATE')
            current_member=actor(db,authorization)
            target=account(db,uid)
            if not can_manage(current_member,target):
                raise MemberError('MEMBER_FORBIDDEN')
            if target['status'] not in ('approved','suspended') or target['revision'] != body.revision:
                raise MemberError('MEMBER_CONFLICT',409)
            if not body.display_name.strip() or not body.reason.strip():
                raise MemberError('INVALID_INPUT',422)
            db.execute('UPDATE member_accounts SET display_name=?,status=?,revision=revision+1 WHERE user_id=?',(body.display_name.strip(),body.status,uid))
            audit(db,current_member['user_id'],uid,'edit',target,account(db,uid),body.reason.strip(),request.state.request_id)
            return account(db,uid)

    @app.get('/api/members/{uid}/audit')
    def history(uid: int = ApiPath(gt=0, le=MAX_ID), authorization: str | None = Header(default=None)):
        # 본인 또는 허용된 관리 대상의 감사 이력을 읽는다.
        with connect(path) as db:
            current_member=actor(db,authorization)
            target=account(db,uid)
            if current_member['user_id'] != uid and not can_manage(current_member,target):
                raise MemberError('MEMBER_FORBIDDEN')
            rows=db.execute((
                'SELECT actor_id,action,previous,current,reason,request_id,created_at FROM '
                'member_audit WHERE target_id=? ORDER BY id DESC LIMIT 100'
            ),(uid,)).fetchall()
            return {'events':[dict(zip(('actor_id','action','previous','current','reason','request_id','created_at'),r)) for r in rows]}

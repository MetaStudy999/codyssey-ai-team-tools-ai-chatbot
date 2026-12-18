"""선택적 회원 승인 흐름을 처리하고 AI 이용 승인과 분리한다."""

import json
from datetime import datetime, timezone
from typing import Literal, NamedTuple

from fastapi import Header, Query, Request, Path as ApiPath
from pydantic import BaseModel, ConfigDict, Field

from . import repositories as repo
from .auth import Auth, AccountStateError
from .store import connect

Role = Literal['customer', 'store_owner', 'system_admin']
Status = Literal['pending', 'approved', 'rejected', 'suspended']
MAX_ID = 9223372036854775807


class MemberError(Exception):
    """회원 업무 실패 코드와 HTTP 상태를 전달하는 예외."""

    def __init__(self, code, status=403):
        """회원 업무 실패 코드와 HTTP 상태를 설정한다."""
        self.code, self.status = code, status


class Signup(BaseModel):
    # 가입 및 역할 신청 입력 형식.
    model_config = ConfigDict(extra='forbid')
    name: str = Field(min_length=1, max_length=64)
    password: str = Field(min_length=1, max_length=128)
    role: Role = 'customer'
    store_id: int | None = Field(default=None, strict=True, gt=0, le=MAX_ID)
    store_name: str = Field(default='', max_length=100)
    description: str = Field(default='', max_length=1000)
    reason: str = Field(default='', max_length=500)


class RoleApplication(BaseModel):
    # 역할 변경 신청 입력 형식.
    model_config = ConfigDict(extra='forbid')
    role: Role
    store_id: int | None = Field(default=None, strict=True, gt=0, le=MAX_ID)
    store_name: str = Field(default='', max_length=100)
    description: str = Field(default='', max_length=1000)
    reason: str = Field(default='', max_length=500)


class Decision(BaseModel):
    # 회원 신청 승인·거절 입력 형식.
    model_config = ConfigDict(extra='forbid')
    action: Literal['approve', 'reject']
    reason: str = Field(default='', max_length=500)


class MemberEdit(BaseModel):
    # 회원 표시 이름, 상태 및 변경 버전 입력 형식.
    model_config = ConfigDict(extra='forbid')
    display_name: str = Field(min_length=1, max_length=64)
    status: Literal['approved', 'suspended']
    revision: int = Field(strict=True, ge=1, le=MAX_ID)
    reason: str = Field(min_length=1, max_length=500)


class ProfileEdit(BaseModel):
    # 본인 표시 이름 수정 입력 형식.
    model_config = ConfigDict(extra='forbid')
    display_name: str = Field(min_length=1, max_length=64)


def now():
    """현재 UTC 시각을 ISO 8601 문자열로 반환한다."""
    return datetime.now(timezone.utc).isoformat()


def enable_members(db):
    # Caller owns the transaction, including protected operator creation.
    """기존 사용자 역할을 보존하며 회원 관리 기능을 활성화한다."""
    db.execute(
        "INSERT OR IGNORE INTO"
        " member_accounts(user_id,role,status,store_id,display_name,legacy)"
        " SELECT u.id,CASE WHEN a.user_id IS NOT NULL THEN 'system_admin' WHEN"
        " s.id IS NOT NULL THEN 'store_owner' ELSE 'customer'"
        " END,'approved',s.id,u.name,1 FROM users u LEFT JOIN admin_owner a ON"
        " a.user_id=u.id LEFT JOIN stores s ON s.owner_user_id=u.id"
    )
    db.execute(
        "INSERT OR REPLACE INTO member_settings VALUES ('enabled','YES')"
    )


def initialize_members(path, enabled, demo):
    """회원 기능의 저장 설정을 읽고 필요한 초기화를 수행한다."""
    with connect(path) as db:
        db.execute('BEGIN IMMEDIATE')
        saved = dict(db.execute('SELECT key,value FROM member_settings'))
        if saved.get('demo') == 'YES' and not demo:
            raise ValueError(
                'A demo database cannot run in a non-demo application'
            )
        enabled = enabled or saved.get('enabled') == 'YES'
        if enabled:
            # Existing accounts retain working roles; never infer membership
            # from ai_access.
            enable_members(db)
        return enabled, saved.get('demo') == 'YES'


def account(db, uid):
    """회원 식별자에 해당하는 회원 상태와 역할을 조회한다."""
    row = db.execute(
        'SELECT user_id,role,status,store_id,display_name,legacy,revision FROM'
        ' member_accounts WHERE user_id=?',
        (uid,),
    ).fetchone()
    if not row:
        raise MemberError('MEMBER_NOT_FOUND', 404)
    return dict(
        zip(
            (
                'user_id',
                'role',
                'status',
                'store_id',
                'display_name',
                'legacy',
                'revision',
            ),
            row,
        )
    )


def ensure_store_access(db, uid, sid):
    """회원의 승인 여부 및 매장 접근 범위를 검사한다."""
    row = db.execute(
        'SELECT role,status,store_id,legacy FROM member_accounts WHERE'
        ' user_id=?',
        (uid,),
    ).fetchone()
    if row and (
        row[1] != 'approved'
        or (row[0] == 'customer' and not row[3] and row[2] != sid)
    ):
        raise MemberError('STORE_MEMBERSHIP_REQUIRED')


def validate_application(db, body):
    """신청 역할별 필수 정보와 매장 조건을 검사한다."""
    if body.role == 'customer':
        row = db.execute(
            "SELECT 1 FROM stores s JOIN member_accounts m ON"
            " m.user_id=s.owner_user_id WHERE s.id=? AND m.role='store_owner'"
            " AND m.status='approved'",
            (body.store_id,),
        ).fetchone()
        if not row:
            raise MemberError('SIGNUP_STORE_REQUIRED', 422)
    elif body.role == 'store_owner' and not body.store_name.strip():
        raise MemberError('SIGNUP_STORE_NAME_REQUIRED', 422)
    elif body.role == 'system_admin' and not body.reason.strip():
        raise MemberError('SIGNUP_REASON_REQUIRED', 422)
    if body.role != 'customer' and body.store_id is not None:
        raise MemberError('INVALID_INPUT', 422)


def add_application(db, uid, body):
    """대기 상태 신청을 기록하고 식별자를 반환한다."""
    return db.execute(
        "INSERT INTO"
        " member_requests(user_id,requested_role,store_id,store_name,"
        "description,reason,state,created_at)"
        " VALUES (?,?,?,?,?,?,'pending',?)",
        (
            uid,
            body.role,
            body.store_id,
            body.store_name.strip(),
            body.description.strip(),
            body.reason.strip(),
            now(),
        ),
    ).lastrowid


def apply_signup(db, body):
    """사용자 등록과 회원 신청을 하나의 트랜잭션에서 처리한다."""
    db.execute('BEGIN IMMEDIATE')
    validate_application(db, body)
    uid = Auth(db).register(body.name, body.password, manage_transaction=False)
    db.execute(
        "INSERT INTO"
        " member_accounts(user_id,role,status,store_id,display_name) VALUES"
        " (?,?,'pending',?,?)",
        (uid, body.role, body.store_id, body.name.strip()),
    )
    rid = add_application(db, uid, body)
    return {
        'user_id': uid,
        'membership_status': 'pending',
        'application_id': rid,
    }


def request_rows(db, uid):
    """사용자의 최근 역할 신청 내역을 반환한다."""
    return [
        dict(
            zip(
                (
                    'id',
                    'requested_role',
                    'store_id',
                    'store_name',
                    'reason',
                    'state',
                    'created_at',
                    'decided_at',
                    'decision_reason',
                ),
                r,
            )
        )
        for r in db.execute(
            'SELECT'
            ' id,requested_role,store_id,store_name,reason,state,'
            'created_at,decided_at,decision_reason'
            ' FROM member_requests WHERE user_id=? ORDER BY id DESC LIMIT 20',
            (uid,),
        )
    ]


def can_manage(actor, target):
    """역할 계층과 매장 범위에 따라 관리 권한을 판단한다."""
    if actor['status'] != 'approved' or actor['user_id'] == target['user_id']:
        return False
    if actor['role'] == 'super_admin':
        return target['role'] != 'super_admin'
    if actor['role'] == 'system_admin':
        return target['role'] == 'store_owner'
    return (
        actor['role'] == 'store_owner'
        and target['role'] == 'customer'
        and actor['store_id'] == target['store_id']
    )


class MembershipApplicationRow(NamedTuple):
    """승인 결정에 사용하는 SQL 조회 행의 필드에 이름을 부여한다."""

    id: int
    user_id: int
    requested_role: str
    store_id: int | None
    store_name: str
    description: str
    state: str


def can_decide(actor: dict, row: tuple) -> bool:
    """자기 승인 금지 및 매장 범위를 포함한 승인 권한을 확인한다."""
    application = MembershipApplicationRow(*row)
    if (
        actor['status'] != 'approved'
        or actor['user_id'] == application.user_id
    ):
        return False
    if application.requested_role == 'system_admin':
        return actor['role'] == 'super_admin'
    if application.requested_role == 'store_owner':
        return actor['role'] == 'system_admin'
    return (
        actor['role'] == 'store_owner'
        and actor['store_id'] == application.store_id
    )


def audit(db, actor, target, action, previous, current, reason, request_id):
    """회원 변경 전후와 처리 사유 등 감사 기록을 저장한다."""
    db.execute(
        'INSERT INTO'
        ' member_audit(actor_id,target_id,action,previous,current,'
        'reason,request_id,created_at)'
        ' VALUES (?,?,?,?,?,?,?,?)',
        (
            actor,
            target,
            action,
            json.dumps(previous, ensure_ascii=False),
            json.dumps(current, ensure_ascii=False),
            reason,
            request_id,
            now(),
        ),
    )


def register_membership_routes(app, path, settings, session_token, error):
    """회원 신청, 승인 및 관리용 API 경로를 등록한다."""

    @app.exception_handler(MemberError)
    async def member_error(request, exc):
        """회원 업무 오류를 공통 HTTP 오류 응답으로 변환한다."""
        return error(request, exc.code, exc.status)

    @app.exception_handler(AccountStateError)
    async def state_error(request, exc):
        """계정 상태 오류를 공통 HTTP 오류 응답으로 변환한다."""
        return error(request, 'ACCOUNT_NOT_APPROVED', 403)

    def enabled():
        """회원 관리 기능이 활성화되어 있는지 검사한다."""
        if not app.state.membership_enabled:
            raise MemberError('MEMBERSHIP_DISABLED', 404)

    def actor(db, authorization, pending=False):
        """인증된 요청자의 회원 정보를 반환한다."""
        enabled()
        uid = Auth(db).require_user(
            session_token(authorization), allow_pending=pending
        )
        return account(db, uid)

    @app.get('/api/auth/registration-options')
    def options(after: int = Query(default=0, ge=0, le=MAX_ID)):
        # 가입 가능한 매장과 회원 기능 설정을 반환한다.
        if not app.state.membership_enabled:
            return {'enabled': False, 'stores': [], 'next_after': None}
        with connect(path) as db:
            rows = repo.registration_stores(db, after)
            return {
                'enabled': True,
                'stores': [
                    {'store_id': r[0], 'name': r[1]} for r in rows[:100]
                ],
                'next_after': rows[99][0] if len(rows) > 100 else None,
            }

    @app.get('/api/me/membership')
    def my_membership(authorization: str | None = Header(default=None)):
        # 현재 회원의 상태와 신청 내역을 반환한다.
        with connect(path) as db:
            me = actor(db, authorization, True)
            return {**me, 'requests': request_rows(db, me['user_id'])}

    @app.put('/api/me/member-profile')
    def my_profile(
        body: ProfileEdit,
        request: Request,
        authorization: str | None = Header(default=None),
    ):
        # 본인 표시 이름을 수정한다.
        if not body.display_name.strip():
            raise MemberError('INVALID_INPUT', 422)
        with connect(path) as db:
            db.execute('BEGIN IMMEDIATE')
            me = actor(db, authorization, True)
            repo.update_member_display_name(
                db, me['user_id'], body.display_name.strip()
            )
            audit(
                db,
                me['user_id'],
                me['user_id'],
                'profile',
                me,
                account(db, me['user_id']),
                '',
                request.state.request_id,
            )
        return {'saved': True}

    @app.post('/api/me/role-request', status_code=201)
    def role_request(
        body: RoleApplication, authorization: str | None = Header(default=None)
    ):
        # 현재 회원의 역할 변경 신청을 처리한다.
        with connect(path) as db:
            db.execute('BEGIN IMMEDIATE')
            me = actor(db, authorization)
            same_customer_new_store = body.role == me[
                'role'
            ] == 'customer' and (
                body.store_id != me['store_id'] or me['legacy']
            )
            if (body.role == me['role'] and not same_customer_new_store) or me[
                'role'
            ] == 'super_admin':
                raise MemberError('ROLE_CHANGE_INVALID', 409)
            if repo.shop_for_owner(db, me['user_id']) is not None:
                raise MemberError('STORE_REASSIGN_REQUIRED', 409)
            if repo.pending_application_exists(db, me['user_id']):
                raise MemberError('APPLICATION_PENDING', 409)
            validate_application(db, body)
            return {
                'application_id': add_application(db, me['user_id'], body),
                'state': 'pending',
            }

    @app.get('/api/members')
    def members(
        after: int = Query(default=0, ge=0, le=MAX_ID),
        q: str = Query(default='', max_length=64),
        role: Literal[
            '', 'customer', 'store_owner', 'system_admin', 'super_admin'
        ] = '',
        status: Literal[
            '', 'pending', 'approved', 'rejected', 'suspended'
        ] = '',
        authorization: str | None = Header(default=None),
    ):
        # 권한 범위 내 회원 목록을 필터링하여 반환한다.
        with connect(path) as db:
            me = actor(db, authorization)
            if me['role'] not in (
                'store_owner',
                'system_admin',
                'super_admin',
            ):
                raise MemberError('MEMBER_FORBIDDEN')
            ids = repo.member_ids(db, me, after, q, role, status)
            result = []
            for uid, name in ids[:50]:
                target = account(db, uid)
                requests = request_rows(db, uid)
                pending = next(
                    (r for r in requests if r['state'] == 'pending'), None
                )
                decision = False
                if pending:
                    decision = can_decide(
                        me,
                        (
                            pending['id'],
                            uid,
                            pending['requested_role'],
                            pending['store_id'],
                            '',
                            '',
                            'pending',
                        ),
                    )
                access = repo.ai_access_row(db, uid)
                result.append({
                    **target,
                    'name': name,
                    'requests': requests,
                    'can_manage': can_manage(me, target),
                    'can_decide': decision,
                    'live_allowed': access == (1,),
                })
            return {
                'members': result,
                'next_after': ids[49][0] if len(ids) > 50 else None,
            }

    @app.post('/api/member-requests/{rid}/decision')
    def decide(
        body: Decision,
        request: Request,
        rid: int = ApiPath(gt=0, le=MAX_ID),
        authorization: str | None = Header(default=None),
    ):
        # 승인 권한과 신청 상태를 검사하여 신청을 처리한다.
        with connect(path) as db:
            db.execute('BEGIN IMMEDIATE')
            me = actor(db, authorization)
            row = repo.application_row(db, rid)
            if not row:
                raise MemberError('APPLICATION_NOT_FOUND', 404)
            application = MembershipApplicationRow(*row)
            if not can_decide(me, application):
                raise MemberError('MEMBER_FORBIDDEN')
            desired = 'approved' if body.action == 'approve' else 'rejected'
            if application.state != 'pending':
                if application.state == desired:
                    return {'state': desired, 'replayed': True}
                raise MemberError('MEMBER_CONFLICT', 409)
            before = account(db, application.user_id)
            if before['status'] == 'suspended':
                raise MemberError('ACCOUNT_NOT_APPROVED')
            if desired == 'rejected':
                if not body.reason.strip():
                    raise MemberError('DECISION_REASON_REQUIRED', 422)
                if before['status'] == 'pending':
                    repo.reject_pending_member(db, application.user_id)
            else:
                sid = application.store_id
                if application.requested_role == 'store_owner':
                    sid = repo.insert_store(
                        db,
                        application.user_id,
                        application.store_name,
                        application.description,
                    )
                if application.requested_role == 'customer':
                    validate_application(
                        db, RoleApplication(role='customer', store_id=sid)
                    )
                repo.approve_member(
                    db, application.user_id, application.requested_role, sid
                )
            repo.decide_application(
                db, rid, desired, now(), me['user_id'], body.reason.strip()
            )
            audit(
                db,
                me['user_id'],
                application.user_id,
                desired,
                before,
                account(db, application.user_id),
                body.reason.strip(),
                request.state.request_id,
            )
            return {'state': desired, 'replayed': False}

    @app.patch('/api/members/{uid}')
    def edit(
        body: MemberEdit,
        request: Request,
        uid: int = ApiPath(gt=0, le=MAX_ID),
        authorization: str | None = Header(default=None),
    ):
        # 관리 권한과 버전을 검사하여 회원 정보를 수정한다.
        with connect(path) as db:
            db.execute('BEGIN IMMEDIATE')
            me = actor(db, authorization)
            target = account(db, uid)
            if not can_manage(me, target):
                raise MemberError('MEMBER_FORBIDDEN')
            if (
                target['status'] not in ('approved', 'suspended')
                or target['revision'] != body.revision
            ):
                raise MemberError('MEMBER_CONFLICT', 409)
            if not body.display_name.strip() or not body.reason.strip():
                raise MemberError('INVALID_INPUT', 422)
            repo.update_member(db, uid, body.display_name.strip(), body.status)
            audit(
                db,
                me['user_id'],
                uid,
                'edit',
                target,
                account(db, uid),
                body.reason.strip(),
                request.state.request_id,
            )
            return account(db, uid)

    @app.get('/api/members/{uid}/audit')
    def history(
        uid: int = ApiPath(gt=0, le=MAX_ID),
        authorization: str | None = Header(default=None),
    ):
        # 관리 권한 범위에서 회원 변경 감사 내역을 조회한다.
        with connect(path) as db:
            me = actor(db, authorization)
            target = account(db, uid)
            if me['user_id'] != uid and not can_manage(me, target):
                raise MemberError('MEMBER_FORBIDDEN')
            rows = repo.member_audit(db, uid)
            return {
                'events': [
                    dict(
                        zip(
                            (
                                'actor_id',
                                'action',
                                'previous',
                                'current',
                                'reason',
                                'request_id',
                                'created_at',
                            ),
                            r,
                        )
                    )
                    for r in rows
                ]
            }

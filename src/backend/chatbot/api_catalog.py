"""실제 OpenAPI 명세 기반 관리자 전용 읽기 목록을 구성한다."""

from copy import deepcopy
from datetime import datetime, timedelta, timezone
from fastapi import Header, Request
from .auth import Auth
from .store import connect, is_admin

ROLES = ['customer', 'store_owner', 'system_admin', 'super_admin']
ADMINS = ['system_admin', 'super_admin']
CATEGORIES = {
    'auth': '가입·로그인',
    'members': '회원·가입 승인',
    'stores': '매장·메뉴·자주 묻는 질문·통계',
    'chat': '상담',
    'requests': '예약·주문',
    'system': '시스템·AI 관리',
    'other': '기타·설명 보완',
}
# Human descriptions only. Route signatures and input schemas come from
# OpenAPI.
DOCS = {
    ('POST', '/api/auth/register'): {
        'category': 'auth',
        'title': '회원가입 신청',
    },
    ('POST', '/api/auth/login'): {'category': 'auth', 'title': '로그인'},
    ('POST', '/api/auth/logout'): {'category': 'auth', 'title': '로그아웃'},
    ('GET', '/api/auth/session'): {
        'category': 'auth',
        'title': '로그인 유지 상태 확인',
    },
    ('POST', '/api/auth/session'): {
        'category': 'auth',
        'title': '사용자 활동으로 로그인 유지 갱신',
    },
    ('GET', '/api/auth/registration-options'): {
        'category': 'auth',
        'title': '가입 가능한 매장·가입 설정',
    },
    ('GET', '/api/me'): {
        'category': 'members',
        'title': '내 계정과 역할 확인',
    },
    ('GET', '/api/me/membership'): {
        'category': 'members',
        'title': '내 가입 상태·신청 내역',
    },
    ('PUT', '/api/me/member-profile'): {
        'category': 'members',
        'title': '내 표시 이름 수정',
    },
    ('POST', '/api/me/role-request'): {
        'category': 'members',
        'title': '유형·가입 매장 변경 신청',
    },
    ('GET', '/api/members'): {
        'category': 'members',
        'title': '관리 범위 내 회원 검색·조회',
    },
    ('POST', '/api/member-requests/{rid}/decision'): {
        'category': 'members',
        'title': '가입·변경 신청 승인·반려',
    },
    ('PATCH', '/api/members/{uid}'): {
        'category': 'members',
        'title': '회원 정보·이용 상태 수정',
    },
    ('GET', '/api/members/{uid}/audit'): {
        'category': 'members',
        'title': '회원 변경 이력',
    },
    ('GET', '/api/admin/stores'): {
        'category': 'stores',
        'title': '관리자 매장 목록',
    },
    ('POST', '/api/admin/stores'): {
        'category': 'stores',
        'title': '매장 등록·승인된 점주 배정',
    },
    ('GET', '/api/owner/store'): {
        'category': 'stores',
        'title': '내 매장 정보',
    },
    ('PUT', '/api/owner/store'): {
        'category': 'stores',
        'title': '내 매장 정보 수정',
    },
    ('GET', '/api/stores'): {
        'category': 'stores',
        'title': '이용 가능한 매장 목록',
    },
    ('GET', '/api/stores/{sid}/catalog'): {
        'category': 'stores',
        'title': '매장 메뉴·자주 묻는 질문·안내',
    },
    ('GET', '/api/owner/catalog'): {
        'category': 'stores',
        'title': '내 매장 운영 설정',
    },
    ('PUT', '/api/owner/catalog'): {
        'category': 'stores',
        'title': '내 매장 메뉴·안내·응답 설정 수정',
    },
    ('GET', '/api/owner/activity'): {
        'category': 'stores',
        'title': '내 매장 공유 상담·업무 통계',
    },
    ('GET', '/api/me/chats'): {'category': 'chat', 'title': '내 상담 기록'},
    ('POST', '/api/chat'): {'category': 'chat', 'title': '질문·응답 저장'},
    ('POST', '/api/stores/{sid}/requests'): {
        'category': 'requests',
        'title': '예약·주문 접수',
    },
    ('GET', '/api/me/store-requests'): {
        'category': 'requests',
        'title': '내 예약·주문 내역',
    },
    ('POST', '/api/me/store-requests/{rid}/cancel'): {
        'category': 'requests',
        'title': '내 접수 취소',
    },
    ('GET', '/api/owner/requests'): {
        'category': 'requests',
        'title': '내 매장 접수 목록',
    },
    ('PUT', '/api/owner/requests/{rid}'): {
        'category': 'requests',
        'title': '내 매장 접수 처리 상태 변경',
    },
    ('POST', '/api/admin/claim'): {
        'category': 'system',
        'title': '이전 초기 관리자 등록',
    },
    ('GET', '/api/admin/users'): {
        'category': 'system',
        'title': '실제 AI 사용 승인 대상 목록',
    },
    ('POST', '/api/admin/users/{target}/approval'): {
        'category': 'system',
        'title': '실제 AI 사용 승인·해제',
    },
    ('POST', '/api/admin/limit'): {
        'category': 'system',
        'title': '실제 AI 호출 한도 설정',
    },
    ('GET', '/api/admin/overview'): {
        'category': 'system',
        'title': '전체 운영 현황 조회',
    },
    ('GET', '/api/admin/api-catalog'): {
        'category': 'system',
        'title': 'API 목록·명세 조회',
    },
}

PUBLIC = {
    '/api/auth/register',
    '/api/auth/login',
    '/api/auth/registration-options',
}
MEMBERSHIP = {
    '/api/me/membership',
    '/api/me/member-profile',
    '/api/me/role-request',
    '/api/members',
    '/api/member-requests/{rid}/decision',
    '/api/members/{uid}',
    '/api/members/{uid}/audit',
}
PENDING_ALLOWED = {
    '/api/auth/logout',
    '/api/auth/session',
    '/api/me',
    '/api/me/membership',
    '/api/me/member-profile',
}
SCOPES = {
    '/api/auth/register': (
        '가입 비밀번호는 12~128자입니다. 자료형 명세 외에도 업무 검증이'
        ' 적용됩니다. 고객은 매장, 점주는 매장 이름, 시스템 관리자는 사유가'
        ' 필요합니다. 최고관리자는 공개 가입할 수 없습니다.'
    ),
    '/api/auth/login': (
        '본인 아이디와 비밀번호를 확인합니다. 미승인·정지 회원도 자신의 가입'
        ' 상태 확인을 위해 로그인할 수 있습니다.'
    ),
    '/api/auth/logout': '현재 로그인 세션 하나만 종료합니다. 가입 승인 전에도 가능합니다.',
    '/api/auth/session': (
        '로그인 유지 상태를 확인합니다. 브라우저는 HttpOnly 보안 쿠키를'
        ' 사용하고, 갱신 요청은 같은 출처·위조 요청 방어 값과 실제 사용자 활동'
        ' 표시가 필요합니다. 미사용 30분·최대 8시간이며 자동 조회는 시간을'
        ' 연장하지 않습니다. 기존 Bearer 인증은 기존 만료 정책을 유지합니다.'
    ),
    '/api/auth/registration-options': '회원 승인 정책과 승인된 점주의 가입 가능 매장을 조회합니다.',
    '/api/me': (
        '본인 정보만 조회합니다. 가입 대기·반려·정지 상태에서도 확인할 수 있습니다.'
    ),
    '/api/me/membership': (
        '본인의 가입 상태·역할·신청 내역입니다. 승인 전에도 조회할 수 있습니다.'
    ),
    '/api/me/member-profile': (
        '본인 표시 이름만 수정합니다. 승인 전에도 가능하며 로그인'
        ' 아이디·역할은 바뀌지 않습니다.'
    ),
    '/api/me/role-request': (
        '승인 완료 회원이 신청하며 상위 승인 전까지 기존 역할을 유지합니다.'
        ' 최고관리자는 신청할 수 없고, 매장을 소유한 점주는 소유권 정리가 먼저'
        ' 필요합니다.'
    ),
    '/api/members': (
        '점주는 자기 매장 고객·신청, 시스템 관리자는 점주·유형 변경 신청,'
        ' 최고관리자는 전체 회원을 조회합니다.'
    ),
    '/api/member-requests/{rid}/decision': (
        '고객 신청은 해당 점주, 점주 신청은 시스템 관리자, 시스템 관리자'
        ' 신청은 최고관리자가 처리합니다. 자기 승인은 금지하며 반려 사유는'
        ' 필수입니다.'
    ),
    '/api/members/{uid}': (
        '관리 범위 내 회원의 표시 이름·이용 정지·복구를 수정합니다. 사유와'
        ' 최신 revision이 필요하며, 대기 회원의 가입 승인을 우회할 수'
        ' 없습니다.'
    ),
    '/api/members/{uid}/audit': (
        '승인 완료 회원이 본인 또는 관리할 수 있는 회원의 변경 이력을 조회합니다.'
    ),
    '/api/stores': (
        '새 고객은 승인된 매장만 조회합니다. 기존 고객과 운영 역할은 기존 매장'
        ' 조회 범위를 유지합니다.'
    ),
    '/api/stores/{sid}/catalog': (
        '로그인 회원이 매장의 공개 메뉴·안내를 조회합니다. 상담·예약·주문'
        ' 권한을 추가하지 않습니다.'
    ),
    '/api/admin/stores': (
        '관리자가 전체 매장을 조회하거나, 매장이 없는 승인된 점주에게 매장을'
        ' 배정합니다. 현재 정책의 점주 가입 승인 과정에서도 매장이 생성됩니다.'
    ),
    '/api/owner/catalog': (
        '본인 매장 설정만 조회·교체합니다. 수정할 때 최신 revision으로 충돌을'
        ' 방지합니다.'
    ),
    '/api/owner/activity': (
        '본인 매장의 공유 상담·접수를 한국 시간으로 집계합니다. 고객 개인'
        ' 대화·다른 매장 자료는 제외합니다.'
    ),
    '/api/me/chats': '본인 기록만 조회하며 store_id를 지정하면 승인 매장 범위를 확인합니다.',
    '/api/chat': (
        '질문에 응답하고 저장합니다. 매장 상담은 승인 매장과 공유 동의가'
        ' 필요합니다. 모의 모드에서는 유료 AI를 호출하지 않습니다.'
    ),
    '/api/stores/{sid}/requests': (
        '고객은 승인 매장에 접수합니다. 예약은 미래 90일 이내, 주문은 판매'
        ' 가능 메뉴와 현재 가격을 확인합니다. 외부 결제는 없습니다.'
    ),
    '/api/me/store-requests': '본인의 지정 매장 예약·주문을 조회합니다.',
    '/api/me/store-requests/{rid}/cancel': (
        '본인의 대기 중인 접수를 취소합니다. 이미 취소된 접수는 같은 결과를'
        ' 반환합니다.'
    ),
    '/api/admin/claim': (
        '이전 정책의 설정 코드를 가진 로그인 회원이 최초 1회 등록하는'
        ' 방식입니다. 현재 회원 승인 정책에서는 차단됩니다. 최고관리자는'
        ' 보호된 서버 명령으로 등록합니다.'
    ),
    '/api/admin/users': (
        '실제 AI 사용 승인 대상과 호출 한도를 조회합니다. 회원 가입 승인'
        ' 목록과 별도입니다.'
    ),
    '/api/admin/users/{target}/approval': (
        '실제 AI 사용 허용 여부만 변경합니다. 회원 가입 승인·역할·AI_MODE는'
        ' 변경하지 않습니다.'
    ),
    '/api/admin/limit': (
        '서버 상한 이내에서 누적 호출 한도를 설정합니다. 모의 응답 모드는'
        ' 유지됩니다.'
    ),
    '/api/admin/overview': '전체 운영 집계·설정만 읽습니다. AI 연결 시험을 실행하지 않습니다.',
    '/api/admin/api-catalog': (
        '승인된 시스템 관리자·최고관리자가 명세만 읽습니다. 업무 API를'
        ' 실행하거나 실행 권한을 추가하지 않습니다.'
    ),
}

EXAMPLES = {
    '/api/auth/register': {
        'user_id': 1001,
        'membership_status': 'pending',
        'application_id': 501,
    },
    '/api/auth/login': {
        'access_token': '<로그인_토큰>',
        'token_type': 'bearer',
    },
    '/api/auth/logout': None,
    '/api/auth/session': {
        'authenticated': True,
        'token_type': 'cookie',
        'idle_seconds': 1800,
        'absolute_seconds': 28800,
        'csrf_token': '<위조_요청_방어값>',
    },
    '/api/auth/registration-options': {
        'enabled': True,
        'stores': [],
        'next_after': None,
    },
    '/api/me': {
        'user_id': 1001,
        'name': '예시_회원',
        'role': 'customer',
        'membership_status': 'approved',
    },
    '/api/me/membership': {
        'user_id': 1001,
        'role': 'customer',
        'status': 'pending',
        'requests': [],
    },
    '/api/me/member-profile': {'saved': True},
    '/api/me/role-request': {'application_id': 501, 'state': 'pending'},
    '/api/members': {'members': [], 'next_after': None},
    '/api/member-requests/{rid}/decision': {
        'state': 'approved',
        'replayed': False,
    },
    '/api/members/{uid}': {
        'user_id': 1001,
        'status': 'approved',
        'revision': 2,
    },
    '/api/members/{uid}/audit': {'events': []},
    '/api/me/chats': [],
    '/api/chat': {
        'answer': '[모의 AI] 합성 응답 예시입니다.',
        'chat_id': 1001,
        'request_id': '<요청_ID>',
    },
    '/api/stores': {'stores': [], 'next_after': None},
    '/api/admin/stores': {'stores': [], 'next_after': None},
    '/api/owner/store': {
        'store_id': 10,
        'name': '예시_매장',
        'description': '',
    },
    '/api/stores/{sid}/catalog': {'store_id': 10, 'menu': [], 'faq': []},
    '/api/owner/catalog': {
        'store_id': 10,
        'revision': 1,
        'menu': [],
        'faq': [],
    },
    '/api/owner/activity': {
        'store_id': 10,
        'timezone': 'Asia/Seoul',
        'saved_chats_today': 0,
        'recent': [],
    },
    '/api/stores/{sid}/requests': {
        'id': 501,
        'kind': 'reservation',
        'state': 'pending',
    },
    '/api/me/store-requests': {'requests': [], 'truncated': False},
    '/api/me/store-requests/{rid}/cancel': {'id': 501, 'state': 'cancelled'},
    '/api/owner/requests': {'requests': [], 'truncated': False},
    '/api/owner/requests/{rid}': {'id': 501, 'state': 'accepted'},
    '/api/admin/claim': {'is_admin': True},
    '/api/admin/users': {
        'users': [],
        'next_after': None,
        'mode': 'mock',
        'cap': 0,
        'used': 0,
    },
    '/api/admin/users/{target}/approval': {
        'user_id': 1001,
        'live_allowed': False,
    },
    '/api/admin/limit': {'cap': 0},
    '/api/admin/overview': {
        'system': {'ai_mode': 'mock'},
        'metrics': {'users': 0},
    },
    '/api/admin/api-catalog': {'summary': {}, 'entries': []},
}

ERRORS = {
    'CSRF_FORBIDDEN': (
        403,
        '같은 사이트에서 로그인 상태와 요청 보안 확인 값을 다시 확인하세요.',
    ),
    'BROWSER_SESSION_REQUIRED': (
        403,
        '브라우저 로그인 세션에서만 갱신할 수 있습니다.',
    ),
    'AUTH_REQUIRED': (401, '로그인 정보를 확인하고 다시 로그인하세요.'),
    'ACCOUNT_NOT_APPROVED': (403, '가입 승인·이용 정지 상태를 확인하세요.'),
    'ADMIN_FORBIDDEN': (
        403,
        '승인된 시스템 관리자·최고관리자 권한을 확인하세요.',
    ),
    'OWNER_FORBIDDEN': (403, '본인 점주 권한과 매장 배정을 확인하세요.'),
    'MEMBER_FORBIDDEN': (
        403,
        '자기 승인 여부·상위 승인 관계·관리 범위를 확인하세요.',
    ),
    'STORE_MEMBERSHIP_REQUIRED': (403, '승인받은 매장을 이용하세요.'),
    'MEMBER_BOOTSTRAP_REQUIRED': (
        403,
        '현재 정책에서는 이전 초기 등록 API를 사용하지 않습니다.',
    ),
    'AI_LIVE_NOT_ALLOWED': (
        403,
        '가입 승인과 별도인 실제 AI 사용 승인을 확인하세요.',
    ),
    'AI_BUDGET_EXHAUSTED': (429, '실제 AI의 누적 호출 한도를 확인하세요.'),
    'INVALID_INPUT': (422, '필수값·자료형·길이·허용 범위를 확인하세요.'),
    'SIGNUP_STORE_REQUIRED': (422, '가입할 매장을 선택하세요.'),
    'SIGNUP_STORE_NAME_REQUIRED': (422, '점주 신청의 매장 이름을 입력하세요.'),
    'SIGNUP_REASON_REQUIRED': (422, '시스템 관리자 신청 사유를 입력하세요.'),
    'DECISION_REASON_REQUIRED': (422, '반려 사유를 입력하세요.'),
    'STORE_SHARE_REQUIRED': (422, '매장 상담 공유 동의를 확인하세요.'),
    'ADMIN_CAP_EXCEEDED': (422, '서버가 허용한 호출 상한 이내로 입력하세요.'),
    'RESERVATION_TIME_INVALID': (
        422,
        '미래 90일 이내의 예약 시각을 입력하세요.',
    ),
    'MENU_UNAVAILABLE': (422, '현재 판매 가능한 메뉴를 선택하세요.'),
    'AI_INPUT_LIMIT': (422, '질문과 문맥의 길이를 줄이세요.'),
    'AI_RATE_LIMIT': (429, '표시된 대기 안내를 확인하세요.'),
    'AI_TIMEOUT': (504, '잠시 후 동일 요청 번호로 다시 시도하세요.'),
    'AI_UNAVAILABLE': (502, 'AI 연결 상태를 확인하세요.'),
    'DB_UNAVAILABLE': (503, '잠시 후 다시 조회하세요.'),
}
for code in (
    'USER_NOT_FOUND',
    'STORE_NOT_FOUND',
    'MEMBER_NOT_FOUND',
    'APPLICATION_NOT_FOUND',
    'REQUEST_NOT_FOUND',
    'MEMBERSHIP_DISABLED',
):
    ERRORS[code] = (404, '대상 번호·조회 범위·현재 정책을 확인하세요.')
for code in (
    'REGISTRATION_CONFLICT',
    'ROLE_CHANGE_INVALID',
    'APPLICATION_PENDING',
    'STORE_REASSIGN_REQUIRED',
    'MEMBER_CONFLICT',
    'STORE_OWNER_ROLE_CONFLICT',
    'STORE_OWNER_ALREADY_ASSIGNED',
    'MEMBER_APPROVAL_REQUIRED',
    'CATALOG_CONFLICT',
    'CHAT_IN_PROGRESS',
    'SUBMISSION_CONFLICT',
    'REQUEST_CONFLICT',
    'PRICE_CHANGED',
    'REQUEST_STATE_CONFLICT',
    'ADMIN_ALREADY_CLAIMED',
):
    ERRORS[code] = (
        409,
        '최신 상태·아이디 중복·수정 버전과 처리 조건을 확인하세요.',
    )
SPECIFIC_ERRORS = {
    '/api/auth/register': [
        'REGISTRATION_CONFLICT',
        'SIGNUP_STORE_REQUIRED',
        'SIGNUP_STORE_NAME_REQUIRED',
        'SIGNUP_REASON_REQUIRED',
    ],
    '/api/auth/login': ['AUTH_REQUIRED'],
    '/api/me/role-request': [
        'ROLE_CHANGE_INVALID',
        'APPLICATION_PENDING',
        'STORE_REASSIGN_REQUIRED',
        'SIGNUP_STORE_REQUIRED',
        'SIGNUP_STORE_NAME_REQUIRED',
        'SIGNUP_REASON_REQUIRED',
    ],
    '/api/members': ['MEMBER_FORBIDDEN'],
    '/api/member-requests/{rid}/decision': [
        'MEMBER_FORBIDDEN',
        'APPLICATION_NOT_FOUND',
        'MEMBER_CONFLICT',
        'DECISION_REASON_REQUIRED',
    ],
    '/api/members/{uid}': [
        'MEMBER_FORBIDDEN',
        'MEMBER_NOT_FOUND',
        'MEMBER_CONFLICT',
    ],
    '/api/members/{uid}/audit': ['MEMBER_FORBIDDEN', 'MEMBER_NOT_FOUND'],
    '/api/admin/stores': ['ADMIN_FORBIDDEN'],
    '/api/stores/{sid}/catalog': ['STORE_NOT_FOUND'],
    '/api/me/chats': ['STORE_NOT_FOUND', 'STORE_MEMBERSHIP_REQUIRED'],
    '/api/chat': [
        'STORE_NOT_FOUND',
        'STORE_SHARE_REQUIRED',
        'STORE_MEMBERSHIP_REQUIRED',
        'CHAT_IN_PROGRESS',
        'SUBMISSION_CONFLICT',
        'AI_INPUT_LIMIT',
        'AI_TIMEOUT',
        'AI_RATE_LIMIT',
        'AI_UNAVAILABLE',
        'AI_LIVE_NOT_ALLOWED',
        'AI_BUDGET_EXHAUSTED',
    ],
    '/api/stores/{sid}/requests': [
        'STORE_NOT_FOUND',
        'STORE_MEMBERSHIP_REQUIRED',
        'REQUEST_CONFLICT',
        'RESERVATION_TIME_INVALID',
        'MENU_UNAVAILABLE',
        'PRICE_CHANGED',
    ],
    '/api/me/store-requests/{rid}/cancel': [
        'REQUEST_NOT_FOUND',
        'REQUEST_STATE_CONFLICT',
    ],
    '/api/admin/claim': [
        'ADMIN_FORBIDDEN',
        'ADMIN_ALREADY_CLAIMED',
        'MEMBER_BOOTSTRAP_REQUIRED',
    ],
    '/api/admin/users/{target}/approval': [
        'ADMIN_FORBIDDEN',
        'USER_NOT_FOUND',
    ],
    '/api/admin/limit': ['ADMIN_FORBIDDEN', 'ADMIN_CAP_EXCEEDED'],
}


def access(path):
    """경로별 문서상 접근 가능 역할을 반환한다."""
    if path in PUBLIC:
        return ['public']
    if path == '/api/admin/claim':
        return ROLES
    if path.startswith('/api/admin/'):
        return ADMINS
    if path.startswith('/api/owner/'):
        return ['store_owner']
    if path == '/api/me/role-request':
        return ROLES[:3]
    if path in {
        '/api/members',
        '/api/members/{uid}',
        '/api/member-requests/{rid}/decision',
    }:
        return ['store_owner', *ADMINS]
    return ROLES


def expand(schema, definitions, depth=0):
    """스키마 참조를 최대 깊이 이내에서 펼친다."""
    if depth > 24:
        return {'description': '중첩 자료형은 원본 명세를 확인하세요.'}
    if isinstance(schema, list):
        return [expand(v, definitions, depth + 1) for v in schema]
    if not isinstance(schema, dict):
        return schema
    if '$ref' in schema:
        target = definitions.get(schema['$ref'].rsplit('/', 1)[-1], {})
        return expand(
            {**target, **{k: v for k, v in schema.items() if k != '$ref'}},
            definitions,
            depth + 1,
        )
    return {k: expand(v, definitions, depth + 1) for k, v in schema.items()}


def sample(schema, name=''):
    """운영정보가 아닌 명세 기반 합성 입력 예시를 생성한다."""
    if 'default' in schema and schema['default'] is not None:
        return deepcopy(schema['default'])
    for union in ('anyOf', 'oneOf'):
        if union in schema:
            return sample(
                next(
                    (s for s in schema[union] if s.get('type') != 'null'), {}
                ),
                name,
            )
    if 'enum' in schema:
        return schema['enum'][0]
    if 'const' in schema:
        return schema['const']
    kind = schema.get('type')
    if kind == 'object':
        return {
            k: sample(v, k)
            for k, v in schema.get('properties', {}).items()
            if k in schema.get('required', [])
        }
    if kind == 'array':
        return []
    if kind in ('integer', 'number'):
        return max(
            schema.get('minimum', 1), schema.get('exclusiveMinimum', 0) + 1
        )
    if kind == 'boolean':
        return False
    if schema.get('format') == 'uuid':
        return '00000000-0000-4000-8000-000000000001'
    if schema.get('format') == 'date-time':
        return (datetime.now(timezone.utc) + timedelta(days=1)).isoformat(
            timespec='seconds'
        )
    return {
        'name': '예시_회원',
        'password': '<12자_이상_비밀번호>',
        'display_name': '예시_표시_이름',
        'question': '[문서 예시] 영업시간을 알려 주세요.',
        'reason': '[문서 예시] 신청·처리 사유',
        'setup_token': '<이전_설정_코드>',
        'menu_id': 'example_menu',
    }.get(name, '합성 예시')


def build_catalog(app, settings):
    """실제 OpenAPI 명세에서 관리자용 API 목록을 구성한다."""
    schema = app.openapi()
    definitions = schema.get('components', {}).get('schemas', {})
    entries = []
    for path, operations in schema['paths'].items():
        if not path.startswith('/api/'):
            continue
        for method, operation in operations.items():
            if method not in {
                'get',
                'post',
                'put',
                'patch',
                'delete',
                'head',
                'options',
            }:
                continue
            key = (method.upper(), path)
            known = key in DOCS
            meta = DOCS.get(
                key,
                {'category': 'other', 'title': operation.get('summary', path)},
            )
            roles = access(path) if known else []
            scope = SCOPES.get(
                path,
                (
                    '본인 매장만 조회·관리합니다.'
                    if path.startswith('/api/owner/')
                    else '로그인·승인 상태와 서버의 개별 권한 검사를 적용합니다.'
                ),
            )
            if not known:
                scope = (
                    '권한 조건의 설명을 보완해야 합니다. 서버의 실제 접근 검사가 적용됩니다.'
                )
            body = operation.get('requestBody', {})
            request_schema = expand(
                body.get('content', {})
                .get('application/json', {})
                .get('schema', {}),
                definitions,
            )
            example = sample(request_schema) if request_schema else None
            if key == ('POST', '/api/auth/register'):
                example.update(role='customer', store_id=10)
            if key == ('POST', '/api/me/role-request'):
                example.update(
                    role='customer',
                    store_id=10,
                    reason='[문서 예시] 가입 매장 변경',
                )
            if key == ('PUT', '/api/owner/catalog'):
                example.update(
                    menu=[{
                        'id': 'example_menu',
                        'name': '예시 음료',
                        'price': 1000,
                        'available': True,
                    }],
                    faq=[{'question': '예시 질문', 'answer': '예시 답변'}],
                )
            status = 'documented' if known else 'incomplete'
            note = (
                '명세에 등록된 기능입니다. 실행 성공 상태를 뜻하지 않습니다.'
            )
            if (path in MEMBERSHIP and not app.state.membership_enabled) or (
                path == '/api/admin/claim'
                and (
                    app.state.membership_enabled
                    or not settings.admin_setup_token
                )
            ):
                status, note = (
                    'unused',
                    '현재 서버의 회원·초기 등록 정책에서 사용하지 않는 기능입니다.',
                )
            parameters = [
                dict(
                    name=p['name'],
                    location=p['in'],
                    required=p.get('required', False),
                    description=p.get('description', ''),
                    schema=expand(p.get('schema', {}), definitions),
                )
                for p in operation.get('parameters', [])
                if p.get('in') != 'header'
            ]
            codes = list(SPECIFIC_ERRORS.get(path, []))
            if 'public' not in roles:
                codes += ['AUTH_REQUIRED']
                if path not in PENDING_ALLOWED:
                    codes += ['ACCOUNT_NOT_APPROVED']
            if body or parameters:
                codes += ['INVALID_INPUT']
            if path.startswith('/api/owner/'):
                codes += ['OWNER_FORBIDDEN']
            if path.startswith('/api/admin/'):
                codes += ['ADMIN_FORBIDDEN']
            if path in MEMBERSHIP:
                codes += ['MEMBERSHIP_DISABLED']
            if key == ('POST', '/api/admin/stores'):
                codes += [
                    'USER_NOT_FOUND',
                    'STORE_OWNER_ROLE_CONFLICT',
                    'STORE_OWNER_ALREADY_ASSIGNED',
                    'MEMBER_APPROVAL_REQUIRED',
                ]
            if key == ('PUT', '/api/owner/catalog'):
                codes += ['CATALOG_CONFLICT']
            if key == ('PUT', '/api/owner/requests/{rid}'):
                codes += ['REQUEST_NOT_FOUND', 'REQUEST_STATE_CONFLICT']
            codes += ['DB_UNAVAILABLE']
            if path == '/api/auth/session' or key == (
                'POST',
                '/api/auth/login',
            ):
                codes += ['CSRF_FORBIDDEN']
            if key == ('POST', '/api/auth/session'):
                codes += ['BROWSER_SESSION_REQUIRED']
            if path == '/api/admin/claim' and app.state.membership_enabled:
                codes = ['MEMBER_BOOTSTRAP_REQUIRED']
            if not known:
                codes = ['INVALID_INPUT'] if body or parameters else []
            success = next(
                (
                    c
                    for c in operation.get('responses', {})
                    if c.startswith('2')
                ),
                '200',
            )
            response_schema = (
                operation.get('responses', {})
                .get(success, {})
                .get('content', {})
                .get('application/json', {})
                .get('schema', {})
            )
            response = deepcopy(EXAMPLES.get(path))
            if key == ('POST', '/api/admin/stores'):
                response = {
                    'store_id': 10,
                    'owner_user_id': 1001,
                    'name': '예시_매장',
                    'description': '',
                }
            entries.append({
                'id': key[0] + ' ' + path,
                'method': key[0],
                'path': path,
                'title': meta['title'],
                'category': meta['category'],
                'description': (
                    meta['title'] + ' 기능의 입력·응답 조건을 안내합니다.'
                ),
                'roles': roles,
                'scope': scope,
                'authentication': (
                    ('public' if 'public' in roles else 'session')
                    if known
                    else 'unknown'
                ),
                'status': status,
                'status_note': note,
                'metadata_complete': known,
                'request': {
                    'parameters': parameters,
                    'body_required': body.get('required', False),
                    'schema': request_schema,
                    'example': example,
                },
                'response': {
                    'status': int(success),
                    'schema': expand(response_schema, definitions),
                    'example': response,
                    'note': (
                        '합성 자료로 만든 일부 응답 항목 예시입니다. 실제 운영'
                        ' 자료 조회 결과가 아닙니다.'
                    ),
                },
                'errors': [
                    {
                        'status': ERRORS[c][0],
                        'code': c,
                        'help': ERRORS[c][1],
                    }
                    for c in dict.fromkeys(codes)
                ],
            })
    categories = [
        {
            'id': key,
            'title': title,
            'count': sum(e['category'] == key for e in entries),
        }
        for key, title in CATEGORIES.items()
        if any(e['category'] == key for e in entries)
    ]
    entries.sort(
        key=lambda e: (
            list(CATEGORIES).index(e['category']),
            e['path'],
            e['method'],
        )
    )
    summary = {
        'operations': len(entries),
        'paths': len({e['path'] for e in entries}),
        'categories': len(categories),
    }
    for entry in entries:
        if entry['path'] == '/api/admin/api-catalog':
            entry['response']['example'] = {
                'summary': deepcopy(summary),
                'entries': [],
            }
    return {
        'version': schema['info']['version'],
        'revision': '2026-12-13.2',
        'ai_mode': settings.mode,
        'summary': summary,
        'categories': categories,
        'entries': entries,
        'openapi_path': app.openapi_url,
        'health_paths': ['/healthz', '/readyz'],
    }


def register_api_catalog(app, path, settings, session_token, error):
    """관리자 전용 API 명세 조회 경로를 등록한다."""

    @app.get('/api/admin/api-catalog', summary='API 목록·명세 조회')
    def catalog(
        request: Request, authorization: str | None = Header(default=None)
    ):
        # 관리자 인증 후 현재 API 명세를 반환한다.
        with connect(path) as db:
            uid = Auth(db).require_user(session_token(authorization))
            if not settings.admin_managed or not is_admin(db, uid):
                return error(request, 'ADMIN_FORBIDDEN', 403)
        return build_catalog(app, settings)

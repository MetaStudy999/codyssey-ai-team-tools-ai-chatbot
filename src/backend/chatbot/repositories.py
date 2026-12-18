"""SQL access for routes using a caller-owned connection and transaction.

No HTTP, role decisions, implicit commits, schema migration, or provider calls.
All values remain bound parameters. Access checks stay in the route/service.
"""


def check_readiness(db):
    """사용자 테이블을 읽어 DB 연결 상태를 확인한다."""
    return db.execute("SELECT id FROM users LIMIT 1").fetchone()


def session_expiry(db, token_hash):
    """토큰 해시에 해당하는 세션 만료 시각을 조회한다."""
    return db.execute(
        "SELECT expires_at FROM sessions WHERE token_hash=?", (token_hash,)
    ).fetchone()[0]


def user_name(db, uid):
    """사용자 식별자로 로그인 이름을 조회한다."""
    return db.execute("SELECT name FROM users WHERE id=?", (uid,)).fetchone()[
        0
    ]


def user_exists(db, uid):
    """지정 사용자 존재 여부를 반환한다."""
    return (
        db.execute("SELECT 1 FROM users WHERE id=?", (uid,)).fetchone()
        is not None
    )


def admin_claimed(db):
    """최초 관리자 등록 여부를 반환한다."""
    return db.execute("SELECT 1 FROM admin_owner").fetchone() is not None


def claim_admin(db, uid):
    """최초 관리자 레코드를 생성한다."""
    db.execute("INSERT INTO admin_owner VALUES (1,?)", (uid,))


def admin_users(db, uid, after):
    """사용자와 AI 허용 여부 및 역할을 페이지 단위로 조회한다."""
    return db.execute(
        "SELECT u.id,u.name,COALESCE(a.allowed,0),CASE WHEN u.id=? THEN"
        " 'system_admin' WHEN s.id IS NOT NULL THEN 'store_owner' ELSE"
        " 'customer' END FROM users u LEFT JOIN ai_access a ON a.user_id=u.id"
        " LEFT JOIN stores s ON s.owner_user_id=u.id WHERE u.id>? ORDER BY"
        " u.id LIMIT 101",
        (uid, after),
    ).fetchall()


def live_attempt_count(db):
    """누적 실제 AI 호출 예약 수를 반환한다."""
    return db.execute(
        "SELECT COUNT(*) FROM live_call_reservations"
    ).fetchone()[0]


def set_ai_access(db, uid, allowed):
    """지정 사용자의 AI 허용 여부를 저장한다."""
    db.execute(
        "INSERT INTO ai_access VALUES (?,?) ON CONFLICT(user_id) DO UPDATE SET"
        " allowed=excluded.allowed",
        (uid, int(allowed)),
    )


def set_ai_cap(db, cap):
    """관리자 AI 호출 상한을 저장한다."""
    db.execute(
        "INSERT INTO ai_admin_limit VALUES (1,?) ON CONFLICT(singleton) DO"
        " UPDATE SET cap=excluded.cap",
        (cap,),
    )


def overview_counts(db, days):
    """한국 시간 기준 일별 상담과 서비스 사용량 집계를 반환한다."""
    counts = dict(
        db.execute(
            "SELECT date(created_at, '+9 hours'), COUNT(*) FROM chats "
            "WHERE date(created_at, '+9 hours') BETWEEN ? AND ? "
            "GROUP BY date(created_at, '+9 hours')",
            (days[0], days[-1]),
        ).fetchall()
    )
    received = dict(
        db.execute(
            "SELECT kind,COUNT(*) FROM store_requests WHERE"
            " date(created_at,'+9 hours')=? GROUP BY kind",
            (days[-1],),
        ).fetchall()
    )
    users = db.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    stores = db.execute("SELECT COUNT(*) FROM stores").fetchone()[0]
    attempts = live_attempt_count(db)
    approved = db.execute(
        "SELECT COUNT(*) FROM ai_access WHERE allowed=1"
    ).fetchone()[0]
    return counts, received, users, stores, attempts, approved


REQUEST_COLUMNS = "id,store_id,kind,state,snapshot,created_at,updated_at"


def catalog_row(db, sid):
    """매장 카탈로그 버전과 JSON 내용을 조회한다."""
    return db.execute(
        "SELECT revision,content FROM store_catalogs WHERE store_id=?", (sid,)
    ).fetchone()


def store_exists(db, sid):
    """해당 매장 식별자의 존재 여부를 반환한다."""
    return (
        db.execute("SELECT 1 FROM stores WHERE id=?", (sid,)).fetchone()
        is not None
    )


def store_public_row(db, sid):
    """매장의 공개 이름과 소개를 조회한다."""
    return db.execute(
        "SELECT name,description FROM stores WHERE id=?", (sid,)
    ).fetchone()


def save_catalog(db, sid, revision, content):
    """지정 매장의 카탈로그 버전과 내용을 저장한다."""
    db.execute(
        "INSERT INTO store_catalogs(store_id,revision,content) VALUES (?,?,?)"
        " ON CONFLICT(store_id) DO UPDATE SET"
        " revision=excluded.revision,content=excluded.content",
        (sid, revision, content),
    )


def request_by_key(db, uid, key):
    """사용자와 중복 방지 키에 해당하는 요청을 조회한다."""
    return db.execute(
        "SELECT "
        + REQUEST_COLUMNS
        + ",payload FROM store_requests WHERE user_id=? AND request_key=?",
        (uid, key),
    ).fetchone()


def insert_request(db, sid, uid, key, kind, payload, snapshot, stamp):
    """대기 상태 내부 업무 요청을 생성하고 식별자를 반환한다."""
    return db.execute(
        "INSERT INTO"
        " store_requests(store_id,user_id,request_key,kind,state,"
        "payload,snapshot,created_at,updated_at)"
        " VALUES (?,?,?,?,'pending',?,?,?,?)",
        (sid, uid, key, kind, payload, snapshot, stamp, stamp),
    ).lastrowid


def request_by_id(db, rid):
    """호출자가 해당 트랜잭션에서 생성하거나 인가한 요청만 조회한다."""
    return db.execute(
        "SELECT " + REQUEST_COLUMNS + " FROM store_requests WHERE id=?", (rid,)
    ).fetchone()


def customer_requests(db, uid, sid):
    """지정 사용자 및 매장의 최근 업무 요청을 조회한다."""
    return db.execute(
        "SELECT "
        + REQUEST_COLUMNS
        + " FROM store_requests WHERE user_id=? AND store_id=? ORDER BY id"
        " DESC LIMIT 101",
        (uid, sid),
    ).fetchall()


def customer_request(db, rid, uid):
    """지정 사용자의 단일 업무 요청을 조회한다."""
    return db.execute(
        "SELECT "
        + REQUEST_COLUMNS
        + " FROM store_requests WHERE id=? AND user_id=?",
        (rid, uid),
    ).fetchone()


def cancel_customer_request(db, rid, uid, stamp):
    """지정 사용자 요청의 상태를 취소로 변경한다."""
    db.execute(
        "UPDATE store_requests SET state='cancelled',updated_at=? WHERE id=?"
        " AND user_id=?",
        (stamp, rid, uid),
    )


def owner_requests(db, sid):
    """지정 매장의 최근 업무 요청을 조회한다."""
    return db.execute(
        "SELECT "
        + REQUEST_COLUMNS
        + " FROM store_requests WHERE store_id=? ORDER BY id DESC LIMIT 101",
        (sid,),
    ).fetchall()


def owner_request(db, rid, sid):
    """지정 매장에 속한 단일 업무 요청을 조회한다."""
    return db.execute(
        "SELECT "
        + REQUEST_COLUMNS
        + " FROM store_requests WHERE id=? AND store_id=?",
        (rid, sid),
    ).fetchone()


def transition_owner_request(db, rid, sid, state, stamp):
    """지정 매장 요청의 상태 및 변경 시각을 갱신한다."""
    db.execute(
        "UPDATE store_requests SET state=?,updated_at=? WHERE id=? AND"
        " store_id=?",
        (state, stamp, rid, sid),
    )


def owner_activity(db, sid, days):
    """한국 시간 기준 지정 매장의 상담·업무 활동을 집계한다."""
    counts = dict(
        db.execute(
            "SELECT date(c.created_at,'+9 hours'),COUNT(*) FROM"
            " store_chat_context sc JOIN chats c ON c.id=sc.chat_id WHERE"
            " sc.store_id=? AND date(c.created_at,'+9 hours') BETWEEN ? AND ?"
            " GROUP BY 1",
            (sid, days[0], days[-1]),
        ).fetchall()
    )
    requests = dict(
        db.execute(
            "SELECT kind,COUNT(*) FROM store_requests WHERE store_id=? AND"
            " date(created_at,'+9 hours')=? GROUP BY kind",
            (sid, days[-1]),
        ).fetchall()
    )
    recent = db.execute(
        "SELECT c.id,c.created_at,c.question,c.answer FROM store_chat_context"
        " sc JOIN chats c ON c.id=sc.chat_id WHERE sc.store_id=? ORDER BY c.id"
        " DESC LIMIT 100",
        (sid,),
    ).fetchall()
    return counts, requests, recent


def shop_for_owner(db, uid):
    """점주가 담당하는 매장의 식별자와 공개 정보를 조회한다."""
    return db.execute(
        "SELECT id,name,description FROM stores WHERE owner_user_id=?", (uid,)
    ).fetchone()


def admin_stores(db, after):
    """관리자용 매장 목록을 페이지 단위로 조회한다."""
    return db.execute(
        "SELECT id,name,description,owner_user_id FROM stores "
        "WHERE id>? ORDER BY id LIMIT 101",
        (after,),
    ).fetchall()


def member_role_status(db, uid):
    """지정 회원의 역할과 승인 상태를 조회한다."""
    return db.execute(
        'SELECT role,status FROM member_accounts WHERE user_id=?', (uid,)
    ).fetchone()


def insert_store(db, uid, name, description):
    """점주와 매장 정보를 저장하고 생성된 식별자를 반환한다."""
    return db.execute(
        "INSERT INTO stores(owner_user_id,name,description) VALUES (?,?,?)",
        (uid, name, description),
    ).lastrowid


def assign_member_store(db, uid, sid):
    """회원의 소속 매장과 변경 버전을 갱신한다."""
    db.execute(
        'UPDATE member_accounts SET store_id=?,revision=revision+1 WHERE'
        ' user_id=?',
        (sid, uid),
    )


def update_owner_store(db, sid, uid, name, description):
    """지정 점주와 매장이 일치하는 매장 정보만 수정한다."""
    db.execute(
        "UPDATE stores SET name=?,description=? WHERE id=? AND"
        " owner_user_id=?",
        (name, description, sid, uid),
    )


def member_store_scope(db, uid):
    """회원 역할, 소속 매장 및 기존 계정 여부를 조회한다."""
    return db.execute(
        'SELECT role,store_id,legacy FROM member_accounts WHERE user_id=?',
        (uid,),
    ).fetchone()


def public_store_for_member(db, after, sid):
    """지정 소속 매장의 공개 정보를 조회한다."""
    return db.execute(
        'SELECT id,name,description FROM stores WHERE id>? AND id=?',
        (after, sid),
    ).fetchall()


def public_stores(db, after):
    """공개 매장 목록을 식별자 순으로 조회한다."""
    return db.execute(
        "SELECT id,name,description FROM stores WHERE id>? ORDER BY id"
        " LIMIT 101",
        (after,),
    ).fetchall()


def registration_stores(db, after):
    """승인된 점주의 가입 가능 매장 목록을 조회한다."""
    return db.execute(
        "SELECT s.id,s.name FROM stores s JOIN member_accounts m ON"
        " m.user_id=s.owner_user_id WHERE s.id>? AND m.role='store_owner' AND"
        " m.status='approved' ORDER BY s.id LIMIT 101",
        (after,),
    ).fetchall()


def update_member_display_name(db, uid, display_name):
    """회원 표시 이름과 변경 버전을 갱신한다."""
    db.execute(
        'UPDATE member_accounts SET display_name=?,revision=revision+1 WHERE'
        ' user_id=?',
        (display_name, uid),
    )


def pending_application_exists(db, uid):
    """회원에게 처리 대기 신청이 있는지 조회한다."""
    return (
        db.execute(
            "SELECT 1 FROM member_requests WHERE user_id=? AND"
            " state='pending'",
            (uid,),
        ).fetchone()
        is not None
    )


def member_ids(db, me, after, q, role, status):
    """관리자 역할과 필터 조건에 맞는 회원 목록을 조회한다."""
    conditions, args = ['m.user_id>?'], [after]
    if me['role'] == 'store_owner':
        conditions += [
            "((m.role='customer' AND m.store_id=?) OR EXISTS(SELECT 1 FROM"
            " member_requests r WHERE r.user_id=m.user_id AND"
            " r.state='pending' AND r.requested_role='customer' AND"
            " r.store_id=?))"
        ]
        args.extend([me['store_id'], me['store_id']])
    elif me['role'] == 'system_admin':
        conditions += [
            "(m.role='store_owner' OR EXISTS(SELECT 1 FROM member_requests r"
            " WHERE r.user_id=m.user_id AND r.state='pending' AND"
            " r.requested_role='store_owner'))"
        ]
    elif me['role'] != 'super_admin':
        raise ValueError('invalid member query role')
    if q:
        conditions.append('(u.name LIKE ? OR m.display_name LIKE ?)')
        args.extend(['%' + q + '%'] * 2)
    if role:
        conditions.append(
            '(m.role=? OR EXISTS(SELECT 1 FROM member_requests r WHERE'
            ' r.user_id=m.user_id AND r.state=\'pending\' AND'
            ' r.requested_role=?))'
        )
        args.extend([role, role])
    if status:
        conditions.append(
            "(m.status=? OR (?='pending' AND EXISTS(SELECT 1 FROM"
            " member_requests r WHERE r.user_id=m.user_id AND"
            " r.state='pending')))"
        )
        args.extend([status, status])
    return db.execute(
        'SELECT m.user_id,u.name FROM member_accounts m JOIN users u ON'
        ' u.id=m.user_id WHERE '
        + ' AND '.join(conditions)
        + ' ORDER BY m.user_id LIMIT 51',
        args,
    ).fetchall()


def ai_access_row(db, uid):
    """사용자별 AI 허용 상태를 조회한다."""
    return db.execute(
        'SELECT allowed FROM ai_access WHERE user_id=?', (uid,)
    ).fetchone()


def application_row(db, rid):
    """지정 회원 신청의 세부 정보와 상태를 조회한다."""
    return db.execute(
        'SELECT'
        ' id,user_id,requested_role,store_id,store_name,description,state FROM'
        ' member_requests WHERE id=?',
        (rid,),
    ).fetchone()


def reject_pending_member(db, uid):
    """회원 상태를 거절로 변경하고 버전을 증가시킨다."""
    db.execute(
        "UPDATE member_accounts SET status='rejected',revision=revision+1"
        " WHERE user_id=?",
        (uid,),
    )


def approve_member(db, uid, role, sid):
    """회원 역할 및 매장 정보를 승인 상태로 갱신한다."""
    db.execute(
        "UPDATE member_accounts SET"
        " role=?,status='approved',store_id=?,legacy=0,revision=revision+1"
        " WHERE user_id=?",
        (role, sid, uid),
    )


def decide_application(db, rid, state, decided_at, actor, reason):
    """신청 처리 상태, 처리자, 시각과 사유를 저장한다."""
    db.execute(
        'UPDATE member_requests SET'
        ' state=?,decided_at=?,decided_by=?,decision_reason=? WHERE id=?',
        (state, decided_at, actor, reason, rid),
    )


def update_member(db, uid, display_name, status):
    """회원 표시 이름과 상태를 수정하고 버전을 증가시킨다."""
    db.execute(
        'UPDATE member_accounts SET'
        ' display_name=?,status=?,revision=revision+1 WHERE user_id=?',
        (display_name, status, uid),
    )


def member_audit(db, uid):
    """지정 회원 대상의 최근 감사 기록을 조회한다."""
    return db.execute(
        'SELECT actor_id,action,previous,current,reason,request_id,created_at'
        ' FROM member_audit WHERE target_id=? ORDER BY id DESC LIMIT 100',
        (uid,),
    ).fetchall()

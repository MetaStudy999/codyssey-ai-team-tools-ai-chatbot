"""SQL access for route modules, using the caller-owned connection and transaction.

No HTTP, role decisions, implicit commits, schema migration, or provider calls.
All values remain bound parameters. Access checks stay in the existing route/service.
"""


def check_readiness(db):
    return db.execute("SELECT id FROM users LIMIT 1").fetchone()


def session_expiry(db, token_hash):
    return db.execute("SELECT expires_at FROM sessions WHERE token_hash=?", (token_hash,)).fetchone()[0]


def user_name(db, uid):
    return db.execute("SELECT name FROM users WHERE id=?", (uid,)).fetchone()[0]


def user_exists(db, uid):
    return db.execute("SELECT 1 FROM users WHERE id=?", (uid,)).fetchone() is not None


def admin_claimed(db):
    return db.execute("SELECT 1 FROM admin_owner").fetchone() is not None


def claim_admin(db, uid):
    db.execute("INSERT INTO admin_owner VALUES (1,?)", (uid,))


def admin_users(db, uid, after):
    return db.execute(
        "SELECT u.id,u.name,COALESCE(a.allowed,0),"
        "CASE WHEN u.id=? THEN 'system_admin' WHEN s.id IS NOT NULL THEN 'store_owner' ELSE 'customer' END "
        "FROM users u LEFT JOIN ai_access a ON a.user_id=u.id "
        "LEFT JOIN stores s ON s.owner_user_id=u.id WHERE u.id>? ORDER BY u.id LIMIT 101",
        (uid, after),
    ).fetchall()


def live_attempt_count(db):
    return db.execute("SELECT COUNT(*) FROM live_call_reservations").fetchone()[0]


def set_ai_access(db, uid, allowed):
    db.execute("INSERT INTO ai_access VALUES (?,?) ON CONFLICT(user_id) DO UPDATE SET allowed=excluded.allowed",
               (uid, int(allowed)))


def set_ai_cap(db, cap):
    db.execute("INSERT INTO ai_admin_limit VALUES (1,?) ON CONFLICT(singleton) DO UPDATE SET cap=excluded.cap", (cap,))


def overview_counts(db, days):
    counts = dict(db.execute(
        "SELECT date(created_at, '+9 hours'), COUNT(*) FROM chats "
        "WHERE date(created_at, '+9 hours') BETWEEN ? AND ? "
        "GROUP BY date(created_at, '+9 hours')", (days[0], days[-1])
    ).fetchall())
    received = dict(db.execute(
        "SELECT kind,COUNT(*) FROM store_requests WHERE date(created_at,'+9 hours')=? GROUP BY kind",
        (days[-1],)
    ).fetchall())
    users = db.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    stores = db.execute("SELECT COUNT(*) FROM stores").fetchone()[0]
    attempts = live_attempt_count(db)
    approved = db.execute("SELECT COUNT(*) FROM ai_access WHERE allowed=1").fetchone()[0]
    return counts, received, users, stores, attempts, approved


REQUEST_COLUMNS = "id,store_id,kind,state,snapshot,created_at,updated_at"


def catalog_row(db, sid):
    return db.execute("SELECT revision,content FROM store_catalogs WHERE store_id=?", (sid,)).fetchone()


def store_exists(db, sid):
    return db.execute("SELECT 1 FROM stores WHERE id=?", (sid,)).fetchone() is not None


def store_public_row(db, sid):
    return db.execute("SELECT name,description FROM stores WHERE id=?", (sid,)).fetchone()


def save_catalog(db, sid, revision, content):
    db.execute("INSERT INTO store_catalogs(store_id,revision,content) VALUES (?,?,?) "
               "ON CONFLICT(store_id) DO UPDATE SET revision=excluded.revision,content=excluded.content",
               (sid, revision, content))


def request_by_key(db, uid, key):
    return db.execute("SELECT " + REQUEST_COLUMNS + ",payload FROM store_requests "
                      "WHERE user_id=? AND request_key=?", (uid, key)).fetchone()


def insert_request(db, sid, uid, key, kind, payload, snapshot, stamp):
    return db.execute("INSERT INTO store_requests(store_id,user_id,request_key,kind,state,payload,snapshot,created_at,updated_at) "
                      "VALUES (?,?,?,?,'pending',?,?,?,?)",
                      (sid, uid, key, kind, payload, snapshot, stamp, stamp)).lastrowid


def request_by_id(db, rid):
    """Read a row only after the caller inserted or authorized it in this transaction."""
    return db.execute("SELECT " + REQUEST_COLUMNS + " FROM store_requests WHERE id=?", (rid,)).fetchone()


def customer_requests(db, uid, sid):
    return db.execute("SELECT " + REQUEST_COLUMNS + " FROM store_requests WHERE user_id=? AND store_id=? ORDER BY id DESC LIMIT 101",
                      (uid, sid)).fetchall()


def customer_request(db, rid, uid):
    return db.execute("SELECT " + REQUEST_COLUMNS + " FROM store_requests WHERE id=? AND user_id=?", (rid,uid)).fetchone()


def cancel_customer_request(db, rid, uid, stamp):
    db.execute("UPDATE store_requests SET state='cancelled',updated_at=? WHERE id=? AND user_id=?", (stamp,rid,uid))


def owner_requests(db, sid):
    return db.execute("SELECT " + REQUEST_COLUMNS + " FROM store_requests WHERE store_id=? ORDER BY id DESC LIMIT 101",
                      (sid,)).fetchall()


def owner_request(db, rid, sid):
    return db.execute("SELECT " + REQUEST_COLUMNS + " FROM store_requests WHERE id=? AND store_id=?",
                      (rid,sid)).fetchone()


def transition_owner_request(db, rid, sid, state, stamp):
    db.execute("UPDATE store_requests SET state=?,updated_at=? WHERE id=? AND store_id=?",
               (state,stamp,rid,sid))


def owner_activity(db, sid, days):
    counts = dict(db.execute("SELECT date(c.created_at,'+9 hours'),COUNT(*) FROM store_chat_context sc JOIN chats c ON c.id=sc.chat_id "
                             "WHERE sc.store_id=? AND date(c.created_at,'+9 hours') BETWEEN ? AND ? GROUP BY 1",
                             (sid,days[0],days[-1])).fetchall())
    requests = dict(db.execute("SELECT kind,COUNT(*) FROM store_requests WHERE store_id=? AND date(created_at,'+9 hours')=? GROUP BY kind",
                               (sid,days[-1])).fetchall())
    recent = db.execute("SELECT c.id,c.created_at,c.question,c.answer FROM store_chat_context sc JOIN chats c ON c.id=sc.chat_id "
                        "WHERE sc.store_id=? ORDER BY c.id DESC LIMIT 100",(sid,)).fetchall()
    return counts, requests, recent


def shop_for_owner(db, uid):
    return db.execute("SELECT id,name,description FROM stores WHERE owner_user_id=?", (uid,)).fetchone()


def admin_stores(db, after):
    return db.execute("SELECT id,name,description,owner_user_id FROM stores "
                      "WHERE id>? ORDER BY id LIMIT 101", (after,)).fetchall()


def member_role_status(db, uid):
    return db.execute('SELECT role,status FROM member_accounts WHERE user_id=?', (uid,)).fetchone()


def insert_store(db, uid, name, description):
    return db.execute("INSERT INTO stores(owner_user_id,name,description) VALUES (?,?,?)",
                      (uid, name, description)).lastrowid


def assign_member_store(db, uid, sid):
    db.execute('UPDATE member_accounts SET store_id=?,revision=revision+1 WHERE user_id=?', (sid, uid))


def update_owner_store(db, sid, uid, name, description):
    db.execute("UPDATE stores SET name=?,description=? WHERE id=? AND owner_user_id=?",
               (name, description, sid, uid))


def member_store_scope(db, uid):
    return db.execute('SELECT role,store_id,legacy FROM member_accounts WHERE user_id=?', (uid,)).fetchone()


def public_store_for_member(db, after, sid):
    return db.execute('SELECT id,name,description FROM stores WHERE id>? AND id=?', (after, sid)).fetchall()


def public_stores(db, after):
    return db.execute("SELECT id,name,description FROM stores WHERE id>? ORDER BY id LIMIT 101", (after,)).fetchall()


def registration_stores(db, after):
    return db.execute("SELECT s.id,s.name FROM stores s JOIN member_accounts m ON m.user_id=s.owner_user_id "
                      "WHERE s.id>? AND m.role='store_owner' AND m.status='approved' ORDER BY s.id LIMIT 101", (after,)).fetchall()


def update_member_display_name(db, uid, display_name):
    db.execute('UPDATE member_accounts SET display_name=?,revision=revision+1 WHERE user_id=?', (display_name, uid))


def pending_application_exists(db, uid):
    return db.execute("SELECT 1 FROM member_requests WHERE user_id=? AND state='pending'", (uid,)).fetchone() is not None


def member_ids(db, me, after, q, role, status):
    conditions, args = ['m.user_id>?'], [after]
    if me['role'] == 'store_owner':
        conditions += ["((m.role='customer' AND m.store_id=?) OR EXISTS(SELECT 1 FROM member_requests r WHERE r.user_id=m.user_id AND r.state='pending' AND r.requested_role='customer' AND r.store_id=?))"]
        args.extend([me['store_id'], me['store_id']])
    elif me['role'] == 'system_admin':
        conditions += ["(m.role='store_owner' OR EXISTS(SELECT 1 FROM member_requests r WHERE r.user_id=m.user_id AND r.state='pending' AND r.requested_role='store_owner'))"]
    elif me['role'] != 'super_admin':
        raise ValueError('invalid member query role')
    if q:
        conditions.append('(u.name LIKE ? OR m.display_name LIKE ?)')
        args.extend(['%'+q+'%']*2)
    if role:
        conditions.append('(m.role=? OR EXISTS(SELECT 1 FROM member_requests r WHERE r.user_id=m.user_id AND r.state=\'pending\' AND r.requested_role=?))')
        args.extend([role, role])
    if status:
        conditions.append("(m.status=? OR (?='pending' AND EXISTS(SELECT 1 FROM member_requests r WHERE r.user_id=m.user_id AND r.state='pending')))")
        args.extend([status, status])
    return db.execute('SELECT m.user_id,u.name FROM member_accounts m JOIN users u ON u.id=m.user_id WHERE '+
                     ' AND '.join(conditions)+' ORDER BY m.user_id LIMIT 51', args).fetchall()


def ai_access_row(db, uid):
    return db.execute('SELECT allowed FROM ai_access WHERE user_id=?', (uid,)).fetchone()


def application_row(db, rid):
    return db.execute('SELECT id,user_id,requested_role,store_id,store_name,description,state FROM member_requests WHERE id=?',(rid,)).fetchone()


def reject_pending_member(db, uid):
    db.execute("UPDATE member_accounts SET status='rejected',revision=revision+1 WHERE user_id=?",(uid,))


def approve_member(db, uid, role, sid):
    db.execute("UPDATE member_accounts SET role=?,status='approved',store_id=?,legacy=0,revision=revision+1 WHERE user_id=?",(role,sid,uid))


def decide_application(db, rid, state, decided_at, actor, reason):
    db.execute('UPDATE member_requests SET state=?,decided_at=?,decided_by=?,decision_reason=? WHERE id=?',
               (state,decided_at,actor,reason,rid))


def update_member(db, uid, display_name, status):
    db.execute('UPDATE member_accounts SET display_name=?,status=?,revision=revision+1 WHERE user_id=?',(display_name,status,uid))


def member_audit(db, uid):
    return db.execute('SELECT actor_id,action,previous,current,reason,request_id,created_at FROM member_audit WHERE target_id=? ORDER BY id DESC LIMIT 100',(uid,)).fetchall()

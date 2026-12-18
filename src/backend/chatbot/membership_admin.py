"""HTTP에 노출되지 않는 최고관리자 등록 및 격리 시연 준비를 담당한다."""

import argparse
import getpass
import os
import secrets
from pathlib import Path

from .auth import Auth
from .membership import enable_members
from .store import connect, initialize


def bootstrap(path, name, password):
    """비시연 DB에 신규 최고관리자를 생성하고 기존 계정을 보존한다."""
    initialize(path)
    with connect(path) as db:
        db.execute('BEGIN IMMEDIATE')
        if db.execute(
            "SELECT value FROM member_settings WHERE key='demo'"
        ).fetchone() == ('YES',):
            raise ValueError('Bootstrap requires a non-demo database')
        if db.execute(
            "SELECT 1 FROM member_accounts WHERE role='super_admin'"
        ).fetchone():
            raise ValueError('A highest operator already exists')
        # A new operator only. Never elevate an existing account or reset a
        # password.
        uid = Auth(db).register(name, password, manage_transaction=False)
        db.execute(
            "INSERT INTO member_accounts(user_id,role,status,display_name)"
            " VALUES (?,'super_admin','approved',?)",
            (uid, name.strip()),
        )
        enable_members(db)
        return uid


def seed_demo(path):
    """명시적으로 허용된 격리 환경에 시연용 계정을 준비한다."""
    if (
        os.environ.get('APP_ENV') not in {'demo', 'test'}
        or os.environ.get('AI_MODE', 'mock') != 'mock'
        or os.environ.get('B71_DEMO_SEED') != 'YES'
    ):
        raise ValueError(
            'Explicit isolated demo mode and mock AI are required'
        )
    if str(path.resolve()).startswith('/app/data/'):
        raise ValueError('Do not seed the deployed data volume')
    initialize(path)
    with connect(path) as db:
        db.execute('BEGIN IMMEDIATE')
        marker = db.execute(
            "SELECT value FROM member_settings WHERE key='demo'"
        ).fetchone()
        if marker != ('YES',) and db.execute('SELECT 1 FROM users').fetchone():
            raise ValueError('Only a new empty demo database can be seeded')
        names = [
            ('고객', 'customer'),
            ('점주', 'store_owner'),
            ('시스템', 'system_admin'),
            ('최고관리자', 'super_admin'),
        ]
        ids = {}
        for name, role in names:
            old = db.execute(
                'SELECT id FROM users WHERE name=?', (name,)
            ).fetchone()
            if old:
                found = db.execute(
                    'SELECT role FROM member_accounts WHERE user_id=?', old
                ).fetchone()
                if found != (role,):
                    raise ValueError(
                        'Existing demo identity has a different role'
                    )
                ids[role] = old[0]
                continue
            uid = db.execute(
                'INSERT INTO users(name) VALUES (?)', (name,)
            ).lastrowid
            salt = secrets.token_bytes(16)
            # The nine-character fixture exception is confined to this guarded
            # seed.
            digest = Auth._derive('happy1004', salt, 600000)
            db.execute(
                'INSERT INTO credentials VALUES (?,?,?,?)',
                (uid, salt, digest, 600000),
            )
            db.execute(
                "INSERT INTO member_accounts(user_id,role,status,display_name)"
                " VALUES (?,?,'approved',?)",
                (uid, role, name),
            )
            ids[role] = uid
        existing = db.execute(
            'SELECT id FROM stores WHERE owner_user_id=?',
            (ids['store_owner'],),
        ).fetchone()
        sid = (
            existing[0]
            if existing
            else db.execute(
                'INSERT INTO stores(owner_user_id,name,description) VALUES'
                ' (?,?,?)',
                (
                    ids['store_owner'],
                    '[시연] 샘플 매장',
                    '격리된 시연 전용 매장',
                ),
            ).lastrowid
        )
        db.execute(
            'UPDATE member_accounts SET store_id=? WHERE store_id IS NULL AND'
            ' user_id IN (?,?)',
            (sid, ids['customer'], ids['store_owner']),
        )
        for key in ('enabled', 'demo'):
            db.execute(
                'INSERT OR REPLACE INTO member_settings VALUES (?,?)',
                (key, 'YES'),
            )
        return ids


def main():
    """관리자 등록 또는 시연용 데이터 명령을 처리한다."""
    p = argparse.ArgumentParser(description='B7-1 protected membership setup')
    p.add_argument('operation', choices=['bootstrap', 'seed-demo'])
    p.add_argument('--db', type=Path, required=True)
    p.add_argument('--username')
    args = p.parse_args()
    if args.operation == 'seed-demo':
        seed_demo(args.db)
        print(
            'Four isolated demo accounts ready; existing passwords were not'
            ' changed.'
        )
    else:
        if not args.username:
            p.error('--username is required for bootstrap')
        password = getpass.getpass('새 최고관리자 비밀번호 (12자 이상): ')
        if password != getpass.getpass('비밀번호 확인: '):
            raise SystemExit('비밀번호가 일치하지 않습니다.')
        uid = bootstrap(args.db, args.username, password)
        print('Highest operator created, user ID:', uid)


if __name__ == '__main__':
    main()

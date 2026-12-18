"""One approved rollout: consistent SQLite backup, protected bootstrap, data check.

Embedded temporarily in the Railway start command because remote SSH is not
available. No HTTP endpoint, stored password, network request or AI call.
"""
import hashlib
import json
import os
import sqlite3
import uuid
from pathlib import Path

from chatbot.membership_admin import bootstrap


def file_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def snapshot(db, tables, root=None):
    result = {}
    for table in tables:
        quoted = '"' + table.replace('"', '""') + '"'
        where, args = '', ()
        if root is not None and table in ('users', 'credentials'):
            where = ' WHERE ' + ('id' if table == 'users' else 'user_id') + '!=?'
            args = (root,)
        rows = db.execute('SELECT * FROM ' + quoted + where, args).fetchall()
        encoded = sorted(json.dumps(row, ensure_ascii=False, separators=(',', ':'),
            default=lambda value: {'bytes': value.hex()}) for row in rows)
        result[table] = {'count': len(rows), 'sha256': hashlib.sha256('\n'.join(encoded).encode()).hexdigest()}
    return result


def save_json(path, data):
    with path.open('x', encoding='utf-8') as handle:
        os.chmod(path, 0o600)
        json.dump(data, handle, ensure_ascii=False, indent=2)
        handle.flush()
        os.fsync(handle.fileno())


def rollout(path, username, password, release):
    assert path.is_file() and not path.is_symlink(), 'An existing regular database is required'
    assert release.isalnum(), 'Invalid release identifier'
    folder = path.parent / 'b71-backups'
    folder.mkdir(mode=0o700, exist_ok=True)
    assert not folder.is_symlink(), 'Unsafe backup path'
    os.chmod(folder, 0o700)
    receipt = folder / (release + '-complete.json')
    if receipt.exists():
        saved = json.loads(receipt.read_text())
        assert saved['release'] == release and saved['username'] == username
        assert file_hash(Path(saved['backup'])) == saved['backup_sha256']
        with sqlite3.connect(path) as db:
            row = db.execute('SELECT u.name,m.role,m.status FROM users u JOIN member_accounts m ON m.user_id=u.id WHERE u.id=?', (saved['root_user_id'],)).fetchone()
            assert row == (username, 'super_admin', 'approved'), 'Operator identity changed'
        return {'replayed': True, 'root_user_id': saved['root_user_id'], 'backup': saved['backup']}
    assert isinstance(password, str) and 12 <= len(password) <= 128, 'Strong initial password required'
    with sqlite3.connect(path, timeout=10) as src:
        assert src.execute('PRAGMA integrity_check').fetchone() == ('ok',)
        tables = [r[0] for r in src.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' AND name NOT LIKE 'member_%' ORDER BY name")]
        if src.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='member_accounts'").fetchone():
            assert not src.execute("SELECT 1 FROM member_accounts WHERE role='super_admin'").fetchone(), 'Do not replace an existing highest operator'
        assert not src.execute('SELECT 1 FROM users WHERE name=?', (username,)).fetchone(), 'Do not elevate an existing identity'
        backup = folder / (release + '-' + uuid.uuid4().hex[:12] + '.sqlite3')
        # backup() captures committed rows and the WAL consistently, unlike copying.
        with sqlite3.connect(backup) as dst:
            os.chmod(backup, 0o600)
            src.backup(dst)
            assert dst.execute('PRAGMA integrity_check').fetchone() == ('ok',)
            before = snapshot(dst, tables)
    with backup.open('rb') as handle:
        os.fsync(handle.fileno())
    baseline = {'release': release, 'backup': str(backup), 'backup_sha256': file_hash(backup), 'tables': before}
    save_json(backup.with_suffix('.baseline.json'), baseline)
    uid = bootstrap(path, username, password)
    with sqlite3.connect(path) as db:
        assert db.execute('PRAGMA integrity_check').fetchone() == ('ok',)
        assert db.execute('PRAGMA foreign_key_check').fetchall() == []
        after = snapshot(db, tables, uid)
        # Only the new operator's users/credentials rows may be added to old tables.
        assert after == before, 'Existing data differs from the consistent backup'
        roles = dict(db.execute('SELECT role,COUNT(*) FROM member_accounts GROUP BY role'))
    completed = {**baseline, 'username': username, 'root_user_id': uid,
                 'existing_rows_preserved': True, 'roles': roles}
    save_json(receipt, completed)
    return completed


def main():
    # Pop before exec-ing the application so its process never inherits this secret.
    password = os.environ.pop('B71_BOOTSTRAP_PASSWORD', None)
    assert os.environ.get('AI_MODE') == 'mock', 'Keep mock mode during rollout'
    assert os.environ.get('CHAT_ADMIN_MANAGED') == 'YES'
    result = rollout(Path(os.environ['CHAT_DB_PATH']), '최고관리자', password, 'b8680915ba60f7088e4f118ec80d30630bf046cc')
    print('B71_MEMBERSHIP_ROLLOUT ' + json.dumps(result, ensure_ascii=False), flush=True)


if __name__ == '__main__':
    main()

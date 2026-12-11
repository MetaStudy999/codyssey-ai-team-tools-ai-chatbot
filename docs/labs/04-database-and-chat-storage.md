# B7-1 제4장 실습. 데이터베이스 설계와 대화 저장

> 독립 코드 8/8 PASS, Python 3.13.5. 실제 FastAPI·인증·AI API·배포는 NOT_VERIFIED.

[교안](../chapters/04-database-and-chat-storage.md) · [평가 안내](../evaluation/EVALUATION_GUIDE.md)

## 실습 4.1 — 환경 확인 및 임시 폴더

```bash
python3 --version
python3 -c 'import sqlite3; print(sqlite3.sqlite_version)'
work=$(mktemp -d)
printf 'Practice workspace: %s\n' "$work"
cd "$work"
```

SQLite의 Python 연결 버전을 확인한다. 실제 프로젝트 DB를 열거나 삭제하지 않는다. 임시 폴더 생성/이동 실패 시 중단한다.

## 실습 4.2 — 저장소 모듈 구현

```bash
cat > chat_store.py <<'PY'
import sqlite3
from datetime import datetime, timezone


class ChatStore:
    """Educational DB layer; user_id must come from server authentication."""
    def __init__(self, path=':memory:'):
        self.db = sqlite3.connect(path)
        self.db.execute('PRAGMA foreign_keys = ON')
        self.db.executescript('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL
        );
        CREATE TABLE IF NOT EXISTS chats (
            id INTEGER PRIMARY KEY,
            user_id INTEGER NOT NULL REFERENCES users(id),
            created_at TEXT NOT NULL,
            question TEXT NOT NULL, answer TEXT NOT NULL
        );
        CREATE INDEX IF NOT EXISTS chats_user_time
            ON chats(user_id, created_at, id);
        ''')

    def create_demo_user(self, name):
        with self.db:
            cur = self.db.execute('INSERT INTO users(name) VALUES (?)', (name,))
            return cur.lastrowid

    def save(self, user_id, question, answer, moment=None):
        if not isinstance(question, str) or not question.strip():
            raise ValueError('empty question')
        moment = datetime.now(timezone.utc) if moment is None else moment
        if moment.tzinfo is None or moment.utcoffset() is None:
            raise ValueError('timezone-aware datetime required')
        stamp = moment.astimezone(timezone.utc).isoformat(timespec='microseconds')
        with self.db:
            cur = self.db.execute(
                'INSERT INTO chats(user_id, created_at, question, answer) VALUES (?, ?, ?, ?)',
                (user_id, stamp, question, answer))
            return cur.lastrowid

    def list_for_user(self, user_id):
        return self.db.execute(
            'SELECT id, created_at, question, answer FROM chats '
            'WHERE user_id = ? ORDER BY created_at, id', (user_id,)).fetchall()

    def close(self):
        self.db.close()
PY
```

sqlite3.connect의 :memory:는 메모리 DB를 뜻한다. executescript는 고정 스키마를 만들고 execute의 물음표 매개변수는 값을 별도로 전달한다. create_demo_user는 실제 인증이 아닌 가상 사용자를 만든다. save는 질문·시간대 확인 및 FK가 적용된 저장, list_for_user는 사용자 조건과 시간순 조회를 수행한다. with self.db는 예외 시 롤백한다. close로 연결을 종료한다.

## 실습 4.3 — 독립 시험 작성 및 실행

```bash
cat > test_chat_store.py <<'PY'
import unittest
import sqlite3
from datetime import datetime, timedelta, timezone
from chat_store import ChatStore


class StoreTests(unittest.TestCase):
    def setUp(self):
        self.store = ChatStore()
        self.addCleanup(self.store.close)
        self.a = self.store.create_demo_user('Alice')
        self.b = self.store.create_demo_user('Bob')

    def test_save(self):
        chat_id = self.store.save(self.a, 'Q', 'A')
        row = self.store.list_for_user(self.a)[0]
        self.assertEqual((row[0], row[2], row[3]), (chat_id, 'Q', 'A'))

    def test_isolation(self):
        self.store.save(self.a, 'private A', 'A')
        self.store.save(self.b, 'private B', 'B')
        self.assertEqual([r[2] for r in self.store.list_for_user(self.a)], ['private A'])
        self.assertEqual([r[2] for r in self.store.list_for_user(self.b)], ['private B'])

    def test_foreign_key_rollback(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.store.save(9999, 'Q', 'A')
        self.assertEqual(self.store.list_for_user(9999), [])
        self.store.save(self.a, 'valid', 'A')
        self.assertEqual(len(self.store.list_for_user(self.a)), 1)

    def test_empty(self):
        with self.assertRaises(ValueError):
            self.store.save(self.a, '  ', 'A')
        self.assertEqual(self.store.list_for_user(self.a), [])

    def test_parameter(self):
        q = "'; DROP TABLE chats; --"
        self.store.save(self.a, q, 'literal')
        self.assertEqual(self.store.list_for_user(self.a)[0][2], q)

    def test_timezone(self):
        kst = timezone(timedelta(hours=9))
        self.store.save(self.a, 'Q', 'A', datetime(2026, 1, 2, 1, tzinfo=kst))
        self.assertEqual(self.store.list_for_user(self.a)[0][1], '2026-01-01T16:00:00.000000+00:00')

    def test_naive(self):
        with self.assertRaises(ValueError):
            self.store.save(self.a, 'Q', 'A', datetime(2026, 1, 1))

    def test_order(self):
        t = datetime(2026, 1, 1, tzinfo=timezone.utc)
        self.store.save(self.a, 'second', 'A', t + timedelta(seconds=1))
        self.store.save(self.a, 'first', 'A', t)
        self.assertEqual([r[2] for r in self.store.list_for_user(self.a)], ['first', 'second'])


if __name__ == '__main__':
    unittest.main()
PY
python3 -m unittest -v test_chat_store
sha256sum chat_store.py test_chat_store.py
```

예상: Ran 8 tests, OK.

| 시험 | 검증 |
|---|---|
| save | ID와 질문/응답 저장 |
| isolation | 두 가상 사용자의 조회 결과 분리 |
| foreign_key_rollback | 없는 사용자 저장 거부 및 이후 정상 저장 |
| empty | 공백 질문 거부 |
| parameter | SQL처럼 보이는 가상 문자열도 일반 데이터로 저장 |
| timezone | UTC 변환 |
| naive | 시간대 없는 시각 거부 |
| order | 시간순 조회 |

parameter 시험은 본인이 만든 메모리 DB의 안전한 문자열 저장 시험이다. 외부 서비스에 적용하지 않는다. 데이터 계층의 필터 성공이 실제 사용자 접근 제어 성공은 아니다.

## 실습 4.4 — 가상 데이터 DB 확인 가이드

같은 임시 폴더에서 다음 교육 예제를 실행한다.

```bash
python3 - <<'PY'
from chat_store import ChatStore
store = ChatStore()
try:
    a = store.create_demo_user('Alice')
    b = store.create_demo_user('Bob')
    store.save(a, 'question A', 'answer A')
    store.save(b, 'question B', 'answer B')
    print('Alice:', store.list_for_user(a))
    print('Bob:', store.list_for_user(b))
finally:
    store.close()
PY
```

예상: Alice에는 A 대화만, Bob에는 B 대화만 출력된다. 생성 시각은 실제 실행 환경에 따라 달라진다. 실제 DB 확인 API와 운영 DB 접근은 제5장 이후의 인증 설계 및 별도 승인 후 수행한다.

### 실제 독립 검증 기록

2026-12-12, 별도 컨테이너 Python 3.13.5. python3 -m unittest -v test_hash_map test_commands test_chat_store. 본 DB 모듈 8건 ok, 합산 25건 OK.
- chat_store.py SHA-256: 4a6d5da8be2ab548f583a101cb50686e85d66625841975f44287e42f6e307050
- test_chat_store.py SHA-256: 0d1a3bf09227cae0a8e3ab53455b32ee4d3a880ea3e036b5a023f882731f26b8

사용자 환경·실제 서비스 및 다중 연결은 미검증. 오류 발생 시 FK 설정, 사용자 존재, 시간대, DB 경로와 잠금 상태를 확인한다. 운영 DB 파일을 삭제하거나 잠금을 강제로 해제하지 않는다. 실제 키·질문·개인정보는 증거에 노출하지 않는다.

## 실제 사용자 수행 기록

- [ ] 8개 시험 직접 실행 및 예상과 실제 비교.
- [ ] ERD, PK/FK, 트랜잭션, 사용자별 조회 및 시간대 설명.
- [ ] 실행 날짜·환경·Git 커밋·실제 출력·실패/조치: 미기록.
- [ ] 인증·서비스 통합 및 사용자 숙달: NOT_VERIFIED.

실습을 마치면 원래 저장소로 이동하고 본인이 만든 임시 폴더만 확인 후 정리한다.

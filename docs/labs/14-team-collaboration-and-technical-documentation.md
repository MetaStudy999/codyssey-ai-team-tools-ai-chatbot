# B7-1 제14장 실습. 팀 협업 결과 및 기술 문서

> 격리 Python 3.13.5 / Git 2.47.3 확인. 신규 독립 시험 8/8, 기존 회귀 15/15 PASS. 실제 팀원별 기여·PR 기반 병합·외부 배포·사용자 평가 NOT_VERIFIED.

[교안](../chapters/14-team-collaboration-and-technical-documentation.md) · [평가 안내](../evaluation/EVALUATION_GUIDE.md)

## 실습 14.1 — 실제 이력 읽기 및 근거 보관

실제 기준 조회: [main 201015c](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/commit/201015c4093d44d1ec855ef30ce21673d7756eaa), 2026-12-12 KST. 조회 결과는 main 1개, PR 0개, main 이력 24개, 연결된 작성자 계정 MetaStudy999 24개, 두 부모 이상 커밋 0개였다. 현재 저장소에는 문서와 백업 밖의 별도 실행 소스가 없다. 이 기준은 제14장 반영 전 스냅샷이며 이후 문서 커밋이 추가되어도 팀 실적으로 자동 집계하지 않는다.

새 임시 폴더에서 승인된 GitHub CLI(gh) 인증이 이미 완료된 경우 다음 읽기 전용 예제를 사용할 수 있다. 설치/로그인/인증 정보 출력은 하지 않는다. 이번 실제 조회는 GitHub 연결 도구로 수행했으며 아래 gh 명령 자체는 미실행이다.

```bash
work=$(mktemp -d) && cd "$work"
command -v gh
repo=MetaStudy999/codyssey-ai-team-tools-ai-chatbot
base=201015c4093d44d1ec855ef30ce21673d7756eaa
gh api --paginate --slurp "repos/$repo/commits?sha=$base&per_page=100" > commits-pages.json
gh api --paginate --slurp "repos/$repo/pulls?state=all&per_page=100" > pulls-pages.json
gh api --paginate --slurp "repos/$repo/branches?per_page=100" > branches-pages.json
python3 - <<'PY'
import json
from pathlib import Path
for name in ('commits','pulls','branches'):
    pages=json.loads(Path(name+'-pages.json').read_text())
    if not isinstance(pages,list) or any(not isinstance(page,list) for page in pages):
        raise ValueError('unexpected API response')
    Path(name+'.json').write_text(json.dumps([item for page in pages for item in page]))
PY
```

각 명령 성공 여부를 먼저 확인한다. 오류/누락/페이지 중단이면 결과를 완전한 이력이라고 판단하지 않는다. API 원본 JSON에는 작성자 이메일 등 개인정보가 포함될 수 있으므로 임시 로컬에만 보관하고 커밋하지 않는다. 브랜치 및 PR 조회는 조회 시점 기준이며 main의 과거 스냅샷과 시점을 구분한다. PR 병합 결과가 승인된 이력에 있는지 확인한다. 실제 변경 내용을 검토하려면 해당 커밋의 GitHub 변경 파일 화면 또는 로컬 git show를 읽기 전용으로 이용한다.

## 실습 14.2 — 실제 개인별 기여 검토

다음 표를 실제 확인한 사람별로 작성한다. 현재 실제 명단은 미확인이다.

| 실제 팀원/계정 | 역할·작업 요약 | 검토된 커밋 전체 SHA/PR | 사람 기여 및 AI 지원 구분 | 시험·검토 근거 | 상태 |
|---|---|---|---|---|---|
| 미확인 | 미확인 | 미확보 | 미확인 | 미확보 | NOT_VERIFIED |

roster.json은 검토 완료된 실제 명단과 유의미한 커밋의 전체 SHA만 넣는다. 명단을 모르거나 실제 검토가 끝나지 않았다면 빈 배열 []을 사용한다. 예시 형식(가상, 실적 아님): [{"login":"example-user","reviewed_hashes":[]}]. 중복 계정/개인, 공동 작성, squash 병합 등은 별도로 대조한다. 자동 도구는 GitHub 작성자 계정이 일치하는 후보만 계산하며 사람이 어떤 일을 했는지 확인하지 못한다. threshold_met은 해당 행의 검토 후보 수가 10 이상이라는 의미이며 공식 인수 판정은 항상 REVIEW_REQUIRED이다. 다른 대상 브랜치 병합은 수동으로 검토한다.

## 실습 14.3 — 독립 검증 도구 및 시험

새 임시 폴더에 제12장과 동일한 DB 모듈을 작성한다. 기존 DB를 사용하지 않는다.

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
cat > evidence_check.py <<'PY'
import argparse
import json
import sqlite3
from contextlib import closing
from pathlib import Path


def review_history(commits, pulls, roster):
    """Report reviewed candidates, never infer human contribution from an account."""
    by_sha = {c['sha']: c for c in commits}
    merged = [p['number'] for p in pulls if p.get('merged_at')
              and (p.get('base') or {}).get('ref') == 'main'
              and p.get('merge_commit_sha') in by_sha]
    members = []
    for member in roster:
        login = member['login']
        approved = set(member.get('reviewed_hashes', []))
        valid = {sha for sha in approved if sha in by_sha
                 and (by_sha[sha].get('author') or {}).get('login') == login}
        members.append({'login': login, 'reviewed_count': len(valid),
                        'unmatched_count': len(approved - valid),
                        'threshold_met': len(valid) >= 10})
    return {'observed_commits': len(by_sha), 'merged_main_prs': sorted(set(merged)),
            'members': members, 'status': 'REVIEW_REQUIRED'}


def check_database(path, user_id):
    """Read only aggregate evidence for an authorized test user; never create a DB."""
    if type(user_id) is not int or user_id <= 0:
        raise ValueError('positive integer user ID required')
    path = Path(path).resolve(strict=True)
    if not path.is_file():
        raise ValueError('file required')
    with closing(sqlite3.connect(path.as_uri() + '?mode=ro', uri=True, timeout=1)) as db:
        columns = {row[1] for row in db.execute('PRAGMA table_info(chats)')}
        required = {'id', 'user_id', 'created_at', 'question', 'answer'}
        if not required <= columns:
            raise ValueError('required chat fields missing')
        exists = db.execute('SELECT 1 FROM users WHERE id=?', (user_id,)).fetchone()
        if exists is None:
            raise ValueError('unknown test user')
        count = db.execute('SELECT COUNT(*) FROM chats WHERE user_id=?', (user_id,)).fetchone()[0]
        return {'required_fields_present': True, 'test_user_chat_count': count}


def main():
    parser = argparse.ArgumentParser()
    subs = parser.add_subparsers(dest='command', required=True)
    history = subs.add_parser('history')
    history.add_argument('commits'); history.add_argument('pulls'); history.add_argument('roster')
    database = subs.add_parser('database')
    database.add_argument('path'); database.add_argument('user_id', type=int)
    args = parser.parse_args()
    if args.command == 'history':
        def load(path):
            return json.loads(Path(path).read_text(encoding='utf-8'))
        result = review_history(load(args.commits), load(args.pulls), load(args.roster))
    else:
        result = check_database(args.path, args.user_id)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
PY
cat > test_evidence_check.py <<'PY'
import sqlite3
import unittest
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from chat_store import ChatStore
from evidence_check import review_history, check_database


class HistoryTests(unittest.TestCase):
    def setUp(self):
        self.commits = [{'sha': f'a{i}', 'author': {'login': 'alice'}} for i in range(10)]
        self.commits.append({'sha': 'b0', 'author': {'login': 'bob'}})

    def test_unconfirmed_roster(self):
        r = review_history(self.commits, [], [])
        self.assertEqual(r['members'], [])
        self.assertEqual(r['status'], 'REVIEW_REQUIRED')

    def test_reviewed_threshold_and_dedup(self):
        roster = [{'login': 'alice', 'reviewed_hashes': [f'a{i}' for i in range(10)] + ['a0']}]
        r = review_history(self.commits + self.commits[:1], [], roster)
        self.assertEqual(r['observed_commits'], 11)
        self.assertEqual(r['members'][0]['reviewed_count'], 10)
        self.assertTrue(r['members'][0]['threshold_met'])
        self.assertEqual(r['status'], 'REVIEW_REQUIRED')

    def test_unmatched_or_wrong_author(self):
        r = review_history(self.commits, [], [{'login': 'alice', 'reviewed_hashes': ['a0','b0','missing']}])
        self.assertEqual(r['members'][0]['reviewed_count'], 1)
        self.assertEqual(r['members'][0]['unmatched_count'], 2)
        self.assertFalse(r['members'][0]['threshold_met'])

    def test_pr_candidates(self):
        pulls = [{'number': i, 'merged_at': when, 'base': {'ref': base}, 'merge_commit_sha': sha}
                 for i,when,base,sha in [(1,'fixture','main','a0'),(2,None,'main','a1'),
                 (3,'fixture','develop','a2'),(4,'fixture','main','unknown')]]
        self.assertEqual(review_history(self.commits,pulls,[])['merged_main_prs'], [1])


class DatabaseTests(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name)/'test.db'
        with closing(ChatStore(str(self.path))) as store:
            self.a = store.create_demo_user('Alice')
            self.b = store.create_demo_user('Bob')
            store.save(self.a,'private A','answer A')
            store.save(self.b,'private B','answer B')
            store.save(self.b,'private B2','answer B2')

    def test_scoped_count(self):
        before = self.path.read_bytes()
        self.assertEqual(check_database(self.path,self.a), {'required_fields_present':True,'test_user_chat_count':1})
        self.assertEqual(check_database(self.path,self.b)['test_user_chat_count'],2)
        self.assertEqual(self.path.read_bytes(),before)

    def test_missing_path(self):
        absent = self.path.with_name('missing.db')
        with self.assertRaises(FileNotFoundError): check_database(absent,1)
        self.assertFalse(absent.exists())

    def test_invalid_user(self):
        for value in (0,999,True):
            with self.assertRaises(ValueError): check_database(self.path,value)

    def test_missing_fields(self):
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute('DROP TABLE chats')
        with self.assertRaisesRegex(ValueError,'required chat fields missing'):
            check_database(self.path,self.a)
PY
python3 -W error::ResourceWarning -m unittest -v test_evidence_check
sha256sum evidence_check.py test_evidence_check.py chat_store.py
```

review_history는 커밋 SHA 중복 제거, 검토 목록과 실제 작성자 계정 일치, main 병합 후보를 확인한다. sorted는 7-1에서 금지되지 않는다. check_database는 SQLite URI의 mode=ro와 매개변수 SQL을 사용해 승인된 가상 사용자 건수만 출력한다. DB 파일은 생성하지 않는다. 실제 운영 DB의 권한 확인이나 데이터 감사 권한을 부여하는 도구가 아니다.

실제 2026-12-12 독립 시험: 신규 8/8 PASS. 협업 후보 시험은 가상 데이터이며 실제 협업 실적이 아니다.

| 시험 | 결과 |
|---|---|
| 미확인 명단 유지 | PASS |
| 중복 제거·10개 후보 경계 | PASS |
| 미존재 SHA·다른 작성자 제외 | PASS |
| 실제 병합 조건을 나타내는 가상 PR 후보 필터 | PASS |
| 두 테스트 사용자 건수 분리 및 DB 바이트 동일 | PASS |
| 없는 DB 파일 생성 금지 | PASS |
| 잘못된 사용자 ID 거부 | PASS |
| 필수 열 누락 거부 | PASS |

동일 격리 폴더에 [제12장 실습](12-integration-and-quality-verification.md)의 나머지 코드와 test_integrated.py, [제13장 실습](13-deployment-and-operational-scaling.md)의 deployment_lab.py, test_deployment.py를 동일하게 준비하면 기존 회귀 시험도 재현할 수 있다.

```bash
python3 -W error::ResourceWarning -m unittest -v test_evidence_check test_deployment test_integrated
```

실제 실행 결과: Ran 23 tests in 0.983s / OK (신규 8, 배포 준비 7, 통합 8). 실제 Python 3.13.5 격리 환경, 제12~13장 기존 라이브러리 사용. 외부 AI 호출 없음. 시간은 시험 전체 경과이다.
- evidence_check.py SHA-256: 9193fb35715a487f56706e4e23747df30018fe623afe6151ae9475ac50c8ed12
- test_evidence_check.py SHA-256: 08646aad70833e3f74582c8c08cf11b56355b0ea05c11ef322340d7b9ed63a6f
- chat_store.py SHA-256: 4a6d5da8be2ab548f583a101cb50686e85d66625841975f44287e42f6e307050

실제 이력 파일을 확보한 경우 python3 evidence_check.py history commits.json pulls.json roster.json으로 후보를 확인한다. 실제 이력에 대한 이번 검증은 GitHub 읽기 전용 조회 결과를 사용했으며 위 스크립트 실행 시험은 가상 이력으로 수행했다.

## 실습 14.4 — 기술 문서 및 DB 확인

기술 문서 작성 양식(실제 제출 전 보완):

```markdown
# AI Chatbot 기술 문서
- 문제와 서비스 대상:
- 실제 앱 실행 시작점 / 버전 / 의존성:
- 시스템 구성 / 모듈별 책임:
- API 메서드, 경로, 권한, 정상/실패 응답:
- DB 테이블, 관계, 사용자별 조회:
- 환경 변수 키 이름 / 설정 방법:
- 배포 URL / 접속 시각 / 상태 확인:
- 장애 대응 / 로그 / 복구:
- 시험 환경 / 결과 / 증거:
- 실제 팀원별 역할 / 커밋 / PR / AI 지원:
- 알려진 한계 / 미검증 항목:
```

DB 확인 명령 예제(미실행, 새 가상 DB만 사용):

```bash
python3 - <<'PY'
from contextlib import closing
from chat_store import ChatStore
with closing(ChatStore('demo-check.db')) as store:
    uid=store.create_demo_user('Demo')
    store.save(uid,'demo question','demo answer')
    print('test user id:',uid)
PY
python3 evidence_check.py database demo-check.db 1
```

새 폴더에서 파일이 없는 경우만 생성한다. 실제로 출력된 테스트 사용자 ID를 사용한다. 예상: required_fields_present true, test_user_chat_count 1. 이전 시험에서 두 사용자 1건/2건 분리 및 원본 DB 바이트 동일성을 확인했다. 운영 DB를 열거나 실제 대화 원문을 출력하지 않는다.

API/화면 확인은 제12장의 가상 계정으로 인증 후 GET /api/me/chats를 검증하고 다른 계정의 기록이 없는지 확인한다. 제13장 외부 배포 URL은 아직 미확보다. 실제 평가용 SQL이 필요하면 승인된 테스트 DB에서 SELECT와 매개변수 바인딩만 사용한다. 실제 대화 내용은 평가 권한과 개인정보 처리 조건을 확인한다.

### 사용자 수행 및 최종 증거 점검

- [ ] 실제 팀원 명단·개인 역할·AI 지원 구분 확인
- [ ] 브랜치 흐름, 실제 PR 병합, 팀원별 유의미한 커밋 10회 이상 대조
- [ ] E39/E40의 코드 책임 및 새 작업자 재현 근거 확보
- [ ] API·DB·실행·배포 기술 문서 완성 및 실제 환경 근거 기록
- [ ] 신규 8건 및 기존 15건 재현, 사용자 직접 설명

현재 협업 조건, 실제 제품 소스 배치, 외부 URL, 팀원 및 사용자 숙달은 NOT_VERIFIED. 가짜 커밋·PR·팀원 생성이나 기존 이력 변경을 하지 않는다.

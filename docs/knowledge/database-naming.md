# B7-1 데이터베이스 명칭 개선 — 1차 호환 방식

- 기준 제품: [0b4b8f21](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/commit/0b4b8f21f913eaa47f78d937f65823e8d57fda25).
- 작업 ID: B71-DB-NAMES-20261216. 이번 승인 범위: 8개 권장 명칭 보완 및 후보 PR, 자체 격리 시험.
- 현재 운영 제품은 그대로 유지한다. 후보는 18개 물리 테이블과 22개 외래키, 6개 명시적 인덱스 및 기존 업무 SQL·API를 변경하지 않는다.
- [구현: readable_views.py](../../src/backend/chatbot/readable_views.py) · [초기화: store.py](../../src/backend/chatbot/store.py) · [시험](../../tests/test_readable_views.py) · [물리 ERD 및 데이터 사전](database.md).

## 1. 명칭과 책임

SQLite 읽기 전용 뷰(View)는 기존 테이블을 조회하는 저장된 SQL 정의이다. 데이터를 복사하지 않고 별도 저장용 테이블을 만들지 않는다. 물리 테이블은 기존 쓰기·외래키·인덱스의 원본이며, 뷰는 사람과 AI가 역할을 이해하고 조회하기 위한 이름이다. 뷰에는 독립적인 PK/FK가 없다.

| 물리 테이블(변경 없음) | 읽기 전용 개선 이름 | 역할 |
|---|---|---|
| credentials | user_credentials | 사용자 비밀번호 검증 정보 |
| sessions | user_sessions | 사용자 인증 세션 및 만료 |
| member_requests | membership_requests | 회원 가입 신청 및 승인 처리 |
| member_audit | membership_audit_logs | 회원 변경 이력 및 감사 |
| ai_access | ai_user_permissions | 실제 AI 사용 승인 |
| live_call_reservations | ai_call_reservations | 외부 AI 호출 전 시도 한도 확보 |
| chats | chat_messages | 저장된 질문과 답변의 한 쌍; 개별 메시지 행이 아님 |
| store_requests | store_service_requests | 매장의 내부 예약 또는 주문 신청 |

이 8개 명칭은 이번 사용자 요청의 최신 기준이다. 이전 용어 사전의 다른 이름 후보는 해당 8개에 대해 이 기준으로 통일한다. 나머지 10개 테이블은 명칭 변경하지 않는다.

## 2. 업무별 관계

아래는 **조회 이름의 대응 관계**이며 새로운 외래키 관계가 아니다. 실제 관계 및 필드는 [물리 ERD](database.md)를 기준으로 한다.

```mermaid
flowchart LR
    subgraph physical["기존 물리 테이블 — 18개 유지"]
        c[credentials]
        s[sessions]
        mr[member_requests]
        ma[member_audit]
        aa[ai_access]
        lc[live_call_reservations]
        ch[chats]
        sr[store_requests]
    end
    subgraph read["읽기 전용 뷰 — 8개"]
        cv[user_credentials]
        sv[user_sessions]
        mrv[membership_requests]
        mav[membership_audit_logs]
        aav[ai_user_permissions]
        lcv[ai_call_reservations]
        chv[chat_messages]
        srv[store_service_requests]
    end
    c --> cv
    s --> sv
    mr --> mrv
    ma --> mav
    aa --> aav
    lc --> lcv
    ch --> chv
    sr --> srv
```

## 3. 안전한 적용 및 재현

후보 앱 초기화에서 동일 트랜잭션으로 8개 뷰를 추가한다. 이미 존재하는 같은 정의는 유지하고, 다른 이름 충돌이나 정의 충돌이 있으면 트랜잭션을 취소하여 기존 SQL 객체를 덮어쓰지 않는다. 기존 앱 롤백은 뷰를 참조하지 않으므로 별도의 데이터 역이전이 필요하지 않다. 기존 SQL에 의한 정상 쓰기는 즉시 뷰에 반영된다.

시험은 제품 루트에서 승인된 클라우드 격리 환경의 합성 DB만 이용한다.

```bash
PYTHONPATH=src/backend python3 -m unittest discover -s tests -p test_readable_views.py -v
```

조회 대상의 구조를 확인하는 아래 예시는 임시 DB에서만 수행한다. 운영 행, 비밀번호 해시, 토큰 해시, 사용자 질문·답변, 감사 및 회원 정보는 발표나 외부 AI에 제공하지 않는다. 뷰는 접근 권한을 강제하는 보안 경계가 아니며 별도 웹 API로 공개하지 않는다.

```sql
SELECT name, type FROM sqlite_master
WHERE type IN ('table', 'view') AND name NOT LIKE 'sqlite_%'
ORDER BY type, name;
```

## 4. 평가·발표 연결

- S03/S05: 18개 물리 테이블과 8개 가상 조회 이름을 구분하여 설명한다. 데이터 복제 0, FK/인덱스 변경 0으로 기존 업무를 보존하는 이유를 설명한다.
- S09: 합성 데이터로 기존 행·물리 DDL 동일, 초기화 반복, 변경 사항 조회 반영, 충돌 시 취소를 재현한다. [시험 원본](../../tests/test_readable_views.py).
- 요구사항 추적의 기존 물리 테이블 및 API 이름은 유지한다. 업무 용어 사전의 8개 명칭과 이 문서를 연결한다.
- 읽기 전용 명칭 개선이지 실제 물리 이름 변경이나 신규 접근 권한 기능이 아니다. 키/인덱스를 포함하는 ERD는 원래 물리 테이블을 표시한다.

## 5. 물리 이름 변경은 별도 단계

실제 물리 테이블명을 변경할 경우 저장소 전체 SQL·테스트·DB 뷰·FK·인덱스·복구 호환을 검토하고, 최신 백업을 만든 뒤 복사본에서 정방향 및 역방향 마이그레이션과 기존 행 보존을 증명한다. 독립 시험·사용자 병합 승인·수동 배포 승인 이전에는 운영 DB에 적용하지 않는다. 이전 릴리스의 1회 독립 검증 생략은 이번에 상속하지 않는다.

후보 직접 시험: ChatGPT 클라우드 격리 환경, 5/5 PASS. 기존 DB의 물리 DDL/행 동일, 8개 뷰 조회 동일, 읽기 전용, 이전 SQL 쓰기 반영, 두 충돌 상황의 보존 및 취소 확인. 전체 GitHub CI·Codex Cloud 독립 검증 및 운영 적용은 별도 상태로 관리한다.

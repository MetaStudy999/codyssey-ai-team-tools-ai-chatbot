# B7-1 제4장. 데이터베이스 설계와 대화 저장

> 교안 V1.0 · 공식 요구사항 4.4 및 관련 4.5, 5, 6.2. SQLite 독립 실습 8/8 PASS. 실제 웹 인증·서비스 통합은 미검증.

[제3장](03-architecture-and-technology.md) · [미션 원문](../mission.md) · [실습](../labs/04-database-and-chat-storage.md)

## 학습 목표

- 관계형 DB와 SQLite의 특징 및 대안을 설명한다.
- 사용자·대화 관계, 공식 필수 추적 필드 및 외래 키를 설계한다.
- 데이터 접근 계층과 SQL 매개변수 및 트랜잭션을 구현한다.
- 사용자별 조회·시간대 변환·DB 확인 방법을 재현한다.

준비: Python의 sqlite3 표준 모듈, 제3장 요청 흐름 이해. 실제 사용자 정보·비밀번호·API 키는 사용하지 않는다.

## 4.1 관계형 DB·SQLite 권장 이유 및 대안

관계형 데이터베이스(Relational Database, RDB)는 행과 열의 테이블, 키와 관계를 이용해 데이터를 저장하고 조회한다. SQLite는 별도 DB 서버 프로세스 없이 파일 또는 메모리에서 사용할 수 있는 관계형 DB다. 공식 미션은 SQLite를 권장하며 특정 DB로 고정하지 않는다.

| 선택지 | 장점 | 한계 및 고려사항 |
|---|---|---|
| SQLite | 설치·백업·확인 절차가 단순 | 동시 쓰기와 다중 서버 배포 시 파일 공유·잠금 제약 |
| PostgreSQL 등 서버형 RDB | 다중 연결, 서버 관리 및 확장 옵션 | 운영·보안·백업 관리와 비용 증가 |

학습 서비스에서는 단순한 환경에서 공식 필수 데이터 저장과 사용자별 조회를 확인하는 데 SQLite가 적합하다. 트래픽 증가 한계는 실제 부하 시험 전 수치로 단정하지 않는다. 선택 근거는 팀 결정 및 실제 구현에서 확정한다.

## 4.2 사용자·대화 테이블과 ERD 및 필수 필드

개체 관계도(Entity Relationship Diagram, ERD)는 테이블의 키와 관계를 표시한다.

```mermaid
erDiagram
 USERS ||--o{ CHATS : owns
 USERS {
   integer id PK
   text name UK
 }
 CHATS {
   integer id PK
   integer user_id FK
   text created_at
   text question
   text answer
 }
```

| 필드 | 목적 |
|---|---|
| chats.user_id | 공식 사용자 식별 |
| chats.created_at | 공식 생성 시각 |
| chats.question | 공식 질문 |
| chats.answer | 공식 응답 |
| chats.id | 개별 대화 식별용 설계 필드 |

기본 키(Primary Key, PK)는 행을 식별하고 외래 키(Foreign Key, FK)는 존재하는 사용자를 참조한다. 관계는 한 사용자에 여러 대화가 연결되는 1:N이다. 이름의 UNIQUE는 학습 예제의 중복 방지 선택이다. 실제 회원가입용 비밀번호 해시 및 인증 정보는 제5장에서 안전하게 설계한다. create_demo_user는 교육용 데이터 생성 함수이며 실제 회원가입이 아니다.

SQLite는 연결마다 PRAGMA foreign_keys=ON을 적용한다. 사용자 ID·생성 시각·대화 ID의 복합 인덱스는 사용자별 시간순 조회 후보이다. 실제 인덱스 효과는 실행 계획 및 측정으로 확인해야 한다.

## 4.3 데이터 접근 계층·저장·조회·트랜잭션

데이터 접근 계층(Data Access Layer)은 SQL과 연결 처리를 웹 라우터에서 분리한다.

```mermaid
flowchart LR
 A[인증된 사용자] --> B[대화 서비스]
 B --> C[ChatStore]
 C --> D[(SQLite)]
 D --> C
 C --> B
```

SQL의 물음표 매개변수는 입력값을 SQL 명령 자체와 분리한다. 문자열 이어붙이기로 질문을 SQL 문장에 넣지 않는다. with self.db는 작업 성공 시 커밋(commit), 예외 발생 시 롤백(rollback)을 수행하는 트랜잭션 경계를 제공한다. 존재하지 않는 사용자의 저장은 FK 오류로 거부한다. 예외를 성공으로 표시하지 않는다.

본 장은 단일 연결 및 독립 시험을 대상으로 한다. FastAPI 통합에서는 요청 단위 연결 수명, 스레드 사용 정책, 잠금 대기와 실패 응답, 연결 종료를 별도로 설계한다. 서비스가 DB 저장 성공/실패 로그를 추적 ID와 연결하는 구현은 후속 운영 장에서 수행한다. 본 코드가 인증 또는 API 요청 자체를 검증한다고 간주하지 않는다.

## 4.4 사용자별 조회·DB 확인 가이드 및 시간대 처리

조회는 WHERE user_id = ?로 해당 사용자 데이터만 선택한다. 실제 서버에서는 이 값이 인증된 사용자에게서 도출되어야 한다. 클라이언트가 전달한 임의 ID를 신뢰하지 않는다. SQL 필터 시험은 실제 인증·인가 시험을 대체할 수 없다.

협정 세계시(Coordinated Universal Time, UTC)를 저장 기준 후보로 정하고 표시 시 사용자 시간대로 변환한다. 시간대 없는 datetime은 모호하므로 이 예제에서는 거부한다. UTC로 정규화한 고정 형식 문자열 및 id를 이용하여 시간순 정렬한다. 예: 한국 시간 2026-01-02 01:00은 UTC 2026-01-01 16:00이다.

공식 DB 확인 가이드는 API·화면 또는 확인용 SQL/스크립트 중 하나 이상을 제공해야 한다. 이 장은 독립 시험 및 가상 데이터의 읽기 가이드를 제공한다. 실제 서비스의 인증된 조회 API와 배포 DB는 후속 장에서 구현한다.

## 평가 연결

[B7-1-E04](../evaluation/EVALUATION_GUIDE.md#b7-1-e04) · [B7-1-E06](../evaluation/EVALUATION_GUIDE.md#b7-1-e06) · [B7-1-E18](../evaluation/EVALUATION_GUIDE.md#b7-1-e18) · [B7-1-E19](../evaluation/EVALUATION_GUIDE.md#b7-1-e19) · [B7-1-E41](../evaluation/EVALUATION_GUIDE.md#b7-1-e41) · [B7-1-E46](../evaluation/EVALUATION_GUIDE.md#b7-1-e46) · [B7-1-E47](../evaluation/EVALUATION_GUIDE.md#b7-1-e47)

E04 기술 대안, E06 확장 한계, E18/E19 저장 실패, E41 책임 분리, E46 요청 흐름, E47 시간대. 근거 후보는 스키마, 코드, 독립 시험 및 실제 사용자 재현 결과다. [추적표](../evaluation/traceability.md)는 원문 및 상태를 유지한다.

## 이해 확인

1. SQLite가 공식 필수인가? — 권장이다.
2. 사용자와 대화 관계는? — 1:N이다.
3. FK 오류가 발생하면? — 저장 실패 및 롤백 여부를 검증한다.
4. 사용자 ID만 전달하면 인증인가? — 아니다. 서버가 인증 주체를 확인해야 한다.
5. UTC 저장의 장점은? — 서로 다른 시간대의 기록을 일관된 기준으로 비교할 수 있다.

## 다음 장

제5장. 회원가입·로그인 및 접근 제어. DB 예제의 실제 시험과 인증·인가 경계 차이를 설명한다.

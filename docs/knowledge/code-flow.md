# 입문자용 코드 흐름 및 업무 규칙

[지식 지도](README.md) · [데이터 사전](database.md) · [소스 안내](../../src/README.md)

## 1. 상담 입력부터 저장까지

```mermaid
flowchart TD
  U[화면 chat.js 또는 business.js] --> A[app.chat: 입력과 인증]
  A --> L[load_chat: 범위·기존 제출·최근 문맥]
  L --> R{이미 저장된 제출?}
  R -->|같은 질문/범위| S[저장 답변 반환]
  R -->|다른 질문/범위| C[409 충돌]
  R -->|새 제출| B[실제 AI라면 호출 한도 예약]
  B --> P[provider: 외부 통신 또는 mock]
  P -->|오류| E[오류 반환: 대화 미저장]
  P -->|성공| W[save_chat: 인증·권한 재검사]
  W --> D[ChatStore.save: 대화·공유·제출 매핑을 함께 저장]
  D --> S
```

| 실제 위치와 함수 | 입력 | 결과와 책임 |
|---|---|---|
| [app.py](../../src/backend/chatbot/app.py) authenticate | 토큰 | 사용자 ID 또는 인증 실패 |
| app.py load_chat | 사용자, 제출 ID, 매장 | 기존 성공 대화 또는 권한 범위의 최근 문맥 |
| [store.py](../../src/backend/chatbot/store.py) reserve_live_call | DB 경로, 사용자, 한도 | True=예약, False=한도 부족, None=권한 부족. 실패/시간 초과도 한도 차감 |
| [provider.py](../../src/backend/chatbot/provider.py) AsyncProvider | 질문, 최근 문맥, 매장 문맥 | 응답 또는 제공자 오류; DB 쓰기 트랜잭션을 붙잡지 않는다 |
| app.py save_chat | 토큰, 사용자, 질문/답변, 제출/매장 ID | 권한 재검사 후 한 트랜잭션으로 저장 |
| store.py find_submission | 사용자 ID, 제출 ID | 해당 사용자 소유의 성공 대화만. 잘못 연결된 교차 계정 행은 반환하지 않음 |

제출 ID는 성공 저장 이후 재사용된다. 현재 단일 프로세스 내 진행 중 사용자 확인만 존재한다. 외부 AI 응답 후 DB 저장 실패 또는 프로세스 종료 후 재전송은 재호출 가능성이 있다. 분산 잠금·영속 요청 상태 추가는 API 재시도 정책, 개인정보, 비용 및 운영 데이터 이전 관문이 먼저 충족되어야 하므로 이번 후보의 변경 범위 밖이다.

## 2. 회원 신청·승인

[MembershipApplicationRow, can_decide, decide](../../src/backend/chatbot/membership.py)에서 신청자의 ID, 요청 역할, 매장, 신청 상태를 이름으로 읽는다. 고객은 해당 매장 점주, 점주는 시스템 관리자, 시스템 관리자는 최고관리자 승인 대상이다. 자기 승인 불가. 가입 승인과 AI 사용 승인은 별개다. 기존 가입 API·응답·테이블 이름은 유지한다.

## 3. 예약·주문 상태 머신

```mermaid
stateDiagram-v2
  [*] --> pending
  pending --> accepted: 점주 승인
  pending --> rejected: 점주 거절
  pending --> cancelled: 고객 취소
  accepted --> completed: 점주 완료
  accepted --> cancelled: 점주 취소
```

[can_transition_owner_request](../../src/backend/chatbot/business.py)는 점주가 허용된 상태 전이만 처리하도록 한다. 같은 상태 재요청은 기존 결과를 반환한다. 고객 취소는 별도 권한 경로다. 상태가 종료된 후 새로운 요청으로 되돌리지 않는다.

## 4. 신규 개발자를 위한 확인 순서

1. 화면의 URL과 [서버 OpenAPI 목록](../../src/backend/chatbot/api_catalog.py)을 확인한다.
2. 위 함수에서 인증 → 업무 규칙 → 데이터 접근 순서를 따라간다.
3. [데이터 사전](database.md)에서 테이블 관계·수명·권한을 확인한다.
4. [시험](../../tests/)에서 정상·오류·권한·회귀 시나리오를 재현한다. 실제 운영 DB 대신 합성 데이터를 사용한다.

# B7-1 사람·AI 공통 지식 탐색 안내 V1.0.0

- 기준일: 2026-12-15 (KST)
- 기준 제품 소스: [c6ea5984](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/commit/c6ea5984cf9f3cf745ee91aeef333926461d3230), 제품 브랜치 `mission/b7-1-dev-20261212-01`.
- 설계 기준: [통합 설계 표준 V1.3.0](../engineering-design-standard.md) · [단계별 개선 계획](../engineering-improvement-plan.md).
- 범위: 대표 9개 업무 흐름의 코드·API·DB·시험 파일·평가·발표 관계를 읽기 전용으로 연결한 초기 인덱스. 이 문서는 제품 실행·운영 DB·시험 PASS·모든 업무의 전수 분석을 증명하지 않는다.

## 0. KP 개선 후보에서 바로 찾기

- [백엔드 입문자 개발 표준 및 BP01~BP10 개선 지도](backend-readability.md): 설명·함수·DB·API·시험·발표를 연결한다.

- [현재 데이터 사전·ERD](database.md): 18개 SQL 테이블과 관계, 통합 여부 판단.
- [코드 흐름](code-flow.md): 실제 src 경로 및 주요 함수의 입력·출력·책임.
- [구조화된 현재 후보 경로](traceability.yaml): 아래 표의 기준 커밋 링크는 과거 비교용으로 유지한다.
- [실행 결과 및 미검증 목록](../engineering-improvement-execution.md).

## 1. 사람과 AI의 탐색 순서

1. [공통 업무 용어 사전](glossary.md)에서 업무·테이블·상태·ID의 의미와 후보 명칭을 확인한다.
2. 아래 지식 ID를 선택하고 [구조화 관계 파일](traceability.yaml)의 해당 ID에서 업무 규칙·API·기준 제품의 함수·테이블·시험 파일을 확인한다.
3. 기준 버전의 소스와 [실제 제품 기술 문서](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/docs/service.md)·업무 문서에서 세부 규칙을 확인한다. 기준 커밋의 기술 문서는 과거 기록이며, [현재 서비스 문서](../service.md)에서 DB·세션 설명을 정정했다.
4. [공식 미션](../mission.md)·[평가 원문](../evaluation/criteria.md)·[제품 추적표](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/docs/evaluation/traceability.md)·[기존 15장 교안/실습](../../README.md#13-장별-따라하기)과 연결한다.
5. [평가·발표 통합 안내](../presentation/README.md)에서 EVAL ID별 답변·시연·슬라이드 연결을 확인한다. 새로운 실행증거 없이 기존 자료를 최신 PASS로 바꾸지 않는다.

## 2. 대표 업무 관계

| 지식 ID | 업무 | 실제 함수(일부) | 관련 테이블 | 평가·슬라이드 |
|---|---|---|---|---|
| KN01 | 회원 가입 및 승인 | [register](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/chatbot/app.py) · [apply_signup](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/chatbot/membership.py) · [can_decide](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/chatbot/membership.py) | `users`, `credentials`, `member_accounts`, `member_requests`, `member_audit`, `stores` | B7-1-E21, B7-1-E23 / S04 |
| KN02 | 인증·세션과 로그인 유지 | [Auth.login](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/chatbot/auth.py) · [Auth.require_user](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/chatbot/auth.py) · [browser_session](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/chatbot/browser_sessions.py) | `users`, `credentials`, `sessions`, `browser_sessions`, `member_accounts` | B7-1-E21, B7-1-E22, B7-1-E24 / S04 |
| KN03 | 개인·매장 AI 상담 및 저장 | [chat](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/chatbot/app.py) · [load_chat](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/chatbot/app.py) · [save_chat](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/chatbot/app.py) | `chats`, `chat_submissions`, `store_chat_context`, `member_accounts`, `store_catalogs` | B7-1-E01, B7-1-E02, B7-1-E28, B7-1-E43, B7-1-E44 / S01, S05, S06 |
| KN04 | AI 사용 권한·호출 한도 | [approval](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/chatbot/app.py) · [admin_limit](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/chatbot/app.py) · [reserve_live_call](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/chatbot/store.py) | `ai_access`, `ai_admin_limit`, `live_call_reservations`, `member_accounts` | B7-1-E10, B7-1-E11, B7-1-E12, B7-1-E13, B7-1-E44 / S06, S07 |
| KN05 | 매장·카탈로그 관리 | [shop_for_owner](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/chatbot/shops.py) · [get_catalog](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/chatbot/business.py) · [public_catalog](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/chatbot/business.py) | `stores`, `store_catalogs`, `member_accounts` | B7-1-E21, B7-1-E30, B7-1-E43 / S04, S05, S06 |
| KN06 | 예약·주문 접수 및 상태 관리 | [create_request](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/chatbot/business.py) · [cancel_request](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/chatbot/business.py) · [transition_request](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/chatbot/business.py) | `store_requests`, `store_catalogs`, `stores`, `member_accounts` | B7-1-E21, B7-1-E28, B7-1-E30 / S04, S05 |
| KN07 | 운영 로그·장애 및 응답 처리 | [event](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/chatbot/app.py) · [record_request](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/chatbot/app.py) · [db_error](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/chatbot/app.py) | `chats`, `live_call_reservations` | B7-1-E10, B7-1-E15, B7-1-E16, B7-1-E17, B7-1-E18, B7-1-E19, B7-1-E20 / S07, S09 |
| KN08 | API 명세 및 관리자 조회 | [build_catalog](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/chatbot/api_catalog.py) · [catalog](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/chatbot/api_catalog.py) · [admin_overview](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/chatbot/admin_overview.py) | `users`, `member_accounts`, `stores`, `chats`, `store_requests`, `live_call_reservations` | B7-1-E39, B7-1-E40, B7-1-E41, B7-1-E42, B7-1-E46 / S03, S08, S09 |
| KN09 | 기존 계정 호환·회원 설정 및 보호된 초기 관리자 | [initialize_members](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/chatbot/membership.py) · [enable_members](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/chatbot/membership.py) · [claim](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/chatbot/app.py) | `admin_owner`, `member_settings`, `member_accounts`, `users`, `stores` | B7-1-E21, B7-1-E23, B7-1-E41 / S04, S08 |

이 9개 업무는 18개 테이블 정의 모두와 연결된다. 구조화 파일에는 API와 관련 함수/테스트·업무 문서 참조를 더 상세히 기록했다. 업무 간 테이블은 여러 곳에서 함께 쓰일 수 있으나 테이블 책임이나 데이터 원본을 복제하라는 의미가 아니다. 해당 시험 파일의 존재만 확인했으며 이번에 실행하지 않았다.

## 3. 지식 정보의 원본 및 갱신

| 종류 | 원본 | 이 지식 인덱스의 역할 |
|---|---|---|
| 스키마·관계 | [store.py](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/chatbot/store.py), 실제 DB 정의(승인된 환경에서 확인) | 테이블 이름과 업무 ID 연결 |
| API 계약 | [app.py](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/c6ea5984cf9f3cf745ee91aeef333926461d3230/chatbot/app.py), 실제 OpenAPI와 업무 모듈 | 메서드·경로 참조 |
| 업무 규칙 | 현재 코드·요구사항 및 승인된 정책 | 짧은 설명·관련 함수·문서 참조 |
| 실제 시험·증거 | [제품 tests/](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/tree/c6ea5984cf9f3cf745ee91aeef333926461d3230/tests) · [제품 증거](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/tree/c6ea5984cf9f3cf745ee91aeef333926461d3230/docs/evidence) · [하네스 기록](../../harness/RECORDS.md) | 관련 시험 파일 탐색, 실제 실행 증거는 별도 링크 |
| 평가·발표 | 추적표·기존 평가 문서 및 [통합 발표 안내](../presentation/README.md) | 의미 있는 평가 ID와 슬라이드 ID 연결 |

- 고정된 기준 SHA의 참조는 이후에도 역사적 지식으로 유지한다. 새로운 제품 커밋이 승인되면 실제 코드·API·DB·시험에 맞춰 관계를 갱신하고 관련 증거를 재검증하거나 STALE로 표시한다.
- YAML의 `file`, `symbol`, `api`, `tables`, `test_files` 및 평가 ID는 기준 제품의 실제 경로·정의와 연결된다. `proposed_slide_ids`는 main의 발표 구성안에 대응하며 실제 제작된 PPTX를 의미하지 않는다.
- 지식 ID(KN01~KN09)는 내부 탐색 ID이다. 공식 평가 ID·기존 하네스 ID·기존 65개 방법론 또는 팀 배정 수에 합산하지 않는다.
- 이름 변경이나 구조 이동을 실행할 때는 해당 지식 ID를 보존하고 새 경로·기호·이전/이후 버전·회귀 근거를 함께 갱신한다. 필요한 경우 스키마·OpenAPI·코드의 자동 추출 및 참조 검사를 검토하지만 이 자료의 작성만으로 새 자동 검증 도구가 구현된 것은 아니다.
- 고객 실데이터나 개인정보, 세션 토큰, 비밀번호 해시, AI 키, 운영 백업 데이터는 지식 자료에 넣지 않는다. 예제와 실제 관측 근거를 구분한다.

**상태:** 초기 지식 연결 자료 작성 완료. 제품 변경, 운영 DB 확인, 새 시험 및 독립 검증은 미수행이다.

# B7-1 실전 평가 현장 안내

**최신 평가자 입장:** [사진 기준 22문항 대응 및 증거](b71-22-item-readiness-20261217.md) · [실제 서비스](https://b7-1-chatbot-staging.up.railway.app/) · [기준 제품 PR #39](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/39). 아래 47개 내부 질문의 초안·당시 상태를 별도 이력으로 보존한다.

공식 ID로 검색하여 핵심 답변 → 기술 설명 → 근거 → 재현 → 심화 순으로 확인한다. 실제 근거 없는 항목은 미검증이라고 답한다. 주·하위 질문 47개는 내부 추적 단위이며 공식 배점은 아니다.

[공식 평가](criteria.md) · [추적표](traceability.md) · [47개 제품 답변·재현](product-review.md). 현재 제품은 로컬 모의 AI와 임시 SQLite로 실행하고 검증했다. 아래 답변과 상태는 제품 구현 전 사전 설계 기록이다.

**DB 평가 추가 설명 자료:** [ERD 평가 발표 목차 25개](../presentation/erd-evaluation-outline.md) · [25개 항목 상세 평가 설명서](../presentation/erd-evaluation-guide.md) · [상세 ERD 및 데이터 사전](../knowledge/database.md). 공식 평가 문항과 구분한다.

## 사전 점검

Python/FastAPI 실제 버전·실행 진입점·커밋·테스트 계정·DB·AI 모의 대역 확인. 운영 DB·비밀·실사용자 데이터 사용 금지. 실제 AI 호출·배포·부하 시험은 승인·비용·환경 조건 확인 후 진행. 외부 URL 및 제품 PR은 확인되었고, 실제 팀원별 기여와 최신 고객 실응답은 22문항 대응 문서에서 별도 관리한다.
코드/증거 검색 10초, 재현 시작 30초는 자체 훈련 목표이다. 실제 API/배포 대기시간은 별도. 실패 시 요청 ID 및 로그 보존, 테스트 서비스 복구. 실제 확보한 대체 캡처만 사용한다.

[학습자 모의 평가·재현 체크리스트](learner-rehearsal.md) · [발표 슬라이드](../presentation/slides.md) · [외부 검증 절차](external-verification.md) · [기존 체크리스트](checklist.md) · [기존 모의 평가 계획](rehearsal.md)

## B7-1-E01

**공식 질의:** 우리 서비스는 어떤 문제를 해결하는 서비스인가?

**핵심 답변 초안:** 로그인 사용자가 웹에서 질문하고 이전 대화의 문맥을 유지하며 AI 응답을 받는 서비스가 목표다. 구체적 문제와 대상 사용자는 팀 기획에서 확정한다.

**학습:** 1장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R01 / B7-1-T01

[answers](answers.md#b7-1-e01) · [explanations](explanations.md#b7-1-e01) · [evidence](evidence.md#b7-1-e01) · [reproduction](reproduction.md#b7-1-e01) · [expert-qa](expert-qa.md#b7-1-e01)

**상태:** DRAFTED / NOT_VERIFIED.

## B7-1-E02

**공식 질의:** 사용자는 우리 서비스를 통해 어떤 가치를 얻는가?

**핵심 답변 초안:** 웹에서 질문하고 바로 응답을 얻으며 자신의 대화 이력을 조회할 수 있다는 가치가 목표다. 시간 절감 등의 실제 효과는 측정 후 주장한다.

**학습:** 1·9장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R01 / B7-1-T01

[answers](answers.md#b7-1-e02) · [explanations](explanations.md#b7-1-e02) · [evidence](evidence.md#b7-1-e02) · [reproduction](reproduction.md#b7-1-e02) · [expert-qa](expert-qa.md#b7-1-e02)

**상태:** DRAFTED / NOT_VERIFIED.

## B7-1-E03

**공식 질의:** 현재 기술 스택을 선택한 합리적인 근거가 있는가?

**핵심 답변 초안:** Python/FastAPI는 공식 요구이고 SQLite는 권장이다. FastAPI의 요청 검증·API 문서화와 SQLite의 단순 운영은 선택 근거 후보이며 실제 스택은 팀 결정 후 기록한다.

**학습:** 2·3장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R02 / B7-1-T02; B7-1-R11 / B7-1-T11

[answers](answers.md#b7-1-e03) · [explanations](explanations.md#b7-1-e03) · [evidence](evidence.md#b7-1-e03) · [reproduction](reproduction.md#b7-1-e03) · [expert-qa](expert-qa.md#b7-1-e03)

**상태:** DRAFTED / NOT_VERIFIED.

## B7-1-E04

**공식 질의:** 다른 대안과 비교했을 때 현재 기술을 선택한 이유는 무엇인가?

**핵심 답변 초안:** Flask 등 대안과 FastAPI의 요청 검증·비동기 지원을, SQLite와 서버형 DB의 운영 복잡도·동시 쓰기 특성을 비교한다. 선택 이유는 실제 요구에 근거한다.

**학습:** 3·4·6장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R02 / B7-1-T02; B7-1-R11 / B7-1-T11

[answers](answers.md#b7-1-e04) · [explanations](explanations.md#b7-1-e04) · [evidence](evidence.md#b7-1-e04) · [reproduction](reproduction.md#b7-1-e04) · [expert-qa](expert-qa.md#b7-1-e04)

**상태:** DRAFTED / NOT_VERIFIED.

## B7-1-E05

**공식 질의:** 현재 코드 및 시스템 구조는 사용자 증가를 감당할 수 있는가?

**핵심 답변 초안:** 확장성은 현재 코드, DB·AI API·배포 자원에 따라 달라진다. 부하 시험으로 동시 사용자 증가에 따른 지연·오류·처리량을 확인해야 한다.

**학습:** 3·12·13장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R03 / B7-1-T03; B7-1-R05 / B7-1-T05; B7-1-R06 / B7-1-T06; B7-1-R09 / B7-1-T09; B7-1-R11 / B7-1-T11

[answers](answers.md#b7-1-e05) · [explanations](explanations.md#b7-1-e05) · [evidence](evidence.md#b7-1-e05) · [reproduction](reproduction.md#b7-1-e05) · [expert-qa](expert-qa.md#b7-1-e05)

**상태:** DRAFTED / NOT_VERIFIED.

## B7-1-E06

**공식 질의:** 감당하기 어려워지는 지점은 어디인가?

**핵심 답변 초안:** AI 호출 지연/한도, DB 쓰기 경합, 서버 워커와 연결 수가 병목 후보이다. 측정으로 가장 큰 병목을 식별한다.

**학습:** 4·7·8·13장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R05 / B7-1-T05; B7-1-R06 / B7-1-T06; B7-1-R09 / B7-1-T09; B7-1-R11 / B7-1-T11

[answers](answers.md#b7-1-e06) · [explanations](explanations.md#b7-1-e06) · [evidence](evidence.md#b7-1-e06) · [reproduction](reproduction.md#b7-1-e06) · [expert-qa](expert-qa.md#b7-1-e06)

**상태:** DRAFTED / NOT_VERIFIED.

## B7-1-E07

**공식 질의:** 한계에 도달했을 때 어떤 구조로 확장하거나 변경할 수 있는가?

**핵심 답변 초안:** 병목에 따라 워커/인스턴스 확장, 로드밸런서, 공유 데이터 저장소, 요청 제한을 검토한다. SQLite 사용 시 동시 쓰기·공유 방식의 제약을 고려한다.

**학습:** 3·13장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R05 / B7-1-T05; B7-1-R06 / B7-1-T06; B7-1-R09 / B7-1-T09; B7-1-R11 / B7-1-T11

[answers](answers.md#b7-1-e07) · [explanations](explanations.md#b7-1-e07) · [evidence](evidence.md#b7-1-e07) · [reproduction](reproduction.md#b7-1-e07) · [expert-qa](expert-qa.md#b7-1-e07)

**상태:** DRAFTED / NOT_VERIFIED.

## B7-1-E08

**공식 질의:** 캐시정책이 적절하게 설정되어 있는가?

**핵심 답변 초안:** 정적 파일은 버전 기반 캐시를 고려하고 사용자별 민감 대화·인증 응답은 캐시 누출 방지 정책을 적용한다. 실제 헤더 설정은 확인 후 답한다.

**학습:** 9·11·13장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R03 / B7-1-T03; B7-1-R09 / B7-1-T09

[answers](answers.md#b7-1-e08) · [explanations](explanations.md#b7-1-e08) · [evidence](evidence.md#b7-1-e08) · [reproduction](reproduction.md#b7-1-e08) · [expert-qa](expert-qa.md#b7-1-e08)

**상태:** DRAFTED / NOT_VERIFIED.

## B7-1-E09

**공식 질의:** 배포시 사용자가 예전 캐시된 페이지를 보고 있다면 어떻게 무효화 할 수 있을까?

**핵심 답변 초안:** 버전/콘텐츠 해시가 포함된 정적 파일 이름과 HTML 재검증 정책으로 이전 리소스 문제를 줄이고, CDN 사용 시 필요한 무효화를 고려한다.

**학습:** 9·13장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R03 / B7-1-T03; B7-1-R09 / B7-1-T09

[answers](answers.md#b7-1-e09) · [explanations](explanations.md#b7-1-e09) · [evidence](evidence.md#b7-1-e09) · [reproduction](reproduction.md#b7-1-e09) · [expert-qa](expert-qa.md#b7-1-e09)

**상태:** DRAFTED / NOT_VERIFIED.

## B7-1-E10

**공식 질의:** 외부 서비스(AI API 등)에 장애가 발생하면 우리 서비스는 어떻게 동작하는가?

**핵심 답변 초안:** AI API 실패를 예외로 처리하여 사용자에게 오류를 안내하고 서버는 계속 동작하도록 설계한다. 실패 원인을 요청 ID와 로그로 추적한다.

**학습:** 7·8·10장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R05 / B7-1-T05; B7-1-R07 / B7-1-T07; B7-1-R08 / B7-1-T08

[answers](answers.md#b7-1-e10) · [explanations](explanations.md#b7-1-e10) · [evidence](evidence.md#b7-1-e10) · [reproduction](reproduction.md#b7-1-e10) · [expert-qa](expert-qa.md#b7-1-e10)

**상태:** DRAFTED / NOT_VERIFIED.

## B7-1-E11

**공식 질의:** `429 Too Many Requests`가 발생하면 어떻게 처리하는가?

**핵심 답변 초안:** 429는 요청 한도 초과다. Retry-After가 있으면 존중하고 제한된 재시도·대기·사용자 안내를 검토한다. 무제한 재시도는 피한다.

**학습:** 8·10장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R05 / B7-1-T05; B7-1-R07 / B7-1-T07; B7-1-R08 / B7-1-T08

[answers](answers.md#b7-1-e11) · [explanations](explanations.md#b7-1-e11) · [evidence](evidence.md#b7-1-e11) · [reproduction](reproduction.md#b7-1-e11) · [expert-qa](expert-qa.md#b7-1-e11)

**상태:** DRAFTED / NOT_VERIFIED.

## B7-1-E12

**공식 질의:** 외부 서비스가 응답하지 않으면 얼마나 기다린 후 요청을 중단하는가?

**핵심 답변 초안:** 타임아웃은 외부 요청의 최대 대기 제한이다. 정확한 시간 값은 팀이 선택하고 실제 설정과 측정 결과를 근거로 답한다.

**학습:** 7·8장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R05 / B7-1-T05; B7-1-R07 / B7-1-T07; B7-1-R08 / B7-1-T08

[answers](answers.md#b7-1-e12) · [explanations](explanations.md#b7-1-e12) · [evidence](evidence.md#b7-1-e12) · [reproduction](reproduction.md#b7-1-e12) · [expert-qa](expert-qa.md#b7-1-e12)

**상태:** DRAFTED / NOT_VERIFIED.

## B7-1-E13

**공식 질의:** Timeout, Retry, Fallback 정책은 어떻게 구성되어 있는가?

**핵심 답변 초안:** Timeout은 대기 상한, Retry는 제한된 재시도, Fallback은 대체 안내/처리다. 실제 구현 범위와 설정값은 미정이며 중복 요청과 비용을 고려한다.

**학습:** 8장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R05 / B7-1-T05; B7-1-R07 / B7-1-T07; B7-1-R08 / B7-1-T08

[answers](answers.md#b7-1-e13) · [explanations](explanations.md#b7-1-e13) · [evidence](evidence.md#b7-1-e13) · [reproduction](reproduction.md#b7-1-e13) · [expert-qa](expert-qa.md#b7-1-e13)

**상태:** DRAFTED / NOT_VERIFIED.

## B7-1-E14

**공식 질의:** 다른 외부서비스로 쉽게 교체가 가능한 구조인가?

**핵심 답변 초안:** AI 제공자 호출을 인터페이스 또는 어댑터로 분리하면 교체 시 웹·DB 로직의 변경을 줄일 수 있다. 실제 채택 여부는 코드 확인 후 답한다.

**학습:** 3·7장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R05 / B7-1-T05; B7-1-R11 / B7-1-T11

[answers](answers.md#b7-1-e14) · [explanations](explanations.md#b7-1-e14) · [evidence](evidence.md#b7-1-e14) · [reproduction](reproduction.md#b7-1-e14) · [expert-qa](expert-qa.md#b7-1-e14)

**상태:** DRAFTED / NOT_VERIFIED.

## B7-1-E15

**공식 질의:** 서비스 장애가 발생했을 때 로그를 기반으로 원인을 파악하고 복구할 수 있는가?

**핵심 답변 초안:** 요청 수신→AI 호출→응답 또는 실패→DB 저장 이벤트를 요청 ID로 연결하여 실패 지점을 찾는다.

**학습:** 8·10장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R07 / B7-1-T07; B7-1-R08 / B7-1-T08

[answers](answers.md#b7-1-e15) · [explanations](explanations.md#b7-1-e15) · [evidence](evidence.md#b7-1-e15) · [reproduction](reproduction.md#b7-1-e15) · [expert-qa](expert-qa.md#b7-1-e15)

**상태:** DRAFTED / NOT_VERIFIED.

## B7-1-E16

**공식 질의:** 로그는 어디에, 어떤 형식으로 저장하는가?

**핵심 답변 초안:** 로그 저장 위치와 형식은 실제 배포 방식에 따라 정한다. 구조화 로그 또는 일관된 텍스트 형식에 시간·이벤트·요청 ID를 기록한다.

**학습:** 10장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R07 / B7-1-T07; B7-1-R08 / B7-1-T08

[answers](answers.md#b7-1-e16) · [explanations](explanations.md#b7-1-e16) · [evidence](evidence.md#b7-1-e16) · [reproduction](reproduction.md#b7-1-e16) · [expert-qa](expert-qa.md#b7-1-e16)

**상태:** DRAFTED / NOT_VERIFIED.

## B7-1-E17

**공식 질의:** 어떤 수준의 로그를 남겨야 하는가?

**핵심 답변 초안:** INFO는 주요 흐름, WARNING은 비정상 징후, ERROR는 처리 실패 중심으로 구분하고 DEBUG는 제한적으로 사용한다. 실제 로그 레벨 설정을 확인한다.

**학습:** 10·11장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R07 / B7-1-T07; B7-1-R08 / B7-1-T08

[answers](answers.md#b7-1-e17) · [explanations](explanations.md#b7-1-e17) · [evidence](evidence.md#b7-1-e17) · [reproduction](reproduction.md#b7-1-e17) · [expert-qa](expert-qa.md#b7-1-e17)

**상태:** DRAFTED / NOT_VERIFIED.

## B7-1-E18

**공식 질의:** DB 또는 백엔드 서버에 장애가 발생하면 서비스는 어떻게 동작하는가?

**핵심 답변 초안:** DB 오류는 저장 실패로 기록하고 성공처럼 표시하지 않는다. 백엔드 장애 시 사용자 안내·상태 감지와 복구가 필요하다. 실제 동작은 시험으로 확인한다.

**학습:** 4·8·10장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R06 / B7-1-T06; B7-1-R07 / B7-1-T07; B7-1-R08 / B7-1-T08

[answers](answers.md#b7-1-e18) · [explanations](explanations.md#b7-1-e18) · [evidence](evidence.md#b7-1-e18) · [reproduction](reproduction.md#b7-1-e18) · [expert-qa](expert-qa.md#b7-1-e18)

**상태:** DRAFTED / NOT_VERIFIED.

## B7-1-E19

**공식 질의:** DB 또는 서버에 장애가 발생할 수 있는 주요 원인은 무엇인가?

**핵심 답변 초안:** DB 잠금·디스크/연결 부족·권한 오류와 백엔드 프로세스 종료·자원 고갈·설정 오류가 원인 후보이다.

**학습:** 4·10·13장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R06 / B7-1-T06; B7-1-R07 / B7-1-T07; B7-1-R08 / B7-1-T08

[answers](answers.md#b7-1-e19) · [explanations](explanations.md#b7-1-e19) · [evidence](evidence.md#b7-1-e19) · [reproduction](reproduction.md#b7-1-e19) · [expert-qa](expert-qa.md#b7-1-e19)

**상태:** DRAFTED / NOT_VERIFIED.

## B7-1-E20

**공식 질의:** 장애 발생 후 어떻게 감지하고 복구하는가?

**핵심 답변 초안:** 상태 점검과 로그/지표로 장애를 감지하고 증거를 보존한 뒤 원인을 해결하고 정상 요청·DB 저장으로 복구를 확인한다.

**학습:** 10·12·13장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R06 / B7-1-T06; B7-1-R07 / B7-1-T07; B7-1-R08 / B7-1-T08

[answers](answers.md#b7-1-e20) · [explanations](explanations.md#b7-1-e20) · [evidence](evidence.md#b7-1-e20) · [reproduction](reproduction.md#b7-1-e20) · [expert-qa](expert-qa.md#b7-1-e20)

**상태:** DRAFTED / NOT_VERIFIED.

## B7-1-E21

**공식 질의:** 인증(Authentication)과 인가(Authorization)는 어떻게 처리하는가?

**핵심 답변 초안:** 인증은 사용자가 누구인지 확인하고, 인가는 해당 사용자가 요청한 자원에 접근할 권한이 있는지 확인한다. 로그인과 서버 측 사용자별 접근 제어가 필수다.

**학습:** 5·6·11장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R04 / B7-1-T04; B7-1-R10 / B7-1-T10

[answers](answers.md#b7-1-e21) · [explanations](explanations.md#b7-1-e21) · [evidence](evidence.md#b7-1-e21) · [reproduction](reproduction.md#b7-1-e21) · [expert-qa](expert-qa.md#b7-1-e21)

**상태:** DRAFTED / NOT_VERIFIED.

## B7-1-E22

**공식 질의:** 동일한 사용자가 여러 기기에서 동시에 접속하면 어떻게 처리하는가?

**핵심 답변 초안:** 여러 기기 로그인 허용/제한은 팀 정책이다. 세션별 식별 및 만료·폐기, 사용자 단위 자원 권한을 일관되게 관리하는 방안을 고려한다.

**학습:** 5·11장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R04 / B7-1-T04; B7-1-R10 / B7-1-T10

[answers](answers.md#b7-1-e22) · [explanations](explanations.md#b7-1-e22) · [evidence](evidence.md#b7-1-e22) · [reproduction](reproduction.md#b7-1-e22) · [expert-qa](expert-qa.md#b7-1-e22)

**상태:** DRAFTED / NOT_VERIFIED.

## B7-1-E23

**공식 질의:** 악의적인 사용자 입력은 어떻게 검증하고 차단하는가?

**핵심 답변 초안:** 서버에서 입력 길이·빈 값·형식을 검증하고 DB는 매개변수 바인딩, 화면은 안전한 출력 처리 등 맥락별 방어를 적용한다. 실제 적용 항목을 확인한다.

**학습:** 6·9·11장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R03 / B7-1-T03; B7-1-R04 / B7-1-T04; B7-1-R07 / B7-1-T07; B7-1-R10 / B7-1-T10

[answers](answers.md#b7-1-e23) · [explanations](explanations.md#b7-1-e23) · [evidence](evidence.md#b7-1-e23) · [reproduction](reproduction.md#b7-1-e23) · [expert-qa](expert-qa.md#b7-1-e23)

**상태:** DRAFTED / NOT_VERIFIED.

## B7-1-E24

**공식 질의:** 쿠키가 위변조되면 어떻게 탐지하고 대응하는가?

**핵심 답변 초안:** 쿠키 기반 인증을 선택했다면 서버 서명 또는 세션 ID 유효성 검증으로 변조된 값을 거부한다. HttpOnly·Secure·SameSite 등은 인증 방식에 따라 검토한다.

**학습:** 5·11장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R04 / B7-1-T04; B7-1-R10 / B7-1-T10

[answers](answers.md#b7-1-e24) · [explanations](explanations.md#b7-1-e24) · [evidence](evidence.md#b7-1-e24) · [reproduction](reproduction.md#b7-1-e24) · [expert-qa](expert-qa.md#b7-1-e24)

**상태:** DRAFTED / NOT_VERIFIED.

## B7-1-E25

**공식 질의:** 응답 시간이 길어질 경우 사용자에게 진행 상태를 어떻게 안내하는가?

**핵심 답변 초안:** 응답 지연 시 진행 표시와 요청 중 상태를 보여주고 중복 제출 방지·취소/오류 안내를 고려한다. 실제 UI 동작을 확인한다.

**학습:** 8·9장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R03 / B7-1-T03; B7-1-R05 / B7-1-T05; B7-1-R07 / B7-1-T07

[answers](answers.md#b7-1-e25) · [explanations](explanations.md#b7-1-e25) · [evidence](evidence.md#b7-1-e25) · [reproduction](reproduction.md#b7-1-e25) · [expert-qa](expert-qa.md#b7-1-e25)

**상태:** DRAFTED / NOT_VERIFIED.

## B7-1-E26

**공식 질의:** 오류가 발생했을 때 사용자에게 어떤 정보를 제공하는가?

**핵심 답변 초안:** 오류 메시지는 사용자가 할 수 있는 다음 행동을 안내하고 내부 스택·API 키는 공개하지 않는다. 로그에는 추적 ID와 실제 원인을 남긴다.

**학습:** 8·9·10장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R03 / B7-1-T03; B7-1-R07 / B7-1-T07

[answers](answers.md#b7-1-e26) · [explanations](explanations.md#b7-1-e26) · [evidence](evidence.md#b7-1-e26) · [reproduction](reproduction.md#b7-1-e26) · [expert-qa](expert-qa.md#b7-1-e26)

**상태:** DRAFTED / NOT_VERIFIED.

## B7-1-E27

**공식 질의:** 클라이언트의 네트워크가 느리거나 연결이 끊어지면 어떻게 처리하는가?

**핵심 답변 초안:** 네트워크 단절 시 클라이언트가 실패를 인식하고 복구 후 다시 시도하도록 안내한다. 서버 요청이 이미 실행되었을 가능성도 고려한다.

**학습:** 8·9장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R03 / B7-1-T03; B7-1-R07 / B7-1-T07

[answers](answers.md#b7-1-e27) · [explanations](explanations.md#b7-1-e27) · [evidence](evidence.md#b7-1-e27) · [reproduction](reproduction.md#b7-1-e27) · [expert-qa](expert-qa.md#b7-1-e27)

**상태:** DRAFTED / NOT_VERIFIED.

## B7-1-E28

**공식 질의:** 요청 실패 후 사용자가 안전하게 다시 시도할 수 있는가?

**핵심 답변 초안:** 요청 실패 후 안전한 재시도를 위해 중복 저장/과금 여부를 확인하고 요청 ID 또는 멱등성 정책을 검토한다. 실제 정책은 구현 후 답한다.

**학습:** 8·9·12장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R03 / B7-1-T03; B7-1-R07 / B7-1-T07

[answers](answers.md#b7-1-e28) · [explanations](explanations.md#b7-1-e28) · [evidence](evidence.md#b7-1-e28) · [reproduction](reproduction.md#b7-1-e28) · [expert-qa](expert-qa.md#b7-1-e28)

**상태:** DRAFTED / NOT_VERIFIED.

## B7-1-E29

**공식 질의:** UI/UX를 고려했는가?

**핵심 답변 초안:** UI/UX는 질문 입력·응답 확인·오류 안내·로그인 등 핵심 과업을 쉽게 수행하도록 설계한다. 실제 사용자 검토 후 평가한다.

**학습:** 1·9장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R03 / B7-1-T03

[answers](answers.md#b7-1-e29) · [explanations](explanations.md#b7-1-e29) · [evidence](evidence.md#b7-1-e29) · [reproduction](reproduction.md#b7-1-e29) · [expert-qa](expert-qa.md#b7-1-e29)

**상태:** DRAFTED / NOT_VERIFIED.

## B7-1-E30

**공식 질의:** 서비스 목적에 맞는 UI/UX인가?

**핵심 답변 초안:** 서비스 목적이 대화라면 읽기 쉬운 대화 영역, 질문 입력, 진행 상태, 내 이력 등 목적에 맞는 흐름이 중요하다.

**학습:** 1·9장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R03 / B7-1-T03

[answers](answers.md#b7-1-e30) · [explanations](explanations.md#b7-1-e30) · [evidence](evidence.md#b7-1-e30) · [reproduction](reproduction.md#b7-1-e30) · [expert-qa](expert-qa.md#b7-1-e30)

**상태:** DRAFTED / NOT_VERIFIED.

## B7-1-E31

**공식 질의:** UI와 UX의 차이는?

**핵심 답변 초안:** UI는 사용자와 상호작용하는 화면·버튼 등 인터페이스이고 UX는 사용자가 과업을 수행하며 느끼는 전체 경험이다.

**학습:** 9장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R03 / B7-1-T03

[answers](answers.md#b7-1-e31) · [explanations](explanations.md#b7-1-e31) · [evidence](evidence.md#b7-1-e31) · [reproduction](reproduction.md#b7-1-e31) · [expert-qa](expert-qa.md#b7-1-e31)

**상태:** DRAFTED / NOT_VERIFIED.

## B7-1-E32

**공식 질의:** `await` 키워드는 무엇을 의미하는가?

**핵심 답변 초안:** await는 awaitable 작업의 완료를 기다리며 필요한 경우 현재 코루틴의 실행을 양보한다. 모든 함수가 자동 비동기가 되는 것은 아니다.

**학습:** 7·8장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R05 / B7-1-T05; B7-1-R07 / B7-1-T07

[answers](answers.md#b7-1-e32) · [explanations](explanations.md#b7-1-e32) · [evidence](evidence.md#b7-1-e32) · [reproduction](reproduction.md#b7-1-e32) · [expert-qa](expert-qa.md#b7-1-e32)

**상태:** DRAFTED / NOT_VERIFIED.

## B7-1-E33

**공식 질의:** 비동기 처리는 어떤 원리로 동작하는가?

**핵심 답변 초안:** 비동기는 I/O 대기 동안 다른 실행 가능한 작업을 처리할 수 있도록 실행 흐름을 분리한다. CPU 작업이나 블로킹 호출은 이벤트 루프를 막을 수 있다.

**학습:** 7·8장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R05 / B7-1-T05; B7-1-R07 / B7-1-T07

[answers](answers.md#b7-1-e33) · [explanations](explanations.md#b7-1-e33) · [evidence](evidence.md#b7-1-e33) · [reproduction](reproduction.md#b7-1-e33) · [expert-qa](expert-qa.md#b7-1-e33)

**상태:** DRAFTED / NOT_VERIFIED.

## B7-1-E34

**공식 질의:** 이벤트 루프(Event Loop)는 무엇인가?

**핵심 답변 초안:** 이벤트 루프는 실행할 코루틴과 I/O 이벤트를 스케줄링하며 준비된 작업에 제어권을 준다. 블로킹 코드는 다른 작업의 진행을 지연시킨다.

**학습:** 8장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R05 / B7-1-T05; B7-1-R07 / B7-1-T07

[answers](answers.md#b7-1-e34) · [explanations](explanations.md#b7-1-e34) · [evidence](evidence.md#b7-1-e34) · [reproduction](reproduction.md#b7-1-e34) · [expert-qa](expert-qa.md#b7-1-e34)

**상태:** DRAFTED / NOT_VERIFIED.

## B7-1-E35

**공식 질의:** 웹 표준과 접근성 기준을 준수하고 있는가?

**핵심 답변 초안:** 웹 표준과 접근성은 의미 있는 HTML, 레이블, 키보드 접근, 포커스, 대비 등을 점검한다. 실제 준수 범위와 확인하지 못한 부분을 구분한다.

**학습:** 9·12장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R03 / B7-1-T03

[answers](answers.md#b7-1-e35) · [explanations](explanations.md#b7-1-e35) · [evidence](evidence.md#b7-1-e35) · [reproduction](reproduction.md#b7-1-e35) · [expert-qa](expert-qa.md#b7-1-e35)

**상태:** DRAFTED / NOT_VERIFIED.

## B7-1-E36

**공식 질의:** 키보드의 `Tab` 키만으로 모든 주요 기능과 버튼에 접근할 수 있는가?

**핵심 답변 초안:** 키보드 Tab 이동은 주요 버튼·입력 요소에 논리적 순서로 접근할 수 있어야 한다. 포커스 표시와 동작 가능성도 확인한다.

**학습:** 9·12장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R03 / B7-1-T03

[answers](answers.md#b7-1-e36) · [explanations](explanations.md#b7-1-e36) · [evidence](evidence.md#b7-1-e36) · [reproduction](reproduction.md#b7-1-e36) · [expert-qa](expert-qa.md#b7-1-e36)

**상태:** DRAFTED / NOT_VERIFIED.

## B7-1-E37

**공식 질의:** 오픈그래프, 파비콘이 설정되어 있는가?

**핵심 답변 초안:** 오픈그래프는 공유 미리보기 메타데이터, 파비콘은 브라우저 탭 아이콘이다. 실제 설정 유무는 HTML과 리소스 요청으로 확인한다.

**학습:** 9·13장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R03 / B7-1-T03; B7-1-R09 / B7-1-T09

[answers](answers.md#b7-1-e37) · [explanations](explanations.md#b7-1-e37) · [evidence](evidence.md#b7-1-e37) · [reproduction](reproduction.md#b7-1-e37) · [expert-qa](expert-qa.md#b7-1-e37)

**상태:** DRAFTED / NOT_VERIFIED.

## B7-1-E38

**공식 질의:** 다국어처리는 어떤식으로 처리했는가?

**핵심 답변 초안:** 다국어 처리는 문자열 리소스와 언어 선택/표시 정책을 분리하는 방안이 있다. 원문은 평가 질문이며 실제 지원 언어와 범위는 미정이다.

**학습:** 9장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R03 / B7-1-T03

[answers](answers.md#b7-1-e38) · [explanations](explanations.md#b7-1-e38) · [evidence](evidence.md#b7-1-e38) · [reproduction](reproduction.md#b7-1-e38) · [expert-qa](expert-qa.md#b7-1-e38)

**상태:** DRAFTED / NOT_VERIFIED.

## B7-1-E39

**공식 질의:** 현재 코드 구조를 다른 개발자가 쉽게 이해할 수 있는가?

**핵심 답변 초안:** 모듈 책임·명확한 이름·실행 문서·테스트가 코드 이해에 도움이 된다. 실제 프로젝트 구조와 주요 흐름을 근거로 설명한다.

**학습:** 2·3·6·14장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R02 / B7-1-T02; B7-1-R11 / B7-1-T11

[answers](answers.md#b7-1-e39) · [explanations](explanations.md#b7-1-e39) · [evidence](evidence.md#b7-1-e39) · [reproduction](reproduction.md#b7-1-e39) · [expert-qa](expert-qa.md#b7-1-e39)

**상태:** DRAFTED / NOT_VERIFIED.

## B7-1-E40

**공식 질의:** 새로운 작업자가 코드베이스를 빠르게 파악하고 수정할 수 있는가?

**핵심 답변 초안:** 새 작업자는 README의 환경·실행·테스트 안내와 모듈 지도, 기여 규칙으로 온보딩할 수 있어야 한다.

**학습:** 2·12·14장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R02 / B7-1-T02; B7-1-R11 / B7-1-T11

[answers](answers.md#b7-1-e40) · [explanations](explanations.md#b7-1-e40) · [evidence](evidence.md#b7-1-e40) · [reproduction](reproduction.md#b7-1-e40) · [expert-qa](expert-qa.md#b7-1-e40)

**상태:** DRAFTED / NOT_VERIFIED.

## B7-1-E41

**공식 질의:** 각 모듈의 책임과 의존관계가 명확하게 분리되어 있는가?

**핵심 답변 초안:** 라우팅·인증·서비스 로직·AI 클라이언트·DB 접근을 역할별로 분리하는 설계를 제안한다. 실제 경계와 의존 방향은 코드에서 검증한다.

**학습:** 3·4·5·6·7장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R02 / B7-1-T02; B7-1-R11 / B7-1-T11

[answers](answers.md#b7-1-e41) · [explanations](explanations.md#b7-1-e41) · [evidence](evidence.md#b7-1-e41) · [reproduction](reproduction.md#b7-1-e41) · [expert-qa](expert-qa.md#b7-1-e41)

**상태:** DRAFTED / NOT_VERIFIED.

## B7-1-E42

**공식 질의:** 불필요한 API요청이 있는가?

**핵심 답변 초안:** 중복 클릭·불필요한 폴링·같은 대화의 반복 요청 등은 네트워크 로그와 호출 카운트로 확인한다. 필요 시 상태 관리와 중복 억제를 검토한다.

**학습:** 6·7·9·12장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R05 / B7-1-T05; B7-1-R11 / B7-1-T11

[answers](answers.md#b7-1-e42) · [explanations](explanations.md#b7-1-e42) · [evidence](evidence.md#b7-1-e42) · [reproduction](reproduction.md#b7-1-e42) · [expert-qa](expert-qa.md#b7-1-e42)

**상태:** DRAFTED / NOT_VERIFIED.

## B7-1-E43

**공식 질의:** LLM 답변 품질을 개선하기 위해 어떤 노력을 했는가?

**핵심 답변 초안:** 답변 품질 개선 후보는 관련 문맥 구성, 명확한 프롬프트, 입력 검증과 평가 세트 활용이다. 실제 적용한 전략만 성과로 설명한다.

**학습:** 7·12장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R05 / B7-1-T05

[answers](answers.md#b7-1-e43) · [explanations](explanations.md#b7-1-e43) · [evidence](evidence.md#b7-1-e43) · [reproduction](reproduction.md#b7-1-e43) · [expert-qa](expert-qa.md#b7-1-e43)

**상태:** DRAFTED / NOT_VERIFIED.

## B7-1-E44

**공식 질의:** 답변품질을 정량적으로 혹은 정성적으로 측정하기 위해 어떤 방법을 사용했는가?

**핵심 답변 초안:** 정량 평가는 과업 성공률·정답 일치 등, 정성 평가는 정확성·관련성·명료성 기준으로 할 수 있다. 실제 평가 데이터와 방법을 기록한다.

**학습:** 7·12장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R05 / B7-1-T05

[answers](answers.md#b7-1-e44) · [explanations](explanations.md#b7-1-e44) · [evidence](evidence.md#b7-1-e44) · [reproduction](reproduction.md#b7-1-e44) · [expert-qa](expert-qa.md#b7-1-e44)

**상태:** DRAFTED / NOT_VERIFIED.

## B7-1-E45

**공식 질의:** 도커와 VM의 차이는?

**핵심 답변 초안:** 컨테이너는 일반적으로 호스트 커널을 공유하는 격리 실행 환경이고 VM은 가상 하드웨어 위에 별도 게스트 OS를 실행한다. 실제 배포 선택과 구분한다.

**학습:** 2·13장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R09 / B7-1-T09

[answers](answers.md#b7-1-e45) · [explanations](explanations.md#b7-1-e45) · [evidence](evidence.md#b7-1-e45) · [reproduction](reproduction.md#b7-1-e45) · [expert-qa](expert-qa.md#b7-1-e45)

**상태:** DRAFTED / NOT_VERIFIED.

## B7-1-E46

**공식 질의:** 서비스 전체적인 흐름을 그림으로 설명할 수 있는가?

**핵심 답변 초안:** 웹→인증→FastAPI→문맥 구성→AI API→응답 및 DB 저장→사용자별 조회 흐름을 구성도로 설명하고 요청·AI·DB 로그 지점을 표시한다.

**학습:** 3·4·5·6·7·10·13·15장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R02 / B7-1-T02; B7-1-R03 / B7-1-T03; B7-1-R04 / B7-1-T04; B7-1-R05 / B7-1-T05; B7-1-R06 / B7-1-T06; B7-1-R07 / B7-1-T07; B7-1-R09 / B7-1-T09

[answers](answers.md#b7-1-e46) · [explanations](explanations.md#b7-1-e46) · [evidence](evidence.md#b7-1-e46) · [reproduction](reproduction.md#b7-1-e46) · [expert-qa](expert-qa.md#b7-1-e46)

**상태:** DRAFTED / NOT_VERIFIED.

## B7-1-E47

**공식 질의:** 타임존처리는 어떻게 고려했는가?

**핵심 답변 초안:** 타임존은 저장·로그 기준을 일관되게 정하고 표시 시 사용자 시간대로 변환하는 방안을 고려한다. UTC 저장은 권장 설계 후보이며 실제 정책은 미정이다.

**학습:** 4·10·13장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R06 / B7-1-T06; B7-1-R07 / B7-1-T07

[answers](answers.md#b7-1-e47) · [explanations](explanations.md#b7-1-e47) · [evidence](evidence.md#b7-1-e47) · [reproduction](reproduction.md#b7-1-e47) · [expert-qa](expert-qa.md#b7-1-e47)

**상태:** DRAFTED / NOT_VERIFIED.

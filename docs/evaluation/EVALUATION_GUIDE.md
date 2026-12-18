# B7-1 실전 평가 현장 안내

> **2026-12-18 최신 진입점:** [22문항 실제 구현·웹 서비스 검증](../../README.md#22문항-실제-구현웹-서비스-검증-2026-12-18-kst) · [제품 답변·재현](product-review.md) · [이전 제품 22문항 대응](b71-22-item-readiness-20261217.md) · [외부 검증](external-verification.md). 아래 main 문서의 12/13 당시 근거·답변 상태를 보존한다. [통합 전 제품 문서](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/docs/evaluation/EVALUATION_GUIDE.md).

공식 ID로 검색하여 핵심 답변 → 기술 설명 → 근거 → 재현 → 심화 순으로 확인한다. 실제 근거 없는 항목은 미검증이라고 답한다. 주·하위 질문 47개는 내부 추적 단위이며 공식 배점은 아니다.

[공식 평가](criteria.md) · [추적표](traceability.md) · [평가 현장 안내](EVALUATION_GUIDE.md). 실제 구현 기준의 답변 준비 자료이며 공식 평가와 독립 검증은 별도다.

## 사전 점검

Python/FastAPI 실제 버전·실행 진입점·커밋·테스트 계정·DB·AI 모의 대역 확인. 운영 DB·비밀·실사용자 데이터 사용 금지. 실제 AI 호출·배포·부하 시험은 승인·비용·환경 조건 확인 후 진행. 최신 후보의 외부 배포와 사람 팀원별 기여는 미확인.
코드/증거 검색 10초, 재현 시작 30초는 자체 훈련 목표이다. 실제 API/배포 대기시간은 별도. 실패 시 요청 ID 및 로그 보존, 테스트 서비스 복구. 실제 확보한 대체 캡처만 사용한다.

[체크리스트](checklist.md) · [모의 평가](rehearsal.md)

> **최신 실제 구현 기준 (2026-12-13 KST):** [후보 9a85f93](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/tree/9a85f930b42c21c1b1f68a7346a4bbdf3338aea5) · [후보 추적표](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/9a85f930b42c21c1b1f68a7346a4bbdf3338aea5/docs/evaluation/traceability.md) · [CI 70/70, 4/4](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/actions/runs/49059260909) · [MCP 평가 근거](../../harness/records/B71-MCP-EVALUATION-20261213.md) · [실제 AI·백업 시험](../../harness/records/B71-ACCESSIBILITY-PRESENTATION-20261213.md) · [배포 준비 및 디자인 승인](../../harness/records/B71-release-readiness.md) · [발표·시연](../presentation/B71-MCP-DEMO-20261213.md).
> main의 추적표는 사전 설계본이며 최신 후보의 29개 로컬·모의 PASS / 18개 NOT_VERIFIED 판정은 위 후보 추적표에서 확인한다. 아래는 실제 코드·시험 및 남은 한계를 설명하는 평가 준비 자료이지 공식 평가 합격, 독립 검토 완료, 팀원별 기여 또는 학습자 직접 구술을 뜻하지 않는다. 공식 문항과 내부 ID·판정은 변경하지 않았다. 현재 공개 서비스는 이전 제품이다.

## B7-1-E01

**공식 질의:** 우리 서비스는 어떤 문제를 해결하는 서비스인가?

**핵심 답변:** 반복적인 매장 문의와 정보 확인, 예약·주문 접수 관리를 하나의 웹 서비스에서 해결합니다.

**학습:** 1장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R01 / B7-1-T01

[answers](answers.md#b7-1-e01) · [explanations](explanations.md#b7-1-e01) · [evidence](evidence.md#b7-1-e01) · [reproduction](reproduction.md#b7-1-e01) · [expert-qa](expert-qa.md#b7-1-e01)

**상태:** 답변 자료 갱신 / 기존 후보 판정 PASS (로컬) / 학습자 직접 구술 별도.

## B7-1-E02

**공식 질의:** 사용자는 우리 서비스를 통해 어떤 가치를 얻는가?

**핵심 답변:** 고객은 메뉴·FAQ와 대화를 확인하고, 점주는 동의된 상담 및 내부 신청을 관리할 수 있습니다.

**학습:** 1·9장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R01 / B7-1-T01

[answers](answers.md#b7-1-e02) · [explanations](explanations.md#b7-1-e02) · [evidence](evidence.md#b7-1-e02) · [reproduction](reproduction.md#b7-1-e02) · [expert-qa](expert-qa.md#b7-1-e02)

**상태:** 답변 자료 갱신 / 기존 후보 판정 PASS (로컬) / 학습자 직접 구술 별도.

## B7-1-E03

**공식 질의:** 현재 기술 스택을 선택한 합리적인 근거가 있는가?

**핵심 답변:** 공식 환경인 Python·FastAPI를 사용하고 SQLite와 HTTPX를 결합했습니다.

**학습:** 2·3장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R02 / B7-1-T02; B7-1-R11 / B7-1-T11

[answers](answers.md#b7-1-e03) · [explanations](explanations.md#b7-1-e03) · [evidence](evidence.md#b7-1-e03) · [reproduction](reproduction.md#b7-1-e03) · [expert-qa](expert-qa.md#b7-1-e03)

**상태:** 답변 자료 갱신 / 기존 후보 판정 NOT_VERIFIED / 학습자 직접 구술 별도.

## B7-1-E04

**공식 질의:** 다른 대안과 비교했을 때 현재 기술을 선택한 이유는 무엇인가?

**핵심 답변:** FastAPI는 요청 검증과 비동기 처리가 편리하고 SQLite는 별도 DB 서버 설치 부담이 적습니다.

**학습:** 3·4·6장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R02 / B7-1-T02; B7-1-R11 / B7-1-T11

[answers](answers.md#b7-1-e04) · [explanations](explanations.md#b7-1-e04) · [evidence](evidence.md#b7-1-e04) · [reproduction](reproduction.md#b7-1-e04) · [expert-qa](expert-qa.md#b7-1-e04)

**상태:** 답변 자료 갱신 / 기존 후보 판정 NOT_VERIFIED / 학습자 직접 구술 별도.

## B7-1-E05

**공식 질의:** 현재 코드 및 시스템 구조는 사용자 증가를 감당할 수 있는가?

**핵심 답변:** 소규모 합성 동시 요청은 통과했지만 운영 최대 수용 인원은 아직 알 수 없습니다.

**학습:** 3·12·13장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R03 / B7-1-T03; B7-1-R05 / B7-1-T05; B7-1-R06 / B7-1-T06; B7-1-R09 / B7-1-T09; B7-1-R11 / B7-1-T11

[answers](answers.md#b7-1-e05) · [explanations](explanations.md#b7-1-e05) · [evidence](evidence.md#b7-1-e05) · [reproduction](reproduction.md#b7-1-e05) · [expert-qa](expert-qa.md#b7-1-e05)

**상태:** 답변 자료 갱신 / 기존 후보 판정 NOT_VERIFIED / 학습자 직접 구술 별도.

## B7-1-E06

**공식 질의:** 감당하기 어려워지는 지점은 어디인가?

**핵심 답변:** 주요 병목 후보는 SQLite 쓰기 경합과 외부 AI 지연·한도입니다.

**학습:** 4·7·8·13장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R05 / B7-1-T05; B7-1-R06 / B7-1-T06; B7-1-R09 / B7-1-T09; B7-1-R11 / B7-1-T11

[answers](answers.md#b7-1-e06) · [explanations](explanations.md#b7-1-e06) · [evidence](evidence.md#b7-1-e06) · [reproduction](reproduction.md#b7-1-e06) · [expert-qa](expert-qa.md#b7-1-e06)

**상태:** 답변 자료 갱신 / 기존 후보 판정 NOT_VERIFIED / 학습자 직접 구술 별도.

## B7-1-E07

**공식 질의:** 한계에 도달했을 때 어떤 구조로 확장하거나 변경할 수 있는가?

**핵심 답변:** 필요하면 서버형 DB, 공유 세션 및 동시 요청 제어와 여러 서버로 확장할 수 있습니다.

**학습:** 3·13장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R05 / B7-1-T05; B7-1-R06 / B7-1-T06; B7-1-R09 / B7-1-T09; B7-1-R11 / B7-1-T11

[answers](answers.md#b7-1-e07) · [explanations](explanations.md#b7-1-e07) · [evidence](evidence.md#b7-1-e07) · [reproduction](reproduction.md#b7-1-e07) · [expert-qa](expert-qa.md#b7-1-e07)

**상태:** 답변 자료 갱신 / 기존 후보 판정 NOT_VERIFIED / 학습자 직접 구술 별도.

## B7-1-E08

**공식 질의:** 캐시정책이 적절하게 설정되어 있는가?

**핵심 답변:** 현재 HTML·CSS·JS와 API 응답에는 no-store 정책을 적용했습니다.

**학습:** 9·11·13장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R03 / B7-1-T03; B7-1-R09 / B7-1-T09

[answers](answers.md#b7-1-e08) · [explanations](explanations.md#b7-1-e08) · [evidence](evidence.md#b7-1-e08) · [reproduction](reproduction.md#b7-1-e08) · [expert-qa](expert-qa.md#b7-1-e08)

**상태:** 답변 자료 갱신 / 기존 후보 판정 PASS (로컬) / 학습자 직접 구술 별도.

## B7-1-E09

**공식 질의:** 배포시 사용자가 예전 캐시된 페이지를 보고 있다면 어떻게 무효화 할 수 있을까?

**핵심 답변:** 현재는 no-store로 새 요청에서 오래된 응답이 재사용되는 위험을 줄입니다.

**학습:** 9·13장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R03 / B7-1-T03; B7-1-R09 / B7-1-T09

[answers](answers.md#b7-1-e09) · [explanations](explanations.md#b7-1-e09) · [evidence](evidence.md#b7-1-e09) · [reproduction](reproduction.md#b7-1-e09) · [expert-qa](expert-qa.md#b7-1-e09)

**상태:** 답변 자료 갱신 / 기존 후보 판정 NOT_VERIFIED / 학습자 직접 구술 별도.

## B7-1-E10

**공식 질의:** 외부 서비스(AI API 등)에 장애가 발생하면 우리 서비스는 어떻게 동작하는가?

**핵심 답변:** AI 장애는 오류 응답으로 처리하여 서비스가 비정상 종료되지 않도록 합니다.

**학습:** 7·8·10장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R05 / B7-1-T05; B7-1-R07 / B7-1-T07; B7-1-R08 / B7-1-T08

[answers](answers.md#b7-1-e10) · [explanations](explanations.md#b7-1-e10) · [evidence](evidence.md#b7-1-e10) · [reproduction](reproduction.md#b7-1-e10) · [expert-qa](expert-qa.md#b7-1-e10)

**상태:** 답변 자료 갱신 / 기존 후보 판정 PASS (로컬) / 학습자 직접 구술 별도.

## B7-1-E11

**공식 질의:** `429 Too Many Requests`가 발생하면 어떻게 처리하는가?

**핵심 답변:** 429는 요청 제한 초과이며 유효한 Retry-After를 사용자에게 안내합니다.

**학습:** 8·10장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R05 / B7-1-T05; B7-1-R07 / B7-1-T07; B7-1-R08 / B7-1-T08

[answers](answers.md#b7-1-e11) · [explanations](explanations.md#b7-1-e11) · [evidence](evidence.md#b7-1-e11) · [reproduction](reproduction.md#b7-1-e11) · [expert-qa](expert-qa.md#b7-1-e11)

**상태:** 답변 자료 갱신 / 기존 후보 판정 PASS (로컬) / 학습자 직접 구술 별도.

## B7-1-E12

**공식 질의:** 외부 서비스가 응답하지 않으면 얼마나 기다린 후 요청을 중단하는가?

**핵심 답변:** AI 기본 대기 한도는 10초이고 설정 가능한 최댓값은 30초입니다.

**학습:** 7·8장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R05 / B7-1-T05; B7-1-R07 / B7-1-T07; B7-1-R08 / B7-1-T08

[answers](answers.md#b7-1-e12) · [explanations](explanations.md#b7-1-e12) · [evidence](evidence.md#b7-1-e12) · [reproduction](reproduction.md#b7-1-e12) · [expert-qa](expert-qa.md#b7-1-e12)

**상태:** 답변 자료 갱신 / 기존 후보 판정 PASS (로컬) / 학습자 직접 구술 별도.

## B7-1-E13

**공식 질의:** Timeout, Retry, Fallback 정책은 어떻게 구성되어 있는가?

**핵심 답변:** 외부 호출은 제한 시간 내 한 번만 시도하며 실패하면 오류를 안내합니다.

**학습:** 8장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R05 / B7-1-T05; B7-1-R07 / B7-1-T07; B7-1-R08 / B7-1-T08

[answers](answers.md#b7-1-e13) · [explanations](explanations.md#b7-1-e13) · [evidence](evidence.md#b7-1-e13) · [reproduction](reproduction.md#b7-1-e13) · [expert-qa](expert-qa.md#b7-1-e13)

**상태:** 답변 자료 갱신 / 기존 후보 판정 PASS (로컬) / 학습자 직접 구술 별도.

## B7-1-E14

**공식 질의:** 다른 외부서비스로 쉽게 교체가 가능한 구조인가?

**핵심 답변:** 제공자 호출을 별도 어댑터로 분리하여 교체 범위를 줄였습니다.

**학습:** 3·7장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R05 / B7-1-T05; B7-1-R11 / B7-1-T11

[answers](answers.md#b7-1-e14) · [explanations](explanations.md#b7-1-e14) · [evidence](evidence.md#b7-1-e14) · [reproduction](reproduction.md#b7-1-e14) · [expert-qa](expert-qa.md#b7-1-e14)

**상태:** 답변 자료 갱신 / 기존 후보 판정 PASS (로컬) / 학습자 직접 구술 별도.

## B7-1-E15

**공식 질의:** 서비스 장애가 발생했을 때 로그를 기반으로 원인을 파악하고 복구할 수 있는가?

**핵심 답변:** 요청 ID와 구조화 이벤트로 요청, AI 호출, 저장의 실패 지점을 추적합니다.

**학습:** 8·10장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R07 / B7-1-T07; B7-1-R08 / B7-1-T08

[answers](answers.md#b7-1-e15) · [explanations](explanations.md#b7-1-e15) · [evidence](evidence.md#b7-1-e15) · [reproduction](reproduction.md#b7-1-e15) · [expert-qa](expert-qa.md#b7-1-e15)

**상태:** 답변 자료 갱신 / 기존 후보 판정 PASS (로컬) / 학습자 직접 구술 별도.

## B7-1-E16

**공식 질의:** 로그는 어디에, 어떤 형식으로 저장하는가?

**핵심 답변:** 서버는 Uvicorn 로그 출력에 JSON 형식 이벤트를 남깁니다.

**학습:** 10장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R07 / B7-1-T07; B7-1-R08 / B7-1-T08

[answers](answers.md#b7-1-e16) · [explanations](explanations.md#b7-1-e16) · [evidence](evidence.md#b7-1-e16) · [reproduction](reproduction.md#b7-1-e16) · [expert-qa](expert-qa.md#b7-1-e16)

**상태:** 답변 자료 갱신 / 기존 후보 판정 PASS (로컬) / 학습자 직접 구술 별도.

## B7-1-E17

**공식 질의:** 어떤 수준의 로그를 남겨야 하는가?

**핵심 답변:** 정상 흐름은 INFO, AI 및 DB 실패는 WARNING 등으로 구분합니다.

**학습:** 10·11장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R07 / B7-1-T07; B7-1-R08 / B7-1-T08

[answers](answers.md#b7-1-e17) · [explanations](explanations.md#b7-1-e17) · [evidence](evidence.md#b7-1-e17) · [reproduction](reproduction.md#b7-1-e17) · [expert-qa](expert-qa.md#b7-1-e17)

**상태:** 답변 자료 갱신 / 기존 후보 판정 PASS (로컬) / 학습자 직접 구술 별도.

## B7-1-E18

**공식 질의:** DB 또는 백엔드 서버에 장애가 발생하면 서비스는 어떻게 동작하는가?

**핵심 답변:** DB 저장 실패는 503 DB_UNAVAILABLE로 안내하고 성공으로 표시하지 않습니다.

**학습:** 4·8·10장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R06 / B7-1-T06; B7-1-R07 / B7-1-T07; B7-1-R08 / B7-1-T08

[answers](answers.md#b7-1-e18) · [explanations](explanations.md#b7-1-e18) · [evidence](evidence.md#b7-1-e18) · [reproduction](reproduction.md#b7-1-e18) · [expert-qa](expert-qa.md#b7-1-e18)

**상태:** 답변 자료 갱신 / 기존 후보 판정 PASS (로컬) / 학습자 직접 구술 별도.

## B7-1-E19

**공식 질의:** DB 또는 서버에 장애가 발생할 수 있는 주요 원인은 무엇인가?

**핵심 답변:** DB 잠금, 권한·디스크 문제, 프로세스 종료 및 자원 부족 등이 원인 후보입니다.

**학습:** 4·10·13장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R06 / B7-1-T06; B7-1-R07 / B7-1-T07; B7-1-R08 / B7-1-T08

[answers](answers.md#b7-1-e19) · [explanations](explanations.md#b7-1-e19) · [evidence](evidence.md#b7-1-e19) · [reproduction](reproduction.md#b7-1-e19) · [expert-qa](expert-qa.md#b7-1-e19)

**상태:** 답변 자료 갱신 / 기존 후보 판정 NOT_VERIFIED / 학습자 직접 구술 별도.

## B7-1-E20

**공식 질의:** 장애 발생 후 어떻게 감지하고 복구하는가?

**핵심 답변:** /healthz와 /readyz 및 요청 로그를 확인하고 복구 후 데이터를 검증합니다.

**학습:** 10·12·13장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R06 / B7-1-T06; B7-1-R07 / B7-1-T07; B7-1-R08 / B7-1-T08

[answers](answers.md#b7-1-e20) · [explanations](explanations.md#b7-1-e20) · [evidence](evidence.md#b7-1-e20) · [reproduction](reproduction.md#b7-1-e20) · [expert-qa](expert-qa.md#b7-1-e20)

**상태:** 답변 자료 갱신 / 기존 후보 판정 PASS (로컬) / 학습자 직접 구술 별도.

## B7-1-E21

**공식 질의:** 인증(Authentication)과 인가(Authorization)는 어떻게 처리하는가?

**핵심 답변:** 인증은 로그인 사용자를 확인하고 인가는 서버에서 역할과 자원 범위를 검사합니다.

**학습:** 5·6·11장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R04 / B7-1-T04; B7-1-R10 / B7-1-T10

[answers](answers.md#b7-1-e21) · [explanations](explanations.md#b7-1-e21) · [evidence](evidence.md#b7-1-e21) · [reproduction](reproduction.md#b7-1-e21) · [expert-qa](expert-qa.md#b7-1-e21)

**상태:** 답변 자료 갱신 / 기존 후보 판정 PASS (로컬) / 학습자 직접 구술 별도.

## B7-1-E22

**공식 질의:** 동일한 사용자가 여러 기기에서 동시에 접속하면 어떻게 처리하는가?

**핵심 답변:** 기기별 독립 세션을 발급하고 로그아웃 시 현재 세션만 폐기합니다.

**학습:** 5·11장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R04 / B7-1-T04; B7-1-R10 / B7-1-T10

[answers](answers.md#b7-1-e22) · [explanations](explanations.md#b7-1-e22) · [evidence](evidence.md#b7-1-e22) · [reproduction](reproduction.md#b7-1-e22) · [expert-qa](expert-qa.md#b7-1-e22)

**상태:** 답변 자료 갱신 / 기존 후보 판정 PASS (로컬) / 학습자 직접 구술 별도.

## B7-1-E23

**공식 질의:** 악의적인 사용자 입력은 어떻게 검증하고 차단하는가?

**핵심 답변:** 서버에서 입력의 길이·형식·권한을 검사하고 SQL 매개변수와 안전한 화면 출력을 사용합니다.

**학습:** 6·9·11장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R03 / B7-1-T03; B7-1-R04 / B7-1-T04; B7-1-R07 / B7-1-T07; B7-1-R10 / B7-1-T10

[answers](answers.md#b7-1-e23) · [explanations](explanations.md#b7-1-e23) · [evidence](evidence.md#b7-1-e23) · [reproduction](reproduction.md#b7-1-e23) · [expert-qa](expert-qa.md#b7-1-e23)

**상태:** 답변 자료 갱신 / 기존 후보 판정 PASS (로컬) / 학습자 직접 구술 별도.

## B7-1-E24

**공식 질의:** 쿠키가 위변조되면 어떻게 탐지하고 대응하는가?

**핵심 답변:** 이 서비스는 쿠키 인증이 아니라 Authorization Bearer 토큰을 사용합니다.

**학습:** 5·11장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R04 / B7-1-T04; B7-1-R10 / B7-1-T10

[answers](answers.md#b7-1-e24) · [explanations](explanations.md#b7-1-e24) · [evidence](evidence.md#b7-1-e24) · [reproduction](reproduction.md#b7-1-e24) · [expert-qa](expert-qa.md#b7-1-e24)

**상태:** 답변 자료 갱신 / 기존 후보 판정 NOT_VERIFIED / 학습자 직접 구술 별도.

## B7-1-E25

**공식 질의:** 응답 시간이 길어질 경우 사용자에게 진행 상태를 어떻게 안내하는가?

**핵심 답변:** 답변 대기 상태를 안내하고 처리 중 중복 입력·버튼을 제한합니다.

**학습:** 8·9장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R03 / B7-1-T03; B7-1-R05 / B7-1-T05; B7-1-R07 / B7-1-T07

[answers](answers.md#b7-1-e25) · [explanations](explanations.md#b7-1-e25) · [evidence](evidence.md#b7-1-e25) · [reproduction](reproduction.md#b7-1-e25) · [expert-qa](expert-qa.md#b7-1-e25)

**상태:** 답변 자료 갱신 / 기존 후보 판정 PASS (로컬) / 학습자 직접 구술 별도.

## B7-1-E26

**공식 질의:** 오류가 발생했을 때 사용자에게 어떤 정보를 제공하는가?

**핵심 답변:** 사용자가 조치할 수 있는 오류 안내와 요청 ID를 제공합니다.

**학습:** 8·9·10장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R03 / B7-1-T03; B7-1-R07 / B7-1-T07

[answers](answers.md#b7-1-e26) · [explanations](explanations.md#b7-1-e26) · [evidence](evidence.md#b7-1-e26) · [reproduction](reproduction.md#b7-1-e26) · [expert-qa](expert-qa.md#b7-1-e26)

**상태:** 답변 자료 갱신 / 기존 후보 판정 PASS (로컬) / 학습자 직접 구술 별도.

## B7-1-E27

**공식 질의:** 클라이언트의 네트워크가 느리거나 연결이 끊어지면 어떻게 처리하는가?

**핵심 답변:** 연결 지연·단절 시 오류를 안내하고 같은 질문의 제출 ID를 유지합니다.

**학습:** 8·9장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R03 / B7-1-T03; B7-1-R07 / B7-1-T07

[answers](answers.md#b7-1-e27) · [explanations](explanations.md#b7-1-e27) · [evidence](evidence.md#b7-1-e27) · [reproduction](reproduction.md#b7-1-e27) · [expert-qa](expert-qa.md#b7-1-e27)

**상태:** 답변 자료 갱신 / 기존 후보 판정 PASS (로컬) / 학습자 직접 구술 별도.

## B7-1-E28

**공식 질의:** 요청 실패 후 사용자가 안전하게 다시 시도할 수 있는가?

**핵심 답변:** 이미 저장된 같은 제출 ID의 답변은 재사용하고 동일 사용자 진행 중 요청은 차단합니다.

**학습:** 8·9·12장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R03 / B7-1-T03; B7-1-R07 / B7-1-T07

[answers](answers.md#b7-1-e28) · [explanations](explanations.md#b7-1-e28) · [evidence](evidence.md#b7-1-e28) · [reproduction](reproduction.md#b7-1-e28) · [expert-qa](expert-qa.md#b7-1-e28)

**상태:** 답변 자료 갱신 / 기존 후보 판정 PASS (로컬) / 학습자 직접 구술 별도.

## B7-1-E29

**공식 질의:** UI/UX를 고려했는가?

**핵심 답변:** 고객·점주·관리자의 목적에 맞춰 별도 화면을 만들었습니다.

**학습:** 1·9장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R03 / B7-1-T03

[answers](answers.md#b7-1-e29) · [explanations](explanations.md#b7-1-e29) · [evidence](evidence.md#b7-1-e29) · [reproduction](reproduction.md#b7-1-e29) · [expert-qa](expert-qa.md#b7-1-e29)

**상태:** 답변 자료 갱신 / 기존 후보 판정 PASS (로컬) / 학습자 직접 구술 별도.

## B7-1-E30

**공식 질의:** 서비스 목적에 맞는 UI/UX인가?

**핵심 답변:** 고객은 질문·내 기록·매장 정보, 점주는 자기 매장 업무, 관리자는 플랫폼 관리에 집중하도록 구성했습니다.

**학습:** 1·9장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R03 / B7-1-T03

[answers](answers.md#b7-1-e30) · [explanations](explanations.md#b7-1-e30) · [evidence](evidence.md#b7-1-e30) · [reproduction](reproduction.md#b7-1-e30) · [expert-qa](expert-qa.md#b7-1-e30)

**상태:** 답변 자료 갱신 / 기존 후보 판정 PASS (로컬) / 학습자 직접 구술 별도.

## B7-1-E31

**공식 질의:** UI와 UX의 차이는?

**핵심 답변:** UI는 화면과 조작 요소이고 UX는 사용 과정 전체의 경험입니다.

**학습:** 9장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R03 / B7-1-T03

[answers](answers.md#b7-1-e31) · [explanations](explanations.md#b7-1-e31) · [evidence](evidence.md#b7-1-e31) · [reproduction](reproduction.md#b7-1-e31) · [expert-qa](expert-qa.md#b7-1-e31)

**상태:** 답변 자료 갱신 / 기존 후보 판정 NOT_VERIFIED / 학습자 직접 구술 별도.

## B7-1-E32

**공식 질의:** `await` 키워드는 무엇을 의미하는가?

**핵심 답변:** await는 비동기 작업이 완료될 때까지 현재 코루틴을 기다리게 하고 제어권을 양보할 수 있게 합니다.

**학습:** 7·8장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R05 / B7-1-T05; B7-1-R07 / B7-1-T07

[answers](answers.md#b7-1-e32) · [explanations](explanations.md#b7-1-e32) · [evidence](evidence.md#b7-1-e32) · [reproduction](reproduction.md#b7-1-e32) · [expert-qa](expert-qa.md#b7-1-e32)

**상태:** 답변 자료 갱신 / 기존 후보 판정 NOT_VERIFIED / 학습자 직접 구술 별도.

## B7-1-E33

**공식 질의:** 비동기 처리는 어떤 원리로 동작하는가?

**핵심 답변:** I/O 대기 중 이벤트 루프가 다른 실행 가능한 작업을 처리하는 방식입니다.

**학습:** 7·8장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R05 / B7-1-T05; B7-1-R07 / B7-1-T07

[answers](answers.md#b7-1-e33) · [explanations](explanations.md#b7-1-e33) · [evidence](evidence.md#b7-1-e33) · [reproduction](reproduction.md#b7-1-e33) · [expert-qa](expert-qa.md#b7-1-e33)

**상태:** 답변 자료 갱신 / 기존 후보 판정 NOT_VERIFIED / 학습자 직접 구술 별도.

## B7-1-E34

**공식 질의:** 이벤트 루프(Event Loop)는 무엇인가?

**핵심 답변:** 이벤트 루프는 실행할 코루틴과 I/O 완료 이벤트를 관리하는 실행 구조입니다.

**학습:** 8장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R05 / B7-1-T05; B7-1-R07 / B7-1-T07

[answers](answers.md#b7-1-e34) · [explanations](explanations.md#b7-1-e34) · [evidence](evidence.md#b7-1-e34) · [reproduction](reproduction.md#b7-1-e34) · [expert-qa](expert-qa.md#b7-1-e34)

**상태:** 답변 자료 갱신 / 기존 후보 판정 NOT_VERIFIED / 학습자 직접 구술 별도.

## B7-1-E35

**공식 질의:** 웹 표준과 접근성 기준을 준수하고 있는가?

**핵심 답변:** HTML 레이블, 키보드 초점, 상태 안내 및 반응형 화면을 적용했습니다.

**학습:** 9·12장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R03 / B7-1-T03

[answers](answers.md#b7-1-e35) · [explanations](explanations.md#b7-1-e35) · [evidence](evidence.md#b7-1-e35) · [reproduction](reproduction.md#b7-1-e35) · [expert-qa](expert-qa.md#b7-1-e35)

**상태:** 답변 자료 갱신 / 기존 후보 판정 NOT_VERIFIED / 학습자 직접 구술 별도.

## B7-1-E36

**공식 질의:** 키보드의 `Tab` 키만으로 모든 주요 기능과 버튼에 접근할 수 있는가?

**핵심 답변:** 세 역할의 주요 Tab/Enter 이동, 입력 레이블과 초점 표시를 시험했습니다.

**학습:** 9·12장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R03 / B7-1-T03

[answers](answers.md#b7-1-e36) · [explanations](explanations.md#b7-1-e36) · [evidence](evidence.md#b7-1-e36) · [reproduction](reproduction.md#b7-1-e36) · [expert-qa](expert-qa.md#b7-1-e36)

**상태:** 답변 자료 갱신 / 기존 후보 판정 PASS (로컬) / 학습자 직접 구술 별도.

## B7-1-E37

**공식 질의:** 오픈그래프, 파비콘이 설정되어 있는가?

**핵심 답변:** HTML에 Open Graph 제목·설명·유형과 SVG 파비콘을 설정했습니다.

**학습:** 9·13장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R03 / B7-1-T03; B7-1-R09 / B7-1-T09

[answers](answers.md#b7-1-e37) · [explanations](explanations.md#b7-1-e37) · [evidence](evidence.md#b7-1-e37) · [reproduction](reproduction.md#b7-1-e37) · [expert-qa](expert-qa.md#b7-1-e37)

**상태:** 답변 자료 갱신 / 기존 후보 판정 PASS (로컬) / 학습자 직접 구술 별도.

## B7-1-E38

**공식 질의:** 다국어처리는 어떤식으로 처리했는가?

**핵심 답변:** 현재 화면은 한국어 중심이고 매장 상담 프롬프트는 사용자 언어로 답하도록 지시합니다.

**학습:** 9장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R03 / B7-1-T03

[answers](answers.md#b7-1-e38) · [explanations](explanations.md#b7-1-e38) · [evidence](evidence.md#b7-1-e38) · [reproduction](reproduction.md#b7-1-e38) · [expert-qa](expert-qa.md#b7-1-e38)

**상태:** 답변 자료 갱신 / 기존 후보 판정 NOT_VERIFIED / 학습자 직접 구술 별도.

## B7-1-E39

**공식 질의:** 현재 코드 구조를 다른 개발자가 쉽게 이해할 수 있는가?

**핵심 답변:** 모듈 책임을 구분하고 실행 문서·테스트·교안을 준비했습니다.

**학습:** 2·3·6·14장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R02 / B7-1-T02; B7-1-R11 / B7-1-T11

[answers](answers.md#b7-1-e39) · [explanations](explanations.md#b7-1-e39) · [evidence](evidence.md#b7-1-e39) · [reproduction](reproduction.md#b7-1-e39) · [expert-qa](expert-qa.md#b7-1-e39)

**상태:** 답변 자료 갱신 / 기존 후보 판정 NOT_VERIFIED / 학습자 직접 구술 별도.

## B7-1-E40

**공식 질의:** 새로운 작업자가 코드베이스를 빠르게 파악하고 수정할 수 있는가?

**핵심 답변:** README·기술 문서·15장 교안과 실습, 시험 및 PR 기록으로 신규 작업자를 안내합니다.

**학습:** 2·12·14장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R02 / B7-1-T02; B7-1-R11 / B7-1-T11

[answers](answers.md#b7-1-e40) · [explanations](explanations.md#b7-1-e40) · [evidence](evidence.md#b7-1-e40) · [reproduction](reproduction.md#b7-1-e40) · [expert-qa](expert-qa.md#b7-1-e40)

**상태:** 답변 자료 갱신 / 기존 후보 판정 NOT_VERIFIED / 학습자 직접 구술 별도.

## B7-1-E41

**공식 질의:** 각 모듈의 책임과 의존관계가 명확하게 분리되어 있는가?

**핵심 답변:** HTTP 처리, 인증, DB 저장, AI 제공자, 매장 업무와 관리자 집계를 나눴습니다.

**학습:** 3·4·5·6·7장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R02 / B7-1-T02; B7-1-R11 / B7-1-T11

[answers](answers.md#b7-1-e41) · [explanations](explanations.md#b7-1-e41) · [evidence](evidence.md#b7-1-e41) · [reproduction](reproduction.md#b7-1-e41) · [expert-qa](expert-qa.md#b7-1-e41)

**상태:** 답변 자료 갱신 / 기존 후보 판정 PASS (로컬) / 학습자 직접 구술 별도.

## B7-1-E42

**공식 질의:** 불필요한 API요청이 있는가?

**핵심 답변:** 처리 중 중복 요청을 제한하고 저장된 답변은 같은 제출 ID로 재사용합니다.

**학습:** 6·7·9·12장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R05 / B7-1-T05; B7-1-R11 / B7-1-T11

[answers](answers.md#b7-1-e42) · [explanations](explanations.md#b7-1-e42) · [evidence](evidence.md#b7-1-e42) · [reproduction](reproduction.md#b7-1-e42) · [expert-qa](expert-qa.md#b7-1-e42)

**상태:** 답변 자료 갱신 / 기존 후보 판정 PASS (로컬) / 학습자 직접 구술 별도.

## B7-1-E43

**공식 질의:** LLM 답변 품질을 개선하기 위해 어떤 노력을 했는가?

**핵심 답변:** 최근 대화와 공개 매장 정보를 제한된 문맥으로 제공하고 사실·지시를 구분했습니다.

**학습:** 7·12장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R05 / B7-1-T05

[answers](answers.md#b7-1-e43) · [explanations](explanations.md#b7-1-e43) · [evidence](evidence.md#b7-1-e43) · [reproduction](reproduction.md#b7-1-e43) · [expert-qa](expert-qa.md#b7-1-e43)

**상태:** 답변 자료 갱신 / 기존 후보 판정 PASS (로컬) / 학습자 직접 구술 별도.

## B7-1-E44

**공식 질의:** 답변품질을 정량적으로 혹은 정성적으로 측정하기 위해 어떤 방법을 사용했는가?

**핵심 답변:** 실제 AI의 기초 문맥을 합성 표식으로 검사해 2/2회 통과했습니다.

**학습:** 7·12장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R05 / B7-1-T05

[answers](answers.md#b7-1-e44) · [explanations](explanations.md#b7-1-e44) · [evidence](evidence.md#b7-1-e44) · [reproduction](reproduction.md#b7-1-e44) · [expert-qa](expert-qa.md#b7-1-e44)

**상태:** 답변 자료 갱신 / 기존 후보 판정 NOT_VERIFIED / 학습자 직접 구술 별도.

## B7-1-E45

**공식 질의:** 도커와 VM의 차이는?

**핵심 답변:** Docker 컨테이너는 일반적으로 호스트 커널을 공유하고 VM은 별도 게스트 운영체제를 실행합니다.

**학습:** 2·13장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R09 / B7-1-T09

[answers](answers.md#b7-1-e45) · [explanations](explanations.md#b7-1-e45) · [evidence](evidence.md#b7-1-e45) · [reproduction](reproduction.md#b7-1-e45) · [expert-qa](expert-qa.md#b7-1-e45)

**상태:** 답변 자료 갱신 / 기존 후보 판정 NOT_VERIFIED / 학습자 직접 구술 별도.

## B7-1-E46

**공식 질의:** 서비스 전체적인 흐름을 그림으로 설명할 수 있는가?

**핵심 답변:** 브라우저에서 FastAPI가 인증·권한을 검증하고 DB 문맥과 AI 어댑터를 연결합니다.

**학습:** 3·4·5·6·7·10·13·15장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R02 / B7-1-T02; B7-1-R03 / B7-1-T03; B7-1-R04 / B7-1-T04; B7-1-R05 / B7-1-T05; B7-1-R06 / B7-1-T06; B7-1-R07 / B7-1-T07; B7-1-R09 / B7-1-T09

[answers](answers.md#b7-1-e46) · [explanations](explanations.md#b7-1-e46) · [evidence](evidence.md#b7-1-e46) · [reproduction](reproduction.md#b7-1-e46) · [expert-qa](expert-qa.md#b7-1-e46)

**상태:** 답변 자료 갱신 / 기존 후보 판정 PASS (로컬) / 학습자 직접 구술 별도.

## B7-1-E47

**공식 질의:** 타임존처리는 어떻게 고려했는가?

**핵심 답변:** DB·로그 시각은 UTC로 기록하고 관리자 일별 통계는 한국 표준시(KST)로 집계합니다.

**학습:** 4·10·13장 ([목차](../../README.md#13-장별-따라하기)) · B7-1-R06 / B7-1-T06; B7-1-R07 / B7-1-T07

[answers](answers.md#b7-1-e47) · [explanations](explanations.md#b7-1-e47) · [evidence](evidence.md#b7-1-e47) · [reproduction](reproduction.md#b7-1-e47) · [expert-qa](expert-qa.md#b7-1-e47)

**상태:** 답변 자료 갱신 / 기존 후보 판정 PASS (로컬) / 학습자 직접 구술 별도.

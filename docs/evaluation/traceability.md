# B7-1 요구사항·평가·검증 추적표

[공식 요구사항](../mission.md) · [확정 평가 원문](criteria.md). 내부 ID이며 공식 배점이 아니다. 원문 절별 요구사항 묶음, 세부 조건은 원문 우선. 주·하위 질문 각각에 ID를 부여한다. 관련 REQ/TEST는 참조 근거이며 평가 질문을 신규 필수 구현으로 해석하지 않는다. 필수 요구사항과 평가 질문의 로컬 시험 결과는 아래 상태에 반영했다. 실제 사용자 환경·외부 AI·배포·팀 협업은 [최신 제품 검증 기록](../progress.md#mission-next-20261212-02)에서 확인한다.

## 필수 요구사항 및 시험 계획

| REQ-ID | 원문 절 | 요구사항 | TEST-ID / 계획 | 코드·증거 | 상태 |
|---|---|---|---|---|---|
| B7-1-R01 | 1~3 | 프로젝트 문제·사용자·핵심 시나리오·정상 웹 앱 1개 | B7-1-T01: 문제 정의 및 서비스 동작 검증 | [시나리오·CLI·브라우저](../progress.md#필수-시험-id별-근거) | PASS |
| B7-1-R02 | 2.2 | GitHub 링크·README/기술문서·구조·API·DB·배포·역할·민감정보·DB 확인 가이드 | B7-1-T02: 필수 산출물 및 실제 링크/근거 확인 | [제품 문서 확보, 팀 증거 미확인](../progress.md#필수-시험-id별-근거) | NOT_VERIFIED |
| B7-1-R03 | 4.1 | 질문 입력 웹 UI 및 같은 화면 응답 | B7-1-T03: 질문 입력·응답 표시·실제 화면 확인 | [Chromium 루프백](../progress.md#필수-시험-id별-근거) | PASS |
| B7-1-R04 | 4.2 | 회원가입·로그인·인증별 접근 제어 | B7-1-T04: 성공/실패 로그인·비인증 차단·사용자 격리 | [세션·사용자 격리](../progress.md#필수-시험-id별-근거) | PASS |
| B7-1-R05 | 4.3 | FastAPI 서버에서 AI API 호출·키 노출 방지·문맥 유지 | B7-1-T05: AI 응답·직전 대화·서버 키 비노출 확인 | [로컬 HTTPS 모의 전송·문맥·서버 키](../evidence/mission-next-20261212-02.md#실행과-결과) | PASS (모의) |
| B7-1-R06 | 4.4 | DB 대화 누적·사용자/시각/질문/응답·사용자별 조회 | B7-1-T06: 누적·조회·사용자 경계·필드 확인 | [임시 SQLite·재시작·UTC](../progress.md#필수-시험-id별-근거) | PASS |
| B7-1-R07 | 4.5, 6.2 | 서버 로그 이벤트·DB 저장 성공/실패·입력 검증·오류 안내 | B7-1-T07: 정상/실패 로그 및 입력/DB 예외 시험 | [입력·로그·DB 실패](../progress.md#필수-시험-id별-근거) | PASS |
| B7-1-R08 | 4.5, 6.2 | AI 실패/타임아웃 및 비정상 종료 방지 | B7-1-T08: 타임아웃·실패 주입·안내 및 복구 검증 | [모의 HTTPS 429·502·504 및 복구](../evidence/mission-next-20261212-02.md#요청과-운영-로그) | PASS (모의) |
| B7-1-R09 | 4.6, 2.1 | 평가 시점 외부 접속 URL·배포/실행 및 환경 변수 문서 | B7-1-T09: 외부 네트워크 접속·재현·문서 확인 | [외부 URL 미확인](../progress.md#필수-시험-id별-근거) | NOT_VERIFIED |
| B7-1-R10 | 6.1 | 민감정보 환경 변수·.env 미업로드·.gitignore·키 목록 | B7-1-T10: 소스/Git 설정·비밀 노출 검사 | [Git 제외 규칙·모의 키](../progress.md#필수-시험-id별-근거) | PASS |
| B7-1-R11 | 4.7, 5, 6.3 | Python/FastAPI·SQLite 권장·브랜치/PR·팀원별 10회 이상·실제 역할 | B7-1-T11: 환경 및 실제 PR/커밋·역할 문서 대조 | [작업 브랜치 확보, 팀 증거 미확인](../progress.md#필수-시험-id별-근거) | NOT_VERIFIED |

## 평가 문항별 추적 (원문 순서)

| EVAL-ID | 구분 | 공식 평가 문항 | 관련 REQ / TEST | 답변·시연·증거 | 학습 장 / 준비 상태 | 시험 상태 |
|---|---|---|---|---|---|---|
| B7-1-E01 | 서비스 이해 / 주 | 우리 서비스는 어떤 문제를 해결하는 서비스인가? | B7-1-R01 / B7-1-T01 | [answers](answers.md#b7-1-e01) · [evidence](evidence.md#b7-1-e01) · [reproduction](reproduction.md#b7-1-e01) | 1장 / VERIFIED (로컬) | PASS (로컬) |
| B7-1-E02 | 서비스 이해 / 주 | 사용자는 우리 서비스를 통해 어떤 가치를 얻는가? | B7-1-R01 / B7-1-T01 | [answers](answers.md#b7-1-e02) · [evidence](evidence.md#b7-1-e02) · [reproduction](reproduction.md#b7-1-e02) | 1·9장 / VERIFIED (로컬) | PASS (로컬) |
| B7-1-E03 | 기술 스택 / 주 | 현재 기술 스택을 선택한 합리적인 근거가 있는가? | B7-1-R02 / B7-1-T02; B7-1-R11 / B7-1-T11 | [answers](answers.md#b7-1-e03) · [evidence](evidence.md#b7-1-e03) · [reproduction](reproduction.md#b7-1-e03) | 2·3장 / DRAFTED | NOT_VERIFIED |
| B7-1-E04 | 기술 스택 / 하위 | 다른 대안과 비교했을 때 현재 기술을 선택한 이유는 무엇인가? | B7-1-R02 / B7-1-T02; B7-1-R11 / B7-1-T11 | [answers](answers.md#b7-1-e04) · [evidence](evidence.md#b7-1-e04) · [reproduction](reproduction.md#b7-1-e04) | 3·4·6장 / DRAFTED | NOT_VERIFIED |
| B7-1-E05 | 확장성 / 주 | 현재 코드 및 시스템 구조는 사용자 증가를 감당할 수 있는가? | B7-1-R03 / B7-1-T03; B7-1-R05 / B7-1-T05; B7-1-R06 / B7-1-T06; B7-1-R09 / B7-1-T09; B7-1-R11 / B7-1-T11 | [answers](answers.md#b7-1-e05) · [evidence](evidence.md#b7-1-e05) · [reproduction](reproduction.md#b7-1-e05) | 3·12·13장 / DRAFTED | NOT_VERIFIED |
| B7-1-E06 | 확장성 / 하위 | 감당하기 어려워지는 지점은 어디인가? | B7-1-R05 / B7-1-T05; B7-1-R06 / B7-1-T06; B7-1-R09 / B7-1-T09; B7-1-R11 / B7-1-T11 | [answers](answers.md#b7-1-e06) · [evidence](evidence.md#b7-1-e06) · [reproduction](reproduction.md#b7-1-e06) | 4·7·8·13장 / DRAFTED | NOT_VERIFIED |
| B7-1-E07 | 확장성 / 하위 | 한계에 도달했을 때 어떤 구조로 확장하거나 변경할 수 있는가? | B7-1-R05 / B7-1-T05; B7-1-R06 / B7-1-T06; B7-1-R09 / B7-1-T09; B7-1-R11 / B7-1-T11 | [answers](answers.md#b7-1-e07) · [evidence](evidence.md#b7-1-e07) · [reproduction](reproduction.md#b7-1-e07) | 3·13장 / DRAFTED | NOT_VERIFIED |
| B7-1-E08 | 확장성 / 주 | 캐시정책이 적절하게 설정되어 있는가? | B7-1-R03 / B7-1-T03; B7-1-R09 / B7-1-T09 | [answers](answers.md#b7-1-e08) · [evidence](evidence.md#b7-1-e08) · [reproduction](reproduction.md#b7-1-e08) | 9·11·13장 / VERIFIED (로컬) | PASS (로컬) |
| B7-1-E09 | 확장성 / 주 | 배포시 사용자가 예전 캐시된 페이지를 보고 있다면 어떻게 무효화 할 수 있을까? | B7-1-R03 / B7-1-T03; B7-1-R09 / B7-1-T09 | [answers](answers.md#b7-1-e09) · [evidence](evidence.md#b7-1-e09) · [reproduction](reproduction.md#b7-1-e09) | 9·13장 / DRAFTED | NOT_VERIFIED |
| B7-1-E10 | 외부 서비스 의존성 / 주 | 외부 서비스(AI API 등)에 장애가 발생하면 우리 서비스는 어떻게 동작하는가? | B7-1-R05 / B7-1-T05; B7-1-R07 / B7-1-T07; B7-1-R08 / B7-1-T08 | [answers](answers.md#b7-1-e10) · [evidence](evidence.md#b7-1-e10) · [reproduction](reproduction.md#b7-1-e10) | 7·8·10장 / VERIFIED (로컬) | PASS (로컬) |
| B7-1-E11 | 외부 서비스 의존성 / 하위 | `429 Too Many Requests`가 발생하면 어떻게 처리하는가? | B7-1-R05 / B7-1-T05; B7-1-R07 / B7-1-T07; B7-1-R08 / B7-1-T08 | [answers](answers.md#b7-1-e11) · [evidence](evidence.md#b7-1-e11) · [reproduction](reproduction.md#b7-1-e11) | 8·10장 / VERIFIED (로컬) | PASS (로컬) |
| B7-1-E12 | 외부 서비스 의존성 / 하위 | 외부 서비스가 응답하지 않으면 얼마나 기다린 후 요청을 중단하는가? | B7-1-R05 / B7-1-T05; B7-1-R07 / B7-1-T07; B7-1-R08 / B7-1-T08 | [answers](answers.md#b7-1-e12) · [evidence](evidence.md#b7-1-e12) · [reproduction](reproduction.md#b7-1-e12) | 7·8장 / VERIFIED (로컬) | PASS (로컬) |
| B7-1-E13 | 외부 서비스 의존성 / 하위 | Timeout, Retry, Fallback 정책은 어떻게 구성되어 있는가? | B7-1-R05 / B7-1-T05; B7-1-R07 / B7-1-T07; B7-1-R08 / B7-1-T08 | [answers](answers.md#b7-1-e13) · [evidence](evidence.md#b7-1-e13) · [reproduction](reproduction.md#b7-1-e13) | 8장 / VERIFIED (로컬) | PASS (로컬) |
| B7-1-E14 | 외부 서비스 의존성 / 하위 | 다른 외부서비스로 쉽게 교체가 가능한 구조인가? | B7-1-R05 / B7-1-T05; B7-1-R11 / B7-1-T11 | [answers](answers.md#b7-1-e14) · [evidence](evidence.md#b7-1-e14) · [reproduction](reproduction.md#b7-1-e14) | 3·7장 / VERIFIED (로컬) | PASS (로컬) |
| B7-1-E15 | 장애 대응 및 로깅 / 주 | 서비스 장애가 발생했을 때 로그를 기반으로 원인을 파악하고 복구할 수 있는가? | B7-1-R07 / B7-1-T07; B7-1-R08 / B7-1-T08 | [answers](answers.md#b7-1-e15) · [evidence](evidence.md#b7-1-e15) · [reproduction](reproduction.md#b7-1-e15) | 8·10장 / VERIFIED (로컬) | PASS (로컬) |
| B7-1-E16 | 장애 대응 및 로깅 / 주 | 로그는 어디에, 어떤 형식으로 저장하는가? | B7-1-R07 / B7-1-T07; B7-1-R08 / B7-1-T08 | [answers](answers.md#b7-1-e16) · [evidence](evidence.md#b7-1-e16) · [reproduction](reproduction.md#b7-1-e16) | 10장 / VERIFIED (로컬) | PASS (로컬) |
| B7-1-E17 | 장애 대응 및 로깅 / 주 | 어떤 수준의 로그를 남겨야 하는가? | B7-1-R07 / B7-1-T07; B7-1-R08 / B7-1-T08 | [answers](answers.md#b7-1-e17) · [evidence](evidence.md#b7-1-e17) · [reproduction](reproduction.md#b7-1-e17) | 10·11장 / VERIFIED (로컬) | PASS (로컬) |
| B7-1-E18 | 장애 대응 및 로깅 / 주 | DB 또는 백엔드 서버에 장애가 발생하면 서비스는 어떻게 동작하는가? | B7-1-R06 / B7-1-T06; B7-1-R07 / B7-1-T07; B7-1-R08 / B7-1-T08 | [answers](answers.md#b7-1-e18) · [evidence](evidence.md#b7-1-e18) · [reproduction](reproduction.md#b7-1-e18) | 4·8·10장 / VERIFIED (로컬) | PASS (로컬) |
| B7-1-E19 | 장애 대응 및 로깅 / 하위 | DB 또는 서버에 장애가 발생할 수 있는 주요 원인은 무엇인가? | B7-1-R06 / B7-1-T06; B7-1-R07 / B7-1-T07; B7-1-R08 / B7-1-T08 | [answers](answers.md#b7-1-e19) · [evidence](evidence.md#b7-1-e19) · [reproduction](reproduction.md#b7-1-e19) | 4·10·13장 / DRAFTED | NOT_VERIFIED |
| B7-1-E20 | 장애 대응 및 로깅 / 하위 | 장애 발생 후 어떻게 감지하고 복구하는가? | B7-1-R06 / B7-1-T06; B7-1-R07 / B7-1-T07; B7-1-R08 / B7-1-T08 | [answers](answers.md#b7-1-e20) · [evidence](evidence.md#b7-1-e20) · [reproduction](reproduction.md#b7-1-e20) | 10·12·13장 / VERIFIED (로컬) | PASS (로컬) |
| B7-1-E21 | 인증 및 보안 / 주 | 인증(Authentication)과 인가(Authorization)는 어떻게 처리하는가? | B7-1-R04 / B7-1-T04; B7-1-R10 / B7-1-T10 | [answers](answers.md#b7-1-e21) · [evidence](evidence.md#b7-1-e21) · [reproduction](reproduction.md#b7-1-e21) | 5·6·11장 / VERIFIED (로컬) | PASS (로컬) |
| B7-1-E22 | 인증 및 보안 / 주 | 동일한 사용자가 여러 기기에서 동시에 접속하면 어떻게 처리하는가? | B7-1-R04 / B7-1-T04; B7-1-R10 / B7-1-T10 | [answers](answers.md#b7-1-e22) · [evidence](evidence.md#b7-1-e22) · [reproduction](reproduction.md#b7-1-e22) | 5·11장 / VERIFIED (로컬) | PASS (로컬) |
| B7-1-E23 | 인증 및 보안 / 주 | 악의적인 사용자 입력은 어떻게 검증하고 차단하는가? | B7-1-R03 / B7-1-T03; B7-1-R04 / B7-1-T04; B7-1-R07 / B7-1-T07; B7-1-R10 / B7-1-T10 | [answers](answers.md#b7-1-e23) · [evidence](evidence.md#b7-1-e23) · [reproduction](reproduction.md#b7-1-e23) | 6·9·11장 / VERIFIED (로컬) | PASS (로컬) |
| B7-1-E24 | 인증 및 보안 / 주 | 쿠키가 위변조되면 어떻게 탐지하고 대응하는가? | B7-1-R04 / B7-1-T04; B7-1-R10 / B7-1-T10 | [answers](answers.md#b7-1-e24) · [evidence](evidence.md#b7-1-e24) · [reproduction](reproduction.md#b7-1-e24) | 5·11장 / DRAFTED | NOT_VERIFIED |
| B7-1-E25 | 사용자 경험 및 예외 처리 / 주 | 응답 시간이 길어질 경우 사용자에게 진행 상태를 어떻게 안내하는가? | B7-1-R03 / B7-1-T03; B7-1-R05 / B7-1-T05; B7-1-R07 / B7-1-T07 | [answers](answers.md#b7-1-e25) · [evidence](evidence.md#b7-1-e25) · [reproduction](reproduction.md#b7-1-e25) | 8·9장 / VERIFIED (로컬) | PASS (로컬) |
| B7-1-E26 | 사용자 경험 및 예외 처리 / 주 | 오류가 발생했을 때 사용자에게 어떤 정보를 제공하는가? | B7-1-R03 / B7-1-T03; B7-1-R07 / B7-1-T07 | [answers](answers.md#b7-1-e26) · [evidence](evidence.md#b7-1-e26) · [reproduction](reproduction.md#b7-1-e26) | 8·9·10장 / VERIFIED (로컬) | PASS (로컬) |
| B7-1-E27 | 사용자 경험 및 예외 처리 / 주 | 클라이언트의 네트워크가 느리거나 연결이 끊어지면 어떻게 처리하는가? | B7-1-R03 / B7-1-T03; B7-1-R07 / B7-1-T07 | [answers](answers.md#b7-1-e27) · [evidence](evidence.md#b7-1-e27) · [reproduction](reproduction.md#b7-1-e27) | 8·9장 / VERIFIED (로컬) | PASS (로컬) |
| B7-1-E28 | 사용자 경험 및 예외 처리 / 주 | 요청 실패 후 사용자가 안전하게 다시 시도할 수 있는가? | B7-1-R03 / B7-1-T03; B7-1-R07 / B7-1-T07 | [answers](answers.md#b7-1-e28) · [evidence](evidence.md#b7-1-e28) · [reproduction](reproduction.md#b7-1-e28) | 8·9·12장 / VERIFIED (로컬) | PASS (로컬) |
| B7-1-E29 | 사용자 경험 및 예외 처리 / 주 | UI/UX를 고려했는가? | B7-1-R03 / B7-1-T03 | [answers](answers.md#b7-1-e29) · [evidence](evidence.md#b7-1-e29) · [reproduction](reproduction.md#b7-1-e29) | 1·9장 / VERIFIED (로컬) | PASS (로컬) |
| B7-1-E30 | 사용자 경험 및 예외 처리 / 하위 | 서비스 목적에 맞는 UI/UX인가? | B7-1-R03 / B7-1-T03 | [answers](answers.md#b7-1-e30) · [evidence](evidence.md#b7-1-e30) · [reproduction](reproduction.md#b7-1-e30) | 1·9장 / VERIFIED (로컬) | PASS (로컬) |
| B7-1-E31 | 사용자 경험 및 예외 처리 / 하위 | UI와 UX의 차이는? | B7-1-R03 / B7-1-T03 | [answers](answers.md#b7-1-e31) · [evidence](evidence.md#b7-1-e31) · [reproduction](reproduction.md#b7-1-e31) | 9장 / DRAFTED | NOT_VERIFIED |
| B7-1-E32 | 비동기 처리 / 주 | `await` 키워드는 무엇을 의미하는가? | B7-1-R05 / B7-1-T05; B7-1-R07 / B7-1-T07 | [answers](answers.md#b7-1-e32) · [evidence](evidence.md#b7-1-e32) · [reproduction](reproduction.md#b7-1-e32) | 7·8장 / DRAFTED | NOT_VERIFIED |
| B7-1-E33 | 비동기 처리 / 하위 | 비동기 처리는 어떤 원리로 동작하는가? | B7-1-R05 / B7-1-T05; B7-1-R07 / B7-1-T07 | [answers](answers.md#b7-1-e33) · [evidence](evidence.md#b7-1-e33) · [reproduction](reproduction.md#b7-1-e33) | 7·8장 / DRAFTED | NOT_VERIFIED |
| B7-1-E34 | 비동기 처리 / 하위 | 이벤트 루프(Event Loop)는 무엇인가? | B7-1-R05 / B7-1-T05; B7-1-R07 / B7-1-T07 | [answers](answers.md#b7-1-e34) · [evidence](evidence.md#b7-1-e34) · [reproduction](reproduction.md#b7-1-e34) | 8장 / DRAFTED | NOT_VERIFIED |
| B7-1-E35 | 웹 표준 및 접근성 / 주 | 웹 표준과 접근성 기준을 준수하고 있는가? | B7-1-R03 / B7-1-T03 | [answers](answers.md#b7-1-e35) · [evidence](evidence.md#b7-1-e35) · [reproduction](reproduction.md#b7-1-e35) | 9·12장 / DRAFTED | NOT_VERIFIED |
| B7-1-E36 | 웹 표준 및 접근성 / 하위 | 키보드의 `Tab` 키만으로 모든 주요 기능과 버튼에 접근할 수 있는가? | B7-1-R03 / B7-1-T03 | [answers](answers.md#b7-1-e36) · [evidence](evidence.md#b7-1-e36) · [reproduction](reproduction.md#b7-1-e36) | 9·12장 / VERIFIED (로컬) | PASS (로컬) |
| B7-1-E37 | 웹 표준 및 접근성 / 주 | 오픈그래프, 파비콘이 설정되어 있는가? | B7-1-R03 / B7-1-T03; B7-1-R09 / B7-1-T09 | [answers](answers.md#b7-1-e37) · [evidence](evidence.md#b7-1-e37) · [reproduction](reproduction.md#b7-1-e37) | 9·13장 / VERIFIED (로컬) | PASS (로컬) |
| B7-1-E38 | 웹 표준 및 접근성 / 주 | 다국어처리는 어떤식으로 처리했는가? | B7-1-R03 / B7-1-T03 | [answers](answers.md#b7-1-e38) · [evidence](evidence.md#b7-1-e38) · [reproduction](reproduction.md#b7-1-e38) | 9장 / DRAFTED | NOT_VERIFIED |
| B7-1-E39 | 코드 품질 및 유지보수성 / 주 | 현재 코드 구조를 다른 개발자가 쉽게 이해할 수 있는가? | B7-1-R02 / B7-1-T02; B7-1-R11 / B7-1-T11 | [answers](answers.md#b7-1-e39) · [evidence](evidence.md#b7-1-e39) · [reproduction](reproduction.md#b7-1-e39) | 2·3·6·14장 / DRAFTED | NOT_VERIFIED |
| B7-1-E40 | 코드 품질 및 유지보수성 / 주 | 새로운 작업자가 코드베이스를 빠르게 파악하고 수정할 수 있는가? | B7-1-R02 / B7-1-T02; B7-1-R11 / B7-1-T11 | [answers](answers.md#b7-1-e40) · [evidence](evidence.md#b7-1-e40) · [reproduction](reproduction.md#b7-1-e40) | 2·12·14장 / DRAFTED | NOT_VERIFIED |
| B7-1-E41 | 코드 품질 및 유지보수성 / 주 | 각 모듈의 책임과 의존관계가 명확하게 분리되어 있는가? | B7-1-R02 / B7-1-T02; B7-1-R11 / B7-1-T11 | [answers](answers.md#b7-1-e41) · [evidence](evidence.md#b7-1-e41) · [reproduction](reproduction.md#b7-1-e41) | 3·4·5·6·7장 / VERIFIED (로컬) | PASS (로컬) |
| B7-1-E42 | 코드 품질 및 유지보수성 / 주 | 불필요한 API요청이 있는가? | B7-1-R05 / B7-1-T05; B7-1-R11 / B7-1-T11 | [answers](answers.md#b7-1-e42) · [evidence](evidence.md#b7-1-e42) · [reproduction](reproduction.md#b7-1-e42) | 6·7·9·12장 / VERIFIED (로컬) | PASS (로컬) |
| B7-1-E43 | LLM / 주 | LLM 답변 품질을 개선하기 위해 어떤 노력을 했는가? | B7-1-R05 / B7-1-T05 | [answers](answers.md#b7-1-e43) · [evidence](evidence.md#b7-1-e43) · [reproduction](reproduction.md#b7-1-e43) | 7·12장 / VERIFIED (로컬) | PASS (로컬) |
| B7-1-E44 | LLM / 주 | 답변품질을 정량적으로 혹은 정성적으로 측정하기 위해 어떤 방법을 사용했는가? | B7-1-R05 / B7-1-T05 | [answers](answers.md#b7-1-e44) · [evidence](evidence.md#b7-1-e44) · [reproduction](reproduction.md#b7-1-e44) | 7·12장 / DRAFTED | NOT_VERIFIED |
| B7-1-E45 | 인프라 / 주 | 도커와 VM의 차이는? | B7-1-R09 / B7-1-T09 | [answers](answers.md#b7-1-e45) · [evidence](evidence.md#b7-1-e45) · [reproduction](reproduction.md#b7-1-e45) | 2·13장 / DRAFTED | NOT_VERIFIED |
| B7-1-E46 | 인프라 / 주 | 서비스 전체적인 흐름을 그림으로 설명할 수 있는가? | B7-1-R02 / B7-1-T02; B7-1-R03 / B7-1-T03; B7-1-R04 / B7-1-T04; B7-1-R05 / B7-1-T05; B7-1-R06 / B7-1-T06; B7-1-R07 / B7-1-T07; B7-1-R09 / B7-1-T09 | [answers](answers.md#b7-1-e46) · [evidence](evidence.md#b7-1-e46) · [reproduction](reproduction.md#b7-1-e46) | 3·4·5·6·7·10·13·15장 / VERIFIED (로컬) | PASS (로컬) |
| B7-1-E47 | 인프라 / 주 | 타임존처리는 어떻게 고려했는가? | B7-1-R06 / B7-1-T06; B7-1-R07 / B7-1-T07 | [answers](answers.md#b7-1-e47) · [evidence](evidence.md#b7-1-e47) · [reproduction](reproduction.md#b7-1-e47) | 4·10·13장 / VERIFIED (로컬) | PASS (로컬) |

## 평가 설명 및 검증 기록

로컬 제품 시험 범위에서 29개 문항을 확인했으며 18개는 NOT_VERIFIED로 남겼다. 문항마다 실제 제품의 답변·근거와 시험 범위를 [평가 ID별 제품 근거](../progress.md#평가-id별-제품-근거)에서 확인할 수 있다. 실제 팀 기여, 외부 접속, 사용자의 독립 재현과 구술 평가는 미확인이다.

후속 시험은 [Chromium 캡처와 평가 ID별 새 근거](../evidence/mission-next-20261212-02.md)를 참조한다.

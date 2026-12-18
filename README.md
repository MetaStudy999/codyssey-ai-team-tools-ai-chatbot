# 미션 B7-1 · AI Chatbot

웹 기반 AI 챗봇 서비스 개발 프로젝트 — Linux·웹·DB·AI API를 통합해 로그인한 사용자의 질문에 응답하고 외부에서 접속 가능한 서비스를 개발한다.

> **main 통합 기준 (2026-12-18 KST):** 제품 소스와 기존 main 교안·평가·승인 디자인을 함께 관리한다. [실제 서비스](https://b7-1-chatbot-staging.up.railway.app/) · [통합 기준 제품 커밋](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/commit/a8c29dfa702a566dfc0039d670d653b4fd975807) · [서비스 기술 문서](docs/service.md) · [22개 문항 검증 결과](#22문항-실제-구현웹-서비스-검증-2026-12-18-kst). Railway는 기존 제품 브랜치와 배포를 유지하며 이번 통합은 별도 재배포를 포함하지 않는다.

**대상별 바로가기:** [AI 평가·전문가](docs/evaluation/EVALUATION_GUIDE.md) · [입문자](#13-장별-따라하기) · [개발자](#12-빠른-시작) · [디자인 시안](docs/design/README.md) · [발표·포트폴리오](#19-발표-및-포트폴리오) · [AI 운영 지침](AGENTS.md) · [AI 전문팀·통합 하네스](harness/README.md) · [통합 설계·개발 방법론](docs/engineering-design-standard.md) · [지식 탐색·업무 용어](docs/knowledge/README.md) · [단계별 개선 계획](docs/engineering-improvement-plan.md) · [평가·슬라이드·발표 통합 안내](docs/presentation/README.md)

## 01. 프로젝트 소개
웹 기반 AI 챗봇 서비스 개발 프로젝트 — Linux·웹·DB·AI API를 통합해 로그인한 사용자의 질문에 응답하고 외부에서 접속 가능한 서비스를 개발한다.

## 02. 프로젝트 기본 정보
| 항목 | 내용 |
|---|---|
| 미션 | B7-1 |
| 분야 | AI/SW 기초 · Term Project |
| 학습시간 | 120시간 (공식 기준, 실제 투입 시간 아님) |
| 학습 목차 | 15장 (신규) |
| 필수/선택 | 필수 |
| 저장소 | https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot |

[공식 미션](docs/mission.md) · [공통 양식](README_TEMPLATE.md) · [맞춤형 운영 전략](docs/mission-profile.md)

## 03. 문제 정의
개별 기술을 서비스로 통합하여 사용자 질문에 응답하고 대화 맥락을 유지하며 장애를 추적할 수 있는 웹 애플리케이션이 필요하다. 실제 타겟과 핵심 시나리오는 팀이 기획 단계에서 확정한다.

## 04. 학습 목표
FastAPI 요청/응답·인증·접근 제어, AI 호출 및 문맥 유지, DB 저장/조회, 예외·로그 추적, PR 기반 팀 협업 및 배포를 설명한다.

## 05. 구현 현황
공식 미션·확정 평가 원문 및 15장 목차를 유지한다. 제품 기준은 `a8c29dfa702a566dfc0039d670d653b4fd975807` ([PR #45](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/45))이며 회원가입·승인·로그인·역할별 화면, 사용자별 대화 및 SQLite 저장, 실제 AI/자동 대체 응답 표시, 오류·운영 기록을 구현했다. 2026-12-18 확인한 기존 배포와 CI·실제 웹 근거 및 부분 충족 사항은 아래 [22문항 검증표](#22문항-실제-구현웹-서비스-검증-2026-12-18-kst)에 기록했다. 과거 12/17 이력은 [이전 main](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/bef6733a3b5cbe5ca0f01a10d8bbd69b482949dd/README.md)에 보존되어 있다.

[10단계 진행 현황](docs/progress.md)

## 06. 핵심 기능
필수: 로그인 사용자 질문/응답 웹 UI, 회원가입·로그인 및 접근 제어, 서버 AI API 호출·문맥 유지, 사용자별 대화 저장/추적, 로그·오류·입력 검증, 외부 접속, PR 및 팀원별 유의미한 커밋 10회 이상, 기술 문서·DB 확인 가이드.

## 07. 기술 스택
Python 3.12·FastAPI가 HTTP를 처리하고 SQLite가 계정·대화를 보관한다. HTML·CSS·JavaScript 웹 화면과 서버 HTTPX AI 어댑터를 사용한다. 비밀값은 환경 변수로 관리하며 브라우저로 보내지 않는다.

## 08. 시스템 아키텍처
**초기 목표 설계 및 현재 제품의 핵심 요청 흐름:**

웹 사용자 → 인증/접근 제어 → FastAPI → 입력 검증·대화 문맥 → 서버 AI API → 응답 반환 및 DB 누적 저장 → 사용자별 조회. 서버 로그로 요청·AI·DB 이벤트 추적. 외부 접속 가능 Railway 환경은 실제 제품 브랜치에서 구현·배포되었다.

## 09. 내부 동작 원리
로그인 확인 → 질문 수신·검증 → 이전 대화 구성 → AI 호출(타임아웃/실패 처리) → 응답 표시·DB 저장 → 사용자의 로그 조회. 비인증 요청과 다른 사용자 데이터 접근을 차단한다.

## 10. 프로젝트 구조

**처음 보는 사람과 AI의 탐색 순서:** [통합 설계 표준](docs/engineering-design-standard.md) → [업무 지식 지도](docs/knowledge/README.md) → [데이터 사전·ERD](docs/knowledge/database.md) → [API·코드·시험 연결](docs/knowledge/traceability.yaml) → [개선 실행 기록](docs/engineering-improvement-execution.md) → [평가·발표 연결](docs/presentation/README.md). 기존 공식 평가 및 15장 교안은 유지한다.

[미션](docs/mission.md), [확정 평가](docs/evaluation/criteria.md), [추적표](docs/evaluation/traceability.md), [보관 자료](backup/). [백엔드](src/backend/chatbot/) · [프런트엔드](src/frontend/), [환경 변수 예시](.env.example), [시험](tests/).

[승인 디자인 원본](docs/design/README.md) · [공식 평가 및 근거](docs/evaluation/EVALUATION_GUIDE.md).

## 11. 개발환경
Python 3.12로 확인했다. FastAPI 등 고정한 직접 의존성은 [requirements.txt](requirements.txt)에 있다.

## 12. 빠른 시작
승인된 실습 환경에서 저장소를 내려받아 루트에서 실행한다. 기본값은 모의 모드이며 운영 데이터나 실제 AI 키를 사용하지 않는다.

```bash
git clone https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot.git
cd codyssey-ai-team-tools-ai-chatbot
git switch main
```

```bash
python3 -m venv .venv-b71
. .venv-b71/bin/activate
python -m pip install -r requirements.txt
CHAT_DB_PATH=data/chatbot-demo.sqlite3 AI_MODE=mock python -m uvicorn chatbot.app:create_app --factory --host 127.0.0.1 --port 8000 --no-access-log
```

`http://127.0.0.1:8000/`를 열고 테스트 계정을 등록한 뒤 로그인한다. 질문을 보내고 직전 질문의 내용을 다시 물어보면 모의 문맥 응답과 내 대화 기록을 확인할 수 있다. 기본 모의 모드에는 API 키가 필요 없다. `.env` 설정이 필요한 경우 [.env.example](.env.example)과 [환경 설정](docs/service.md#환경-설정)을 참조한다.

사용하는 환경 변수는 `CHAT_DB_PATH`, `CHAT_SESSION_SECONDS`, `AI_MODE`, `AI_API_URL`, `AI_MODEL`, `AI_API_KEY`, `AI_TIMEOUT_SECONDS`다. 환경 변수 값이 `.env` 설정보다 우선한다.

## 13. 장별 따라하기

공식 미션 및 평가항목을 근거로 새롭게 구성한 15장 학습 목차이다. 과거 자료는 [원본 백업](backup/)에서 참고하며 15장 신규 교안·실습을 작성했다. 장별 문서 및 시험 상태는 작성 시점 기준이다. 평가 질문에서 다루는 기술은 학습 주제로 포함하되 공식 평가 문항 자체는 별도 문서에 유지한다. 원문에 명시되지 않은 기능은 설계 대안·검토 주제이며 신규 필수 구현 조건이 아니다.

### 제1장. 미션 이해와 서비스 기획

[제1장 따라하기 교안](docs/chapters/01-mission-and-service-planning.md) · [제1장 실습](docs/labs/01-mission-and-service-planning.md) — 문서 작성 완료, 실제 실습 미검증.

- 1.1 해결할 문제·타겟 사용자·서비스 가치 정의
- 1.2 핵심 사용자 시나리오와 공식 필수 결과물
- 1.3 기능 범위·학습 목표·팀 역할 설계

### 제2장. 개발환경 및 협업 체계 구축

[제2장 따라하기 교안](docs/chapters/02-environment-and-team-collaboration.md) · [제2장 실습](docs/labs/02-environment-and-team-collaboration.md) — 문서 작성 완료, 실제 실습 미검증.

- 2.1 Linux·Python·FastAPI 개발환경과 버전 확인
- 2.2 GitHub 저장소·브랜치 전략·기능별 작업 분담
- 2.3 PR 검토·병합과 실제 팀원별 유의미한 커밋 기록
- 2.4 환경 변수 예시·비밀 파일 제외 및 초기 실행 계획

### 제3장. 시스템 아키텍처와 기술 선택

[제3장 따라하기 교안](docs/chapters/03-architecture-and-technology.md) · [제3장 실습](docs/labs/03-architecture-and-technology.md) — 설계 문서 완료, 실제 서비스 미검증.

- 3.1 웹 UI·백엔드·AI API·DB·로그의 역할
- 3.2 요청·응답 및 데이터 흐름 설계
- 3.3 기술 선택 근거·대안 및 컴포넌트 책임 분리
- 3.4 API 계약·오류 모델 및 확장 지점 설계

### 제4장. 데이터베이스 설계와 대화 저장

[제4장 따라하기 교안](docs/chapters/04-database-and-chat-storage.md) · [제4장 실습](docs/labs/04-database-and-chat-storage.md) — 독립 시험 8/8 PASS, 인증·서비스 통합 및 사용자 환경 미검증.

- 4.1 관계형 DB·SQLite 권장 이유 및 대안
- 4.2 사용자·대화 테이블과 ERD 및 필수 필드
- 4.3 데이터 접근 계층·저장·조회·트랜잭션
- 4.4 사용자별 조회·DB 확인 가이드 및 시간대 처리

### 제5장. 회원가입·로그인 및 접근 제어

[제5장 따라하기 교안](docs/chapters/05-authentication-and-access-control.md) · [제5장 실습](docs/labs/05-authentication-and-access-control.md) — 독립 시험 10/10 PASS, 실제 서비스·사용자 환경 미검증.

- 5.1 인증(Authentication)과 인가(Authorization)
- 5.2 회원가입·로그인·비밀번호 보호
- 5.3 세션 또는 토큰 및 다중 기기·쿠키 위변조 대응 설계
- 5.4 비로그인 차단·사용자별 데이터 접근 검증

### 제6장. FastAPI 백엔드와 API 구현

[제6장 따라하기 교안](docs/chapters/06-fastapi-backend-and-api.md) · [제6장 실습](docs/labs/06-fastapi-backend-and-api.md) — HTTP 독립 시험 9/9 PASS, 전체 서비스 미검증.

- 6.1 라우팅·요청/응답 모델·입력 검증
- 6.2 챗봇 및 대화 조회 API와 상태 코드
- 6.3 핵심 함수와 모듈 책임·예외 처리
- 6.4 요청/응답 예시 및 API 명세 작성

### 제7장. AI API 연동과 대화 문맥 유지

[제7장 따라하기 교안](docs/chapters/07-ai-api-and-context.md) · [제7장 실습](docs/labs/07-ai-api-and-context.md) — 독립 모의 HTTP 시험 9/9 PASS, 실제 외부 연동 미검증.

- 7.1 서버에서 AI 호출 및 키 노출 방지
- 7.2 프롬프트·최근 N개/사용자별 문맥 구성 전략
- 7.3 외부 응답과 대화 DB 저장의 처리 흐름
- 7.4 AI 답변 품질 개선 및 정량·정성 측정 방법

### 제8장. 비동기 처리와 외부 API 장애 대응

[제8장 따라하기 교안](docs/chapters/08-async-and-external-failure.md) · [제8장 실습](docs/labs/08-async-and-external-failure.md) — 비동기 모의 HTTP 시험 10/10 PASS, 실제 서비스 미검증.

- 8.1 async/await·이벤트 루프 및 블로킹 작업 구분
- 8.2 타임아웃·429·외부 서비스 실패 처리
- 8.3 Retry/Fallback 및 제공자 교체의 설계 대안
- 8.4 네트워크 단절·중복 요청·안전한 재시도 검토

### 제9장. 웹 챗봇 UI와 사용자 경험

[제9장 따라하기 교안](docs/chapters/09-web-chat-ui-and-ux.md) · [제9장 실습](docs/labs/09-web-chat-ui-and-ux.md) — 오프라인 브라우저/HTTP 시험 9/9 PASS, 실제 네트워크 미검증.

- 9.1 로그인 상태에서 질문·응답 및 대화 조회 화면
- 9.2 응답 지연·진행 상태·오류 안내·재시도 흐름
- 9.3 UI/UX·반응형·키보드 Tab 접근성 점검
- 9.4 웹 표준·파비콘·오픈그래프·다국어 적용 여부 검토

### 제10장. 운영 로그와 장애 진단

[제10장 따라하기 교안](docs/chapters/10-operational-logs-and-diagnostics.md) · [제10장 실습](docs/labs/10-operational-logs-and-diagnostics.md) — 로그·장애 주입 시험 10/10 PASS, 실제 운영 미검증.

- 10.1 요청 수신·AI 호출/응답·DB 저장 성공/실패 이벤트
- 10.2 로그 위치·형식·수준·request_id 및 시간대
- 10.3 DB/백엔드 장애 원인·감지·복구
- 10.4 로그를 통한 실제 오류 추적 및 민감정보 제외

### 제11장. 보안 및 설정 관리

[제11장 따라하기 교안](docs/chapters/11-security-and-configuration.md) · [제11장 실습](docs/labs/11-security-and-configuration.md) — 독립 보안 시험 9/9 PASS, 실제 운영 통합 미검증.

- 11.1 환경 변수·.env 예시·.gitignore 및 키 목록
- 11.2 입력 검증·악의적인 입력과 데이터 접근 보호
- 11.3 인증·인가·쿠키 및 비밀 노출 검증
- 11.4 테스트 데이터와 운영 데이터 분리

### 제12장. 통합 실습 및 품질 검증

[제12장 따라하기 교안](docs/chapters/12-integration-and-quality-verification.md) · [제12장 실습](docs/labs/12-integration-and-quality-verification.md) — 오프라인 통합 시험 8/8 PASS, 실제 서비스 미검증.

- 12.1 회원가입·로그인·질문·문맥·대화 저장/조회 통합 시험
- 12.2 인증 실패·사용자 격리·입력 오류·AI/DB 실패 검증
- 12.3 불필요한 API 요청·코드 구조·유지보수성 점검
- 12.4 측정 조건·응답 시간·실제 로그와 화면 증거

### 제13장. 외부 배포 및 운영 확장

[제13장 따라하기 교안](docs/chapters/13-deployment-and-operational-scaling.md) · [제13장 실습](docs/labs/13-deployment-and-operational-scaling.md) — 배포 준비 7/7 및 기존 통합 8/8 PASS, 실제 외부 배포 미검증.

- 13.1 배포 환경·Docker와 VM의 차이 및 선택 근거
- 13.2 실행 방법·환경 변수·평가 시점 외부 URL 확인
- 13.3 캐시 정책·배포 후 캐시 무효화 검토
- 13.4 사용자 증가·병목·확장 구조 및 한계 분석

### 제14장. 팀 협업 결과 및 기술 문서

[제14장 따라하기 교안](docs/chapters/14-team-collaboration-and-technical-documentation.md) · [제14장 실습](docs/labs/14-team-collaboration-and-technical-documentation.md) — 독립 8/8 및 회귀 15/15 PASS, 실제 협업 조건 미검증.

- 14.1 브랜치·PR·병합과 팀원별 유의미한 커밋 10회 이상 대조
- 14.2 실제 개인별 역할·작업 요약과 AI 기여 구분
- 14.3 프로젝트 개요·아키텍처·API·DB·배포 문서
- 14.4 DB 조회 API/화면/SQL 등 확인 가이드 정리

### 제15장. 최종 통합 시연과 제출 자료

[제15장 따라하기 교안](docs/chapters/15-final-demo-and-deliverables.md) · [제15장 실습](docs/labs/15-final-demo-and-deliverables.md) — 오프라인 시연 8/8 및 회귀 23/23 PASS, 전체 교안 15/15장 작성 완료, 실제 최종 인수 미검증.

- 15.1 실제 외부 접속과 사용자 시나리오 시연
- 15.2 필수 산출물·실행 방법·검증 근거 정리
- 15.3 기술 선택·실제 구현 한계 및 확장 제안
- 15.4 포트폴리오용 성과·기여·공개 범위 정리

## 14. 실행 화면 및 시연
[실제 챗봇](https://b7-1-chatbot-staging.up.railway.app/)에서 회원가입/로그인 → 질문·이전 문맥 응답 → 내 로그 조회 순서로 시연한다. 외부 장애를 강제로 주입하지 말고 격리 CI의 오류/타임아웃 결과를 사용한다.

**디자인 시안:** [Codyssey AI 챗봇 UI 프로토타입](docs/design/README.md) · [실행형 HTML](docs/design/prototype.html) · [고객용 확정 디자인 원본](docs/design/customer-screen-approved.webp). 현재 시안은 브라우저 내 예시 응답과 데모 로그인만 제공하며 FastAPI·실제 인증·AI API·SQLite·외부 배포와 연결되지 않았다. 디자인 검토 자료이며 실제 기능 구현 또는 미션 인수 증거로 계산하지 않는다.

## 15. 기능 시험 및 검증
로그인/비로그인·사용자 격리, 빈 입력·길이, AI 성공/실패/타임아웃, 대화 저장·조회·DB 오류, 로그 이벤트, 배포 외부 접속, 실제 PR/커밋·팀 문서 일치 여부를 시험 대상으로 관리한다.

[요구사항·시험 추적표](docs/evaluation/traceability.md). 시험 계획과 실제 결과를 구분한다. 기준 제품의 실제 자동 시험은 상단 CI에서 확인되며, 새로운 후보의 결과와 구분한다.


제품 시험은 저장소 루트에서 수행한다.

```bash
python -W error::ResourceWarning -m unittest discover -s tests -p test_app.py -v
python -m pip install 'playwright==1.58.0'
python -m playwright install --only-shell chromium
python -W error::ResourceWarning -m unittest discover -s tests -p test_browser.py -v
python -W error::ResourceWarning -m unittest discover -s tests -p test_live_transport.py -v
```

브라우저와 HTTPS 전송 시험은 로컬 루프백 소켓을 사용한다. HTTPS 시험은 OpenSSL 명령으로 임시 인증서를 생성한다. 모든 시험은 임시 DB와 모의 AI를 사용한다. [실행 결과](docs/progress.md#mission-next-20261212-02) · [평가 추적표](docs/evaluation/traceability.md).

## 16. 평가 준비
[공식 평가 원문](docs/evaluation/criteria.md) · [요구사항 및 평가 추적표](docs/evaluation/traceability.md) · [미션 요구사항](docs/mission.md)

기존 확정 평가 원문을 유지했으며 주 질문과 하위 질문을 분리하여 47개 추적 ID로 연결했다. 이는 내부 관리 단위 수이며 공식 배점이 아니다. 문항별 평가 사전 설계 및 학습 장 연결을 반영했다. 최신 제품 코드와 실행 근거는 상단 제품 브랜치 및 PR에서 확인한다. 기존 47개 내부 추적 상태의 전수 재판정 및 학습자의 실제 구술 평가는 별도이다.

[실전 평가 안내](docs/evaluation/EVALUATION_GUIDE.md) · [답변 초안](docs/evaluation/answers.md) · [근거 목록](docs/evaluation/evidence.md) · [재현 계획](docs/evaluation/reproduction.md) · [모의 평가](docs/evaluation/rehearsal.md). 공식 채점 방식 및 점수는 확인되지 않았다.

### OCR 평가 체크리스트 (22문항)

사용자가 제공한 문자 인식(OCR, Optical Character Recognition) 결과를 기준으로 원문과 순서를 유지한다. 기존 평가 원문 및 47개 내부 추적 ID와 별도로 관리한다. 체크 표시는 실제 평가 또는 검증 근거를 확인한 뒤 적용하며, 빈 체크박스는 합격·불합격 판정이 아니다.

#### 1. 서비스 기능 및 동작 평가 (7문항)

- [ ] 웹 UI에서 질문 입력이 가능하고, 응답이 화면에 출력된다.
- [ ] 질문 입력 → 서버 처리 → AI API 호출 → 응답 출력 흐름이 끊김 없이 동작한다.
- [ ] 사용자 질문/AI 응답이 DB에 저장된다(최소: 사용자/시간/질문/응답 추적 가능).
- [ ] 사용자 기준으로 대화 로그 조회/추적이 가능하다(내 로그 화면/조회 API/관리자 조회/제공 스크립트 중 1개 이상).
- [ ] AI API 실패/타임아웃 상황에서 서비스가 비정상 종료되지 않는다.
- [ ] 오류 발생 시 사용자에게 오류 안내(메시지/상태코드 등)가 제공된다.
- [ ] 사용자 입력 검증(빈 입력/길이 제한 등) 로직이 최소 1개 이상 존재한다.

#### 2. 소스코드 구조 및 구현 평가 (8문항)

- [ ] FastAPI 프로젝트 구조가 역할 단위로 구분되어 있다(예: router/api, service, model/schema 등).
- [ ] API 라우트가 목적에 맞게 분리되어 있다(예: auth, chat, logs 등).
- [ ] 요청/응답 스키마를 사용하거나, 입력/출력 형식을 일관되게 관리한다.
- [ ] 인증 처리 로직이 코드 상에서 분리/재사용 가능하게 구성되어 있다(예: dependency, middleware 등).
- [ ] DB 접근 로직이 라우터에 과도하게 섞이지 않고 분리되어 있다(모델/CRUD/리포지토리 등 형태 자유).
- [ ] 민감정보(API 키 등)가 코드에 하드코딩되어 있지 않다(환경 변수 기반).
- [ ] .env 예시 제공 및 .gitignore 적용으로 민감정보가 저장소에 노출되지 않는다.
- [ ] PR 기반 머지 기록이 존재하고, 작업 브랜치 흐름이 확인된다.

#### 3. 설계 원리 및 기술 이해도 평가 (7문항)

- [ ] REST 관점에서 API가 목적에 맞는 엔드포인트/메서드로 설계되어 있다(일관성/예측 가능성).
- [ ] 인증/인가가 “왜 필요한지”가 서비스 흐름에 반영되어 있다(비로그인 접근 제한 근거가 동작으로 확인).
- [ ] AI API 호출이 서버에서 수행되어 클라이언트에 키가 노출되지 않는다.
- [ ] AI 호출 실패/지연을 고려한 정책이 코드/동작으로 확인된다(타임아웃, 예외 처리, 사용자 안내).
- [ ] 대화 로그를 왜 저장하는지(추적/운영/개선) 목적이 문서 또는 기능(로그 조회/확인 절차)로 이어진다.
- [ ] 로그에 “운영 추적에 필요한 사건(요청/AI/DB)”이 남아, 문제 발생 시 원인 추적이 가능하다.
- [ ] 협업 산출물(문서의 역할/작업 요약)이 Git 이력(커밋/PR)과 크게 모순되지 않는다.

### 22문항 실제 구현·웹 서비스 검증 (2026-12-18 KST)

**사전 자가 검증 결과: 20/22 충족(90.9%), 2/22 부분 충족, 확인된 미충족 0개.** 공식 합격 판정 또는 배점이 아니다. 위 OCR 원문 체크리스트를 그대로 보존하고, 아래 EV01~EV22를 같은 순서로 대응한다. 기존 47개 내부 추적표와는 별도 집계다.

| 평가 영역 | 문항 수 | 충족 | 부분 충족 | 미충족 |
|---|---:|---:|---:|---:|
| 서비스 기능 및 동작 | 7 | 6 | 1 | 0 |
| 소스코드 구조 및 구현 | 8 | 8 | 0 | 0 |
| 설계 원리 및 기술 이해도 | 7 | 6 | 1 | 0 |
| **합계** | **22** | **20** | **2** | **0** |

#### 검증 기준과 증거

- **충족**: 해당 기능이 실제 구현되고 동일 소스의 관련 자동 시험 또는 실제 운영 증거로 뒷받침됨. 단, 모든 항목을 최신 웹에서 직접 재실행했다는 뜻은 아니다.
- **부분 충족**: 구현 또는 증거 일부가 확인되지만 최신 실서비스 전 과정 또는 협업 귀속에 중요한 확인 자료가 부족함. **미충족**: 요구 기능이 없거나 실패한 것이 확인됨.
- 검증 대상은 기본 브랜치(main)의 안내 문서와 구별되는 배포용 제품 브랜치 [mission/b7-1-dev-20261212-01](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/tree/mission/b7-1-dev-20261212-01) 및 [고정 소스 커밋 `a8c29dfa702a566dfc0039d670d653b4fd975807`](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/commit/a8c29dfa702a566dfc0039d670d653b4fd975807)이다. 아래 코드 링크는 모두 이 커밋에 고정했다.
- [실제 웹 서비스](https://b7-1-chatbot-staging.up.railway.app/) — Railway staging 배포 `df528d66-932b-490e-b020-35a895789be6`, 상태 SUCCESS/온라인 1/1, 실제 배포 메타데이터의 소스 커밋이 위와 일치. 확인 당시 자동 배포 차단 상태 및 기존 볼륨 `/app/data` 유지.
- [PR #45](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/45)의 검증 후보 `37fba011e7f0801363bb17def9130d8fdff9200c`와 배포 소스의 Git 트리 해시가 `8333ef7622d76cad52e4ceeb8d419a2b23c40208`로 일치한다. [GitHub Actions 전체 검증](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/actions/runs/50163116675) 및 [정책 검증](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/actions/runs/50163116587) 11개 작업 모두 성공. [회귀 시험 로그](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/actions/runs/50163116675/job/154691109881) 148개 시험 OK, 하네스(검증 체계) 39/39, 정책 27/27 및 [컨테이너·볼륨 재기동](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/actions/runs/50163116675/job/154691109462) 통과. 관련 자동 시험은 격리 환경 결과이며 이번에 다시 실행한 시험이 아니다. PR #45의 별도 Codex Cloud 독립 검증은 사용자 승인으로 생략했으므로 독립 PASS가 아니다.

#### 1~22번 항목별 검증표

| ID | 평가 핵심 | 판정 | 실제 소스 코드 근거 | 시험·웹 서비스 근거 및 한계 |
|---|---|---|---|---|
| EV01 | 웹 질문 입력·응답 표시 | **충족** | [chat.html:100–104](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/frontend/chat.html#L100-L104) 질문 입력창·전송 버튼, [chat.js:438–476](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/frontend/chat.js#L438-L476) 질문 전송 후 화면 갱신, [chat.js:182–207](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/frontend/chat.js#L182-L207) 응답 표시. | [test_ai_fallback_browser.py:56–85](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_ai_fallback_browser.py#L56-L85) 자동 응답/AI 응답 표시·새로고침 확인(격리 시험). 12/13 실제 웹 기록도 참조. 최신 고객 화면 전송은 이번에 미실시. |
| EV02 | 질문 → 서버 → AI API → 응답 | **부분 충족** | [chat.js:438–476](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/frontend/chat.js#L438-L476) → [app.py:443–535](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L443-L535) → [provider.py:57–92](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/provider.py#L57-L92) → 응답 저장·화면 출력. | [test_live_transport.py:88–136](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_live_transport.py#L88-L136) 격리 HTTPS 연동 통과. 12/17 이전 배포에서 실제 AI 성공·DB 저장·HTTP 200 확인. 최신 배포는 정상 기동하나 고객 로그인 확보 실패로 실제 AI 호출·화면 출력 전 과정을 새로 검증하지 못함. |
| EV03 | 질문·응답 DB 저장 및 추적 | **충족** | [store.py:25–31](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/store.py#L25-L31) `chats`: 사용자 ID, 생성 시간, 질문, 응답. [store.py:162–177](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/store.py#L162-L177) 저장 및 UTC 시간. [app.py:513–533](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L513-L533) 응답 저장 후 반환. | [test_app.py:124–144](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_app.py#L124-L144) 사용자별 저장·재기동 후 유지·시간 확인. 12/17 실제 DB 저장 성공 이벤트 확인; 이번 신규 DB 행 생성/직접 SQL 조회는 하지 않음. |
| EV04 | 사용자별 대화 로그 조회 | **충족** | [app.py:398–406](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L398-L406) `GET /api/me/chats` 인증 및 사용자 범위 적용, [store.py:120–147](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/store.py#L120-L147) 해당 사용자 기록 조회, [chat.js:279–285](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/frontend/chat.js#L279-L285) 내 기록 표시. | [test_app.py:124–144](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_app.py#L124-L144) 두 사용자 기록 분리 확인. 12/17 이전 배포 `GET /api/me/chats` 200 관측. 이번 고객 계정 기록은 직접 열지 못함. |
| EV05 | AI 실패·타임아웃에도 서비스 지속 | **충족** | [provider.py:57–92](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/provider.py#L57-L92) 타임아웃 및 제공자 오류 변환; [app.py:475–533](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L475-L533) 예외 처리 및 조건부 자동 대체 응답 경로. | [test_app.py:146–163](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_app.py#L146-L163), [test_ai_fallback.py:63–143](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_ai_fallback.py#L63-L143) 실패·시간 초과·후속 정상 처리 또는 대체 응답 검증. 12/17 실제 502 및 AI 실패 로그 확인. 최신 배포에서 장애를 인위적으로 만들지 않음. |
| EV06 | 오류 메시지·상태코드 안내 | **충족** | [app.py:124–190](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L124-L190) 인증/입력/DB 오류, [app.py:475–533](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L475-L533) AI 오류 처리, [chat.js:108–153](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/frontend/chat.js#L108-L153) 사용자 메시지 및 요청 ID. | [test_browser.py:110–149](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_browser.py#L110-L149) 시간 초과 안내, [test_ai_fallback_browser.py:56–85](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_ai_fallback_browser.py#L56-L85) 대체 응답 라벨. 최신 실제 인증 API 401, 이전 채팅 502 확인. 최신 고객 오류 화면은 미재현. |
| EV07 | 사용자 입력 검증 | **충족** | [app.py:59–64](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L59-L64) 질문 길이 1~2,000자, [app.py:443–475](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L443-L475) 공백 제거·검사, [chat.html:100–104](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/frontend/chat.html#L100-L104) 필수 입력·최대 길이. | [test_app.py:89–109](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_app.py#L89-L109) 빈 입력·공백·초과 길이·추가 필드 거부(422) 확인. 실서비스에서는 유효하지 않은 채팅 전송을 별도로 하지 않음. |
| EV08 | FastAPI 역할별 프로젝트 구조 | **충족** | [app.py:91–120](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L91-L120) 앱 구성, [app.py:537–541](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L537-L541) 라우터 등록; [auth.py:12–81](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/auth.py#L12-L81) 인증, [provider.py:57–92](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/provider.py#L57-L92) AI, [store.py:120–147](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/store.py#L120-L147) DB, [repositories.py:8–51](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/repositories.py#L8-L51) 데이터 접근 계층. | 최신 배포 커밋의 실제 파일별 책임을 확인. 앱의 148개 회귀 시험 성공. |
| EV09 | 목적에 맞는 API 라우트 분리 | **충족** | [app.py:262–336](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L262-L336) 인증·세션·내 정보, [app.py:398–406](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L398-L406) 기록, [app.py:443–535](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L443-L535) 대화, [app.py:537–541](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L537-L541) 매장·관리·회원 등 등록. | [test_api_catalog.py:23–58](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_api_catalog.py#L23-L58) 실제 등록 라우트와 목록 계약 검증. 최신 관리자 API 목록 화면에서 36개 작업/32개 주소, 6개 범주 확인. 주요 인증·대화 라우트는 app.py에 함께 있으나 경로·기능별로 분리됨. |
| EV10 | 요청·응답 스키마 및 형식 일관성 | **충족** | [app.py:59–64](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L59-L64) Pydantic 질문 스키마와 제한, [app.py:73–88](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L73-L88) 공통 오류/요청 ID 형식, [app.py:513–533](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L513-L533) 대화 응답. | [test_app.py:89–109](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_app.py#L89-L109) 유효성 검사와 [test_api_catalog.py:23–58](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_api_catalog.py#L23-L58) API 목록·계약 확인. 모든 응답이 별도 Pydantic 모델로 선언된 것은 아님. |
| EV11 | 인증 로직 분리·재사용 | **충족** | [auth.py:12–81](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/auth.py#L12-L81) 비밀번호 해시·세션·사용자 확인, [browser_sessions.py:10–58](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/browser_sessions.py#L10-L58) 브라우저 세션, [app.py:124–190](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L124-L190) 공통 미들웨어. | [test_app.py:89–109](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_app.py#L89-L109) 미인증 거부와 인증 검증. 최신 실제 로그인 200, 로그인 전 세션 401 관측. |
| EV12 | DB 접근 로직 분리 | **충족** | [repositories.py:8–51](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/repositories.py#L8-L51) 공통 접근 계층, [repositories.py:75–249](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/repositories.py#L75-L249) 조회·수정 함수, [store.py:120–147](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/store.py#L120-L147) 저장소 및 트랜잭션. 라우터는 업무 흐름을 조율함. | [test_evaluation_repository_boundaries.py:20–44](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_evaluation_repository_boundaries.py#L20-L44) 직접 SQL 접근 경계 검사, [test_evaluation_repository_boundaries.py:46–91](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_evaluation_repository_boundaries.py#L46-L91) 롤백·범위 검사, [test_evaluation_repository_boundaries.py:92–149](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_evaluation_repository_boundaries.py#L92-L149) 기존 계약 유지. [PR #43](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/43) 병합으로 이전 부분 충족 항목 개선. 앱에는 트랜잭션 시작 등 일부 직접 제어가 남음. |
| EV13 | 민감정보 하드코딩 방지 | **충족** | [settings.py:12–34](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/settings.py#L12-L34) 기본값, [settings.py:72–107](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/settings.py#L72-L107) 환경 변수 로딩; [provider.py:57–92](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/provider.py#L57-L92) 서버에서 키를 사용. | 최신 배포의 환경 변수 이름과 소스 확인. 소스의 모의용 값은 실제 키가 아님. 키 값 조회·출력 및 전체 Git 과거 이력 비밀정보 스캔은 하지 않음. |
| EV14 | .env 예시·.gitignore | **충족** | [.env.example:1–22](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/.env.example#L1-L22) 예시·설정명, [.gitignore:1–7](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/.gitignore#L1-L7) 실제 환경 파일 제외. | 최신 배포 코드의 저장소 파일 목록에서 실제 .env 추적 파일 없음 확인. 과거 모든 커밋의 유출 여부까지 보장하지 않음. |
| EV15 | PR 병합·작업 브랜치 | **충족** | [PR #26](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/26) 초기 제품 병합, [#43](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/43) DB 경계 개선, [#45](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/45) 자동 대체 응답. | 실제 GitHub의 병합 상태 확인. PR #45 병합 커밋과 제품 브랜치 HEAD 및 Railway 배포 커밋 일치. 작업 브랜치 → PR → 제품 브랜치 흐름 확인. |
| EV16 | REST API 주소·메서드 설계 | **충족** | [app.py:262–336](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L262-L336) 등록·로그인, [app.py:398–406](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L398-L406) GET 기록 읽기, [app.py:443–535](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L443-L535) POST 채팅 생성. [api_catalog.py:232–331](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/api_catalog.py#L232-L331) API 목록. | [test_api_catalog.py:23–58](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_api_catalog.py#L23-L58) 라우트 계약 검증. 최신 실서비스 목록 및 GET 상태 조회 200. 로그인 같은 명령형 경로도 목적에 맞게 구분됨. |
| EV17 | 인증·인가 필요성 및 비로그인 차단 | **충족** | [auth.py:61–74](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/auth.py#L61-L74) 승인된 사용자 확인, [app.py:124–190](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L124-L190) 인증·세션 정책, [app.py:398–406](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L398-L406) 사용자별 대화 접근, [app.py:443–475](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L443-L475) 채팅 인증. | [test_app.py:89–109](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_app.py#L89-L109) 비로그인 보호 경로 거부, [test_app.py:124–144](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_app.py#L124-L144) 타인 데이터 분리. 실사이트 로그인 전 세션 API 401, 로그인 후 API 목록 200 재확인. |
| EV18 | 서버 AI 호출·클라이언트 키 비노출 | **충족** | [chat.js:30–64](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/frontend/chat.js#L30-L64) 브라우저는 서비스 API 호출, [app.py:91–120](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L91-L120) 서버 제공자 클라이언트 초기화, [provider.py:57–92](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/provider.py#L57-L92) 서버 측 인증 헤더 전송. | [test_app.py:268–293](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_app.py#L268-L293) 격리 전송에서 서버 키 사용 검증. 키 값을 읽거나 클라이언트로 전송하지 않음. 최신 배포 AI 성공 여부는 EV02와 별개로 미확인. |
| EV19 | AI 실패·지연 대응 정책 | **충족** | [settings.py:43–69](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/settings.py#L43-L69) 타임아웃 범위, [provider.py:57–92](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/provider.py#L57-L92) 실패 유형 처리, [app.py:475–533](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L475-L533) 대체 정책 및 응답 출처, [chat.js:108–153](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/frontend/chat.js#L108-L153) 안내. | [test_ai_fallback.py:63–143](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_ai_fallback.py#L63-L143) 실패·타임아웃·누락·한도 처리, [test_live_guard.py:53–97](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_live_guard.py#L53-L97) 비용/호출 제한. 실제 이전 실패 사건 확인. 최신 운영 설정을 바꾸는 장애 시험은 미실시. |
| EV20 | 대화 로그 저장 목적과 확인 기능 | **충족** | [service.md:1–4](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/docs/service.md#L1-L4) 운영 추적 및 대화 다시 읽기 목적, [app.py:398–406](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L398-L406) 내 기록 조회, [store.py:120–147](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/store.py#L120-L147) 사용자별 조회, [chat.js:279–285](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/frontend/chat.js#L279-L285) 기록 화면. | [test_app.py:124–144](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_app.py#L124-L144) 기록 유지·조회 검증. 12/17 조회 200. 운영 추적과 사용자 대화 기록은 구별하며 별도 관리자 운영 로그 화면 완성을 주장하지 않음. |
| EV21 | 요청·AI·DB 운영 사건 기록 | **충족** | [app.py:73–88](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L73-L88) 구조화 기록·요청 ID, [app.py:124–190](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L124-L190) 요청 및 오류 기록, [app.py:497–528](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L497-L528) AI 결과/DB 저장 사건. | 12/17 동일 요청 ID의 `ai_call_start` → `ai_call_success` → `db_save_success`, 별도 `ai_call_failure` 관측. 최신 배포의 로그인/상태 요청 HTTP 로그 확인. 최신 채팅 이벤트를 새로 생성하지 않음. |
| EV22 | 협업 역할·작업 요약과 Git 이력 | **부분 충족** | [team.json](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/harness/team.json) 논리적 역할·책임, [tasks.json](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/harness/tasks.json) 작업 원장, [progress.md](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/docs/progress.md) 진행 기록. 실제 [PR #26](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/26), [#28](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/28), [#32](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/32), [#39](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/39), [#43](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/43), [#45](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/45). | PR의 구현 내용과 역할별 작업 범위는 대체로 대응. 일부 원장과 진행 기록은 이전 경로/시점 기준이며 실제 팀원별 수행·기여 증명과 일대일 대조는 부족. AI 논리 역할을 별도 인간 팀원 또는 독립 실행기로 계산하지 않음. |

#### 실제 운영 확인 기록

아래 시각은 한국 표준시(KST)이다. 공개 문서에는 계정·질문/답변·비밀값·전체 요청 식별자를 기록하지 않는다.

| 증거 | 관측 시각·범위 | 관측 결과 |
|---|---|---|
| 최신 웹 로그인·세션 | 12/18 09:48~09:53 | 미로그인 세션 API 401(인증 필요), 인증 로그인 200, 로그아웃 204. 입력한 시험 계정으로 확인된 역할은 최고관리자이며 고객 권한은 확인하지 못함. |
| 최신 관리자 API 목록 | 12/18 09:52:42 | `GET /api/admin/api-catalog` HTTP 200. 36개 작업, 32개 주소, 6개 범주, 실제 AI 설정 표시 확인. 설정 표시는 AI 공급자 호출 성공 증명이 아님. |
| 최신 준비 상태 | 12/18 09:52:54 | [`GET /readyz`](https://b7-1-chatbot-staging.up.railway.app/readyz) HTTP 200, `{"status":"ready"}`. SQLite 읽기 가능 확인. 신규 대화 저장 증명은 아님. |
| 최신 서버 상태 | 12/18 09:52:58 | [`GET /healthz`](https://b7-1-chatbot-staging.up.railway.app/healthz) HTTP 200, `{"status":"ok"}`. |
| 이전 실제 AI 및 DB 저장 성공 | 12/17 22:29~22:33, 이전 배포 `0972cab7-7703-4d5c-8fc7-216712c5235c` | `GET /api/me/chats` 200, `POST /api/chat` 200. 22:32경 같은 요청 ID의 AI 호출 시작·성공(약 2.36초)·DB 저장 성공이 Railway 기록에 존재함. 최신 배포 성공으로 재해석하지 않음. |
| 이전 실제 AI 장애 | 12/17 22:32~22:33, 이전 배포 `9e63ca16-9d74-4783-8a28-66b8a945547c` | `POST /api/chat` 502 및 `ai_call_failure`/`AI_UNAVAILABLE` 확인. 최신 자동 대체 기능의 운영 재현 증거는 아님. |
| 이전 실제 고객/관리자 웹 | 12/13, 이전 모의 AI 배포 | [b71-live-web-review-20261213.md](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/docs/evidence/b71-live-web-review-20261213.md) — 실제 화면·기록 조회 및 수정 이력. 실제 AI 검증으로 계산하지 않음. |

#### 남은 확인과 평가 시연

1. **EV02** — 승인된 고객 시험 계정으로 최신 서비스 로그인, 질문 1회 전송, 화면 응답 출처가 '인공지능 응답'인지 확인, 동일 사용자 내 대화 기록 조회 및 새로고침 후 유지, 동일 요청 ID의 AI 성공과 DB 저장 성공 로그 대조. '자동 응답'만 표시되면 실제 AI 성공으로 판정하지 않는다. 이번에는 사용자가 실제 AI 호출 및 시험 대화 저장 1회를 승인했으나 제공된 로그인으로 최고관리자 역할만 확인되어 **새로운 채팅 전송 0회, 실제 AI 호출 0회, 추가 시험 대화 0건**이다. 고객 UI·최신 DB 신규 행·최신 장애 강제 재현을 완료했다고 주장하지 않는다.
2. **EV22** — 실제 팀원별 담당 업무·작업 내역을 해당 커밋/PR과 연결하고 최신 원장 및 진행 기록을 대조한다. 개인의 구술 답변과 직접 시연 능력은 별도 평가이다.

이 확인은 2026-12-18 시점의 증거를 기준으로 한다. 위쪽에 보존된 과거 릴리스·진행 기록의 날짜와 이번 최신 배포의 날짜를 혼동하지 않는다. 서비스 코드, Railway 설정, 운영 데이터 및 자동 배포 정책을 변경하지 않았다.


#### 문항별 근거 보고서 (평가자 열람용)

이 보고서는 위 OCR 체크리스트 22문항을 **원문·순서·판정 그대로** 해설한다. 평가자가 빠르게 읽을 수 있도록 문항별 평가 목적, 실제 구현 근거, 시험·운영 확인 결과 및 제한, 설명·시연 방법을 구분했다. 코드 링크는 확인한 배포 소스 `a8c29dfa702a566dfc0039d670d653b4fd975807`에 고정한다. 위 검증표는 12월 18일 오전 검증 기록이며 아래 보고서에는 같은 배포의 12:47경까지 읽기 전용으로 추가 확인한 채팅·운영 기록도 포함한다. [배포 대시보드](https://railway.com/project/c18789b4-7e45-434a-9c65-904676872877/service/af40c27f-3ac7-4075-8e75-f6418814a3ea)에서 승인된 범위의 로그를 확인할 수 있다. 전체 회귀 148/148의 근거는 [배포 후보 시험 로그](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/actions/runs/50163116675/job/154691109881)이며, 실제 운영 확인·격리 시험·미배포 개발 후보를 구분한다. 새로운 AI 호출, 운영 데이터 변경, 장애 발생 또는 공식 점수 산정은 이번 문서 작업에서 하지 않았다.

##### EV01. 웹 질문 입력 및 응답 출력

**평가 원문:** 웹 UI에서 질문 입력이 가능하고, 응답이 화면에 출력된다.

**판정: 충족**

**평가 목적.** 사용자가 웹 브라우저에서 별도 터미널 명령 없이 질문을 입력하고 결과를 읽을 수 있어야 한다. 화면의 입력 기능과 서버의 응답 기능이 연결되어야 의미가 있다.

**실제 구현 근거.** 웹 사용자 인터페이스(UI)는 `chat.html`의 질문 입력창과 전송 버튼으로 구성된다. `chat.js`의 전송 이벤트가 질문을 수집해 `POST /api/chat`으로 보내고, 서버가 반환한 대화 데이터를 `showChat`을 통해 화면에 표시한다. 응답 출처에 따라 인공지능 응답 또는 자동 응답을 표시하며 저장한 대화를 다시 읽을 수 있다.

**검증 결과 및 확인 범위.** 격리 브라우저 시험에서 질문 전송, 인공지능 응답/자동 응답 표시, 새로고침 후 기록 유지가 확인되었다. 12월 13일에는 이전 모의 AI 배포의 실제 웹 화면도 확인했다. 12월 18일 최신 배포에서 고객 화면을 직접 조작해 새로 질문을 전송한 증거는 아직 없으므로 그 부분은 EV02와 구분한다.

**평가 시 설명 및 시연.** 시연 시 승인된 고객 계정으로 들어가 질문 입력창·전송 버튼·응답 영역을 순서대로 보여 준다. “화면에서 입력한 질문은 우리 서버로 전송되고, 받은 응답을 자바스크립트가 화면에 표시하는 구조입니다.”라고 설명한다.

**근거 자료:** [chat.html:100–104](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/frontend/chat.html#L100-L104) · [chat.js:438–476](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/frontend/chat.js#L438-L476) · [chat.js:182–207](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/frontend/chat.js#L182-L207)  
**시험 자료:** [test_ai_fallback_browser.py:56–85](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_ai_fallback_browser.py#L56-L85)

##### EV02. 질문부터 AI 응답까지 전체 흐름

**평가 원문:** 질문 입력 → 서버 처리 → AI API 호출 → 응답 출력 흐름이 끊김 없이 동작한다.

**판정: 부분 충족**

**평가 목적.** 화면, 서버, 외부 인공지능 응용 프로그램 인터페이스(AI API), 응답 출력이 하나의 서비스 흐름으로 정상 연결되는지를 확인하는 항목이다. 서버가 정상 실행 중이라는 사실만으로는 전체 흐름이 통과한 것으로 볼 수 없다.

**실제 구현 근거.** 브라우저가 `POST /api/chat`을 호출하면 서버는 사용자 인증·입력 검증·대화 문맥 조회를 하고 `AsyncProvider`로 AI 제공자에 요청한다. 정상 응답을 사용자별 대화로 저장한 다음 응답과 요청 식별자(Request ID)를 반환한다. 브라우저는 `showChat`으로 결과를 출력한다. 자동 대체 응답은 실제 AI 호출 성공과 구분한다.

**검증 결과 및 확인 범위.** 격리 HTTPS 연동 시험을 통과했다. 12월 17일 이전 배포에서는 실제 AI 성공 및 DB 저장 이벤트를 확인했다. 12월 18일 12:47경까지 최신 배포 `df528d66-932b-490e-b020-35a895789be6`의 Railway 기록을 읽기 전용으로 추가 확인한 결과, 10:38:19, 12:47:07, 12:47:15, 12:47:27(KST)의 `POST /api/chat` HTTP 200 기록 4건과 AI 호출 시작·성공 및 DB 저장 성공이 각각 같은 요청 식별자로 연결된 4건을 확인했다. 다만 해당 로그에는 실제/모의 AI 모드 값이 직접 기록되지 않고, 이번 기록만으로 고객 화면에 실제 인공지능 응답 표시까지 확인했다고 말할 수 없다. 따라서 부분 충족을 유지한다.

**평가 시 설명 및 시연.** 승인된 고객 시험 계정으로 로그인 후 승인 범위 안에서 질문을 한 번 전송한다. 화면의 ‘인공지능 응답’ 표시, 내 대화 기록 및 동일 요청의 AI 성공·DB 저장 로그를 함께 확인하면 부족한 최신 전체 흐름 증거를 보완할 수 있다. 자동 응답만 표시되면 실제 AI 성공으로 판정하지 않는다.

**근거 자료:** [chat.js:438–476](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/frontend/chat.js#L438-L476) · [app.py:443–535](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L443-L535) · [provider.py:57–92](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/provider.py#L57-L92)  
**시험 자료:** [test_live_transport.py:88–136](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_live_transport.py#L88-L136)

##### EV03. 질문과 응답의 데이터베이스 저장

**평가 원문:** 사용자 질문/AI 응답이 DB에 저장된다(최소: 사용자/시간/질문/응답 추적 가능).

**판정: 충족**

**평가 목적.** 대화를 화면에서만 보여 주면 브라우저를 닫거나 서버가 다시 시작할 때 사라질 수 있다. 사용자, 질문, 답변, 작성 시간을 데이터베이스에 기록하여 이후 추적할 수 있어야 한다.

**실제 구현 근거.** 파일 기반 데이터베이스(SQLite)의 `chats` 테이블은 `id`, `user_id`, `created_at`, `question`, `answer`를 저장한다. 서버의 `save_chat`이 대화와 제출 정보 등을 하나의 트랜잭션(Transaction, 작업 단위)으로 저장하며, 저장 완료 후에 성공 응답을 반환한다. `created_at`은 협정 세계시(UTC) 기준으로 기록한다.

**검증 결과 및 확인 범위.** 격리 자동 시험에서 서로 다른 사용자의 대화 저장과 분리, 앱 재시작 후 기록 유지, 시간 값을 확인했다. 최신 배포의 앞서 확인한 4건에도 `db_save_success`가 남아 있다. 이는 저장 함수가 성공했다는 증거이며 이번 보고서 작성을 위해 운영 DB에 직접 SQL을 실행하거나 새 행을 생성한 것은 아니다.

**평가 시 설명 및 시연.** 시연 시 승인된 계정으로 저장된 대화 기록을 열고 작성 시간·질문·답변을 보여 준다. 이어 `chats` 테이블 정의를 제시하며 “사용자 번호와 생성 시각을 함께 저장해 누가 언제 어떤 상담을 했는지 승인된 범위에서 추적할 수 있습니다.”라고 설명한다.

**근거 자료:** [store.py:25–31](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/store.py#L25-L31) · [store.py:162–177](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/store.py#L162-L177) · [app.py:513–533](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L513-L533)  
**시험 자료:** [test_app.py:124–144](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_app.py#L124-L144)

##### EV04. 사용자별 대화 기록 조회

**평가 원문:** 사용자 기준으로 대화 로그 조회/추적이 가능하다(내 로그 화면/조회 API/관리자 조회/제공 스크립트 중 1개 이상).

**판정: 충족**

**평가 목적.** 로그인한 사람이 자신의 상담 이력을 다시 찾을 수 있고, 다른 이용자의 개인정보가 섞이지 않아야 한다.

**실제 구현 근거.** `GET /api/me/chats`는 요청자의 세션을 확인하고 인증된 사용자 ID를 얻는다. 데이터 조회 함수 `ChatStore.list_for_user`는 사용자 및 매장 범위 조건을 사용해 본인에게 허용된 기록만 반환한다. 브라우저는 내 기록 영역에 조회 결과를 표시한다. 사용자가 임의의 다른 사용자 ID로 전체 대화를 조회하도록 설계하지 않았다.

**검증 결과 및 확인 범위.** 자동 시험에서 두 사용자의 저장 이력이 분리되고 재시작 이후에도 조회되는 것을 확인했다. 최신 배포에서 12월 18일 12:47:23(KST) `GET /api/me/chats` HTTP 200을 포함해 조회 성공 기록이 관측되었다. 실제 운영 요청의 응답 본문이나 개인정보는 읽거나 공개하지 않았다.

**평가 시 설명 및 시연.** 내 대화 기록 화면과 읽기 API를 보여 주고, “서버가 로그인한 사용자 ID를 기준으로 조건을 적용하기 때문에 다른 사용자의 기록을 조회하지 못하게 합니다.”라고 설명한다. 타인 데이터 분리는 합성 계정 시험 근거로 설명한다.

**근거 자료:** [app.py:398–406](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L398-L406) · [store.py:120–147](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/store.py#L120-L147) · [chat.js:279–285](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/frontend/chat.js#L279-L285)  
**시험 자료:** [test_app.py:124–144](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_app.py#L124-L144)

##### EV05. AI API 실패 및 시간 초과 대응

**평가 원문:** AI API 실패/타임아웃 상황에서 서비스가 비정상 종료되지 않는다.

**판정: 충족**

**평가 목적.** 외부 AI 서비스는 통신 장애나 응답 지연, 이용 한도 초과가 발생할 수 있다. 하나의 AI 호출이 실패해도 챗봇 서버 전체가 비정상 종료되지 않아야 한다.

**실제 구현 근거.** `provider.py`의 비동기 호출은 실행 시간 제한(Timeout)을 적용하고 HTTP 오류나 잘못된 응답을 `ProviderError`로 변환한다. `app.py`는 오류 종류에 따라 정상적인 HTTP 오류 응답을 반환하거나, 대체 응답 기능이 활성화된 경우 허용된 공개 매장 정보를 이용한 자동 응답으로 전환한다. 인증·입력·DB 오류까지 자동 답변으로 숨기지는 않는다.

**검증 결과 및 확인 범위.** 자동 시험에서 시간 초과, 이용 한도 초과, 잘못된 응답, 제공자 장애 및 이후 정상 요청 복구를 검증했다. 12월 17일 이전 배포의 실제 HTTP 502와 `ai_call_failure`도 확인했다. 이는 장애 발생 기록이며 최신 배포에서 의도적으로 AI 장애를 발생시킨 결과는 아니다.

**평가 시 설명 및 시연.** 평가 시 격리 환경에서 실패 테스트의 결과와 대체 응답을 제시한다. “AI가 응답하지 않더라도 예외 처리가 요청 단위로 작동해 서버 전체가 중단되지 않고, 가능한 경우 자동 안내를 제공합니다.”라고 설명한다. 운영 키를 바꾸거나 실서비스 장애를 강제로 만들지 않는다.

**근거 자료:** [provider.py:57–92](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/provider.py#L57-L92) · [app.py:475–533](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L475-L533)  
**시험 자료:** [test_app.py:146–163](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_app.py#L146-L163) · [test_ai_fallback.py:63–143](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_ai_fallback.py#L63-L143)

##### EV06. 오류 안내 및 상태 코드

**평가 원문:** 오류 발생 시 사용자에게 오류 안내(메시지/상태코드 등)가 제공된다.

**판정: 충족**

**평가 목적.** 이용자가 오류의 원인을 알아야 다시 로그인하거나 입력을 수정할 수 있고, 운영자는 문제 발생 구간을 찾을 수 있다.

**실제 구현 근거.** 서버는 `detail` 오류 코드와 `request_id`를 포함하는 공통 오류 응답으로 처리한다. 대표 예시는 비인증 HTTP 401, 권한 부족 403, 입력 오류 422, 제공자 장애 502, DB 장애 503, 시간 초과 504이다. 브라우저는 이를 읽기 쉬운 사용자 안내로 바꾸며 응답 출처도 구분한다. 대체 가능한 AI 오류는 활성화된 정책에 따라 자동 응답이 될 수 있다.

**검증 결과 및 확인 범위.** 이전 격리 브라우저 시험에서 시간 초과 안내와 자동 응답 라벨을 확인했다. 12월 18일 초기 웹 검증에서 로그인 전 세션 API 401, 12월 17일 이전 배포에서 채팅 502를 확인했다. 별도 [PR #55](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/55)에서는 실제 임시 SQLite 잠금·제약조건·세션 오류 재현 4건과 기존 관련 회귀 40건이 자체 시험에 통과했지만 아직 미병합 후보이므로 배포 완료 증거는 아니다.

**평가 시 설명 및 시연.** 빈 입력, 미로그인 보호 주소 등 안전한 사례를 설명하고, 서버의 오류 코드→화면 안내→요청 ID 순으로 연결한다. 실제 외부 AI 장애나 운영 DB 잠금을 새로 일으키지 않고 기존 시험과 로그로 증명한다.

**근거 자료:** [app.py:124–190](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L124-L190) · [app.py:475–533](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L475-L533) · [chat.js:108–153](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/frontend/chat.js#L108-L153)  
**시험 자료:** [test_browser.py:110–149](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_browser.py#L110-L149) · [test_ai_fallback_browser.py:56–85](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_ai_fallback_browser.py#L56-L85)

##### EV07. 사용자 입력 검증

**평가 원문:** 사용자 입력 검증(빈 입력/길이 제한 등) 로직이 최소 1개 이상 존재한다.

**판정: 충족**

**평가 목적.** 빈 문자열이나 지나치게 긴 질문을 바로 AI에 전달하면 자원을 낭비하고 일관성 없는 동작이 생길 수 있다. 화면과 서버 모두 유효한 입력만 받도록 제한해야 한다.

**실제 구현 근거.** `chat.html` 입력 필드에 필수 입력과 최대 길이를 설정한다. 서버의 Pydantic 요청 모델 `Question`은 질문을 1~2,000자로 제한하며 정의하지 않은 추가 입력 필드도 거부한다. `chat` 처리 함수는 공백을 제거한 후 내용이 없는 경우 `INVALID_INPUT`과 HTTP 422를 반환한다.

**검증 결과 및 확인 범위.** 격리 API 시험에서 빈 문자열, 공백만 있는 질문, 2,001자 입력, 허용하지 않은 필드가 거부되고 AI 제공자 호출이 발생하지 않는 것을 확인했다. 이번 문서 작성 과정에 운영 서비스로 비정상 요청을 추가 전송하지 않았다.

**평가 시 설명 및 시연.** 시험 코드를 열어 정상 입력과 잘못된 입력의 기대 결과를 비교한다. “브라우저 검사는 편의를 위한 첫 단계이고, 서버 검사는 브라우저를 우회한 요청도 검사하는 마지막 방어 단계입니다.”라고 설명한다.

**근거 자료:** [app.py:59–64](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L59-L64) · [app.py:443–475](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L443-L475) · [chat.html:100–104](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/frontend/chat.html#L100-L104)  
**시험 자료:** [test_app.py:89–109](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_app.py#L89-L109)

##### EV08. FastAPI 역할별 소스코드 구조

**평가 원문:** FastAPI 프로젝트 구조가 역할 단위로 구분되어 있다(예: router/api, service, model/schema 등).

**판정: 충족**

**평가 목적.** 웹 서버, 인증, AI 통신, 데이터베이스 코드를 책임에 따라 나누었는지 확인한다. 한 파일에 모든 SQL과 통신·비밀번호 처리를 섞으면 이해와 유지보수가 어려워진다.

**실제 구현 근거.** 백엔드 FastAPI 앱은 `app.py`가 생성하고 기능별 경로를 등록한다. `auth.py`는 비밀번호 해시·세션 확인, `provider.py`는 AI API 통신, `store.py`와 `repositories.py`는 SQLite 저장·조회와 데이터 접근을 담당한다. 매장·회원·업무·관리 화면 기능은 해당 모듈을 등록하는 구조다.

**검증 결과 및 확인 범위.** 배포 고정 커밋에서 파일별 책임과 실제 호출 연결을 확인했다. 배포 소스와 같은 트리에서 148개 회귀 시험이 통과했다. 다만 주요 인증·채팅 라우트는 아직 `app.py`에 같이 정의되어 있어 모든 라우터를 별도 파일로 완전히 분리했다고 말하지 않는다. 추가 모듈 분리 [PR #51](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/51)은 개발 후보로 구분한다.

**평가 시 설명 및 시연.** 소스 트리에서 `app.py`, `auth.py`, `provider.py`, `store.py`, `repositories.py`를 열고 각 파일의 역할을 한 문장씩 설명한다. “사용자 요청 처리와 데이터 접근·외부 AI 통신의 책임을 나눠 변경 영향을 줄였습니다.”라고 말한다.

**근거 자료:** [app.py:91–120](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L91-L120) · [app.py:537–541](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L537-L541) · [auth.py:12–81](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/auth.py#L12-L81) · [provider.py:57–92](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/provider.py#L57-L92) · [store.py:120–147](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/store.py#L120-L147) · [repositories.py:8–51](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/repositories.py#L8-L51)

##### EV09. 목적에 따른 API 라우트 분리

**평가 원문:** API 라우트가 목적에 맞게 분리되어 있다(예: auth, chat, logs 등).

**판정: 충족**

**평가 목적.** API 라우트(Route)는 요청을 받아 어떤 기능을 수행할지 결정하는 서버 주소와 처리 함수의 연결이다. 기능별 요청 경로가 목적을 분명히 드러내야 한다.

**실제 구현 근거.** 로그인·회원 등록은 `/api/auth/...`, 대화 처리 요청은 `POST /api/chat`, 내 대화 조회는 `GET /api/me/chats` 등 목적에 따라 구분된다. 관리자·회원·매장 업무는 관련 등록 함수에 의해 연결된다. 주요 인증·대화 경로가 같은 파일에 있어도 주소와 처리 책임은 구분되어 있다.

**검증 결과 및 확인 범위.** 격리 API 목록 시험에서 실제 등록된 라우트와 목록의 일치 및 계약을 확인했다. 12월 18일 09:52:42(KST) 실제 관리자 API 목록은 HTTP 200으로 열렸으며 36개 작업, 32개 주소, 6개 범주가 표시되었다. 이 수치는 해당 관리자 목록에서 관측한 범위이며 전체 프레임워크 내부 경로 수와 혼동하지 않는다.

**평가 시 설명 및 시연.** 관리자 권한으로 API 목록을 보여 주고 인증, 채팅, 대화 기록의 예시 주소를 각각 설명한다. “URL의 목적을 구별하고 HTTP 메서드로 수행하려는 작업을 명확히 합니다.”라고 답변한다.

**근거 자료:** [app.py:262–336](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L262-L336) · [app.py:398–406](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L398-L406) · [app.py:443–535](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L443-L535) · [app.py:537–541](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L537-L541)  
**시험 자료:** [test_api_catalog.py:23–58](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_api_catalog.py#L23-L58)

##### EV10. 요청·응답 데이터 형식의 일관성

**평가 원문:** 요청/응답 스키마를 사용하거나, 입력/출력 형식을 일관되게 관리한다.

**판정: 충족**

**평가 목적.** 요청과 응답이 일정한 데이터 형식을 사용하면 클라이언트와 서버가 어떤 값을 주고받는지 예측할 수 있고, 오류도 같은 방법으로 대응할 수 있다.

**실제 구현 근거.** 요청 모델 `Question`은 질문과 선택적인 제출 ID·매장 ID 등에 자료형과 조건을 선언한다. 서버는 Pydantic을 이용해 요청을 검증하며 질문 저장 성공 시 `answer`, `chat_id`, `chat`, `request_id` 등의 일관된 응답을 반환한다. 오류 응답 역시 `detail`, `request_id` 구조를 사용한다.

**검증 결과 및 확인 범위.** 입력 유효성 시험에서 잘못된 요청이 거부되고 정상 요청이 처리되는 것을 확인했다. API 목록 시험에서 등록 경로와 계약도 확인했다. 모든 응답 형식이 독립된 Pydantic 응답 모델로 선언되어 있는 것은 아니며, 구현된 입력 모델과 공통 응답 형식을 근거로 평가한다.

**평가 시 설명 및 시연.** 가상의 질문 요청 JSON 예시와 서버가 반환하는 성공·오류 필드 이름을 설명한다. “정해진 스키마를 사용하면 클라이언트와 서버의 계약(Contract)이 명확해져 입력 오류와 응답 처리 혼선을 줄일 수 있습니다.”라고 답변한다.

**근거 자료:** [app.py:59–64](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L59-L64) · [app.py:73–88](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L73-L88) · [app.py:513–533](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L513-L533)  
**시험 자료:** [test_app.py:89–109](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_app.py#L89-L109) · [test_api_catalog.py:23–58](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_api_catalog.py#L23-L58)

##### EV11. 인증 처리 로직 분리 및 재사용

**평가 원문:** 인증 처리 로직이 코드 상에서 분리/재사용 가능하게 구성되어 있다(예: dependency, middleware 등).

**판정: 충족**

**평가 목적.** 같은 인증 로직을 여러 기능에 각각 복사하면 보안 기준이 서로 달라지기 쉽다. 공통 인증 기능을 재사용하여 일관되게 접근을 제한하는 것이 목적이다.

**실제 구현 근거.** `auth.py`의 `Auth`는 비밀번호 검증, 세션 발급·만료, 사용자 확인을 담당한다. `browser_sessions.py`는 브라우저 쿠키 세션 처리 기능을 제공하고, `app.py`의 공통 요청 처리(미들웨어, Middleware)는 세션과 요청 추적을 연결한다. 보호 API는 공통 사용자 확인 함수를 통해 인증을 수행한다.

**검증 결과 및 확인 범위.** 격리 자동 시험에서 인증 정보가 없는 호출을 거부하고 세션별 만료·폐기를 검증했다. 12월 18일 초기 실제 웹 확인에서도 로그인 전 세션 요청이 401, 인증 로그인 요청이 200이었다. 인증 기능을 공유하는 실제 코드와 실행 결과가 모두 근거다.

**평가 시 설명 및 시연.** 로그인 절차와 보호 API에서 공통 인증 기능을 호출하는 코드를 함께 보여 준다. “인증을 분리했기 때문에 각 API가 서로 다른 비밀번호 인증 로직을 갖지 않고 같은 기준으로 검증합니다.”라고 설명한다.

**근거 자료:** [auth.py:12–81](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/auth.py#L12-L81) · [browser_sessions.py:10–58](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/browser_sessions.py#L10-L58) · [app.py:124–190](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L124-L190)  
**시험 자료:** [test_app.py:89–109](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_app.py#L89-L109)

##### EV12. 데이터베이스 접근 로직 분리

**평가 원문:** DB 접근 로직이 라우터에 과도하게 섞이지 않고 분리되어 있다(모델/CRUD/리포지토리 등 형태 자유).

**판정: 충족**

**평가 목적.** 라우트 함수는 사용자 요청을 처리하고 어떤 업무를 시킬지 조정하는 역할이며, SQL 조회·저장 명령은 가능한 한 데이터 접근 계층에서 관리해야 한다.

**실제 구현 근거.** `repositories.py`에는 공통 조회·수정 함수가 있으며 `store.py`의 `ChatStore`는 대화 저장과 조회를 제공한다. 채팅 라우터는 인증과 문맥·AI 응답 처리 흐름을 담당하고 저장 작업을 호출한다. 데이터 저장의 원자성(Atomicity)을 위해 일부 트랜잭션 시작 및 연결 제어는 업무 처리 계층에 남아 있다.

**검증 결과 및 확인 범위.** PR #43 병합으로 직접 SQL 접근을 데이터 접근 계층으로 분리했다. 격리 시험에서 라우트의 직접 SQL 경계, 트랜잭션 롤백, 사용자·매장 범위, 기존 API 계약을 확인했다. 모든 SQL이 한 파일에만 존재한다는 의미는 아니며 요구사항은 데이터 접근의 과도한 혼합을 방지하는 것이다.

**평가 시 설명 및 시연.** 채팅 라우트의 `save_chat` 호출과 `ChatStore.save`의 실제 저장 부분을 나란히 보여 준다. “라우터가 업무 흐름을 조정하고, 저장소 함수가 데이터를 읽고 써서 수정 범위와 시험 범위를 줄일 수 있습니다.”라고 설명한다.

**근거 자료:** [repositories.py:8–51](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/repositories.py#L8-L51) · [repositories.py:75–249](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/repositories.py#L75-L249) · [store.py:120–147](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/store.py#L120-L147)  
**시험 자료:** [test_evaluation_repository_boundaries.py:20–44](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_evaluation_repository_boundaries.py#L20-L44) · [test_evaluation_repository_boundaries.py:46–91](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_evaluation_repository_boundaries.py#L46-L91) · [test_evaluation_repository_boundaries.py:92–149](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_evaluation_repository_boundaries.py#L92-L149) · [PR #43](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/43)

##### EV13. 환경 변수를 이용한 민감정보 보호

**평가 원문:** 민감정보(API 키 등)가 코드에 하드코딩되어 있지 않다(환경 변수 기반).

**판정: 충족**

**평가 목적.** API 인증 키가 소스에 그대로 적혀 있으면 저장소 복제나 소스 공유 시 유출될 수 있다. 실제 인증 정보는 코드와 분리되어야 한다.

**실제 구현 근거.** `settings.py`는 `AI_API_KEY` 등의 환경 변수(Environment Variable)에서 실행 설정을 읽는다. `provider.py`는 서버 내부에서 제공자 요청에 인증 정보를 사용한다. 모의 시험의 `offline-fixture`와 같은 값은 실제 유료 API 키가 아니다. 실행 환경의 비밀값은 공개 소스에 입력하지 않는 구조다.

**검증 결과 및 확인 범위.** 고정 배포 소스의 키 로딩과 서버 내부 사용 경로 및 배포 환경 변수 이름을 확인했다. 실제 키 값 자체를 읽거나 출력하지 않았고, Git의 모든 과거 커밋에 포함된 비밀정보를 전수 검사한 것은 아니다. 현재 코드 구조에 대한 충족 판정이다.

**평가 시 설명 및 시연.** 환경 변수 이름과 로딩 코드를 보여 주되 실제 값은 가린다. “환경마다 다른 비밀값을 주입하고 소스코드에 키를 넣지 않아 배포와 보안 관리를 분리했습니다.”라고 설명한다.

**근거 자료:** [settings.py:12–34](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/settings.py#L12-L34) · [settings.py:72–107](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/settings.py#L72-L107) · [provider.py:57–92](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/provider.py#L57-L92)

##### EV14. 환경 변수 예시와 Git 제외 설정

**평가 원문:** .env 예시 제공 및 .gitignore 적용으로 민감정보가 저장소에 노출되지 않는다.

**판정: 충족**

**평가 목적.** 새로운 개발자가 어떤 설정이 필요한지 알아야 하지만 실제 키가 담긴 파일까지 Git에 등록해서는 안 된다.

**실제 구현 근거.** `.env.example`은 필요한 실행 환경 변수 이름과 예시를 제공하는 설정 안내 파일이다. `.gitignore`는 실제 환경 파일 등 버전 관리에서 제외할 경로를 지정한다. 예시 파일은 공개할 수 있지만 실제 키·암호를 넣는 환경 파일은 저장소에 추적되도록 하지 않는다.

**검증 결과 및 확인 범위.** 고정 배포 커밋에서 `.env.example`과 `.gitignore`가 존재하고 실제 `.env` 추적 파일이 없는 것을 확인했다. Git 제외 설정은 아직 추적되지 않은 파일의 추가를 방지하는 규칙이며 이미 커밋된 비밀을 자동 삭제하는 기능은 아니다. 전체 과거 이력 비밀 검사까지 완료했다고 주장하지 않는다.

**평가 시 설명 및 시연.** 저장소의 두 파일을 열어 설정 이름과 제외 규칙을 보여 준다. “예시는 공유하고 실제 환경 파일은 Git에 올리지 않도록 분리합니다.”라고 설명하며 실제 `.env` 내용은 공개하지 않는다.

**근거 자료:** [.env.example:1–22](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/.env.example#L1-L22) · [.gitignore:1–7](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/.gitignore#L1-L7)

##### EV15. 브랜치 및 PR 병합 이력

**평가 원문:** PR 기반 머지 기록이 존재하고, 작업 브랜치 흐름이 확인된다.

**판정: 충족**

**평가 목적.** 한 번에 기본 브랜치(main)를 직접 수정하는 것보다 작업 브랜치에서 변경을 관리하고 검토를 거쳐 병합하는 흐름이 확인되어야 한다.

**실제 구현 근거.** 작업 브랜치에서 코드를 작성한 뒤 병합 요청(Pull Request, PR)에 변경 내용과 시험 결과를 기록했다. 실제 병합 요청으로 초기 제품 병합 #26, 데이터 접근 개선 #43, 자동 대체 응답 #45 및 최신 제품과 기본 브랜치 통합 #48이 존재한다.

**검증 결과 및 확인 범위.** GitHub의 실제 병합 기록을 확인했다. #45 병합 소스 `a8c29dfa...`가 확인 당시 Railway 배포 커밋과 일치했고, #48은 제품과 기존 main 문서를 통합하여 `4edc6fa9...`에 병합되었다. 미병합 개선 후보를 완료된 제품 이력으로 계산하지 않는다.

**평가 시 설명 및 시연.** GitHub의 PR #43 또는 #45에서 변경 파일, 검증 결과, 병합 이력과 커밋을 직접 열어 보여 준다. “기능 브랜치 → PR 검토 → 병합 → 승인된 배포의 순서로 변경 이력을 추적할 수 있습니다.”라고 설명한다.

**근거 자료:** [PR #26](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/26) · [#43](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/43) · [#45](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/45)

##### EV16. REST 방식의 API 설계

**평가 원문:** REST 관점에서 API가 목적에 맞는 엔드포인트/메서드로 설계되어 있다(일관성/예측 가능성).

**판정: 충족**

**평가 목적.** 자원 중심 웹 API 설계 방식(REST)은 서버 주소와 HTTP 메서드의 의미를 함께 사용해 읽기와 변경을 구분하고 예측 가능한 인터페이스를 만드는 방식이다.

**실제 구현 근거.** 이 서비스는 `GET /api/me/chats`로 내 대화 기록을 읽고, `POST /api/chat`으로 새 질문을 처리하여 응답과 기록을 생성한다. 회원 등록·로그인도 목적에 맞는 POST 경로로 분리한다. REST의 자원 접근 의미와 함께 인증처럼 명령 성격이 있는 API도 목적을 구분하여 설계했다.

**검증 결과 및 확인 범위.** 격리 API 목록 및 실제 등록 계약 시험을 확인했다. 12월 18일 관리자 API 목록 200, 대화 기록 조회 200 및 채팅 처리 200이 운영 기록에 남아 있다. 모든 엔드포인트가 엄격한 자원명 중심의 REST만 사용한다고 과장하지 않는다.

**평가 시 설명 및 시연.** 두 경로를 비교해 “GET은 기록을 읽고, POST는 질문을 전달해 새로운 상담 결과를 생성하는 데 사용했습니다.”라고 설명한다. 관리자 API 목록에서 메서드와 주소를 확인할 수 있다.

**근거 자료:** [app.py:262–336](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L262-L336) · [app.py:398–406](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L398-L406) · [app.py:443–535](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L443-L535) · [api_catalog.py:232–331](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/api_catalog.py#L232-L331)  
**시험 자료:** [test_api_catalog.py:23–58](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_api_catalog.py#L23-L58)

##### EV17. 인증·인가와 비로그인 접근 제한

**평가 원문:** 인증/인가가 “왜 필요한지”가 서비스 흐름에 반영되어 있다(비로그인 접근 제한 근거가 동작으로 확인).

**판정: 충족**

**평가 목적.** 인증(Authentication)은 사용자가 누구인지 확인하는 과정이며, 인가(Authorization)는 그 사용자가 해당 기능이나 데이터에 접근할 권한이 있는지를 확인하는 과정이다.

**실제 구현 근거.** 서버는 세션으로 요청자를 인증하고 인증되지 않은 접근을 제한한다. 대화 기록 조회와 채팅 처리에서 사용자 확인 후 사용자·매장 범위를 적용하며, 역할별 기능은 승인 상태와 권한을 확인한다. 화면에서 메뉴를 가리는 것에만 의존하지 않고 서버에서 검사한다.

**검증 결과 및 확인 범위.** 시험에서 비로그인 보호 API의 401 반환과 사용자별 대화 분리를 검증했다. 12월 18일 실제 사이트에서 로그인 전에 세션 API가 401, 인증된 최고관리자의 API 목록은 200이었다. 실제 타인 대화 내용을 열어 보거나 고객 권한의 최신 전체 시연을 한 것은 아니다.

**평가 시 설명 및 시연.** 로그인 전 보호 기능 접근이 거부되는 상황과 로그인 후 승인된 기능의 접근을 안전하게 시연한다. “인증은 신원을 확인하고, 인가는 그 신원에 허용된 데이터와 기능만 열어 주기 때문에 개인정보와 업무 권한을 보호합니다.”라고 설명한다.

**근거 자료:** [auth.py:61–74](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/auth.py#L61-L74) · [app.py:124–190](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L124-L190) · [app.py:398–406](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L398-L406) · [app.py:443–475](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L443-L475)  
**시험 자료:** [test_app.py:89–109](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_app.py#L89-L109) · [test_app.py:124–144](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_app.py#L124-L144)

##### EV18. 서버 측 AI API 호출 및 키 보호

**평가 원문:** AI API 호출이 서버에서 수행되어 클라이언트에 키가 노출되지 않는다.

**판정: 충족**

**평가 목적.** 브라우저에서 AI 제공자를 직접 호출하면서 인증 키를 넣으면 이용자가 개발자 도구에서 키를 확인할 수 있다. 외부 AI 비밀값은 서버가 관리해야 한다.

**실제 구현 근거.** 브라우저는 자체 챗봇 API만 요청한다. `app.py`가 서버 내부 AI 제공자 클라이언트를 구성하고 `provider.py`의 `AsyncProvider`가 서버에서 인증 헤더를 붙여 외부 AI API와 통신한다. 응답에는 상담 결과와 필요한 식별 정보만 반환하도록 구현되어 있다.

**검증 결과 및 확인 범위.** 격리 외부 통신 모의 시험에서 서버 측 인증 헤더 사용과 응답 처리 계약을 확인했다. 브라우저 코드와 서버 통신 경로를 대조했다. 실제 API 키의 값을 공개하거나 고객의 브라우저에서 비밀값을 새로 수집한 것은 아니며 최신 실제 AI 전체 시연 판정은 EV02와 구분한다.

**평가 시 설명 및 시연.** 브라우저 요청 코드와 서버 `AsyncProvider` 코드를 비교해 “클라이언트는 질문을 우리 서버에 보내며 외부 AI의 인증 키는 서버 통신에만 사용됩니다.”라고 설명한다. 키 내용은 절대 화면에 표시하지 않는다.

**근거 자료:** [chat.js:30–64](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/frontend/chat.js#L30-L64) · [app.py:91–120](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L91-L120) · [provider.py:57–92](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/provider.py#L57-L92)  
**시험 자료:** [test_app.py:268–293](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_app.py#L268-L293)

##### EV19. AI 호출 실패·지연 대응 정책

**평가 원문:** AI 호출 실패/지연을 고려한 정책이 코드/동작으로 확인된다(타임아웃, 예외 처리, 사용자 안내).

**판정: 충족**

**평가 목적.** AI가 느리거나 실패할 것을 예상해 얼마나 기다리고, 어떤 오류는 대체 안내를 제공하며, 언제 사용자가 오류를 알아야 하는지 명시한 근거를 평가한다.

**실제 구현 근거.** 실행 설정에는 AI 응답 시간 제한이 있으며, `provider.py`는 시간 초과·429 호출 제한·외부 통신 오류 등을 구분한다. 대체 정책이 활성화되면 허용된 상황에서 공개 매장 사실을 이용해 자동 안내하고, 대체하지 않는 오류에는 상태 코드와 메시지를 반환한다. 유료 AI 호출 한도를 유지하며 실패한 제공자 요청을 무조건 자동 재호출하지 않는다.

**검증 결과 및 확인 범위.** 격리 시험에서 실패·시간 초과·키 누락·한도 제한·후속 복구와 호출 횟수 제한을 확인했다. 실제 이전 배포의 502 장애 기록도 있다. 최신 운영 설정 변경 또는 의도적인 장애 시험은 하지 않았다. 정상 AI 응답과 자동 대체 안내는 서로 다른 결과다.

**평가 시 설명 및 시연.** 오류 종류→예외 변환→대체 정책 판단→응답 표시의 흐름을 설명한다. “무한 대기를 막기 위해 시간 제한을 두고, 실패 시 사용자 안내와 안전한 대체 응답을 제공하며 비용을 발생시키는 반복 호출은 하지 않습니다.”라고 답변한다.

**근거 자료:** [settings.py:43–69](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/settings.py#L43-L69) · [provider.py:57–92](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/provider.py#L57-L92) · [app.py:475–533](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L475-L533) · [chat.js:108–153](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/frontend/chat.js#L108-L153)  
**시험 자료:** [test_ai_fallback.py:63–143](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_ai_fallback.py#L63-L143) · [test_live_guard.py:53–97](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_live_guard.py#L53-L97)

##### EV20. 대화 기록 저장 목적과 활용

**평가 원문:** 대화 로그를 왜 저장하는지(추적/운영/개선) 목적이 문서 또는 기능(로그 조회/확인 절차)로 이어진다.

**판정: 충족**

**평가 목적.** 대화 기록은 단순 저장 목적뿐 아니라 이용자가 이전 상담을 다시 확인하고, 운영자가 적절한 권한과 범위 안에서 문제를 확인할 수 있도록 필요하다.

**실제 구현 근거.** `docs/service.md`에는 사용자 대화 및 운영 추적 목적이 기록되어 있다. `chats`에 질문·답변·시각·사용자 식별 정보를 저장하고, `GET /api/me/chats` 및 내 기록 화면을 통해 사용자가 재조회할 수 있다. 서비스 동작 실패를 찾는 요청 사건 로그는 저장된 상담 본문과 구분한다.

**검증 결과 및 확인 범위.** 격리 시험에서 대화 이력 저장·재시작·사용자 분리를 확인했다. 12월 17일 및 12월 18일 운영 환경의 내 대화 조회 API 200 기록이 있다. 본문을 무제한으로 수집하거나 운영자가 모든 사용자 원문을 볼 수 있다는 증거는 아니며 개인정보와 조회 권한을 구분한다.

**평가 시 설명 및 시연.** 내 기록 화면과 `docs/service.md`의 목적을 연결한 뒤 “사용자 문의가 해결되었는지 기록을 통해 확인할 수 있고, 운영 문제는 별도 요청 사건 로그를 사용해 추적합니다.”라고 설명한다.

**근거 자료:** [service.md:1–4](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/docs/service.md#L1-L4) · [app.py:398–406](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L398-L406) · [store.py:120–147](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/store.py#L120-L147) · [chat.js:279–285](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/frontend/chat.js#L279-L285)  
**시험 자료:** [test_app.py:124–144](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/tests/test_app.py#L124-L144)

##### EV21. 요청·AI·DB 운영 기록과 원인 추적

**평가 원문:** 로그에 “운영 추적에 필요한 사건(요청/AI/DB)”이 남아, 문제 발생 시 원인 추적이 가능하다.

**판정: 충족**

**평가 목적.** 서비스에 문제가 생겼을 때 요청을 받았는지, AI 단계에서 실패했는지, DB 저장이 완료되었는지를 구분할 수 있는 운영 로그가 있어야 원인을 찾을 수 있다.

**실제 구현 근거.** 공통 요청 처리에서 요청 식별자(Request ID)를 부여하고 `event` 함수가 구조화된 기록을 남긴다. 대표 사건은 `request_received`, `ai_call_start`, `ai_call_success`/`ai_call_failure`, `db_save_success`/`db_save_failure`, `request_finished`이다. 질문·답변 원문이나 키를 운영 로그에 기록하는 기능으로 설계한 것이 아니다.

**검증 결과 및 확인 범위.** 12월 17일 이전 배포에서 AI 성공·DB 저장 및 별도 AI 실패 사건을 확인했다. 12월 18일 최신 배포에서도 (EV02에 기재한 4건) 동일 요청 ID의 AI 시작→성공→DB 저장 성공 연결을 확인했다. 25명·50명 동시 조건의 이전 부하 시험에서 HTTP 503 4건이 발생했으나 재실행은 성공했고 정확한 원인은 미확정이다. PR #55의 DB 오류 코드·잠금 종류 구분은 아직 운영 배포 전 후보이다.

**평가 시 설명 및 시연.** Railway 로그에서 실제 요청 식별자의 일부만 가림 처리해 사건 순서를 보여 준다. “AI 성공 로그가 없으면 AI 구간을, AI 성공 후 DB 저장 실패가 있으면 데이터 저장 구간을 의심할 수 있습니다. 같은 요청 ID로 연결하기 때문에 여러 요청을 구분할 수 있습니다.”라고 설명한다.

**근거 자료:** [app.py:73–88](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L73-L88) · [app.py:124–190](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L124-L190) · [app.py:497–528](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/src/backend/chatbot/app.py#L497-L528)

##### EV22. 협업 산출물과 실제 Git 이력

**평가 원문:** 협업 산출물(문서의 역할/작업 요약)이 Git 이력(커밋/PR)과 크게 모순되지 않는다.

**판정: 부분 충족**

**평가 목적.** 협업 기록이 단순 역할 명칭 목록에 그치지 않고 실제 수행한 코드 수정, 시험과 Git 커밋·PR에 연결되어야 한다.

**실제 구현 근거.** `harness/team.json`은 전문 역할과 책임을 정의하고 `harness/tasks.json`은 작업별 담당과 증거를 연결하며 `docs/progress.md`는 진행 상태를 기록한다. GitHub PR #26, #43, #45, #48 등의 실제 변경·검증 이력과 주요 기능 개발 내용은 대응한다.

**검증 결과 및 확인 범위.** 논리적 AI 역할과 작업 증거, 실제 병합 이력은 확인되었다. 그러나 일부 진행 문서는 이전 개발 시점의 상태를 포함하고 있으며, 실제 사람 팀원별 수행 내역과 커밋/PR을 일대일로 연결한 확인 자료가 부족하다. 독립 Codex Cloud 실행과 단일 AI의 논리적 역할을 별개의 사람 팀원으로 계산하지 않는다. 부분 충족을 유지한다.

**평가 시 설명 및 시연.** 실제 팀원 또는 본인의 역할을 확인 후 해당 PR·커밋·시험 증거에 연결한다. 예: PR #43은 DB 접근 분리, #45는 AI 대체 응답, #48은 기본 브랜치 통합을 증명하지만 특정 사람이 이를 모두 독립적으로 수행했다는 증거는 아니다. 개인별 실제 기여·직접 설명·시연 여부는 확인된 사실만 평가자에게 제출한다.

**근거 자료:** [team.json](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/harness/team.json) · [tasks.json](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/harness/tasks.json) · [progress.md](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/a8c29dfa702a566dfc0039d670d653b4fd975807/docs/progress.md) · [PR #26](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/26) · [#28](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/28) · [#32](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/32) · [#39](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/39) · [#43](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/43) · [#45](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/45)

**보고서 결론:** 서비스 기능 및 동작 6/7, 소스코드 구조 및 구현 8/8, 설계 원리 및 기술 이해도 6/7로 20/22 충족, 2/22 부분 충족의 사전 판정을 유지한다. 남은 부분은 EV02 고객 화면의 최신 실제 AI 전체 시연 증거와 EV22 실제 팀원별 기여 연결 증거이다. 공식 평가 및 학습자 직접 수행은 별도 판정이다.

## 17. 트러블슈팅
화면의 요청 ID로 서버 이벤트를 조회한다. API 429/타임아웃, 네트워크 단절, DB 오류, 인증·쿠키, 중복 요청을 [서비스 기술 문서](docs/service.md) 및 위 22문항 검증표의 실제 관측/격리 시험과 구분하여 확인한다.

## 18. 한계 및 확장 방향
캐시, 다국어, 접근성, 스케일 아웃, 다른 AI 제공자, LLM 품질 측정 등은 공식 평가 질문에 답할 사항이다. 실제 구현과 신규 확장 대안을 구분하고 향후 추가 검증의 한계를 설명한다.

## 19. 발표 및 포트폴리오
AI 풀스택 서비스 개발·운영 역량: 실제 서비스 URL, 사용자별 대화, 오류 복구·성능 측정, GitHub PR과 개인별 기여를 근거로 소개한다.

[평가·슬라이드·발표 통합 안내](docs/presentation/README.md)에서 47개 평가 ID와 슬라이드·대본·시연·근거·포트폴리오를 연결한다. 기존 제품 브랜치의 초기 발표 원고와 main의 12월 13일 발표 원고가 있으나 최신 제품과 증거를 대조해야 한다. 최종 PPTX/PDF 제작·렌더링, 학습자 실제 리허설 및 공식 평가는 미확인이다. 공개 시 실제 개인 기여·AI 협업·검증 증거 및 교육 자료 재배포 권한을 구분해 기록한다.

## 20. 개발 이력 및 참고 자료
공식 미션과 사용자 확정 평가 원문, 현행 15장 목차 및 이전 목차 원본을 보존했다. 사람 팀원과 AI 역할을 구분하며 실제 기여·커밋·배포는 별도 확인한다.

[Git 이력](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/commits/main/) · [원본 백업](backup/) · [이전 목차 원본(참고)](backup/README.md) · [공통 운영 지침](AGENTS.md). 기술 선택 기록·라이선스·사용자 직접 수행 기록은 확인 후 반영한다.

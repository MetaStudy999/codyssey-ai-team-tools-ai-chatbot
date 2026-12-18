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
[백엔드 파일별 역할 및 코드 지도](docs/backend-module-map.md)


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

## 17. 트러블슈팅
화면의 요청 ID로 서버 이벤트를 조회한다. API 429/타임아웃, 네트워크 단절, DB 오류, 인증·쿠키, 중복 요청을 [서비스 기술 문서](docs/service.md) 및 위 22문항 검증표의 실제 관측/격리 시험과 구분하여 확인한다.

### 오류 발생 시 처리 절차 및 평가 증거 (2026-12-18)

장애가 발생해도 장애 원인을 숨기거나 성공으로 표시하지 않는다. 아래 기존 운영 기능과 새 보완 후보를 구분한다.

| 오류 상황 | 사용자에게 제공되는 처리 | 서버 근거 |
|---|---|---|
| 질문 누락·길이 초과 | 입력 안내, HTTP 422 | 입력 스키마 및 공백 검증 |
| 비로그인·권한 부족 | HTTP 401/403, 재로그인 또는 권한 확인 안내 | 인증·인가, 매장 격리 |
| 중복 진행·충돌 | HTTP 409, 저장된 동일 제출이면 기존 응답 반환 | 사용자별 진행 잠금, 제출 ID 검사 |
| AI 제공자 인증 실패·응답 불량·연결 장애 | 활성화된 대체 정책에서는 자동 응답, 비활성화 시 AI_UNAVAILABLE(502) | 서버 제공자 예외 처리 |
| AI 응답 지연·사용량 초과 | 조건부 자동 응답 또는 HTTP 504/429 | 시간 제한 및 호출 한도 |
| DB 저장/조회 실패 | HTTP 503 DB_UNAVAILABLE, 잠시 후 기록 확인 안내 | 트랜잭션 롤백, 요청 ID |
| 동일 제출의 저장 성공 후 재전송 | 기존 답변 조회, 중복 저장 방지 | chat_submissions 및 요청 내용 비교 |

자동 대체 응답은 대체 가능한 AI 호출 실패나 호출하지 않는 정책 조건에서 허용된 공개 매장 자료로 안내한다. 실제 AI 호출 없이 자동 안내하는 모드와 호출 한도 소진의 경우도 설정에 따라 지원한다. 인증·인가·입력·DB 오류를 자동 응답으로 숨기지 않는다. 제공자 호출을 자동 재시도하지 않는다. 저장 전에 발생한 실패에서 수동으로 재질문할 경우 실제 AI 호출 및 비용이 다시 발생할 수 있다.

```mermaid
flowchart TD
  A[사용자 질문] --> B[인증·인가·입력 검사]
  B -->|실패| C[401 / 403 / 422 오류 안내]
  B -->|통과| D[AI 호출 또는 자동 안내 조건 확인]
  D -->|AI 성공| E[인공지능 응답]
  D -->|대체 가능한 실패 또는 조건| F[자동 응답]
  D -->|대체 불가| G[502 / 504 / 429 등 오류 안내]
  E --> H[SQLite 트랜잭션]
  F --> H
  H -->|성공| I[응답 출처와 기록 표시]
  H -->|실패| J[롤백 · HTTP 503 · 요청 ID]
```

**보완 후보(PR #54 기준, 아직 운영 배포 전):**

- DB 오류 종류를 SQLite 숫자 오류 코드와 분류로 기록한다. `BUSY`/ `LOCKED`(동시 쓰기·잠금), `CONSTRAINT`(제약조건), `READONLY`, `FULL`, `IO_ERROR`, `CANT_OPEN`, `CORRUPT`, `NOT_DATABASE`, `OTHER`를 구분한다. 원본 예외 문장·쿼리·질문·답변·API 키·토큰은 새 필드에 기록하지 않는다.
- 브라우저 세션 조회·갱신 중 DB 장애가 발생해도 공통 HTTP 503, 요청 ID, 보안 헤더를 반환하고 로그인 상태를 임의 해제하지 않는다.
- 기존 API 주소·메서드·오류 상태, SQLite 스키마, 기존 데이터, 자동 재호출 금지 및 AI 호출 한도를 유지한다.

**격리 환경 재현:** [tests/test_error_recovery.py](tests/test_error_recovery.py) 에서 실제 SQLite 연결로 쓰기 잠금과 읽기 잠금을 유발하고, 제약조건 위반·롤백·잠금 해제 후 복구·동일 제출 중복 저장 방지를 확인한다. 새 후보의 실제 시험 결과 및 남은 검증은 [오류 대응 작업 기록](harness/records/B71-ERROR-RECOVERY-20261218.md)을 참조한다.

```bash
# 승인된 격리 클라우드 시험 환경의 저장소 루트에서만 실행한다.
python -m unittest discover -s tests -p test_error_recovery.py -v
python -m unittest discover -s tests -p test_ai_fallback.py -v
```

**평가 연결:** EV05(AI 장애에도 서비스 지속), EV06(오류 안내), EV07(입력 검증), EV19(실패·지연 정책), EV21(요청/AI/DB 추적). 기존 22문항 원문과 사전 평가 판정은 유지한다. [최초 부하 시험](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/actions/runs/50200483285/job/154820300018)의 25/50명 조건에서 HTTP 503 총 4건, [동일 후보 재시험](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/actions/runs/50200483285/job/154820956992)은 성공했다. 이번 임시 DB 잠금 재현은 가능한 장애 유형을 입증하지만 과거 4건의 실제 원인까지 확정하지 않는다. 실제 운영 장애 강제 발생, 추가 AI 호출, Railway DB/설정 변경, 최신 고객 화면 실연 및 새 후보 독립 검증·배포는 별도 승인과 증거가 필요하다.

## 18. 한계 및 확장 방향
캐시, 다국어, 접근성, 스케일 아웃, 다른 AI 제공자, LLM 품질 측정 등은 공식 평가 질문에 답할 사항이다. 실제 구현과 신규 확장 대안을 구분하고 향후 추가 검증의 한계를 설명한다.

## 19. 발표 및 포트폴리오
AI 풀스택 서비스 개발·운영 역량: 실제 서비스 URL, 사용자별 대화, 오류 복구·성능 측정, GitHub PR과 개인별 기여를 근거로 소개한다.

[평가·슬라이드·발표 통합 안내](docs/presentation/README.md)에서 47개 평가 ID와 슬라이드·대본·시연·근거·포트폴리오를 연결한다. 기존 제품 브랜치의 초기 발표 원고와 main의 12월 13일 발표 원고가 있으나 최신 제품과 증거를 대조해야 한다. 최종 PPTX/PDF 제작·렌더링, 학습자 실제 리허설 및 공식 평가는 미확인이다. 공개 시 실제 개인 기여·AI 협업·검증 증거 및 교육 자료 재배포 권한을 구분해 기록한다.

## 20. 개발 이력 및 참고 자료
공식 미션과 사용자 확정 평가 원문, 현행 15장 목차 및 이전 목차 원본을 보존했다. 사람 팀원과 AI 역할을 구분하며 실제 기여·커밋·배포는 별도 확인한다.

[Git 이력](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/commits/main/) · [원본 백업](backup/) · [이전 목차 원본(참고)](backup/README.md) · [공통 운영 지침](AGENTS.md). 기술 선택 기록·라이선스·사용자 직접 수행 기록은 확인 후 반영한다.

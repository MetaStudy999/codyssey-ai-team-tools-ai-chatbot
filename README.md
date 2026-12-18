# 미션 B7-1 · AI Chatbot

웹 기반 AI 챗봇 서비스 개발 프로젝트 — Linux·웹·DB·AI API를 통합해 로그인한 사용자의 질문에 응답하고 외부에서 접속 가능한 서비스를 개발한다.

> **평가자용 최신 제품 안내 (2026-12-17 KST)**: main은 기획·학습·운영 지침 브랜치이며 실제 제품은 별도 제품 브랜치에 있다. [실제 서비스](https://b7-1-chatbot-staging.up.railway.app/) · [제품 소스](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/tree/mission/b7-1-dev-20261212-01) · [제품 실행/운영 문서](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/blob/mission/b7-1-dev-20261212-01/docs/service.md) · [최신 기준 배포 PR #39](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/39) · [22문항 보완 후보 PR #43](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/pull/43). 이 페이지의 장별 과거 설계/시험은 최신 운영 성과와 구분한다.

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
공식 미션·확정 평가 원문 및 15장 목차를 유지한다. 2026-12-17 읽기 확인: 제품 브랜치 SHA 0b4b8f21, Railway 배포 8f22ee0d SUCCESS·1/1 온라인·healthz 및 readyz 정상. [기준 CI](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/actions/runs/49578141507) 137/137 회귀·10/10 워크플로·37/37 하네스·27/27 지침·602/602 격리 mock 부하. 과거 실제 AI 웹 요청·응답 및 저장 성공 로그 확인; 최신 고객 실응답 재시험·실제 사람별 기여 증거는 별도. 신규 22문항 후보 PR #43은 미병합/검증 진행 상태이며 배포된 제품이 아니다.

[10단계 진행 현황](docs/progress.md)

## 06. 핵심 기능
필수: 로그인 사용자 질문/응답 웹 UI, 회원가입·로그인 및 접근 제어, 서버 AI API 호출·문맥 유지, 사용자별 대화 저장/추적, 로그·오류·입력 검증, 외부 접속, PR 및 팀원별 유의미한 커밋 10회 이상, 기술 문서·DB 확인 가이드.

## 07. 기술 스택
Python/FastAPI 필수, SQLite 권장. 프론트엔드, AI 제공자/모델, 문맥 구성, 타임아웃 값, 배포 플랫폼은 팀이 설계 후 확정한다. 환경 변수와 .gitignore로 비밀 관리.

## 08. 시스템 아키텍처
**초기 목표 설계 및 현재 제품의 핵심 요청 흐름:**

웹 사용자 → 인증/접근 제어 → FastAPI → 입력 검증·대화 문맥 → 서버 AI API → 응답 반환 및 DB 누적 저장 → 사용자별 조회. 서버 로그로 요청·AI·DB 이벤트 추적. 외부 접속 가능 Railway 환경은 실제 제품 브랜치에서 구현·배포되었다.

## 09. 내부 동작 원리
로그인 확인 → 질문 수신·검증 → 이전 대화 구성 → AI 호출(타임아웃/실패 처리) → 응답 표시·DB 저장 → 사용자의 로그 조회. 비인증 요청과 다른 사용자 데이터 접근을 차단한다.

## 10. 프로젝트 구조
[미션](docs/mission.md), [확정 평가](docs/evaluation/criteria.md), [추적표](docs/evaluation/traceability.md), [보관 자료](backup/). 애플리케이션 코드·환경 변수 예시·테스트·배포 구성은 [제품 브랜치](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/tree/mission/b7-1-dev-20261212-01)에 있다.

## 11. 개발환경
Python 및 FastAPI; SQLite 권장. 실제 버전, AI API 제공자·키 설정, 배포 환경은 승인된 개발 단계에서 확정한다. 비밀을 커밋하거나 브라우저에 노출하지 않는다.

## 12. 빠른 시작
저장소 열기(기존 작업 폴더와 충돌하지 않는 위치에서 실행):

```bash
git clone https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot.git
cd codyssey-ai-team-tools-ai-chatbot
```

실행은 main이 아니라 제품 브랜치에서 [제품 README 제12절](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/tree/mission/b7-1-dev-20261212-01#12-빠른-시작)을 따른다. 실제 서비스 링크는 상단에 있다.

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
로그인/비로그인·사용자 격리, 빈 입력·길이, AI 성공/실패/타임아웃, 대화 저장·조회·DB 오류, 로그 이벤트, 배포 외부 접속, 실제 PR/커밋·팀 문서 일치 여부를 시험할 계획이다.

[요구사항·시험 추적표](docs/evaluation/traceability.md). 시험 계획과 실제 결과를 구분한다. 기준 제품의 실제 자동 시험은 상단 CI에서 확인되며, 새로운 후보의 결과와 구분한다.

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

## 17. 트러블슈팅
API 429/타임아웃, 네트워크 단절, DB 오류, 인증·쿠키, 로그 추적, 재시도/중복 요청을 평가 범위에서 확인한다. 실제 장애 기록은 미확보.

## 18. 한계 및 확장 방향
캐시, 다국어, 접근성, 스케일 아웃, 다른 AI 제공자, LLM 품질 측정 등은 공식 평가 질문에 답할 사항이다. 실제 구현과 신규 확장 대안을 구분하고 향후 추가 검증의 한계를 설명한다.

## 19. 발표 및 포트폴리오
AI 풀스택 서비스 개발·운영 역량: 실제 서비스 URL, 사용자별 대화, 오류 복구·성능 측정, GitHub PR과 개인별 기여를 근거로 소개한다.

[평가·슬라이드·발표 통합 안내](docs/presentation/README.md)에서 47개 평가 ID와 슬라이드·대본·시연·근거·포트폴리오를 연결한다. 기존 제품 브랜치의 초기 발표 원고와 main의 12월 13일 발표 원고가 있으나 최신 제품과 증거를 대조해야 한다. 최종 PPTX/PDF 제작·렌더링, 학습자 실제 리허설 및 공식 평가는 미확인이다. 공개 시 실제 개인 기여·AI 협업·검증 증거 및 교육 자료 재배포 권한을 구분해 기록한다.

## 20. 개발 이력 및 참고 자료
공식 미션과 사용자 확정 평가 원문 및 17장 목차를 보존했다. 사람 팀원과 AI 역할을 구분하며 실제 기여·커밋·배포는 별도 확인한다.

[Git 이력](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/commits/main/) · [원본 백업](backup/) · [이전 목차 원본(참고)](backup/README.md) · [공통 운영 지침](AGENTS.md). 기술 선택 기록·라이선스·사용자 직접 수행 기록은 확인 후 반영한다.

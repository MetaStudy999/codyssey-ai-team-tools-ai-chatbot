# B7-1 제2장. 개발환경 및 협업 체계 구축

> 교안 V1.0 · 공식 요구사항과 팀의 설계 후보를 구분한다. 실제 서비스·협업·배포 검증은 미실시.

[제1장](./01-mission-and-service-planning.md) · [미션 원문](../mission.md) · [학습 목차](../../README.md#13-장별-따라하기) · [제2장 실습](../labs/02-environment-and-team-collaboration.md) · [평가 원문](../evaluation/criteria.md)

## 학습 목표
- Linux·Python·FastAPI의 역할 및 환경 버전을 확인한다.
- 기능 브랜치와 PR 기반 협업 및 실제 기여 기록을 설명한다.
- 가상환경과 비밀 설정을 분리하고 초기 실행을 계획한다.

준비: 제1장 개념, Git 저장소, 격리 Linux 및 Python 환경. 설치는 승인된 임시 환경에서만 진행한다.

## 2.1 Linux·Python·FastAPI 개발환경과 버전 확인

공식 미션은 Python 및 FastAPI를 사용하고 SQLite를 권장한다. 특정 Python 버전, AI 제공자, 모델, 배포 플랫폼, 프론트엔드 도구는 공식 원문이 고정하지 않는다. 호환성 확인 후 팀이 버전을 결정하고 기술 문서에 기록한다.

| 구성요소 | 역할 | 확인 방법 |
|---|---|---|
| Linux | 개발 및 실행 환경 | cat /etc/os-release |
| Python | 백엔드 프로그램 실행 | python3 --version |
| venv | 프로젝트별 패키지 격리 | python -m venv |
| FastAPI | HTTP 요청/응답 및 API 라우팅 | 패키지 버전 확인 |
| SQLite | 권장 대화 저장소 | Python sqlite3 모듈 버전 확인 |
| ASGI 서버 | 비동기 웹 앱 실행 | 예: Uvicorn 버전 확인 |

비동기 서버 게이트웨이 인터페이스(Asynchronous Server Gateway Interface, ASGI)는 웹 서버와 Python 비동기 애플리케이션 사이의 통신 규격이다. Uvicorn은 초기 실습 후보이지 공식 필수 도구로 추가 지정한 것은 아니다.

가상환경은 패키지를 분리하지만 운영체제 자원과 네트워크를 격리하는 VM 또는 컨테이너는 아니다. 가상머신(Virtual Machine, VM)은 게스트 OS를 실행하며 컨테이너는 일반적으로 호스트 커널을 공유한다. 실습 및 배포의 환경 차이를 기록한다.

## 2.2 GitHub 저장소·브랜치 전략·기능별 작업 분담

공식 원문은 main/develop 분리 또는 이에 준하는 브랜치 전략과 기능 단위 작업 흔적을 요구한다. 다음은 소규모 팀의 운영 후보이며 사용자 및 팀 승인 후 적용한다.

```mermaid
flowchart TD
 A[main 안정 버전] --> B[feature 기능 작업 브랜치]
 B --> C[작은 의미 단위 커밋]
 C --> D[PR 생성과 검토]
 D --> E[시험과 수정]
 E --> F[승인 후 병합]
 F --> A
```

풀 리퀘스트(Pull Request, PR)는 브랜치의 변경 내용을 다른 브랜치에 병합하기 전에 검토하는 요청이다. main에 직접 개발 결과를 반복해서 밀어 넣기보다 기능 단위 브랜치에서 작업하고 PR에서 검토와 시험 결과를 남긴다. 이번 교안 작성은 기존 승인 범위의 문서 반영이며 실제 학습팀의 PR 협업을 대신하지 않는다.

| 역할 후보 | 기능 단위 작업 | 증거 |
|---|---|---|
| 서비스 기획 | 사용자 시나리오, 범위 확정 | 기획 문서·검토 기록 |
| 웹 UI | 질문 입력, 상태·오류 표시 | 화면·시험·PR |
| 백엔드/인증 | 요청 검증, 로그인/접근 제어 | API·보안 시험 |
| AI/DB | 문맥, 호출·저장·조회 | 단위 시험·실행 로그 |
| 검증/배포 | 통합 시험, 문서, 배포 | 시험 결과·실제 URL |

역할 이름은 계획 후보다. 실제 팀원과 담당 업무는 아직 확정되지 않았으며 AI를 사람 팀원으로 계산하지 않는다.

## 2.3 PR 검토·병합과 실제 팀원별 유의미한 커밋 기록

공식 기준은 실제 팀원별 유의미한 커밋 10회 이상 및 PR 기반 Merge 기록이다. 문서 작성, 테스트, 기능 구현, 오류 수정 등 실제 작업의 목적·변경·결과를 확인하고 개인 기여와 연결한다. 빈 커밋, 분량을 억지로 쪼갠 커밋, AI나 가짜 팀원 명의의 커밋으로 숫자를 맞추지 않는다.

| PR 검토 항목 | 확인할 근거 |
|---|---|
| 목적과 범위 | 관련 요구사항/평가 ID |
| 실제 변경 | 파일 및 소스 차이 |
| 검증 | 시험 명령과 실제 결과 |
| 보안 | 키·비밀번호·사용자 데이터 노출 없음 |
| 검토 | 실제 검토자·수정 사항 |
| 병합 | 대상 브랜치 및 PR/커밋 기록 |

팀원별 기여를 추적할 때 git shortlog와 log는 참고 도구다. 커밋 개수만으로 유의미한 기여를 판정할 수 없고 계정/메일과 실제 담당자의 일치 및 PR 차이를 별도 검토해야 한다.

## 2.4 환경 변수 예시·비밀 파일 제외 및 초기 실행 계획

환경 변수(Environment Variable)는 프로그램 실행 시 설정을 전달하는 방식이다. 공식 원문은 비밀정보를 코드/문서에 넣지 않고 환경 변수로 관리하며 .env를 .gitignore에서 제외하도록 요구한다.

예시 키 이름은 제안이며 아직 실제 구현과 연결되지 않았다.

```dotenv
# .env.example — 실제 비밀값을 넣지 않는다
AI_API_KEY=
AI_MODEL=
AI_TIMEOUT_SECONDS=
DATABASE_URL=
```

.env.example은 이름과 설정 방법을 안내하는 공개 파일이고 .env는 실제 로컬 비밀 설정 파일이다. 예시 파일도 실제 키를 담으면 안 된다. .gitignore는 아직 추적하지 않는 파일을 제외하는 규칙이지 이미 커밋한 비밀을 삭제하는 도구가 아니다. 노출된 키는 폐기·교체하고 이력 처리 범위는 별도로 승인받는다.

초기 실행은 가상환경 → 의존성 설치 → 로컬 전용 테스트 앱 → 상태 응답 확인 → 종료의 흐름으로 연습한다. API 호출, 계정 인증, DB 저장 및 외부 배포는 이후 장에서 구현한다. FastAPI 설치 실습은 네트워크와 패키지 설치 승인이 있는 격리 임시 환경에서만 한다.

## 평가 연결

[B7-1-E03](../evaluation/EVALUATION_GUIDE.md#b7-1-e03) · [B7-1-E04](../evaluation/EVALUATION_GUIDE.md#b7-1-e04) · [B7-1-E21](../evaluation/EVALUATION_GUIDE.md#b7-1-e21) · [B7-1-E23](../evaluation/EVALUATION_GUIDE.md#b7-1-e23) · [B7-1-E39](../evaluation/EVALUATION_GUIDE.md#b7-1-e39) · [B7-1-E40](../evaluation/EVALUATION_GUIDE.md#b7-1-e40) · [B7-1-E41](../evaluation/EVALUATION_GUIDE.md#b7-1-e41) · [B7-1-E45](../evaluation/EVALUATION_GUIDE.md#b7-1-e45)

본 장은 기초·협업·설정 설계와 관련된다. 실제 구현/검증 장은 기존 추적표를 유지한다. 필요 근거: 실제 버전, 실행 및 협업 기록, 환경 변수 이름·제외 정책, 소스/시험. [추적표](../evaluation/traceability.md). 평가 답변 DRAFTED, 실제 서비스·협업 NOT_VERIFIED.

## 이해 확인

### 문제 1. 공식 기술과 권장 기술의 차이는?

<details><summary>정답 확인</summary>

Python/FastAPI는 필수, SQLite는 권장이다.

</details>

### 문제 2. PR은 무엇인가?

<details><summary>정답 확인</summary>

변경 내용을 검토하고 시험한 뒤 대상 브랜치에 병합하는 요청이다.

</details>

### 문제 3. 팀원별 10회 커밋은 개수만 채우면 되는가?

<details><summary>정답 확인</summary>

아니다. 실제 팀원의 유의미한 기여와 PR·차이·작업 기록을 확인해야 한다.

</details>

### 문제 4. .gitignore를 추가하면 과거 비밀 노출도 사라지는가?

<details><summary>정답 확인</summary>

아니다. 이미 추적/커밋된 파일과 노출 키는 별도 조치가 필요하다.

</details>

### 문제 5. 초기 health 응답이 챗봇 검증인가?

<details><summary>정답 확인</summary>

아니다. 로컬 HTTP 실행의 교육 예제일 뿐이다.

</details>

## 다음 장

제3장. 시스템 아키텍처와 기술 선택. 실제 환경 및 팀 협업 계획을 확인하고 진행한다.

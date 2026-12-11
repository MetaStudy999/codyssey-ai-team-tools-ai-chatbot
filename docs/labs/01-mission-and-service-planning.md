# B7-1 제1장 실습. 미션 이해와 서비스 기획

> 상태: 실습 문서 작성 완료 · 실제 실행 NOT_VERIFIED. 예시·예상 출력과 관측 결과를 구분한다.

[제1장 교안](../chapters/01-mission-and-service-planning.md) · [평가 안내](../evaluation/EVALUATION_GUIDE.md) · [추적표](../evaluation/traceability.md)

**실습 목표:** 해결하려는 문제·대상 사용자·서비스 가치를 구분하여 설명한다. 사용자 시나리오와 공식 필수 제출물 및 성공 조건을 정리한다. 웹 화면·인증·FastAPI·AI API·DB·로그의 연결을 설명하고 실제 팀 역할을 계획한다.

**준비:** Linux Bash, Git, Python(버전 확인; 설치 및 서비스 구성은 후속 장). 예상 소요 20~35분(학습자에 따라 다름). 운영 서비스 변경, 유료 API 호출이나 패키지 설치는 하지 않는다.

## 실습 1.1 — 미션 자료 및 프로젝트 상태 확인

**실행 위치:** 해당 미션 저장소 최상위 폴더. Linux Bash 터미널. 파일 수정, 패키지 설치, API 호출 없이 확인만 한다.

```bash
pwd
git rev-parse --show-toplevel
git rev-parse --short HEAD
python3 --version
test -f docs/mission.md && echo "mission: present"
test -f docs/evaluation/criteria.md && echo "criteria: present"
```

- pwd는 현재 폴더, git rev-parse는 저장소 경로 및 커밋을 표시한다.
- python3 --version은 설치된 Python 버전을 확인한다. 공식 원문에서 구체적인 버전을 고정하지 않았으므로 제2장에서 결정한다.
- test -f는 파일 존재 여부를 확인한다. 문서 존재가 웹 서비스 동작 성공을 의미하지 않는다.

## 실습 1.2 — 문제 정의와 사용자 시나리오 작성

아래 양식을 자신의 메모에 복사하여 직접 채운다. 예시를 팀의 확정 기획으로 제출하지 않는다.

```markdown
# 서비스 기획 초안
- 문제:
- 대상 사용자:
- 제공 가치:
- 대표 사용자 시나리오:
- 성공 기준:
- 구현 제외 범위:
- 팀에서 확정할 기술 선택:
```

가입→로그인→질문→응답→내 대화 조회를 표로 그리고 비로그인, 빈 질문, AI 오류를 각 실패 시나리오로 추가한다. 오류가 발생하면 사용자가 무엇을 볼지 설명한다.

## 실습 1.3 — 요청 흐름과 로그 의미 체험

**교육용 모의 데이터:** 외부 AI API, 실제 인증, DB, 웹 서버를 호출하지 않는다. 아래 예제는 요청 ID가 이벤트를 연결하는 원리만 보여준다.

```bash
python3 - <<'PY'
request_id = 'sample-001'
events = [
    'request_received',
    'ai_call_start',
    'ai_call_success',
    'db_save_success',
]
for event in events:
    print('SIMULATED', 'request_id=' + request_id, event)
PY
```

- request_id는 예제 요청의 식별자, events는 가상 이벤트 목록이다.
- for는 같은 요청에 속한 이벤트를 순서대로 출력한다.
- 예상 출력: SIMULATED request_id=sample-001 로 시작하는 네 줄. 실제 로그나 AI 호출 성공 증거가 아니다.
- ai_call_success를 ai_call_failure로 변경하고 성공 저장 이벤트가 나오면 어떤 문제가 있는지 설명한다. 실제 정책은 후속 구현에서 결정한다.

### 협업 및 제출 준비

실제 팀원이 정해지면 역할·작업·검토 책임을 기록한다. 필요한 제출물 목록과 역할을 연결하고 PR 및 커밋 기준을 확인한다. 아직 담당자가 정해지지 않았으면 미정으로 둔다.

### 오류 대응

- 저장소가 아니라는 오류: 해당 미션 폴더인지 확인한다.
- Python이 없으면 제2장의 환경 준비 과정에서 해결한다. 이 장에서 설치하지 않는다.
- API 키를 요구하는 명령이나 실제 서비스 URL을 임의로 사용하지 않는다.

## 실습 완료 체크리스트

- [ ] 공식 미션과 필수 결과물을 읽고 설명했다.
- [ ] 예제 실행 또는 시나리오 작성 실습을 직접 수행했다.
- [ ] 예상 결과와 실제 결과를 구분하여 기록했다.
- [ ] 관련 평가 질의에 답변하고 부족한 개념을 표시했다.

## 실제 수행 기록 (사용자 작성)

| 항목 | 값 |
|---|---|
| 날짜·시간 / 환경 / Git 커밋 | 미기록 |
| 실제 명령과 출력 | 미실행 |
| 예상과 일치 여부 | NOT_VERIFIED |
| 개인 이해도·재현 여부 | 미확인 |

가상 예제는 SIMULATED 또는 REFERENCE로 표시하고, 실제 미션 증거는 후속 장에서 확보한다.

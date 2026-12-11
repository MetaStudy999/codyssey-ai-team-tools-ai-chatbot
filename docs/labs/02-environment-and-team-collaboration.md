# B7-1 제2장 실습. 개발환경 및 협업 체계 구축

> 문서 작성 완료 · 사용자 환경 및 실제 서비스 실행 NOT_VERIFIED. 교육용 예제와 실제 성과를 구분한다.

[교안](../chapters/02-environment-and-team-collaboration.md) · [평가 안내](../evaluation/EVALUATION_GUIDE.md) · [추적표](../evaluation/traceability.md)

**목표:** Linux·Python·FastAPI의 역할 및 환경 버전을 확인한다. 기능 브랜치와 PR 기반 협업 및 실제 기여 기록을 설명한다. 가상환경과 비밀 설정을 분리하고 초기 실행을 계획한다.

**준비:** 격리 Linux, Git, Python, curl. 예상 40~70분. 패키지 설치 및 로컬 서버는 승인 조건 충족 시만 실행한다. AI API 호출·배포·실제 협업 변경은 하지 않는다.

## 실습 2.1 — 읽기 전용 환경 확인

실행 위치: Linux 게스트의 7-1 저장소 최상위. 운영 호스트 및 서비스 설정을 변경하지 않는다.

```bash
cat /etc/os-release
uname -m
git rev-parse HEAD
git status --short
python3 --version
python3 -c 'import sys, sqlite3; print(sys.executable); print(sqlite3.sqlite_version)'
```

git status는 변경 상태, sys.executable은 실제 실행 파일 경로, sqlite3.sqlite_version은 Python이 연결하는 SQLite 버전이다. Python과 FastAPI의 실제 채택 버전은 팀에서 결정한다.

## 실습 2.2 — 격리된 초기 실행 환경 연습 (조건부)

실행 위치: Bash. 다음 명령은 새 임시 폴더를 만들며 기존 저장소를 변경하지 않는다. 패키지 설치에 필요한 네트워크 및 승인 조건을 먼저 확인한다. 설치에 실패하면 다음 명령을 진행하지 않는다.

```bash
work=$(mktemp -d)
printf 'Practice workspace: %s\n' "$work"
python3 -m venv "$work/.venv"
"$work/.venv/bin/python" -m pip install fastapi uvicorn
"$work/.venv/bin/python" -m pip show fastapi uvicorn
```

-m pip는 지정한 가상환경 Python에 패키지를 설치한다. pip show는 실제 버전을 표시한다. 위 명령은 교육용 후보 패키지를 설치하는 것이며 운영 의존성을 확정하지 않는다. 시스템 Python이나 전역 패키지를 변경하지 않는다.

최소 응답 예제(실제 챗봇 구현 아님)를 임시 폴더에 작성한다.

```bash
cat > "$work/practice_app.py" <<'PY'
from fastapi import FastAPI

app = FastAPI()

@app.get("/health")
def health():
    return {"status": "ok", "mode": "practice"}
PY
"$work/.venv/bin/python" -m uvicorn practice_app:app --app-dir "$work" --host 127.0.0.1 --port 8766
```

--app-dir은 임시 모듈 경로, --host 127.0.0.1은 로컬 접속만 허용, --port 8766은 실습 포트다. 사용 중이면 다른 비어 있는 포트를 선택하고 아래 요청 포트도 일치시킨다. 별도 터미널에서 확인한다.

```bash
curl --fail --silent --show-error http://127.0.0.1:8766/health
```

예상 JSON은 {"status":"ok","mode":"practice"}이다. 실제 응답을 기록하고 서버 터미널에서 Ctrl+C로 종료한다. 설치/실행 실패 시 원인과 실제 오류를 기록한다. 실습이 끝나면 본인이 생성한 임시 폴더만 확인 후 정리한다. AI API·실제 DB·외부 배포 검증으로 간주하지 않는다.

## 실습 2.3 — 협업 이력 관찰 및 작업 계획

다음은 기존 저장소를 읽기만 한다. 실제 브랜치·PR·커밋을 만들지 않는다.

```bash
git branch -a
git log -5 --format='%h %ad %an %s' --date=short
git shortlog -sn HEAD
```

branch -a는 브랜치 참조, log는 최근 커밋의 해시·날짜·작성자·제목, shortlog -sn HEAD는 현재 이력에서 작성자별 개수를 표시한다. 수치만으로 실제 유의미한 커밋 기준을 충족했다고 판단하지 않는다.

PR 계획을 직접 작성한다.

| 항목 | 예시/실제 입력 |
|---|---|
| 기능 | 로그인 입력 검증(예시) |
| 브랜치 후보 | feature/auth-validation |
| 실제 담당자 | 미정 |
| 관련 평가 | B7-1-E21, E23 |
| 시험 및 증거 | 성공/거부 입력, 실제 로그 및 차이 |
| 리뷰·병합 | 실제 팀 검토 후 기록 |

## 실습 2.4 — 비밀 파일 제외 원리 시험

실제 키 없이 새 임시 Git 저장소에서 .gitignore 정책을 시험한다.

```bash
(
  set -e
  work=$(mktemp -d)
  cd "$work"
  git init -q
  printf '%s\n' '.env' '.venv/' '__pycache__/' > .gitignore
  printf '%s\n' 'AI_API_KEY=' > .env.example
  printf '%s\n' 'AI_API_KEY=PLACEHOLDER_NOT_A_SECRET' > .env
  git check-ignore -v .env
  if git check-ignore -q .env.example; then
    echo 'CHECK: example unexpectedly ignored'
  else
    echo 'example not ignored'
  fi
  git status --short
  printf 'Practice workspace: %s\n' "$work"
)
```

git init은 임시 저장소만 초기화한다. git check-ignore -v는 적용 규칙을 보여 준다. 예상은 .env 제외 및 .env.example 미제외다. 실제 키를 입력하거나 git add/commit/push를 하지 않는다. 완료 후 임시 경로를 확인하고 자신이 만든 폴더만 정리한다.

오류 대응: venv/패키지 설치가 막히면 환경 차단을 기록하고 시스템 전역 설치로 우회하지 않는다. 포트 충돌 시 다른 서비스를 종료하지 않는다. .env가 이미 추적된 저장소라면 실제 값을 출력하지 말고 별도 승인된 보안 조치를 수행한다.

## 실습 완료 체크리스트

- [ ] 환경 버전 및 가상환경 확인
- [ ] 로컬 초기 실행 예제 결과 기록(조건 충족 시)
- [ ] 브랜치·PR·실제 기여 기준 설명
- [ ] 비밀 제외 규칙 시험 및 실제 결과 기록
- [ ] 관련 평가 질문과 다음 장 준비 확인

## 실제 수행 기록

| 항목 | 기록 |
|---|---|
| 날짜·환경·커밋 | 미기록 |
| 실행 명령·실제 출력 | 미실행 |
| 차단/오류 및 조치 | 미확인 |
| 실제 팀원별 기여·PR·서비스 | NOT_VERIFIED |

학습 예제 결과를 실제 프로젝트 구현 증거로 제출하지 않는다.

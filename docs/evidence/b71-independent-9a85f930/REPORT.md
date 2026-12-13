# 미션 7-1 독립 검증 결과

판정: **V01~V05 모두 PASS — 지정 후보의 mock·임시 DB 범위**. 제품 70/70 PASS, 실패 0, 건너뜀 0. Node 37/37 PASS, 의존성 알려진 취약점 0건. 운영 및 실제 AI 품질 인수를 뜻하지 않는다.

- 검증 기록 ID: `B71-A09-20261213T0433Z-9a85f930` (이번 검증에 부여한 로컬 증거 ID).
- 실제 Cloud 환경 ID: `ccarenv_b64_Y2NhcmVudl9kMWUyN2IwODRhMjQ4MTkxOGZhYzhiNWQ1NTIxMjA3Ng`.
- 플랫폼 Cloud task/thread ID는 현재 도구에서 제공되지 않았다. 위 기록 ID를 플랫폼 발급 작업 ID라고 주장하지 않는다.
- 수행자: 현재 Codex Cloud의 단일 검증 에이전트, 순차 시험. 기존 ChatGPT 자체 CI 결과와 별도로 실행했다. 별도 하위 에이전트 없음.
- 검증일: 2026-12-13 UTC, 약 04:33~04:38.
- 제품 SHA: `9a85f930b42c21c1b1f68a7346a4bbdf3338aea5`.
- 지시문·승인 원본·하네스 SHA: main `1ba70621096d4cf4b96be277e2fa735f8b1b1db1`. PROMPTS.md 마지막 인수인계, AGENTS.md, GOALS.md, PLANS.md 및 관련 harness 기록 확인.
- 제품 경로: `/tmp/b71-independent-9a85f930`, detached worktree. 최초·최종 git status --short 모두 빈 출력. 기존 `/workspace/codyssey-ai-team-tools-ai-chatbot`도 변경 없음.
- 환경: Debian 13, Python 3.12.14, Node v24.22.3, Docker 29.9.2, Playwright 1.58.0, 설치된 Chromium 156.0.8078.79. Python 의존성은 후보 requirements.txt 그대로 별도 venv에 설치(전체 버전: logs/versions.txt).
- 기존 CI 49059260909: head SHA 일치, regression/harness/container/dependencies 4/4 success를 GitHub API로 확인(logs/prior-ci*.json). 원본 CI 로그 다운로드는 results-receiver.actions.githubusercontent.com Forbidden으로 BLOCKED. 기존 70/70 주장은 독립 결과로 재사용하지 않았으며 아래 결과는 새로 실행했다.

## V01~V05 승인 기준과 결과

누적 수치는 겹치는 기존 시험을 포함하며 서로 더하지 않는다. 이전 PR별 과거 SHA를 각각 시험한 것이 아니라 사용자가 지정한 최종 통합 SHA에 기존 V01~V05 기준을 적용했다.

| 검증 | 실제 검증 내용 | 결과/시험 연결 |
|---|---|---|
| V01 | 비로그인 401, 일반 고객 권한 거절, 점주/시스템 관리자 권한, 자기 매장 수정, 교차 매장 차단, DB 유지 및 AI 호출 한도 | PASS, 기반 API 27/27 + 컨테이너 보존 |
| V02 | 고객 PC/모바일, 키보드·로그아웃, 사용자 대화 격리, 공개 매장 정보, 안전 텍스트 렌더링, 응답 유실 재시도·AI 중복 호출 방지 | PASS, 고객 브라우저 6/6, 누적 33/33 |
| V03 | 서버 역할 자동 전환, 점주 자기 매장 조회·수정, 타 매장 거절, 고객 화면 왕복, 로그아웃/403 상태 초기화, 빈 지표 구분 | PASS, 점주 브라우저 5/5, 누적 38/38 |
| V04 | 관리자 권한·회원 승인·역할, 매장 등록/점주 배정, KST 일별 집계, 비밀/개인 문답 비노출, 미측정 응답률/비용 및 mock 상태 표시 | PASS, 관리자 API 3/3 + 브라우저 5/5, 누적 46/46 |
| V05 | 공개 카탈로그/revision 409, 사용자·매장 문맥 격리와 공유 동의, 프롬프트 자료/지시 경계, 호출 한도, 주문 가격 스냅샷/UUID 중복 방지, 예약 시간·상태·소유권·취소 및 통계, 기존 데이터 보존 | PASS, 업무 API 6/6 + 브라우저 1/1, 누적 53/53; 추가 감사 17/17 포함 총 70/70 |

추가 감사에서 동시 주문 4회에 DB 레코드 1개, 주문 응답 유실 후 동일 UUID 재시도, 카탈로그 실패/매장 전환 실패 시 문맥·공유·화면 정합성, 관리자 정수 범위 초과 422, 그래프 축 고유 정수, 접근성 3개를 확인했다. QA-01~04 과거 결함은 해당 회귀에서 재발하지 않았다. QA-05는 새 pip-audit에서 알려진 취약점 0건이다.

## 실제 시험 명령과 원본 로그

실행 위치는 제품 worktree, Python은 `/tmp/b71-verify-venv/bin/python`이다. 전체 실행 스크립트: [run-tests.sh](run-tests.sh). 각 명령 원문: [logs/commands.txt](logs/commands.txt), 종료 코드: [logs/results.tsv](logs/results.tsv).

```bash
/workspace/b71-verification-20261213/run-tests.sh
```

이 스크립트는 AI_MODE=mock, B71_EVIDENCE_DIR, B71_LEGACY_STORE, 임시 CHAT_DB_PATH 및 PLAYWRIGHT_BROWSERS_PATH를 설정하고 아래 명령을 각 패턴에 실행했다.

```bash
/tmp/b71-verify-venv/bin/python -m unittest discover -s tests -p '<패턴>' -v
```

| 패턴 | PASS | FAIL | 원본 로그 |
|---|---:|---:|---|
| test_store_access.py | 5 | 0 | logs/test_store_access.py.log |
| test_account_admin.py | 3 | 0 | logs/test_account_admin.py.log |
| test_app.py | 13 | 0 | logs/test_app.py.log |
| test_live_guard.py | 4 | 0 | logs/test_live_guard.py.log |
| test_live_transport.py | 2 | 0 | logs/test_live_transport.py.log |
| test_admin_overview.py | 3 | 0 | logs/test_admin_overview.py.log |
| test_business.py | 6 | 0 | logs/test_business.py.log |
| test_browser.py | 6 | 0 | logs/test_browser.py.log |
| test_owner_browser.py | 5 | 0 | logs/test_owner_browser.py.log |
| test_system_admin_browser.py | 5 | 0 | logs/test_system_admin_browser.py.log |
| test_business_browser.py | 1 | 0 | logs/test_business_browser.py.log |
| test_release_audit*.py | 17 | 0 | logs/test_release_audit*.py.log |
| 합계 | 70 | 0 | logs/test-summary.json |

`test_live_guard`는 httpx.MockTransport, `test_live_transport`는 127.0.0.1의 합성 HTTPS 제공자만 사용했다. 내부 설정 이름이 live인 경우에도 실제 AI API 호출은 없다. 임시 인증서·합성 키만 사용했다.

추가 명령:

```bash
# main 하네스를 추출한 증거 디렉터리에서
node harness/validate.cjs
node --test harness/validate.test.cjs
# 제품 worktree에서
/tmp/b71-verify-venv/bin/pip check
/tmp/b71-verify-venv/bin/pip-audit --cache-dir /workspace/b71-verification-20261213/audit-cache -r requirements.txt --format json --output /workspace/b71-verification-20261213/logs/dependencies.json
# 컨테이너: 아래 스크립트가 network none, 임시 볼륨으로 실행 후 자원을 정리
/workspace/b71-verification-20261213/run-container.sh
```

- Node 구조 검사 PASS, 시험 37/37 PASS: logs/harness-validate.log, logs/harness-tests.log.
- pip check PASS, pip-audit 18개 의존성/알려진 취약점 0: logs/pip-check.log, logs/pip-audit-final.log, logs/dependencies.json.
- 컨테이너 최종 PASS: logs/container-probe-final.log 및 logs/container-server.log. 비루트 UID 10001, mock 모드, health/readiness, 페이지, 비로그인 거절, 가입/로그인, 두 문답의 문맥·사용자 격리, 실제 컨테이너 restart 후 2건 동일성, DB 반복 초기화 2회 후 행 보존, integrity_check=ok, foreign_key_check=[] 확인. volume과 컨테이너는 정리 완료.
- 이전 실제 스키마 `a90c59690bce2b3aa7c52e98bb2b8cc322d49b44:chatbot/store.py`를 legacy-store.py로 추출해 합성 사용자/문답/매장 입력 후 최신 initialize 두 번 실행, 기존 행과 무결성 유지 확인. 운영 DB/백업 파일은 사용하지 않았다.

## 화면 증거와 차이

PC viewport 1672×941, 모바일 375×800에서 새로 렌더링했다. PNG는 full_page 캡처이므로 높이는 viewport보다 길다. 새 PC/모바일 6장과 업무 화면을 직접 열어 확인했다.

- 고객: screens/customer-desktop.png, customer-mobile.png. 점주: owner-desktop.png, owner-mobile.png. 관리자: system-admin-desktop.png, system-admin-mobile.png.
- 업무: business-customer-order.png에서 시험 라떼 4500원 ×2, 총 9000원 접수 대기와 외부 결제/확정 아님 표시. business-owner-order.png에서 점주 승인, 외부 결제·배송 미실행 안내 확인.
- 비교 자료: screens/comparison-customer.jpg, comparison-owner.jpg, comparison-admin.jpg. 원본을 변경하지 않은 육안 대조용 축소 합성이다.
- 공통 네이비 사이드바·배너·역할별 카드·모바일 단일 열 및 점주 선형 그래프가 반영되었다. 실사 배경·기기 프레임·3D 장식·메뉴 사진은 원본과 차이가 있다. 수치가 없는 화면은 빈 상태/미측정으로 표시한다. 관리자 실제 4명·1개 매장과 원본 예시 1248명·342개 매장을 동일하게 만들지 않았다.
- 모바일 전체 페이지 캡처에서 고정 하단 메뉴가 그래프 부근에 보이며 축 글씨가 작다. 기존 수락 기록과 일치하는 시각 차이이며 이번 자동 시험에서 기능 실패는 없었다. 픽셀 동일성을 주장하지 않는다. main의 사용자 디자인 3/3 승인 기록을 유지한다.
- 승인 원본 SHA-256: 고객 88766f403b8b788b6911c56d5b0591ec47cd07f130605161db4aa07e3b218b66, 점주 b9311d6aff7c14a68665409fc1fe4000a69f476195862929c7686964f1a50112, 관리자 32dbcd591896b1677d0cc390603372dc2c31f2dcc891fbca940d44d08f95b33f.

## 발견된 실행 문제와 제한

제품 기능 실패는 발견하지 않았다. 다음 환경 문제의 최초 실패를 성공 결과에 숨기지 않는다.

1. Playwright 기본 캐시 경로가 읽기 전용이어서 설치 실패. /tmp 경로로 변경한 다운로드도 cdn.playwright.dev 403 Domain forbidden으로 차단. 설치된 `/usr/bin/chromium`을 Playwright 예상 실행 파일 경로에 심볼릭 링크해 시험했다. 따라서 CI의 Chromium 145와 동일 버전 재현은 BLOCKED, Chromium 156에서의 시험은 PASS. 로그: browser-install.log, browser-install-retry.log.
2. 원래 Dockerfile의 빌드는 Cloud 프록시 CA 신뢰 오류로 실패(logs/docker-build.log). 제품 파일을 수정하지 않고 외부 Dockerfile.session에 BuildKit secret CA 마운트만 추가, TLS 검증 유지 후 빌드했다. 명령은 아래와 같다.
3. Cloud 체크아웃은 Git 100644 파일도 실제 600으로 생성했다. 그대로 COPY한 컨테이너는 UID 10001에서 `/app/chatbot/__init__.py` PermissionError로 시작 실패, probe 종료 137. Git archive로 만든 임시 빌드 사본도 같은 제한이 적용되어, 그 사본에만 `chmod -R a+rX /tmp/b71-build-context`를 적용해 644/755로 정규화했다. 소스 바이트 변경은 없다. 최종 빌드와 컨테이너 시험은 PASS. 이 환경에서 원래 권한 그대로의 이미지는 실행 불가임을 명시한다.
4. pip-audit 기본 캐시와 XDG 캐시 시도는 경로 권한 오류로 실패. 명시적 --cache-dir 사용 후 완료(logs/pip-audit*.log).
5. Starlette TestClient의 httpx 사용에 대한 폐기 예정 경고가 있다. 현재 시험 실패나 취약점으로 판정하지 않았다.

```bash
# 제품 원본에 대한 최초 빌드
 docker --host=unix:///var/run/docker.sock build -t b71-independent:9a85f930 .
# 최종: 같은 Git 소스의 임시 권한 정규화 사본 + Cloud CA secret
 docker --host=unix:///var/run/docker.sock build -f /workspace/b71-verification-20261213/Dockerfile.session --secret id=proxy_ca,src=/etc/ssl/certs/ca-certificates.crt -t b71-independent:9a85f930 /tmp/b71-build-context
```

Docker 실행 시 DOCKER_HOST/CONTEXT/TLS 계열 변수를 unset하고 같은 로컬 소켓을 사용했다. 최종 이미지 ID는 sha256:f7dcf2ab7b78f76e2bfe126af7a5a12113771d0a0547187a506e4e2ec2145992이다. 원래 Dockerfile을 수정 없이 빌드·실행한 것과 구분한다.

실제 모델의 답변 품질·인젝션 방어 성공률·응답률·비용, 운영 볼륨·운영 백업/복원·운영 재시작, 외부 서비스 연동은 NOT_VERIFIED(이번 금지 범위). 공식 평가 및 사용자 숙달 판정도 변경하지 않았다. 프롬프트 자료/지시 경계 PASS는 mock 요청 payload 계약에 한정한다.

제품 코드·시험·승인 원본 수정, 커밋·push·병합·배포, 운영 데이터 접근, 실제 AI 호출 없음. 저장소 원장 상태는 수정하지 않았다. 이번 결과와 이전 BLOCKED 원장을 갱신하려면 이 보고서와 새 증거를 근거로 별도 반영할 수 있다.

# 1. 미션 목표

**웹에서 질문을 이어 가고 내 대화를 다시 찾는다.**

- 로그인한 학습자가 질문하고 같은 화면에서 응답을 확인한다.
- 운영자는 요청 ID로 AI 호출과 저장 결과를 추적한다.

[공식 B7-1 미션](../mission.md) · [발표 대본](script.md)

---

# 2. 기술 선택

**Python·FastAPI와 파일 기반 SQLite로 첫 실행을 단순화했다.**

| 구성 | 역할 |
|---|---|
| FastAPI | 입력 검증, 인증, API 응답 |
| SQLite | 계정·세션·사용자별 대화 |
| HTTPX | 서버의 비동기 AI 요청 |
| HTML·CSS·JavaScript | 같은 화면에서 질문·답변·기록 표시 |

[실제 구성과 의존성](../service.md#요청-흐름) · [평가 E03](../evaluation/product-review.md#b7-1-e03)

---

# 3. 아키텍처

**인증된 사용자의 기록에서 문맥을 읽고 답변을 저장한다.**

```text
브라우저 ── HTTP + Bearer 토큰 ──▶ FastAPI
                                  ├─ 인증·최근 대화 조회 ◀──▶ SQLite
                                  ├─ 서버 AI 어댑터 ◀── HTTPS ──▶ 모의 제공자
                                  └─ 답변·UTC 시각 저장 ───────▶ SQLite
브라우저 ◀────────────── 저장된 답변 또는 요청 ID가 포함된 오류
```

브라우저 연결과 모의 제공자 HTTPS는 각각 기존 로컬 시험에서 관측했다. [구성도와 API](../service.md) · [시험 증거](../evidence/mission-next-20261212-02.md)

---

# 4. 핵심 기능

**대화 내용과 세션은 사용자별로 관리된다.**

- 회원가입·로그인과 기기별 세션, 현재 세션 로그아웃
- 최근 최대 3개 질문·답변 쌍으로 구성한 문맥
- 내 대화 저장·조회, 유실 응답을 같은 제출 ID로 재시도하면 저장된 답변 재사용

[인증·저장·재시도 명세](../service.md#http-요청과-응답) · [평가 E21](../evaluation/product-review.md#b7-1-e21) · [평가 E28](../evaluation/product-review.md#b7-1-e28)

---

# 5. 실행 시연

**질문 → 후속 질문 → 개인 기록 확인**

<img src="../evidence/mission-next-20261212-02-browser.png" alt="테스트 계정으로 모의 질문 두 건과 이전 질문을 참조하는 답변을 표시한 Chromium 화면" width="240">

Chromium 375px 시연 캡처이며 화면의 답변은 모의 AI가 생성했다. [실시간 시연 절차](demo.md#화면-시연)

---

# 6. 시험과 평가 근거

**로컬 제품 시험 19 PASS · 0 FAIL**

| 시험 | 통과 |
|---|---:|
| API와 설정 | 13 |
| Chromium 루프백 | 4 |
| 로컬 HTTPS 모의 AI | 2 |

평가 47개 중 로컬·모의 근거 29개, 미검증 18개. 기존 시험 로그에서 요청 ID로 AI 실패 이벤트와 HTTP 응답을 연결했다. [관측 로그](../evidence/mission-next-20261212-02.md#요청과-운영-로그) · [평가 근거](../evaluation/product-review.md)

---

# 7. 문제 해결

**잘못된 AI 주소는 시작 시점에 발견한다.**

잘못된 포트가 설정을 통과해 HTTP 클라이언트에서 거부되는 문제를 재현했다. 시작 시에 주소를 검증하고, 모의 HTTPS의 429 날짜형 대기 시간을 초로 전달하며, AI 실패 로그에는 경과 시간을 넣는다. [설정·HTTPS 시험](../evidence/mission-next-20261212-02.md#실행과-결과)

---

# 8. 검증 범위와 남은 조건

**제품 동작은 로컬 단일 워커와 모의 AI로 검증했다.**

- 실제 제공자·모델, 외부 HTTPS 평가 URL은 미검증
- 운영 부하와 실제 모델 답변 품질은 미측정
- 실제 팀원별 기여와 PR 병합, 학습자 독립 재현은 미확인

[외부 검증 승인과 실행 절차](../evaluation/external-verification.md)

---

# 9. 실행 방법

**저장소 루트에서 임시 SQLite로 모의 모드를 연다.**

```bash
b71_demo_dir=$(mktemp -d)
AI_MODE=mock CHAT_DB_PATH="$b71_demo_dir/chatbot.sqlite3" \
  python -m uvicorn chatbot.app:create_app --factory --host 127.0.0.1 --port 8000 --no-access-log
```

가상환경과 의존성 설치는 [README 빠른 시작](../../README.md#12-빠른-시작)에 있다. 브라우저에서 `http://127.0.0.1:8000/`을 연다. [시연 절차](demo.md#로컬-실행)

---

# 10. 질의응답

- 사용자별 대화 접근을 서버가 어떻게 구분하는가? [E21](../evaluation/product-review.md#b7-1-e21)
- 타임아웃과 요청 재시도는 어디에서 처리하는가? [E12](../evaluation/product-review.md#b7-1-e12) · [E28](../evaluation/product-review.md#b7-1-e28)
- 실제 AI와 외부 접속을 완료하려면 어떤 증거가 필요한가? [T05·T09](../evaluation/external-verification.md)

[47개 문항별 답변](../evaluation/product-review.md) · [학습자 모의 평가](../evaluation/learner-rehearsal.md) · [포트폴리오 요약](portfolio.md)

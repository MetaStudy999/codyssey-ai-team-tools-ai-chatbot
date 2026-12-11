# B7-1 제3장 실습. 시스템 아키텍처와 기술 선택

> 문서 작성 완료 · 설계 및 모의 응답 실습. 실제 FastAPI/인증/DB/외부 AI 연결은 NOT_VERIFIED.

[교안](../chapters/03-architecture-and-technology.md) · [평가 안내](../evaluation/EVALUATION_GUIDE.md) · [추적표](../evaluation/traceability.md)

**준비:** Python, Bash, Git 및 제1~2장. 실제 API 키·사용자 정보는 사용하지 않는다. 예상 소요 30~60분.

## 실습 3.1 — 구성요소와 요청 흐름 확인

저장소 최상위에서 읽기 전용으로 확인한다.

```bash
git rev-parse HEAD
python3 --version
git status --short
```

교안의 시스템 그림을 보고 다음 표에 실제 역할을 적는다. API 호출, 인증, DB 처리 담당 모듈을 섞지 않는 이유를 설명한다.

| 구성요소 | 입력 | 출력 | 실패 시 처리 |
|---|---|---|---|
| 라우터 | 인증 요청 및 질문 | 서비스 결과 | 검증/인증 오류 |
| AI 어댑터 | 문맥과 질문 | 답변 | 타임아웃/실패 |
| 저장소 | 사용자 ID 및 대화 | 기록 ID | 저장 실패 |
| 로그 | 추적 ID와 이벤트 | 추적 기록 | 비밀정보 제외 |

## 실습 3.2 — 모의 API 계약 확인

다음 코드는 HTTP 서버가 아닌 순수 Python 교육 예제이다. 실제 인증과 AI 호출을 우회한 것처럼 서비스에 사용하지 않는다. 테스트 대역을 이용해 요청 흐름과 오류 계약을 확인한다.

```bash
python3 - <<'PY'
def model_request(authenticated, question, ai_result, saved):
    if not authenticated:
        return 401, 'AUTH_REQUIRED'
    if not isinstance(question, str) or not question.strip():
        return 422, 'INVALID_INPUT'
    if ai_result == 'timeout':
        return 504, 'AI_TIMEOUT'
    if ai_result != 'ok':
        return 502, 'AI_UNAVAILABLE'
    if not saved:
        return 503, 'DB_UNAVAILABLE'
    return 200, 'OK'

cases = [
    (False, 'hello', 'ok', True, (401, 'AUTH_REQUIRED')),
    (True, '   ', 'ok', True, (422, 'INVALID_INPUT')),
    (True, 'hello', 'timeout', True, (504, 'AI_TIMEOUT')),
    (True, 'hello', 'error', True, (502, 'AI_UNAVAILABLE')),
    (True, 'hello', 'ok', False, (503, 'DB_UNAVAILABLE')),
    (True, 'hello', 'ok', True, (200, 'OK')),
]
for auth, question, ai, saved, expected in cases:
    result = model_request(auth, question, ai, saved)
    assert result == expected, (result, expected)
    print('SIMULATED', result)
print('6 contract examples matched')
PY
```

authenticated/ai_result/saved는 가상 시험 변수다. strip은 앞뒤 공백을 제거하고, isinstance는 질문의 자료형을 확인한다. assert는 기대값과 실제 함수 반환값을 비교한다. 예상은 6개 모의 계약 일치이다. 이 결과는 네트워크 응답, 실제 인증, AI 호출 또는 DB 저장 성공을 입증하지 않는다. 실제 API 테스트에서는 이 가상 변수를 외부 요청으로 신뢰하지 않고 서버의 인증·저장소·어댑터 결과로 판정한다.

## 실습 3.3 — 기술 의사결정 기록 작성

아래 양식을 자신의 실습 메모에 복사하여 작성한다. 팀 결정이 없으면 미정으로 기록한다.

```markdown
# 기술 선택 기록
- 결정 대상:
- 공식 요구사항:
- 검토 대안:
- 선택 이유:
- 제한 및 위험:
- 검증 방법:
- 결정 상태: 미정 또는 실제 합의
```

Python/FastAPI는 공식 필수, SQLite는 권장임을 구분한다. AI 모델·문맥 범위·타임아웃·외부 배포 플랫폼은 실제 팀 결정 및 시험 전 확정했다고 기록하지 않는다.

## 실습 3.4 — 평가 재현 시나리오 준비

| 평가 | 재현 계획 | 필요 증거 |
|---|---|---|
| 기술 선택 E03/E04 | 대안과 공식 요구 비교 | 팀 결정 기록 및 실제 버전 |
| 책임 분리 E39/E41 | 요청 경로 및 모듈 책임 설명 | 실제 소스 구조 |
| 제공자 교체 E14 | 테스트 대역 교체 후 동일 계약 검사 | 어댑터 테스트 |
| 확장 E05/E07 | 측정 지표 및 병목 설명 | 실제 지연·오류·DB 측정 |
| 전체 흐름 E46 | 질문부터 응답·저장까지 추적 | 구성도, 실제 요청 ID·로그 |

이 장은 API 설계와 오류 시험 계획이며 실제 배포 또는 부하 시험을 하지 않는다. Python 예제 실패 시 실제 입력과 분기 순서를 확인한다. 실제 서버가 없는데 curl 성공이나 서비스 URL을 기재하지 않는다.

## 실제 사용자 수행 기록

- [ ] 구성도와 요청 흐름을 본인이 설명한다.
- [ ] 모의 계약 6개를 실행하고 출력을 구분한다.
- [ ] 팀 기술 선택과 API 계약을 검토한다.
- [ ] 관련 평가 ID별 실제 구현 및 증거 수집 계획을 설명한다.

| 항목 | 값 |
|---|---|
| 사용자 실행 날짜·환경·Git 커밋 | 미기록 |
| 사용자 모의 예제 출력 | 미실행 |
| 실제 API·DB·AI 연동 및 사용자 숙달 | NOT_VERIFIED |

예제에는 비밀키가 필요하지 않다. 실제 데이터나 운영 로그를 외부에 공개하지 않는다.

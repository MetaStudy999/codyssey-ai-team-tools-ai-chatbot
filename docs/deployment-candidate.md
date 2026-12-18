# B7-1 컨테이너 배포 후보 (CI 실행 검증 완료)

## 범위 및 상태

기존 검증 제품과 Python 3.12 계열을 대상으로 한 배포 포장만 추가했다. 기존 제품 코드, 15장 교안, 평가 원문 47개 및 기존 19/19 로컬 시험 결과는 변경하지 않는다. Docker 빌드 및 모의 AI 컨테이너 실행은 GitHub Actions에서 검증 완료했다. Railway 시험 환경 외부 배포는 모의 AI로 검증 완료했다. 이미지 보안 검사와 실제 외부 AI 호출은 NOT_VERIFIED다. 운영 배포 전에 승인된 이미지의 다이제스트와 의존성 잠금/보안 검사 결과를 기록한다.

## 실제 CI 검증 기록

- 2026-12-12, [GitHub Actions 실행 기록](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/actions/runs/48939374352), job `150520333924`: SUCCESS.
- 시험 커밋 `102e8c14a66d2bcaf23f19ae8a2fd47dee184572`, 병합 커밋 `f11a8e84ba95ce5e142d5eab3e2749c4879f82ab`.
- 이미지 빌드, UID 10001 실행, 실제 HTTP 시험 7/7(상태, 웹 화면, 미인증 차단, 가입·로그인, 모의 문맥, 계정 격리, 재시작 후 저장), 시험 자원 정리 성공.
- 실제 외부 AI 및 공개 URL 검증은 별도 승인이 필요하다. 이 시험은 모의 AI와 루프백 HTTP만 사용했다.

## 구성

- 기본 AI 모드는 mock. API 키를 빌드 인자 또는 이미지에 넣지 않는다.
- 실행 계정 UID/GID 10001, 단일 Uvicorn 워커, 기본 포트 8000 (PORT로 설정 가능).
- SQLite 데이터는 /app/data에 영구 저장 공간을 연결한다. 빈 명명 볼륨 또는 UID 10001에 쓰기 권한이 있는 승인된 마운트를 사용한다. 기존 데이터는 덮어쓰지 않는다.
- 컨테이너는 내부 HTTP만 제공한다. 외부 공개는 승인된 HTTPS 진입점과 접속 제어를 사용한다. 전달 헤더는 기본적으로 신뢰하지 않는다.
- /readyz는 DB 읽기만 확인한다. 실제 AI, 쓰기, 계정 격리, 저장 지속성은 별도로 시험한다.

## 승인된 로컬 Docker 환경에서 검증

아래는 예시 명령이며 현재 실행 결과가 아니다. 동일 이름의 기존 컨테이너/볼륨/포트가 있으면 중단하고 새 시험 이름을 승인받는다. 운영 볼륨을 사용하지 않는다.

```bash
docker build -t b71-candidate:local .
docker volume create b71-candidate-test-data
docker run -d --name b71-candidate-test \
  --publish 127.0.0.1:18000:8000 \
  --mount type=volume,source=b71-candidate-test-data,target=/app/data \
  --env AI_MODE=mock b71-candidate:local
curl --fail http://127.0.0.1:18000/healthz
curl --fail http://127.0.0.1:18000/readyz
docker exec b71-candidate-test id
```

브라우저에서 가입·로그인·모의 질문·개인 기록과 별도 계정의 접근 차단을 시험한다. 승인된 시험 컨테이너를 재시작한 후 기록 보존을 확인한다. 사용한 이미지 SHA, 명령, 관측 시각과 결과를 기록한다. 비밀정보와 시험 계정 비밀번호는 증빙에 포함하지 않는다.

시험 종료 시 이번에 만든 컨테이너만 정지한다. 시험 볼륨 삭제는 증거와 데이터 보존 필요성을 확인한 후 별도 승인에 따라 수행한다.

## 외부 검증

[외부 검증 승인 및 절차](evaluation/external-verification.md)를 따른다. T05 실제 AI와 T09 외부 HTTPS 접근을 별도로 승인한다. 공급자 비용 상한을 강제할 수 없는 환경에서는 실제 AI를 켜지 않는다. 배포 대상의 영구 볼륨 권한, TLS, 공개 범위, 비용 및 복구 경로를 먼저 확인한다.


## Railway 실제 배포 및 외부 검증 (2026-12-12)

- [시험 서비스](https://b7-1-chatbot-staging.up.railway.app/) · 배포 `020daee6-dbc1-4be9-8886-9626e349c866` SUCCESS.
- 첫 배포의 SQLite 접근 오류를 Railway 시작 명령의 폴더 소유권 초기화 및 UID/GID 10001 전환으로 해결했다. 제품 이미지 변경 없음. `/readyz` HTTP 200 확인.
- CPU 0.5 vCPU, 메모리 500MB, 볼륨 500MB(`/app/data`), 절전 활성화. 실제 API 키 미설정, 모의 AI 유지.
- [독립 외부 HTTPS 시험](https://github.com/MetaStudy999/codyssey-ai-team-tools-ai-chatbot/actions/runs/48941820901) 6/6 PASS. 홈 및 상태 경로, 비인증 차단, 가입/로그인, 모의 문맥, DB 저장/계정 격리, 토큰 폐기. 시험 계정 및 기록은 보존. 외부 서비스 재시작 후 DB 지속성은 미시험이며 컨테이너 CI의 재시작 시험과 구분한다.

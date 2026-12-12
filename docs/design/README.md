# 미션 7-1 · 챗봇 디자인 시안

> 상태: 실행형 UI 프로토타입 작성 완료. 실제 서비스 백엔드와 연결되지 않은 디자인 검토용 산출물이다.

## 고객용 화면 최종 승인

[고객용 화면 디자인 V1.0](customer-screen-approved.md) — 2026-12-13 사용자 승인. 고화질 원본 WebP 등록 및 원본 일치 검증 완료. 기존 프로토타입은 이전 검토 자료로 보존한다.

## 점주·시스템 관리자 화면 최종 승인

| 화면 | 디자인 명세 | 원본 등록 상태 |
|---|---|---|
| 고객 | [V1.0](customer-screen-approved.md) | [원본](customer-screen-approved.webp) 등록 완료 |
| 점주 | [V1.0](owner-screen-approved.md) | [원본](owner-screen-approved.webp) 등록·일치 확인 완료 |
| 시스템 관리자 | [V1.0](admin-screen-approved.md) | [원본](admin-screen-approved.webp) 등록·일치 확인 완료 |

세 화면은 사용자 승인 디자인을 기준으로 개발하며 임의 재생성·압축·화질 저하를 금지한다. 이전 프로토타입은 참고용이다. 디자인 확정과 실제 화면 구현·시험·배포는 구분한다.

## 바로 보기

- [실행형 HTML 프로토타입](prototype.html) — 파일을 내려받아 최신 Chrome 또는 Edge에서 연다.
- [고객용 확정 디자인 원본 (1672 × 941)](customer-screen-approved.webp)
- [점주용 확정 디자인 원본 (1672 × 941)](owner-screen-approved.webp)
- [시스템 관리자 확정 디자인 원본 (1672 × 941)](admin-screen-approved.webp)
- [디자인 기획서](design-brief.md)
- [압축된 원본 HTML](prototype-source.html.gz) — 원본 HTML을 보존한 gzip 파일이다.

### 고객 화면 V1.0

![사용자 승인 고객 화면 디자인 V1.0](customer-screen-approved.webp)

### 점주 화면 V1.0

![사용자 승인 점주 화면 디자인 V1.0](owner-screen-approved.webp)

### 시스템 관리자 화면 V1.0

![사용자 승인 시스템 관리자 화면 디자인 V1.0](admin-screen-approved.webp)

## 화면 구성

1. PC 메인 화면: 브랜드, 대화 기록, 추천 질문, 대화 입력창
2. 대화 화면: 사용자/AI 말풍선, 답변 복사, 응답 대기 표시
3. 오류 상태: AI 응답 지연·실패 안내 예시
4. 대화 기록: 새 대화, 검색, 이전 대화 선택
5. 로그인 시안: 이메일·비밀번호 입력 화면
6. 모바일: 접이식 사이드바와 한 열 레이아웃

## 데모 상호작용

- 추천 질문을 눌러 질문을 입력하고 예시 답변을 확인한다.
- Enter 전송, Shift+Enter 줄바꿈
- 새 대화 생성 및 대화 제목 검색
- 오류 관련 질문으로 오류 안내 화면 확인
- 로그아웃 버튼으로 로그인 시안 전환

## 중요한 구현 경계

이 프로토타입의 답변은 브라우저 안에서 만든 예시 응답이다. 로그인은 화면 전환만 수행한다. 사용자 계정 인증, 서버 측 권한 확인, FastAPI API, 실제 AI API, SQLite 저장·조회, 외부 배포는 연결되어 있지 않다.

따라서 이 시안의 동작을 미션 필수 기능의 실제 구현 완료나 운영 검증 PASS로 계산하지 않는다. 실제 개발 시에는 기존 미션의 인증·사용자별 데이터 격리·AI 호출·문맥 유지·대화 저장·로그·오류 처리·외부 접속 요구사항과 연결해야 한다.

## 파일 구성

- `prototype.html`: gzip 원본을 브라우저에서 자동 복원하는 실행용 진입 파일
- `prototype-source.html.gz`: 제작된 HTML 원본의 압축 보관본
- `customer-screen-approved.webp`: 사용자 승인 고화질 원본 (1672 × 941, 151080 bytes). 이전 SVG 시안은 Git 이력에 보존하며 현행 폴더에서 제외.
- `owner-screen-approved.webp`: 사용자 승인 고화질 원본 (1672 × 941, 140752 bytes).
- `admin-screen-approved.webp`: 사용자 승인 고화질 원본 (1672 × 941, 134188 bytes).
- `design-brief.md`: 디자인 목적·범위·색상·상호작용·연동 기준

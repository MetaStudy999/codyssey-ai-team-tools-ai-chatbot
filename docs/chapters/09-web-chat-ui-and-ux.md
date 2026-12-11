# B7-1 제9장. 웹 챗봇 UI와 사용자 경험

> 교안 V1.0 · 공식 원문 4.1~4.5 기반. 오프라인 Chromium 및 FastAPI TestClient 연계 시험 9/9 PASS. 실제 브라우저 네트워크·외부 AI·운영 보안은 미검증.

[제8장](08-async-and-external-failure.md) · [미션 원문](../mission.md) · [실습](../labs/09-web-chat-ui-and-ux.md)

## 학습 목표

- 회원가입/로그인, 질문·응답, 본인 기록의 사용자 흐름을 설명한다.
- 진행 및 오류 상태와 안전한 재시도 정책을 설명한다.
- 반응형 화면, 접근성 및 웹 표준 점검 방법을 익힌다.

## 9.1 로그인 상태에서 질문·응답 및 대화 조회 화면

사용자 인터페이스(User Interface, UI)는 화면에 나타나는 구성 요소이고 사용자 경험(User Experience, UX)은 사용자가 목표를 달성하는 전체 경험이다. 공식 미션은 로그인 사용자만 질문하고 같은 화면에서 응답을 확인하며 사용자별 기록을 조회하도록 요구한다.

```mermaid
flowchart TD
 A[회원가입·로그인] --> B[서버 인증]
 B --> C[질문 입력]
 C --> D[요청 진행]
 D --> E[응답 및 DB 저장]
 E --> F[본인 기록 갱신]
 D --> G[오류 안내 및 기록 확인]
```

제6장 FastAPI 사본에 HTML 경로를 연결한다. CSS/JavaScript는 화면·입력·상태를 처리한다. 토큰은 화면의 메모리 변수에만 보관하며 브라우저 저장소에 지속 저장하지 않는다. 서버 인증과 사용자별 DB 필터는 그대로 유지한다. 화면을 숨기는 것만으로 접근 제어가 완료되지 않는다. 화면 로그아웃은 토큰 제거이지 서버 세션 폐기까지 수행한 것이 아니다. 실제 로그아웃 API 및 세션 폐기는 후속 통합 조건이다. 이번 시험은 제6장 모의 제공자를 사용하며 제7~8장의 실제 AI/비동기 연결을 완료한 것으로 주장하지 않는다.

## 9.2 응답 지연·진행 상태·오류 안내·재시도 흐름

| 상태 | 화면 처리 |
|---|---|
| 질문 제출 | 입력 확인 후 기다리는 중 표시 |
| 응답 대기 | 버튼 중복 클릭 제한 |
| 성공 | 대화 기록 재조회 및 응답 표시 |
| 실패 | 오류 안내, 가능한 경우 질문 유지 |
| 401 | 토큰 제거 및 재로그인 |
| 네트워크 단절 | 성공/실패 불확실성 안내, 기록 먼저 확인 |

자동 재시도하지 않는다. 요청이 서버에 도달했지만 응답만 유실될 수 있으므로 기록 확인을 먼저 유도한다. 중복 요청의 서버 측 방지, 실제 연결 중단, 429 재시도, 타임아웃과 동시 요청은 제8장 및 후속 통합 검증에서 확인한다. 브라우저에서 AI 키나 내부 오류를 출력하지 않는다.

## 9.3 UI/UX·반응형·키보드 Tab 접근성 점검

반응형(Responsive) 화면은 폭에 따라 콘텐츠가 조정된다. label과 input의 연결, 실제 button/form 요소, focus-visible, aria-live 상태 메시지를 적용한다. 사용자 제공 문자열은 textContent로 표시해 HTML 실행을 막는다. 375px 화면의 가로 넘침과 최초 Tab 포커스를 실제 Chromium에서 확인했다. 모든 Tab 순서, 화면 읽기 도구, 색상 대비, 모바일 실기기 및 전체 접근성 기준 충족은 별도 검증이 필요하다.

## 9.4 웹 표준·파비콘·오픈그래프·다국어 적용 여부 검토

HTML 문서 타입, UTF-8, viewport, lang=ko, 제목을 적용한다. 파비콘(Favicon)은 브라우저 탭 아이콘, 오픈그래프(Open Graph, OG)는 링크 공유용 메타정보다. 이 예제는 SVG 데이터 아이콘과 OG 제목·설명을 포함한다. 실제 공개 URL의 OG 이미지·미리보기는 미검증이다. 다국어는 한국어만 구현했으므로 번역 사전 및 언어 선택 설계를 후속 후보로 남긴다.

HTML 응답과 사용자별 기록 요청은 캐시하지 않는 방향으로 설계했다. 실제 API 응답 헤더·프록시·CDN의 캐시 정책은 별도 점검한다. 배포 시 정적 파일 해시 기반 이름 및 HTML 재검증으로 구버전 문제를 줄일 수 있다. 사용자별 비공개 기록은 공유 캐시에 포함하지 않는다.

## 평가 연결

[B7-1-E02](../evaluation/EVALUATION_GUIDE.md#b7-1-e02) · [B7-1-E08](../evaluation/EVALUATION_GUIDE.md#b7-1-e08) · [B7-1-E09](../evaluation/EVALUATION_GUIDE.md#b7-1-e09) · [B7-1-E23](../evaluation/EVALUATION_GUIDE.md#b7-1-e23) · [B7-1-E25](../evaluation/EVALUATION_GUIDE.md#b7-1-e25) · [B7-1-E26](../evaluation/EVALUATION_GUIDE.md#b7-1-e26) · [B7-1-E27](../evaluation/EVALUATION_GUIDE.md#b7-1-e27) · [B7-1-E28](../evaluation/EVALUATION_GUIDE.md#b7-1-e28) · [B7-1-E29](../evaluation/EVALUATION_GUIDE.md#b7-1-e29) · [B7-1-E30](../evaluation/EVALUATION_GUIDE.md#b7-1-e30) · [B7-1-E31](../evaluation/EVALUATION_GUIDE.md#b7-1-e31) · [B7-1-E35](../evaluation/EVALUATION_GUIDE.md#b7-1-e35) · [B7-1-E36](../evaluation/EVALUATION_GUIDE.md#b7-1-e36) · [B7-1-E37](../evaluation/EVALUATION_GUIDE.md#b7-1-e37) · [B7-1-E38](../evaluation/EVALUATION_GUIDE.md#b7-1-e38) · [B7-1-E42](../evaluation/EVALUATION_GUIDE.md#b7-1-e42). [추적표](../evaluation/traceability.md) 유지.

E29~E31은 사용자 경험, E35~E38은 접근성·웹 표준, E25~E28은 오류/진행 상태, E08/E09는 캐시, E23은 입력 처리, E42는 불필요한 호출 검토와 연결한다. 실제 브라우저 네트워크와 전체 서비스 검증 전에는 모든 평가 조건을 PASS로 표시하지 않는다.

## 이해 확인

1. 화면에서 채팅을 숨기면 서버 보안도 완료되는가? — 아니다.
2. 왜 textContent를 사용하나? — 사용자의 문자를 HTML 코드로 해석하지 않도록 한다.
3. 오류 후 바로 재시도하면? — 기존 요청이 이미 처리되었을 수 있다.
4. 한 번의 Tab 시험으로 접근성 전체가 검증되는가? — 아니다.
5. 화면 로그아웃과 서버 세션 폐기의 차이는? — 전자는 화면 토큰 제거, 후자는 서버의 세션 무효화다.

## 다음 장

제10장. 운영 로그와 장애 진단.

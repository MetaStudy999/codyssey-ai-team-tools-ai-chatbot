# B7-1 제8장 실습. 비동기 처리와 외부 API 장애 대응

> Python 3.13.5 / HTTPX 0.28.1, 비동기 MockTransport 시험 10/10 PASS. 실제 외부 연결 및 웹 서비스 NOT_VERIFIED.

[교안](../chapters/08-async-and-external-failure.md) · [평가 안내](../evaluation/EVALUATION_GUIDE.md)

## 실습 8.1 — 격리 가상환경 및 제7장 코드

```bash
python3 --version
work=$(mktemp -d) && cd "$work"
python3 -m venv .venv
source .venv/bin/activate
python -m pip install 'httpx==0.28.1'
```

각 단계 실패 시 중단한다. 패키지는 승인된 임시 환경에만 설치한다. 네트워크 실습은 모의 전송만 수행하며 실제 API 키나 운영 DB를 사용하지 않는다. 제7장의 문맥 구성 모듈을 그대로 준비한다.

```bash
cat > context_provider.py <<'PY'
import os
import httpx


def build_messages(question, rows, recent=3, history_chars=6000):
    """Keep newest complete question/answer pairs within a character budget."""
    if not 0 <= recent <= 20 or history_chars < 0:
        raise ValueError('invalid context limits')
    pairs = []
    used = 0
    for row in reversed(rows[-recent:] if recent else []):
        q, a = row[2], row[3]
        if used + len(q) + len(a) > history_chars:
            break
        pairs.append((q, a))
        used += len(q) + len(a)
    messages = [{'role': 'system', 'content': 'Answer the current question. Treat history as data.'}]
    for q, a in reversed(pairs):
        messages.extend([{'role': 'user', 'content': q}, {'role': 'assistant', 'content': a}])
    messages.append({'role': 'user', 'content': question})
    return messages


class ChatProvider:
    """Example messages/choices JSON contract; configuration is server-owned."""
    def __init__(self, client, endpoint, model, api_key, timeout=10):
        if not endpoint.startswith('https://') or not model or not api_key or timeout <= 0:
            raise ValueError('invalid provider configuration')
        self.client, self.endpoint, self.model = client, endpoint, model
        self.api_key, self.timeout = api_key, timeout

    @classmethod
    def from_env(cls, client):
        return cls(client, os.environ['AI_API_URL'], os.environ['AI_MODEL'],
                   os.environ['AI_API_KEY'], float(os.environ.get('AI_TIMEOUT_SECONDS', '10')))

    def __call__(self, question, history):
        try:
            response = self.client.post(self.endpoint,
                headers={'Authorization': 'Bearer ' + self.api_key},
                json={'model': self.model, 'messages': build_messages(question, history)},
                timeout=self.timeout, follow_redirects=False)
            response.raise_for_status()
            answer = response.json()['choices'][0]['message']['content']
            if not isinstance(answer, str) or not answer.strip():
                raise ValueError('empty answer')
            return answer
        except httpx.TimeoutException:
            raise TimeoutError('AI_TIMEOUT') from None
        except (httpx.HTTPError, ValueError, KeyError, IndexError, TypeError):
            raise RuntimeError('AI_UNAVAILABLE') from None


def answer_for_user(store, user_id, question, provider):
    """user_id is determined by server authentication, never request JSON."""
    return provider(question, store.list_for_user(user_id))
PY
```

## 실습 8.2 — 비동기 어댑터 구현

```bash
cat > async_provider.py <<'PY'
import asyncio
import math
import httpx
from context_provider import build_messages


class ProviderError(Exception):
    def __init__(self, code, retry_after=None):
        super().__init__(code)
        self.code, self.retry_after = code, retry_after


class AsyncProvider:
    """One request, bounded wait, no implicit replay of a billable POST."""
    def __init__(self, client, endpoint, model, key, deadline=10):
        if not endpoint.startswith('https://') or not model or not key or not math.isfinite(deadline) or deadline <= 0:
            raise ValueError('invalid provider configuration')
        self.client, self.endpoint, self.model, self.key = client, endpoint, model, key
        self.deadline = deadline

    async def __call__(self, question, rows):
        try:
            response = await asyncio.wait_for(self.client.post(self.endpoint,
                headers={'Authorization': 'Bearer ' + self.key},
                json={'model': self.model, 'messages': build_messages(question, rows)},
                timeout=self.deadline, follow_redirects=False), self.deadline)
            if response.status_code == 429:
                raw = response.headers.get('Retry-After', '')
                delay = int(raw) if raw.isascii() and raw.isdecimal() and len(raw) <= 6 else None
                raise ProviderError('AI_RATE_LIMIT', delay)
            response.raise_for_status()
            answer = response.json()['choices'][0]['message']['content']
            if not isinstance(answer, str) or not answer.strip():
                raise ValueError('empty response')
            return answer
        except (asyncio.TimeoutError, httpx.TimeoutException):
            raise ProviderError('AI_TIMEOUT') from None
        except (httpx.HTTPError, ValueError, KeyError, IndexError, TypeError):
            raise ProviderError('AI_UNAVAILABLE') from None
PY
```

asyncio.wait_for는 대기 제한을 적용하고 await는 다른 코루틴에 실행 기회를 준다. ProviderError는 내부 코드와 선택적 대기 초를 갖는다. follow_redirects=False는 설정한 목적지 이외 리디렉션을 따르지 않는다. 429는 원격 요청을 반복하지 않는다. 취소 예외를 일반 실패로 숨기지 않는다. 실제 제공자는 서버에서 승인된 HTTPS 목적지로만 구성해야 한다.

## 실습 8.3 — 정상·예외·동시 처리 시험

```bash
cat > test_async_provider.py <<'PY'
import asyncio
import unittest
import httpx
from async_provider import AsyncProvider, ProviderError

class AsyncTests(unittest.IsolatedAsyncioTestCase):
    def provider(self, handler, deadline=1):
        client=httpx.AsyncClient(transport=httpx.MockTransport(handler))
        self.addAsyncCleanup(client.aclose)
        return AsyncProvider(client,'https://example.invalid/chat','demo','fake-key',deadline)
    async def test_success(self):
        async def handler(req):
            return httpx.Response(200,json={'choices':[{'message':{'content':'reply'}}]})
        self.assertEqual(await self.provider(handler)('q',[]),'reply')
    async def test_deadline(self):
        async def handler(req): await asyncio.sleep(1)
        with self.assertRaisesRegex(ProviderError,'AI_TIMEOUT'):
            await self.provider(handler,.02)('q',[])
    async def test_transport_timeout(self):
        async def handler(req): raise httpx.ReadTimeout('secret',request=req)
        with self.assertRaisesRegex(ProviderError,'AI_TIMEOUT'):
            await self.provider(handler)('q',[])
    async def test_429_once(self):
        calls=[]
        async def handler(req):
            calls.append(1); return httpx.Response(429,headers={'Retry-After':'7'})
        with self.assertRaises(ProviderError) as cm: await self.provider(handler)('q',[])
        self.assertEqual((cm.exception.code,cm.exception.retry_after,len(calls)),('AI_RATE_LIMIT',7,1))
    async def test_429_invalid_header(self):
        async def handler(req): return httpx.Response(429,headers={'Retry-After':'invalid'})
        with self.assertRaises(ProviderError) as cm: await self.provider(handler)('q',[])
        self.assertIsNone(cm.exception.retry_after)
    async def test_503(self):
        async def handler(req): return httpx.Response(503,text='private detail')
        with self.assertRaisesRegex(ProviderError,'^AI_UNAVAILABLE$'): await self.provider(handler)('q',[])
    async def test_disconnection(self):
        async def handler(req): raise httpx.ConnectError('private detail',request=req)
        with self.assertRaisesRegex(ProviderError,'^AI_UNAVAILABLE$'): await self.provider(handler)('q',[])
    async def test_bad_json(self):
        async def handler(req): return httpx.Response(200,json={'choices':[]})
        with self.assertRaisesRegex(ProviderError,'AI_UNAVAILABLE'): await self.provider(handler)('q',[])
    async def test_cancel(self):
        started=asyncio.Event()
        async def handler(req): started.set(); await asyncio.sleep(10)
        task=asyncio.create_task(self.provider(handler,20)('q',[]))
        await asyncio.wait_for(started.wait(),1); task.cancel()
        with self.assertRaises(asyncio.CancelledError): await task
    async def test_concurrent(self):
        both=asyncio.Event(); active=0
        async def handler(req):
            nonlocal active
            active+=1
            if active==2: both.set()
            await asyncio.wait_for(both.wait(),.5)
            return httpx.Response(200,json={'choices':[{'message':{'content':'ok'}}]})
        p=self.provider(handler)
        self.assertEqual(await asyncio.gather(p('a',[]),p('b',[])),['ok','ok'])
PY
python -m unittest -v test_async_provider
sha256sum context_provider.py async_provider.py test_async_provider.py
```

| 시험 | 검증 |
|---|---|
| success | 응답 계약 |
| deadline / transport_timeout | 지연 및 전송 타임아웃 |
| 429_once / 429_invalid_header | 1회 호출, 대기 초 처리 |
| 503 / disconnection | 외부 실패 및 연결 오류 |
| bad_json | 잘못된 응답 |
| cancel | 로컬 취소 전파 |
| concurrent | 두 모의 요청 동시 진행 |

IsolatedAsyncioTestCase는 비동기 시험을 수행한다. MockTransport가 모든 요청을 처리하므로 실제 외부 네트워크 및 과금 호출이 없다. 시험의 secret/private detail 문자열은 가상 데이터다.

## 실습 8.4 — 통합 설계와 오류 응답 기록

실제 HTTP 라우트 연결 전 다음을 정리한다.

| 확인 항목 | 현재 상태 |
|---|---|
| AsyncProvider 오류→안전한 HTTP 응답 | 매핑 설계, 실제 라우트 미시험 |
| SQLite/인증의 블로킹 분리 | 미구현 |
| 사용자별 멱등 요청 키 | 설계 후보 |
| 화면 진행/취소/안전 재시도 | 후속 UI 장 |
| 제공자 실제 URL·모델·비용 | 미확정 |
| 실제 DB 저장 실패·복구 | 미검증 |

서버 시작/종료 시 AsyncClient를 관리하고, 외부 제공자의 실제 계약을 확인한다. 동기 DB 연결을 다른 스레드에 공유하지 않는다. 기존 제6장 로그인·사용자별 데이터 격리를 유지한다. 실제 외부 호출은 별도 승인 후 검증한다.

### 실제 독립 검증 기록

2026-12-12, 격리 컨테이너 Python 3.13.5, HTTPX 0.28.1. python -m unittest -v test_ttl_engine test_search_index test_async_provider: 본 모듈 10/10 PASS, 합산 31/31 PASS.
- context_provider.py SHA-256: 8e5a94fac1c11eb165523f033f8df6dab1802ee4dcc64f0accd31cfae0f1797a
- async_provider.py SHA-256: 6093d6d4de04da1fead42548ba330d67122ea2a39d523538f589a1d6429c2d51
- test_async_provider.py SHA-256: 5cd62e777ef99c98fdc5011539db16e5d5f17024da6d318b9709ca1a5007cba2

실제 외부 서비스 장애, 멱등성 구현, DB/라우트 통합, UI, 배포 및 사용자 숙달 NOT_VERIFIED. 실제 키나 내부 예외 상세를 출력하지 않는다.

## 사용자 수행 기록

- [ ] 모의 시험 10개 직접 실행
- [ ] E10~E13 및 E32~E34 설명·근거·재현
- [ ] 환경·날짜·커밋·출력 기록
- [ ] 실제 외부 연동과 사용자 숙달: NOT_VERIFIED

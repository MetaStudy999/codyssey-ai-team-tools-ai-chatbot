"""B7-1 T05 bounded integration probe; no live calls without --live and approval."""
import argparse
import asyncio
import json
import os
import secrets
import tempfile
import uuid
from pathlib import Path

import httpx

from chatbot.app import create_app
from chatbot.settings import Settings

ENDPOINT = "https://api.openai.com/v1/chat/completions"
MODEL = "gpt-6-luna"
MAX_CALLS = 2
MAX_OUTPUT = 256
MARKER = "B71-" + "BLUE-ORCHID"


class BoundedTransport(httpx.AsyncBaseTransport):
    def __init__(self, inner):
        self.inner = inner
        self.attempts = 0
        self.usage = []

    async def handle_async_request(self, request):
        if str(request.url) != ENDPOINT or request.method != "POST":
            raise ValueError("provider destination not approved")
        if self.attempts >= MAX_CALLS:
            raise ValueError("trial call ceiling reached")
        if len(request.content) > 8192:
            raise ValueError("trial input byte ceiling reached")
        payload = json.loads(request.content)
        if payload.get("model") != MODEL or set(payload) != {"model", "messages"}:
            raise ValueError("unexpected provider payload")
        payload.update(max_completion_tokens=MAX_OUTPUT, reasoning_effort="none",
                       service_tier="default")
        headers = {k: v for k, v in request.headers.items() if k.lower() != "content-length"}
        outgoing = httpx.Request("POST", ENDPOINT, headers=headers, json=payload,
                                 extensions=request.extensions)
        self.attempts += 1
        response = await self.inner.handle_async_request(outgoing)
        if response.status_code == 200:
            await response.aread()
            raw = response.json().get("usage")
            if not isinstance(raw, dict):
                raise ValueError("provider usage missing")
            self.usage.append({k: raw.get(k) for k in ("prompt_tokens", "completion_tokens", "total_tokens")})
        return response

    async def aclose(self):
        await self.inner.aclose()


def fixture(request):
    payload = json.loads(request.content)
    assert payload["max_completion_tokens"] == MAX_OUTPUT
    assert payload["reasoning_effort"] == "none"
    assert payload["service_tier"] == "default"
    if len(payload["messages"]) > 2:
        assert MARKER in payload["messages"][1]["content"]
    return httpx.Response(200, json={"choices": [{"message": {"content": MARKER}}],
                                   "usage": {"prompt_tokens": 40, "completion_tokens": 8, "total_tokens": 48}})


async def run(live):
    key = os.environ.get("OPENAI_API_KEY", "") if live else "offline-test-key"
    if live and (os.environ.get("B71_LIVE_APPROVED") != "YES" or not key):
        raise SystemExit("BLOCKED: approved live trial and OPENAI_API_KEY required")
    inner = httpx.AsyncHTTPTransport(retries=0, trust_env=False) if live else httpx.MockTransport(fixture)
    gate = BoundedTransport(inner)
    with tempfile.TemporaryDirectory(prefix="b71-probe-") as tmp:
        settings = Settings(db_path=Path(tmp) / "trial.sqlite3", mode="live", endpoint=ENDPOINT,
                            model=MODEL, key=key, deadline=30)
        app = create_app(settings, transport=gate)
        async with app.router.lifespan_context(app):
            async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://trial.invalid") as client:
                creds = {"name": "isolated_trial", "password": secrets.token_urlsafe(24)}
                assert (await client.post("/api/auth/register", json=creds)).status_code == 201
                login = await client.post("/api/auth/login", json=creds)
                login.raise_for_status()
                headers = {"Authorization": "Bearer " + login.json()["access_token"]}
                for question in (f"Remember {MARKER}. Reply only with that exact text.",
                                 "What was the exact text I asked you to remember? Reply only with it."):
                    result = await client.post("/api/chat", headers=headers,
                                               json={"question": question, "submission_id": str(uuid.uuid4())})
                    result.raise_for_status()
                    result_data = result.json()
                    assert MARKER in result_data["answer"], "context response did not contain marker"
                    print("PASS response request_id=" + result_data["request_id"])
                history = await client.get("/api/me/chats", headers=headers)
                history.raise_for_status()
                assert len(history.json()) == 2
                assert gate.attempts == MAX_CALLS and len(gate.usage) == MAX_CALLS
                # A third call must fail before transport, without a provider attempt.
                denied = await client.post("/api/chat", headers=headers, json={"question": "Third call must be denied"})
                assert denied.status_code == 502 and gate.attempts == MAX_CALLS
                assert len((await client.get("/api/me/chats", headers=headers)).json()) == 2
                print("PASS history=2; third call blocked; attempts=2")
                print(json.dumps({"mode": "live" if live else "offline-fixture", "usage": gate.usage}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="Explicitly opt into two bounded paid provider calls")
    args = parser.parse_args()
    asyncio.run(run(args.live))

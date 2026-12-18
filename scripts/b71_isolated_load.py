"""Bounded, repeatable application/SQLite load check; never uses a public URL.

Run from repository root: python -m scripts.b71_isolated_load
Synthetic identities and mock responses exist only in a temporary database.
"""
import asyncio
from collections import Counter
import hashlib
import json
import logging
import math
from pathlib import Path
import secrets
import sqlite3
from tempfile import TemporaryDirectory
import time
import uuid

import fastapi
import httpx

from chatbot.app import create_app, LOG
from chatbot.settings import Settings
from chatbot.store import connect

LEVELS = (1, 10, 25, 50)
MESSAGES_PER_USER = 3


async def measure(concurrency: int) -> dict:
    with TemporaryDirectory(prefix="b71-load-") as temp:
        path = Path(temp) / "synthetic.sqlite3"
        app = create_app(Settings(db_path=path, mode="mock"))
        async with app.router.lifespan_context(app):
            credentials = []
            # Seed isolated users and session hashes to measure chat, not PBKDF2 login.
            with connect(path) as db:
                for number in range(concurrency):
                    user_id = db.execute(
                        "INSERT INTO users(name) VALUES (?)", (f"fixture-{number}",)
                    ).lastrowid
                    token = secrets.token_urlsafe(32)
                    db.execute("INSERT INTO sessions VALUES (?,?,?)", (
                        hashlib.sha256(token.encode()).hexdigest(), user_id, time.time() + 900
                    ))
                    credentials.append((user_id, token))
            async with httpx.AsyncClient(
                transport=httpx.ASGITransport(app=app), base_url="http://testserver"
            ) as client:
                latencies = []
                statuses = Counter()

                async def request(method, url, token, **kwargs):
                    start = time.perf_counter()
                    response = await client.request(method, url, headers={
                        "Authorization": f"Bearer {token}"
                    }, **kwargs)
                    latencies.append((time.perf_counter() - start) * 1000)
                    statuses[f"{method} {url} {response.status_code}"] += 1
                    return response

                async def user_journey(user_id, token):
                    expected = []
                    for number in range(MESSAGES_PER_USER):
                        question = f"synthetic {user_id}-{number}"
                        submission = str(uuid.uuid4())
                        response = await request("POST", "/api/chat", token, json={
                            "question": question, "submission_id": submission,
                        })
                        assert response.status_code == 200, f"chat status={response.status_code}"
                        saved = response.json()["chat_id"]
                        expected.append((saved, question))
                        replay = await request("POST", "/api/chat", token, json={
                            "question": question, "submission_id": submission,
                        })
                        assert replay.status_code == 200 and replay.json()["chat_id"] == saved
                    history = await request("GET", "/api/me/chats", token)
                    assert history.status_code == 200
                    assert [(row["id"], row["question"]) for row in history.json()] == expected

                start = time.perf_counter()
                results = await asyncio.gather(*(user_journey(*pair) for pair in credentials), return_exceptions=True)
                elapsed = time.perf_counter() - start
                failures = [str(result) for result in results if isinstance(result, BaseException)]
            with connect(path) as db:
                count = db.execute("SELECT count(*) FROM chats").fetchone()[0]
                submissions = db.execute("SELECT count(*) FROM chat_submissions").fetchone()[0]
                integrity = db.execute("PRAGMA integrity_check").fetchone() == ("ok",)
                foreign_keys = not db.execute("PRAGMA foreign_key_check").fetchall()
                live_calls = db.execute("SELECT count(*) FROM live_call_reservations").fetchone()[0]
        ordered = sorted(latencies)
        expected_count = concurrency * MESSAGES_PER_USER
        passed = (not failures and count == submissions == expected_count
                  and integrity and foreign_keys and live_calls == 0
                  and len(ordered) == concurrency * (MESSAGES_PER_USER * 2 + 1))
        return {
            "concurrent_users": concurrency, "requests": len(ordered),
            "elapsed_s": round(elapsed, 3),
            "requests_per_s": round(len(ordered) / elapsed, 2),
            "p50_ms": round(ordered[math.ceil(len(ordered) * .50)-1], 2) if ordered else None,
            "p95_ms": round(ordered[math.ceil(len(ordered) * .95)-1], 2) if ordered else None,
            "max_ms": round(max(ordered), 2) if ordered else None,
            "http_statuses": dict(statuses), "chats": count, "submissions": submissions,
            "integrity": integrity, "foreign_keys": foreign_keys, "external_ai_calls": live_calls,
            "failures": failures, "passed": passed,
        }


async def main():
    LOG.setLevel(logging.WARNING)
    report = {"mode": "isolated ASGI + temporary SQLite + mock AI",
              "fastapi": fastapi.__version__, "sqlite": sqlite3.sqlite_version,
              "levels": [await measure(level) for level in LEVELS]}
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return all(level["passed"] for level in report["levels"])


if __name__ == "__main__":
    raise SystemExit(0 if asyncio.run(main()) else 1)

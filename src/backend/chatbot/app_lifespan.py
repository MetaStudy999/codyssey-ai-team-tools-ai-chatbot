"""앱 시작·종료 시 DB 준비와 AI 클라이언트 연결을 관리한다."""

import json
from contextlib import asynccontextmanager

import httpx
from fastapi.concurrency import run_in_threadpool

from .http_support import LOG
from .membership import initialize_members
from .provider import AsyncProvider, mock_response
from .release_backup import prepare_release_database
from .store import initialize


def build_lifespan(settings, path, transport):
    """실행 모드에 맞는 독립적인 앱 생명주기 함수를 반환한다."""
    if settings.mode == "mock":
        if transport is not None and not isinstance(
            transport, httpx.MockTransport
        ):
            raise ValueError("Mock mode requires a mock transport")
        transport = (
            transport
            if transport is not None
            else httpx.MockTransport(mock_response)
        )

    @asynccontextmanager
    async def lifespan(app):
        # The approved release snapshots the existing persistent DB before any
        # initialization.
        """DB 준비와 AI 클라이언트의 생명주기를 관리한다."""
        backup = await run_in_threadpool(prepare_release_database, path)
        if backup is not None:
            LOG.warning("B71_KP_BACKUP %s", json.dumps(backup, sort_keys=True))
        await run_in_threadpool(initialize, path)
        app.state.membership_enabled, seeded_demo = await run_in_threadpool(
            initialize_members,
            path,
            settings.membership_enabled,
            settings.demo_mode,
        )
        if app.state.membership_enabled and not settings.admin_managed:
            raise ValueError('Membership requires CHAT_ADMIN_MANAGED=YES')
        app.state.demo_mode = settings.demo_mode or seeded_demo
        async with httpx.AsyncClient(
            transport=transport, trust_env=False
        ) as client:
            if settings.mode == "mock":
                endpoint, model, key = (
                    "https://chat.example.invalid/chat",
                    "mock",
                    "offline-fixture",
                )
            else:
                endpoint, model, key = (
                    settings.endpoint,
                    settings.model,
                    settings.key,
                )
            app.state.provider = AsyncProvider(
                client,
                endpoint,
                model,
                key,
                settings.deadline,
                guarded=bool(settings.live_max_calls),
            )
            yield

    return lifespan

from datetime import UTC, datetime
from unittest.mock import patch

import pytest
from app.settings.config import settings
from httpx import AsyncClient
from starlette import status


@pytest.mark.asyncio
class TestRouterStatus:
    url = "status"

    async def test_ok(self, client: AsyncClient) -> None:
        start_date = datetime.now(UTC)
        with patch.object(settings, "START_API_DATE", start_date):
            resp = await client.get(self.url)
        assert resp.status_code == status.HTTP_200_OK
        assert resp.json() == {
            "version": settings.VERSION,
            "startDate": start_date.strftime("%Y-%m-%dT%H:%M:%S.%fZ"),
        }

    async def test_ko_rate_limit(self, client: AsyncClient) -> None:
        for _ in range(10):
            resp = await client.get(self.url)
        assert resp.status_code == status.HTTP_429_TOO_MANY_REQUESTS

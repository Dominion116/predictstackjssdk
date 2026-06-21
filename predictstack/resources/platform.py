"""Platform resource — sync and async variants."""
from __future__ import annotations

from .._http import AsyncTransport, SyncTransport
from ..models import LeaderboardEntry, PlatformConfig, PlatformStats


class PlatformResource:
    """Sync platform-level operations."""

    def __init__(self, http: SyncTransport) -> None:
        self._http = http

    def get_config(self) -> PlatformConfig:
        """Return the backend's network and contract configuration."""
        data = self._http.get("/api/config")
        return PlatformConfig.model_validate(data)

    def get_stats(self) -> PlatformStats:
        """Return aggregate platform statistics (total markets, volume, users)."""
        data = self._http.get("/api/platform/stats")
        return PlatformStats.model_validate(data)

    def get_leaderboard(self, limit: int = 50) -> list[LeaderboardEntry]:
        """Return the top users by profit.

        Args:
            limit: Number of entries to return (default 50).
        """
        data = self._http.get("/api/leaderboard", params={"limit": limit})
        return [LeaderboardEntry.model_validate(e) for e in data.get("leaderboard", [])]


class AsyncPlatformResource:
    """Async platform-level operations. All methods are coroutines."""

    def __init__(self, http: AsyncTransport) -> None:
        self._http = http

    async def get_config(self) -> PlatformConfig:
        data = await self._http.get("/api/config")
        return PlatformConfig.model_validate(data)

    async def get_stats(self) -> PlatformStats:
        data = await self._http.get("/api/platform/stats")
        return PlatformStats.model_validate(data)

    async def get_leaderboard(self, limit: int = 50) -> list[LeaderboardEntry]:
        data = await self._http.get("/api/leaderboard", params={"limit": limit})
        return [LeaderboardEntry.model_validate(e) for e in data.get("leaderboard", [])]

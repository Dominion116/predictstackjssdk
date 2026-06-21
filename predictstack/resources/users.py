"""Users resource — sync and async variants."""
from __future__ import annotations

from .._http import AsyncTransport, SyncTransport
from ..models import Position, UserDashboard


class UsersResource:
    """Sync user operations."""

    def __init__(self, http: SyncTransport) -> None:
        self._http = http

    def get_dashboard(self, address: str) -> UserDashboard:
        """Return the full user dashboard: summary stats and all positions.

        Args:
            address: The user's Stacks address (e.g. ``"SP1ABC..."``).
        """
        data = self._http.get(f"/api/users/{address}/dashboard")
        return UserDashboard.model_validate(data)

    def get_position(self, address: str, market_id: int) -> Position:
        """Return a user's position in a specific market.

        Args:
            address: The user's Stacks address.
            market_id: The ``contractMarketId`` of the market.
        """
        data = self._http.get(f"/api/users/{address}/positions/{market_id}")
        return Position.model_validate(data["position"])

    def get_markets(self, address: str) -> list[int]:
        """Return the list of ``contractMarketId`` values the user has bet on.

        Args:
            address: The user's Stacks address.
        """
        data = self._http.get(f"/api/users/{address}/markets")
        return data.get("marketIds", [])


class AsyncUsersResource:
    """Async user operations. All methods are coroutines."""

    def __init__(self, http: AsyncTransport) -> None:
        self._http = http

    async def get_dashboard(self, address: str) -> UserDashboard:
        data = await self._http.get(f"/api/users/{address}/dashboard")
        return UserDashboard.model_validate(data)

    async def get_position(self, address: str, market_id: int) -> Position:
        data = await self._http.get(f"/api/users/{address}/positions/{market_id}")
        return Position.model_validate(data["position"])

    async def get_markets(self, address: str) -> list[int]:
        data = await self._http.get(f"/api/users/{address}/markets")
        return data.get("marketIds", [])

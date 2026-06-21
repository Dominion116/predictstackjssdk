"""Markets resource — sync and async variants."""
from __future__ import annotations

from typing import Optional

from .._http import AsyncTransport, SyncTransport
from ..models import Market, Odds, Quotes


class MarketsResource:
    """Sync market operations."""

    def __init__(self, http: SyncTransport) -> None:
        self._http = http

    def list(
        self,
        *,
        limit: int = 50,
        status: Optional[str] = None,
        creator: Optional[str] = None,
        date_from: Optional[str] = None,
        date_to: Optional[str] = None,
        sort: Optional[str] = None,
    ) -> list[Market]:
        """Return a list of markets, optionally filtered.

        Args:
            limit: Maximum number of results (default 50).
            status: Filter by status — ``"active"``, ``"resolved"``, or
                ``"cancelled"``.
            creator: Filter by Stacks creator address.
            date_from: ISO8601 lower bound for ``resolveTimeIso``.
            date_to: ISO8601 upper bound for ``resolveTimeIso``.
            sort: Sort order — ``"newest"``, ``"volume"``, or ``"ending"``.
        """
        data = self._http.get(
            "/api/markets",
            params={
                "limit": limit,
                "status": status,
                "creator": creator,
                "dateFrom": date_from,
                "dateTo": date_to,
                "sort": sort,
            },
        )
        return [Market.model_validate(m) for m in data.get("markets", [])]

    def get(self, market_id: int) -> Market:
        """Fetch a market by its on-chain numeric contract market ID.

        Args:
            market_id: The ``contractMarketId`` integer (e.g. ``1``).
        """
        data = self._http.get(f"/api/markets/contract/{market_id}")
        return Market.model_validate(data["market"])

    def get_by_id(self, uuid: str) -> Market:
        """Fetch a market by its backend string ID (the ``marketRef``).

        Args:
            uuid: The backend ``marketRef`` string identifier.
        """
        data = self._http.get(f"/api/markets/{uuid}")
        return Market.model_validate(data["market"])

    def get_by_ref(self, slug: str) -> Market:
        """Fetch a market by its human-readable reference slug.

        Args:
            slug: The ``marketRef`` slug (e.g. ``"will-btc-hit-100k-2025"``).
        """
        data = self._http.get(f"/api/markets/ref/{slug}")
        return Market.model_validate(data["market"])

    def get_odds(self, market_id: str | int) -> Odds:
        """Return the current YES/NO odds for a market."""
        data = self._http.get(f"/api/markets/{market_id}/odds")
        return Odds.model_validate(data)

    def get_quotes(self, market_id: str | int) -> Quotes:
        """Return slippage-preview quote for a market."""
        data = self._http.get(f"/api/markets/{market_id}/quotes")
        return Quotes.model_validate(data)

    def get_next_id(self) -> int:
        """Return the next available on-chain ``contractMarketId``."""
        data = self._http.get("/api/markets/next-id")
        return int(data["contractMarketId"])


class AsyncMarketsResource:
    """Async market operations. All methods are coroutines."""

    def __init__(self, http: AsyncTransport) -> None:
        self._http = http

    async def list(
        self,
        *,
        limit: int = 50,
        status: Optional[str] = None,
        creator: Optional[str] = None,
        date_from: Optional[str] = None,
        date_to: Optional[str] = None,
        sort: Optional[str] = None,
    ) -> list[Market]:
        data = await self._http.get(
            "/api/markets",
            params={
                "limit": limit,
                "status": status,
                "creator": creator,
                "dateFrom": date_from,
                "dateTo": date_to,
                "sort": sort,
            },
        )
        return [Market.model_validate(m) for m in data.get("markets", [])]

    async def get(self, market_id: int) -> Market:
        data = await self._http.get(f"/api/markets/contract/{market_id}")
        return Market.model_validate(data["market"])

    async def get_by_id(self, uuid: str) -> Market:
        data = await self._http.get(f"/api/markets/{uuid}")
        return Market.model_validate(data["market"])

    async def get_by_ref(self, slug: str) -> Market:
        data = await self._http.get(f"/api/markets/ref/{slug}")
        return Market.model_validate(data["market"])

    async def get_odds(self, market_id: str | int) -> Odds:
        data = await self._http.get(f"/api/markets/{market_id}/odds")
        return Odds.model_validate(data)

    async def get_quotes(self, market_id: str | int) -> Quotes:
        data = await self._http.get(f"/api/markets/{market_id}/quotes")
        return Quotes.model_validate(data)

    async def get_next_id(self) -> int:
        data = await self._http.get("/api/markets/next-id")
        return int(data["contractMarketId"])

"""Bets resource — sync and async variants."""
from __future__ import annotations

from typing import Any

from .._http import AsyncTransport, SyncTransport
from ..models import (
    BetConfirmPayload,
    BetConfirmResponse,
    BetIntentPayload,
    BetIntentResponse,
)


class BetsResource:
    """Sync bet operations."""

    def __init__(self, http: SyncTransport) -> None:
        self._http = http

    def create_intent(self, payload: BetIntentPayload | dict[str, Any]) -> BetIntentResponse:
        """Create a bet intent and retrieve the Stacks contract-call parameters.

        The returned ``contractCall`` must be signed and broadcast by the
        user's wallet. After signing, call :meth:`confirm` with the ``txId``.

        Args:
            payload: A :class:`~predictstack.models.BetIntentPayload` or a
                plain dict with keys ``userAddress``, ``contractMarketId``,
                ``amountMicro``, and ``outcome``.
        """
        body = payload.to_api_dict() if isinstance(payload, BetIntentPayload) else payload
        data = self._http.post("/api/bets/intents", json=body)
        return BetIntentResponse.model_validate(data)

    def confirm(self, payload: BetConfirmPayload | dict[str, Any]) -> BetConfirmResponse:
        """Confirm a bet intent after the transaction is broadcast.

        Args:
            payload: A :class:`~predictstack.models.BetConfirmPayload` or a
                plain dict with keys ``betId`` and ``txId``.
        """
        body = payload.to_api_dict() if isinstance(payload, BetConfirmPayload) else payload
        data = self._http.post("/api/bets/confirm", json=body)
        return BetConfirmResponse.model_validate(data)


class AsyncBetsResource:
    """Async bet operations. All methods are coroutines."""

    def __init__(self, http: AsyncTransport) -> None:
        self._http = http

    async def create_intent(
        self, payload: BetIntentPayload | dict[str, Any]
    ) -> BetIntentResponse:
        body = payload.to_api_dict() if isinstance(payload, BetIntentPayload) else payload
        data = await self._http.post("/api/bets/intents", json=body)
        return BetIntentResponse.model_validate(data)

    async def confirm(
        self, payload: BetConfirmPayload | dict[str, Any]
    ) -> BetConfirmResponse:
        body = payload.to_api_dict() if isinstance(payload, BetConfirmPayload) else payload
        data = await self._http.post("/api/bets/confirm", json=body)
        return BetConfirmResponse.model_validate(data)

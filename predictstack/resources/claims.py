"""Claims resource — sync and async variants."""
from __future__ import annotations

from typing import Any

from .._http import AsyncTransport, SyncTransport
from ..models import ClaimConfirmPayload, ClaimConfirmResponse


class ClaimsResource:
    """Sync claim operations."""

    def __init__(self, http: SyncTransport) -> None:
        self._http = http

    def confirm(
        self, payload: ClaimConfirmPayload | dict[str, Any]
    ) -> ClaimConfirmResponse:
        """Confirm a winnings or refund claim.

        Call this after the user has broadcast the on-chain claim transaction.

        Args:
            payload: A :class:`~predictstack.models.ClaimConfirmPayload` or a
                plain dict with keys ``userAddress``, ``contractMarketId``,
                ``type`` (``"winnings"`` or ``"refund"``), and ``txId``.
        """
        body = payload.to_api_dict() if isinstance(payload, ClaimConfirmPayload) else payload
        data = self._http.post("/api/claims/confirm", json=body)
        return ClaimConfirmResponse.model_validate(data)


class AsyncClaimsResource:
    """Async claim operations. All methods are coroutines."""

    def __init__(self, http: AsyncTransport) -> None:
        self._http = http

    async def confirm(
        self, payload: ClaimConfirmPayload | dict[str, Any]
    ) -> ClaimConfirmResponse:
        body = payload.to_api_dict() if isinstance(payload, ClaimConfirmPayload) else payload
        data = await self._http.post("/api/claims/confirm", json=body)
        return ClaimConfirmResponse.model_validate(data)

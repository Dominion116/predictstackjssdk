from __future__ import annotations

from typing import Any


class PredictStackError(Exception):
    """Raised for all HTTP errors returned by the PredictStack API."""

    def __init__(self, status: int, message: str, body: dict[str, Any] | None = None) -> None:
        super().__init__(message)
        self.status = status
        self.message = message
        self.body: dict[str, Any] = body or {}

    def __repr__(self) -> str:
        return f"PredictStackError(status={self.status!r}, message={self.message!r})"

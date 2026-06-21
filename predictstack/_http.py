"""Sync and async HTTP transports with retry + exponential backoff."""
from __future__ import annotations

import logging
import time
from typing import Any

import httpx

from .exceptions import PredictStackError

logger = logging.getLogger("predictstack")

_RETRYABLE_STATUS = {500, 502, 503, 504}
_DEFAULT_BACKOFF_BASE = 0.5  # seconds


def _should_retry(exc: BaseException | None, status: int | None) -> bool:
    if exc is not None and isinstance(exc, (httpx.NetworkError, httpx.TimeoutException)):
        return True
    return status is not None and status in _RETRYABLE_STATUS


def _backoff(attempt: int) -> float:
    """Exponential backoff: 0.5s, 1s, 2s, ..."""
    return _DEFAULT_BACKOFF_BASE * (2 ** attempt)


def _raise_for_response(response: httpx.Response) -> None:
    if response.is_success:
        return
    body: dict[str, Any] = {}
    try:
        body = response.json()
    except Exception:
        pass
    message = body.get("error") or f"HTTP {response.status_code}"
    raise PredictStackError(status=response.status_code, message=message, body=body)


class SyncTransport:
    def __init__(
        self,
        base_url: str,
        timeout: float,
        max_retries: int,
        debug: bool,
    ) -> None:
        self._base_url = base_url.rstrip("/")
        self._max_retries = max_retries
        self._debug = debug
        self._client = httpx.Client(
            base_url=self._base_url,
            timeout=timeout,
            headers={"Content-Type": "application/json", "Accept": "application/json"},
        )

    def close(self) -> None:
        self._client.close()

    def __enter__(self) -> SyncTransport:
        return self

    def __exit__(self, *_: Any) -> None:
        self.close()

    def request(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        json: Any = None,
    ) -> Any:
        clean_params = {k: str(v) for k, v in (params or {}).items() if v is not None}
        if self._debug:
            logger.debug("%s %s params=%r json=%r", method, path, clean_params, json)

        last_exc: BaseException | None = None
        for attempt in range(self._max_retries + 1):
            try:
                response = self._client.request(
                    method,
                    path,
                    params=clean_params or None,
                    json=json,
                )
                if self._debug:
                    logger.debug("← %d %s", response.status_code, path)

                if _should_retry(None, response.status_code) and attempt < self._max_retries:
                    time.sleep(_backoff(attempt))
                    continue

                _raise_for_response(response)
                return response.json()

            except PredictStackError:
                raise
            except (httpx.NetworkError, httpx.TimeoutException) as exc:
                last_exc = exc
                if attempt < self._max_retries:
                    time.sleep(_backoff(attempt))
                    continue
                raise PredictStackError(
                    status=0,
                    message=f"Network error: {exc}",
                ) from exc

        raise PredictStackError(status=0, message="Max retries exceeded") from last_exc

    def get(self, path: str, *, params: dict[str, Any] | None = None) -> Any:
        return self.request("GET", path, params=params)

    def post(self, path: str, *, json: Any = None) -> Any:
        return self.request("POST", path, json=json)


# ---------------------------------------------------------------------------
# Async transport
# ---------------------------------------------------------------------------

class AsyncTransport:
    def __init__(
        self,
        base_url: str,
        timeout: float,
        max_retries: int,
        debug: bool,
    ) -> None:
        self._base_url = base_url.rstrip("/")
        self._max_retries = max_retries
        self._debug = debug
        self._client = httpx.AsyncClient(
            base_url=self._base_url,
            timeout=timeout,
            headers={"Content-Type": "application/json", "Accept": "application/json"},
        )

    async def aclose(self) -> None:
        await self._client.aclose()

    async def __aenter__(self) -> AsyncTransport:
        return self

    async def __aexit__(self, *_: Any) -> None:
        await self.aclose()

    async def request(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        json: Any = None,
    ) -> Any:
        import asyncio

        clean_params = {k: str(v) for k, v in (params or {}).items() if v is not None}
        if self._debug:
            logger.debug("%s %s params=%r json=%r", method, path, clean_params, json)

        last_exc: BaseException | None = None
        for attempt in range(self._max_retries + 1):
            try:
                response = await self._client.request(
                    method,
                    path,
                    params=clean_params or None,
                    json=json,
                )
                if self._debug:
                    logger.debug("← %d %s", response.status_code, path)

                if _should_retry(None, response.status_code) and attempt < self._max_retries:
                    await asyncio.sleep(_backoff(attempt))
                    continue

                _raise_for_response(response)
                return response.json()

            except PredictStackError:
                raise
            except (httpx.NetworkError, httpx.TimeoutException) as exc:
                last_exc = exc
                if attempt < self._max_retries:
                    await asyncio.sleep(_backoff(attempt))
                    continue
                raise PredictStackError(
                    status=0,
                    message=f"Network error: {exc}",
                ) from exc

        raise PredictStackError(status=0, message="Max retries exceeded") from last_exc

    async def get(self, path: str, *, params: dict[str, Any] | None = None) -> Any:
        return await self.request("GET", path, params=params)

    async def post(self, path: str, *, json: Any = None) -> Any:
        return await self.request("POST", path, json=json)

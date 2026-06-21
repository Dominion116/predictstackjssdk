"""PredictStackClient (sync) and AsyncPredictStackClient (async)."""
from __future__ import annotations

from typing import Any

from ._http import AsyncTransport, SyncTransport
from .resources.bets import AsyncBetsResource, BetsResource
from .resources.claims import AsyncClaimsResource, ClaimsResource
from .resources.markets import AsyncMarketsResource, MarketsResource
from .resources.platform import AsyncPlatformResource, PlatformResource
from .resources.users import AsyncUsersResource, UsersResource

_DEFAULT_BASE_URL = "https://predictstack.onrender.com"
_DEFAULT_TIMEOUT = 30.0
_DEFAULT_MAX_RETRIES = 3


class PredictStackClient:
    """Synchronous client for the PredictStack API.

    Usage::

        client = PredictStackClient()

        markets = client.markets.list(status="active", limit=10)
        for m in markets:
            print(m.question, m.yes_pool_micro, m.no_pool_micro)

    Use as a context manager to close the connection pool automatically::

        with PredictStackClient() as client:
            config = client.platform.get_config()

    Args:
        base_url: Root URL of the PredictStack backend
            (default ``"https://predictstack.onrender.com"``).
        timeout: Per-request timeout in seconds (default 30).
        max_retries: Number of retries on 5xx or network errors (default 3).
        debug: If ``True``, log every request and response at ``DEBUG``
            level under the ``"predictstack"`` logger.
    """

    def __init__(
        self,
        base_url: str = _DEFAULT_BASE_URL,
        *,
        timeout: float = _DEFAULT_TIMEOUT,
        max_retries: int = _DEFAULT_MAX_RETRIES,
        debug: bool = False,
    ) -> None:
        self._http = SyncTransport(
            base_url=base_url,
            timeout=timeout,
            max_retries=max_retries,
            debug=debug,
        )
        self.markets = MarketsResource(self._http)
        self.bets = BetsResource(self._http)
        self.claims = ClaimsResource(self._http)
        self.users = UsersResource(self._http)
        self.platform = PlatformResource(self._http)

    def __enter__(self) -> PredictStackClient:
        return self

    def __exit__(self, *_: Any) -> None:
        self.close()

    def close(self) -> None:
        """Close the underlying HTTP connection pool."""
        self._http.close()


class AsyncPredictStackClient:
    """Asynchronous client for the PredictStack API.

    Usage::

        import asyncio
        from predictstack import AsyncPredictStackClient

        async def main():
            async with AsyncPredictStackClient() as client:
                markets = await client.markets.list(status="active")
                for m in markets:
                    print(m.question)

        asyncio.run(main())

    Args:
        base_url: Root URL of the PredictStack backend
            (default ``"https://predictstack.onrender.com"``).
        timeout: Per-request timeout in seconds (default 30).
        max_retries: Number of retries on 5xx or network errors (default 3).
        debug: If ``True``, log every request and response at ``DEBUG``
            level under the ``"predictstack"`` logger.
    """

    def __init__(
        self,
        base_url: str = _DEFAULT_BASE_URL,
        *,
        timeout: float = _DEFAULT_TIMEOUT,
        max_retries: int = _DEFAULT_MAX_RETRIES,
        debug: bool = False,
    ) -> None:
        self._http = AsyncTransport(
            base_url=base_url,
            timeout=timeout,
            max_retries=max_retries,
            debug=debug,
        )
        self.markets = AsyncMarketsResource(self._http)
        self.bets = AsyncBetsResource(self._http)
        self.claims = AsyncClaimsResource(self._http)
        self.users = AsyncUsersResource(self._http)
        self.platform = AsyncPlatformResource(self._http)

    async def __aenter__(self) -> AsyncPredictStackClient:
        return self

    async def __aexit__(self, *_: Any) -> None:
        await self.aclose()

    async def aclose(self) -> None:
        """Close the underlying async HTTP connection pool."""
        await self._http.aclose()

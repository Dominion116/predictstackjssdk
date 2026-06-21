"""Unit tests — market endpoints (sync).

Uses respx to mock httpx at the transport level — no live network calls.
Run with: pytest tests/ -v
"""
from __future__ import annotations

import pytest
import respx
from httpx import Response

from predictstack import PredictStackClient, PredictStackError

BASE = "https://predictstack.onrender.com"

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

MARKET_PAYLOAD = {
    "id": "will-btc-hit-100k",
    "marketRef": "will-btc-hit-100k",
    "question": "Will BTC hit $100k?",
    "description": "Resolves YES if Bitcoin reaches $100k.",
    "category": "crypto",
    "imageUrl": None,
    "resolveTimeIso": "2025-12-31T00:00:00Z",
    "resolveBlock": 150000,
    "createdAt": "2025-01-01T00:00:00Z",
    "updatedAt": "2025-01-01T00:00:00Z",
    "createdBy": "SP1ABC",
    "contractMarketId": 1,
    "contractTxId": "0xdeadbeef",
    "resolutionTxId": None,
    "status": "active",
    "winningOutcome": None,
    "yesPoolMicro": 500000,
    "noPoolMicro": 300000,
    "totalBets": 12,
}

POSITION_PAYLOAD = {
    "userAddress": "SP1ABC",
    "marketId": "will-btc-hit-100k",
    "contractMarketId": 1,
    "yesAmountMicro": 200000,
    "noAmountMicro": 0,
    "totalWageredMicro": 200000,
    "claimableAmountMicro": 0,
    "claimed": False,
    "lastBetAt": "2025-01-05T10:00:00Z",
}

BET_INTENT_RESPONSE = {
    "betId": "abc-123",
    "contractCall": {
        "contractAddress": "SP1CONTRACT",
        "contractName": "predictstacksv2",
        "functionName": "place-bet-with-slippage",
        "args": {
            "marketId": 1,
            "outcome": True,
            "amountMicro": 100000,
            "maxAcceptedPriceBps": 6500,
        },
        "postConditionAmountMicro": 110000,
    },
}

# ---------------------------------------------------------------------------
# Market tests
# ---------------------------------------------------------------------------

@respx.mock
def test_markets_list():
    respx.get(f"{BASE}/api/markets").mock(
        return_value=Response(200, json={"markets": [MARKET_PAYLOAD]})
    )
    with PredictStackClient(base_url=BASE) as client:
        markets = client.markets.list()
    assert len(markets) == 1
    m = markets[0]
    assert m.question == "Will BTC hit $100k?"
    assert m.yes_pool_micro == 500000
    assert m.total_pool_micro == 800000


@respx.mock
def test_markets_list_with_filters():
    respx.get(f"{BASE}/api/markets").mock(
        return_value=Response(200, json={"markets": [MARKET_PAYLOAD]})
    )
    with PredictStackClient(base_url=BASE) as client:
        markets = client.markets.list(status="active", limit=5, sort="volume")
    assert len(markets) == 1


@respx.mock
def test_markets_get_by_contract_id():
    respx.get(f"{BASE}/api/markets/contract/1").mock(
        return_value=Response(200, json={"market": MARKET_PAYLOAD})
    )
    with PredictStackClient(base_url=BASE) as client:
        m = client.markets.get(1)
    assert m.contract_market_id == 1
    assert m.market_ref == "will-btc-hit-100k"


@respx.mock
def test_markets_get_by_id():
    respx.get(f"{BASE}/api/markets/will-btc-hit-100k").mock(
        return_value=Response(200, json={"market": MARKET_PAYLOAD})
    )
    with PredictStackClient(base_url=BASE) as client:
        m = client.markets.get_by_id("will-btc-hit-100k")
    assert m.status == "active"


@respx.mock
def test_markets_get_by_ref():
    respx.get(f"{BASE}/api/markets/ref/will-btc-hit-100k").mock(
        return_value=Response(200, json={"market": MARKET_PAYLOAD})
    )
    with PredictStackClient(base_url=BASE) as client:
        m = client.markets.get_by_ref("will-btc-hit-100k")
    assert m.question == "Will BTC hit $100k?"


@respx.mock
def test_markets_get_odds():
    respx.get(f"{BASE}/api/markets/1/odds").mock(
        return_value=Response(200, json={"yes": 0.625, "no": 0.375})
    )
    with PredictStackClient(base_url=BASE) as client:
        odds = client.markets.get_odds(1)
    assert odds.yes == pytest.approx(0.625)
    assert odds.no == pytest.approx(0.375)


@respx.mock
def test_markets_get_quotes():
    respx.get(f"{BASE}/api/markets/1/quotes").mock(
        return_value=Response(200, json={"slippagePreview": 0.0})
    )
    with PredictStackClient(base_url=BASE) as client:
        q = client.markets.get_quotes(1)
    assert q.slippage_preview == 0.0


@respx.mock
def test_markets_get_next_id():
    respx.get(f"{BASE}/api/markets/next-id").mock(
        return_value=Response(200, json={"contractMarketId": 5})
    )
    with PredictStackClient(base_url=BASE) as client:
        next_id = client.markets.get_next_id()
    assert next_id == 5

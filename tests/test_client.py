"""Unit tests for PredictStackClient and AsyncPredictStackClient.

Uses respx to mock httpx at the transport level — no live network calls.
Run with: pytest tests/ -v
"""
from __future__ import annotations

import pytest
import respx
from httpx import Response

from predictstack import (
    AsyncPredictStackClient,
    BetConfirmPayload,
    BetIntentPayload,
    ClaimConfirmPayload,
    PredictStackClient,
    PredictStackError,
)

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


# ---------------------------------------------------------------------------
# Bet tests
# ---------------------------------------------------------------------------

@respx.mock
def test_bets_create_intent_with_model():
    respx.post(f"{BASE}/api/bets/intents").mock(
        return_value=Response(201, json=BET_INTENT_RESPONSE)
    )
    payload = BetIntentPayload(
        userAddress="SP1ABC",
        contractMarketId=1,
        amountMicro=100000,
        outcome=True,
    )
    with PredictStackClient(base_url=BASE) as client:
        resp = client.bets.create_intent(payload)
    assert resp.bet_id == "abc-123"
    assert resp.contract_call.function_name == "place-bet-with-slippage"
    assert resp.contract_call.args.max_accepted_price_bps == 6500


@respx.mock
def test_bets_create_intent_with_dict():
    respx.post(f"{BASE}/api/bets/intents").mock(
        return_value=Response(201, json=BET_INTENT_RESPONSE)
    )
    with PredictStackClient(base_url=BASE) as client:
        resp = client.bets.create_intent(
            {"userAddress": "SP1ABC", "contractMarketId": 1, "amountMicro": 100000, "outcome": True}
        )
    assert resp.bet_id == "abc-123"


@respx.mock
def test_bets_confirm():
    respx.post(f"{BASE}/api/bets/confirm").mock(
        return_value=Response(200, json={"success": True, "position": POSITION_PAYLOAD})
    )
    payload = BetConfirmPayload(betId="abc-123", txId="0xabc")
    with PredictStackClient(base_url=BASE) as client:
        resp = client.bets.confirm(payload)
    assert resp.success is True
    assert resp.position is not None
    assert resp.position.yes_amount_micro == 200000


# ---------------------------------------------------------------------------
# Claim tests
# ---------------------------------------------------------------------------

@respx.mock
def test_claims_confirm():
    respx.post(f"{BASE}/api/claims/confirm").mock(
        return_value=Response(200, json={"success": True, "amountMicro": 350000})
    )
    payload = ClaimConfirmPayload(
        userAddress="SP1ABC",
        contractMarketId=1,
        type="winnings",
        txId="0xclaim",
    )
    with PredictStackClient(base_url=BASE) as client:
        resp = client.claims.confirm(payload)
    assert resp.success is True
    assert resp.amount_micro == 350000


# ---------------------------------------------------------------------------
# User tests
# ---------------------------------------------------------------------------

@respx.mock
def test_users_get_dashboard():
    dashboard_payload = {
        "summary": {
            "address": "SP1ABC",
            "joinedAt": "2025-01-01T00:00:00Z",
            "updatedAt": "2025-01-05T00:00:00Z",
            "totalInvestedMicro": 200000,
            "totalClaimedMicro": 0,
            "totalProfitMicro": -200000,
            "activePredictions": 1,
            "resolvedPredictions": 0,
            "winCount": 0,
            "lossCount": 0,
            "pendingClaimCount": 0,
            "totalBets": 1,
            "marketIds": [1],
        },
        "positions": [{"market": MARKET_PAYLOAD, "position": POSITION_PAYLOAD}],
    }
    respx.get(f"{BASE}/api/users/SP1ABC/dashboard").mock(
        return_value=Response(200, json=dashboard_payload)
    )
    with PredictStackClient(base_url=BASE) as client:
        dash = client.users.get_dashboard("SP1ABC")
    assert dash.summary.address == "SP1ABC"
    assert len(dash.positions) == 1
    assert dash.positions[0].position.yes_amount_micro == 200000


@respx.mock
def test_users_get_position():
    respx.get(f"{BASE}/api/users/SP1ABC/positions/1").mock(
        return_value=Response(200, json={"position": POSITION_PAYLOAD})
    )
    with PredictStackClient(base_url=BASE) as client:
        pos = client.users.get_position("SP1ABC", 1)
    assert pos.total_wagered_micro == 200000
    assert pos.claimed is False


@respx.mock
def test_users_get_markets():
    respx.get(f"{BASE}/api/users/SP1ABC/markets").mock(
        return_value=Response(200, json={"marketIds": [1, 2, 3]})
    )
    with PredictStackClient(base_url=BASE) as client:
        ids = client.users.get_markets("SP1ABC")
    assert ids == [1, 2, 3]


# ---------------------------------------------------------------------------
# Platform tests
# ---------------------------------------------------------------------------

@respx.mock
def test_platform_get_config():
    respx.get(f"{BASE}/api/config").mock(
        return_value=Response(
            200,
            json={
                "network": "mainnet",
                "contractAddress": "SP1CONTRACT",
                "contractName": "predictstacksv2",
                "platformFeeMicro": 10000,
            },
        )
    )
    with PredictStackClient(base_url=BASE) as client:
        cfg = client.platform.get_config()
    assert cfg.network == "mainnet"
    assert cfg.platform_fee_micro == 10000


@respx.mock
def test_platform_get_stats():
    respx.get(f"{BASE}/api/platform/stats").mock(
        return_value=Response(
            200,
            json={
                "totalMarkets": 42,
                "totalVolumeMicro": 5000000,
                "totalFeesCollectedMicro": 50000,
                "totalUsers": 18,
                "activeMarkets": 7,
            },
        )
    )
    with PredictStackClient(base_url=BASE) as client:
        stats = client.platform.get_stats()
    assert stats.total_markets == 42
    assert stats.active_markets == 7


@respx.mock
def test_platform_get_leaderboard():
    respx.get(f"{BASE}/api/leaderboard").mock(
        return_value=Response(
            200,
            json={
                "leaderboard": [
                    {"rank": 1, "address": "SP1TOP", "totalProfit": 5.5, "winRate": 75.0, "totalBets": 8},
                    {"rank": 2, "address": "SP2ND", "totalProfit": 2.1, "winRate": 60.0, "totalBets": 5},
                ]
            },
        )
    )
    with PredictStackClient(base_url=BASE) as client:
        lb = client.platform.get_leaderboard(limit=2)
    assert len(lb) == 2
    assert lb[0].rank == 1
    assert lb[0].win_rate == pytest.approx(75.0)


# ---------------------------------------------------------------------------
# Error handling tests
# ---------------------------------------------------------------------------

@respx.mock
def test_raises_predictstack_error_on_404():
    respx.get(f"{BASE}/api/markets/contract/999").mock(
        return_value=Response(404, json={"error": "Market not found"})
    )
    with PredictStackClient(base_url=BASE) as client:
        with pytest.raises(PredictStackError) as exc_info:
            client.markets.get(999)
    err = exc_info.value
    assert err.status == 404
    assert "Market not found" in err.message


@respx.mock
def test_raises_predictstack_error_on_400():
    respx.post(f"{BASE}/api/bets/intents").mock(
        return_value=Response(400, json={"error": "amountMicro is required"})
    )
    with PredictStackClient(base_url=BASE) as client:
        with pytest.raises(PredictStackError) as exc_info:
            client.bets.create_intent({})
    assert exc_info.value.status == 400


# ---------------------------------------------------------------------------
# Async client tests
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
@respx.mock
async def test_async_markets_list():
    respx.get(f"{BASE}/api/markets").mock(
        return_value=Response(200, json={"markets": [MARKET_PAYLOAD]})
    )
    async with AsyncPredictStackClient(base_url=BASE) as client:
        markets = await client.markets.list()
    assert len(markets) == 1
    assert markets[0].contract_market_id == 1


@pytest.mark.asyncio
@respx.mock
async def test_async_bets_create_intent():
    respx.post(f"{BASE}/api/bets/intents").mock(
        return_value=Response(201, json=BET_INTENT_RESPONSE)
    )
    async with AsyncPredictStackClient(base_url=BASE) as client:
        resp = await client.bets.create_intent(
            BetIntentPayload(
                userAddress="SP1ABC",
                contractMarketId=1,
                amountMicro=100000,
                outcome=True,
            )
        )
    assert resp.bet_id == "abc-123"


@pytest.mark.asyncio
@respx.mock
async def test_async_platform_get_leaderboard():
    respx.get(f"{BASE}/api/leaderboard").mock(
        return_value=Response(
            200,
            json={"leaderboard": [{"rank": 1, "address": "SPTOP", "totalProfit": 3.0, "winRate": 80.0, "totalBets": 5}]},
        )
    )
    async with AsyncPredictStackClient(base_url=BASE) as client:
        lb = await client.platform.get_leaderboard()
    assert lb[0].rank == 1


@pytest.mark.asyncio
@respx.mock
async def test_async_raises_predictstack_error():
    respx.get(f"{BASE}/api/markets/ref/nonexistent").mock(
        return_value=Response(404, json={"error": "Market not found"})
    )
    async with AsyncPredictStackClient(base_url=BASE) as client:
        with pytest.raises(PredictStackError) as exc_info:
            await client.markets.get_by_ref("nonexistent")
    assert exc_info.value.status == 404

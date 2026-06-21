"""Pydantic models mirroring the PredictStack backend response shapes.

All monetary amounts are in microstacks (1 STX = 1_000_000 microstacks).
outcome=True means YES, outcome=False means NO.
"""
from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class _CamelModel(BaseModel):
    """Base for all API response models.

    Accepts both camelCase (API wire format) and snake_case field names so
    callers can do ``Market(yes_pool_micro=...)`` or ``Market(**api_dict)``.
    """

    model_config = ConfigDict(populate_by_name=True, extra="ignore")


# ---------------------------------------------------------------------------
# Market
# ---------------------------------------------------------------------------

class Market(_CamelModel):
    id: str = ""
    market_ref: str = Field("", alias="marketRef")
    question: str = ""
    description: str = ""
    category: str = ""
    image_url: Optional[str] = Field(None, alias="imageUrl")
    resolve_time_iso: str = Field("", alias="resolveTimeIso")
    resolve_block: int = Field(0, alias="resolveBlock")
    created_at: str = Field("", alias="createdAt")
    updated_at: str = Field("", alias="updatedAt")
    created_by: str = Field("", alias="createdBy")
    contract_market_id: int = Field(0, alias="contractMarketId")
    contract_tx_id: Optional[str] = Field(None, alias="contractTxId")
    resolution_tx_id: Optional[str] = Field(None, alias="resolutionTxId")
    # 'active' | 'resolved' | 'cancelled'
    status: str = "active"
    winning_outcome: Optional[bool] = Field(None, alias="winningOutcome")
    yes_pool_micro: int = Field(0, alias="yesPoolMicro")
    no_pool_micro: int = Field(0, alias="noPoolMicro")
    total_bets: int = Field(0, alias="totalBets")

    @property
    def total_pool_micro(self) -> int:
        return self.yes_pool_micro + self.no_pool_micro


class Odds(_CamelModel):
    yes: float = 0.0
    no: float = 0.0


class Quotes(_CamelModel):
    slippage_preview: float = Field(0.0, alias="slippagePreview")


# ---------------------------------------------------------------------------
# Position
# ---------------------------------------------------------------------------

class Position(_CamelModel):
    user_address: str = Field("", alias="userAddress")
    market_id: str = Field("", alias="marketId")
    contract_market_id: int = Field(0, alias="contractMarketId")
    yes_amount_micro: int = Field(0, alias="yesAmountMicro")
    no_amount_micro: int = Field(0, alias="noAmountMicro")
    total_wagered_micro: int = Field(0, alias="totalWageredMicro")
    claimable_amount_micro: int = Field(0, alias="claimableAmountMicro")
    claimed: bool = False
    last_bet_at: Optional[str] = Field(None, alias="lastBetAt")


# ---------------------------------------------------------------------------
# Bet
# ---------------------------------------------------------------------------

class Bet(_CamelModel):
    id: str = ""
    user_address: str = Field("", alias="userAddress")
    market_id: str = Field("", alias="marketId")
    contract_market_id: int = Field(0, alias="contractMarketId")
    amount_micro: int = Field(0, alias="amountMicro")
    fee_micro: int = Field(0, alias="feeMicro")
    outcome: bool = False
    # 'intent' | 'confirmed'
    status: str = "intent"
    created_at: str = Field("", alias="createdAt")
    updated_at: str = Field("", alias="updatedAt")
    tx_id: Optional[str] = Field(None, alias="txId")


# ---------------------------------------------------------------------------
# Bet intent request / response
# ---------------------------------------------------------------------------

class BetIntentPayload(_CamelModel):
    """Request body for POST /api/bets/intents."""

    user_address: str = Field(..., alias="userAddress")
    contract_market_id: int = Field(..., alias="contractMarketId")
    amount_micro: int = Field(..., alias="amountMicro")
    outcome: bool

    model_config = ConfigDict(populate_by_name=True, extra="ignore")

    def to_api_dict(self) -> dict:
        return {
            "userAddress": self.user_address,
            "contractMarketId": self.contract_market_id,
            "amountMicro": self.amount_micro,
            "outcome": self.outcome,
        }


class ContractCallArgs(_CamelModel):
    market_id: int = Field(0, alias="marketId")
    outcome: bool = False
    amount_micro: int = Field(0, alias="amountMicro")
    max_accepted_price_bps: int = Field(0, alias="maxAcceptedPriceBps")


class ContractCall(_CamelModel):
    contract_address: str = Field("", alias="contractAddress")
    contract_name: str = Field("", alias="contractName")
    function_name: str = Field("", alias="functionName")
    args: ContractCallArgs = Field(default_factory=ContractCallArgs)
    post_condition_amount_micro: int = Field(0, alias="postConditionAmountMicro")


class BetIntentResponse(_CamelModel):
    bet_id: str = Field("", alias="betId")
    contract_call: ContractCall = Field(default_factory=ContractCall, alias="contractCall")


# ---------------------------------------------------------------------------
# Bet confirm request / response
# ---------------------------------------------------------------------------

class BetConfirmPayload(_CamelModel):
    """Request body for POST /api/bets/confirm."""

    bet_id: str = Field(..., alias="betId")
    tx_id: str = Field(..., alias="txId")

    def to_api_dict(self) -> dict:
        return {"betId": self.bet_id, "txId": self.tx_id}


class BetConfirmResponse(_CamelModel):
    success: bool = False
    position: Optional[Position] = None


# ---------------------------------------------------------------------------
# Claim
# ---------------------------------------------------------------------------

class Claim(_CamelModel):
    id: str = ""
    user_address: str = Field("", alias="userAddress")
    contract_market_id: int = Field(0, alias="contractMarketId")
    market_id: str = Field("", alias="marketId")
    # 'winnings' | 'refund'
    type: str = "winnings"
    tx_id: str = Field("", alias="txId")
    amount_micro: int = Field(0, alias="amountMicro")
    created_at: str = Field("", alias="createdAt")


class ClaimConfirmPayload(_CamelModel):
    """Request body for POST /api/claims/confirm."""

    user_address: str = Field(..., alias="userAddress")
    contract_market_id: int = Field(..., alias="contractMarketId")
    # 'winnings' | 'refund'
    type: str = "winnings"
    tx_id: str = Field("", alias="txId")

    def to_api_dict(self) -> dict:
        return {
            "userAddress": self.user_address,
            "contractMarketId": self.contract_market_id,
            "type": self.type,
            "txId": self.tx_id,
        }


class ClaimConfirmResponse(_CamelModel):
    success: bool = False
    amount_micro: int = Field(0, alias="amountMicro")


# ---------------------------------------------------------------------------
# User
# ---------------------------------------------------------------------------

class UserSummary(_CamelModel):
    address: str = ""
    joined_at: str = Field("", alias="joinedAt")
    updated_at: str = Field("", alias="updatedAt")
    total_invested_micro: int = Field(0, alias="totalInvestedMicro")
    total_claimed_micro: int = Field(0, alias="totalClaimedMicro")
    total_profit_micro: int = Field(0, alias="totalProfitMicro")
    active_predictions: int = Field(0, alias="activePredictions")
    resolved_predictions: int = Field(0, alias="resolvedPredictions")
    win_count: int = Field(0, alias="winCount")
    loss_count: int = Field(0, alias="lossCount")
    pending_claim_count: int = Field(0, alias="pendingClaimCount")
    total_bets: int = Field(0, alias="totalBets")
    market_ids: list[int] = Field(default_factory=list, alias="marketIds")


class PositionWithMarket(_CamelModel):
    market: Market = Field(default_factory=Market)
    position: Position = Field(default_factory=Position)


class UserDashboard(_CamelModel):
    summary: UserSummary = Field(default_factory=UserSummary)
    positions: list[PositionWithMarket] = Field(default_factory=list)


# ---------------------------------------------------------------------------
# Platform
# ---------------------------------------------------------------------------

class PlatformConfig(_CamelModel):
    network: str = ""
    contract_address: str = Field("", alias="contractAddress")
    contract_name: str = Field("", alias="contractName")
    platform_fee_micro: int = Field(0, alias="platformFeeMicro")


class PlatformStats(_CamelModel):
    total_markets: int = Field(0, alias="totalMarkets")
    total_volume_micro: int = Field(0, alias="totalVolumeMicro")
    total_fees_collected_micro: int = Field(0, alias="totalFeesCollectedMicro")
    total_users: int = Field(0, alias="totalUsers")
    active_markets: int = Field(0, alias="activeMarkets")


class LeaderboardEntry(_CamelModel):
    rank: int = 0
    address: str = ""
    # In STX (microstacks ÷ 1_000_000)
    total_profit: float = Field(0.0, alias="totalProfit")
    win_rate: float = Field(0.0, alias="winRate")
    total_bets: int = Field(0, alias="totalBets")


# ---------------------------------------------------------------------------
# Markets list filter params (for documentation / IDE completion)
# ---------------------------------------------------------------------------

class MarketListParams(_CamelModel):
    limit: int = 50
    status: Optional[str] = None
    creator: Optional[str] = None
    date_from: Optional[str] = Field(None, alias="dateFrom")
    date_to: Optional[str] = Field(None, alias="dateTo")
    # 'newest' | 'volume' | 'ending'
    sort: Optional[str] = None

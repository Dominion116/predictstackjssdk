"""predictstack-sdk — official Python SDK for the PredictStack platform."""
from .client import AsyncPredictStackClient, PredictStackClient
from .exceptions import PredictStackError
from .models import (
    Bet,
    BetConfirmPayload,
    BetConfirmResponse,
    BetIntentPayload,
    BetIntentResponse,
    Claim,
    ClaimConfirmPayload,
    ClaimConfirmResponse,
    ContractCall,
    ContractCallArgs,
    LeaderboardEntry,
    Market,
    MarketListParams,
    Odds,
    PlatformConfig,
    PlatformStats,
    Position,
    PositionWithMarket,
    Quotes,
    UserDashboard,
    UserSummary,
)

__version__ = "0.1.0"

__all__ = [
    # clients
    "PredictStackClient",
    "AsyncPredictStackClient",
    # errors
    "PredictStackError",
    # models
    "Market",
    "MarketListParams",
    "Odds",
    "Quotes",
    "Bet",
    "BetIntentPayload",
    "BetIntentResponse",
    "BetConfirmPayload",
    "BetConfirmResponse",
    "Claim",
    "ClaimConfirmPayload",
    "ClaimConfirmResponse",
    "ContractCall",
    "ContractCallArgs",
    "Position",
    "PositionWithMarket",
    "UserSummary",
    "UserDashboard",
    "PlatformConfig",
    "PlatformStats",
    "LeaderboardEntry",
]

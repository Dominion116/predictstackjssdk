# predictstack-sdk

Official Python SDK for the [PredictStack](https://predictstack.onrender.com) prediction market platform.

- Talks to the PredictStack HTTP backend — no blockchain layer required
- Both **synchronous** and **async** (`asyncio`) clients
- Typed response models via **Pydantic v2**
- Automatic **retry with exponential backoff** on 5xx and network errors
- Requires Python 3.9+

---

## Installation

```bash
pip install predictstack-sdk
```

Or from source:

```bash
git clone https://github.com/your-org/predictstack-sdk
cd predictstack-sdk
pip install -e ".[dev]"
```

---

## Quick Start

### Sync

```python
from predictstack import PredictStackClient

client = PredictStackClient()

# List active markets
markets = client.markets.list(status="active", sort="volume", limit=10)
for m in markets:
    print(f"{m.question}  YES={m.yes_pool_micro}  NO={m.no_pool_micro}")

# Get platform stats
stats = client.platform.get_stats()
print(f"Total volume: {stats.total_volume_micro / 1_000_000:.2f} STX")
```

### Async

```python
import asyncio
from predictstack import AsyncPredictStackClient

async def main():
    async with AsyncPredictStackClient() as client:
        markets = await client.markets.list(status="active")
        for m in markets:
            print(m.question)

asyncio.run(main())
```

---

## Constructor

```python
PredictStackClient(
    base_url="https://predictstack.onrender.com",  # backend root URL
    timeout=30,        # per-request timeout in seconds
    max_retries=3,     # retries on 5xx / network errors
    debug=False,       # if True, logs requests/responses at DEBUG level
)
```

`AsyncPredictStackClient` accepts the same parameters.

Both clients support the **context-manager protocol** to automatically close
the underlying connection pool:

```python
with PredictStackClient() as client:
    ...

async with AsyncPredictStackClient() as client:
    ...
```

---

## Error Handling

All API errors raise `predictstack.PredictStackError`:

```python
from predictstack import PredictStackClient, PredictStackError

client = PredictStackClient()
try:
    market = client.markets.get(9999)
except PredictStackError as e:
    print(e.status)   # HTTP status code, e.g. 404
    print(e.message)  # human-readable message, e.g. "Market not found"
    print(e.body)     # raw response dict
```

Network errors (connection refused, timeouts) are wrapped in
`PredictStackError` with `status=0` after all retries are exhausted.

---

## API Reference

### `client.markets`

#### `list(**filters) → list[Market]`

```python
markets = client.markets.list(
    limit=50,           # max results (default 50)
    status="active",    # "active" | "resolved" | "cancelled"
    creator="SP1...",   # filter by Stacks creator address
    date_from="2025-01-01T00:00:00Z",  # ISO8601 lower bound on resolveTimeIso
    date_to="2025-12-31T00:00:00Z",    # ISO8601 upper bound on resolveTimeIso
    sort="volume",      # "newest" | "volume" | "ending"
)
```

#### `get(market_id: int) → Market`

Fetch by the on-chain numeric `contractMarketId`.

```python
market = client.markets.get(1)
print(market.question)
```

#### `get_by_id(uuid: str) → Market`

Fetch by the backend string `marketRef` identifier.

```python
market = client.markets.get_by_id("will-btc-hit-100k")
```

#### `get_by_ref(slug: str) → Market`

Fetch by the human-readable `marketRef` slug (same concept as `get_by_id` but
goes through the `/ref/` route which resolves via the on-chain mapping).

```python
market = client.markets.get_by_ref("will-btc-hit-100k")
```

#### `get_odds(market_id: str | int) → Odds`

```python
odds = client.markets.get_odds(1)
print(f"YES: {odds.yes:.2%}  NO: {odds.no:.2%}")
```

#### `get_quotes(market_id: str | int) → Quotes`

```python
q = client.markets.get_quotes(1)
print(q.slippage_preview)
```

#### `get_next_id() → int`

Returns the next available on-chain `contractMarketId`.

```python
next_id = client.markets.get_next_id()
```

---

### `client.bets`

Betting is a **two-phase flow**:
1. **Intent** — create the bet intent and receive the Stacks contract-call parameters.
2. **Confirm** — after the user signs and broadcasts the transaction in their wallet, confirm with the resulting `txId`.

#### `create_intent(payload) → BetIntentResponse`

`payload` can be a `BetIntentPayload` model or a plain dict.

```python
from predictstack import BetIntentPayload

intent = client.bets.create_intent(
    BetIntentPayload(
        userAddress="SP1ABC...",
        contractMarketId=1,
        amountMicro=1_000_000,   # 1 STX
        outcome=True,            # True = YES, False = NO
    )
)

print(intent.bet_id)
# Use intent.contract_call to build the wallet transaction:
cc = intent.contract_call
print(cc.function_name)              # "place-bet-with-slippage"
print(cc.args.max_accepted_price_bps)
```

#### `confirm(payload) → BetConfirmResponse`

```python
from predictstack import BetConfirmPayload

result = client.bets.confirm(
    BetConfirmPayload(betId=intent.bet_id, txId="0xabc123...")
)
print(result.success)         # True
print(result.position)        # Position object
```

---

### `client.claims`

#### `confirm(payload) → ClaimConfirmResponse`

Call this after the user broadcasts the on-chain winnings/refund transaction.

```python
from predictstack import ClaimConfirmPayload

result = client.claims.confirm(
    ClaimConfirmPayload(
        userAddress="SP1ABC...",
        contractMarketId=1,
        type="winnings",   # "winnings" | "refund"
        txId="0xclaim...",
    )
)
print(result.success)
print(result.amount_micro / 1_000_000, "STX")
```

---

### `client.users`

#### `get_dashboard(address: str) → UserDashboard`

```python
dash = client.users.get_dashboard("SP1ABC...")
s = dash.summary
print(f"Total bets: {s.total_bets}")
print(f"Wins: {s.win_count}  Losses: {s.loss_count}")
print(f"Profit: {s.total_profit_micro / 1_000_000:.4f} STX")

for entry in dash.positions:
    print(entry.market.question, entry.position.total_wagered_micro)
```

#### `get_position(address: str, market_id: int) → Position`

```python
pos = client.users.get_position("SP1ABC...", 1)
print(pos.yes_amount_micro, pos.no_amount_micro)
print(pos.claimed)
```

#### `get_markets(address: str) → list[int]`

Returns the list of `contractMarketId` values the user has participated in.

```python
market_ids = client.users.get_markets("SP1ABC...")
```

---

### `client.platform`

#### `get_config() → PlatformConfig`

```python
cfg = client.platform.get_config()
print(cfg.network)             # "mainnet" | "testnet"
print(cfg.contract_address)
print(cfg.platform_fee_micro)  # e.g. 10000 (0.01 STX)
```

#### `get_stats() → PlatformStats`

```python
stats = client.platform.get_stats()
print(stats.total_markets)
print(stats.total_volume_micro / 1_000_000, "STX")
print(stats.active_markets)
```

#### `get_leaderboard(limit: int = 50) → list[LeaderboardEntry]`

```python
leaders = client.platform.get_leaderboard(limit=10)
for entry in leaders:
    print(f"#{entry.rank}  {entry.address}  {entry.total_profit:.2f} STX  win rate {entry.win_rate:.1f}%")
```

---

## Data Models

All models are **Pydantic v2** classes. They accept camelCase keys from the
API wire format and expose snake_case attributes.

| Model | Key fields |
|---|---|
| `Market` | `id`, `market_ref`, `question`, `status`, `yes_pool_micro`, `no_pool_micro`, `winning_outcome` |
| `Odds` | `yes`, `no` |
| `Quotes` | `slippage_preview` |
| `Position` | `yes_amount_micro`, `no_amount_micro`, `total_wagered_micro`, `claimed` |
| `Bet` | `id`, `outcome`, `amount_micro`, `status`, `tx_id` |
| `BetIntentResponse` | `bet_id`, `contract_call` |
| `BetConfirmResponse` | `success`, `position` |
| `ClaimConfirmResponse` | `success`, `amount_micro` |
| `UserSummary` | `total_bets`, `win_count`, `loss_count`, `total_profit_micro` |
| `UserDashboard` | `summary`, `positions` |
| `PlatformConfig` | `network`, `contract_address`, `platform_fee_micro` |
| `PlatformStats` | `total_markets`, `total_volume_micro`, `active_markets` |
| `LeaderboardEntry` | `rank`, `address`, `total_profit`, `win_rate`, `total_bets` |

> **Amounts** — all `*_micro` fields are in **microstacks**.
> Divide by `1_000_000` to convert to STX.

---

## Debugging

Enable HTTP-level logging:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
logging.getLogger("predictstack").setLevel(logging.DEBUG)

client = PredictStackClient(debug=True)
```

---

## Running Tests

```bash
pip install -e ".[dev]"
pytest tests/ -v
```

---

## License

MIT

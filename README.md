# predictstackjssdk

Official JavaScript/TypeScript SDK for the [PredictStack](https://predictstack.onrender.com) prediction market platform.

- Talks to the PredictStack HTTP backend — no blockchain layer required
- Full **TypeScript** support with typed response models
- Automatic **retry with exponential backoff** on 5xx and network errors
- Uses native `fetch` — no extra HTTP dependencies
- Requires Node.js 18+

---

## Installation

```bash
npm install predictstackjssdk
```

---

## Quick Start

```ts
import { PredictStackClient } from "predictstack-sdk";

const client = new PredictStackClient();

// List active markets
const markets = await client.markets.list({ status: "active", sort: "volume", limit: 10 });
for (const m of markets) {
  console.log(m.question, m.yesPoolMicro, m.noPoolMicro);
}

// Get platform stats
const stats = await client.platform.getStats();
console.log(`Total volume: ${stats.totalVolumeMicro / 1_000_000} STX`);
```

---

## Constructor

```ts
const client = new PredictStackClient({
  baseUrl: "https://predictstack.onrender.com", // default
  timeout: 30,        // per-request timeout in seconds (default 30)
  maxRetries: 3,      // retries on 5xx / network errors (default 3)
  debug: false,       // log requests/responses to console.debug (default false)
});
```

---

## Error Handling

All API errors throw `PredictStackError`:

```ts
import { PredictStackClient, PredictStackError } from "predictstack-sdk";

const client = new PredictStackClient();
try {
  const market = await client.markets.get(9999);
} catch (err) {
  if (err instanceof PredictStackError) {
    console.log(err.status);   // HTTP status code, e.g. 404
    console.log(err.message);  // human-readable message
    console.log(err.body);     // raw response object
  }
}
```

Network errors (connection refused, timeouts) are wrapped in `PredictStackError` with `status: 0` after all retries are exhausted.

---

## API Reference

### `client.markets`

#### `list(params?) → Promise<Market[]>`

```ts
const markets = await client.markets.list({
  limit: 50,           // max results (default 50)
  status: "active",    // "active" | "resolved" | "cancelled"
  creator: "SP1...",   // filter by Stacks creator address
  dateFrom: "2025-01-01T00:00:00Z",
  dateTo: "2025-12-31T00:00:00Z",
  sort: "volume",      // "newest" | "volume" | "ending"
});
```

#### `get(marketId: number) → Promise<Market>`

Fetch by on-chain numeric `contractMarketId`.

```ts
const market = await client.markets.get(1);
```

#### `getById(uuid: string) → Promise<Market>`

Fetch by the backend string `marketRef` identifier.

#### `getByRef(slug: string) → Promise<Market>`

Fetch by the human-readable `marketRef` slug via the `/ref/` route.

#### `getOdds(marketId: string | number) → Promise<Odds>`

```ts
const odds = await client.markets.getOdds(1);
console.log(odds.yes, odds.no); // e.g. 0.65, 0.35
```

#### `getQuotes(marketId: string | number) → Promise<Quotes>`

```ts
const q = await client.markets.getQuotes(1);
console.log(q.slippagePreview);
```

#### `getNextId() → Promise<number>`

Returns the next available on-chain `contractMarketId`.

---

### `client.bets`

Betting is a two-phase flow:
1. **createIntent** — receive the Stacks contract-call parameters
2. **confirm** — after the user signs and broadcasts the transaction, confirm with the `txId`

#### `createIntent(payload) → Promise<BetIntentResponse>`

```ts
const intent = await client.bets.createIntent({
  userAddress: "SP1ABC...",
  contractMarketId: 1,
  amountMicro: 1_000_000,  // 1 STX
  outcome: true,            // true = YES, false = NO
});

console.log(intent.betId);
console.log(intent.contractCall.functionName);
console.log(intent.contractCall.args.maxAcceptedPriceBps);
```

#### `confirm(payload) → Promise<BetConfirmResponse>`

```ts
const result = await client.bets.confirm({
  betId: intent.betId,
  txId: "0xabc123...",
});
console.log(result.success);   // true
console.log(result.position);  // Position object
```

---

### `client.claims`

#### `confirm(payload) → Promise<ClaimConfirmResponse>`

```ts
const result = await client.claims.confirm({
  userAddress: "SP1ABC...",
  contractMarketId: 1,
  type: "winnings",  // "winnings" | "refund"
  txId: "0xclaim...",
});
console.log(result.success);
console.log(result.amountMicro / 1_000_000, "STX");
```

---

### `client.users`

#### `getDashboard(address: string) → Promise<UserDashboard>`

```ts
const dash = await client.users.getDashboard("SP1ABC...");
const s = dash.summary;
console.log(s.totalBets, s.winCount, s.lossCount);
console.log(s.totalProfitMicro / 1_000_000, "STX");

for (const entry of dash.positions) {
  console.log(entry.market.question, entry.position.totalWageredMicro);
}
```

#### `getPosition(address: string, marketId: number) → Promise<Position>`

```ts
const pos = await client.users.getPosition("SP1ABC...", 1);
console.log(pos.yesAmountMicro, pos.noAmountMicro, pos.claimed);
```

#### `getMarkets(address: string) → Promise<number[]>`

Returns the list of `contractMarketId` values the user has bet on.

---

### `client.platform`

#### `getConfig() → Promise<PlatformConfig>`

```ts
const cfg = await client.platform.getConfig();
console.log(cfg.network);           // "mainnet" | "testnet"
console.log(cfg.contractAddress);
console.log(cfg.platformFeeMicro);  // e.g. 10000 (0.01 STX)
```

#### `getStats() → Promise<PlatformStats>`

```ts
const stats = await client.platform.getStats();
console.log(stats.totalMarkets, stats.activeMarkets);
console.log(stats.totalVolumeMicro / 1_000_000, "STX");
```

#### `getLeaderboard(limit?: number) → Promise<LeaderboardEntry[]>`

```ts
const leaders = await client.platform.getLeaderboard(10);
for (const entry of leaders) {
  console.log(`#${entry.rank}  ${entry.address}  ${entry.totalProfit} STX  ${entry.winRate}% win rate`);
}
```

---

## Data Types

All amounts in `*Micro` fields are in **microstacks**. Divide by `1_000_000` to convert to STX.

| Type | Key fields |
|---|---|
| `Market` | `id`, `marketRef`, `question`, `status`, `yesPoolMicro`, `noPoolMicro`, `totalPoolMicro`, `winningOutcome` |
| `Odds` | `yes`, `no` |
| `Quotes` | `slippagePreview` |
| `Position` | `yesAmountMicro`, `noAmountMicro`, `totalWageredMicro`, `claimed` |
| `BetIntentResponse` | `betId`, `contractCall` |
| `BetConfirmResponse` | `success`, `position` |
| `ClaimConfirmResponse` | `success`, `amountMicro` |
| `UserSummary` | `totalBets`, `winCount`, `lossCount`, `totalProfitMicro` |
| `UserDashboard` | `summary`, `positions` |
| `PlatformConfig` | `network`, `contractAddress`, `platformFeeMicro` |
| `PlatformStats` | `totalMarkets`, `totalVolumeMicro`, `activeMarkets` |
| `LeaderboardEntry` | `rank`, `address`, `totalProfit`, `winRate`, `totalBets` |

---

## License

MIT

// All monetary amounts are in microstacks (1 STX = 1_000_000 microstacks).
// outcome: true = YES, false = NO

export interface Market {
  id: string;
  marketRef: string;
  question: string;
  description: string;
  category: string;
  imageUrl: string | null;
  resolveTimeIso: string;
  resolveBlock: number;
  createdAt: string;
  updatedAt: string;
  createdBy: string;
  contractMarketId: number;
  contractTxId: string | null;
  resolutionTxId: string | null;
  /** "active" | "resolved" | "cancelled" */
  status: string;
  winningOutcome: boolean | null;
  yesPoolMicro: number;
  noPoolMicro: number;
  totalBets: number;
  /** Derived: yesPoolMicro + noPoolMicro */
  totalPoolMicro: number;
}

export interface Odds {
  yes: number;
  no: number;
}

export interface Quotes {
  slippagePreview: number;
}

export interface Position {
  userAddress: string;
  marketId: string;
  contractMarketId: number;
  yesAmountMicro: number;
  noAmountMicro: number;
  totalWageredMicro: number;
  claimableAmountMicro: number;
  claimed: boolean;
  lastBetAt: string | null;
}

export interface Bet {
  id: string;
  userAddress: string;
  marketId: string;
  contractMarketId: number;
  amountMicro: number;
  feeMicro: number;
  outcome: boolean;
  /** "intent" | "confirmed" */
  status: string;
  createdAt: string;
  updatedAt: string;
  txId: string | null;
}

export interface BetIntentPayload {
  userAddress: string;
  contractMarketId: number;
  amountMicro: number;
  outcome: boolean;
}

export interface ContractCallArgs {
  marketId: number;
  outcome: boolean;
  amountMicro: number;
  maxAcceptedPriceBps: number;
}

export interface ContractCall {
  contractAddress: string;
  contractName: string;
  functionName: string;
  args: ContractCallArgs;
  postConditionAmountMicro: number;
}

export interface BetIntentResponse {
  betId: string;
  contractCall: ContractCall;
}

export interface BetConfirmPayload {
  betId: string;
  txId: string;
}

export interface BetConfirmResponse {
  success: boolean;
  position: Position | null;
}

export interface Claim {
  id: string;
  userAddress: string;
  contractMarketId: number;
  marketId: string;
  /** "winnings" | "refund" */
  type: string;
  txId: string;
  amountMicro: number;
  createdAt: string;
}

export interface ClaimConfirmPayload {
  userAddress: string;
  contractMarketId: number;
  /** "winnings" | "refund" */
  type: string;
  txId: string;
}

export interface ClaimConfirmResponse {
  success: boolean;
  amountMicro: number;
}

export interface UserSummary {
  address: string;
  joinedAt: string;
  updatedAt: string;
  totalInvestedMicro: number;
  totalClaimedMicro: number;
  totalProfitMicro: number;
  activePredictions: number;
  resolvedPredictions: number;
  winCount: number;
  lossCount: number;
  pendingClaimCount: number;
  totalBets: number;
  marketIds: number[];
}

export interface PositionWithMarket {
  market: Market;
  position: Position;
}

export interface UserDashboard {
  summary: UserSummary;
  positions: PositionWithMarket[];
}

export interface PlatformConfig {
  network: string;
  contractAddress: string;
  contractName: string;
  platformFeeMicro: number;
}

export interface PlatformStats {
  totalMarkets: number;
  totalVolumeMicro: number;
  totalFeesCollectedMicro: number;
  totalUsers: number;
  activeMarkets: number;
}

export interface LeaderboardEntry {
  rank: number;
  address: string;
  /** In STX (microstacks ÷ 1_000_000) */
  totalProfit: number;
  winRate: number;
  totalBets: number;
}

export interface MarketListParams {
  limit?: number;
  status?: string;
  creator?: string;
  dateFrom?: string;
  dateTo?: string;
  /** "newest" | "volume" | "ending" */
  sort?: string;
}

export interface ClientOptions {
  baseUrl?: string;
  timeout?: number;
  maxRetries?: number;
  debug?: boolean;
}

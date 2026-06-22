import { HttpTransport } from "../http.js";
import type { Market, MarketListParams, Odds, Quotes } from "../types.js";

function toMarket(raw: Record<string, unknown>): Market {
  const m = raw as Record<string, unknown>;
  return {
    ...(m as unknown as Market),
    totalPoolMicro: ((m["yesPoolMicro"] as number) || 0) + ((m["noPoolMicro"] as number) || 0),
  };
}

export class MarketsResource {
  constructor(private readonly http: HttpTransport) {}

  async list(params: MarketListParams = {}): Promise<Market[]> {
    const data = await this.http.get<{ markets: Record<string, unknown>[] }>(
      "/api/markets",
      {
        limit: params.limit ?? 50,
        status: params.status,
        creator: params.creator,
        dateFrom: params.dateFrom,
        dateTo: params.dateTo,
        sort: params.sort,
      }
    );
    return (data.markets ?? []).map(toMarket);
  }

  async get(marketId: number): Promise<Market> {
    const data = await this.http.get<{ market: Record<string, unknown> }>(
      `/api/markets/contract/${marketId}`
    );
    return toMarket(data.market);
  }

  async getById(uuid: string): Promise<Market> {
    const data = await this.http.get<{ market: Record<string, unknown> }>(
      `/api/markets/${uuid}`
    );
    return toMarket(data.market);
  }

  async getByRef(slug: string): Promise<Market> {
    const data = await this.http.get<{ market: Record<string, unknown> }>(
      `/api/markets/ref/${slug}`
    );
    return toMarket(data.market);
  }

  async getOdds(marketId: string | number): Promise<Odds> {
    return this.http.get<Odds>(`/api/markets/${marketId}/odds`);
  }

  async getQuotes(marketId: string | number): Promise<Quotes> {
    return this.http.get<Quotes>(`/api/markets/${marketId}/quotes`);
  }

  async getNextId(): Promise<number> {
    const data = await this.http.get<{ contractMarketId: number }>(
      "/api/markets/next-id"
    );
    return data.contractMarketId;
  }
}

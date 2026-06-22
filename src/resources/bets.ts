import { HttpTransport } from "../http.js";
import type { BetConfirmPayload, BetConfirmResponse, BetIntentPayload, BetIntentResponse } from "../types.js";

export class BetsResource {
  constructor(private readonly http: HttpTransport) {}

  async createIntent(payload: BetIntentPayload): Promise<BetIntentResponse> {
    return this.http.post<BetIntentResponse>("/api/bets/intents", payload);
  }

  async confirm(payload: BetConfirmPayload): Promise<BetConfirmResponse> {
    return this.http.post<BetConfirmResponse>("/api/bets/confirm", payload);
  }
}

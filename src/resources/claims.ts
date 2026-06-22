import { HttpTransport } from "../http.js";
import type { ClaimConfirmPayload, ClaimConfirmResponse } from "../types.js";

export class ClaimsResource {
  constructor(private readonly http: HttpTransport) {}

  async confirm(payload: ClaimConfirmPayload): Promise<ClaimConfirmResponse> {
    return this.http.post<ClaimConfirmResponse>("/api/claims/confirm", payload);
  }
}

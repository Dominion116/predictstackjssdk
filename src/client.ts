import { HttpTransport } from "./http.js";
import { BetsResource } from "./resources/bets.js";
import { ClaimsResource } from "./resources/claims.js";
import { MarketsResource } from "./resources/markets.js";
import { PlatformResource } from "./resources/platform.js";
import { UsersResource } from "./resources/users.js";
import type { ClientOptions } from "./types.js";

const DEFAULT_BASE_URL = "https://predictstack.onrender.com";
const DEFAULT_TIMEOUT = 30;
const DEFAULT_MAX_RETRIES = 3;

export class PredictStackClient {
  readonly markets: MarketsResource;
  readonly bets: BetsResource;
  readonly claims: ClaimsResource;
  readonly users: UsersResource;
  readonly platform: PlatformResource;

  private readonly http: HttpTransport;

  constructor(options: ClientOptions = {}) {
    this.http = new HttpTransport({
      baseUrl: options.baseUrl ?? DEFAULT_BASE_URL,
      timeout: options.timeout ?? DEFAULT_TIMEOUT,
      maxRetries: options.maxRetries ?? DEFAULT_MAX_RETRIES,
      debug: options.debug ?? false,
    });

    this.markets = new MarketsResource(this.http);
    this.bets = new BetsResource(this.http);
    this.claims = new ClaimsResource(this.http);
    this.users = new UsersResource(this.http);
    this.platform = new PlatformResource(this.http);
  }
}

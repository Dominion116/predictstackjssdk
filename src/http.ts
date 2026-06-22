import { PredictStackError } from "./error.js";

const RETRYABLE_STATUSES = new Set([500, 502, 503, 504]);
const BACKOFF_BASE_MS = 500;

function backoff(attempt: number): number {
  return BACKOFF_BASE_MS * Math.pow(2, attempt);
}

function sleep(ms: number): Promise<void> {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

type QueryParams = Record<string, string | number | boolean | undefined | null>;

export interface HttpTransportOptions {
  baseUrl: string;
  timeout: number;
  maxRetries: number;
  debug: boolean;
}

export class HttpTransport {
  private readonly baseUrl: string;
  private readonly timeout: number;
  private readonly maxRetries: number;
  private readonly debug: boolean;

  constructor(options: HttpTransportOptions) {
    this.baseUrl = options.baseUrl.replace(/\/$/, "");
    this.timeout = options.timeout;
    this.maxRetries = options.maxRetries;
    this.debug = options.debug;
  }

  private buildUrl(path: string, params?: QueryParams): string {
    const url = new URL(this.baseUrl + path);
    if (params) {
      for (const [key, value] of Object.entries(params)) {
        if (value !== undefined && value !== null) {
          url.searchParams.set(key, String(value));
        }
      }
    }
    return url.toString();
  }

  async request<T = unknown>(
    method: string,
    path: string,
    options: { params?: QueryParams; body?: unknown } = {}
  ): Promise<T> {
    const url = this.buildUrl(path, options.params);
    const headers: Record<string, string> = {
      "Content-Type": "application/json",
      Accept: "application/json",
    };

    let lastError: unknown;

    for (let attempt = 0; attempt <= this.maxRetries; attempt++) {
      if (this.debug) {
        console.debug(`[predictstack] → ${method} ${url}`);
      }

      const controller = new AbortController();
      const timer = setTimeout(() => controller.abort(), this.timeout * 1000);

      try {
        const response = await fetch(url, {
          method,
          headers,
          body: options.body !== undefined ? JSON.stringify(options.body) : undefined,
          signal: controller.signal,
        });

        clearTimeout(timer);

        if (this.debug) {
          console.debug(`[predictstack] ← ${response.status} ${url}`);
        }

        if (RETRYABLE_STATUSES.has(response.status) && attempt < this.maxRetries) {
          await sleep(backoff(attempt));
          continue;
        }

        if (!response.ok) {
          let body: Record<string, unknown> = {};
          try {
            body = await response.json() as Record<string, unknown>;
          } catch {
            // ignore parse error
          }
          const message =
            typeof body["error"] === "string"
              ? body["error"]
              : `HTTP ${response.status}`;
          throw new PredictStackError(response.status, message, body);
        }

        return (await response.json()) as T;
      } catch (err) {
        clearTimeout(timer);

        if (err instanceof PredictStackError) throw err;

        const isNetwork =
          err instanceof TypeError ||
          (err instanceof DOMException && err.name === "AbortError");

        if (isNetwork && attempt < this.maxRetries) {
          lastError = err;
          await sleep(backoff(attempt));
          continue;
        }

        throw new PredictStackError(
          0,
          `Network error: ${err instanceof Error ? err.message : String(err)}`
        );
      }
    }

    throw new PredictStackError(0, "Max retries exceeded", {
      cause: String(lastError),
    });
  }

  get<T = unknown>(path: string, params?: QueryParams): Promise<T> {
    return this.request<T>("GET", path, { params });
  }

  post<T = unknown>(path: string, body?: unknown): Promise<T> {
    return this.request<T>("POST", path, { body });
  }
}

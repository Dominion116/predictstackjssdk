import { HttpTransport } from "../http.js";
import type { LeaderboardEntry, PlatformConfig, PlatformStats } from "../types.js";

export class PlatformResource {
  constructor(private readonly http: HttpTransport) {}

  async getConfig(): Promise<PlatformConfig> {
    return this.http.get<PlatformConfig>("/api/config");
  }

  async getStats(): Promise<PlatformStats> {
    return this.http.get<PlatformStats>("/api/platform/stats");
  }

  async getLeaderboard(limit = 50): Promise<LeaderboardEntry[]> {
    const data = await this.http.get<{ leaderboard: LeaderboardEntry[] }>(
      "/api/leaderboard",
      { limit }
    );
    return data.leaderboard ?? [];
  }
}

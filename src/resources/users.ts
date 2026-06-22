import { HttpTransport } from "../http.js";
import type { Position, UserDashboard } from "../types.js";

export class UsersResource {
  constructor(private readonly http: HttpTransport) {}

  async getDashboard(address: string): Promise<UserDashboard> {
    return this.http.get<UserDashboard>(`/api/users/${address}/dashboard`);
  }

  async getPosition(address: string, marketId: number): Promise<Position> {
    const data = await this.http.get<{ position: Position }>(
      `/api/users/${address}/positions/${marketId}`
    );
    return data.position;
  }

  async getMarkets(address: string): Promise<number[]> {
    const data = await this.http.get<{ marketIds: number[] }>(
      `/api/users/${address}/markets`
    );
    return data.marketIds ?? [];
  }
}

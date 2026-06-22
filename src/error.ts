export class PredictStackError extends Error {
  readonly status: number;
  readonly body: Record<string, unknown>;

  constructor(status: number, message: string, body: Record<string, unknown> = {}) {
    super(message);
    this.name = "PredictStackError";
    this.status = status;
    this.body = body;
    Object.setPrototypeOf(this, PredictStackError.prototype);
  }
}

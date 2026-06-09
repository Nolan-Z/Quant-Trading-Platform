import axios from "axios";
import { mockApi } from "./mock";

const USE_MOCK = true; // Set to false when backend is running

const api = axios.create({
  baseURL: "/api/v1",
  timeout: 30000,
});

// Wrap API calls: try real backend first, fallback to mock
function withMock<T>(realFn: () => Promise<T>, mockFn: () => Promise<T>): Promise<T> {
  if (USE_MOCK) return mockFn();
  return realFn().catch(() => mockFn());
}

export const marketApi = {
  getStocks: (params?: { market?: string; keyword?: string }) =>
    withMock(() => api.get("/market/stocks", { params }), mockApi.market.getStocks),
  getKlines: (code: string, frequency = "daily", limit = 500) =>
    withMock(() => api.get(`/market/klines/${code}`, { params: { frequency, limit } }), () => mockApi.market.getKlines(code)),
  syncStocks: () =>
    withMock(() => api.post("/market/sync"), mockApi.market.syncStocks),
};

export const tradeApi = {
  list: (params?: { limit?: number; direction?: string }) =>
    withMock(() => api.get("/trades", { params }), mockApi.trade.list),
  create: (data: any) =>
    withMock(() => api.post("/trades", data), () => mockApi.trade.create(data)),
  get: (id: number) => api.get(`/trades/${id}`),
};

export const strategyApi = {
  list: () => withMock(() => api.get("/strategies"), mockApi.strategy.list),
  getTypes: () => withMock(() => api.get("/strategies/types"), mockApi.strategy.getTypes),
  create: (data: any) => withMock(() => api.post("/strategies", data), () => mockApi.strategy.create(data)),
  versions: (id: number) => api.get(`/strategies/${id}/versions`),
};

export const evaluationApi = {
  list: () => withMock(() => api.get("/evaluations"), mockApi.evaluation.list),
  get: (tradeId: number) => api.get(`/evaluations/${tradeId}`),
  evaluate: (tradeId: number) => api.post(`/evaluations/${tradeId}/evaluate`),
  deepAnalysis: (tradeId: number) =>
    withMock(() => api.post(`/evaluations/${tradeId}/deep-analysis`), mockApi.evaluation.deepAnalysis),
};

export const backtestApi = {
  run: (data: any) => withMock(() => api.post("/backtests", data), mockApi.backtest.run),
  get: (id: number) => api.get(`/backtests/${id}`),
};

export const portfolioApi = {
  positions: () => withMock(() => api.get("/portfolio/positions"), mockApi.portfolio.positions),
  pnl: () => withMock(() => api.get("/portfolio/pnl"), mockApi.portfolio.pnl),
};

export default api;

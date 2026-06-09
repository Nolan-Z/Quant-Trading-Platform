/** Mock data for frontend-only preview (no backend needed). */

function genKlines(days = 250): any[] {
  const klines: any[] = [];
  let price = 1800;
  const base = new Date("2024-01-02");
  for (let i = 0; i < days; i++) {
    const d = new Date(base);
    d.setDate(d.getDate() + i);
    if (d.getDay() === 0 || d.getDay() === 6) continue;
    const change = (Math.random() - 0.48) * price * 0.04;
    const open = price;
    price = Math.max(price + change, 10);
    const close = price;
    const high = Math.max(open, close) * (1 + Math.random() * 0.015);
    const low = Math.min(open, close) * (1 - Math.random() * 0.015);
    klines.push({
      ts: d.toISOString().slice(0, 10),
      open: +open.toFixed(2),
      high: +high.toFixed(2),
      low: +low.toFixed(2),
      close: +close.toFixed(2),
      volume: Math.floor(50000 + Math.random() * 200000),
      amount: +(close * 100000).toFixed(2),
    });
  }
  return klines;
}

const STOCKS = [
  { id: 1, code: "600519", name: "贵州茅台", market: "SH", sector: "白酒", is_active: true },
  { id: 2, code: "000858", name: "五粮液", market: "SZ", sector: "白酒", is_active: true },
  { id: 3, code: "601318", name: "中国平安", market: "SH", sector: "保险", is_active: true },
  { id: 4, code: "000333", name: "美的集团", market: "SZ", sector: "家电", is_active: true },
  { id: 5, code: "002594", name: "比亚迪", market: "SZ", sector: "汽车", is_active: true },
  { id: 6, code: "600036", name: "招商银行", market: "SH", sector: "银行", is_active: true },
  { id: 7, code: "601012", name: "隆基绿能", market: "SH", sector: "光伏", is_active: true },
  { id: 8, code: "300750", name: "宁德时代", market: "SZ", sector: "电池", is_active: true },
  { id: 9, code: "000001", name: "平安银行", market: "SZ", sector: "银行", is_active: true },
  { id: 10, code: "600900", name: "长江电力", market: "SH", sector: "电力", is_active: true },
];

const STRATEGIES = [
  { id: 1, name: "MA Cross 5/20", description: "Golden cross buy, death cross sell", strategy_type: "ma_cross", status: "active", current_version: 1, created_at: "2024-06-01T10:00:00" },
  { id: 2, name: "Momentum 20d", description: "Buy strong momentum", strategy_type: "momentum", status: "active", current_version: 1, created_at: "2024-06-05T14:00:00" },
  { id: 3, name: "Mean Reversion BB", description: "Buy at lower Bollinger Band", strategy_type: "mean_reversion", status: "draft", current_version: 1, created_at: "2024-06-10T09:00:00" },
];

const STRATEGY_TYPES = [
  { type: "ma_cross", name: "MA Cross", description: "Golden/death cross of fast and slow moving averages", default_params: { fast_period: 5, slow_period: 20, volume_filter: true, volume_multiplier: 1.5 } },
  { type: "momentum", name: "Momentum", description: "Buy strong momentum, sell on reversal", default_params: { lookback_period: 20, threshold_pct: 0.05, exit_threshold_pct: -0.03, rsi_period: 14, rsi_overbought: 70 } },
  { type: "mean_reversion", name: "Mean Reversion", description: "Buy oversold at lower band, sell at upper band", default_params: { bb_period: 20, bb_std: 2.0, rsi_period: 14, rsi_oversold: 30, rsi_overbought: 70 } },
];

function genTrades(): any[] {
  const trades: any[] = [];
  const stocks = ["600519", "000858", "002594", "300750", "601318"];
  const base = new Date("2024-10-01");
  for (let i = 0; i < 25; i++) {
    const d = new Date(base);
    d.setDate(d.getDate() + i * 3);
    const dir = i % 3 === 0 ? "SELL" : "BUY";
    const price = 100 + Math.random() * 1800;
    const qty = (Math.floor(Math.random() * 10) + 1) * 100;
    trades.push({
      id: i + 1,
      stock_id: (i % 5) + 1,
      direction: dir,
      price: +price.toFixed(2),
      quantity: qty,
      amount: +(price * qty).toFixed(2),
      commission: +(Math.max(price * qty * 0.0003, 5)).toFixed(2),
      tax: dir === "SELL" ? +(price * qty * 0.001).toFixed(2) : 0,
      order_type: "LIMIT",
      signal_reason: ["MA5 golden cross MA20", "RSI oversold bounce", "Breakout above resistance", "Volume spike + trend", "Bollinger lower band touch"][i % 5],
      executed_at: d.toISOString(),
      created_at: d.toISOString(),
      notes: null,
    });
  }
  return trades;
}

function genEvaluations(): any[] {
  return genTrades().map((t, i) => {
    const tech = 40 + Math.random() * 55;
    const risk = 35 + Math.random() * 60;
    const behav = 50 + Math.random() * 45;
    const attr = 30 + Math.random() * 60;
    const cons = 60 + Math.random() * 35;
    const overall = tech * 0.25 + risk * 0.25 + behav * 0.2 + attr * 0.15 + cons * 0.15;
    const grade = overall >= 90 ? "A" : overall >= 75 ? "B" : overall >= 60 ? "C" : overall >= 40 ? "D" : "F";
    return {
      id: i + 1,
      trade_id: t.id,
      strategy_id: (i % 3) + 1,
      technical_score: +tech.toFixed(1),
      risk_score: +risk.toFixed(1),
      behavioral_score: +behav.toFixed(1),
      attribution_score: +attr.toFixed(1),
      consistency_score: +cons.toFixed(1),
      overall_score: +overall.toFixed(1),
      grade,
      technical_detail: { z_score: (Math.random() * 3 - 1).toFixed(2), n_day_return: (Math.random() * 10 - 3).toFixed(2), signal_mean: "2.15", signal_std: "4.30" },
      risk_detail: { kelly_optimal_pct: (8 + Math.random() * 12).toFixed(1), actual_position_pct: (5 + Math.random() * 15).toFixed(1), deviation: (Math.random() * 0.8).toFixed(2) },
      behavioral_detail: { issues: i % 4 === 0 ? ["Chasing high"] : [], checks_passed: i % 4 === 0 ? 3 : 4 },
      attribution_detail: { stock_alpha_pct: (Math.random() * 6 - 2).toFixed(2), timing_alpha_pct: (Math.random() * 4 - 1).toFixed(2) },
      consistency_detail: { cosine_similarity: (0.7 + Math.random() * 0.3).toFixed(3), deviations: {} },
      llm_analysis: i === 2 ? "这笔交易入场时机较好，MA5刚刚上穿MA20形成金叉，且成交量配合放大。但仓位偏重，占总资金15%，超过了Kelly公式建议的8%。建议后续控制单笔仓位在10%以内。整体是一笔质量中上的趋势跟踪交易。" : null,
      evaluated_at: t.executed_at,
    };
  });
}

function genEquityCurve(): number[] {
  const curve: number[] = [];
  let equity = 1000000;
  for (let i = 0; i < 250; i++) {
    equity *= 1 + (Math.random() - 0.47) * 0.02;
    curve.push(+equity.toFixed(0));
  }
  return curve;
}

function genPositions(): any[] {
  return [
    { stock_code: "600519", stock_name: "贵州茅台", quantity: 200, avg_cost: 1756.30, current_price: 1823.50, market_value: 364700, unrealized_pnl: 13440, unrealized_pnl_pct: 3.82 },
    { stock_code: "002594", stock_name: "比亚迪", quantity: 500, avg_cost: 268.40, current_price: 255.80, market_value: 127900, unrealized_pnl: -6300, unrealized_pnl_pct: -4.69 },
    { stock_code: "300750", stock_name: "宁德时代", quantity: 300, avg_cost: 198.50, current_price: 215.20, market_value: 64560, unrealized_pnl: 5010, unrealized_pnl_pct: 8.41 },
  ];
}

function delay(ms = 300): Promise<void> {
  return new Promise((r) => setTimeout(r, ms));
}

export const mockApi = {
  market: {
    getStocks: async () => { await delay(); return { data: STOCKS }; },
    getKlines: async (code: string) => { await delay(500); return { data: genKlines() }; },
    syncStocks: async () => { await delay(1000); return { data: { synced: STOCKS.length } }; },
  },
  trade: {
    list: async () => { await delay(); return { data: genTrades() }; },
    create: async (d: any) => { await delay(); return { data: { id: 99, ...d, amount: d.price * d.quantity, commission: 5, tax: 0, created_at: new Date().toISOString() } }; },
  },
  strategy: {
    list: async () => { await delay(); return { data: STRATEGIES }; },
    getTypes: async () => { await delay(); return { data: STRATEGY_TYPES }; },
    create: async (d: any) => { await delay(); return { data: { id: 99, ...d, status: "draft", current_version: 1, created_at: new Date().toISOString() } }; },
  },
  evaluation: {
    list: async () => { await delay(); return { data: genEvaluations() }; },
    deepAnalysis: async () => { await delay(2000); return { data: { llm_analysis: "这笔交易入场时机较好，MA5刚刚上穿MA20形成金叉，且成交量配合放大。但仓位偏重，占总资金15%，超过了Kelly公式建议的8%。建议后续控制单笔仓位在10%以内。整体是一笔质量中上的趋势跟踪交易。", llm_model: "claude-sonnet-4-6", llm_analyzed_at: new Date().toISOString() } }; },
  },
  backtest: {
    run: async () => {
      await delay(1500);
      return {
        data: {
          strategy_id: 1, strategy_name: "MA Cross 5/20", stock_code: "600519", period: "2023-01-01 ~ 2024-12-31",
          results: { total_return: 23.45, annual_return: 11.2, max_drawdown: -15.3, sharpe_ratio: 1.24, sortino_ratio: 1.68, calmar_ratio: 0.73, win_rate: 58.3, profit_factor: 1.85, total_trades: 24, avg_trade_return: 0.98, max_consecutive_wins: 5, max_consecutive_losses: 3 },
          equity_curve: genEquityCurve(),
          trades: Array.from({ length: 24 }, (_, i) => ({ entry_bar: i * 10, exit_bar: i * 10 + 5, entry_price: +(1700 + Math.random() * 200).toFixed(2), exit_price: +(1700 + Math.random() * 200).toFixed(2), pnl_pct: +(Math.random() * 10 - 3).toFixed(2), size: 100 })),
          params: { fast_period: 5, slow_period: 20, volume_filter: true, volume_multiplier: 1.5 },
        },
      };
    },
  },
  portfolio: {
    positions: async () => { await delay(); return { data: genPositions() }; },
    pnl: async () => { await delay(); return { data: { realized_pnl: 18520, unrealized_pnl: 12150, total_pnl: 30670, position_count: 3 } }; },
  },
};

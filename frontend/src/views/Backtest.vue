<template>
  <div class="backtest">
    <div class="page-header">
      <div>
        <h1>Backtest</h1>
        <p class="subtitle">Test strategies against historical data</p>
      </div>
    </div>

    <el-card>
      <el-form :model="form" inline>
        <el-form-item label="Strategy">
          <el-select v-model="form.strategy_id" placeholder="Select" style="width: 180px">
            <el-option v-for="s in strategies" :key="s.id" :label="s.name" :value="s.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="Stock">
          <el-input v-model="form.stock_code" placeholder="600519" style="width: 100px" />
        </el-form-item>
        <el-form-item label="Period">
          <el-date-picker v-model="form.start_date" type="date" value-format="YYYY-MM-DD" style="width: 140px" />
          <span style="color: var(--text-muted); margin: 0 8px">~</span>
          <el-date-picker v-model="form.end_date" type="date" value-format="YYYY-MM-DD" style="width: 140px" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="runBacktest" :loading="loading">
            <el-icon><VideoPlay /></el-icon> Run
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <template v-if="result">
      <!-- Metrics Grid -->
      <el-row :gutter="16" style="margin-top: 16px">
        <el-col :span="4" v-for="m in metricsCards" :key="m.label">
          <div class="metric-card" :style="{ borderTop: `3px solid ${m.color}` }">
            <div class="metric-label">{{ m.label }}</div>
            <div class="metric-value" :style="{ color: m.color }">{{ m.value }}</div>
          </div>
        </el-col>
      </el-row>

      <el-row :gutter="16" style="margin-top: 16px">
        <!-- Equity Curve -->
        <el-col :span="16">
          <el-card>
            <template #header>Equity Curve</template>
            <div ref="equityChart" style="height: 380px"></div>
          </el-card>
        </el-col>

        <!-- Params -->
        <el-col :span="8">
          <el-card>
            <template #header>Parameters</template>
            <div class="params-grid">
              <div class="param-item" v-for="(v, k) in result.params" :key="k">
                <span class="param-key">{{ k }}</span>
                <span class="param-val mono">{{ v }}</span>
              </div>
            </div>
          </el-card>

          <el-card style="margin-top: 16px">
            <template #header>Trade Distribution</template>
            <div ref="pnlDistChart" style="height: 200px"></div>
          </el-card>
        </el-col>
      </el-row>

      <!-- Trade List -->
      <el-card style="margin-top: 16px">
        <template #header>
          <span>Trades ({{ result.trades.length }})</span>
        </template>
        <el-table :data="result.trades" size="small" max-height="300">
          <el-table-column prop="entry_bar" label="#" width="50" />
          <el-table-column prop="entry_price" label="Entry" width="100">
            <template #default="{ row }"><span class="mono">{{ row.entry_price }}</span></template>
          </el-table-column>
          <el-table-column prop="exit_price" label="Exit" width="100">
            <template #default="{ row }"><span class="mono">{{ row.exit_price }}</span></template>
          </el-table-column>
          <el-table-column label="P&L" width="100">
            <template #default="{ row }">
              <span class="mono" :style="{ color: row.pnl_pct >= 0 ? '#4a9e6b' : '#d4564a' }">
                {{ row.pnl_pct >= 0 ? '+' : '' }}{{ row.pnl_pct }}%
              </span>
            </template>
          </el-table-column>
          <el-table-column prop="size" label="Size" width="80" />
        </el-table>
      </el-card>
    </template>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted, nextTick } from "vue";
import { strategyApi, backtestApi } from "@/api";
import * as echarts from "echarts";

const strategies = ref<any[]>([]);
const result = ref<any>(null);
const loading = ref(false);
const equityChart = ref<HTMLElement | null>(null);
const pnlDistChart = ref<HTMLElement | null>(null);
let equityChartInstance: echarts.ECharts | null = null;
let pnlDistChartInstance: echarts.ECharts | null = null;
const onResize = () => { equityChartInstance?.resize(); pnlDistChartInstance?.resize(); };

const form = ref({
  strategy_id: null as number | null,
  stock_code: "600519",
  start_date: "2023-01-01",
  end_date: "2024-12-31",
  initial_capital: 1000000,
});

const metricsCards = computed(() => {
  if (!result.value) return [];
  const r = result.value.results;
  return [
    { label: "Total Return", value: `${r.total_return}%`, color: r.total_return >= 0 ? "#4a9e6b" : "#d4564a" },
    { label: "Annual Return", value: `${r.annual_return}%`, color: r.annual_return >= 0 ? "#4a9e6b" : "#d4564a" },
    { label: "Max Drawdown", value: `${r.max_drawdown}%`, color: "#d4564a" },
    { label: "Sharpe Ratio", value: r.sharpe_ratio, color: r.sharpe_ratio >= 1 ? "#4a9e6b" : "#e8a849" },
    { label: "Win Rate", value: `${r.win_rate}%`, color: r.win_rate >= 50 ? "#4a9e6b" : "#d4564a" },
    { label: "Trades", value: r.total_trades, color: "#5a8fbf" },
  ];
});

const runBacktest = async () => {
  if (!form.value.strategy_id) return;
  loading.value = true;
  try {
    const { data } = await backtestApi.run(form.value);
    result.value = data;
    await nextTick();
    renderCharts();
  } finally { loading.value = false; }
};

const renderCharts = () => {
  // Equity curve
  if (equityChart.value && result.value?.equity_curve?.length) {
    equityChartInstance?.dispose();
    equityChartInstance = echarts.init(equityChart.value);
    const curve = result.value.equity_curve;
    equityChartInstance.setOption({
      backgroundColor: "transparent",
      tooltip: { trigger: "axis", backgroundColor: "#fff", borderColor: "#e6ddd4", textStyle: { color: "#3d2c1e" } },
      xAxis: { type: "category", data: curve.map((_: any, i: number) => i), show: false },
      yAxis: { type: "value", axisLine: { show: false }, splitLine: { lineStyle: { color: "#f0e8df" } }, axisLabel: { color: "#a89888", formatter: (v: number) => (v / 10000).toFixed(0) + "W" } },
      series: [{
        type: "line", data: curve, smooth: true, symbol: "none",
        lineStyle: { color: "#d4763a", width: 2 },
        areaStyle: { color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: "rgba(212,118,58,0.2)" }, { offset: 1, color: "rgba(212,118,58,0.02)" },
        ])},
        markLine: { data: [{ yAxis: form.value.initial_capital, lineStyle: { color: "#a89888", type: "dashed" } }], label: { show: false } },
      }],
      grid: { left: 60, right: 20, top: 20, bottom: 30 },
    });
  }

  // P&L distribution
  if (pnlDistChart.value && result.value?.trades?.length) {
    pnlDistChartInstance?.dispose();
    pnlDistChartInstance = echarts.init(pnlDistChart.value);
    const pnls = result.value.trades.map((t: any) => t.pnl_pct);
    const bins = [-10, -5, -2, 0, 2, 5, 10];
    const counts = bins.map((b, i) => {
      const next = bins[i + 1] || 999;
      return pnls.filter((p: number) => p >= b && p < next).length;
    });
    pnlDistChartInstance.setOption({
      backgroundColor: "transparent",
      xAxis: { type: "category", data: bins.map((b, i) => `${b}%`), axisLine: { lineStyle: { color: "#e6ddd4" } }, axisLabel: { color: "#a89888" } },
      yAxis: { type: "value", axisLine: { show: false }, splitLine: { lineStyle: { color: "#f0e8df" } }, axisLabel: { color: "#a89888" } },
      series: [{ type: "bar", data: counts.map((c, i) => ({ value: c, itemStyle: { color: bins[i] < 0 ? "#d4564a" : "#4a9e6b" } })), barWidth: "60%" }],
      grid: { left: 40, right: 10, top: 10, bottom: 30 },
    });
  }
};

onMounted(async () => {
  const { data } = await strategyApi.list();
  strategies.value = data;
  window.addEventListener("resize", onResize);
});

onUnmounted(() => {
  window.removeEventListener("resize", onResize);
  equityChartInstance?.dispose();
  pnlDistChartInstance?.dispose();
});
</script>

<style scoped>
.page-header { display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 20px; }
.page-header h1 { font-size: 24px; color: var(--text-primary); font-weight: 700; }
.subtitle { color: var(--text-muted); font-size: 13px; margin-top: 4px; }
.mono { font-family: 'JetBrains Mono', monospace; font-size: 13px; }

.metric-card {
  background: var(--bg-card); border: 1px solid var(--border-color); border-radius: 10px;
  padding: 16px; text-align: center;
}
.metric-label { font-size: 11px; color: var(--text-muted); text-transform: uppercase; letter-spacing: 0.5px; }
.metric-value { font-size: 24px; font-weight: 700; margin-top: 6px; font-family: 'JetBrains Mono', monospace; }

.params-grid { display: flex; flex-direction: column; gap: 10px; }
.param-item { display: flex; justify-content: space-between; padding: 8px 12px; background: rgba(212,118,58,0.03); border-radius: 6px; }
.param-key { font-size: 12px; color: var(--text-muted); }
.param-val { font-size: 13px; color: var(--text-primary); font-weight: 600; }
</style>

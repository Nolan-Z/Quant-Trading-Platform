<template>
  <div class="market">
    <div class="page-header">
      <div>
        <h1>Market</h1>
        <p class="subtitle">Real-time quotes and K-line charts</p>
      </div>
      <el-button @click="syncStocks" :loading="syncing" type="primary" plain>
        <el-icon><Refresh /></el-icon> Sync Data
      </el-button>
    </div>

    <el-row :gutter="16">
      <!-- Stock List -->
      <el-col :span="5">
        <el-card class="stock-list-card">
          <el-input v-model="keyword" placeholder="Search..." size="small" clearable class="search-input">
            <template #prefix><el-icon><Search /></el-icon></template>
          </el-input>
          <div class="stock-list">
            <div
              v-for="s in filteredStocks" :key="s.code"
              class="stock-item"
              :class="{ active: selectedStock?.code === s.code }"
              @click="selectStock(s)"
            >
              <div class="stock-main">
                <span class="stock-code">{{ s.code }}</span>
                <span class="stock-name">{{ s.name }}</span>
              </div>
              <el-tag size="small" :type="s.market === 'SH' ? '' : 'info'" effect="plain">{{ s.market }}</el-tag>
            </div>
          </div>
        </el-card>
      </el-col>

      <!-- Chart Area -->
      <el-col :span="19">
        <el-card>
          <template #header>
            <div class="chart-header">
              <div class="chart-title">
                <span class="stock-title" v-if="selectedStock">
                  {{ selectedStock.name }}
                  <span class="stock-code-tag">{{ selectedStock.code }}</span>
                </span>
                <span v-else class="placeholder-text">Select a stock</span>
              </div>
              <div class="chart-controls" v-if="selectedStock">
                <el-radio-group v-model="frequency" size="small" @change="loadKlines">
                  <el-radio-button value="daily">Daily</el-radio-button>
                  <el-radio-button value="60min">60min</el-radio-button>
                </el-radio-group>
                <el-checkbox-group v-model="indicators" size="small" @change="loadKlines" style="margin-left: 12px">
                  <el-checkbox-button value="ma5">MA5</el-checkbox-button>
                  <el-checkbox-button value="ma20">MA20</el-checkbox-button>
                  <el-checkbox-button value="ma60">MA60</el-checkbox-button>
                  <el-checkbox-button value="vol">Vol</el-checkbox-button>
                </el-checkbox-group>
              </div>
            </div>
          </template>
          <div ref="klineChart" style="height: 560px"></div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted, nextTick } from "vue";
import { marketApi } from "@/api";
import * as echarts from "echarts";

const stocks = ref<any[]>([]);
const keyword = ref("");
const selectedStock = ref<any>(null);
const frequency = ref("daily");
const syncing = ref(false);
const indicators = ref(["ma5", "ma20", "vol"]);
const klineChart = ref<HTMLElement | null>(null);
let chart: echarts.ECharts | null = null;
const onResize = () => chart?.resize();

const filteredStocks = computed(() => {
  if (!keyword.value) return stocks.value.slice(0, 100);
  const kw = keyword.value.toLowerCase();
  return stocks.value.filter((s) => s.code.includes(kw) || s.name.toLowerCase().includes(kw));
});

const selectStock = async (s: any) => {
  selectedStock.value = s;
  await loadKlines();
};

const loadKlines = async () => {
  if (!selectedStock.value) return;
  const { data } = await marketApi.getKlines(selectedStock.value.code, frequency.value, 500);
  await nextTick();
  renderChart(data);
};

const calcMA = (data: number[], period: number): (number | null)[] => {
  return data.map((_, i) => i < period - 1 ? null : +(data.slice(i - period + 1, i + 1).reduce((a, b) => a + b, 0) / period).toFixed(2));
};

const renderChart = (klines: any[]) => {
  if (!klineChart.value || !klines.length) return;
  if (!chart) {
    chart = echarts.init(klineChart.value);
    window.addEventListener("resize", onResize);
  }

  const dates = klines.map((k) => k.ts?.slice(0, 10) || "");
  const ohlc = klines.map((k) => [k.open, k.close, k.low, k.high]);
  const closes = klines.map((k) => k.close);
  const volumes = klines.map((k) => k.volume);
  const colors = klines.map((k) => k.close >= k.open ? "#d4564a" : "#4a9e6b");

  const series: any[] = [
    {
      type: "candlestick", data: ohlc, xAxisIndex: 0, yAxisIndex: 0,
      itemStyle: { color: "#d4564a", color0: "#4a9e6b", borderColor: "#d4564a", borderColor0: "#4a9e6b" },
    },
  ];

  const legend: string[] = [];

  if (indicators.value.includes("ma5")) {
    series.push({ type: "line", data: calcMA(closes, 5), xAxisIndex: 0, yAxisIndex: 0, smooth: true, symbol: "none", lineStyle: { width: 1, color: "#e8a849" }, name: "MA5" });
    legend.push("MA5");
  }
  if (indicators.value.includes("ma20")) {
    series.push({ type: "line", data: calcMA(closes, 20), xAxisIndex: 0, yAxisIndex: 0, smooth: true, symbol: "none", lineStyle: { width: 1, color: "#5a8fbf" }, name: "MA20" });
    legend.push("MA20");
  }
  if (indicators.value.includes("ma60")) {
    series.push({ type: "line", data: calcMA(closes, 60), xAxisIndex: 0, yAxisIndex: 0, smooth: true, symbol: "none", lineStyle: { width: 1, color: "#8b6bb5" }, name: "MA60" });
    legend.push("MA60");
  }

  const showVol = indicators.value.includes("vol");

  chart.setOption({
    backgroundColor: "transparent",
    animation: false,
    legend: { data: legend, top: 0, right: 0, textStyle: { color: "#7a6a5e", fontSize: 11 } },
    tooltip: {
      trigger: "axis", axisPointer: { type: "cross", crossStyle: { color: "#a89888" } },
      backgroundColor: "#fff", borderColor: "#e6ddd4", textStyle: { color: "#3d2c1e", fontSize: 12 },
    },
    axisPointer: { link: [{ xAxisIndex: "all" }] },
    grid: [
      { left: 60, right: 20, top: 30, height: showVol ? "50%" : "80%" },
      ...(showVol ? [{ left: 60, right: 20, top: "72%", height: "18%" }] : []),
    ],
    xAxis: [
      { type: "category", data: dates, gridIndex: 0, axisLine: { lineStyle: { color: "#e6ddd4" } }, axisLabel: { show: false } },
      ...(showVol ? [{ type: "category", data: dates, gridIndex: 1, axisLine: { lineStyle: { color: "#e6ddd4" } }, axisLabel: { color: "#a89888", fontSize: 10 } }] : []),
    ],
    yAxis: [
      { type: "value", gridIndex: 0, scale: true, axisLine: { show: false }, splitLine: { lineStyle: { color: "#f0e8df" } }, axisLabel: { color: "#a89888" } },
      ...(showVol ? [{ type: "value", gridIndex: 1, scale: true, axisLine: { show: false }, splitLine: { show: false }, axisLabel: { show: false } }] : []),
    ],
    dataZoom: [
      { type: "inside", xAxisIndex: showVol ? [0, 1] : [0], start: 60, end: 100 },
      { type: "slider", xAxisIndex: showVol ? [0, 1] : [0], start: 60, end: 100, top: "92%", height: 16, borderColor: "#e6ddd4", backgroundColor: "#f3ede6", fillerColor: "rgba(212,118,58,0.15)", handleStyle: { color: "#d4763a" } },
    ],
    series: [
      ...series,
      ...(showVol ? [{
        type: "bar", xAxisIndex: 1, yAxisIndex: 1,
        data: volumes.map((v: number, i: number) => ({ value: v, itemStyle: { color: colors[i], opacity: 0.7 } })),
      }] : []),
    ],
  }, true);
};

const syncStocks = async () => {
  syncing.value = true;
  try { await marketApi.syncStocks(); await loadStocks(); } finally { syncing.value = false; }
};

const loadStocks = async () => {
  const { data } = await marketApi.getStocks();
  stocks.value = data;
};

onMounted(loadStocks);

onUnmounted(() => {
  window.removeEventListener("resize", onResize);
  chart?.dispose();
});
</script>

<style scoped>
.page-header { display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 20px; }
.page-header h1 { font-size: 24px; color: var(--text-primary); font-weight: 700; }
.subtitle { color: var(--text-muted); font-size: 13px; margin-top: 4px; }

.stock-list-card { height: calc(100vh - 140px); overflow: hidden; display: flex; flex-direction: column; }
.stock-list-card :deep(.el-card__body) { flex: 1; overflow: hidden; display: flex; flex-direction: column; padding: 12px !important; }
.search-input { margin-bottom: 12px; }
.stock-list { flex: 1; overflow-y: auto; }
.stock-list::-webkit-scrollbar { width: 4px; }
.stock-list::-webkit-scrollbar-thumb { background: var(--border-color); border-radius: 2px; }

.stock-item {
  display: flex; justify-content: space-between; align-items: center;
  padding: 10px 12px; border-radius: 8px; cursor: pointer; transition: all 0.15s;
}
.stock-item:hover { background: rgba(212,118,58,0.06); }
.stock-item.active { background: rgba(212,118,58,0.12); }
.stock-main { display: flex; flex-direction: column; }
.stock-code { font-family: 'JetBrains Mono', monospace; font-size: 13px; font-weight: 600; color: var(--text-primary); }
.stock-name { font-size: 11px; color: var(--text-muted); margin-top: 2px; }

.chart-header { display: flex; justify-content: space-between; align-items: center; }
.stock-title { font-size: 18px; font-weight: 700; color: var(--text-primary); }
.stock-code-tag { font-family: 'JetBrains Mono', monospace; font-size: 12px; color: var(--text-muted); margin-left: 8px; font-weight: 400; }
.chart-controls { display: flex; align-items: center; }
.placeholder-text { color: var(--text-muted); }
</style>

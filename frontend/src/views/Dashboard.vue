<template>
  <div class="dashboard">
    <div class="page-header">
      <div>
        <h1>Dashboard</h1>
        <p class="subtitle">Portfolio overview and recent activity</p>
      </div>
      <el-tag :type="wsConnected ? 'success' : 'danger'" effect="dark" size="small">
        {{ wsConnected ? 'Live' : 'Offline' }}
      </el-tag>
    </div>

    <!-- Stat Cards -->
    <el-row :gutter="16" class="stat-cards">
      <el-col :span="6" v-for="card in statCards" :key="card.label">
        <div class="stat-card" :style="{ borderLeft: `3px solid ${card.color}` }">
          <div class="stat-label">{{ card.label }}</div>
          <div class="stat-value" :style="{ color: card.color }">{{ card.value }}</div>
          <div class="stat-sub" v-if="card.sub">{{ card.sub }}</div>
        </div>
      </el-col>
    </el-row>

    <el-row :gutter="16" style="margin-top: 16px">
      <!-- Equity Curve -->
      <el-col :span="16">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>Equity Curve</span>
              <el-radio-group v-model="equityPeriod" size="small">
                <el-radio-button value="1M">1M</el-radio-button>
                <el-radio-button value="3M">3M</el-radio-button>
                <el-radio-button value="ALL">ALL</el-radio-button>
              </el-radio-group>
            </div>
          </template>
          <div ref="equityChart" style="height: 320px"></div>
        </el-card>
      </el-col>

      <!-- Score Distribution -->
      <el-col :span="8">
        <el-card>
          <template #header>Grade Distribution</template>
          <div ref="gradeChart" style="height: 320px"></div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="16" style="margin-top: 16px">
      <!-- Positions -->
      <el-col :span="8">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>Positions</span>
              <span class="pnl-total" :class="totalPnl >= 0 ? 'up' : 'down'">
                {{ totalPnl >= 0 ? '+' : '' }}{{ totalPnl.toLocaleString() }}
              </span>
            </div>
          </template>
          <div class="position-list">
            <div class="position-item" v-for="p in positions" :key="p.stock_code">
              <div class="pos-info">
                <span class="pos-code">{{ p.stock_code }}</span>
                <span class="pos-name">{{ p.stock_name }}</span>
              </div>
              <div class="pos-pnl" :class="p.unrealized_pnl >= 0 ? 'up' : 'down'">
                {{ p.unrealized_pnl >= 0 ? '+' : '' }}{{ p.unrealized_pnl.toLocaleString() }}
                <span class="pos-pct">({{ p.unrealized_pnl_pct >= 0 ? '+' : '' }}{{ p.unrealized_pnl_pct }}%)</span>
              </div>
            </div>
          </div>
        </el-card>
      </el-col>

      <!-- Recent Trades -->
      <el-col :span="16">
        <el-card>
          <template #header>Recent Trades</template>
          <el-table :data="recentTrades" size="small" :row-class-name="tableRowClass">
            <el-table-column prop="executed_at" label="Time" width="160">
              <template #default="{ row }">
                <span class="mono">{{ row.executed_at?.slice(0, 16) }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="direction" label="Dir" width="70">
              <template #default="{ row }">
                <el-tag :type="row.direction === 'BUY' ? 'danger' : 'success'" size="small" effect="dark">
                  {{ row.direction }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="price" label="Price" width="100">
              <template #default="{ row }">
                <span class="mono">{{ row.price?.toFixed(2) }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="quantity" label="Qty" width="80">
              <template #default="{ row }">
                <span class="mono">{{ row.quantity }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="amount" label="Amount">
              <template #default="{ row }">
                <span class="mono">{{ (row.amount / 10000).toFixed(2) }}W</span>
              </template>
            </el-table-column>
            <el-table-column prop="signal_reason" label="Signal" show-overflow-tooltip />
          </el-table>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted, nextTick } from "vue";
import { tradeApi, portfolioApi } from "@/api";
import { useWebSocket } from "@/composables/useWebSocket";
import * as echarts from "echarts";

const { connected: wsConnected } = useWebSocket("dashboard");
const equityPeriod = ref("ALL");

const stats = ref({ totalTrades: 0, avgScore: 72.5, totalPnl: 30670, positionCount: 3 });
const recentTrades = ref<any[]>([]);
const positions = ref<any[]>([]);
const totalPnl = computed(() => positions.value.reduce((s, p) => s + p.unrealized_pnl, 0));

const equityChart = ref<HTMLElement | null>(null);
const gradeChart = ref<HTMLElement | null>(null);
let equityChartInstance: echarts.ECharts | null = null;
let gradeChartInstance: echarts.ECharts | null = null;
const onResize = () => { equityChartInstance?.resize(); gradeChartInstance?.resize(); };

const statCards = computed(() => [
  { label: "Total P&L", value: `¥${stats.value.totalPnl.toLocaleString()}`, color: stats.value.totalPnl >= 0 ? "#4a9e6b" : "#d4564a", sub: "Realized + Unrealized" },
  { label: "Total Trades", value: stats.value.totalTrades, color: "#5a8fbf", sub: "All time" },
  { label: "Avg Score", value: stats.value.avgScore.toFixed(1), color: "#8b6bb5", sub: "Across all evaluations" },
  { label: "Open Positions", value: stats.value.positionCount, color: "#e8a849", sub: "Currently held" },
]);

const tableRowClass = ({ row }: { row: any }) => row.direction === "BUY" ? "buy-row" : "sell-row";

const loadEquityChart = () => {
  if (!equityChart.value) return;
  equityChartInstance?.dispose();
  equityChartInstance = echarts.init(equityChart.value);
  const data: number[] = [];
  let eq = 1000000;
  for (let i = 0; i < 250; i++) { eq *= 1 + (Math.random() - 0.47) * 0.015; data.push(+eq.toFixed(0)); }

  equityChartInstance.setOption({
    backgroundColor: "transparent",
    tooltip: { trigger: "axis", backgroundColor: "#fff", borderColor: "#e6ddd4", textStyle: { color: "#3d2c1e" } },
    xAxis: { type: "category", data: data.map((_, i) => i), axisLine: { lineStyle: { color: "#e6ddd4" } }, axisLabel: { color: "#a89888" } },
    yAxis: { type: "value", axisLine: { show: false }, splitLine: { lineStyle: { color: "#f0e8df" } }, axisLabel: { color: "#a89888", formatter: (v: number) => (v / 10000).toFixed(0) + "W" } },
    series: [{
      type: "line", data, smooth: true, symbol: "none",
      lineStyle: { color: "#d4763a", width: 2 },
      areaStyle: { color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
        { offset: 0, color: "rgba(212,118,58,0.2)" },
        { offset: 1, color: "rgba(212,118,58,0.02)" },
      ])},
    }],
    grid: { left: 60, right: 20, top: 20, bottom: 30 },
  });
};

const loadGradeChart = () => {
  if (!gradeChart.value) return;
  gradeChartInstance?.dispose();
  gradeChartInstance = echarts.init(gradeChart.value);
  gradeChartInstance.setOption({
    backgroundColor: "transparent",
    tooltip: { trigger: "item", backgroundColor: "#fff", borderColor: "#e6ddd4", textStyle: { color: "#3d2c1e" } },
    series: [{
      type: "pie", radius: ["45%", "75%"], center: ["50%", "50%"],
      label: { color: "#7a6a5e", fontSize: 12 },
      data: [
        { value: 3, name: "A", itemStyle: { color: "#4a9e6b" } },
        { value: 8, name: "B", itemStyle: { color: "#5a8fbf" } },
        { value: 7, name: "C", itemStyle: { color: "#e8a849" } },
        { value: 4, name: "D", itemStyle: { color: "#d4763a" } },
        { value: 2, name: "F", itemStyle: { color: "#d4564a" } },
      ],
    }],
  });
};

onMounted(async () => {
  try {
    const [tradesRes, pnlRes, posRes] = await Promise.all([
      tradeApi.list({ limit: 20 }),
      portfolioApi.pnl(),
      portfolioApi.positions(),
    ]);
    recentTrades.value = tradesRes.data;
    stats.value.totalTrades = tradesRes.data.length;
    stats.value.totalPnl = pnlRes.data.total_pnl || 0;
    stats.value.positionCount = pnlRes.data.position_count || 0;
    positions.value = posRes.data;
  } catch (e) { console.error(e); }
  await nextTick();
  loadEquityChart();
  loadGradeChart();
  window.addEventListener("resize", onResize);
});

onUnmounted(() => {
  window.removeEventListener("resize", onResize);
  equityChartInstance?.dispose();
  gradeChartInstance?.dispose();
});
</script>

<style scoped>
.page-header { display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 20px; }
.page-header h1 { font-size: 24px; color: var(--text-primary); font-weight: 700; }
.subtitle { color: var(--text-muted); font-size: 13px; margin-top: 4px; }

.stat-cards .stat-card {
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  border-radius: 12px;
  padding: 20px;
  transition: transform 0.2s, box-shadow 0.2s;
}
.stat-cards .stat-card:hover { transform: translateY(-2px); box-shadow: var(--shadow-lg); }
.stat-label { font-size: 12px; color: var(--text-muted); text-transform: uppercase; letter-spacing: 0.5px; }
.stat-value { font-size: 28px; font-weight: 700; margin: 8px 0 4px; font-family: 'JetBrains Mono', monospace; }
.stat-sub { font-size: 11px; color: var(--text-muted); }

.card-header { display: flex; justify-content: space-between; align-items: center; }
.pnl-total { font-family: 'JetBrains Mono', monospace; font-weight: 600; font-size: 16px; }
.up { color: var(--accent-green); }
.down { color: var(--accent-red); }
.mono { font-family: 'JetBrains Mono', monospace; font-size: 13px; }

.position-list { display: flex; flex-direction: column; gap: 12px; }
.position-item { display: flex; justify-content: space-between; align-items: center; padding: 12px; background: rgba(212,118,58,0.03); border-radius: 8px; }
.pos-code { font-family: 'JetBrains Mono', monospace; font-weight: 600; color: var(--text-primary); margin-right: 8px; }
.pos-name { color: var(--text-secondary); font-size: 13px; }
.pos-pnl { font-family: 'JetBrains Mono', monospace; font-weight: 600; font-size: 14px; }
.pos-pct { font-size: 12px; color: var(--text-muted); margin-left: 4px; }

:deep(.buy-row) { background: rgba(212,86,74,0.04) !important; }
:deep(.sell-row) { background: rgba(74,158,107,0.04) !important; }
</style>

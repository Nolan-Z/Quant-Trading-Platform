<template>
  <div class="evaluation">
    <div class="page-header">
      <div>
        <h1>AI Evaluation</h1>
        <p class="subtitle">Deterministic scoring across 5 dimensions</p>
      </div>
    </div>

    <el-row :gutter="16">
      <!-- Evaluation List -->
      <el-col :span="7">
        <el-card class="eval-list-card">
          <template #header>
            <div class="card-header">
              <span>Evaluations</span>
              <el-tag effect="dark" size="small">{{ evaluations.length }}</el-tag>
            </div>
          </template>
          <div class="eval-list">
            <div
              v-for="e in evaluations" :key="e.id"
              class="eval-item"
              :class="{ active: selected?.id === e.id }"
              @click="selectEval(e)"
            >
              <div class="eval-left">
                <div class="eval-grade" :class="'grade-' + e.grade">{{ e.grade }}</div>
              </div>
              <div class="eval-center">
                <div class="eval-trade">Trade #{{ e.trade_id }}</div>
                <div class="eval-time">{{ e.evaluated_at?.slice(0, 10) }}</div>
              </div>
              <div class="eval-right">
                <div class="eval-score" :style="{ color: scoreColor(e.overall_score) }">{{ e.overall_score }}</div>
              </div>
            </div>
          </div>
        </el-card>
      </el-col>

      <!-- Detail Panel -->
      <el-col :span="17">
        <template v-if="selected">
          <!-- Score Overview -->
          <el-card>
            <template #header>
              <div class="card-header">
                <div>
                  <span class="detail-title">Trade #{{ selected.trade_id }}</span>
                  <el-tag :class="'grade-tag-' + selected.grade" effect="dark" size="large" style="margin-left: 12px">
                    {{ selected.grade }}
                  </el-tag>
                </div>
                <el-button type="primary" plain size="small" @click="deepAnalysis" :loading="analyzing">
                  <el-icon><MagicStick /></el-icon> Deep Analysis
                </el-button>
              </div>
            </template>

            <el-row :gutter="20">
              <!-- Radar Chart -->
              <el-col :span="10">
                <div ref="radarChart" style="height: 300px"></div>
              </el-col>

              <!-- Score Bars -->
              <el-col :span="14">
                <div class="score-bars">
                  <div class="score-row" v-for="dim in dimensions" :key="dim.key">
                    <div class="score-label">
                      <span class="score-icon">{{ dim.icon }}</span>
                      <span>{{ dim.label }}</span>
                    </div>
                    <div class="score-bar-wrap">
                      <div class="score-bar-bg">
                        <div class="score-bar-fill" :style="{ width: selected[dim.key] + '%', background: dim.color }"></div>
                      </div>
                    </div>
                    <div class="score-num" :style="{ color: scoreColor(selected[dim.key]) }">
                      {{ selected[dim.key] }}
                    </div>
                  </div>
                  <div class="score-row overall-row">
                    <div class="score-label"><span class="score-icon">🎯</span><span>Overall</span></div>
                    <div class="score-bar-wrap">
                      <div class="score-bar-bg">
                        <div class="score-bar-fill" :style="{ width: selected.overall_score + '%', background: scoreColor(selected.overall_score) }"></div>
                      </div>
                    </div>
                    <div class="score-num overall-num" :style="{ color: scoreColor(selected.overall_score) }">
                      {{ selected.overall_score }}
                    </div>
                  </div>
                </div>
              </el-col>
            </el-row>
          </el-card>

          <!-- Detail Cards -->
          <el-row :gutter="16" style="margin-top: 16px">
            <el-col :span="12">
              <el-card>
                <template #header>Technical Detail</template>
                <div class="detail-grid">
                  <div class="detail-item" v-for="(v, k) in selected.technical_detail" :key="k">
                    <span class="detail-key">{{ k }}</span>
                    <span class="detail-val mono">{{ v }}</span>
                  </div>
                </div>
              </el-card>
            </el-col>
            <el-col :span="12">
              <el-card>
                <template #header>Risk Detail</template>
                <div class="detail-grid">
                  <div class="detail-item" v-for="(v, k) in selected.risk_detail" :key="k">
                    <span class="detail-key">{{ k }}</span>
                    <span class="detail-val mono">{{ v }}</span>
                  </div>
                </div>
              </el-card>
            </el-col>
          </el-row>

          <!-- LLM Analysis -->
          <el-card v-if="selected.llm_analysis" style="margin-top: 16px">
            <template #header>
              <div class="card-header">
                <span>Deep Analysis</span>
                <el-tag effect="plain" size="small">{{ selected.llm_model }}</el-tag>
              </div>
            </template>
            <div class="llm-text">{{ selected.llm_analysis }}</div>
          </el-card>
        </template>

        <el-card v-else>
          <div class="empty-state">
            <div class="empty-icon">📊</div>
            <div class="empty-text">Select an evaluation to view details</div>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted, nextTick, watch } from "vue";
import { evaluationApi } from "@/api";
import * as echarts from "echarts";

const evaluations = ref<any[]>([]);
const selected = ref<any>(null);
const analyzing = ref(false);
const radarChart = ref<HTMLElement | null>(null);
let radar: echarts.ECharts | null = null;
const onResize = () => radar?.resize();

const dimensions = [
  { key: "technical_score", label: "Technical", icon: "📈", color: "#5a8fbf" },
  { key: "risk_score", label: "Risk", icon: "🛡️", color: "#4a9e6b" },
  { key: "behavioral_score", label: "Behavioral", icon: "🧠", color: "#8b6bb5" },
  { key: "attribution_score", label: "Attribution", icon: "📊", color: "#e8a849" },
  { key: "consistency_score", label: "Consistency", icon: "🎯", color: "#d4763a" },
];

const scoreColor = (s: number) => s >= 75 ? "#4a9e6b" : s >= 50 ? "#e8a849" : "#d4564a";

const selectEval = async (e: any) => {
  selected.value = e;
  await nextTick();
  renderRadar();
};

const renderRadar = () => {
  if (!radarChart.value || !selected.value) return;
  if (!radar) {
    radar = echarts.init(radarChart.value);
    window.addEventListener("resize", onResize);
  }
  const s = selected.value;
  radar.setOption({
    backgroundColor: "transparent",
    radar: {
      indicator: [
        { name: "Technical", max: 100 },
        { name: "Risk", max: 100 },
        { name: "Behavioral", max: 100 },
        { name: "Attribution", max: 100 },
        { name: "Consistency", max: 100 },
      ],
      shape: "polygon",
      axisName: { color: "#7a6a5e", fontSize: 11 },
      splitArea: { areaStyle: { color: ["rgba(212,118,58,0.02)", "rgba(212,118,58,0.04)"] } },
      splitLine: { lineStyle: { color: "#e6ddd4" } },
      axisLine: { lineStyle: { color: "#e6ddd4" } },
    },
    series: [{
      type: "radar",
      data: [{
        value: [s.technical_score, s.risk_score, s.behavioral_score, s.attribution_score, s.consistency_score],
        areaStyle: { color: "rgba(212,118,58,0.15)" },
        lineStyle: { color: "#d4763a", width: 2 },
        itemStyle: { color: "#d4763a" },
      }],
    }],
  });
};

const deepAnalysis = async () => {
  if (!selected.value) return;
  analyzing.value = true;
  try {
    const { data } = await evaluationApi.deepAnalysis(selected.value.trade_id);
    selected.value = { ...selected.value, ...data };
  } finally {
    analyzing.value = false;
  }
};

onMounted(async () => {
  const { data } = await evaluationApi.list();
  evaluations.value = data;
});

onUnmounted(() => {
  window.removeEventListener("resize", onResize);
  radar?.dispose();
});
</script>

<style scoped>
.page-header { display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 20px; }
.page-header h1 { font-size: 24px; color: var(--text-primary); font-weight: 700; }
.subtitle { color: var(--text-muted); font-size: 13px; margin-top: 4px; }
.card-header { display: flex; justify-content: space-between; align-items: center; }
.detail-title { font-size: 18px; font-weight: 700; color: var(--text-primary); }

.eval-list-card { height: calc(100vh - 140px); overflow: hidden; display: flex; flex-direction: column; }
.eval-list-card :deep(.el-card__body) { flex: 1; overflow-y: auto; padding: 8px !important; }
.eval-list::-webkit-scrollbar { width: 4px; }
.eval-list::-webkit-scrollbar-thumb { background: var(--border-color); border-radius: 2px; }

.eval-item {
  display: flex; align-items: center; gap: 12px;
  padding: 12px; border-radius: 10px; cursor: pointer; transition: all 0.15s; margin-bottom: 4px;
}
.eval-item:hover { background: rgba(212,118,58,0.06); }
.eval-item.active { background: rgba(212,118,58,0.12); }

.eval-grade {
  width: 36px; height: 36px; border-radius: 8px;
  display: flex; align-items: center; justify-content: center;
  font-weight: 700; font-size: 16px; font-family: 'JetBrains Mono', monospace;
}
.grade-A { background: rgba(74,158,107,0.15); color: #4a9e6b; }
.grade-B { background: rgba(90,143,191,0.15); color: #5a8fbf; }
.grade-C { background: rgba(232,168,73,0.15); color: #e8a849; }
.grade-D { background: rgba(212,118,58,0.15); color: #d4763a; }
.grade-F { background: rgba(212,86,74,0.15); color: #d4564a; }

.eval-center { flex: 1; }
.eval-trade { font-weight: 600; color: var(--text-primary); font-size: 13px; }
.eval-time { font-size: 11px; color: var(--text-muted); margin-top: 2px; }
.eval-score { font-family: 'JetBrains Mono', monospace; font-weight: 700; font-size: 18px; }

.score-bars { display: flex; flex-direction: column; gap: 16px; padding: 10px 0; }
.score-row { display: flex; align-items: center; gap: 12px; }
.score-label { width: 110px; display: flex; align-items: center; gap: 6px; font-size: 13px; color: var(--text-secondary); }
.score-icon { font-size: 16px; }
.score-bar-wrap { flex: 1; }
.score-bar-bg { height: 8px; background: #f3ede6; border-radius: 4px; overflow: hidden; }
.score-bar-fill { height: 100%; border-radius: 4px; transition: width 0.6s ease; }
.score-num { width: 45px; text-align: right; font-family: 'JetBrains Mono', monospace; font-weight: 600; font-size: 15px; }
.overall-row { padding-top: 12px; border-top: 1px solid var(--border-color); }
.overall-num { font-size: 20px; }

.detail-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
.detail-item { display: flex; justify-content: space-between; padding: 8px 12px; background: rgba(212,118,58,0.03); border-radius: 6px; }
.detail-key { font-size: 12px; color: var(--text-muted); text-transform: capitalize; }
.detail-val { font-size: 13px; color: var(--text-primary); }
.mono { font-family: 'JetBrains Mono', monospace; }

.llm-text { line-height: 1.8; color: var(--text-primary); font-size: 14px; white-space: pre-wrap; }

.empty-state { height: 400px; display: flex; flex-direction: column; align-items: center; justify-content: center; }
.empty-icon { font-size: 48px; margin-bottom: 16px; }
.empty-text { color: var(--text-muted); font-size: 15px; }

.grade-tag-A { background: #4a9e6b !important; }
.grade-tag-B { background: #5a8fbf !important; }
.grade-tag-C { background: #e8a849 !important; }
.grade-tag-D { background: #d4763a !important; }
.grade-tag-F { background: #d4564a !important; }
</style>

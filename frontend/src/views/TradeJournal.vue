<template>
  <div class="trade-journal">
    <div class="page-header">
      <div>
        <h1>Trade Journal</h1>
        <p class="subtitle">Record and review your trades</p>
      </div>
      <el-button type="primary" @click="showCreate = true">
        <el-icon><Plus /></el-icon> Record Trade
      </el-button>
    </div>

    <el-card>
      <el-table :data="trades" size="default" :row-class-name="tableRowClass">
        <el-table-column prop="executed_at" label="Time" width="170">
          <template #default="{ row }">
            <span class="mono">{{ row.executed_at?.replace('T', ' ').slice(0, 19) }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="direction" label="Dir" width="70">
          <template #default="{ row }">
            <el-tag :type="row.direction === 'BUY' ? 'danger' : 'success'" effect="dark" size="small">
              {{ row.direction }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="price" label="Price" width="100">
          <template #default="{ row }"><span class="mono">{{ row.price?.toFixed(2) }}</span></template>
        </el-table-column>
        <el-table-column prop="quantity" label="Qty" width="80">
          <template #default="{ row }"><span class="mono">{{ row.quantity }}</span></template>
        </el-table-column>
        <el-table-column prop="amount" label="Amount" width="120">
          <template #default="{ row }"><span class="mono">¥{{ (row.amount / 10000).toFixed(2) }}W</span></template>
        </el-table-column>
        <el-table-column prop="signal_reason" label="Signal" show-overflow-tooltip />
        <el-table-column label="Actions" width="100" fixed="right">
          <template #default="{ row }">
            <el-button size="small" type="primary" plain @click="evaluate(row.id)">Score</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="showCreate" title="Record Trade" width="520" :close-on-click-modal="false">
      <el-form :model="form" label-width="100px">
        <el-form-item label="Stock Code">
          <el-input v-model="form.stock_code" placeholder="600519" />
        </el-form-item>
        <el-form-item label="Direction">
          <el-segmented v-model="form.direction" :options="['BUY', 'SELL']" style="width: 100%" />
        </el-form-item>
        <el-form-item label="Price">
          <el-input-number v-model="form.price" :precision="2" :step="0.1" :min="0" style="width: 100%" />
        </el-form-item>
        <el-form-item label="Quantity">
          <el-input-number v-model="form.quantity" :step="100" :min="100" style="width: 100%" />
        </el-form-item>
        <el-form-item label="Signal">
          <el-input v-model="form.signal_reason" type="textarea" :rows="2" placeholder="Why are you making this trade?" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreate = false">Cancel</el-button>
        <el-button type="primary" @click="createTrade">Submit</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from "vue";
import { tradeApi, evaluationApi } from "@/api";
import { ElMessage } from "element-plus";

const trades = ref<any[]>([]);
const showCreate = ref(false);
const form = ref({
  stock_code: "600519", direction: "BUY", price: 1800, quantity: 100,
  signal_reason: "", executed_at: new Date().toISOString(),
});

const tableRowClass = ({ row }: { row: any }) => row.direction === "BUY" ? "buy-row" : "sell-row";

const loadTrades = async () => {
  const { data } = await tradeApi.list({ limit: 100 });
  trades.value = data;
};

const createTrade = async () => {
  await tradeApi.create(form.value);
  showCreate.value = false;
  loadTrades();
  ElMessage.success("Trade recorded & scored");
};

const evaluate = async (id: number) => {
  await evaluationApi.evaluate(id);
  ElMessage.success("Evaluation complete");
};

onMounted(loadTrades);
</script>

<style scoped>
.page-header { display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 20px; }
.page-header h1 { font-size: 24px; color: var(--text-primary); font-weight: 700; }
.subtitle { color: var(--text-muted); font-size: 13px; margin-top: 4px; }
.mono { font-family: 'JetBrains Mono', monospace; font-size: 13px; }
:deep(.buy-row) { background: rgba(212,86,74,0.04) !important; }
:deep(.sell-row) { background: rgba(74,158,107,0.04) !important; }
</style>

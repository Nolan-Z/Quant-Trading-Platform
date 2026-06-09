<template>
  <div class="strategy">
    <div class="page-header">
      <div>
        <h1>Strategy</h1>
        <p class="subtitle">Create and manage trading strategies</p>
      </div>
      <el-button type="primary" @click="openCreate">
        <el-icon><Plus /></el-icon> New Strategy
      </el-button>
    </div>

    <el-row :gutter="16">
      <el-col :span="16">
        <el-card>
          <el-table :data="strategies" size="default">
            <el-table-column prop="id" label="ID" width="60" />
            <el-table-column prop="name" label="Name" min-width="150">
              <template #default="{ row }">
                <span style="font-weight: 600; color: var(--text-primary)">{{ row.name }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="strategy_type" label="Type" width="140">
              <template #default="{ row }">
                <el-tag effect="plain" size="small">{{ row.strategy_type }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="status" label="Status" width="100">
              <template #default="{ row }">
                <el-tag :type="row.status === 'active' ? 'success' : 'info'" effect="dark" size="small">
                  {{ row.status }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="current_version" label="Ver" width="60" />
            <el-table-column prop="created_at" label="Created" width="170">
              <template #default="{ row }"><span class="mono">{{ row.created_at?.slice(0, 16) }}</span></template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>

      <el-col :span="8">
        <el-card>
          <template #header>Strategy Types</template>
          <div class="type-list">
            <div class="type-item" v-for="t in strategyTypes" :key="t.type">
              <div class="type-name">{{ t.name }}</div>
              <div class="type-desc">{{ t.description }}</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-dialog v-model="showCreate" title="New Strategy" width="600" :close-on-click-modal="false">
      <el-form :model="form" label-width="140px">
        <el-form-item label="Name">
          <el-input v-model="form.name" placeholder="My MA Cross Strategy" />
        </el-form-item>
        <el-form-item label="Type">
          <el-select v-model="form.strategy_type" @change="onTypeChange" style="width: 100%">
            <el-option v-for="t in strategyTypes" :key="t.type" :label="t.name" :value="t.type">
              <div style="padding: 4px 0">
                <div style="font-weight: 600; color: var(--text-primary)">{{ t.name }}</div>
                <div style="font-size: 11px; color: var(--text-muted)">{{ t.description }}</div>
              </div>
            </el-option>
          </el-select>
        </el-form-item>
        <el-form-item label="Description">
          <el-input v-model="form.description" type="textarea" :rows="2" />
        </el-form-item>
        <el-divider>Parameters</el-divider>
        <template v-if="selectedType?.default_params">
          <el-form-item v-for="(val, key) in selectedType.default_params" :key="key" :label="String(key)">
            <el-input-number v-if="typeof val === 'number'" v-model="form.params[key]" :step="Number.isInteger(val) ? 1 : 0.1" style="width: 100%" />
            <el-switch v-else-if="typeof val === 'boolean'" v-model="form.params[key]" />
            <el-input v-else v-model="form.params[key]" />
          </el-form-item>
        </template>
      </el-form>
      <template #footer>
        <el-button @click="showCreate = false">Cancel</el-button>
        <el-button type="primary" @click="createStrategy">Create</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from "vue";
import { strategyApi } from "@/api";

const strategies = ref<any[]>([]);
const strategyTypes = ref<any[]>([]);
const showCreate = ref(false);
const selectedType = ref<any>(null);
const form = ref({ name: "", strategy_type: "", description: "", params: {} as Record<string, any>, param_schema: {} });

const openCreate = async () => {
  const { data } = await strategyApi.getTypes();
  strategyTypes.value = data;
  showCreate.value = true;
};

const onTypeChange = (type: string) => {
  selectedType.value = strategyTypes.value.find((t) => t.type === type);
  if (selectedType.value?.default_params) form.value.params = { ...selectedType.value.default_params };
};

const loadStrategies = async () => { const { data } = await strategyApi.list(); strategies.value = data; };
const createStrategy = async () => { await strategyApi.create(form.value); showCreate.value = false; loadStrategies(); };

onMounted(loadStrategies);
</script>

<style scoped>
.page-header { display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 20px; }
.page-header h1 { font-size: 24px; color: var(--text-primary); font-weight: 700; }
.subtitle { color: var(--text-muted); font-size: 13px; margin-top: 4px; }
.mono { font-family: 'JetBrains Mono', monospace; font-size: 13px; }
.type-list { display: flex; flex-direction: column; gap: 16px; }
.type-item { padding: 14px; background: rgba(212,118,58,0.03); border-radius: 8px; border: 1px solid var(--border-color); }
.type-name { font-weight: 600; color: var(--text-primary); margin-bottom: 4px; }
.type-desc { font-size: 12px; color: var(--text-muted); line-height: 1.5; }
</style>

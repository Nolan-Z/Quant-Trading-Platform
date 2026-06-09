<template>
  <el-config-provider :locale="zhCn">
    <el-container class="app-container">
      <el-aside :width="isCollapsed ? '64px' : '220px'" class="app-aside">
        <div class="logo" @click="isCollapsed = !isCollapsed">
          <span v-if="!isCollapsed" class="logo-text">QuantX</span>
          <span v-else class="logo-icon">Q</span>
        </div>
        <el-menu
          :default-active="route.path"
          :collapse="isCollapsed"
          router
          background-color="transparent"
          text-color="#8c7a6b"
          active-text-color="#d4763a"
          :collapse-transition="false"
        >
          <el-menu-item index="/">
            <el-icon><DataBoard /></el-icon>
            <template #title>Dashboard</template>
          </el-menu-item>
          <el-menu-item index="/market">
            <el-icon><TrendCharts /></el-icon>
            <template #title>Market</template>
          </el-menu-item>
          <el-menu-item index="/strategy">
            <el-icon><SetUp /></el-icon>
            <template #title>Strategy</template>
          </el-menu-item>
          <el-menu-item index="/backtest">
            <el-icon><Histogram /></el-icon>
            <template #title>Backtest</template>
          </el-menu-item>
          <el-menu-item index="/trades">
            <el-icon><List /></el-icon>
            <template #title>Trade Journal</template>
          </el-menu-item>
          <el-menu-item index="/evaluation">
            <el-icon><MagicStick /></el-icon>
            <template #title>AI Evaluation</template>
          </el-menu-item>
        </el-menu>
      </el-aside>
      <el-main class="app-main">
        <router-view v-slot="{ Component }">
          <transition name="fade" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </el-main>
    </el-container>
  </el-config-provider>
</template>

<script setup lang="ts">
import { ref } from "vue";
import { useRoute } from "vue-router";
import zhCn from "element-plus/es/locale/lang/zh-cn";

const route = useRoute();
const isCollapsed = ref(false);
</script>

<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

:root {
  --bg-primary: #faf7f4;
  --bg-secondary: #f3ede6;
  --bg-card: #ffffff;
  --bg-card-hover: #fefcfa;
  --bg-sidebar: linear-gradient(180deg, #f5ebe0 0%, #eddcd2 100%);
  --border-color: #e6ddd4;
  --border-light: #f0e8df;
  --text-primary: #3d2c1e;
  --text-secondary: #7a6a5e;
  --text-muted: #a89888;
  --accent-orange: #d4763a;
  --accent-amber: #e8a849;
  --accent-green: #4a9e6b;
  --accent-red: #d4564a;
  --accent-blue: #5a8fbf;
  --accent-purple: #8b6bb5;
  --shadow: 0 1px 3px rgba(60,40,20,0.06), 0 1px 2px rgba(60,40,20,0.04);
  --shadow-md: 0 4px 12px rgba(60,40,20,0.08);
  --shadow-lg: 0 8px 24px rgba(60,40,20,0.1);
}

* { margin: 0; padding: 0; box-sizing: border-box; }
html, body, #app { height: 100%; font-family: 'Inter', -apple-system, sans-serif; background: var(--bg-primary); }

/* Element Plus warm overrides */
.el-card {
  background: var(--bg-card) !important;
  border: 1px solid var(--border-color) !important;
  border-radius: 14px !important;
  box-shadow: var(--shadow) !important;
}
.el-card__header {
  border-bottom: 1px solid var(--border-light) !important;
  color: var(--text-primary) !important;
  font-weight: 600 !important;
  padding: 16px 20px !important;
}
.el-card__body { padding: 20px !important; }

.el-table { border-radius: 10px; overflow: hidden; }
.el-table th.el-table__cell {
  font-weight: 600 !important; font-size: 11px !important;
  text-transform: uppercase; letter-spacing: 0.5px;
  color: var(--text-secondary) !important;
  background: #faf5ef !important;
}
.el-table td.el-table__cell { color: var(--text-primary) !important; border-color: var(--border-light) !important; }

.el-tag { border: none !important; font-weight: 500 !important; border-radius: 6px !important; }
.el-tag--success { background: rgba(74,158,107,0.1) !important; color: var(--accent-green) !important; }
.el-tag--danger { background: rgba(212,86,74,0.1) !important; color: var(--accent-red) !important; }
.el-tag--warning { background: rgba(216,144,58,0.1) !important; color: var(--accent-amber) !important; }
.el-tag--info { background: rgba(122,106,94,0.08) !important; color: var(--text-secondary) !important; }

.el-button--primary { background: var(--accent-orange) !important; border-color: var(--accent-orange) !important; border-radius: 8px !important; }
.el-button--primary:hover { background: #c06830 !important; }
.el-button.is-plain { border-radius: 8px !important; }

.el-input__wrapper, .el-select__wrapper, .el-textarea__inner {
  background: #fefcf9 !important;
  border-color: var(--border-color) !important;
  box-shadow: none !important;
  border-radius: 8px !important;
  color: var(--text-primary) !important;
}
.el-input__inner, .el-select__input { color: var(--text-primary) !important; }
.el-input__wrapper:focus-within, .el-select__wrapper:focus-within {
  border-color: var(--accent-orange) !important;
  box-shadow: 0 0 0 2px rgba(212,118,58,0.12) !important;
}

.el-dialog { background: var(--bg-card) !important; border: 1px solid var(--border-color) !important; border-radius: 14px !important; box-shadow: var(--shadow-lg) !important; }
.el-dialog__title { color: var(--text-primary) !important; font-weight: 600 !important; }
.el-descriptions__label { color: var(--text-secondary) !important; }
.el-descriptions__content { color: var(--text-primary) !important; }
.el-progress__text { color: var(--text-primary) !important; }
.el-divider { border-color: var(--border-light) !important; }
.el-form-item__label { color: var(--text-secondary) !important; font-weight: 500 !important; }

.el-radio-button__inner {
  background: #fefcf9 !important; border-color: var(--border-color) !important;
  color: var(--text-secondary) !important; border-radius: 0 !important;
}
.el-radio-button__original-radio:checked + .el-radio-button__inner {
  background: var(--accent-orange) !important; border-color: var(--accent-orange) !important; color: #fff !important;
}
.el-radio-group { border-radius: 8px; overflow: hidden; }

.el-menu { border-right: none !important; }
.el-menu-item {
  border-radius: 8px !important; margin: 2px 8px !important;
  height: 44px !important; line-height: 44px !important;
}
.el-menu-item.is-active { background: rgba(212,118,58,0.1) !important; color: var(--accent-orange) !important; }
.el-menu-item:hover { background: rgba(212,118,58,0.06) !important; }

.el-checkbox-button__inner { background: #fefcf9 !important; border-color: var(--border-color) !important; color: var(--text-secondary) !important; }
.el-checkbox-button.is-checked .el-checkbox-button__inner { background: var(--accent-orange) !important; border-color: var(--accent-orange) !important; color: #fff !important; }

.el-segmented { --el-segmented-bg-color: var(--bg-secondary); --el-segmented-item-selected-bg: var(--accent-orange); --el-segmented-item-selected-color: #fff; }
</style>

<style scoped>
.app-container { height: 100vh; background: var(--bg-primary); }
.app-aside {
  background: var(--bg-sidebar);
  border-right: 1px solid var(--border-color);
  transition: width 0.3s;
  overflow: hidden;
}
.logo {
  height: 56px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  border-bottom: 1px solid var(--border-color);
}
.logo-text {
  font-size: 22px;
  font-weight: 700;
  background: linear-gradient(135deg, #d4763a, #e8a849);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  letter-spacing: 1px;
}
.logo-icon {
  font-size: 24px;
  font-weight: 700;
  color: var(--accent-orange);
}
.app-main {
  background: var(--bg-primary);
  padding: 20px;
  overflow-y: auto;
}
.fade-enter-active, .fade-leave-active { transition: opacity 0.2s ease; }
.fade-enter-from, .fade-leave-to { opacity: 0; }
</style>

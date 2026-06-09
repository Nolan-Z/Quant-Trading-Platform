import { createRouter, createWebHistory } from "vue-router";

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: "/", name: "Dashboard", component: () => import("@/views/Dashboard.vue") },
    { path: "/market", name: "Market", component: () => import("@/views/Market.vue") },
    { path: "/strategy", name: "Strategy", component: () => import("@/views/Strategy.vue") },
    { path: "/backtest", name: "Backtest", component: () => import("@/views/Backtest.vue") },
    { path: "/trades", name: "Trades", component: () => import("@/views/TradeJournal.vue") },
    { path: "/evaluation", name: "Evaluation", component: () => import("@/views/Evaluation.vue") },
  ],
});

export default router;

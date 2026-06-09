import { defineStore } from "pinia";
import { ref } from "vue";
import { tradeApi } from "@/api";

export const useTradeStore = defineStore("trade", () => {
  const trades = ref<any[]>([]);
  const loading = ref(false);

  async function fetchTrades(limit = 100) {
    loading.value = true;
    try {
      const { data } = await tradeApi.list({ limit });
      trades.value = data;
    } finally {
      loading.value = false;
    }
  }

  async function createTrade(form: any) {
    await tradeApi.create(form);
    await fetchTrades();
  }

  return { trades, loading, fetchTrades, createTrade };
});

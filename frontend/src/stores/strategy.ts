import { defineStore } from "pinia";
import { ref } from "vue";
import { strategyApi } from "@/api";

export const useStrategyStore = defineStore("strategy", () => {
  const strategies = ref<any[]>([]);
  const strategyTypes = ref<any[]>([]);
  const loading = ref(false);

  async function fetchStrategies() {
    loading.value = true;
    try {
      const { data } = await strategyApi.list();
      strategies.value = data;
    } finally {
      loading.value = false;
    }
  }

  async function fetchTypes() {
    const { data } = await strategyApi.getTypes();
    strategyTypes.value = data;
  }

  async function createStrategy(form: any) {
    await strategyApi.create(form);
    await fetchStrategies();
  }

  return { strategies, strategyTypes, loading, fetchStrategies, fetchTypes, createStrategy };
});

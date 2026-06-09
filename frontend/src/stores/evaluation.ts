import { defineStore } from "pinia";
import { ref } from "vue";
import { evaluationApi } from "@/api";

export const useEvaluationStore = defineStore("evaluation", () => {
  const evaluations = ref<any[]>([]);
  const loading = ref(false);

  async function fetchEvaluations() {
    loading.value = true;
    try {
      const { data } = await evaluationApi.list();
      evaluations.value = data;
    } finally {
      loading.value = false;
    }
  }

  async function deepAnalysis(tradeId: number) {
    const { data } = await evaluationApi.deepAnalysis(tradeId);
    return data;
  }

  return { evaluations, loading, fetchEvaluations, deepAnalysis };
});

<template>
  <div class="dashboard-page">
    <h2>仪表盘</h2>
    <div class="loading" v-if="!adminStore.overview && !error">加载中...</div>
    <template v-else>
      <!-- Stats row -->
      <div class="stats-row">
        <StatCard label="总工单数" :value="adminStore.overview?.total_tickets || 0" />
        <StatCard label="自动处理率" :value="formatPercent(adminStore.overview?.auto_resolution_rate)" sub="AI完全解决占比" />
        <StatCard label="节省工时(h)" :value="formatHours(adminStore.overview?.time_saved_hours)" sub="累计节省人工时间" />
        <StatCard label="效率提升" :value="formatPercent(adminStore.overview?.efficiency_gain_pct)" />
        <StatCard label="重复率" :value="formatPercent(adminStore.repeatRate?.repeat_rate)" sub="24h内同类型重复" />
      </div>

      <!-- Charts row -->
      <div class="charts-row">
        <div class="card">
          <CategoryPieChart title="问题分类分布" :data="adminStore.categories" />
        </div>
        <div class="card">
          <ComplexityBarChart title="复杂度分布" :data="adminStore.complexity" />
        </div>
      </div>
      <div class="charts-row">
        <div class="card">
          <TrendLineChart title="近7天趋势" :data="adminStore.trend" />
        </div>
      </div>
    </template>
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { useAdminStore } from '../../stores/admin'
import StatCard from '../../components/admin/StatCard.vue'
import CategoryPieChart from '../../components/admin/CategoryPieChart.vue'
import ComplexityBarChart from '../../components/admin/ComplexityBarChart.vue'
import TrendLineChart from '../../components/admin/TrendLineChart.vue'

const adminStore = useAdminStore()
const error = ref(false)

function formatPercent(v) {
  if (v == null) return '--'
  return Number(v).toFixed(1) + '%'
}
function formatHours(v) {
  if (v == null) return '--'
  return Number(v).toFixed(1)
}

onMounted(async () => {
  try { await adminStore.fetchDashboard() } catch { error.value = true }
})
</script>

<style scoped>
.dashboard-page { padding: 0 20px; }
.dashboard-page h2 { margin-bottom: 20px; }
.stats-row {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 16px;
  margin-bottom: 20px;
}
.charts-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
  margin-bottom: 20px;
}
@media (max-width: 1000px) {
  .stats-row { grid-template-columns: repeat(3, 1fr); }
  .charts-row { grid-template-columns: 1fr; }
}
</style>

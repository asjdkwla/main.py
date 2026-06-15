<template>
  <div class="chart-wrapper">
    <h4 class="chart-title">{{ title }}</h4>
    <div ref="chartRef" style="width:100%;height:300px;"></div>
  </div>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue'
import * as echarts from 'echarts'

const props = defineProps({
  title: { type: String, default: '复杂度分布' },
  data: { type: Array, default: () => [] },
})

const chartRef = ref(null)
let chart = null

function render() {
  if (!chartRef.value) return
  if (!chart) chart = echarts.init(chartRef.value)
  const names = props.data.map(d => d.complexity || d.name || '')
  const values = props.data.map(d => d.count || d.value || 0)
  chart.setOption({
    tooltip: { trigger: 'axis' },
    xAxis: { type: 'category', data: names },
    yAxis: { type: 'value' },
    grid: { left: 40, right: 20, top: 20, bottom: 30 },
    series: [{
      type: 'bar',
      data: values,
      itemStyle: { borderRadius: [4, 4, 0, 0], color: '#4f46e5' },
    }],
  })
}

onMounted(render)
watch(() => props.data, render, { deep: true })
</script>

<style scoped>
.chart-wrapper { padding: 16px; }
.chart-title { font-size: 14px; color: var(--gray-700); margin-bottom: 8px; }
</style>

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
  title: { type: String, default: '趋势' },
  data: { type: Array, default: () => [] },
})

const chartRef = ref(null)
let chart = null

function render() {
  if (!chartRef.value) return
  if (!chart) chart = echarts.init(chartRef.value)
  const dates = props.data.map(d => d.date || d.name || '')
  const values = props.data.map(d => d.count || d.value || 0)
  chart.setOption({
    tooltip: { trigger: 'axis' },
    xAxis: { type: 'category', data: dates },
    yAxis: { type: 'value' },
    grid: { left: 40, right: 20, top: 20, bottom: 30 },
    series: [{
      type: 'line',
      data: values,
      smooth: true,
      lineStyle: { color: '#4f46e5' },
      itemStyle: { color: '#4f46e5' },
      areaStyle: { color: 'rgba(79,70,229,.1)' },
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

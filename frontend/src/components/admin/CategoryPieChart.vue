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
  title: { type: String, default: '问题分类分布' },
  data: { type: Array, default: () => [] },
})

const chartRef = ref(null)
let chart = null

function render() {
  if (!chartRef.value) return
  if (!chart) chart = echarts.init(chartRef.value)
  const names = props.data.map(d => d.category || d.name || '')
  const values = props.data.map(d => d.count || d.value || 0)
  chart.setOption({
    tooltip: { trigger: 'item', formatter: '{b}: {c} ({d}%)' },
    legend: { bottom: 0, textStyle: { fontSize: 11 } },
    series: [{
      type: 'pie',
      radius: ['45%', '70%'],
      center: ['50%', '45%'],
      data: names.map((n, i) => ({ name: n, value: values[i] })),
      label: { formatter: '{b}\n{d}%' },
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

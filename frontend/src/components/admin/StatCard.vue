<template>
  <div class="stat-card card">
    <div class="stat-label">{{ label }}</div>
    <div class="stat-value">{{ value }}</div>
    <div class="stat-sub" v-if="sub">{{ sub }}</div>
  </div>
</template>

<script setup>
defineProps({
  label: { type: String, required: true },
  value: { required: true },
  sub: { type: String, default: '' },
})
</script>

<style scoped>
.stat-card { text-align: center; }
.stat-label { font-size: 13px; color: var(--gray-500); margin-bottom: 8px; }
.stat-value { font-size: 28px; font-weight: 700; color: var(--primary); }
.stat-sub { font-size: 12px; color: var(--gray-500); margin-top: 4px; }
</style>

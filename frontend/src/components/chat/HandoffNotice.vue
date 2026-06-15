<template>
  <div class="handoff-notice" v-if="visible">
    <div class="notice-content">
      <span class="notice-icon">🔄</span>
      <span>已为您转接人工客服，请稍候。您可以继续在此界面收发消息。</span>
    </div>
  </div>
</template>

<script setup>
defineProps({ visible: { type: Boolean, default: false } })
</script>

<style scoped>
.handoff-notice {
  background: #fef3c7;
  border: 1px solid #fcd34d;
  border-radius: var(--radius);
  padding: 10px 16px;
  margin: 0 16px 8px;
}
.notice-content {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
  color: #92400e;
}
.notice-icon { font-size: 18px; }
</style>

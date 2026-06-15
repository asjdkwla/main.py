<template>
  <div class="feedback-panel">
    <div class="panel-toolbar">
      <h4>反馈对比记录</h4>
      <button class="btn-primary btn-sm" @click="$emit('evaluate')" :disabled="evaluating">
        {{ evaluating ? '评估中...' : '批量评估' }}
      </button>
    </div>
    <table class="data-table" v-if="items.length">
      <thead>
        <tr>
          <th>工单ID</th>
          <th>分类</th>
          <th>准确性</th>
          <th>完整性</th>
          <th>友好度</th>
          <th>效率</th>
          <th>时间</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="f in items" :key="f.id" @click="$emit('select', f)" class="clickable">
          <td>{{ f.ticket_id?.slice(0, 8) }}</td>
          <td>{{ f.category || '-' }}</td>
          <td>{{ formatScore(f.scores?.accuracy) }}</td>
          <td>{{ formatScore(f.scores?.completeness) }}</td>
          <td>{{ formatScore(f.scores?.friendliness) }}</td>
          <td>{{ formatScore(f.scores?.efficiency) }}</td>
          <td>{{ formatDate(f.created_at) }}</td>
        </tr>
      </tbody>
    </table>
    <div class="empty-state" v-else>暂无反馈数据</div>
  </div>
</template>

<script setup>
defineProps({
  items: { type: Array, default: () => [] },
  evaluating: { type: Boolean, default: false },
})
defineEmits(['select', 'evaluate'])

function formatScore(s) {
  if (s == null) return '-'
  return typeof s === 'number' ? s.toFixed(1) : s
}
function formatDate(d) {
  return d ? new Date(d).toLocaleDateString('zh-CN') : ''
}
</script>

<style scoped>
.feedback-panel { overflow-x: auto; }
.panel-toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 12px;
}
.panel-toolbar h4 { font-size: 15px; }
.btn-sm { font-size: 12px; padding: 4px 12px; }
.data-table { width: 100%; border-collapse: collapse; font-size: 13px; }
.data-table th, .data-table td { padding: 10px 12px; text-align: left; border-bottom: 1px solid var(--gray-100); }
.data-table th { color: var(--gray-500); font-weight: 500; font-size: 12px; }
.clickable { cursor: pointer; }
.clickable:hover { background: var(--gray-50); }
</style>

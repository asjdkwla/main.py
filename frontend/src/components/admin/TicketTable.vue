<template>
  <div class="ticket-table-wrap">
    <table class="data-table" v-if="tickets.length">
      <thead>
        <tr>
          <th>工单ID</th>
          <th>分类</th>
          <th>复杂度</th>
          <th>状态</th>
          <th>情感</th>
          <th>负责人</th>
          <th>时间</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="t in tickets" :key="t.id" @click="$emit('select', t)" class="clickable">
          <td>{{ t.id?.slice(0, 8) }}</td>
          <td><span class="badge" :class="catBadge(t.category)">{{ t.category || '-' }}</span></td>
          <td><span class="badge" :class="compBadge(t.complexity)">{{ t.complexity || '-' }}</span></td>
          <td>{{ t.status }}</td>
          <td>{{ t.sentiment || '-' }}</td>
          <td>{{ t.assigned_agent_id || '-' }}</td>
          <td>{{ formatDate(t.created_at) }}</td>
        </tr>
      </tbody>
    </table>
    <div class="empty-state" v-else>暂无工单数据</div>
  </div>
</template>

<script setup>
defineProps({ tickets: { type: Array, default: () => [] } })
defineEmits(['select'])

function catBadge(c) {
  const m = { refund: 'badge-danger', logistics: 'badge-primary', account: 'badge-warning', complaint: 'badge-danger' }
  return m[c] || 'badge-primary'
}
function compBadge(c) {
  return c === 'tier3' ? 'badge-danger' : c === 'tier2' ? 'badge-warning' : 'badge-success'
}
function formatDate(d) {
  return d ? new Date(d).toLocaleDateString('zh-CN') : ''
}
</script>

<style scoped>
.ticket-table-wrap { overflow-x: auto; }
.data-table { width: 100%; border-collapse: collapse; font-size: 13px; }
.data-table th, .data-table td { padding: 10px 12px; text-align: left; border-bottom: 1px solid var(--gray-100); }
.data-table th { color: var(--gray-500); font-weight: 500; font-size: 12px; }
.clickable { cursor: pointer; }
.clickable:hover { background: var(--gray-50); }
</style>

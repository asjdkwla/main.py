<template>
  <div class="ticket-list">
    <div class="list-tabs">
      <button
        v-for="tab in tabs"
        :key="tab.key"
        :class="{ active: activeTab === tab.key }"
        @click="$emit('tabChange', tab.key)"
      >
        {{ tab.label }} <span class="tab-count">{{ tab.count }}</span>
      </button>
    </div>
    <div class="loading" v-if="loading">加载中...</div>
    <div class="empty-state" v-else-if="!tickets.length">暂无工单</div>
    <div
      v-for="ticket in tickets"
      :key="ticket.id"
      class="ticket-item"
      :class="{ selected: selectedId === ticket.id }"
      @click="$emit('select', ticket)"
    >
      <div class="ticket-top">
        <span class="ticket-category">
          <span class="badge" :class="categoryBadge(ticket.category)">{{ ticket.category || 'other' }}</span>
        </span>
        <span class="badge" :class="complexityBadge(ticket.complexity)">{{ ticket.complexity || 'tier1' }}</span>
      </div>
      <div class="ticket-summary">{{ ticket.subject || '无主题' }}</div>
      <div class="ticket-meta">
        <span>{{ ticket.status }}</span>
        <span>{{ formatTime(ticket.created_at) }}</span>
      </div>
    </div>
  </div>
</template>

<script setup>
defineProps({
  tickets: { type: Array, default: () => [] },
  loading: { type: Boolean, default: false },
  selectedId: { type: String, default: '' },
  activeTab: { type: String, default: 'pending' },
  tabs: { type: Array, default: () => [{ key: 'pending', label: '待处理', count: 0 }] },
})

defineEmits(['select', 'tabChange'])

function categoryBadge(cat) {
  const map = { refund: 'badge-danger', logistics: 'badge-primary', account: 'badge-warning', complaint: 'badge-danger' }
  return map[cat] || 'badge-primary'
}

function complexityBadge(comp) {
  return comp === 'tier3' ? 'badge-danger' : comp === 'tier2' ? 'badge-warning' : 'badge-success'
}

function formatTime(ts) {
  if (!ts) return ''
  return new Date(ts).toLocaleString('zh-CN', { month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit' })
}
</script>

<style scoped>
.ticket-list { border-right: 1px solid var(--gray-200); overflow-y: auto; }
.list-tabs {
  display: flex;
  border-bottom: 1px solid var(--gray-200);
}
.list-tabs button {
  flex: 1;
  background: none;
  border-radius: 0;
  padding: 10px 8px;
  font-size: 13px;
  color: var(--gray-500);
}
.list-tabs button.active {
  color: var(--primary);
  border-bottom: 2px solid var(--primary);
}
.tab-count { font-size: 11px; color: var(--gray-500); }
.ticket-item {
  padding: 12px 16px;
  border-bottom: 1px solid var(--gray-100);
  cursor: pointer;
  transition: background .15s;
}
.ticket-item:hover { background: var(--gray-50); }
.ticket-item.selected { background: var(--primary-bg); }
.ticket-top {
  display: flex;
  justify-content: space-between;
  margin-bottom: 6px;
}
.ticket-summary {
  font-size: 14px;
  color: var(--gray-900);
  margin-bottom: 6px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.ticket-meta {
  display: flex;
  justify-content: space-between;
  font-size: 12px;
  color: var(--gray-500);
}
</style>

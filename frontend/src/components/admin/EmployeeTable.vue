<template>
  <div class="emp-table-wrap">
    <div class="table-toolbar">
      <h4>员工列表</h4>
      <button class="btn-primary" @click="$emit('add')">+ 新增员工</button>
    </div>
    <table class="data-table" v-if="employees.length">
      <thead>
        <tr>
          <th>工号</th>
          <th>姓名</th>
          <th>角色</th>
          <th>状态</th>
          <th>当前负载</th>
          <th>操作</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="e in employees" :key="e.id">
          <td>{{ e.id }}</td>
          <td>{{ e.name }}</td>
          <td><span class="badge" :class="e.role === 'admin' ? 'badge-danger' : 'badge-primary'">{{ e.role }}</span></td>
          <td>
            <span class="status-dot" :class="e.status || 'offline'"></span>
            {{ e.status }}
          </td>
          <td>{{ e.current_load || 0 }} / {{ e.max_load || 5 }}</td>
          <td class="action-cell">
            <button class="btn-outline btn-xs" @click="$emit('edit', e)">编辑</button>
            <button class="btn-danger btn-xs" @click="$emit('delete', e)">删除</button>
          </td>
        </tr>
      </tbody>
    </table>
    <div class="empty-state" v-else>暂无员工数据</div>
  </div>
</template>

<script setup>
defineProps({ employees: { type: Array, default: () => [] } })
defineEmits(['add', 'edit', 'delete'])
</script>

<style scoped>
.emp-table-wrap { overflow-x: auto; }
.table-toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 12px;
}
.table-toolbar h4 { font-size: 15px; }
.data-table { width: 100%; border-collapse: collapse; font-size: 13px; }
.data-table th, .data-table td { padding: 10px 12px; text-align: left; border-bottom: 1px solid var(--gray-100); }
.data-table th { color: var(--gray-500); font-weight: 500; font-size: 12px; }
.status-dot {
  display: inline-block;
  width: 6px; height: 6px;
  border-radius: 50%;
  margin-right: 4px;
}
.status-dot.online { background: var(--success); }
.status-dot.busy { background: var(--warning); }
.status-dot.offline { background: var(--gray-300); }
.action-cell { display: flex; gap: 6px; }
.btn-xs { font-size: 12px; padding: 3px 8px; }
</style>

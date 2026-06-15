<template>
  <div class="tickets-page">
    <h2>工单管理</h2>
    <!-- Filters -->
    <div class="filters-row">
      <select v-model="filterStatus" @change="fetch">
        <option value="">全部状态</option>
        <option value="pending">待处理</option>
        <option value="in_progress">处理中</option>
        <option value="resolved">已解决</option>
        <option value="closed">已关闭</option>
      </select>
      <select v-model="filterCategory" @change="fetch">
        <option value="">全部分类</option>
        <option value="refund">退款</option>
        <option value="logistics">物流</option>
        <option value="account">账号</option>
        <option value="complaint">投诉</option>
        <option value="product">商品</option>
        <option value="invoice">发票</option>
        <option value="other">其他</option>
      </select>
      <select v-model="filterComplexity" @change="fetch">
        <option value="">全部复杂度</option>
        <option value="tier1">简单</option>
        <option value="tier2">中等</option>
        <option value="tier3">复杂</option>
      </select>
      <button class="btn-outline" @click="fetch">刷新</button>
    </div>

    <div class="card" style="padding:0;">
      <TicketTable :tickets="adminStore.tickets" @select="onSelect" />
    </div>

    <!-- Assign modal -->
    <div class="modal-overlay" v-if="showAssign" @click.self="showAssign = false">
      <div class="modal card">
        <h4>派单</h4>
        <p>工单: {{ selectedTicket?.id?.slice(0, 8) }}</p>
        <div class="form-group">
          <label>分配给员工（工号）</label>
          <input v-model="assignAgentId" placeholder="输入员工工号" />
        </div>
        <div class="modal-actions">
          <button class="btn-outline" @click="showAssign = false">取消</button>
          <button class="btn-primary" @click="doAssign">确认派单</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useAdminStore } from '../../stores/admin'
import TicketTable from '../../components/admin/TicketTable.vue'

const adminStore = useAdminStore()
const filterStatus = ref('')
const filterCategory = ref('')
const filterComplexity = ref('')
const selectedTicket = ref(null)
const assignAgentId = ref('')
const showAssign = ref(false)

async function fetch() {
  await adminStore.fetchTickets({
    status: filterStatus.value || undefined,
    category: filterCategory.value || undefined,
    complexity: filterComplexity.value || undefined,
  })
}

function onSelect(ticket) {
  selectedTicket.value = ticket
  showAssign.value = true
}

async function doAssign() {
  if (!selectedTicket.value || !assignAgentId.value) return
  await adminStore.doAssign(selectedTicket.value.id, assignAgentId.value)
  showAssign.value = false
  assignAgentId.value = ''
  await fetch()
}

onMounted(fetch)
</script>

<style scoped>
.tickets-page h2 { margin-bottom: 16px; }
.filters-row {
  display: flex;
  gap: 10px;
  margin-bottom: 16px;
}
.form-group { margin-bottom: 12px; }
.form-group label { display: block; font-size: 13px; color: var(--gray-700); margin-bottom: 4px; }
.form-group input { width: 100%; }
.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0,0,0,.3);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 100;
}
.modal { width: 400px; }
.modal h4 { margin-bottom: 12px; }
.modal p { font-size: 13px; color: var(--gray-500); margin-bottom: 12px; }
.modal-actions { display: flex; justify-content: flex-end; gap: 8px; }
</style>

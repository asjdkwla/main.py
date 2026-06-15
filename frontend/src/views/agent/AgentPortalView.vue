<template>
  <div class="agent-page">
    <!-- Left: Ticket list -->
    <div class="ticket-panel card">
      <div class="panel-header">
        <h3>工单中心</h3>
        <div class="status-toggle">
          <span class="status-dot" :class="me?.status || 'offline'"></span>
          <select v-model="currentStatus" @change="changeStatus">
            <option value="online">在线</option>
            <option value="busy">忙碌</option>
            <option value="offline">离线</option>
          </select>
        </div>
      </div>
      <TicketList
        :tickets="activeTab === 'queue' ? agentStore.queueTickets : agentStore.myTickets"
        :loading="loading"
        :selectedId="selectedTicketId"
        :activeTab="activeTab"
        :tabs="tabs"
        @select="onSelectTicket"
        @tabChange="switchTab"
      />
    </div>

    <!-- Right: Chat area -->
    <div class="chat-panel card">
      <template v-if="!selectedTicketId">
        <div class="empty-state">
          <p>选择一个工单以查看对话记录并回复</p>
        </div>
      </template>
      <template v-else>
        <div class="ticket-header">
          <div>
            <span class="badge" :class="categoryBadge(currentTicket?.category)">{{ currentTicket?.category }}</span>
            <span style="margin-left:8px;font-size:14px;font-weight:500;">{{ currentTicket?.subject || '工单详情' }}</span>
          </div>
          <div class="ticket-actions">
            <button v-if="activeTab === 'queue'" class="btn-primary btn-sm" @click="doClaim">添加至我的工单</button>
            <button v-if="activeTab === 'mine'" class="btn-success btn-sm" @click="doResolve">已解决</button>
          </div>
        </div>
        <ChatWindow
          :messages="agentStore.currentTicketMessages"
          :streaming="false"
          :partialContent="''"
          :error="''"
          empty-message="暂无对话记录"
          :agentView="true"
        />
        <ChatInput
          :disabled="activeTab === 'queue'"
          :sending="sending"
          :showHandoff="false"
          :handoffActive="false"
          :placeholder="activeTab === 'queue' ? '请先「添加至我的工单」后再回复' : '输入回复发送给客户...'"
          @send="doReply"
        />
      </template>
    </div>

    <!-- Transfer dialog -->
    <div class="modal-overlay" v-if="showTransfer" @click.self="showTransfer = false">
      <div class="modal card">
        <h4>转给其他员工</h4>
        <input v-model="transferId" placeholder="输入员工工号" />
        <div class="modal-actions">
          <button class="btn-outline" @click="showTransfer = false">取消</button>
          <button class="btn-primary" @click="doTransfer">确认转交</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAgentStore } from '../../stores/agent'
import TicketList from '../../components/agent/TicketList.vue'
import ChatWindow from '../../components/chat/ChatWindow.vue'
import ChatInput from '../../components/chat/ChatInput.vue'

const router = useRouter()
const agentStore = useAgentStore()

const activeTab = ref('mine')
const selectedTicketId = ref('')
const sending = ref(false)
const loading = ref(false)
const showTransfer = ref(false)
const transferId = ref('')
const currentStatus = ref('online')
let dispatchTimer = null

const me = computed(() => agentStore.employee)

const tabs = computed(() => [
  { key: 'mine', label: '我的工单', count: agentStore.myTickets.length },
  { key: 'queue', label: '待抢工单', count: agentStore.queueTickets.length },
])

const currentTicket = computed(() => agentStore.currentTicket)

async function switchTab(key) {
  activeTab.value = key
  loading.value = true
  if (key === 'queue') {
    await agentStore.fetchQueue()
  } else {
    await agentStore.fetchMyTickets()
  }
  loading.value = false
}

async function onSelectTicket(ticket) {
  selectedTicketId.value = ticket.id
  await agentStore.fetchTicketDetail(ticket.id)
}

async function doReply(message) {
  if (!selectedTicketId.value) return
  sending.value = true
  try {
    await agentStore.reply(selectedTicketId.value, message)
  } catch (e) {
    console.error('Reply failed:', e)
  } finally {
    sending.value = false
  }
}

async function doClaim() {
  if (!selectedTicketId.value) return
  await agentStore.claim(selectedTicketId.value)
  selectedTicketId.value = ''
  agentStore.currentTicket = null
  agentStore.currentTicketMessages = []
  await agentStore.fetchQueue()
  await agentStore.fetchMyTickets()
}

async function doResolve() {
  if (!selectedTicketId.value) return
  await agentStore.resolve(selectedTicketId.value)
  selectedTicketId.value = ''
  agentStore.currentTicket = null
  agentStore.currentTicketMessages = []
  await agentStore.fetchMyTickets()
  await agentStore.fetchQueue()
}

function categoryBadge(cat) {
  const map = { refund: 'badge-danger', logistics: 'badge-primary', account: 'badge-warning', complaint: 'badge-danger' }
  return map[cat] || 'badge-primary'
}

// Auto status management
watch(() => agentStore.myTickets.length, async (len) => {
  if (len >= 5 && currentStatus.value !== 'busy') {
    currentStatus.value = 'busy'
    await agentStore.setStatus('busy')
  } else if (len < 5 && currentStatus.value === 'busy') {
    currentStatus.value = 'online'
    await agentStore.setStatus('online')
  }
})

// Auto-dispatch: periodically try to claim queue tickets if online and not busy
async function tryDispatch() {
  if (currentStatus.value !== 'online') return
  try {
    await agentStore.fetchQueue()
    await agentStore.fetchMyTickets()
    if (agentStore.queueTickets.length > 0 && agentStore.myTickets.length < 5) {
      // Auto-claim one ticket
      const ticket = agentStore.queueTickets[0]
      await agentStore.claim(ticket.id)
      await agentStore.fetchQueue()
      await agentStore.fetchMyTickets()
    }
  } catch { /* ignore dispatch errors */ }
}

onMounted(async () => {
  await agentStore.fetchMe()
  await agentStore.fetchMyTickets()
  await agentStore.fetchQueue()
  currentStatus.value = agentStore.employee?.status || 'online'
  // Auto-dispatch on mount
  await tryDispatch()
  // Poll for auto-dispatch every 15 seconds
  dispatchTimer = setInterval(tryDispatch, 15000)
})

onUnmounted(() => {
  if (dispatchTimer) clearInterval(dispatchTimer)
})
</script>

<style scoped>
.agent-page {
  display: flex;
  gap: 16px;
  height: calc(100vh - 96px);
}
.ticket-panel {
  width: 320px;
  flex-shrink: 0;
  padding: 0;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}
.panel-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 14px 16px;
  border-bottom: 1px solid var(--gray-200);
}
.panel-header h3 { font-size: 15px; }
.status-toggle {
  display: flex;
  align-items: center;
  gap: 6px;
}
.status-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
}
.status-dot.online { background: var(--success); }
.status-dot.busy { background: var(--warning); }
.status-dot.offline { background: var(--gray-300); }
.status-toggle select {
  font-size: 12px;
  padding: 2px 6px;
  border: none;
  background: none;
}
.chat-panel {
  flex: 1;
  padding: 0;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}
.ticket-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 16px;
  border-bottom: 1px solid var(--gray-200);
}
.ticket-actions { display: flex; gap: 8px; }
.btn-sm { font-size: 12px; padding: 4px 10px; }
.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0,0,0,.3);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 100;
}
.modal { width: 360px; }
.modal h4 { margin-bottom: 12px; }
.modal input { width: 100%; margin-bottom: 12px; }
.modal-actions { display: flex; justify-content: flex-end; gap: 8px; }
</style>

<template>
  <div class="ticket-detail-page">
    <div class="chat-container card">
      <div class="ticket-top-bar">
        <router-link to="/agent/portal" class="back-link">← 返回工单列表</router-link>
        <div class="ticket-info" v-if="agentStore.currentTicket">
          <span class="badge" :class="catBadge(agentStore.currentTicket.category)">{{ agentStore.currentTicket.category }}</span>
          <span style="margin-left:8px;font-weight:500;">{{ agentStore.currentTicket.subject || '工单详情' }}</span>
        </div>
        <div class="ticket-top-actions">
          <button class="btn-success btn-sm" @click="doResolve">已解决</button>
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
        :disabled="agentStore.currentTicket?.assigned_agent_id !== agentStore.employee?.id"
        :sending="sending"
        :showHandoff="false"
        :handoffActive="false"
        :placeholder="agentStore.currentTicket?.assigned_agent_id === agentStore.employee?.id ? '输入回复发送给客户...' : '此工单尚未分配给您，无法回复'"
        @send="doReply"
      />
    </div>

    <!-- Transfer modal -->
    <div class="modal-overlay" v-if="showTransfer" @click.self="showTransfer = false">
      <div class="modal card">
        <h4>转给其他员工</h4>
        <input v-model="transferId" placeholder="输入员工工号" style="width:100%;margin-bottom:12px;" />
        <div class="modal-actions">
          <button class="btn-outline" @click="showTransfer = false">取消</button>
          <button class="btn-primary" @click="doTransfer">确认转交</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAgentStore } from '../../stores/agent'
import ChatWindow from '../../components/chat/ChatWindow.vue'
import ChatInput from '../../components/chat/ChatInput.vue'

const route = useRoute()
const router = useRouter()
const agentStore = useAgentStore()

const sending = ref(false)
const showTransfer = ref(false)
const transferId = ref('')

async function doReply(message) {
  const ticketId = route.params.id
  sending.value = true
  try {
    await agentStore.reply(ticketId, message)
  } catch (e) {
    console.error('Reply failed:', e)
  } finally {
    sending.value = false
  }
}

async function doResolve() {
  const ticketId = route.params.id
  await agentStore.resolve(ticketId)
  router.push('/agent/portal')
}

async function doTransfer() {
  const ticketId = route.params.id
  if (!transferId.value) return
  await agentStore.transfer(ticketId, transferId.value)
  showTransfer.value = false
  router.push('/agent/portal')
}

function catBadge(c) {
  const m = { refund: 'badge-danger', logistics: 'badge-primary', account: 'badge-warning', complaint: 'badge-danger' }
  return m[c] || 'badge-primary'
}

onMounted(() => {
  agentStore.fetchTicketDetail(route.params.id)
})
</script>

<style scoped>
.ticket-detail-page {
  max-width: 800px;
  margin: 0 auto;
  height: calc(100vh - 96px);
}
.chat-container {
  display: flex;
  flex-direction: column;
  height: 100%;
  padding: 0;
  overflow: hidden;
}
.ticket-top-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 16px;
  border-bottom: 1px solid var(--gray-200);
}
.back-link { font-size: 13px; }
.ticket-info { display: flex; align-items: center; }
.ticket-top-actions { display: flex; gap: 8px; }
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
.modal-actions { display: flex; justify-content: flex-end; gap: 8px; }
</style>

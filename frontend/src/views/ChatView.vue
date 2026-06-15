<template>
  <div class="chat-page">
    <div class="chat-container card">
      <div class="chat-header">
        <h2>AI 智能客服</h2>
        <button class="btn-outline btn-new" @click="chatStore.resetChat()">新会话</button>
      </div>
      <HandoffNotice :visible="chatStore.handoffActive" />
      <ChatWindow
        :messages="chatStore.messages"
        :streaming="chatStore.streaming"
        :partialContent="chatStore.partialContent"
        :error="chatStore.error"
      />
      <ChatInput
        :disabled="!chatStore.sessionId"
        :sending="chatStore.streaming"
        :handoffActive="chatStore.handoffActive"
        @send="chatStore.sendMessage"
        @handoff="chatStore.requestHandoff"
      />
    </div>
  </div>
</template>

<script setup>
import { onMounted } from 'vue'
import { useChatStore } from '../stores/chat'
import ChatWindow from '../components/chat/ChatWindow.vue'
import ChatInput from '../components/chat/ChatInput.vue'
import HandoffNotice from '../components/chat/HandoffNotice.vue'

const chatStore = useChatStore()

onMounted(() => {
  chatStore.initSession()
})
</script>

<style scoped>
.chat-page {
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
.chat-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 14px 20px;
  border-bottom: 1px solid var(--gray-200);
}
.chat-header h2 {
  font-size: 16px;
  color: var(--gray-900);
}
.btn-new {
  font-size: 12px;
  padding: 4px 12px;
}
</style>

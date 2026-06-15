<template>
  <div class="chat-window" ref="scrollContainer">
    <div class="messages-list" v-if="messages.length > 0">
      <MessageBubble
        v-for="(msg, idx) in messages"
        :key="idx"
        :msg="msg"
        :agentView="agentView"
      />
      <!-- Streaming partial message -->
      <MessageBubble
        v-if="streaming && partialContent"
        :msg="{ role: 'assistant', content: partialContent, streaming: true }"
        :agentView="agentView"
      />
    </div>
    <div class="empty-state" v-else-if="!streaming">
      <p>{{ emptyMessage }}</p>
    </div>
    <div v-if="error" class="error-banner">{{ error }}</div>
  </div>
</template>

<script setup>
import { ref, watch, nextTick } from 'vue'
import MessageBubble from './MessageBubble.vue'

const props = defineProps({
  messages: { type: Array, default: () => [] },
  streaming: { type: Boolean, default: false },
  partialContent: { type: String, default: '' },
  error: { type: String, default: '' },
  emptyMessage: { type: String, default: '👋 您好！有什么可以帮助您的？' },
  agentView: { type: Boolean, default: false },
})

const scrollContainer = ref(null)

function scrollBottom() {
  nextTick(() => {
    const el = scrollContainer.value
    if (el) el.scrollTop = el.scrollHeight
  })
}

watch(() => props.messages.length, scrollBottom)
watch(() => props.partialContent, scrollBottom)
</script>

<style scoped>
.chat-window {
  flex: 1;
  overflow-y: auto;
  background: var(--gray-50);
}
.messages-list {
  padding: 8px 0;
}
.error-banner {
  background: #fee2e2;
  color: #dc2626;
  padding: 8px 16px;
  font-size: 13px;
  text-align: center;
}
</style>

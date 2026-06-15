<template>
  <div class="message-bubble" :class="[`role-${role}`, { streaming: msg.streaming, 'agent-view': agentView }]">
    <div class="msg-avatar">
      <span v-if="role === 'user'">{{ agentView ? '客' : '我' }}</span>
      <span v-else-if="role === 'agent'">{{ msg.agent_name || '人工' }}</span>
      <span v-else>AI</span>
    </div>
    <div class="msg-body">
      <div class="msg-sender">
        <template v-if="role === 'user'">{{ agentView ? '客户' : '您' }}</template>
        <template v-else-if="role === 'agent'">{{ msg.agent_name || '人工客服' }}</template>
        <template v-else>智能客服</template>
      </div>
      <div class="msg-content" v-html="renderedContent"></div>
      <div class="msg-time" v-if="msg.timestamp">{{ formatTime(msg.timestamp) }}</div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { marked } from 'marked'

marked.setOptions({ breaks: true, gfm: true })

const props = defineProps({
  msg: { type: Object, required: true },
  agentView: { type: Boolean, default: false },
})

const role = computed(() => props.msg.role)
const renderedContent = computed(() => marked.parse(props.msg.content || ''))

function formatTime(ts) {
  return new Date(ts).toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
}
</script>

<style scoped>
.message-bubble {
  display: flex;
  gap: 10px;
  padding: 12px 16px;
  animation: fadeIn .2s;
}
.message-bubble.role-user {
  flex-direction: row-reverse;
}
/* Agent view: swap sides — customer on left, agent on right */
.agent-view.role-user {
  flex-direction: row;
}
.agent-view.role-agent {
  flex-direction: row-reverse;
}
.agent-view.role-agent .msg-body {
  background: var(--primary);
  color: #fff;
}
.agent-view.role-agent .msg-sender { color: rgba(255,255,255,.7); }
.agent-view.role-agent .msg-time { color: rgba(255,255,255,.6); }
.agent-view.role-assistant {
  flex-direction: row-reverse;
}
.agent-view.role-assistant .msg-body {
  background: var(--primary);
  color: #fff;
}
.agent-view.role-assistant .msg-sender { color: rgba(255,255,255,.7); }
.agent-view.role-assistant .msg-time { color: rgba(255,255,255,.6); }
.agent-view.role-user .msg-body {
  background: #fff;
  color: inherit;
}
.agent-view.role-user .msg-sender { color: var(--gray-500); }
.msg-avatar {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  font-weight: 600;
  flex-shrink: 0;
}
.role-user .msg-avatar { background: var(--primary-bg); color: var(--primary); }
.role-assistant .msg-avatar { background: #d1fae5; color: #059669; }
.role-agent .msg-avatar { background: #fef3c7; color: #d97706; }
.role-system .msg-avatar { background: var(--gray-100); color: var(--gray-500); }

.msg-body {
  max-width: 70%;
  background: #fff;
  border-radius: var(--radius);
  padding: 10px 14px;
  box-shadow: var(--shadow);
}
.role-user .msg-body {
  background: var(--primary);
  color: #fff;
}
.msg-sender {
  font-size: 12px;
  color: var(--gray-500);
  margin-bottom: 4px;
}
.role-user .msg-sender { color: rgba(255,255,255,.7); }
.msg-content {
  font-size: 14px;
  line-height: 1.6;
  word-break: break-word;
}
.msg-content :deep(p) { margin: 4px 0; }
.msg-content :deep(pre) {
  background: var(--gray-900);
  color: #fff;
  padding: 8px 12px;
  border-radius: 4px;
  overflow-x: auto;
  font-size: 13px;
}
.msg-content :deep(code) {
  background: var(--gray-100);
  padding: 1px 4px;
  border-radius: 3px;
  font-size: 13px;
}
.msg-content :deep(pre code) { background: none; padding: 0; }
.msg-time {
  font-size: 11px;
  color: var(--gray-500);
  margin-top: 4px;
}
.role-user .msg-time { color: rgba(255,255,255,.6); }
.streaming .msg-content::after {
  content: '▊';
  animation: blink 1s infinite;
}
@keyframes blink { 50% { opacity: 0; } }
@keyframes fadeIn { from { opacity: 0; transform: translateY(8px); } to { opacity: 1; transform: translateY(0); } }
</style>

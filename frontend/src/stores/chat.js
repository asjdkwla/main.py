import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { createSession, streamChat, getChatHistory, handoffRequest } from '../api/chat'

export const useChatStore = defineStore('chat', () => {
  const sessionId = ref('')
  const messages = ref([])
  const streaming = ref(false)
  const partialContent = ref('')
  const handoffActive = ref(false)
  const error = ref('')

  const conversationId = ref('')

  async function initSession() {
    if (sessionId.value) return
    // Check localStorage
    const saved = localStorage.getItem('chat_session_id')
    if (saved) {
      sessionId.value = saved
      try {
        const { data } = await getChatHistory(saved)
        messages.value = data.history || []
        handoffActive.value = data.handoff_active || false
        if (handoffActive.value) startPolling()
        return
      } catch {
        sessionId.value = ''
      }
    }
    const { data } = await createSession()
    sessionId.value = data.session_id
    localStorage.setItem('chat_session_id', data.session_id)
  }

  function addUserMessage(text) {
    messages.value.push({
      role: 'user',
      content: text,
      timestamp: new Date().toISOString(),
    })
  }

  function addAssistantMessage(text) {
    messages.value.push({
      role: 'assistant',
      content: text,
      timestamp: new Date().toISOString(),
    })
  }

  function addAgentMessage(text, agentName) {
    messages.value.push({
      role: 'agent',
      content: text,
      agent_name: agentName,
      timestamp: new Date().toISOString(),
    })
  }

  async function sendMessage(message) {
    if (!sessionId.value || streaming.value) return
    addUserMessage(message)
    streaming.value = true
    partialContent.value = ''
    error.value = ''

    try {
      await streamChat(
        sessionId.value,
        message,
        (event) => {
          if (event.type === 'thinking') {
            // Show thinking status in UI (optional enhancement)
          } else if (event.type === 'message') {
            // AI response message — has 'tier' field; agent messages have 'agent_name'
            if (event.tier) {
              addAssistantMessage(event.content)
            } else if (event.agent_name) {
              addAgentMessage(event.content, event.agent_name)
            } else {
              addAssistantMessage(event.content)
            }
            partialContent.value = ''
            streaming.value = false
          } else if (event.type === 'done') {
            if (partialContent.value) {
              addAssistantMessage(partialContent.value)
              partialContent.value = ''
            }
            streaming.value = false
          } else if (event.type === 'handoff') {
            handoffActive.value = true
            partialContent.value = ''
            streaming.value = false
          } else if (event.type === 'error') {
            error.value = event.message || '服务异常'
            streaming.value = false
          }
        },
        (err) => {
          error.value = '网络连接失败'
          streaming.value = false
        },
        () => {
          streaming.value = false
        },
      )
    } catch (e) {
      error.value = '发送失败'
      streaming.value = false
    }
  }

  let pollTimer = null

  async function requestHandoff() {
    if (!sessionId.value) return
    try {
      await handoffRequest(sessionId.value)
      handoffActive.value = true
      // Start polling for agent messages
      startPolling()
    } catch {
      error.value = '转人工失败'
    }
  }

  async function pollMessages() {
    if (!sessionId.value || !handoffActive.value) return
    try {
      const { data } = await getChatHistory(sessionId.value)
      const history = data.history || []
      // Only add new agent messages that aren't already in our list
      const latestTs = messages.value.length
        ? Math.max(...messages.value.map(m => new Date(m.timestamp || 0).getTime()))
        : 0
      for (const msg of history) {
        const msgTs = new Date(msg.timestamp || 0).getTime()
        if (msg.role === 'agent' && msgTs > latestTs) {
          messages.value.push(msg)
        }
      }
    } catch { /* ignore poll errors */ }
  }

  function startPolling() {
    if (pollTimer) return
    pollTimer = setInterval(pollMessages, 3000)  // Poll every 3 seconds
  }

  function stopPolling() {
    if (pollTimer) {
      clearInterval(pollTimer)
      pollTimer = null
    }
  }

  function resetChat() {
    stopPolling()
    sessionId.value = ''
    messages.value = []
    partialContent.value = ''
    handoffActive.value = false
    error.value = ''
    localStorage.removeItem('chat_session_id')
    initSession()
  }

  return {
    sessionId,
    messages,
    streaming,
    partialContent,
    handoffActive,
    error,
    conversationId,
    initSession,
    sendMessage,
    requestHandoff,
    resetChat,
  }
})

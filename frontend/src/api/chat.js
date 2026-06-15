import api from './index'

export function createSession() {
  return api.post('/chat/session')
}

export function streamChat(sessionId, message, onEvent, onError, onDone) {
  const token = localStorage.getItem('token') || ''
  return fetch('/api/chat/stream', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      Authorization: `Bearer ${token}`,
    },
    body: JSON.stringify({ session_id: sessionId, message }),
  }).then(async (res) => {
    const reader = res.body.getReader()
    const decoder = new TextDecoder()
    let buffer = ''
    let currentEvent = ''
    while (true) {
      const { done, value } = await reader.read()
      if (done) break
      buffer += decoder.decode(value, { stream: true })
      const lines = buffer.split('\n')
      buffer = lines.pop() || ''
      for (const line of lines) {
        if (line.startsWith('event: ')) {
          currentEvent = line.slice(7).trim()
        } else if (line.startsWith('data: ')) {
          try {
            const data = JSON.parse(line.slice(6))
            data.type = currentEvent || data.type || ''
            currentEvent = ''
            onEvent(data)
          } catch { /* skip parse errors */ }
        }
      }
    }
    onDone?.()
  }).catch(onError)
}

export function getChatHistory(sessionId) {
  return api.get(`/chat/history/${sessionId}`)
}

export function handoffRequest(sessionId) {
  return api.post('/chat/handoff', { session_id: sessionId })
}

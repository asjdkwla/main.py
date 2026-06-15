import api from './index'

export function agentLogin(employeeId, password) {
  return api.post('/agent/login', { employee_id: employeeId, password })
}

export function getAgentMe() {
  return api.get('/agent/me')
}

export function getMyTickets(status) {
  return api.get('/agent/tickets', { params: { status } })
}

export function getTicketQueue() {
  return api.get('/agent/tickets/queue')
}

export function claimTicket(ticketId) {
  return api.post(`/agent/tickets/${ticketId}/claim`)
}

export function getTicketDetail(ticketId) {
  return api.get(`/agent/tickets/${ticketId}`)
}

export function submitReply(ticketId, message) {
  return api.post(`/agent/tickets/${ticketId}/reply`, { message })
}

export function resolveTicket(ticketId) {
  return api.patch(`/agent/tickets/${ticketId}/resolve`)
}

export function transferTicket(ticketId, targetAgentId) {
  return api.patch(`/agent/tickets/${ticketId}/transfer`, { target_agent_id: targetAgentId })
}

export function updateAgentStatus(status) {
  return api.patch('/agent/status', { status })
}

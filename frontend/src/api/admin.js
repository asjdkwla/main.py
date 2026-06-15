import api from './index'

// Dashboard
export function getDashboardOverview() {
  return api.get('/admin/analytics/overview')
}
export function getCategoryDistribution(days) {
  return api.get('/admin/analytics/categories', { params: { days } })
}
export function getComplexityDistribution(days) {
  return api.get('/admin/analytics/complexity', { params: { days } })
}
export function getTrend(days) {
  return api.get('/admin/analytics/trend', { params: { days } })
}
export function getRepeatRate() {
  return api.get('/admin/analytics/repeat-rate')
}

// Tickets
export function getAdminTickets(params) {
  return api.get('/admin/tickets', { params })
}
export function getAdminTicketDetail(ticketId) {
  return api.get(`/admin/tickets/${ticketId}`)
}
export function assignTicket(ticketId, agentId) {
  return api.patch(`/admin/tickets/${ticketId}/assign`, null, { params: { agent_id: agentId } })
}

// Employees
export function getEmployees() {
  return api.get('/admin/employees')
}
export function createEmployee(data) {
  return api.post('/admin/employees', data)
}
export function getEmployee(id) {
  return api.get(`/admin/employees/${id}`)
}
export function updateEmployee(id, data) {
  return api.patch(`/admin/employees/${id}`, data)
}
export function deleteEmployee(id) {
  return api.delete(`/admin/employees/${id}`)
}

// Feedback
export function getFeedbackList(limit, offset) {
  return api.get('/admin/feedback/list', { params: { limit, offset } })
}
export function getFeedbackDetail(id) {
  return api.get(`/admin/feedback/${id}`)
}
export function evaluateFeedback() {
  return api.post('/admin/feedback/evaluate')
}
export function getFeedbackReport() {
  return api.get('/admin/feedback/report')
}

// Knowledge
export function getKnowledgeList() {
  return api.get('/admin/knowledge/list')
}
export function uploadKnowledge(file) {
  const form = new FormData()
  form.append('file', file)
  return api.post('/admin/knowledge/upload', form)
}
export function deleteKnowledge(id) {
  return api.delete(`/admin/knowledge/${id}`)
}
export function reindexKnowledge() {
  return api.post('/admin/knowledge/reindex')
}
export function getKnowledgeGaps() {
  return api.get('/admin/knowledge/gaps')
}

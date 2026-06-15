import { defineStore } from 'pinia'
import { ref } from 'vue'
import {
  agentLogin, getAgentMe, getMyTickets, getTicketQueue,
  claimTicket, getTicketDetail, submitReply, resolveTicket, transferTicket, updateAgentStatus,
} from '../api/agent'

export const useAgentStore = defineStore('agent', () => {
  const employee = ref(null)
  const myTickets = ref([])
  const queueTickets = ref([])
  const currentTicket = ref(null)
  const currentTicketMessages = ref([])
  const loading = ref(false)

  async function login(employeeId, password) {
    const { data } = await agentLogin(employeeId, password)
    localStorage.setItem('token', data.access_token)
    localStorage.setItem('role', data.employee.role)
    localStorage.setItem('employee_name', data.employee.name)
    localStorage.setItem('employee_id', data.employee.id)
    employee.value = data.employee
    // Set online on login
    await updateAgentStatus('online')
    employee.value.status = 'online'
  }

  async function logout() {
    try { await updateAgentStatus('offline') } catch { /* ignore */ }
    employee.value = null
    localStorage.removeItem('token')
    localStorage.removeItem('role')
    localStorage.removeItem('employee_name')
    localStorage.removeItem('employee_id')
  }

  async function fetchMe() {
    const { data } = await getAgentMe()
    employee.value = data
    localStorage.setItem('role', data.role)
    localStorage.setItem('employee_name', data.name)
  }

  async function fetchMyTickets(status) {
    const { data } = await getMyTickets(status)
    myTickets.value = data.tickets || []
  }

  async function fetchQueue() {
    const { data } = await getTicketQueue()
    queueTickets.value = data.tickets || []
  }

  async function claim(ticketId) {
    await claimTicket(ticketId)
    await fetchQueue()
    await fetchMyTickets()
  }

  let pollTimer = null

  async function fetchTicketDetail(ticketId) {
    loading.value = true
    const { data } = await getTicketDetail(ticketId)
    currentTicket.value = data.ticket
    currentTicketMessages.value = data.messages || []
    loading.value = false
    // Start polling for new user messages
    startDetailPolling(ticketId)
  }

  async function pollTicketDetail(ticketId) {
    try {
      const { data } = await getTicketDetail(ticketId)
      const latest = data.messages || []
      const latestTs = currentTicketMessages.value.length
        ? Math.max(...currentTicketMessages.value.map(m => new Date(m.timestamp || 0).getTime()))
        : 0
      for (const msg of latest) {
        const msgTs = new Date(msg.timestamp || 0).getTime()
        if (msgTs > latestTs) {
          currentTicketMessages.value.push(msg)
        }
      }
    } catch { /* ignore */ }
  }

  function startDetailPolling(ticketId) {
    stopDetailPolling()
    pollTimer = setInterval(() => pollTicketDetail(ticketId), 3000)
  }

  function stopDetailPolling() {
    if (pollTimer) {
      clearInterval(pollTimer)
      pollTimer = null
    }
  }

  async function reply(ticketId, message) {
    const { data } = await submitReply(ticketId, message)
    currentTicketMessages.value.push({
      role: 'agent',
      content: message,
      agent_name: employee.value?.name,
      timestamp: new Date().toISOString(),
    })
    return data
  }

  async function reloadTicketDetail(ticketId) {
    const { data } = await getTicketDetail(ticketId)
    currentTicket.value = data.ticket
    currentTicketMessages.value = data.messages || []
  }

  async function resolve(ticketId) {
    await resolveTicket(ticketId)
    myTickets.value = myTickets.value.filter(t => t.id !== ticketId)
    queueTickets.value = queueTickets.value.filter(t => t.id !== ticketId)
    await fetchMyTickets()
    await fetchQueue()
  }

  async function transfer(ticketId, targetAgentId) {
    await transferTicket(ticketId, targetAgentId)
    myTickets.value = myTickets.value.filter(t => t.id !== ticketId)
    queueTickets.value = queueTickets.value.filter(t => t.id !== ticketId)
    await fetchMyTickets()
    await fetchQueue()
  }

  async function setStatus(status) {
    await updateAgentStatus(status)
    if (employee.value) employee.value.status = status
  }

  return {
    employee, myTickets, queueTickets, currentTicket, currentTicketMessages, loading,
    login, logout, fetchMe, fetchMyTickets, fetchQueue, claim, fetchTicketDetail, reply, resolve, transfer, setStatus,
  }
})

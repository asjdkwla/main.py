import { defineStore } from 'pinia'
import { ref } from 'vue'
import {
  getDashboardOverview, getCategoryDistribution, getComplexityDistribution, getTrend, getRepeatRate,
  getAdminTickets, getAdminTicketDetail, assignTicket,
  getEmployees, createEmployee, updateEmployee, deleteEmployee,
  getFeedbackList, getFeedbackDetail, evaluateFeedback, getFeedbackReport,
  getKnowledgeList, uploadKnowledge, deleteKnowledge, reindexKnowledge, getKnowledgeGaps,
} from '../api/admin'

export const useAdminStore = defineStore('admin', () => {
  const overview = ref(null)
  const categories = ref([])
  const complexity = ref([])
  const trend = ref([])
  const repeatRate = ref(null)

  async function fetchDashboard(days = 30) {
    const [ov, cat, comp, tr, rr] = await Promise.all([
      getDashboardOverview(),
      getCategoryDistribution(days),
      getComplexityDistribution(days),
      getTrend(7),
      getRepeatRate(),
    ])
    overview.value = ov.data
    categories.value = cat.data
    complexity.value = comp.data
    trend.value = tr.data
    const data = rr.data
    // repeat-rate returns a list; pick the category with highest rate
    if (Array.isArray(data) && data.length > 0) {
      const max = data.reduce((a, b) => (b.repeat_rate > a.repeat_rate ? b : a), data[0])
      repeatRate.value = { repeat_rate: max.repeat_rate }
    } else {
      repeatRate.value = { repeat_rate: 0 }
    }
  }

  // Tickets
  const tickets = ref([])
  const currentTicket = ref(null)

  async function fetchTickets(params = {}) {
    const { data } = await getAdminTickets(params)
    tickets.value = data.tickets || []
  }

  async function fetchTicketDetail(ticketId) {
    const { data } = await getAdminTicketDetail(ticketId)
    currentTicket.value = data.ticket
  }

  async function doAssign(ticketId, agentId) {
    await assignTicket(ticketId, agentId)
    await fetchTickets()
  }

  // Employees
  const employees = ref([])

  async function fetchEmployees() {
    const { data } = await getEmployees()
    employees.value = data || []
  }

  async function doCreateEmployee(emp) {
    await createEmployee(emp)
    await fetchEmployees()
  }

  async function doUpdateEmployee(id, emp) {
    await updateEmployee(id, emp)
    await fetchEmployees()
  }

  async function doDeleteEmployee(id) {
    await deleteEmployee(id)
    await fetchEmployees()
  }

  // Feedback
  const feedbackList = ref([])
  const feedbackDetail = ref(null)
  const feedbackReport = ref(null)

  async function fetchFeedbackList(limit = 50, offset = 0) {
    const { data } = await getFeedbackList(limit, offset)
    feedbackList.value = data.feedback || []
  }

  async function fetchFeedbackDetail(id) {
    const { data } = await getFeedbackDetail(id)
    feedbackDetail.value = data
  }

  async function doEvaluate() {
    const { data } = await evaluateFeedback()
    return data
  }

  async function fetchFeedbackReport() {
    const { data } = await getFeedbackReport()
    feedbackReport.value = data.weak_categories
  }

  // Knowledge
  const knowledgeList = ref([])
  const knowledgeGaps = ref([])

  async function fetchKnowledgeList() {
    const { data } = await getKnowledgeList()
    knowledgeList.value = data.documents || []
  }

  async function doUploadKnowledge(file) {
    await uploadKnowledge(file)
    await fetchKnowledgeList()
  }

  async function doDeleteKnowledge(id) {
    await deleteKnowledge(id)
    await fetchKnowledgeList()
  }

  async function doReindex() {
    await reindexKnowledge()
  }

  async function fetchKnowledgeGaps() {
    const { data } = await getKnowledgeGaps()
    knowledgeGaps.value = data.gaps || []
  }

  return {
    overview, categories, complexity, trend, repeatRate,
    tickets, currentTicket,
    employees,
    feedbackList, feedbackDetail, feedbackReport,
    knowledgeList, knowledgeGaps,
    fetchDashboard, fetchTickets, fetchTicketDetail, doAssign,
    fetchEmployees, doCreateEmployee, doUpdateEmployee, doDeleteEmployee,
    fetchFeedbackList, fetchFeedbackDetail, doEvaluate, fetchFeedbackReport,
    fetchKnowledgeList, doUploadKnowledge, doDeleteKnowledge, doReindex, fetchKnowledgeGaps,
  }
})

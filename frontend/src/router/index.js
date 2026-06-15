import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/',
    redirect: '/chat',
  },
  {
    path: '/chat',
    name: 'chat',
    component: () => import('../views/ChatView.vue'),
  },
  {
    path: '/login',
    name: 'login',
    component: () => import('../views/LoginView.vue'),
  },
  {
    path: '/agent',
    redirect: '/agent/portal',
  },
  {
    path: '/agent/portal',
    name: 'agent-portal',
    component: () => import('../views/agent/AgentPortalView.vue'),
    meta: { requiresAuth: true },
  },
  {
    path: '/agent/ticket/:id',
    name: 'agent-ticket',
    component: () => import('../views/agent/TicketDetailView.vue'),
    meta: { requiresAuth: true },
  },
  {
    path: '/admin',
    component: () => import('../components/AdminLayout.vue'),
    meta: { requiresAuth: true, requiresAdmin: true },
    children: [
      { path: '', redirect: '/admin/dashboard' },
      { path: 'dashboard', name: 'admin-dashboard', component: () => import('../views/admin/DashboardView.vue') },
      { path: 'tickets', name: 'admin-tickets', component: () => import('../views/admin/TicketQueueView.vue') },
      { path: 'employees', name: 'admin-employees', component: () => import('../views/admin/EmployeeManageView.vue') },
      { path: 'feedback', name: 'admin-feedback', component: () => import('../views/admin/FeedbackView.vue') },
      { path: 'knowledge', name: 'admin-knowledge', component: () => import('../views/admin/KnowledgeView.vue') },
    ],
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.beforeEach((to) => {
  if (to.meta.requiresAuth) {
    const token = localStorage.getItem('token')
    if (!token) return { name: 'login', query: { redirect: to.fullPath } }
    if (to.meta.requiresAdmin) {
      const role = localStorage.getItem('role')
      if (role !== 'admin') return { name: 'agent-portal' }
    }
  }
})

export default router

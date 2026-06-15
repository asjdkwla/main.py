<template>
  <div class="admin-layout">
    <aside class="admin-sidebar">
      <div class="sidebar-header">
        <h2>管理控制台</h2>
      </div>

      <nav class="sidebar-nav">
        <router-link
          v-for="item in navItems"
          :key="item.path"
          :to="item.path"
          class="nav-item"
          :class="{ active: isActive(item.path) }"
        >
          <span class="nav-icon">{{ item.icon }}</span>
          <span class="nav-label">{{ item.label }}</span>
        </router-link>
      </nav>

      <div class="sidebar-footer">
        <div class="footer-user">
          <span class="nav-icon">&#x1F464;</span>
          <span>{{ employeeName }}</span>
        </div>
        <button class="btn-logout" @click="doLogout">退出登录</button>
      </div>
    </aside>

    <main class="admin-content">
      <router-view />
    </main>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useAgentStore } from '../stores/agent'

const router = useRouter()
const route = useRoute()
const agentStore = useAgentStore()

const navItems = [
  { path: '/admin/dashboard', icon: '\u{1F4CA}', label: '总控仪表盘' },
  { path: '/admin/tickets', icon: '\u{1F3AB}', label: '工单管理' },
  { path: '/admin/employees', icon: '\u{1F465}', label: '员工管理' },
  { path: '/admin/feedback', icon: '\u{1F4DD}', label: '反馈闭环' },
  { path: '/admin/knowledge', icon: '\u{1F4DA}', label: '知识库管理' },
]

const employeeName = computed(() => {
  return agentStore.employee?.name || localStorage.getItem('employee_name') || '管理员'
})

function isActive(navPath) {
  if (navPath === '/admin/dashboard') {
    return route.path === '/admin/dashboard' || route.path === '/admin'
  }
  return route.path.startsWith(navPath)
}

async function doLogout() {
  await agentStore.logout()
  router.push('/login')
}
</script>

<style scoped>
.admin-layout {
  display: flex;
  min-height: calc(100vh - 56px);
}

.admin-sidebar {
  width: 220px;
  min-width: 220px;
  background: #fff;
  border-right: 1px solid var(--gray-200);
  display: flex;
  flex-direction: column;
  position: sticky;
  top: 56px;
  height: calc(100vh - 56px);
  overflow-y: auto;
}

.sidebar-header {
  padding: 20px 20px 16px;
  border-bottom: 1px solid var(--gray-100);
}

.sidebar-header h2 {
  font-size: 16px;
  font-weight: 700;
  color: var(--gray-900);
  margin: 0;
}

.sidebar-nav {
  flex: 1;
  padding: 8px 0;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 20px;
  font-size: 14px;
  color: var(--gray-700);
  text-decoration: none;
  border-left: 3px solid transparent;
  transition: background 0.15s, color 0.15s, border-color 0.15s;
}

.nav-item:hover {
  background: var(--gray-50);
  color: var(--gray-900);
  text-decoration: none;
}

.nav-item.active {
  background: var(--primary-bg);
  color: var(--primary);
  border-left-color: var(--primary);
  font-weight: 500;
}

.nav-icon {
  font-size: 16px;
  width: 20px;
  text-align: center;
  flex-shrink: 0;
}

.nav-label {
  white-space: nowrap;
}

.sidebar-footer {
  padding: 16px 20px;
  border-top: 1px solid var(--gray-200);
}

.footer-user {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
  color: var(--gray-700);
  margin-bottom: 10px;
}

.btn-logout {
  width: 100%;
  padding: 6px 12px;
  font-size: 13px;
  background: none;
  border: 1px solid var(--gray-300);
  border-radius: var(--radius);
  color: var(--gray-600);
  cursor: pointer;
  transition: background 0.15s;
}

.btn-logout:hover {
  background: var(--gray-100);
}

.admin-content {
  flex: 1;
  padding: 24px;
  min-width: 0;
}
</style>

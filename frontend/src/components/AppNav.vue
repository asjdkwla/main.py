<template>
  <nav class="app-nav">
    <div class="nav-brand">
      <router-link to="/chat">AI 客服</router-link>
    </div>
    <div class="nav-links">
      <!-- /chat page: only 用户端 -->
      <template v-if="isChatPage">
        <router-link to="/chat">用户端</router-link>
      </template>
      <!-- Agent / Admin pages: only employee name + logout -->
      <template v-else-if="isAuthPage">
        <span class="nav-user">{{ employeeName }}</span>
        <button class="btn-logout" @click="doLogout">退出</button>
      </template>
      <!-- /login page: nothing -->
    </div>
  </nav>
</template>

<script setup>
import { computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useAgentStore } from '../stores/agent'

const router = useRouter()
const route = useRoute()
const agentStore = useAgentStore()

const isChatPage = computed(() => route.path === '/chat')
const isAuthPage = computed(() => {
  const p = route.path
  return p.startsWith('/agent') || p.startsWith('/admin')
})
const employeeName = computed(() => {
  return agentStore.employee?.name || localStorage.getItem('employee_name') || ''
})

async function doLogout() {
  await agentStore.logout()
  router.push('/login')
}
</script>

<style scoped>
.app-nav {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 24px;
  height: 56px;
  background: #fff;
  border-bottom: 1px solid var(--gray-200);
  box-shadow: var(--shadow);
}
.nav-brand a {
  font-size: 18px;
  font-weight: 700;
  color: var(--primary);
}
.nav-links {
  display: flex;
  align-items: center;
  gap: 16px;
}
.nav-links > a {
  color: var(--gray-700);
  font-size: 14px;
  padding: 4px 8px;
  border-radius: 4px;
}
.nav-links > a.router-link-active {
  color: var(--primary);
  background: var(--primary-bg);
}
.nav-user {
  color: var(--gray-700);
  font-size: 14px;
}
.btn-logout {
  font-size: 13px;
  padding: 4px 12px;
  background: none;
  border: 1px solid var(--gray-300);
  border-radius: 4px;
  color: var(--gray-600);
  cursor: pointer;
}
.btn-logout:hover { background: var(--gray-100); }
</style>

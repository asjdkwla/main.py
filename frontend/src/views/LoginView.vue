<template>
  <div class="login-page">
    <div class="login-card card">
      <h2>员工登录</h2>
      <form @submit.prevent="doLogin">
        <div class="form-group">
          <label>工号</label>
          <input v-model="employeeId" placeholder="请输入工号（如 E001）" required />
        </div>
        <div class="form-group">
          <label>密码</label>
          <input v-model="password" type="password" placeholder="请输入密码" required />
        </div>
        <div class="error-msg" v-if="error">{{ error }}</div>
        <button class="btn-primary btn-login" :disabled="loading">
          {{ loading ? '登录中...' : '登录' }}
        </button>
      </form>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useAgentStore } from '../stores/agent'

const router = useRouter()
const route = useRoute()
const agentStore = useAgentStore()

const employeeId = ref('')
const password = ref('')
const loading = ref(false)
const error = ref('')

async function doLogin() {
  loading.value = true
  error.value = ''
  try {
    await agentStore.login(employeeId.value, password.value)
    const role = localStorage.getItem('role')
    const redirect = route.query.redirect || (role === 'admin' ? '/admin' : '/agent/portal')
    router.push(redirect)
  } catch (e) {
    error.value = e.response?.data?.detail || '登录失败，请检查工号和密码'
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-page {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: calc(100vh - 96px);
}
.login-card {
  width: 400px;
  padding: 32px;
}
.login-card h2 {
  text-align: center;
  margin-bottom: 24px;
  color: var(--gray-900);
}
.form-group {
  margin-bottom: 16px;
}
.form-group label {
  display: block;
  font-size: 14px;
  color: var(--gray-700);
  margin-bottom: 4px;
}
.form-group input {
  width: 100%;
}
.error-msg {
  color: var(--danger);
  font-size: 13px;
  margin-bottom: 12px;
}
.btn-login {
  width: 100%;
  padding: 10px;
  font-size: 15px;
}
.login-hint {
  text-align: center;
  margin-top: 16px;
  font-size: 13px;
}
</style>

<template>
  <div class="employees-page">
    <h2>员工管理</h2>
    <div class="card" style="padding:0;">
      <EmployeeTable
        :employees="adminStore.employees"
        @add="openAdd"
        @edit="openEdit"
        @delete="confirmDelete"
      />
    </div>

    <!-- Add/Edit Modal -->
    <div class="modal-overlay" v-if="showModal" @click.self="closeModal">
      <div class="modal card">
        <h4>{{ editingId ? '编辑员工' : '新增员工' }}</h4>
        <div class="form-group">
          <label>工号</label>
          <input v-model="form.id" :disabled="!!editingId" placeholder="如 E001" required />
        </div>
        <div class="form-group">
          <label>姓名</label>
          <input v-model="form.name" placeholder="员工姓名" required />
        </div>
        <div class="form-group" v-if="!editingId">
          <label>密码</label>
          <input v-model="form.password" type="password" placeholder="登录密码" required />
        </div>
        <div class="form-group">
          <label>角色</label>
          <select v-model="form.role">
            <option value="agent">普通员工</option>
            <option value="admin">管理员</option>
          </select>
        </div>
        <div class="form-group">
          <label>最大负载</label>
          <input v-model.number="form.max_load" type="number" min="1" max="50" />
        </div>
        <div class="modal-actions">
          <button class="btn-outline" @click="closeModal">取消</button>
          <button class="btn-primary" @click="save" :disabled="saving">{{ saving ? '保存中...' : '保存' }}</button>
        </div>
      </div>
    </div>

    <!-- Delete confirm -->
    <div class="modal-overlay" v-if="showDelete" @click.self="showDelete = false">
      <div class="modal card">
        <h4>确认删除</h4>
        <p>确定要删除员工 "{{ deleteTarget?.name }}"（工号: {{ deleteTarget?.id }}）吗？</p>
        <div class="modal-actions">
          <button class="btn-outline" @click="showDelete = false">取消</button>
          <button class="btn-danger" @click="doDelete">确认删除</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useAdminStore } from '../../stores/admin'
import EmployeeTable from '../../components/admin/EmployeeTable.vue'

const adminStore = useAdminStore()

const showModal = ref(false)
const editingId = ref('')
const saving = ref(false)
const form = ref({ id: '', name: '', password: '', role: 'agent', max_load: 5 })

const showDelete = ref(false)
const deleteTarget = ref(null)

function openAdd() {
  editingId.value = ''
  form.value = { id: '', name: '', password: '', role: 'agent', max_load: 5 }
  showModal.value = true
}

function openEdit(emp) {
  editingId.value = emp.id
  form.value = { id: emp.id, name: emp.name, role: emp.role, max_load: emp.max_load, password: '' }
  showModal.value = true
}

function closeModal() {
  showModal.value = false
  editingId.value = ''
}

async function save() {
  saving.value = true
  try {
    if (editingId.value) {
      await adminStore.doUpdateEmployee(editingId.value, {
        name: form.value.name,
        role: form.value.role,
        max_load: form.value.max_load,
        ...(form.value.password ? { password: form.value.password } : {}),
      })
    } else {
      await adminStore.doCreateEmployee({
        id: form.value.id,
        name: form.value.name,
        password: form.value.password,
        role: form.value.role,
        max_load: form.value.max_load,
      })
    }
    closeModal()
  } finally {
    saving.value = false
  }
}

function confirmDelete(emp) {
  deleteTarget.value = emp
  showDelete.value = true
}

async function doDelete() {
  await adminStore.doDeleteEmployee(deleteTarget.value.id)
  showDelete.value = false
  deleteTarget.value = null
}

onMounted(() => adminStore.fetchEmployees())
</script>

<style scoped>
.employees-page h2 { margin-bottom: 16px; }
.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0,0,0,.3);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 100;
}
.modal { width: 440px; }
.modal h4 { margin-bottom: 16px; }
.form-group { margin-bottom: 12px; }
.form-group label { display: block; font-size: 13px; color: var(--gray-700); margin-bottom: 4px; }
.form-group input, .form-group select { width: 100%; }
.modal-actions { display: flex; justify-content: flex-end; gap: 8px; margin-top: 16px; }
</style>

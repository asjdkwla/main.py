<template>
  <div class="knowledge-page">
    <h2>知识库管理</h2>

    <!-- Toolbar -->
    <div class="toolbar">
      <div>
        <input type="file" ref="fileInput" accept=".md,.txt" @change="uploadFile" style="display:none" />
        <button class="btn-primary" @click="$refs.fileInput.click()">上传文档</button>
        <button class="btn-outline" style="margin-left:8px;" @click="doReindex" :disabled="reindexing">
          {{ reindexing ? '重建中...' : '重建索引' }}
        </button>
      </div>
    </div>

    <!-- Doc list -->
    <div class="card" style="padding:0;margin-bottom:16px;">
      <table class="data-table" v-if="adminStore.knowledgeList.length">
        <thead>
          <tr><th>文件名</th><th>来源</th><th>块数</th><th>创建时间</th><th>操作</th></tr>
        </thead>
        <tbody>
          <tr v-for="doc in adminStore.knowledgeList" :key="doc.id">
            <td>{{ doc.title || doc.source_file }}</td>
            <td>{{ doc.source_file }}</td>
            <td>{{ doc.chunk_count || '-' }}</td>
            <td>{{ formatDate(doc.created_at) }}</td>
            <td>
              <button class="btn-danger btn-xs" @click="removeDoc(doc.id)">删除</button>
            </td>
          </tr>
        </tbody>
      </table>
      <div class="empty-state" v-else>暂无知识文档</div>
    </div>

    <!-- Knowledge gaps -->
    <div class="card">
      <h4 style="margin-bottom:12px;">知识缺口</h4>
      <table class="data-table" v-if="adminStore.knowledgeGaps.length">
        <thead>
          <tr><th>用户查询</th><th>类别</th><th>频率</th><th>最大相似度</th><th>状态</th></tr>
        </thead>
        <tbody>
          <tr v-for="gap in adminStore.knowledgeGaps" :key="gap.id">
            <td>{{ gap.query }}</td>
            <td>{{ gap.category }}</td>
            <td>{{ gap.frequency }}</td>
            <td>{{ gap.max_similarity?.toFixed(2) }}</td>
            <td><span class="badge" :class="gap.status === 'open' ? 'badge-warning' : 'badge-success'">{{ gap.status }}</span></td>
          </tr>
        </tbody>
      </table>
      <div class="empty-state" v-else>暂无知识缺口记录</div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useAdminStore } from '../../stores/admin'

const adminStore = useAdminStore()
const reindexing = ref(false)

async function uploadFile(e) {
  const file = e.target.files[0]
  if (!file) return
  await adminStore.doUploadKnowledge(file)
  e.target.value = ''
}

async function removeDoc(id) {
  if (!confirm('确定删除此文档？')) return
  await adminStore.doDeleteKnowledge(id)
}

async function doReindex() {
  reindexing.value = true
  await adminStore.doReindex()
  reindexing.value = false
}

function formatDate(d) {
  return d ? new Date(d).toLocaleDateString('zh-CN') : ''
}

onMounted(() => {
  adminStore.fetchKnowledgeList()
  adminStore.fetchKnowledgeGaps()
})
</script>

<style scoped>
.knowledge-page h2 { margin-bottom: 16px; }
.toolbar { margin-bottom: 16px; }
.data-table { width: 100%; border-collapse: collapse; font-size: 13px; }
.data-table th, .data-table td { padding: 10px 12px; text-align: left; border-bottom: 1px solid var(--gray-100); }
.data-table th { color: var(--gray-500); font-weight: 500; font-size: 12px; }
.btn-xs { font-size: 12px; padding: 3px 8px; }
</style>

<template>
  <div class="feedback-page">
    <h2>反馈闭环</h2>

    <!-- Feedback Panel -->
    <div class="evaluate-msg" v-if="evaluateResult" style="margin-bottom:8px;font-size:13px;color:var(--gray-600);">
      批量评估完成：共 {{ evaluateResult.total }} 条，本次评估 {{ evaluateResult.evaluated }} 条
    </div>
    <div class="card" style="padding:0;margin-bottom:20px;">
      <FeedbackPanel
        :items="adminStore.feedbackList"
        :evaluating="evaluating"
        @select="selectDetail"
        @evaluate="runEvaluate"
      />
    </div>

    <!-- Detail modal -->
    <div class="modal-overlay" v-if="showDetail" @click.self="showDetail = false">
      <div class="modal card modal-wide">
        <h4>反馈详情</h4>
        <div v-if="adminStore.feedbackDetail">
          <div class="detail-section">
            <h5>AI 回复</h5>
            <div class="content-box">{{ adminStore.feedbackDetail.ai_response || '无' }}</div>
          </div>
          <div class="detail-section">
            <h5>人工回复</h5>
            <div class="content-box">{{ adminStore.feedbackDetail.human_response || '无' }}</div>
          </div>
          <div class="detail-section" v-if="adminStore.feedbackDetail.scores">
            <h5>评分</h5>
            <div class="scores-grid">
              <div v-for="(v, k) in adminStore.feedbackDetail.scores" :key="k" class="score-item">
                <span class="score-label">{{ k }}</span>
                <span class="score-value">{{ v }}</span>
              </div>
            </div>
          </div>
        </div>
        <div class="modal-actions">
          <button class="btn-outline" @click="showDetail = false">关闭</button>
        </div>
      </div>
    </div>

    <!-- Weak categories -->
    <div class="card">
      <h4 style="margin-bottom:12px;">AI薄弱类别</h4>
      <div class="loading" v-if="!adminStore.feedbackReport && !reportError">加载中...</div>
      <table class="data-table" v-else-if="adminStore.feedbackReport?.length">
        <thead>
          <tr><th>类别</th><th>平均分</th><th>建议</th></tr>
        </thead>
        <tbody>
          <tr v-for="w in adminStore.feedbackReport" :key="w.category">
            <td>{{ w.category }}</td>
            <td>{{ w.avg_score?.toFixed(1) || '-' }}</td>
            <td>{{ w.suggestion || '-' }}</td>
          </tr>
        </tbody>
      </table>
      <div class="empty-state" v-else>暂无薄弱类别数据</div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useAdminStore } from '../../stores/admin'
import FeedbackPanel from '../../components/admin/FeedbackPanel.vue'

const adminStore = useAdminStore()
const evaluating = ref(false)
const showDetail = ref(false)
const reportError = ref(false)
const evaluateResult = ref(null)

async function runEvaluate() {
  evaluating.value = true
  evaluateResult.value = null
  const result = await adminStore.doEvaluate()
  evaluateResult.value = result
  await adminStore.fetchFeedbackList()
  await adminStore.fetchFeedbackReport().catch(() => {})
  evaluating.value = false
}

async function selectDetail(item) {
  showDetail.value = true
  await adminStore.fetchFeedbackDetail(item.id)
}

onMounted(async () => {
  await adminStore.fetchFeedbackList()
  try { await adminStore.fetchFeedbackReport() } catch { reportError.value = true }
})
</script>

<style scoped>
.feedback-page h2 { margin-bottom: 16px; }
.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0,0,0,.3);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 100;
}
.modal-wide { width: 640px; max-height: 80vh; overflow-y: auto; }
.modal h4 { margin-bottom: 16px; }
.detail-section { margin-bottom: 16px; }
.detail-section h5 { font-size: 13px; color: var(--gray-500); margin-bottom: 6px; }
.content-box {
  background: var(--gray-50);
  border-radius: var(--radius);
  padding: 12px;
  font-size: 13px;
  white-space: pre-wrap;
  max-height: 200px;
  overflow-y: auto;
}
.scores-grid { display: flex; gap: 16px; }
.score-item { text-align: center; }
.score-label { font-size: 12px; color: var(--gray-500); display: block; }
.score-value { font-size: 18px; font-weight: 600; color: var(--primary); }
.modal-actions { display: flex; justify-content: flex-end; gap: 8px; margin-top: 12px; }
.data-table { width: 100%; border-collapse: collapse; font-size: 13px; }
.data-table th, .data-table td { padding: 10px 12px; text-align: left; border-bottom: 1px solid var(--gray-100); }
.data-table th { color: var(--gray-500); font-weight: 500; font-size: 12px; }
</style>

<template>
  <div class="chat-input-area">
    <div class="input-row">
      <textarea
        ref="inputRef"
        v-model="text"
        :placeholder="placeholder"
        rows="1"
        @keydown.enter.exact.prevent="send"
        @input="autoGrow"
        :disabled="disabled"
      ></textarea>
      <button class="btn-primary btn-send" :disabled="disabled || !text.trim()" @click="send">
        {{ sending ? '...' : '发送' }}
      </button>
      <button
        v-if="showHandoff && !handoffActive"
        class="btn-outline btn-handoff"
        @click="$emit('handoff')"
      >
        转人工
      </button>
    </div>
  </div>
</template>

<script setup>
import { ref, nextTick } from 'vue'

const props = defineProps({
  disabled: { type: Boolean, default: false },
  sending: { type: Boolean, default: false },
  showHandoff: { type: Boolean, default: true },
  handoffActive: { type: Boolean, default: false },
  placeholder: { type: String, default: '输入您的问题...' },
})

const emit = defineEmits(['send', 'handoff'])

const text = ref('')
const inputRef = ref(null)

function autoGrow() {
  const el = inputRef.value
  if (!el) return
  el.style.height = 'auto'
  el.style.height = Math.min(el.scrollHeight, 120) + 'px'
}

function send() {
  if (!text.value.trim() || props.disabled) return
  emit('send', text.value.trim())
  text.value = ''
  nextTick(() => {
    if (inputRef.value) {
      inputRef.value.style.height = 'auto'
      inputRef.value.focus()
    }
  })
}

const placeholder = props.placeholder
</script>

<style scoped>
.chat-input-area {
  border-top: 1px solid var(--gray-200);
  padding: 12px 16px;
  background: #fff;
}
.input-row {
  display: flex;
  gap: 8px;
  align-items: flex-end;
}
textarea {
  flex: 1;
  resize: none;
  min-height: 40px;
  max-height: 120px;
  line-height: 1.5;
  font-family: inherit;
}
textarea:disabled { background: var(--gray-100); }
.btn-send { padding: 10px 20px; height: 40px; }
.btn-handoff { padding: 10px 16px; height: 40px; white-space: nowrap; }
</style>

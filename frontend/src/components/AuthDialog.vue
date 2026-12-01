<script setup lang="ts">
import { nextTick, ref, watch } from 'vue'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const dialog = ref<HTMLDialogElement | null>(null)
const username = ref('')
const password = ref('')
const busy = ref(false)

watch(() => auth.dialogOpen, async (open) => {
  await nextTick()
  if (open && !dialog.value?.open) dialog.value?.showModal()
  if (!open && dialog.value?.open) dialog.value.close()
})

async function submit() {
  if (busy.value) return
  busy.value = true
  auth.error = ''
  try {
    if (auth.dialogMode === 'login') await auth.login(username.value.trim(), password.value)
    else {
      await auth.register(username.value.trim(), password.value)
      password.value = ''
    }
  } catch (error) {
    auth.error = error instanceof Error ? error.message : '操作失败，请重试。'
  } finally { busy.value = false }
}
</script>

<template>
  <dialog ref="dialog" class="auth-dialog" aria-labelledby="auth-title" @close="auth.closeDialog()">
    <form class="auth-form" @submit.prevent="submit">
      <h2 id="auth-title">{{ auth.dialogMode === 'login' ? '登录账本' : '注册账本' }}</h2>
      <label>用户名
        <input v-model="username" name="username" autocomplete="username" required minlength="3" maxlength="64" pattern="[A-Za-z0-9_]+" title="仅限英文字母、数字和下划线" />
      </label>
      <label>密码
        <input v-model="password" name="password" type="password" :autocomplete="auth.dialogMode === 'login' ? 'current-password' : 'new-password'" required minlength="8" maxlength="128" />
      </label>
      <p v-if="auth.error" class="form-message" role="alert">{{ auth.error }}</p>
      <div class="auth-form__actions">
        <button type="button" class="book-action book-action--plain" @click="auth.closeDialog()">取消</button>
        <button type="submit" class="book-action" :disabled="busy">{{ busy ? '处理中…' : auth.dialogMode === 'login' ? '登录' : '注册' }}</button>
      </div>
      <button type="button" class="auth-form__switch" @click="auth.dialogMode = auth.dialogMode === 'login' ? 'register' : 'login'; auth.error = ''">
        {{ auth.dialogMode === 'login' ? '没有账号？注册' : '已有账号？登录' }}
      </button>
    </form>
  </dialog>
</template>

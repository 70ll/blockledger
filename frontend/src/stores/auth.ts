import { defineStore } from 'pinia'
import { authApi, TOKEN_KEY, type User } from '@/services/api'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    token: sessionStorage.getItem(TOKEN_KEY) as string | null,
    user: null as User | null,
    restoring: Boolean(sessionStorage.getItem(TOKEN_KEY)),
    dialogOpen: false,
    dialogMode: 'login' as 'login' | 'register',
    error: '',
  }),
  actions: {
    async restore() {
      if (!this.token) { this.restoring = false; return }
      this.restoring = true
      try { this.user = await authApi.me() }
      catch { this.logout(); this.error = '登录已失效，请重新登录。' }
      finally { this.restoring = false }
    },
    async login(username: string, password: string) {
      const result = await authApi.login(username, password)
      if (result.token_type.toLowerCase() !== 'bearer') throw new Error('服务器返回了不支持的登录类型。')
      sessionStorage.setItem(TOKEN_KEY, result.access_token)
      this.token = result.access_token
      try { this.user = await authApi.me() }
      catch (error) { this.logout(); throw error }
      this.error = ''
      this.dialogOpen = false
    },
    async register(username: string, password: string) {
      await authApi.register(username, password)
      this.dialogMode = 'login'
      this.error = '注册成功，请登录。'
    },
    logout() {
      sessionStorage.removeItem(TOKEN_KEY)
      this.token = null
      this.user = null
    },
    openDialog(mode: 'login' | 'register' = 'login') {
      this.dialogMode = mode
      this.error = ''
      this.dialogOpen = true
    },
    closeDialog() { this.dialogOpen = false },
  },
})

import { beforeEach, describe, expect, it, vi } from 'vitest'
import { createPinia, setActivePinia } from 'pinia'
import { authApi, TOKEN_KEY } from '@/services/api'
import { useAuthStore } from './auth'

describe('session restoration', () => {
  beforeEach(() => { sessionStorage.clear(); setActivePinia(createPinia()); vi.restoreAllMocks() })

  it('restores a bearer token and reloads the user', async () => {
    sessionStorage.setItem(TOKEN_KEY, 'saved-token')
    const me = vi.spyOn(authApi, 'me').mockResolvedValue({ id: 7, username: 'alex' })
    const auth = useAuthStore()
    expect(auth.restoring).toBe(true)
    await auth.restore()
    expect(me).toHaveBeenCalledOnce()
    expect(auth.user?.username).toBe('alex')
    expect(auth.token).toBe('saved-token')
    expect(auth.restoring).toBe(false)
  })

  it('drops an expired token after failed verification', async () => {
    sessionStorage.setItem(TOKEN_KEY, 'expired-token')
    vi.spyOn(authApi, 'me').mockRejectedValue(new Error('Unauthorized'))
    const auth = useAuthStore()
    await auth.restore()
    expect(auth.user).toBeNull()
    expect(sessionStorage.getItem(TOKEN_KEY)).toBeNull()
    expect(auth.error).toContain('登录已失效')
  })
})

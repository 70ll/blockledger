import { defineStore } from 'pinia'

// Reserved for shared UI state as the ledger features are introduced.
export const useAppStore = defineStore('app', {
  state: () => ({ achievementToast: null as string | null }),
})

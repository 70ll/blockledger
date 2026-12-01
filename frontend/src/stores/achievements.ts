import { defineStore } from 'pinia'
import { achievementsApi, type AchievementStats } from '@/services/api'
import {
  achievements,
  evaluateAchievements,
  readClientFacts,
  type AchievementState,
  type ClientFacts,
} from '@/features/achievements'

export const SEEN_KEY = 'blockledger_achievements_seen'

function readSeen(): string[] {
  try {
    const raw = localStorage.getItem(SEEN_KEY)
    if (!raw) return []
    const parsed = JSON.parse(raw)
    return Array.isArray(parsed) ? parsed.filter((item): item is string => typeof item === 'string') : []
  } catch {
    return []
  }
}

function writeSeen(ids: string[]): void {
  try {
    localStorage.setItem(SEEN_KEY, JSON.stringify(ids))
  } catch {
    // 隐私模式下写入失败时，本轮仍会提示，只是下次还会再提示一次。
  }
}

export const useAchievementsStore = defineStore('achievements', {
  state: () => ({
    stats: null as AchievementStats | null,
    facts: readClientFacts() as ClientFacts,
    loading: false,
    error: '',
    seen: readSeen(),
    /** 新解锁、等待提示的成就，按顺序逐条展示。 */
    queue: [] as AchievementState[],
  }),
  getters: {
    states(state): AchievementState[] {
      if (!state.stats) return []
      return evaluateAchievements(state.stats, state.facts)
    },
    unlockedCount(): number {
      return this.states.filter((item) => item.unlocked).length
    },
    totalCount(): number {
      return achievements.length
    },
  },
  actions: {
    async load(): Promise<boolean> {
      if (this.loading) return false
      this.loading = true
      this.error = ''
      try {
        this.stats = await achievementsApi.stats()
        this.facts = readClientFacts()
        this.collectNewUnlocks()
        return true
      } catch (value) {
        this.error = value instanceof Error ? value.message : '成就数据加载失败。'
        return false
      } finally {
        this.loading = false
      }
    },
    collectNewUnlocks() {
      const unlocked = this.states.filter((item) => item.unlocked)
      const fresh = unlocked.filter((item) => !this.seen.includes(item.id))
      if (fresh.length === 0) return
      this.seen = [...this.seen, ...fresh.map((item) => item.id)]
      writeSeen(this.seen)
      this.queue = [...this.queue, ...fresh]
    },
    dismissCurrent() {
      this.queue = this.queue.slice(1)
    },
    /** 供测试和「重新查看」入口重置已提示记录。 */
    resetSeen() {
      this.seen = []
      writeSeen([])
    },
  },
})

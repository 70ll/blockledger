import { describe, expect, it } from 'vitest'
import type { AchievementStats } from '@/services/api'
import {
  achievements,
  achievementsByRoute,
  connectorPath,
  evaluateAchievements,
  gridGeometry,
  type ClientFacts,
} from './achievements'

const emptyStats: AchievementStats = {
  currency: 'CNY',
  transaction_count: 0,
  active_days: 0,
  current_streak_days: 0,
  longest_streak_days: 0,
  months_with_records: 0,
  budget_months: 0,
  on_budget_streak_months: 0,
  balanced_months: 0,
  savings_total: '0.00',
  savings_supported: true,
  savings_goal_completed: false,
}

const facts: ClientFacts = { statisticsMonthsViewed: 0 }

describe('成就推导', () => {
  it('没有任何数据时全部未解锁，「全部解锁」目标为基础成就数', () => {
    const states = evaluateAchievements(emptyStats, facts)
    expect(states).toHaveLength(achievements.length)
    expect(states.every((item) => !item.unlocked)).toBe(true)
    const unlockAll = states.find((item) => item.id === 'unlock-all')
    expect(unlockAll?.target).toBe(achievements.length - 1)
    expect(unlockAll?.value).toBe(0)
  })

  it('按累计笔数解锁前两个记账成就，并同步「全部解锁」进度', () => {
    const states = evaluateAchievements({ ...emptyStats, transaction_count: 12 }, facts)
    const byId = new Map(states.map((item) => [item.id, item]))
    expect(byId.get('first-entry')?.unlocked).toBe(true)
    expect(byId.get('record-10')?.unlocked).toBe(true)
    expect(byId.get('record-100')?.unlocked).toBe(false)
    expect(byId.get('record-100')?.value).toBe(12)
    expect(byId.get('unlock-all')?.value).toBe(2)
  })

  it('储蓄进度按总储蓄统计，够到阈值就解锁', () => {
    const states = evaluateAchievements({ ...emptyStats, savings_total: '1200.00' }, facts)
    const savings = states.filter((item) => item.route === 'savings')
    expect(savings.every((item) => item.trackable)).toBe(true)
    expect(savings.filter((item) => item.unlocked).map((item) => item.id)).toEqual([
      'first-savings', 'savings-500',
    ])
    expect(savings.find((item) => item.id === 'goal-complete')!.unlocked).toBe(false)
  })

  it('达成储蓄目标后解锁「梦想实现」', () => {
    const states = evaluateAchievements({ ...emptyStats, savings_total: '5000.00', savings_goal_completed: true }, facts)
    expect(states.find((item) => item.id === 'goal-complete')!.unlocked).toBe(true)
  })

  it('预算与连续记账类成就在达标时解锁', () => {
    const states = evaluateAchievements(
      { ...emptyStats, budget_months: 2, balanced_months: 1, on_budget_streak_months: 3, longest_streak_days: 30 },
      facts,
    )
    const byId = new Map(states.map((item) => [item.id, item]))
    expect(byId.get('first-budget')?.unlocked).toBe(true)
    expect(byId.get('balanced-month')?.unlocked).toBe(true)
    expect(byId.get('budget-streak-3')?.unlocked).toBe(true)
    expect(byId.get('streak-7')?.unlocked).toBe(true)
    expect(byId.get('streak-30')?.unlocked).toBe(true)
  })

  it('树状布局能给出几何尺寸与连线路径', () => {
    const states = evaluateAchievements(emptyStats, facts)
    const ledger = achievementsByRoute(states, 'ledger')
    const geometry = gridGeometry(ledger)
    expect(geometry.columns).toBe(4)
    expect(geometry.rows).toBe(3)

    const root = ledger.find((item) => !item.parent)
    expect(connectorPath(ledger, root!)).toBeNull()
    const child = ledger.find((item) => item.id === 'record-10')!
    expect(connectorPath(ledger, child)).toMatch(/^M [\d.]+ [\d.]+ H [\d.]+ V [\d.]+ H [\d.]+$/)
  })
})

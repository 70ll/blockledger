import bookIcon from '@/assets/minecraft/ledger/book.png'
import clockIcon from '@/assets/minecraft/ledger/clock_00.png'
import comparatorIcon from '@/assets/minecraft/ledger/comparator.png'
import emeraldIcon from '@/assets/minecraft/ledger/emerald.png'
import filledMapIcon from '@/assets/minecraft/ledger/filled_map.png'
import goldIngotIcon from '@/assets/minecraft/ledger/gold_ingot.png'
import ironPickaxeIcon from '@/assets/minecraft/ledger/iron_pickaxe.png'
import netherStarIcon from '@/assets/minecraft/ledger/nether_star.png'
import potionIcon from '@/assets/minecraft/ledger/potion.png'
import purpleDyeIcon from '@/assets/minecraft/ledger/purple_dye.png'
import writableBookIcon from '@/assets/minecraft/ledger/writable_book.png'

/** 后端 /achievements/stats 返回的账目事实。 */
import type { AchievementStats } from '@/services/api'

export type { AchievementStats }

/** 只在浏览器本地产生的事实（统计页尚未实现，先读存档里的已查看月份数）。 */
export interface ClientFacts {
  statisticsMonthsViewed: number
}

export const STATISTICS_VIEWED_KEY = 'blockledger_statistics_months_viewed'

export function readClientFacts(): ClientFacts {
  try {
    const raw = localStorage.getItem(STATISTICS_VIEWED_KEY)
    const value = Number(raw)
    return { statisticsMonthsViewed: Number.isFinite(value) && value > 0 ? value : 0 }
  } catch {
    return { statisticsMonthsViewed: 0 }
  }
}

export type RouteId = 'ledger' | 'savings' | 'analysis' | 'habit' | 'special'

export interface AchievementRoute {
  id: RouteId
  name: string
  /** 路线标签悬停提示里的一句话说明。 */
  description: string
  icon: string
}

export const achievementRoutes: AchievementRoute[] = [
  { id: 'ledger', name: '记账之旅', description: '记录账目、连续记账的成就', icon: writableBookIcon },
  { id: 'savings', name: '储蓄达人', description: '存钱罐里的绿宝石储蓄目标', icon: emeraldIcon },
  { id: 'analysis', name: '数据分析', description: '预算与收支分析的成就', icon: comparatorIcon },
  { id: 'habit', name: '习惯养成', description: '长期坚持与整年月度账本', icon: clockIcon },
  { id: 'special', name: '特殊成就', description: '高难度与总览类成就', icon: netherStarIcon },
]

export type MetricId =
  | 'transaction_count'
  | 'longest_streak_days'
  | 'months_with_records'
  | 'budget_months'
  | 'balanced_months'
  | 'on_budget_streak_months'
  | 'savings_total'
  | 'savings_goal_completed'
  | 'statistics_months_viewed'
  | 'completed_achievements'

export interface Achievement {
  id: string
  route: RouteId
  name: string
  condition: string
  icon: string
  /** 树状布局：列/行从 0 开始，parent 决定连线。 */
  column: number
  row: number
  parent?: string
  metric: MetricId
  target: number
  /** 数据源尚未接入时的说明，显示在进度条位置。 */
  unavailableNote?: string
}

export const achievements: Achievement[] = [
  // 记账之旅
  {
    id: 'first-entry', route: 'ledger', name: '初次落笔', condition: '记录第一笔账目',
    icon: writableBookIcon, column: 0, row: 1, metric: 'transaction_count', target: 1,
  },
  {
    id: 'record-10', route: 'ledger', name: '勤劳的记录员', condition: '累计记账 10 笔',
    icon: bookIcon, column: 1, row: 1, parent: 'first-entry', metric: 'transaction_count', target: 10,
  },
  {
    id: 'record-100', route: 'ledger', name: '账本管理员', condition: '累计记账 100 笔',
    icon: filledMapIcon, column: 2, row: 0, parent: 'record-10', metric: 'transaction_count', target: 100,
  },
  {
    id: 'streak-7', route: 'ledger', name: '持之以恒', condition: '连续 7 天记账',
    icon: clockIcon, column: 2, row: 2, parent: 'record-10', metric: 'longest_streak_days', target: 7,
  },
  {
    id: 'record-500', route: 'ledger', name: '记账大师', condition: '累计记账 500 笔',
    icon: potionIcon, column: 3, row: 1, parent: 'record-100', metric: 'transaction_count', target: 500,
  },

  // 储蓄达人
  {
    id: 'first-savings', route: 'savings', name: '第一颗绿宝石', condition: '首次向玻璃罐存钱',
    icon: emeraldIcon, column: 0, row: 1, metric: 'savings_total', target: 1,
  },
  {
    id: 'savings-500', route: 'savings', name: '小有积蓄', condition: '总储蓄达到 500',
    icon: goldIngotIcon, column: 1, row: 1, parent: 'first-savings', metric: 'savings_total', target: 500,
  },
  {
    id: 'savings-5000', route: 'savings', name: '绿宝石收藏家', condition: '总储蓄达到 5,000',
    icon: emeraldIcon, column: 2, row: 0, parent: 'savings-500', metric: 'savings_total', target: 5000,
  },
  {
    id: 'savings-10000', route: 'savings', name: '宝库主人', condition: '总储蓄达到 10,000',
    icon: purpleDyeIcon, column: 2, row: 2, parent: 'savings-5000', metric: 'savings_total', target: 10000,
  },
  {
    id: 'goal-complete', route: 'savings', name: '梦想实现', condition: '完成一个储蓄目标',
    icon: netherStarIcon, column: 3, row: 1, parent: 'savings-5000', metric: 'savings_goal_completed', target: 1,
  },

  // 数据分析
  {
    id: 'first-budget', route: 'analysis', name: '精打细算', condition: '首次设置月度预算',
    icon: filledMapIcon, column: 0, row: 1, metric: 'budget_months', target: 1,
  },
  {
    id: 'balanced-month', route: 'analysis', name: '收支平衡', condition: '完成一个非负结余的月份',
    icon: comparatorIcon, column: 1, row: 1, parent: 'first-budget', metric: 'balanced_months', target: 1,
  },
  {
    id: 'budget-streak-3', route: 'analysis', name: '预算守护者', condition: '连续 3 个月未超预算',
    icon: ironPickaxeIcon, column: 2, row: 1, parent: 'balanced-month', metric: 'on_budget_streak_months', target: 3,
  },
  {
    id: 'stats-12', route: 'analysis', name: '财务观察家', condition: '查看 12 个月的统计',
    icon: bookIcon, column: 3, row: 1, parent: 'budget-streak-3', metric: 'statistics_months_viewed', target: 12,
    unavailableNote: '统计页接入后开始统计',
  },

  // 习惯养成
  {
    id: 'bookshelves-6', route: 'habit', name: '时光收藏家', condition: '雕纹书架中累计拥有 6 本月度账本',
    icon: clockIcon, column: 0, row: 1, metric: 'months_with_records', target: 6,
  },
  {
    id: 'bookshelves-12', route: 'habit', name: '一整年的故事', condition: '累计拥有 12 本月度账本',
    icon: bookIcon, column: 1, row: 1, parent: 'bookshelves-6', metric: 'months_with_records', target: 12,
  },
  {
    id: 'streak-30', route: 'habit', name: '坚持不懈', condition: '连续 30 天记账',
    icon: ironPickaxeIcon, column: 2, row: 1, parent: 'bookshelves-12', metric: 'longest_streak_days', target: 30,
  },

  // 特殊成就
  {
    id: 'savings-100000', route: 'special', name: '绿宝石大亨', condition: '总储蓄达到 100,000',
    icon: emeraldIcon, column: 0, row: 1, metric: 'savings_total', target: 100000,
  },
  {
    id: 'unlock-all', route: 'special', name: '全部解锁！', condition: '完成所有基础成就',
    icon: netherStarIcon, column: 1, row: 1, parent: 'savings-100000', metric: 'completed_achievements', target: 18,
  },
]

export const unlockAllId = 'unlock-all'

export interface AchievementState extends Achievement {
  value: number
  /** 数据源可用时才显示数值与进度条。 */
  trackable: boolean
  unlocked: boolean
}

function metricValue(
  achievement: Achievement, stats: AchievementStats, facts: ClientFacts, completedBase: number,
): { value: number; trackable: boolean } {
  switch (achievement.metric) {
    case 'savings_total':
      return { value: Math.floor(Number(stats.savings_total) || 0), trackable: stats.savings_supported }
    case 'savings_goal_completed':
      return { value: stats.savings_goal_completed ? 1 : 0, trackable: true }
    case 'statistics_months_viewed':
      return { value: facts.statisticsMonthsViewed, trackable: false }
    case 'completed_achievements':
      return { value: completedBase, trackable: true }
    default:
      return { value: stats[achievement.metric], trackable: true }
  }
}

/** 把统计快照换算成每个成就的进度与解锁状态；「全部解锁」统计其余成就。 */
export function evaluateAchievements(stats: AchievementStats, facts: ClientFacts): AchievementState[] {
  const base = achievements.filter((item) => item.id !== unlockAllId)
  const special = achievements.filter((item) => item.id === unlockAllId)
  const states: AchievementState[] = base.map((achievement) => {
    const { value, trackable } = metricValue(achievement, stats, facts, 0)
    return {
      ...achievement,
      value,
      trackable: trackable && !achievement.unavailableNote,
      unlocked: trackable && value >= achievement.target,
    }
  })
  const completedBase = states.filter((item) => item.unlocked).length
  for (const achievement of special) {
    const { value, trackable } = metricValue(achievement, stats, facts, completedBase)
    states.push({
      ...achievement,
      value,
      trackable,
      unlocked: trackable && value >= achievement.target,
    })
  }
  return states
}

export function achievementsByRoute(states: AchievementState[], route: RouteId): AchievementState[] {
  return states.filter((item) => item.route === route)
}

export const NODE_SIZE = 78
export const NODE_GAP = 44

export interface GridGeometry {
  columns: number
  rows: number
  width: number
  height: number
}

export function gridGeometry(states: AchievementState[]): GridGeometry {
  const columns = Math.max(...states.map((item) => item.column), 0) + 1
  // 固定三行高度：只有中间一行的路线也能在面板里垂直居中，和参考图的分支节奏一致。
  const rows = Math.max(3, Math.max(...states.map((item) => item.row), 0) + 1)
  return {
    columns,
    rows,
    width: columns * NODE_SIZE + (columns - 1) * NODE_GAP,
    height: rows * NODE_SIZE + (rows - 1) * NODE_GAP,
  }
}

export function nodeCenter(column: number, row: number): { x: number; y: number } {
  return {
    x: column * (NODE_SIZE + NODE_GAP) + NODE_SIZE / 2,
    y: row * (NODE_SIZE + NODE_GAP) + NODE_SIZE / 2,
  }
}

/** 父节点到子节点的折线路径，与节点中心对齐。 */
export function connectorPath(states: AchievementState[], child: AchievementState): string | null {
  if (!child.parent) return null
  const parent = states.find((item) => item.id === child.parent)
  if (!parent) return null
  const from = nodeCenter(parent.column, parent.row)
  const to = nodeCenter(child.column, child.row)
  const middleX = (from.x + to.x) / 2
  return `M ${from.x} ${from.y} H ${middleX} V ${to.y} H ${to.x}`
}

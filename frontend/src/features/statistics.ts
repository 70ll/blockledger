/** 统计接口返回的数据形状与图表辅助函数。 */
export interface StatisticsBucket {
  key: string
  income: string
  expense: string
  balance: string
}

export interface StatisticsCategory {
  name: string
  kind: 'income' | 'expense'
  amount: string
}

export interface StatisticsTotals {
  income: string
  expense: string
  balance: string
}

export interface StatisticsPayload {
  period: string
  scope: 'year' | 'month'
  currency: 'CNY'
  totals: StatisticsTotals
  buckets: StatisticsBucket[]
  categories: StatisticsCategory[]
}

/** 分类饼图使用鲜艳配色，图例与扇区共享映射。 */
export const CATEGORY_COLORS = [
  '#ff5353', '#ffad26', '#ffe34a', '#4bc849', '#36a7ed',
  '#aa68ed', '#ed5ba4', '#30cbbd', '#c78b41', '#909ba9',
]

export function bucketLabel(key: string, scope: 'year' | 'month'): string {
  if (scope === 'year') return `${Number(key.slice(5, 7))}月`
  return `${Number(key.slice(8, 10))}日`
}

export function moneyText(value: string): string {
  const number = Number(value)
  if (!Number.isFinite(number)) return value
  const whole = Math.abs(number % 1) < 0.005
  return number.toLocaleString('zh-CN', {
    minimumFractionDigits: whole ? 0 : 2,
    maximumFractionDigits: 2,
  })
}

/** 坐标轴用的紧凑数字：十万以上折算成「12万」，其余保留千分位整数。 */
export function axisMoney(value: number): string {
  if (!Number.isFinite(value)) return ''
  const abs = Math.abs(value)
  if (abs >= 100000) {
    const compact = Math.round(value / 1000) / 10
    return `${compact}万`
  }
  return Math.round(value).toLocaleString('zh-CN')
}

/** 只看支出的分类占比；没有支出时退回收入分类，保证饼图不空。 */
export function chartCategories(payload: StatisticsPayload): StatisticsCategory[] {
  const expense = payload.categories.filter((item) => item.kind === 'expense')
  if (expense.length > 0) return expense
  return payload.categories.filter((item) => item.kind === 'income')
}

export interface CategoryShare extends StatisticsCategory {
  percent: number
  color: string
}

export function categoryShares(categories: StatisticsCategory[]): CategoryShare[] {
  const total = categories.reduce((sum, item) => sum + Number(item.amount), 0)
  return categories.map((item, index) => ({
    ...item,
    percent: total > 0 ? Math.round((Number(item.amount) / total) * 100) : 0,
    color: CATEGORY_COLORS[index % CATEGORY_COLORS.length]!,
  }))
}

/** 年度视图只画有账目的月份区间，避免半年的空柱子把有数据的部分压扁。 */
export function visibleBuckets(payload: StatisticsPayload): StatisticsBucket[] {
  if (payload.scope !== 'year') return payload.buckets
  const active = payload.buckets.filter((bucket) => Number(bucket.income) !== 0 || Number(bucket.expense) !== 0)
  if (active.length === 0) return payload.buckets
  const firstActive = payload.buckets.indexOf(active[0]!)
  const lastActive = payload.buckets.indexOf(active[active.length - 1]!)
  return payload.buckets.slice(firstActive, lastActive + 1)
}

/** 把每月/每日结余累加，得到「结余趋势」折线。 */
export function cumulativeTrend(
  buckets: StatisticsBucket[],
  scope: 'year' | 'month',
): { label: string; value: number }[] {
  let running = 0
  return buckets.map((bucket) => {
    running += Number(bucket.balance)
    return { label: bucketLabel(bucket.key, scope), value: Math.round(running * 100) / 100 }
  })
}

export function periodTitle(payload: StatisticsPayload): string {
  if (payload.scope === 'year') return `${payload.period} 年`
  const [year, month] = payload.period.split('-')
  return `${year} 年 ${Number(month)} 月`
}

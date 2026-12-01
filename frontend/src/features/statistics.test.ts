import { describe, expect, it } from 'vitest'
import type { StatisticsPayload } from '@/services/api'
import {
  axisMoney,
  bucketLabel,
  categoryShares,
  chartCategories,
  cumulativeTrend,
  moneyText,
  visibleBuckets,
} from './statistics'

const payload: StatisticsPayload = {
  period: '2026',
  scope: 'year',
  currency: 'CNY',
  totals: { income: '5000.00', expense: '2500.00', balance: '2500.00' },
  buckets: [
    { key: '2026-01', income: '5000.00', expense: '1000.00', balance: '4000.00' },
    { key: '2026-02', income: '0.00', expense: '1500.00', balance: '-1500.00' },
    { key: '2026-03', income: '0.00', expense: '0.00', balance: '0.00' },
  ],
  categories: [
    { name: '餐饮', kind: 'expense', amount: '1500.00' },
    { name: '住宿', kind: 'expense', amount: '1000.00' },
    { name: '工资', kind: 'income', amount: '5000.00' },
  ],
}

describe('统计辅助函数', () => {
  it('按年/按月生成横轴标签', () => {
    expect(bucketLabel('2026-01', 'year')).toBe('1月')
    expect(bucketLabel('2026-12', 'year')).toBe('12月')
    expect(bucketLabel('2026-03-05', 'month')).toBe('5日')
  })

  it('整金额不显示小数，含角分时保留两位', () => {
    expect(moneyText('12500.00')).toBe('12,500')
    expect(moneyText('-179.50')).toBe('-179.50')
    expect(moneyText('0.00')).toBe('0')
  })

  it('坐标轴数字十万以上折算成万', () => {
    expect(axisMoney(2500)).toBe('2,500')
    expect(axisMoney(120000)).toBe('12万')
    expect(axisMoney(-3000)).toBe('-3,000')
  })

  it('饼图优先取支出分类，没有支出时退回收入分类', () => {
    expect(chartCategories(payload).map((item) => item.name)).toEqual(['餐饮', '住宿'])
    const incomeOnly: StatisticsPayload = { ...payload, categories: [payload.categories[2]!] }
    expect(chartCategories(incomeOnly).map((item) => item.name)).toEqual(['工资'])
  })

  it('计算分类占比与配色', () => {
    const shares = categoryShares(chartCategories(payload))
    expect(shares.map((item) => item.percent)).toEqual([60, 40])
    expect(shares[0]!.color).toBe('#ff5353')
    expect(shares[1]!.color).not.toBe(shares[0]!.color)
  })

  it('结余趋势是逐段累计值', () => {
    expect(cumulativeTrend(payload.buckets, payload.scope)).toEqual([
      { label: '1月', value: 4000 },
      { label: '2月', value: 2500 },
      { label: '3月', value: 2500 },
    ])
  })

  it('年度视图裁掉首尾没有账目的月份', () => {
    const trimmed = visibleBuckets({
      ...payload,
      buckets: [
        { key: '2026-01', income: '0.00', expense: '0.00', balance: '0.00' },
        { key: '2026-02', income: '500.00', expense: '0.00', balance: '500.00' },
        { key: '2026-03', income: '0.00', expense: '200.00', balance: '-200.00' },
        { key: '2026-04', income: '0.00', expense: '0.00', balance: '0.00' },
      ],
    })
    expect(trimmed.map((bucket) => bucket.key)).toEqual(['2026-02', '2026-03'])
  })

  it('月度视图保留整月日期桶', () => {
    const monthPayload: StatisticsPayload = { ...payload, scope: 'month', period: '2026-02' }
    expect(visibleBuckets(monthPayload)).toHaveLength(3)
  })
})


import { describe, expect, it } from 'vitest'
import { BOOK_COLORS, bookColor, bookLabel, shelfRows, type MonthSummary } from './history'

const months: MonthSummary[] = [
  { month: '2026-11', transaction_count: 5, income: '4400.00', expense: '2315.00', balance: '2085.00' },
  { month: '2026-10', transaction_count: 4, income: '3000.00', expense: '2000.00', balance: '1000.00' },
  { month: '2026-09', transaction_count: 3, income: '2000.00', expense: '1500.00', balance: '500.00' },
  { month: '2026-08', transaction_count: 2, income: '1000.00', expense: '900.00', balance: '100.00' },
]

describe('往期账单书架', () => {
  it('解析年份与月份', () => {
    expect(bookLabel('2026-11')).toEqual({ year: '2026', month: '11' })
    expect(bookLabel('2025-01')).toEqual({ year: '2025', month: '1' })
    expect(bookLabel('bad')).toEqual({ year: 'bad', month: '' })
  })

  it('书脊颜色由年月确定性决定，相邻月份不撞色', () => {
    expect(bookColor('2026-11')).toBe(bookColor('2026-11'))
    expect(bookColor('2026-11')).not.toBe(bookColor('2026-10'))
    expect(BOOK_COLORS).toContain(bookColor('2026-11'))
  })

  it('每层书架放 3 本，最后一层用空位补齐', () => {
    const rows = shelfRows(months)
    expect(rows).toHaveLength(2)
    expect(rows[0]!.map((item) => item?.month)).toEqual(['2026-11', '2026-10', '2026-09'])
    expect(rows[1]!.map((item) => item?.month ?? null)).toEqual(['2026-08', null, null])
  })

  it('没有月份时返回空书架', () => {
    expect(shelfRows([])).toEqual([])
  })
})

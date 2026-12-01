/** 往期账单书架：月份 → 书脊颜色的确定性映射与书架分格。 */
export interface MonthSummary {
  month: string
  transaction_count: number
  income: string
  expense: string
  balance: string
}

/** 书脊配色，取自原版书本/染料常见色，按月份循环。 */
export const BOOK_COLORS = [
  '#a8382c',
  '#2f5fa8',
  '#3f7a34',
  '#c19a2e',
  '#7a3fa8',
  '#2f8a86',
  '#a83a72',
  '#7a5230',
  '#b8612a',
  '#4a6aa8',
] as const

/** 用年月确定性挑一个书脊颜色：相邻月份不会撞色，同一个月刷新后颜色稳定。 */
export function bookColor(month: string): string {
  const match = /^(\d{4})-(\d{2})$/.exec(month)
  if (!match) return BOOK_COLORS[0]
  const year = Number(match[1])
  const index = Number(match[2]) - 1
  return BOOK_COLORS[(year * 12 + index) % BOOK_COLORS.length]!
}

export function bookLabel(month: string): { year: string; month: string } {
  const match = /^(\d{4})-(\d{2})$/.exec(month)
  if (!match) return { year: month, month: '' }
  return { year: match[1]!, month: String(Number(match[2])) }
}

/** 每层书架放 3 本，按月份顺序切成若干「书架格」，不足 3 本用 null 占位。 */
export function shelfRows(months: MonthSummary[], perShelf = 3): (MonthSummary | null)[][] {
  const rows: (MonthSummary | null)[][] = []
  for (let index = 0; index < months.length; index += perShelf) {
    const chunk: (MonthSummary | null)[] = months.slice(index, index + perShelf)
    while (chunk.length < perShelf) chunk.push(null)
    rows.push(chunk)
  }
  return rows
}

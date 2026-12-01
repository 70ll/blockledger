export const TOKEN_KEY = 'blockledger_access_token'

export interface User { id: number; username: string }
export interface Category { id: number; name: string; kind: 'income' | 'expense' }
export interface Transaction {
  id: number
  kind: 'income' | 'expense'
  amount: string
  category_id: number
  occurred_at: string
  note: string | null
}
export interface Budget { month: string; planned_income: string; expense_budget: string; savings_goal: string }
export interface Summary {
  month: string
  planned_income: string
  expense_budget: string
  currency: 'CNY'
  actual_income: string
  actual_expense: string
  balance: string
}
export interface AchievementStats {
  currency: 'CNY'
  transaction_count: number
  active_days: number
  current_streak_days: number
  longest_streak_days: number
  months_with_records: number
  budget_months: number
  on_budget_streak_months: number
  balanced_months: number
  savings_total: string
  savings_supported: boolean
  savings_goal_completed: boolean
}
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
export interface StatisticsPayload {
  period: string
  scope: 'year' | 'month'
  currency: 'CNY'
  totals: { income: string; expense: string; balance: string }
  buckets: StatisticsBucket[]
  categories: StatisticsCategory[]
}
export interface MonthSummary {
  month: string
  transaction_count: number
  income: string
  expense: string
  balance: string
}
export interface SavingsEntry {
  id: number
  kind: 'deposit' | 'withdraw'
  amount: string
  occurred_at: string
  note: string | null
}
export interface SavingsGoal {
  name: string
  target_amount: string
}
export interface SavingsSummary {
  currency: 'CNY'
  balance: string
  total_deposited: string
  total_withdrawn: string
  goal: SavingsGoal | null
  entries: SavingsEntry[]
}

export interface TransactionInput {
  kind: 'income' | 'expense'
  amount: string
  category_id: number
  occurred_at: string
  note: string | null
}

export class ApiError extends Error {
  constructor(message: string, readonly status: number) { super(message) }
}

function detailMessage(detail: unknown): string | null {
  if (typeof detail === 'string') return detail
  if (Array.isArray(detail)) return detail.map((item) => {
    if (typeof item === 'object' && item !== null && 'msg' in item) return String(item.msg)
    return String(item)
  }).join('；')
  return null
}

export async function api<T>(path: string, options: RequestInit = {}): Promise<T> {
  const token = sessionStorage.getItem(TOKEN_KEY)
  const headers = new Headers(options.headers)
  if (options.body !== undefined && !headers.has('Content-Type')) headers.set('Content-Type', 'application/json')
  if (token) headers.set('Authorization', `Bearer ${token}`)

  let response: Response
  try {
    response = await fetch(`/api/v1${path}`, { ...options, headers })
  } catch {
    throw new Error('无法连接服务器，请检查服务是否运行。')
  }
  if (!response.ok) {
    const body = await response.json().catch(() => null) as { detail?: unknown } | null
    throw new ApiError(detailMessage(body?.detail) ?? `请求失败（HTTP ${response.status}）`, response.status)
  }
  if (response.status === 204) return undefined as T
  return response.json() as Promise<T>
}

export const authApi = {
  register: (username: string, password: string) => api<User>('/auth/register', { method: 'POST', body: JSON.stringify({ username, password }) }),
  login: (username: string, password: string) => api<{ access_token: string; token_type: 'bearer' }>('/auth/login', { method: 'POST', body: JSON.stringify({ username, password }) }),
  me: () => api<User>('/auth/me'),
}

export const ledgerApi = {
  categories: (kind: 'income' | 'expense') => api<Category[]>(`/categories?kind=${kind}`),
  transactions: (month: string) => api<Transaction[]>(`/transactions?month=${encodeURIComponent(month)}`),
  transaction: (id: number) => api<Transaction>(`/transactions/${id}`),
  createTransaction: (input: TransactionInput) => api<Transaction>('/transactions', { method: 'POST', body: JSON.stringify(input) }),
  updateTransaction: (id: number, input: TransactionInput) => api<Transaction>(`/transactions/${id}`, { method: 'PATCH', body: JSON.stringify(input) }),
  deleteTransaction: (id: number) => api<void>(`/transactions/${id}`, { method: 'DELETE' }),
  budget: (month: string) => api<Budget>(`/budgets/${encodeURIComponent(month)}`),
  saveBudget: (month: string, planned_income: string, expense_budget: string, savings_goal: string) => api<Budget>(`/budgets/${encodeURIComponent(month)}`, { method: 'PUT', body: JSON.stringify({ planned_income, expense_budget, savings_goal }) }),
  summary: (month: string) => api<Summary>(`/summary?month=${encodeURIComponent(month)}`),
}

export const achievementsApi = {
  stats: () => api<AchievementStats>('/achievements/stats'),
}

export const statisticsApi = {
  period: (period: string) => api<StatisticsPayload>(`/statistics?period=${encodeURIComponent(period)}`),
}

export const savingsApi = {
  summary: () => api<SavingsSummary>('/savings'),
  deposit: (amount: string, note: string | null) =>
    api<SavingsSummary>('/savings/deposits', { method: 'POST', body: JSON.stringify({ amount, note }) }),
  withdraw: (amount: string, note: string | null) =>
    api<SavingsSummary>('/savings/withdrawals', { method: 'POST', body: JSON.stringify({ amount, note }) }),
  saveGoal: (name: string, target_amount: string) =>
    api<SavingsSummary>('/savings/goal', { method: 'PUT', body: JSON.stringify({ name, target_amount }) }),
}
export const historyApi = {
  months: () => api<MonthSummary[]>('/months'),
}
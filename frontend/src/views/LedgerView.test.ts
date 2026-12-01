import { beforeEach, describe, expect, it, vi } from 'vitest'
import { createPinia } from 'pinia'
import { flushPromises, mount } from '@vue/test-utils'
import { ledgerApi, type Summary, type Transaction } from '@/services/api'
import { useAuthStore } from '@/stores/auth'
import LedgerView from './LedgerView.vue'

const baseSummary: Summary = {
  month: '2026-11', currency: 'CNY', actual_income: '100.00', actual_expense: '0.00',
  balance: '100.00', planned_income: '200.00', expense_budget: '50.00',
}
const transaction: Transaction = {
  id: 21, kind: 'expense', amount: '10.00', category_id: 2,
  occurred_at: '2026-11-12T04:00:00Z', note: null,
}

describe('ledger refresh after a write', () => {
  beforeEach(() => {
    vi.restoreAllMocks()
    HTMLDialogElement.prototype.showModal = function () { this.setAttribute('open', '') }
    HTMLDialogElement.prototype.close = function () { this.removeAttribute('open') }
  })

  it('posts amount as text and reloads transactions and server summary', async () => {
    vi.spyOn(ledgerApi, 'categories').mockImplementation(async (kind) => [
      { id: kind === 'income' ? 1 : 2, name: kind === 'income' ? '收入' : '餐饮', kind },
    ])
    const list = vi.spyOn(ledgerApi, 'transactions')
      .mockResolvedValueOnce([]).mockResolvedValueOnce([transaction])
    vi.spyOn(ledgerApi, 'budget').mockResolvedValue({ month: '2026-11', planned_income: '200.00', expense_budget: '50.00', savings_goal: '80.00' })
    const summary = vi.spyOn(ledgerApi, 'summary')
      .mockResolvedValueOnce(baseSummary).mockResolvedValueOnce({ ...baseSummary, actual_expense: '10.00', balance: '90.00' })
    const create = vi.spyOn(ledgerApi, 'createTransaction').mockResolvedValue(transaction)

    const pinia = createPinia()
    const auth = useAuthStore(pinia)
    auth.user = { id: 1, username: 'alex' }
    const wrapper = mount(LedgerView, { global: { plugins: [pinia] } })
    await flushPromises()
    expect(wrapper.text()).toContain('+100 绿宝石')

    const add = wrapper.get('.ledger-add')
    expect(add).toBeDefined()
    await add.trigger('click')
    await flushPromises()
    await wrapper.get('dialog input[placeholder="0.00"]').setValue('10')
    await wrapper.get('dialog form').trigger('submit')
    await flushPromises()

    expect(create).toHaveBeenCalledWith(expect.objectContaining({ amount: '10.00', category_id: 2, kind: 'expense' }))
    expect(list).toHaveBeenCalledTimes(2)
    expect(summary).toHaveBeenCalledTimes(2)
    expect(wrapper.text()).toContain('90 绿宝石')
    wrapper.unmount()
  })

  it('saves budget as two-decimal strings and reloads the server summary', async () => {
    vi.spyOn(ledgerApi, 'categories').mockResolvedValue([])
    vi.spyOn(ledgerApi, 'transactions').mockResolvedValue([])
    const budget = vi.spyOn(ledgerApi, 'budget')
      .mockResolvedValueOnce({ month: '2026-11', planned_income: '200.00', expense_budget: '50.00', savings_goal: '80.00' })
      .mockResolvedValueOnce({ month: '2026-11', planned_income: '300.00', expense_budget: '75.50', savings_goal: '90.00' })
    const summary = vi.spyOn(ledgerApi, 'summary')
      .mockResolvedValueOnce(baseSummary)
      .mockResolvedValueOnce({ ...baseSummary, planned_income: '300.00', expense_budget: '75.50' })
    const save = vi.spyOn(ledgerApi, 'saveBudget').mockResolvedValue({ month: '2026-11', planned_income: '300.00', expense_budget: '75.50', savings_goal: '90.00' })

    const pinia = createPinia()
    const auth = useAuthStore(pinia)
    auth.user = { id: 1, username: 'alex' }
    const wrapper = mount(LedgerView, { global: { plugins: [pinia] } })
    await flushPromises()

    const inputs = wrapper.findAll('.budget-form input')
    await inputs[0]!.setValue('300')
    await inputs[1]!.setValue('75.5')
    await inputs[2]!.setValue('90')
    await wrapper.get('[aria-label="增加本月目标储蓄 1 元"]').trigger('click')
    expect((inputs[2]!.element as HTMLInputElement).value).toBe('91')
    await wrapper.get('[aria-label="减少本月目标储蓄 1 元"]').trigger('click')
    expect((inputs[2]!.element as HTMLInputElement).value).toBe('90')
    await wrapper.get('.budget-form').trigger('submit')
    await flushPromises()

    expect(save).toHaveBeenCalledWith(expect.any(String), '300.00', '75.50', '90.00')
    expect(budget).toHaveBeenCalledTimes(2)
    expect(summary).toHaveBeenCalledTimes(2)
    expect((inputs[0]!.element as HTMLInputElement).value).toBe('300')
    expect((inputs[1]!.element as HTMLInputElement).value).toBe('75.50')
    expect((inputs[2]!.element as HTMLInputElement).value).toBe('90')
    wrapper.unmount()
  })

  it('uses the selected income category when the record form changes kind', async () => {
    vi.spyOn(ledgerApi, 'categories').mockImplementation(async (kind) => [
      { id: kind === 'income' ? 9 : 2, name: kind === 'income' ? '工资' : '餐饮', kind },
    ])
    vi.spyOn(ledgerApi, 'transactions').mockResolvedValue([])
    vi.spyOn(ledgerApi, 'budget').mockResolvedValue({ month: '2026-11', planned_income: '0.00', expense_budget: '0.00', savings_goal: '0.00' })
    vi.spyOn(ledgerApi, 'summary').mockResolvedValue(baseSummary)
    const create = vi.spyOn(ledgerApi, 'createTransaction').mockResolvedValue({ ...transaction, kind: 'income', category_id: 9 })

    const pinia = createPinia()
    const auth = useAuthStore(pinia)
    auth.user = { id: 1, username: 'alex' }
    const wrapper = mount(LedgerView, { global: { plugins: [pinia] } })
    await flushPromises()

    await wrapper.get('.ledger-add').trigger('click')
    await flushPromises()
    await wrapper.get('dialog input[value="income"]').setValue()
    await wrapper.get('dialog input[placeholder="0.00"]').setValue('25.5')
    await wrapper.get('dialog form').trigger('submit')
    await flushPromises()

    expect(create).toHaveBeenCalledWith(expect.objectContaining({ kind: 'income', category_id: 9, amount: '25.50' }))
    wrapper.unmount()
  })
})

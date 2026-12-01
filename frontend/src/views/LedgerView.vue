<script setup lang="ts">
import { computed, nextTick, onMounted, onUnmounted, ref, watch } from 'vue'
import EmeraldAmount from '@/components/EmeraldAmount.vue'
import BudgetAmountField from '@/components/BudgetAmountField.vue'
import bookIcon from '@/assets/minecraft/ledger/writable_book.png'
import calendarIcon from '@/assets/blockledger/ledger/calendar.svg'
import emeraldIcon from '@/assets/minecraft/ledger/emerald.png'
import foodIcon from '@/assets/minecraft/ledger/cooked_beef.png'
import studyIcon from '@/assets/minecraft/ledger/book.png'
import shoppingIcon from '@/assets/minecraft/ledger/gold_ingot.png'
import trafficIcon from '@/assets/minecraft/ledger/iron_pickaxe.png'
import entertainmentIcon from '@/assets/minecraft/ledger/music_disc_13.png'
import otherIcon from '@/assets/minecraft/ledger/purple_dye.png'
import bedIcon from '@/assets/blockledger/ledger/red_bed_icon.png'
import chestIcon from '@/assets/blockledger/ledger/chest_icon.png'
import editIcon from '@/assets/blockledger/ledger/icon_edit.svg'
import deleteIcon from '@/assets/blockledger/ledger/icon_delete.svg'
import incomeIcon from '@/assets/minecraft/ledger/emerald.png'
import { ApiError, ledgerApi, type Category, type Summary, type Transaction, type TransactionInput } from '@/services/api'
import { currentMonth, shanghaiDateTime, toApiDateTime } from '@/services/dates'
import { useAuthStore } from '@/stores/auth'
import { useAchievementsStore } from '@/stores/achievements'

const auth = useAuthStore()
const achievementStore = useAchievementsStore()
const month = ref(currentMonth())
const incomeCategories = ref<Category[]>([])
const expenseCategories = ref<Category[]>([])
const transactions = ref<Transaction[]>([])
const summary = ref<Summary | null>(null)
const plannedIncome = ref('0.00')
const expenseBudget = ref('0.00')
const savingsGoal = ref('0.00')
const loading = ref(false)
const saving = ref(false)
const error = ref('')
const notice = ref('')
let loadSequence = 0
const listElement = ref<HTMLElement | null>(null)
const listScrollTop = ref(0)
const listScrollMaximum = ref(0)

function updateListScroll() {
  const list = listElement.value
  listScrollTop.value = list?.scrollTop ?? 0
  listScrollMaximum.value = list ? Math.max(0, list.scrollHeight - list.clientHeight) : 0
}

function moveList(step: number) {
  if (!listElement.value) return
  listElement.value.scrollTop += step
  updateListScroll()
}

function seekList(event: Event) {
  if (!listElement.value) return
  listElement.value.scrollTop = Number((event.target as HTMLInputElement).value)
  updateListScroll()
}

watch([transactions, loading], async () => { await nextTick(); updateListScroll() }, { flush: 'post' })
onMounted(() => window.addEventListener('resize', updateListScroll))
onUnmounted(() => window.removeEventListener('resize', updateListScroll))

const editor = ref<HTMLDialogElement | null>(null)
const editorOpen = ref(false)
const editingId = ref<number | null>(null)
const kind = ref<'income' | 'expense'>('expense')
const amount = ref('')
const categoryId = ref('')
const occurredLocal = ref(shanghaiDateTime())
const note = ref('')
const availableCategories = computed(() => kind.value === 'income' ? incomeCategories.value : expenseCategories.value)
const categoryIcons: Record<string, string> = {
  '餐饮': foodIcon, '食品': foodIcon, '学习': studyIcon, '教育': studyIcon,
  '购物': shoppingIcon, '交通': trafficIcon, '娱乐': entertainmentIcon,
  '其他': otherIcon, '住宿': bedIcon, '工资': incomeIcon, '兼职': incomeIcon,
}
function categoryIcon(name: string, selectedKind: 'income' | 'expense' = kind.value): string {
  return categoryIcons[name] ?? (selectedKind === 'income' ? incomeIcon : otherIcon)
}

watch(() => auth.user, (user) => {
  if (user) void loadLedger()
  else { loadSequence++; transactions.value = []; summary.value = null }
}, { immediate: true })

watch(editorOpen, async (open) => {
  await nextTick()
  if (open && !editor.value?.open) editor.value?.showModal()
  if (!open && editor.value?.open) editor.value.close()
})

function reportError(value: unknown) {
  if (value instanceof ApiError && value.status === 401) {
    auth.logout()
    error.value = '登录已失效，请重新登录。'
  } else error.value = value instanceof Error ? value.message : '请求失败，请重试。'
}

async function loadLedger(): Promise<boolean> {
  const sequence = ++loadSequence
  month.value = currentMonth()
  loading.value = true
  error.value = ''
  try {
    const [income, expense, items, budget, monthSummary] = await Promise.all([
      ledgerApi.categories('income'), ledgerApi.categories('expense'),
      ledgerApi.transactions(month.value), ledgerApi.budget(month.value), ledgerApi.summary(month.value),
    ])
    if (sequence !== loadSequence) return false
    incomeCategories.value = income
    expenseCategories.value = expense
    transactions.value = items
    summary.value = monthSummary
    plannedIncome.value = budget.planned_income
    expenseBudget.value = budget.expense_budget
    savingsGoal.value = budget.savings_goal
    return true
  } catch (value) {
    if (sequence === loadSequence) reportError(value)
    return false
  } finally { if (sequence === loadSequence) loading.value = false }
}

function validMoney(value: string, allowZero: boolean): boolean {
  if (!/^(?:0|[1-9]\d{0,12})(?:\.\d{1,2})?$/.test(value)) return false
  return allowZero || !/^0(?:\.0{1,2})?$/.test(value)
}

function normalizeMoney(value: string): string {
  const [integer, fraction = ''] = value.split('.')
  return `${integer}.${fraction.padEnd(2, '0')}`
}

async function saveBudget() {
  if (!validMoney(plannedIncome.value, true) || !validMoney(expenseBudget.value, true) || !validMoney(savingsGoal.value, true)) {
    error.value = '预算须为非负金额，最多两位小数。'; return
  }
  saving.value = true; error.value = ''; notice.value = ''
  try {
    await ledgerApi.saveBudget(month.value, normalizeMoney(plannedIncome.value), normalizeMoney(expenseBudget.value), normalizeMoney(savingsGoal.value))
    if (await loadLedger()) notice.value = '本月设置已保存。'
    void achievementStore.load()
  } catch (value) { reportError(value) }
  finally { saving.value = false }
}

function startCreate() {
  editingId.value = null; kind.value = 'expense'; amount.value = ''
  categoryId.value = String(expenseCategories.value[0]?.id ?? '')
  occurredLocal.value = shanghaiDateTime(); note.value = ''; error.value = ''
  editorOpen.value = true
}

async function startEdit(item: Transaction) {
  error.value = ''
  try {
    const fresh = await ledgerApi.transaction(item.id)
    editingId.value = fresh.id; kind.value = fresh.kind; amount.value = fresh.amount
    categoryId.value = String(fresh.category_id)
    occurredLocal.value = shanghaiDateTime(fresh.occurred_at)
    note.value = fresh.note ?? ''; editorOpen.value = true
  } catch (value) { reportError(value) }
}

function onKindChange() { categoryId.value = String(availableCategories.value[0]?.id ?? '') }

function addQuickAmount(yuan: number) {
  const current = /^(?:0|[1-9]\d{0,12})(?:\.\d{1,2})?$/.test(amount.value) ? amount.value : '0'
  const [whole, fraction = ''] = current.split('.')
  const cents = BigInt(whole) * 100n + BigInt(fraction.padEnd(2, '0')) + BigInt(yuan) * 100n
  amount.value = `${cents / 100n}.${String(cents % 100n).padStart(2, '0')}`
}

async function saveTransaction() {
  if (!validMoney(amount.value, false)) { error.value = '金额须大于零，最多两位小数。'; return }
  if (!availableCategories.value.some((item) => String(item.id) === categoryId.value)) {
    error.value = '请选择对应的分类。'; return
  }
  if (!occurredLocal.value) { error.value = '请选择发生时间。'; return }
  const input: TransactionInput = {
    kind: kind.value, amount: normalizeMoney(amount.value), category_id: Number(categoryId.value),
    occurred_at: toApiDateTime(occurredLocal.value), note: note.value.trim() || null,
  }
  saving.value = true; error.value = ''; notice.value = ''
  try {
    if (editingId.value === null) await ledgerApi.createTransaction(input)
    else await ledgerApi.updateTransaction(editingId.value, input)
    editorOpen.value = false
    if (await loadLedger()) notice.value = '账目已保存，汇总已更新。'
    void achievementStore.load()
  } catch (value) { reportError(value) }
  finally { saving.value = false }
}

async function removeTransaction(item: Transaction) {
  if (!window.confirm('确定删除这笔账目吗？')) return
  error.value = ''; notice.value = ''
  try {
    await ledgerApi.deleteTransaction(item.id)
    if (await loadLedger()) notice.value = '账目已删除，汇总已更新。'
    void achievementStore.load()
  } catch (value) { reportError(value) }
}

function categoryName(item: Transaction): string {
  return [...incomeCategories.value, ...expenseCategories.value]
    .find((category) => category.id === item.category_id)?.name ?? '未知分类'
}
function shortDate(utcDateTime: string): string {
  const parts = new Intl.DateTimeFormat('zh-CN', {
    timeZone: 'Asia/Shanghai', month: 'numeric', day: 'numeric',
  }).formatToParts(new Date(utcDateTime))
  const month = parts.find((part) => part.type === 'month')?.value ?? ''
  const day = parts.find((part) => part.type === 'day')?.value ?? ''
  return `${month}月${day}日`
}
const monthLabel = computed(() => {
  const [year, value] = month.value.split('-')
  return `${year}年${Number(value)}月`
})
</script>
<template>
  <section class="book-spread" aria-label="本月记账书页">
    <div class="book-pane book-pane--left">
      <header class="book-pane__heading">
        <img :src="calendarIcon" alt="" aria-hidden="true" />
        <h2>本月设置</h2>
        <p class="ledger-month">{{ monthLabel }}</p>
      </header>
      <p v-if="auth.restoring" role="status">正在恢复登录…</p>
      <div v-else-if="!auth.user" class="ledger-empty">
        <p>登录后查看本月账目与预算。</p>
        <button class="book-action" type="button" @click="auth.openDialog()">登录 / 注册</button>
      </div>
      <template v-else>
        <form class="budget-form ledger-budget-form" @submit.prevent="saveBudget">
          <BudgetAmountField id="planned-income" v-model="plannedIncome" label="本月收入预算" :disabled="loading || saving" />
          <BudgetAmountField id="expense-budget" v-model="expenseBudget" label="本月支出预算" :disabled="loading || saving" />
          <BudgetAmountField id="savings-goal" v-model="savingsGoal" label="本月目标储蓄" :disabled="loading || saving" />
          <button class="book-action ledger-save" type="submit" :disabled="loading || saving">{{ saving ? '保存中…' : '保存设置' }}</button>
        </form>
      </template>
    </div>

    <div class="book-pane book-pane--right">
      <header class="book-pane__heading book-pane__heading--right">
        <img :src="bookIcon" alt="" aria-hidden="true" />
        <div><h1 aria-label="本月记账">本月支出记录</h1><p class="sr-only">本月收入和支出记录</p></div>
      </header>
      <p v-if="error && !editorOpen" class="ledger-feedback ledger-feedback--error" role="alert">{{ error }}</p>
      <p v-if="notice" class="ledger-feedback" role="status">{{ notice }}</p>
      <template v-if="auth.user">
        <button class="book-action ledger-add" type="button" aria-label="添加一项支出 / 收入" :disabled="loading" @click="startCreate">添加一项支出 / 收入</button>
        <p v-if="loading" role="status">正在加载本月数据…</p>
        <div v-else class="ledger-list-shell">
          <div ref="listElement" class="ledger-list" role="region" aria-label="本月账目列表，可上下滚动" tabindex="0" @scroll="updateListScroll">
          <div v-if="transactions.length === 0" class="ledger-empty ledger-empty--pixel">
            <img :src="chestIcon" alt="" aria-hidden="true" />
            <p>本月还没有记录</p>
            <small>点上面的按钮，记下第一笔收入或支出。</small>
          </div>
          <article v-for="item in transactions" :key="item.id" class="ledger-row">
            <img class="ledger-row__icon" :src="categoryIcon(categoryName(item), item.kind)" alt="" aria-hidden="true" />
            <div class="ledger-row__main">
              <strong>{{ categoryName(item) }}</strong>
              <small class="ledger-row__date">（{{ shortDate(item.occurred_at) }}）</small>
              <small v-if="item.note" class="ledger-row__note" :title="item.note">{{ item.note }}</small>
            </div>
            <EmeraldAmount :value="item.amount" :sign="item.kind === 'income' ? '+' : '-'" pixel :class="item.kind === 'income' ? 'ledger-money--income' : 'ledger-money--expense'" />
            <div class="ledger-row__actions">
              <button type="button" :aria-label="`编辑${categoryName(item)}账目`" @click="startEdit(item)"><img :src="editIcon" alt="" aria-hidden="true" /></button>
              <button type="button" :aria-label="`删除${categoryName(item)}账目`" @click="removeTransaction(item)"><img :src="deleteIcon" alt="" aria-hidden="true" /></button>
            </div>
          </article>
          </div>
          <div class="ledger-scroll" aria-label="账目滚动控件">
            <button type="button" aria-label="向上滚动账目" :disabled="listScrollMaximum === 0" @click="moveList(-54)">▲</button>
            <input type="range" min="0" :max="listScrollMaximum" :value="listScrollTop" :disabled="listScrollMaximum === 0"
              aria-label="拖动查看本月账目" @input="seekList" />
            <button type="button" aria-label="向下滚动账目" :disabled="listScrollMaximum === 0" @click="moveList(54)">▼</button>
          </div>
        </div>
        <section class="ledger-totals" :class="{ 'ledger-totals--negative': summary?.balance.startsWith('-') }" aria-label="本月汇总">
          <img class="ledger-totals__chest" :src="chestIcon" alt="" aria-hidden="true" />
          <dl>
            <div><dt>本月收入合计：</dt><dd><EmeraldAmount :value="summary?.actual_income" sign="+" pixel /></dd></div>
            <div><dt>本月支出合计：</dt><dd><EmeraldAmount :value="summary?.actual_expense" sign="-" pixel /></dd></div>
            <div class="ledger-balance"><dt>本月结余：</dt><dd><EmeraldAmount :value="summary?.balance" pixel /></dd></div>
          </dl>
        </section>
      </template>
      <div v-else class="ledger-empty">账目将在登录后显示。</div>
    </div>
  </section>

  <dialog ref="editor" class="transaction-dialog ledger-editor" aria-labelledby="transaction-title" @close="editorOpen = false">
    <form class="transaction-form" @submit.prevent="saveTransaction">
      <header class="ledger-editor__heading">
        <img :src="bookIcon" alt="" aria-hidden="true" />
        <h2 id="transaction-title">{{ editingId === null ? '添加记录' : '修改记录' }}</h2>
        <button class="ledger-editor__close" type="button" aria-label="关闭记录表单" @click="editorOpen = false">×</button>
      </header>
      <fieldset class="kind-field ledger-kind">
        <legend class="sr-only">类型</legend>
        <label :class="{ 'ledger-kind--selected': kind === 'income' }"><input v-model="kind" type="radio" value="income" @change="onKindChange" /><img :src="emeraldIcon" alt="" />收入</label>
        <label :class="{ 'ledger-kind--selected': kind === 'expense' }"><input v-model="kind" type="radio" value="expense" @change="onKindChange" /><img :src="foodIcon" alt="" />支出</label>
      </fieldset>
      <div class="ledger-category-picker" aria-label="分类图标选项">
        <button v-for="category in availableCategories" :key="category.id" type="button" :class="{ 'ledger-category-picker__selected': categoryId === String(category.id) }" :aria-label="`选择${category.name}分类`" :aria-pressed="categoryId === String(category.id)" @click="categoryId = String(category.id)">
          <img :src="categoryIcon(category.name)" alt="" aria-hidden="true" />
          <span>{{ category.name }}</span>
        </button>
      </div>
      <label class="ledger-category-select">分类
        <select v-model="categoryId" required>
          <option v-for="category in availableCategories" :key="category.id" :value="String(category.id)">{{ category.name }}</option>
        </select>
      </label>
      <div class="ledger-amount-line"><label>金额（CNY 绿宝石）
        <input v-model.trim="amount" inputmode="decimal" placeholder="0.00" required />
      </label><div class="ledger-quick-amount" aria-label="快速增加金额"><button v-for="value in [10, 50, 100]" :key="value" type="button" @click="addQuickAmount(value)">+{{ value }}</button></div></div>
      <label>备注（可选）
        <input v-model="note" maxlength="500" placeholder="输入备注（可选）" />
      </label>
      <label>发生时间（北京时间）
        <input v-model="occurredLocal" type="datetime-local" required />
      </label>
      <p v-if="error" class="form-message" role="alert">{{ error }}</p>
      <div class="transaction-form__actions">
        <button class="book-action book-action--plain" type="button" @click="editorOpen = false">取消</button>
        <button class="book-action ledger-editor__submit" type="submit" :disabled="saving">{{ saving ? '保存中…' : editingId === null ? '添加' : '保存记录' }}</button>
      </div>
    </form>
  </dialog>
</template>

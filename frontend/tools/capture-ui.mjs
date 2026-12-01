// 本地 UI 截图工具：登录测试账号后抓取书页截图，用于与参考图对照。
// 在 frontend/ 目录运行（依赖该目录的 playwright）：
//   node tools/capture-ui.mjs --out ../docs/visual-evidence/x.png --width 1672 --height 941
// 参数：--url --api --user --pass --out --width --height --seed --dialog --reduced --wait
import { chromium } from 'playwright'

function parseArgs(argv) {
  const args = {}
  for (let i = 0; i < argv.length; i += 1) {
    const key = argv[i]
    if (!key.startsWith('--')) continue
    const next = argv[i + 1]
    if (next === undefined || next.startsWith('--')) { args[key.slice(2)] = true } else { args[key.slice(2)] = next; i += 1 }
  }
  return args
}

const args = parseArgs(process.argv.slice(2))
const baseUrl = args.url || 'http://127.0.0.1:5173'
const apiBase = args.api || 'http://127.0.0.1:8000/api/v1'
const username = args.user || 'visual_qa'
const password = args.pass || 'VisualQa123!'
const width = Number(args.width || 1672)
const height = Number(args.height || 941)
const out = args.out || '../docs/visual-evidence/capture.png'
const waitMs = Number(args.wait || 1400)

async function call(path, { method = 'GET', body, token } = {}) {
  const headers = {}
  if (body !== undefined) headers['Content-Type'] = 'application/json'
  if (token) headers.Authorization = `Bearer ${token}`
  const response = await fetch(`${apiBase}${path}`, { method, headers, body: body === undefined ? undefined : JSON.stringify(body) })
  const text = await response.text()
  let payload = null
  try { payload = text ? JSON.parse(text) : null } catch { payload = text }
  if (!response.ok) return { ok: false, status: response.status, payload }
  return { ok: true, status: response.status, payload }
}

async function ensureAccount() {
  await call('/auth/register', { method: 'POST', body: { username, password } })
  const login = await call('/auth/login', { method: 'POST', body: { username, password } })
  if (!login.ok) throw new Error(`登录失败：${login.status} ${JSON.stringify(login.payload)}`)
  return login.payload.access_token
}

async function seed(token) {
  const today = new Date()
  const month = `${today.getFullYear()}-${String(today.getMonth() + 1).padStart(2, '0')}`
  await call(`/budgets/${month}`, {
    method: 'PUT', token,
    body: { planned_income: '12000.00', expense_budget: '25000.00', savings_goal: '28000.00' },
  })
  const income = await call('/categories?kind=income', { token })
  const expense = await call('/categories?kind=expense', { token })
  const pick = (list, name, fallbackIndex = 0) => {
    const found = list.find((item) => item.name === name)
    return (found ?? list[fallbackIndex]).id
  }
  const existing = await call(`/transactions?month=${month}`, { token })
  for (const item of existing.payload ?? []) await call(`/transactions/${item.id}`, { method: 'DELETE', token })

  const day = (d) => `${month}-${String(d).padStart(2, '0')}T09:20:00+08:00`
  // 与参考图相同的五个分类和金额，方便逐像素对照；备注留空以贴近参考图。
  const rows = [
    ['expense', '住宿', '1200.00', day(9)],
    ['income', '兼职收入', '2000.00', day(8)],
    ['expense', '学习', '299.00', day(6)],
    ['expense', '交通', '120.00', day(5)],
    ['expense', '餐饮', '560.00', day(3)],
  ]
  for (const [kind, category, amount, occurredAt] of rows) {
    const id = kind === 'income' ? pick(income.payload, category) : pick(expense.payload, category)
    await call('/transactions', {
      method: 'POST', token,
      body: { kind, amount, category_id: id, occurred_at: occurredAt, note: null },
    })
  }
}

/** 统计页截图用的半年账目：每月固定收入与多分类支出，方便看清柱图、饼图与趋势。 */
async function seedStatistics(token) {
  const today = new Date()
  const months = []
  for (let offset = 5; offset >= 0; offset -= 1) {
    const value = new Date(today.getFullYear(), today.getMonth() - offset, 1)
    months.push(`${value.getFullYear()}-${String(value.getMonth() + 1).padStart(2, '0')}`)
  }
  const income = await call('/categories?kind=income', { token })
  const expense = await call('/categories?kind=expense', { token })
  const pick = (list, name, fallbackIndex = 0) => (list.find((item) => item.name === name) ?? list[fallbackIndex]).id
  const salary = pick(income.payload, '工资')
  const partTime = pick(income.payload, '兼职收入', 1)
  const expenseIds = {
    餐饮: pick(expense.payload, '餐饮'),
    学习: pick(expense.payload, '学习'),
    购物: pick(expense.payload, '购物'),
    交通: pick(expense.payload, '交通'),
    娱乐: pick(expense.payload, '娱乐'),
    住宿: pick(expense.payload, '住宿'),
    其他: pick(expense.payload, '其他'),
  }
  for (const month of months) {
    const existing = await call(`/transactions?month=${month}`, { token })
    for (const item of existing.payload ?? []) await call(`/transactions/${item.id}`, { method: 'DELETE', token })
  }
  const profiles = [
    { salary: 3200, partTime: 0, expenses: [['餐饮', 560], ['学习', 299], ['购物', 240], ['交通', 120], ['娱乐', 86], ['住宿', 1200]] },
    { salary: 3600, partTime: 800, expenses: [['餐饮', 620], ['交通', 180], ['购物', 320], ['娱乐', 150], ['住宿', 1200]] },
    { salary: 2800, partTime: 0, expenses: [['餐饮', 480], ['学习', 499], ['交通', 240], ['住宿', 1200], ['其他', 90]] },
    { salary: 4200, partTime: 600, expenses: [['餐饮', 700], ['购物', 560], ['娱乐', 220], ['住宿', 1200]] },
    { salary: 3100, partTime: 0, expenses: [['餐饮', 540], ['学习', 199], ['交通', 160], ['住宿', 1200], ['娱乐', 88]] },
    { salary: 3500, partTime: 900, expenses: [['餐饮', 560], ['学习', 299], ['交通', 120], ['住宿', 1200], ['购物', 129]] },
  ]
  for (let index = 0; index < months.length; index += 1) {
    const month = months[index]
    const profile = profiles[index % profiles.length]
    await call('/transactions', {
      method: 'POST', token,
      body: { kind: 'income', amount: `${profile.salary}.00`, category_id: salary, occurred_at: `${month}-05T09:00:00+08:00`, note: null },
    })
    if (profile.partTime > 0) {
      await call('/transactions', {
        method: 'POST', token,
        body: { kind: 'income', amount: `${profile.partTime}.00`, category_id: partTime, occurred_at: `${month}-18T20:00:00+08:00`, note: null },
      })
    }
    let day = 4
    for (const [name, amount] of profile.expenses) {
      day += 2
      await call('/transactions', {
        method: 'POST', token,
        body: {
          kind: 'expense', amount: `${amount}.00`, category_id: expenseIds[name],
          occurred_at: `${month}-${String(day).padStart(2, '0')}T12:00:00+08:00`, note: null,
        },
      })
    }
  }
  await call(`/budgets/${months[months.length - 1]}`, {
    method: 'PUT', token,
    body: { planned_income: '12000.00', expense_budget: '4000.00', savings_goal: '28000.00' },
  })
}

/** 存钱罐截图用的数据：目标 5000，余额 3450（只在余额为 0 时写入，避免重复累加）。 */
async function seedSavings(token) {
  const current = await call('/savings', { token })
  if (!current.ok) throw new Error('读取储蓄失败：' + current.status)
  await call('/savings/goal', {
    method: 'PUT', token,
    body: { name: '新键盘', target_amount: '5000.00' },
  })
  if (Number(current.payload.balance) > 0) return
  const rows = [
    ['1200.00', '工资结余'],
    ['800.00', '兼职收入'],
    ['600.00', '少买一件'],
    ['500.00', '本月结余'],
    ['350.00', '零钱凑整'],
  ]
  for (const [amount, note] of rows) {
    await call('/savings/deposits', { method: 'POST', token, body: { amount, note } })
  }
}
/** 往期账单截图用的数据：最近 24 个月，每月 2 笔收入 + 3 笔支出，金额按月份错开。 */
async function seedHistory(token) {
  const income = await call('/categories?kind=income', { token })
  const expense = await call('/categories?kind=expense', { token })
  const pick = (list, name, fallbackIndex = 0) => (list.find((item) => item.name === name) ?? list[fallbackIndex]).id
  const salary = pick(income.payload, '工资')
  const partTime = pick(income.payload, '兼职收入', 1)
  const expenseIds = {
    餐饮: pick(expense.payload, '餐饮'),
    学习: pick(expense.payload, '学习'),
    购物: pick(expense.payload, '购物'),
    交通: pick(expense.payload, '交通'),
    娱乐: pick(expense.payload, '娱乐'),
    住宿: pick(expense.payload, '住宿'),
  }
  const today = new Date()
  for (let offset = 23; offset >= 0; offset -= 1) {
    const date = new Date(today.getFullYear(), today.getMonth() - offset, 1)
    const month = date.getFullYear() + '-' + String(date.getMonth() + 1).padStart(2, '0')
    const existing = await call('/transactions?month=' + month, { token })
    for (const item of existing.payload ?? []) await call('/transactions/' + item.id, { method: 'DELETE', token })
    const index = 23 - offset
    const salaryAmount = 3000 + (index % 5) * 260
    const rows = [
      ['income', salary, salaryAmount + '.00', month + '-05T09:00:00+08:00'],
      ['income', partTime, (400 + (index % 3) * 120) + '.00', month + '-16T20:00:00+08:00'],
      ['expense', expenseIds['住宿'], '1200.00', month + '-03T12:00:00+08:00'],
      ['expense', expenseIds['餐饮'], (480 + (index % 4) * 60) + '.00', month + '-11T12:00:00+08:00'],
      ['expense', expenseIds[index % 2 === 0 ? '购物' : '学习'], (180 + (index % 6) * 55) + '.00', month + '-21T12:00:00+08:00'],
    ]
    for (const [kind, category, amount, occurredAt] of rows) {
      await call('/transactions', {
        method: 'POST', token,
        body: { kind, amount, category_id: category, occurred_at: occurredAt, note: null },
      })
    }
  }
}
const token = await ensureAccount()
if (args.seed) await seed(token)
if (args['seed-stats']) await seedStatistics(token)
if (args['seed-savings']) await seedSavings(token)
if (args['seed-history']) await seedHistory(token)

const browser = await chromium.launch({ channel: 'chrome', headless: true })
const context = await browser.newContext({
  viewport: { width, height },
  deviceScaleFactor: 1,
  reducedMotion: args.reduced ? 'reduce' : 'no-preference',
})
const SEEN_IDS = [
  'first-entry', 'record-10', 'record-100', 'streak-7', 'record-500', 'first-savings',
  'savings-500', 'savings-5000', 'savings-10000', 'goal-complete', 'first-budget',
  'balanced-month', 'budget-streak-3', 'stats-12', 'bookshelves-6', 'bookshelves-12',
  'streak-30', 'savings-100000', 'unlock-all',
]

await context.addInitScript(({ token: accessToken, suppressToasts, seenIds }) => {
  try {
    sessionStorage.setItem('blockledger_access_token', accessToken)
    if (suppressToasts && !localStorage.getItem('blockledger_achievements_seen')) {
      localStorage.setItem('blockledger_achievements_seen', JSON.stringify(seenIds))
    }
  } catch {
    // about:blank 等场景没有可用的 storage，忽略即可。
  }
}, { token, suppressToasts: Boolean(args['no-toast']), seenIds: SEEN_IDS })
const page = await context.newPage()
const errors = []
page.on('pageerror', (error) => errors.push(String(error)))
await page.goto(`${baseUrl}${args.path || '/'}`, { waitUntil: 'networkidle' })
await page.waitForTimeout(waitMs)
if (args['no-toast']) {
  // 兜底：如果仍有提示条（例如队列在脚本注入之前就已入队），逐条关掉。
  await page.waitForTimeout(600)
  for (let i = 0; i < 4; i += 1) {
    const close = page.locator('.achievement-toast__close')
    if (await close.count() === 0) break
    await close.first().click()
    await page.waitForTimeout(400)
  }
  await page.waitForTimeout(200)
}
if (args.click) {
  await page.locator(args.click).first().click()
  await page.waitForTimeout(500)
}
if (args.hover) {
  await page.locator(args.hover).first().hover()
  await page.waitForTimeout(400)
}
if (args.dialog) {
  await page.getByRole('button', { name: '添加一项支出 / 收入' }).click()
  await page.waitForTimeout(700)
}
if (args.measure) {
  const boxes = await page.evaluate(() => {
    const result = {}
    const pick = (selector, limit = 3) => {
      const nodes = [...document.querySelectorAll(selector)].slice(0, limit)
      return nodes.map((node) => {
        const rect = node.getBoundingClientRect()
        const style = getComputedStyle(node)
        return {
          text: (node.textContent || '').trim().slice(0, 24),
          x: Math.round(rect.x), y: Math.round(rect.y),
          w: Math.round(rect.width), h: Math.round(rect.height),
          scrollW: node.scrollWidth, clientW: node.clientWidth,
          scrollH: node.scrollHeight, clientH: node.clientHeight,
          font: style.fontSize,
        }
      })
    }
    result.rightPage = pick('.book-pane--right', 1)
    result.leftPage = pick('.book-pane--left', 1)
    result.list = pick('.ledger-list', 1)
    result.row = pick('.ledger-row', 2)
    result.rowMain = pick('.ledger-row__main', 2)
    result.amount = pick('.ledger-row > .emerald-amount', 2)
    result.actions = pick('.ledger-row__actions', 1)
    result.totals = pick('.ledger-totals', 1)
    result.addButton = pick('.ledger-add', 1)
    result.heading = pick('.book-pane--left .book-pane__heading', 1)
    result.month = pick('.ledger-month', 1)
    result.player = pick('.player-slot', 1)
    result.masthead = pick('.masthead', 1)
    result.plaque = pick('.masthead__plaque', 1)
    result.wordmark = pick('.masthead__wordmark', 1)
    result.slogan = pick('.emerald-counter', 1)
    result.book = pick('.book--open', 1)
    result.achievementView = pick('.achievement-view', 1)
    result.achievementHeader = pick('.achievement-header', 1)
    result.achievementTabs = pick('.achievement-tabs', 1)
    result.achievementPanel = pick('.achievement-panel', 1)
    result.achievementStage = pick('.achievement-stage', 1)
    result.book = pick('.book--ledger', 1)
    result.sidebar = pick('.sidebar', 1)
    return result
  })
  console.log(JSON.stringify(boxes, null, 2))
}
await page.screenshot({ path: out })
console.log(JSON.stringify({ out, width, height, errors }, null, 2))
await browser.close()

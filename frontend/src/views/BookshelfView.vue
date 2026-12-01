<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import bookIcon from '@/assets/minecraft/ledger/book.png'
import emeraldIcon from '@/assets/minecraft/ledger/emerald.png'
import { BOOK_COLORS, bookColor, bookLabel, shelfRows, type MonthSummary } from '@/features/history'
import { historyApi, ledgerApi, type Transaction } from '@/services/api'

const months = ref<MonthSummary[]>([])
const loading = ref(false)
const error = ref('')

const rows = computed(() => {
  const shelves = shelfRows(months.value)
  // Fill the visible cabinet and the last row with empty shelves, never fake months.
  const count = Math.max(9, Math.ceil(shelves.length / 3) * 3)
  while (shelves.length < count) shelves.push([null, null, null])
  return shelves
})
const hasMonths = computed(() => months.value.length > 0)

const scrollRef = ref<HTMLElement | null>(null)
const canScrollUp = ref(false)
const canScrollDown = ref(false)
const thumbStyle = ref({ height: '100%', top: '0%' })
const shelfHeight = ref(140)
let resizeObserver: ResizeObserver | undefined

function updateScrollState() {
  const el = scrollRef.value
  if (!el) return
  shelfHeight.value = Math.max(96, (el.clientHeight - 15) / 3)
  const ratio = Math.min(1, el.clientHeight / el.scrollHeight)
  thumbStyle.value = { height: `${ratio * 100}%`, top: `${el.scrollTop / el.scrollHeight * 100}%` }
  canScrollUp.value = el.scrollTop > 4
  canScrollDown.value = el.scrollTop + el.clientHeight < el.scrollHeight - 4
}

function scrollBy(direction: -1 | 1) {
  const el = scrollRef.value
  if (!el) return
  el.scrollBy({ top: direction * el.clientHeight * 0.8, behavior: 'smooth' })
  window.setTimeout(updateScrollState, 360)
}

async function load() {
  loading.value = true
  error.value = ''
  try {
    months.value = await historyApi.months()
    requestAnimationFrame(() => {
      updateScrollState()
      if (scrollRef.value) {
        resizeObserver?.disconnect()
        resizeObserver = new ResizeObserver(updateScrollState)
        resizeObserver.observe(scrollRef.value)
      }
    })
  } catch (value) {
    error.value = value instanceof Error ? value.message : '往期账单加载失败。'
  } finally {
    loading.value = false
  }
}

const dialogMonth = ref<MonthSummary | null>(null)
const dialogTransactions = ref<Transaction[]>([])
const dialogLoading = ref(false)
const dialogError = ref('')

const dialogLabel = computed(() => {
  if (!dialogMonth.value) return ''
  const { year, month } = bookLabel(dialogMonth.value.month)
  return `${year} 年 ${month} 月`
})

async function openMonth(item: MonthSummary) {
  dialogMonth.value = item
  dialogTransactions.value = []
  dialogError.value = ''
  dialogLoading.value = true
  try {
    dialogTransactions.value = await ledgerApi.transactions(item.month)
  } catch (value) {
    dialogError.value = value instanceof Error ? value.message : '该月账目加载失败。'
  } finally {
    dialogLoading.value = false
  }
}

function closeDialog() {
  dialogMonth.value = null
  dialogTransactions.value = []
}

/** 金额格式化：整数不显示小数，和账本页的读法一致。 */
function formatMoney(value: string): string {
  const number = Number(value)
  if (!Number.isFinite(number)) return value
  return number.toLocaleString('zh-CN', { maximumFractionDigits: 2 })
}

function formatDate(iso: string): string {
  const date = new Date(iso)
  if (Number.isNaN(date.getTime())) return iso
  return `${date.getMonth() + 1} 月 ${date.getDate()} 日`
}

onMounted(load)
onBeforeUnmount(() => {
  dialogMonth.value = null
  resizeObserver?.disconnect()
})
</script>

<template>
  <section class="history-view" aria-label="往期账单">
    <header class="history-header">
      <img :src="bookIcon" alt="" aria-hidden="true" />
      <h1>往期账单</h1>
      <p class="history-header__hint">点击书本查看该月账本</p>
    </header>

    <p v-if="error" class="history-note history-note--error" role="alert">
      {{ error }}
      <button class="history-link" type="button" @click="load()">重试</button>
    </p>

    <template v-else>
      <div class="history-bookcase">
        <div ref="scrollRef" class="history-scroll" @scroll="updateScrollState">
          <div class="history-shelves" :style="{ '--shelf-height': `${shelfHeight}px` }" :aria-label="`共 ${months.length} 个月的账本`">
            <section v-for="(row, rowIndex) in rows" :key="rowIndex" class="history-shelf">
              <div v-for="(slot, slotIndex) in row" :key="slotIndex" class="history-slot" :class="{ 'history-slot--empty': !slot }">
                <button
                  v-if="slot" type="button" class="history-book"
                  :style="{ '--book-color': bookColor(slot.month) }"
                  :aria-label="`${slot.month} 账本，收入 ${slot.income}，支出 ${slot.expense}`"
                  @click="openMonth(slot)"
                >
                  <span class="history-book__pages" aria-hidden="true" />
                  <span class="history-book__year">{{ bookLabel(slot.month).year }}</span>
                  <span class="history-book__month">{{ bookLabel(slot.month).month.padStart(2, '0') }}</span>
                </button>
                <span
                  v-else class="history-book history-book--placeholder" aria-hidden="true"
                  :style="{ '--book-color': BOOK_COLORS[(rowIndex * 3 + slotIndex) % BOOK_COLORS.length] }"
                />
              </div>
            </section>
          </div>
        </div>

        <div class="history-scrollbar">
          <button type="button" aria-label="上一排书架" :disabled="!canScrollUp" @click="scrollBy(-1)">︿</button>
          <div class="history-scrollbar__track" aria-hidden="true">
            <span class="history-scrollbar__thumb" :style="thumbStyle" />
          </div>
          <button type="button" aria-label="下一排书架" :disabled="!canScrollDown" @click="scrollBy(1)">﹀</button>
        </div>
      </div>

      <p v-if="loading" class="history-note" role="status">正在翻找账本…</p>
      <p v-else-if="!hasMonths" class="history-note">
        还没有记账记录，保存后对应书本会显示年月。
      </p>
    </template>

    <div v-if="dialogMonth" class="history-dialog-layer" @click.self="closeDialog">
      <section class="history-dialog" role="dialog" aria-modal="true" :aria-label="`${dialogLabel} 账本`">
        <header class="history-dialog__head">
          <img :src="bookIcon" alt="" aria-hidden="true" />
          <h2>{{ dialogLabel }}</h2>
          <button class="history-dialog__close" type="button" aria-label="关闭" @click="closeDialog">×</button>
        </header>
        <dl class="history-dialog__totals">
          <div><dt>收入</dt><dd class="history-dialog__income">{{ formatMoney(dialogMonth.income) }}</dd></div>
          <div><dt>支出</dt><dd class="history-dialog__expense">{{ formatMoney(dialogMonth.expense) }}</dd></div>
          <div>
            <dt>结余</dt>
            <dd class="history-dialog__balance">
              {{ formatMoney(dialogMonth.balance) }}
              <img :src="emeraldIcon" alt="" aria-hidden="true" />
            </dd>
          </div>
        </dl>
        <p v-if="dialogLoading" class="history-note" role="status">正在读取该月账目…</p>
        <p v-else-if="dialogError" class="history-note history-note--error" role="alert">{{ dialogError }}</p>
        <ul v-else class="history-dialog__list">
          <li v-for="item in dialogTransactions" :key="item.id" class="history-dialog__row">
            <span class="history-dialog__date">{{ formatDate(item.occurred_at) }}</span>
            <span class="history-dialog__note">{{ item.note || (item.kind === 'income' ? '收入' : '支出') }}</span>
            <span class="history-dialog__amount" :class="`history-dialog__amount--${item.kind}`">
              {{ item.kind === 'income' ? '+' : '−' }}{{ formatMoney(item.amount) }}
            </span>
          </li>
          <li v-if="dialogTransactions.length === 0" class="history-dialog__empty">该月没有账目。</li>
        </ul>
      </section>
    </div>
  </section>
</template>

<style scoped>
.history-view {
  position: relative;
  z-index: 1;
  display: flex;
  flex-direction: column;
  gap: 12px;
  height: 100%;
  overflow: hidden;
  padding: 47px 62px 46px 69px;
  color: #24180f;
  font-family: 'SimHei', 'Microsoft YaHei', sans-serif;
  font-synthesis: weight;
}

/* 与本月记账左页标题同款：54px 图标、39px 黑体标题、底部一条棕色分隔线。 */
.history-header {
  display: flex;
  align-items: center;
  gap: 10px;
  flex: none;
  min-height: 54px;
  height: 54px;
  padding: 0 0 8px;
  border-bottom: 0;
}

.history-header img {
  width: 54px;
  height: 54px;
  flex: none;
  image-rendering: pixelated;
  filter: drop-shadow(2px 3px 0 #00000026);
}

.history-header h1 {
  margin: 0;
  color: #2d1d13;
  font-size: 39px;
  font-weight: 900;
  line-height: 1;
  letter-spacing: .01em;
  text-shadow: 1px 1px #e8c788;
}

.history-header__hint {
  margin: 0 0 0 auto;
  padding-right: 6px;
  color: #6d5335;
  font-size: clamp(13px, 1.1vw, 17px);
  font-weight: 900;
}

.history-bookcase {
  display: flex;
  flex: 1;
  gap: 14px;
  min-height: 0;
}


/* Continuous cabinet: shared golden rails around recessed three-book bays. */
.history-scroll {
  flex: 1;
  min-width: 0;
  min-height: 0;
  overflow-y: auto;
  scrollbar-width: none;
  border: 3px solid #87602c;
  box-shadow: inset 2px 2px #efc679, 0 2px #b78a47;
  background: #b78236;
}
.history-scroll::-webkit-scrollbar { width: 0; }
.history-shelves {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  grid-auto-rows: var(--shelf-height, 140px);
  gap: 0;
  padding: 0 13px;
  border-top: 15px solid #d2a252;
  border-bottom: 15px solid #c99a4e;
  min-height: 100%;
  background:
    linear-gradient(90deg, #f2c16c60, transparent 6%, #663d1c20 35%, transparent 65%, #e5af5c60),
    url('@/assets/minecraft/ledger/shelf_wood.png');
  background-size: auto, 180px 180px;
  image-rendering: pixelated;
}
.history-shelf {
  position: relative;
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 7%;
  margin: 0;
  padding: 10px 8% 0;
  border: 0;
  border-right: 20px solid #b88539;
  border-bottom: 20px solid #c2944b;
  border-radius: 0;
  background: linear-gradient(90deg, #26180c, #463016 48%, #251a0c);
  box-shadow: inset 8px 9px #1b120a88, inset -5px 0 #130c0790;
}
.history-shelf::before {
  content: ''; position: absolute; right: -20px; top: 0; bottom: 0; width: 20px;
  background: linear-gradient(90deg, #ebba6660 0 4px, transparent 4px 15px, #73481d30 15px);
  pointer-events: none;
}
.history-shelf:nth-child(3n) { border-right: 0; }
.history-shelf:nth-child(3n)::before { display: none; }
.history-shelf::after {
  content: '';
  position: absolute;
  pointer-events: none;
  bottom: -20px; left: 0; right: -20px; height: 20px;
  background: linear-gradient(90deg, #e5b15b 0 8%, #cf9949 8% 34%, #d8a64e 34% 72%, #bf883b 72% 90%, #e1ad55 90%);
  box-shadow: inset 0 3px #f0c46a80, inset 0 -3px #82552155;
}
.history-shelf:nth-child(3n)::after { right: 0; }
.history-slot { position: relative; display: flex; align-items: end; justify-content: center; min-height: 0; }
.history-slot:has(.history-book)::before {
  content: ''; position: absolute; bottom: 0; left: -12%; width: 21%; height: 76%;
  background: linear-gradient(0deg, #355523 0 20%, #bc8f26 20% 28%, #783421 28% 60%, #c9a334 60% 69%, #51221c 69%);
  box-shadow: inset 3px 0 #0006; opacity: .85;
}
.history-slot:nth-child(2)::before { height: 91%; background-color: #22506c; filter: hue-rotate(95deg); }
.history-slot:nth-child(3)::before { height: 68%; filter: hue-rotate(190deg); }
.history-book {
  position: relative; display: flex; flex-direction: column; align-items: center; justify-content: center;
  flex: none; gap: 3px; width: 100%; height: 93%; margin: 0; padding: 10px 0 8px;
  border: 0; border-radius: 0;
  background:
    linear-gradient(90deg, #0007 0 6%, #ffffff15 6% 16%, transparent 16% 76%, #0003 76% 88%, #0007 88%),
    linear-gradient(0deg, #b8801b 0 3%, #e6b737 3% 12%, transparent 12% 76%, #e5ba38 76% 85%, transparent 85% 96%, #0004 96%),
    var(--book-color, #a8382c);
  box-shadow: 3px 0 #160e0b99, inset 0 4px #0003;
  color: #fffdeb;
  font: 400 clamp(18px, 1.55vw, 26px)/1.05 'BlockLedger Minecraft Numeric', Consolas, monospace;
  font-synthesis: none;
  text-shadow: 2px 2px #352918;
  cursor: pointer;
}
.history-slot:nth-child(2) .history-book { height: 96%; }
.history-slot:nth-child(3) .history-book { height: 94%; }
.history-book--placeholder { cursor: default; }
.history-book:not(.history-book--placeholder):hover { filter: brightness(1.18); transform: translateY(-3px); }
.history-book:focus-visible { outline: 3px solid #ffe081; outline-offset: 2px; z-index: 2; }
.history-book__pages { display: none; }
.history-book__year { margin: 0; font-size: .86em; letter-spacing: -1px; }
.history-book__month { font-size: 1.08em; }
.history-scrollbar { display: flex; flex-direction: column; align-items: center; gap: 14px; width: 38px; flex: none; padding: 5px 0; }
.history-scrollbar button {
  width: 38px; height: 38px; flex: none; padding: 0;
  border: 3px solid; border-color: #f6edcf #353432 #353432 #f6edcf;
  box-shadow: inset 0 0 0 2px #9c988b, 1px 2px #37291e;
  background: #676765; color: #fffdf4; font: 900 26px/1 sans-serif; cursor: pointer;
}
.history-scrollbar button:disabled { filter: brightness(.85); cursor: default; }
.history-scrollbar button:focus-visible { outline: 3px solid #ffe081; }
.history-scrollbar__track { position: relative; flex: 1; width: 22px; border: 3px solid #59472f; background: #75634a; box-shadow: inset 2px 0 #2d2823; }
.history-scrollbar__thumb { position: absolute; left: -3px; width: 22px; min-height: 12px; border: 3px solid; border-color: #fffdf4 #928777 #928777 #fffdf4; background: #dedbd2; }

.history-note {
  margin: 0;
  color: #7d6b4d;
  font-size: clamp(13px, 1.1vw, 16px);
  font-weight: 900;
  text-align: center;
}

.history-note--error {
  color: #8d3028;
}

.history-note--empty {
  display: flex;
  flex: 1;
  align-items: center;
  justify-content: center;
  min-height: 120px;
  border: 3px dashed #c3a173;
  border-radius: 8px;
  background: #f3e6c680;
  font-size: clamp(14px, 1.2vw, 18px);
}

.history-link {
  border: 0;
  background: none;
  color: #8a3b1f;
  font: inherit;
  font-weight: 900;
  text-decoration: underline;
  cursor: pointer;
}

.history-dialog-layer {
  position: fixed;
  inset: 0;
  z-index: 30;
  display: grid;
  place-items: center;
  background: #0b0906b0;
}

.history-dialog {
  display: flex;
  flex-direction: column;
  gap: 10px;
  width: min(560px, 92vw);
  max-height: min(78vh, 620px);
  padding: 16px 18px 18px;
  border: 4px solid #8a6236;
  border-radius: 12px;
  box-shadow: inset 0 0 0 3px #fbf0cf, inset 0 0 0 5px #c9a978, 0 8px 0 #4a3320;
  background: #f2e0b4;
}

.history-dialog__head {
  display: flex;
  align-items: center;
  gap: 10px;
  padding-bottom: 8px;
  border-bottom: 3px solid #c39b64;
}

.history-dialog__head img {
  width: 38px;
  height: 38px;
  image-rendering: pixelated;
}

.history-dialog__head h2 {
  margin: 0;
  color: #2d1d13;
  font-size: 26px;
  font-weight: 900;
}

.history-dialog__close {
  margin-left: auto;
  width: 32px;
  height: 32px;
  border: 3px solid #4a4743;
  background: #8f8d84;
  color: #241f19;
  font: 900 18px/1 Georgia, serif;
  cursor: pointer;
}

.history-dialog__totals {
  display: flex;
  gap: 18px;
  margin: 0;
}

.history-dialog__totals div {
  display: flex;
  align-items: baseline;
  gap: 6px;
}

.history-dialog__totals dt {
  color: #6d5335;
  font-size: 14px;
  font-weight: 900;
}

.history-dialog__totals dd {
  margin: 0;
  font: 900 20px/1 'BlockLedger Minecraft Numeric', Consolas, monospace;
  font-synthesis: none;
}

.history-dialog__income { color: #2f7a2a; }
.history-dialog__expense { color: #a83226; }
.history-dialog__balance { color: #8a6410; }

.history-dialog__balance img {
  width: 18px;
  height: 18px;
  image-rendering: pixelated;
  vertical-align: -2px;
}

.history-dialog__list {
  display: flex;
  flex-direction: column;
  gap: 2px;
  min-height: 0;
  margin: 0;
  padding: 0;
  overflow-y: auto;
  list-style: none;
}

.history-dialog__row {
  display: grid;
  grid-template-columns: 84px minmax(0, 1fr) auto;
  align-items: center;
  gap: 10px;
  padding: 3px 0;
  border-bottom: 2px solid #d7bd8d;
  font-size: 15px;
  font-weight: 800;
}

.history-dialog__date { color: #6d5335; }

.history-dialog__note {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.history-dialog__amount {
  font-family: 'BlockLedger Minecraft Numeric', Consolas, monospace;
  font-synthesis: none;
}

.history-dialog__amount--income { color: #2f7a2a; }
.history-dialog__amount--expense { color: #a83226; }

.history-dialog__empty {
  padding: 10px 0;
  color: #7d6b4d;
  font-weight: 800;
  text-align: center;
}

@media (max-height: 900px) {
  .history-view { gap: 5px; padding: 25px 52px 34px 57px; }

}

@media (max-width: 1100px) {
  .history-view { height: auto; }
  .history-bookcase { height: 520px; }
  .history-shelves { grid-template-columns: repeat(3, minmax(0, 1fr)); }
}

@media (max-width: 580px) {
  .history-header { height: auto; min-height: 56px; flex-wrap: wrap; gap: 8px; }
  .history-header__hint { display: none; }
  .history-shelves { grid-template-columns: minmax(0, 1fr); }
  .history-book { font-size: 13px; }
  .history-view {
    height: auto;
    margin: 10px;
    padding: 18px 14px 22px;
    border: 4px solid #a98b5f;
    box-shadow: inset 0 0 0 3px #f3e2b8, 0 3px 0 #6d4b2a;
    background: #f0dfba;
  }
  .history-header h1 { font-size: 28px; }
  .history-header img { width: 40px; height: 40px; }
  .history-bookcase { height: 460px; }
  .history-shelf { border-right: 0; }
  .history-shelf::after { right: 0; }
}
</style>

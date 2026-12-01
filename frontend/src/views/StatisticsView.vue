<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import * as echarts from 'echarts/core'
import { BarChart, LineChart, PieChart } from 'echarts/charts'
import { GridComponent, LegendComponent, TooltipComponent } from 'echarts/components'
import { CanvasRenderer } from 'echarts/renderers'
import chartIcon from '@/assets/blockledger/ledger/chart_icon.svg'
import chestIcon from '@/assets/blockledger/ledger/chest_icon.png'
import emeraldIcon from '@/assets/minecraft/ledger/emerald.png'
import goldIngotIcon from '@/assets/minecraft/ledger/gold_ingot.png'
import arrowUpIcon from '@/assets/blockledger/ledger/icon_arrow_up.svg'
import arrowDownIcon from '@/assets/blockledger/ledger/icon_arrow_down.svg'
import { statisticsApi, type StatisticsPayload } from '@/services/api'
import { currentMonth } from '@/services/dates'
import {
  axisMoney,
  bucketLabel,
  categoryShares,
  chartCategories,
  cumulativeTrend,
  moneyText,
  visibleBuckets,
} from '@/features/statistics'

echarts.use([
  BarChart,
  LineChart,
  PieChart,
  GridComponent,
  LegendComponent,
  TooltipComponent,
  CanvasRenderer,
])

const FONT = "'SimHei', 'Microsoft YaHei', sans-serif"

const PIXEL_FONT = "'BlockLedger Minecraft Numeric', 'SimHei', monospace"

const scope = ref<'year' | 'month'>('year')
const [initialYear, initialMonth] = currentMonth().split('-')
const year = ref(Number(initialYear))
const month = ref(currentMonth())
const stats = ref<StatisticsPayload | null>(null)
const loading = ref(false)
const error = ref('')

const period = computed(() => (scope.value === 'year' ? String(year.value) : month.value))
const periodLabel = computed(() => {
  if (scope.value === 'year') return `${year.value} 年`
  const [valueYear, valueMonth] = month.value.split('-')
  return `${valueYear} 年 ${Number(valueMonth)} 月`
})
const shares = computed(() => (stats.value ? categoryShares(chartCategories(stats.value)) : []))
const buckets = computed(() => (stats.value ? visibleBuckets(stats.value) : []))
const trend = computed(() => (stats.value ? cumulativeTrend(buckets.value, stats.value.scope) : []))
const bucketLabels = computed(() => buckets.value.map((bucket) => bucketLabel(bucket.key, stats.value?.scope ?? 'year')))
const hasData = computed(() => {
  if (!stats.value) return false
  return stats.value.categories.length > 0
})

const pieEl = ref<HTMLDivElement | null>(null)
const barEl = ref<HTMLDivElement | null>(null)
const trendEl = ref<HTMLDivElement | null>(null)
const gridEl = ref<HTMLDivElement | null>(null)

let pieChart: echarts.ECharts | null = null
let barChart: echarts.ECharts | null = null
let trendChart: echarts.ECharts | null = null
let observer: ResizeObserver | null = null

const textStyle = { fontFamily: FONT, fontWeight: 700 as const, color: '#3a2717' }

function axisCommon() {
  return {
    axisLine: { lineStyle: { width: 3, color: '#7a5a34' } },
    axisTick: { show: false },
    axisLabel: { fontFamily: PIXEL_FONT, fontWeight: 400, fontSize: 16, color: '#3f2a17' },
  }
}

function renderPie() {
  if (!pieChart || !stats.value) return
  pieChart.setOption({
    textStyle,
    tooltip: {
      trigger: 'item',
      backgroundColor: '#0d0c0a',
      borderColor: '#706e64',
      borderWidth: 2,
      textStyle: { color: '#f4ecd8', fontFamily: FONT, fontWeight: 800, fontSize: 15 },
      formatter: (params: unknown) => {
        const item = params as { name: string; value: number; percent: number }
        return `${item.name}：${moneyText(String(item.value))} 绿宝石（${item.percent}%）`
      },
    },
    series: [
      {
        type: 'pie',
        radius: ['0%', '96%'],
        center: ['50%', '50%'],
        avoidLabelOverlap: true,
        itemStyle: { borderColor: '#382719', borderWidth: 4, shadowColor: '#795323', shadowBlur: 0, shadowOffsetY: 5 },
        label: {
          show: true,
          position: 'inside',
          formatter: (params: unknown) => {
            const item = params as { percent: number }
            return item.percent >= 5 ? `${Math.round(item.percent)}%` : ''
          },
          color: '#fffdf4',
          fontFamily: PIXEL_FONT,
          fontWeight: 400,
          fontSize: 22,
          textBorderColor: '#655764',
          textBorderWidth: 2,
        },
        labelLine: { show: false },
        data: shares.value.map((item) => ({
          name: item.name,
          value: Number(item.amount),
          itemStyle: { color: item.color },
        })),
      },
    ],
  }, true)
}

function renderBars() {
  if (!barChart || !stats.value) return
  const incomes = buckets.value.map((bucket) => Number(bucket.income))
  const expenses = buckets.value.map((bucket) => Number(bucket.expense))
  barChart.setOption({
    textStyle,
    grid: { left: 8, right: 12, top: 25, bottom: 6, containLabel: true },
    tooltip: {
      trigger: 'axis',
      backgroundColor: '#0d0c0a',
      borderColor: '#706e64',
      borderWidth: 2,
      textStyle: { color: '#f4ecd8', fontFamily: FONT, fontWeight: 800, fontSize: 15 },
      valueFormatter: (value: unknown) => moneyText(String(value)),
    },
    legend: {
      top: 0,
      right: 0,
      itemWidth: 16,
      itemHeight: 16,
      itemGap: 12,
      icon: 'rect',
      textStyle: { color: '#3a2717', fontFamily: FONT, fontWeight: 900, fontSize: 15 },
    },
    xAxis: { type: 'category', data: bucketLabels.value, ...axisCommon() },
    yAxis: {
      type: 'value',
      ...axisCommon(),
      splitLine: { lineStyle: { color: '#c9b389', width: 1 } },
      axisLabel: {
        fontFamily: PIXEL_FONT, fontWeight: 400, fontSize: 15, color: '#4a3218',
        formatter: (value: number) => axisMoney(value),
      },
    },
    series: [
      {
        name: '收入',
        type: 'bar',
        data: incomes,
        barMaxWidth: 46,
        itemStyle: { color: new echarts.graphic.LinearGradient(0, 0, 1, 0, [{ offset: 0, color: '#a6ef65' }, { offset: .22, color: '#5bb933' }, { offset: 1, color: '#329019' }]), borderRadius: [7, 7, 2, 2], borderColor: '#507b39', borderWidth: 2, shadowColor: '#70572a66', shadowOffsetX: 2 },
      },
      {
        name: '支出',
        type: 'bar',
        data: expenses,
        barMaxWidth: 46,
        itemStyle: { color: new echarts.graphic.LinearGradient(0, 0, 1, 0, [{ offset: 0, color: '#ffa479' }, { offset: .22, color: '#f0654c' }, { offset: 1, color: '#d63c30' }]), borderRadius: [7, 7, 2, 2], borderColor: '#a35b4c', borderWidth: 2 },
      },
    ],
  }, true)
}

function renderTrend() {
  if (!trendChart || !stats.value) return
  trendChart.setOption({
    textStyle,
    grid: { left: 8, right: 14, top: 12, bottom: 6, containLabel: true },
    tooltip: {
      trigger: 'axis',
      backgroundColor: '#0d0c0a',
      borderColor: '#706e64',
      borderWidth: 2,
      textStyle: { color: '#f4ecd8', fontFamily: FONT, fontWeight: 800, fontSize: 15 },
      valueFormatter: (value: unknown) => moneyText(String(value)),
    },
    xAxis: { type: 'category', data: trend.value.map((point) => point.label), ...axisCommon() },
    yAxis: {
      type: 'value',
      ...axisCommon(),
      splitLine: { lineStyle: { color: '#c9b389', width: 1 } },
      axisLabel: {
        fontFamily: PIXEL_FONT, fontWeight: 400, fontSize: 15, color: '#4a3218',
        formatter: (value: number) => axisMoney(value),
      },
    },
    series: [
      {
        name: '累计结余',
        type: 'line',
        data: trend.value.map((point) => point.value),
        symbol: 'rect',
        symbolSize: 13,
        lineStyle: { width: 4, color: '#d9a520' },
        itemStyle: { color: '#fff2a1', borderColor: '#e4ae24', borderWidth: 3, shadowColor: '#c79028', shadowOffsetY: 2 },
      },
    ],
  }, true)
}

function renderAll() {
  renderPie()
  renderBars()
  renderTrend()
}

async function load() {
  loading.value = true
  error.value = ''
  try {
    stats.value = await statisticsApi.period(period.value)
    await nextTick()
    renderAll()
    await nextTick()
    pieChart?.resize()
    barChart?.resize()
    trendChart?.resize()
  } catch (value) {
    error.value = value instanceof Error ? value.message : '统计数据加载失败。'
  } finally {
    loading.value = false
  }
}

function shiftPeriod(direction: -1 | 1) {
  if (scope.value === 'year') {
    year.value += direction
    return
  }
  const [valueYear, valueMonth] = month.value.split('-').map(Number) as [number, number]
  const total = valueYear * 12 + (valueMonth - 1) + direction
  const nextYear = Math.floor(total / 12)
  const nextMonth = (total % 12) + 1
  month.value = `${nextYear}-${String(nextMonth).padStart(2, '0')}`
}

function switchScope(next: 'year' | 'month') {
  if (next === scope.value) return
  if (next === 'year') year.value = Number(currentMonth().slice(0, 4))
  else month.value = currentMonth()
  scope.value = next
}

watch(period, () => { void load() })

onMounted(async () => {
  await document.fonts.load('16px "BlockLedger Minecraft Numeric"')
  if (pieEl.value) pieChart = echarts.init(pieEl.value)
  if (barEl.value) barChart = echarts.init(barEl.value)
  if (trendEl.value) trendChart = echarts.init(trendEl.value)
  if (gridEl.value && typeof ResizeObserver !== 'undefined') {
    observer = new ResizeObserver(() => {
      pieChart?.resize()
      barChart?.resize()
      trendChart?.resize()
    })
    observer.observe(gridEl.value)
  }
  await load()
})

onBeforeUnmount(() => {
  observer?.disconnect()
  pieChart?.dispose()
  barChart?.dispose()
  trendChart?.dispose()
})
</script>

<template>
  <section class="statistics-view" aria-label="统计与图表">
    <header class="statistics-header">
      <img class="statistics-header__icon" :src="chartIcon" alt="" aria-hidden="true" />
      <h1>统计与图表</h1>
      <div class="statistics-tabs" role="tablist" aria-label="统计区间">
        <button
          class="statistics-tab" :class="{ 'statistics-tab--active': scope === 'month' }"
          type="button" role="tab" :aria-selected="scope === 'month'" @click="switchScope('month')"
        >月度</button>
        <button
          class="statistics-tab" :class="{ 'statistics-tab--active': scope === 'year' }"
          type="button" role="tab" :aria-selected="scope === 'year'" @click="switchScope('year')"
        >年度</button>
        <button class="statistics-tab statistics-tab--disabled" type="button" role="tab" aria-selected="false" disabled title="自定义区间将在后续版本支持">自定义</button>
      </div>
    </header>

    <p v-if="error" class="statistics-status statistics-status--error" role="alert">
      {{ error }}
      <button class="book-action" type="button" @click="load()">重试</button>
    </p>

    <div ref="gridEl" class="statistics-grid">
      <section class="statistics-card statistics-overview" aria-labelledby="statistics-overview-title">
        <header class="statistics-card__head">
          <img :src="chestIcon" alt="" aria-hidden="true" />
          <h2 id="statistics-overview-title">{{ scope === 'year' ? '年度总览' : '月度总览' }}<span class="statistics-card__period">（{{ periodLabel }}）</span></h2>
          <div class="statistics-nav">
            <button type="button" :aria-label="scope === 'year' ? '上一年' : '上个月'" @click="shiftPeriod(-1)">‹</button>
            <button type="button" :aria-label="scope === 'year' ? '下一年' : '下个月'" @click="shiftPeriod(1)">›</button>
          </div>
        </header>
        <dl class="statistics-summary">
          <div class="statistics-summary__row statistics-summary__row--income">
            <dt><img :src="emeraldIcon" alt="" aria-hidden="true" /><img class="statistics-summary__arrow" :src="arrowUpIcon" alt="" aria-hidden="true" />总收入</dt>
            <dd>{{ stats ? '¥' + moneyText(stats.totals.income) : '—' }}</dd>
          </div>
          <div class="statistics-summary__row statistics-summary__row--expense">
            <dt><img :src="emeraldIcon" alt="" aria-hidden="true" /><img class="statistics-summary__arrow" :src="arrowDownIcon" alt="" aria-hidden="true" />总支出</dt>
            <dd>{{ stats ? '¥' + moneyText(stats.totals.expense) : '—' }}</dd>
          </div>
          <div class="statistics-summary__row statistics-summary__row--balance">
            <dt><img :src="goldIngotIcon" alt="" aria-hidden="true" />结余</dt>
            <dd>{{ stats ? '¥' + moneyText(stats.totals.balance) : '—' }}</dd>
          </div>
        </dl>
        <p v-if="stats && !hasData" class="statistics-empty" role="status">这个期间还没有账目，记一笔账后再来看看。</p>
        <p v-if="loading" class="statistics-empty" role="status">正在加载统计数据…</p>
      </section>

      <section class="statistics-card statistics-pie" aria-labelledby="statistics-pie-title">
        <header class="statistics-card__head">
          <img :src="chestIcon" alt="" aria-hidden="true" />
          <h2 id="statistics-pie-title">分类占比</h2>
        </header>
        <div class="statistics-pie__body">
          <div v-show="hasData" ref="pieEl" class="statistics-chart statistics-chart--pie"></div>
          <p v-if="!hasData" class="statistics-placeholder">暂无分类数据</p>
          <ul v-if="hasData" class="statistics-legend" tabindex="0" aria-label="分类占比，可上下滚动">
            <li v-for="item in shares" :key="item.name">
              <span class="statistics-legend__swatch" :style="{ background: item.color }" />
              <span class="statistics-legend__name">{{ item.name }}</span>
              <span class="statistics-legend__percent">{{ item.percent }}%</span>
            </li>
          </ul>
        </div>
      </section>

      <section class="statistics-card statistics-bars" aria-labelledby="statistics-bars-title">
        <header class="statistics-card__head">
          <img :src="chestIcon" alt="" aria-hidden="true" />
          <h2 id="statistics-bars-title">{{ scope === 'year' ? '月度收支对比' : '每日收支对比' }}</h2>
        </header>
        <div v-show="hasData" ref="barEl" class="statistics-chart"></div>
        <p v-if="!hasData" class="statistics-placeholder">还没有可以对比的收支</p>
      </section>

      <section class="statistics-card statistics-trend" aria-labelledby="statistics-trend-title">
        <header class="statistics-card__head">
          <img :src="chestIcon" alt="" aria-hidden="true" />
          <h2 id="statistics-trend-title">结余趋势</h2>
        </header>
        <div v-show="hasData" ref="trendEl" class="statistics-chart"></div>
        <p v-if="!hasData" class="statistics-placeholder">还没有结余数据</p>
      </section>
    </div>
  </section>
</template>


<style scoped>
.statistics-view { padding: 40px 48px 40px; gap: 15px; }
.statistics-header { min-height: 60px; }
.statistics-header h1 { font-size: clamp(30px, 2.8vw, 47px); }
.statistics-tabs { border-width: 3px; }
.statistics-tab { font-size: clamp(19px, 1.7vw, 28px); min-width: clamp(94px, 8vw, 134px); }
.statistics-grid { grid-template-columns: repeat(12, minmax(0, 1fr)); grid-template-rows: minmax(0, 1.08fr) minmax(0, 1fr); gap: 16px 22px; }
.statistics-overview { grid-column: span 5; }
.statistics-pie { grid-column: span 7; }
.statistics-bars { grid-column: span 7; }
.statistics-trend { grid-column: span 5; }
.statistics-card {
  padding: 14px 16px 12px;
  border: 3px solid #b4935f;
  border-radius: 0;
  background: #f5dfb0;
  box-shadow: inset 2px 2px #fff0c9, inset -3px -3px #d5b77f, 1px 2px #9f794d66;
  clip-path: polygon(0 10px, 5px 10px, 5px 5px, 10px 5px, 10px 0,
    calc(100% - 10px) 0, calc(100% - 10px) 5px, calc(100% - 5px) 5px,
    calc(100% - 5px) 10px, 100% 10px, 100% calc(100% - 10px),
    calc(100% - 10px) 100%, 10px 100%, 0 calc(100% - 10px));
}
.statistics-card::after { inset: 5px; background-size: 5px 5px; opacity: .5; }
.statistics-card__head { border: 0; gap: 8px; padding-bottom: 4px; }
.statistics-card__head img { width: 30px; height: 30px; }
.statistics-card__head h2 { font-size: clamp(20px, 1.8vw, 30px); }
.statistics-card__period { color: inherit; font-size: .85em; }
.statistics-overview .statistics-card__head { flex-wrap: wrap; }
.statistics-overview .statistics-card__head h2 { flex: 1; }
.statistics-nav { gap: 3px; }
.statistics-nav button { width: 22px; height: 25px; font-size: 17px; border-width: 2px; }
.statistics-summary { gap: 0; margin-top: 4px; }
.statistics-summary__row { flex: 1; gap: 5px; border-bottom: 2px solid #bfa16a44; }
.statistics-summary__row:last-child { border: 0; }
.statistics-summary__row dt { font-size: clamp(19px, 1.7vw, 28px); gap: 5px; white-space: nowrap; }
.statistics-summary__row dt img { width: 34px; height: 34px; }
.statistics-summary__row dt .statistics-summary__arrow { width: 20px; height: 20px; }
.statistics-summary__row dd { padding: 0; color: #23170f; font-family: 'BlockLedger Minecraft Numeric', 'Microsoft YaHei', monospace; font-size: clamp(22px, 1.9vw, 32px); font-weight: 400; font-synthesis: none; white-space: nowrap; }
/* Keep the chart's accessible heading without taking space from the pie. */
.statistics-pie > .statistics-card__head { position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); }
.statistics-pie__body { align-items: stretch; gap: 14px; }
.statistics-chart--pie { flex: 1.25; min-width: 0; }
.statistics-legend {
  flex: 1;
  min-height: 0;
  justify-content: flex-start;
  gap: 6px;
  overflow-y: auto;
  padding: 4px 8px 4px 0;
  scrollbar-width: thin;
  scrollbar-color: #a68a58 #e7cca0;
}
.statistics-legend li { flex-shrink: 0; }
.statistics-legend li:first-child { margin-top: auto; }
.statistics-legend li:last-child { margin-bottom: auto; }
.statistics-legend:focus-visible { outline: 2px solid #926c32; outline-offset: -2px; }
.statistics-legend li { grid-template-columns: 24px minmax(0, 1fr) auto; font-size: clamp(17px, 1.5vw, 25px); gap: 8px; }
.statistics-legend__swatch { width: 23px; height: 23px; border-width: 2px; box-shadow: inset 2px 2px #ffffff77, inset -2px -2px #0004; }
.statistics-legend__percent { font-family: 'BlockLedger Minecraft Numeric', monospace; font-size: 1em; font-weight: 400; font-synthesis: none; }
.statistics-card__period { font-family: 'BlockLedger Minecraft Numeric', 'SimHei', sans-serif; font-weight: 400; }
@media (max-height: 800px) and (min-width: 1101px) {
  .statistics-view { padding: 30px 44px 34px; gap: 12px; }
  .statistics-card { padding: 10px 12px; }
  .statistics-grid { gap: 12px 16px; }
  .statistics-summary__row dt { font-size: 19px; }
  .statistics-summary__row dd { font-size: 23px; }
  .statistics-summary__row dt img { width: 28px; height: 28px; }
  .statistics-summary__row dt .statistics-summary__arrow { width: 16px; height: 16px; }
}
@media (max-width: 1100px) {
  .statistics-grid { grid-template-columns: 1fr; grid-template-rows: repeat(4, minmax(240px, auto)); }
  .statistics-card { grid-column: 1; }
}
@media (max-width: 580px) { .statistics-view { padding: 18px 14px; } }
</style>

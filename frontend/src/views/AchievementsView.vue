<script setup lang="ts">
import { computed, onBeforeUnmount, ref, watch } from 'vue'
import trophyIcon from '@/assets/blockledger/ledger/trophy_icon.svg'
import { useAuthStore } from '@/stores/auth'
import { useAchievementsStore } from '@/stores/achievements'
import {
  NODE_GAP,
  NODE_SIZE,
  achievementRoutes,
  achievementsByRoute,
  connectorPath,
  gridGeometry,
  type AchievementState,
  type RouteId,
} from '@/features/achievements'

const auth = useAuthStore()
const store = useAchievementsStore()

const activeRoute = ref<RouteId>('ledger')
const activeId = ref<string | null>(null)

watch(() => auth.user, (user) => {
  if (user) void store.load()
}, { immediate: true })

const routeStates = computed(() => achievementsByRoute(store.states, activeRoute.value))
const geometry = computed(() => gridGeometry(routeStates.value))
const activeState = computed<AchievementState | null>(
  () => routeStates.value.find((item) => item.id === activeId.value) ?? null,
)

const links = computed(() => routeStates.value
  .map((item) => {
    const path = connectorPath(routeStates.value, item)
    if (!path) return null
    const parent = routeStates.value.find((candidate) => candidate.id === item.parent)
    return { id: item.id, path, done: Boolean(parent?.unlocked && item.unlocked) }
  })
  .filter((item): item is { id: string; path: string; done: boolean } => item !== null))

const TOOLTIP_WIDTH = 310

const panelRef = ref<HTMLElement | null>(null)
const panelWidth = ref(0)
let observer: ResizeObserver | null = null

watch(panelRef, (element) => {
  observer?.disconnect()
  if (!element) return
  panelWidth.value = element.clientWidth
  if (typeof ResizeObserver === 'undefined') return
  observer = new ResizeObserver((entries) => {
    panelWidth.value = entries[0]?.contentRect.width ?? 0
  })
  observer.observe(element)
}, { flush: 'post' })

onBeforeUnmount(() => observer?.disconnect())

const tooltipStyle = computed(() => {
  const item = activeState.value
  if (!item) return {}
  const cellX = item.column * (NODE_SIZE + NODE_GAP)
  const cellY = item.row * (NODE_SIZE + NODE_GAP)
  const stageLeft = Math.max(0, (panelWidth.value - geometry.value.width) / 2)
  const spaceRight = panelWidth.value - stageLeft - cellX - NODE_SIZE - 12
  const spaceLeft = stageLeft + cellX - 12
  const top = `${Math.max(0, cellY - 8)}px`
  if (spaceRight >= TOOLTIP_WIDTH + 16) {
    return { left: `${cellX + NODE_SIZE + 16}px`, top }
  }
  if (spaceLeft >= TOOLTIP_WIDTH + 16) {
    return { left: `${cellX - TOOLTIP_WIDTH - 16}px`, top }
  }
  // 两侧都放不下时落到节点下方，并夹在面板内。
  const left = Math.max(8, Math.min(cellX, geometry.value.width - TOOLTIP_WIDTH - 8))
  return { left: `${left}px`, top: `${cellY + NODE_SIZE + 12}px` }
})

const progressPercent = computed(() => {
  const item = activeState.value
  if (!item || item.target <= 0) return '0%'
  return `${Math.min(100, Math.round((item.value / item.target) * 100))}%`
})

function selectRoute(route: RouteId) {
  activeRoute.value = route
  activeId.value = null
}

function openAchievement(item: AchievementState) {
  activeId.value = item.id
}

function clearAchievement(item: AchievementState) {
  if (activeId.value === item.id) activeId.value = null
}

function progressLabel(item: AchievementState): string {
  return `${Math.min(item.value, item.target)} / ${item.target}`
}
</script>

<template>
  <section class="achievement-view" aria-label="成就">
    <header class="achievement-header">
      <img :src="trophyIcon" alt="" aria-hidden="true" />
      <h1>成就</h1>
      <p v-if="store.stats" class="achievement-header__counter">
        已解锁 {{ store.unlockedCount }} / {{ store.totalCount }}
      </p>
    </header>

    <template v-if="auth.user">
      <div class="achievement-tabs" role="tablist" aria-label="成就路线">
        <button
          v-for="route in achievementRoutes" :key="route.id"
          class="achievement-tab" :class="{ 'achievement-tab--active': activeRoute === route.id }"
          type="button" role="tab" :aria-selected="activeRoute === route.id" :aria-controls="`achievement-panel-${route.id}`"
          :aria-label="route.name"
          @click="selectRoute(route.id)"
        >
          <img :src="route.icon" alt="" aria-hidden="true" />
        </button>
      </div>

      <p v-if="store.loading && !store.stats" class="achievement-status" role="status">正在加载成就…</p>
      <p v-else-if="store.error" class="achievement-status achievement-status--error" role="alert">
        {{ store.error }}
        <button class="book-action" type="button" @click="store.load()">重试</button>
      </p>

      <div
        v-else-if="store.stats"
        :id="`achievement-panel-${activeRoute}`"
        ref="panelRef"
        class="achievement-panel" role="tabpanel" :aria-label="achievementRoutes.find((route) => route.id === activeRoute)?.name"
      >
        <div class="achievement-stage" :style="{ width: `${geometry.width}px`, height: `${geometry.height}px` }">
          <svg
            class="achievement-links" :width="geometry.width" :height="geometry.height"
            :viewBox="`0 0 ${geometry.width} ${geometry.height}`" aria-hidden="true"
          >
            <g v-for="link in links" :key="link.id">
              <path :d="link.path" class="achievement-links__base" />
              <path
                :d="link.path" class="achievement-links__line"
                :class="{ 'achievement-links__line--done': link.done }"
              />
            </g>
          </svg>
          <div class="achievement-grid" :style="{ '--columns': geometry.columns }">
            <button
              v-for="item in routeStates" :key="item.id"
              class="achievement-node" :class="{ 'achievement-node--unlocked': item.unlocked }"
              type="button"
              :style="{ gridColumn: item.column + 1, gridRow: item.row + 1 }"
              :aria-label="`${item.name}（${item.unlocked ? '已解锁' : '未解锁'}）`"
              :aria-describedby="activeId === item.id ? 'achievement-tooltip' : undefined"
              @mouseenter="openAchievement(item)"
              @mouseleave="clearAchievement(item)"
              @focus="openAchievement(item)"
              @blur="clearAchievement(item)"
              @click="openAchievement(item)"
            >
              <img :src="item.icon" alt="" aria-hidden="true" />
            </button>
          </div>
          <div v-if="activeState" id="achievement-tooltip" class="achievement-tooltip" :style="tooltipStyle" role="tooltip">
            <p class="achievement-tooltip__title">{{ activeState.name }}</p>
            <div class="achievement-tooltip__body">
              <p class="achievement-tooltip__condition">{{ activeState.condition }}</p>
              <p v-if="!activeState.trackable && !activeState.unlocked" class="achievement-tooltip__note">
                {{ activeState.unavailableNote ?? '数据接入后统计' }}
              </p>
              <template v-else>
                <p class="achievement-tooltip__progress">{{ progressLabel(activeState) }}</p>
                <div class="achievement-tooltip__bar">
                  <span :style="{ width: progressPercent }" />
                </div>
              </template>
            </div>
          </div>
        </div>
      </div>
    </template>

    <div v-else class="achievement-empty">
      <p>登录后查看成就进度。</p>
      <button class="book-action" type="button" @click="auth.openDialog()">登录 / 注册</button>
    </div>
  </section>
</template>

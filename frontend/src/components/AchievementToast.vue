<script setup lang="ts">
import { computed, onBeforeUnmount, watch } from 'vue'
import { storeToRefs } from 'pinia'
import { useAchievementsStore } from '@/stores/achievements'

const store = useAchievementsStore()
const { queue } = storeToRefs(store)
const current = computed(() => queue.value[0] ?? null)

let timer: ReturnType<typeof setTimeout> | null = null

function clearTimer() {
  if (timer !== null) {
    clearTimeout(timer)
    timer = null
  }
}

watch(current, (value) => {
  clearTimer()
  if (!value) return
  timer = setTimeout(() => store.dismissCurrent(), 5200)
})

onBeforeUnmount(clearTimer)
</script>

<template>
  <div class="achievement-toast-layer" aria-live="polite" aria-atomic="true">
    <div v-if="current" :key="current.id" class="achievement-toast">
      <img class="achievement-toast__icon" :src="current.icon" alt="" aria-hidden="true" />
      <div class="achievement-toast__body">
        <p class="achievement-toast__kicker">进度已达成！</p>
        <p class="achievement-toast__name">{{ current.name }}</p>
        <p class="achievement-toast__condition">{{ current.condition }}</p>
      </div>
      <button class="achievement-toast__close" type="button" aria-label="关闭成就提示" @click="store.dismissCurrent()">×</button>
    </div>
  </div>
</template>

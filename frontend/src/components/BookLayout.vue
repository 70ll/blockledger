<script setup lang="ts">
import { onMounted, watch } from 'vue'
import EmeraldCounter from './EmeraldCounter.vue'
import AchievementToast from './AchievementToast.vue'
import Sidebar from './Sidebar.vue'
import AuthDialog from './AuthDialog.vue'
import { useAuthStore } from '@/stores/auth'
import { useAchievementsStore } from '@/stores/achievements'
import emerald from '@/assets/minecraft/ledger/emerald.png'

const auth = useAuthStore()
const achievements = useAchievementsStore()

onMounted(async () => {
  await auth.restore()
  if (auth.user) void achievements.load()
})

watch(() => auth.user, (user) => {
  if (user) void achievements.load()
})
</script>

<template>
  <div class="world-shell world-shell--book">
    <a class="skip-link" href="#book-content">跳转到页面内容</a>
    <div class="scene">
      <header class="masthead">
        <div class="masthead__plaque">
          <strong><span class="masthead__wordmark">BlockLedger</span><img :src="emerald" alt="" aria-hidden="true" /></strong>
          <span>我的像素账本</span>
        </div>
        <EmeraldCounter />
      </header>

      <div class="workspace">
        <Sidebar />

        <main id="book-content" class="book book--open" tabindex="-1">
          <div class="book__spine" aria-hidden="true"></div>
          <RouterView />
        </main>
      </div>
    </div>
    <AchievementToast />
    <AuthDialog />
  </div>
</template>

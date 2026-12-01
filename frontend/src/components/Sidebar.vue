<script setup lang="ts">
import { computed } from 'vue'
import avatarSheet from '@/assets/blockledger/ledger/player_heads.png'
import { AVATARS, avatarForUser } from '@/features/avatar'
import { navigation } from '@/router'
import PixelButton from './PixelButton.vue'
import avatarIcon from '@/assets/blockledger/ledger/player_avatar.svg'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const avatarViewBox = computed(() => AVATARS[auth.user ? avatarForUser(auth.user.id) : 0]!.join(' '))
</script>

<template>
  <aside class="sidebar">
    <nav class="stone-nav" aria-label="主导航">
      <PixelButton v-for="item in navigation" :key="item.path" :to="item.path" :label="item.label" />
    </nav>
    <div class="player-slot">
      <template v-if="auth.restoring">
        <img class="player-slot__avatar player-slot__avatar--empty" :src="avatarIcon" alt="" aria-hidden="true" />
        <span class="player-slot__name">正在确认身份…</span>
      </template>
      <template v-else-if="auth.user">
        <svg class="player-slot__avatar" :viewBox="avatarViewBox" aria-hidden="true" style="overflow: hidden">
          <image :href="avatarSheet" width="1881" height="836" />
        </svg>
        <span class="player-slot__name" :title="auth.user.username">玩家：{{ auth.user.username }}</span>
        <button class="player-slot__action" type="button" @click="auth.logout()">退出</button>
      </template>
      <template v-else>
        <img class="player-slot__avatar player-slot__avatar--empty" :src="avatarIcon" alt="" aria-hidden="true" />
        <span class="player-slot__name">未登录</span>
        <button class="player-slot__action" type="button" @click="auth.openDialog()">登录 / 注册</button>
      </template>
      <small v-if="auth.error && !auth.dialogOpen" role="alert">{{ auth.error }}</small>
    </div>
  </aside>
</template>

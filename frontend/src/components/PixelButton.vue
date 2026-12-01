<script setup lang="ts">
import ledgerIcon from '@/assets/blockledger/ledger/calendar.svg'
import historyIcon from '@/assets/blockledger/ledger/journal.svg'
import savingsIcon from '@/assets/blockledger/ledger/savings_icon.svg'
import statisticsIcon from '@/assets/blockledger/ledger/chart_icon.svg'
import achievementsIcon from '@/assets/blockledger/ledger/trophy_icon.svg'
import settingsIcon from '@/assets/blockledger/ledger/gear_icon.svg'

defineProps<{ to: string; label: string }>()
const iconByRoute: Record<string, string> = {
  '/ledger': ledgerIcon,
  '/history': historyIcon,
  '/savings': savingsIcon,
  '/statistics': statisticsIcon,
  '/achievements': achievementsIcon,
  '/settings': settingsIcon,
}
</script>

<template>
  <RouterLink class="pixel-button" :to="to" active-class="pixel-button--active">
    <img :src="iconByRoute[to]" alt="" aria-hidden="true" />
    <span>{{ label }}</span>
  </RouterLink>
</template>


<style scoped>
.world-shell--book .pixel-button {
  padding-left: 104px;
  padding-right: 12px;
  font-size: clamp(23px, 1.95vw, 33px);
  font-weight: 900;
  font-synthesis: weight;
  letter-spacing: .025em;
  text-shadow: 2px 2px #201e1b, -1px -1px #23211e;
}
.world-shell--book .pixel-button img {
  left: 32px;
  width: 56px;
  height: 56px;
  object-fit: contain;
  image-rendering: pixelated;
}
.world-shell--book .pixel-button--active {
  outline-color: #ffe56b;
  box-shadow: inset 0 0 0 2px #fff5ae;
  filter: drop-shadow(0 0 5px #ffe263);
}
.world-shell--book .pixel-button:focus-visible {
  outline: 3px solid #fff4b2;
  outline-offset: 2px;
}
@media (max-width: 1200px) {
  .world-shell--book .pixel-button { padding-left: 78px; font-size: 23px; }
  .world-shell--book .pixel-button img { left: 22px; width: 44px; height: 44px; }
}
@media (max-width: 850px) {
  .world-shell--book .pixel-button { padding-left: 52px; font-size: 18px; }
  .world-shell--book .pixel-button img { left: 10px; width: 34px; height: 34px; }
}
</style>

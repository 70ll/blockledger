<script setup lang="ts">
import { computed } from 'vue'
import emerald from '@/assets/minecraft/ledger/emerald.png'

const props = withDefaults(defineProps<{ value?: string; sign?: string; pixel?: boolean }>(), { sign: '', pixel: false })
const displayedValue = computed(() => {
  if (props.value === undefined) return ''
  if (!props.pixel) return `¥${props.value}`
  const match = /^(-?)(\d+)(?:\.(\d{1,2}))?$/.exec(props.value)
  if (!match) return props.value
  const integer = match[2]!.replace(/\B(?=(\d{3})+(?!\d))/g, ',')
  const cents = match[3]
  return `${match[1]}${integer}${cents && !/^0+$/.test(cents) ? `.${cents}` : ''}`
})
</script>

<template>
  <span class="emerald-amount">
    <template v-if="value !== undefined">
      <span class="emerald-amount__number">{{ sign }}{{ displayedValue }}</span>
      <img :src="emerald" alt="" aria-hidden="true" />
      <span class="sr-only"> 绿宝石</span>
    </template>
    <span v-else>暂无数据</span>
  </span>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import emeraldIcon from '@/assets/minecraft/ledger/emerald.png'

const props = defineProps<{
  id: string
  label: string
  modelValue: string
  disabled?: boolean
}>()
const emit = defineEmits<{ 'update:modelValue': [value: string] }>()
const focused = ref(false)
const displayValue = computed(() => {
  if (focused.value) return props.modelValue
  const match = /^(0|[1-9]\d{0,12})(?:\.(\d{1,2}))?$/.exec(props.modelValue)
  if (!match) return props.modelValue
  const whole = match[1]!.replace(/\B(?=(\d{3})+(?!\d))/g, ',')
  const fraction = match[2]
  return fraction && !/^0+$/.test(fraction) ? `${whole}.${fraction}` : whole
})

function adjust(direction: 1 | -1) {
  const current = /^(?:0|[1-9]\d{0,12})(?:\.\d{1,2})?$/.test(props.modelValue)
    ? props.modelValue : '0'
  const [whole = '0', fraction = ''] = current.split('.')
  const cents = BigInt(whole) * 100n + BigInt(fraction.padEnd(2, '0'))
  const next = cents + BigInt(direction) * 100n
  if (next < 0n || next > 999999999999999n) return
  emit('update:modelValue', `${next / 100n}.${String(next % 100n).padStart(2, '0')}`)
}
</script>

<template>
  <div class="ledger-budget-row">
    <label :for="id" class="ledger-budget-row__label">{{ label }}</label>
    <div class="ledger-budget-control">
      <img :src="emeraldIcon" alt="" aria-hidden="true" />
      <div class="ledger-budget-input">
        <input :id="id" :value="displayValue" inputmode="decimal" :aria-label="label"
          placeholder="0.00" required :disabled="disabled"
          @focus="focused = true" @blur="focused = false"
          @input="emit('update:modelValue', ($event.target as HTMLInputElement).value.trim())" />
        <div class="ledger-budget-spin">
          <button type="button" :aria-label="`增加${label} 1 元`" :disabled="disabled" @click="adjust(1)">▲</button>
          <button type="button" :aria-label="`减少${label} 1 元`" :disabled="disabled" @click="adjust(-1)">▼</button>
        </div>
      </div>
    </div>
  </div>
</template>

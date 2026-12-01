<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import EmeraldAmount from '@/components/EmeraldAmount.vue'
import SavingsJar from '@/components/SavingsJar.vue'
import featherIcon from '@/assets/minecraft/ledger/feather.png'
import targetIcon from '@/assets/minecraft/ledger/target.png'
import jarIcon from '@/assets/blockledger/ledger/savings_icon.svg'
import { savingsApi, type SavingsSummary } from '@/services/api'
import { useAchievementsStore } from '@/stores/achievements'

const achievements = useAchievementsStore()
const summary = ref<SavingsSummary | null>(null)
const loading = ref(false)
const error = ref('')
const reducedMotion = typeof window !== 'undefined'
  && window.matchMedia('(prefers-reduced-motion: reduce)').matches

const balance = computed(() => summary.value?.balance ?? null)
const goal = computed(() => summary.value?.goal ?? null)
const target = computed(() => Number(goal.value?.target_amount ?? '0'))
const balanceNumber = computed(() => Number(summary.value?.balance ?? '0'))
const progress = computed(() => {
  if (target.value <= 0) return 0
  return Math.max(0, Math.min(100, (balanceNumber.value / target.value) * 100))
})
/** 绿宝石数量只表现视觉密度：按目标完成度铺满 1–14 颗，不代替金额。 */
const pieces = computed(() => {
  if (balanceNumber.value <= 0) return 0
  const ratio = target.value > 0 ? Math.min(1, balanceNumber.value / target.value) : Math.min(1, balanceNumber.value / 5000)
  return Math.max(1, Math.round(ratio * 14))
})
const goalText = computed(() => {
  if (!goal.value || target.value <= 0) return '还没有设置储蓄目标'
  return `${goal.value.name}`
})

type DialogMode = 'deposit' | 'withdraw' | 'goal'
const dialog = ref<DialogMode | null>(null)
const amount = ref('')
const note = ref('')
const goalName = ref('')
const goalTarget = ref('')
const formError = ref('')
const saving = ref(false)
const depositSequence = ref(0)

async function load() {
  loading.value = true
  error.value = ''
  try {
    summary.value = await savingsApi.summary()
  } catch (value) {
    error.value = value instanceof Error ? value.message : '储蓄数据加载失败。'
  } finally {
    loading.value = false
  }
}

function openDialog(mode: DialogMode) {
  dialog.value = mode
  formError.value = ''
  if (mode === 'goal') {
    goalName.value = goal.value?.name ?? ''
    goalTarget.value = goal.value ? String(Number(goal.value.target_amount)) : ''
    return
  }
  amount.value = ''
  note.value = ''
}

function closeDialog() {
  if (saving.value) return
  dialog.value = null
}

/** 规范化金额：只接受正数，统一保留两位小数。 */
function normalizeAmount(raw: string): string | null {
  const trimmed = raw.trim()
  if (!/^\d+(?:\.\d{1,2})?$/.test(trimmed)) return null
  const value = Number(trimmed)
  if (!Number.isFinite(value) || value <= 0) return null
  return value.toFixed(2)
}

async function submitEntry() {
  const mode = dialog.value
  if (mode !== 'deposit' && mode !== 'withdraw') return
  const value = normalizeAmount(amount.value)
  if (value === null) {
    formError.value = '请输入大于 0 的金额，最多两位小数。'
    return
  }
  saving.value = true
  formError.value = ''
  try {
    const trimmedNote = note.value.trim()
    summary.value = mode === 'deposit'
      ? await savingsApi.deposit(value, trimmedNote || null)
      : await savingsApi.withdraw(value, trimmedNote || null)
    if (mode === 'deposit') depositSequence.value += 1
    dialog.value = null
    await achievements.load()
  } catch (value) {
    formError.value = value instanceof Error ? value.message : '操作失败，请稍后重试。'
  } finally {
    saving.value = false
  }
}

async function submitGoal() {
  const name = goalName.value.trim() || '储蓄目标'
  const value = normalizeTarget(goalTarget.value)
  if (value === null) {
    formError.value = '目标金额需要是 0 或正数，最多两位小数。'
    return
  }
  saving.value = true
  formError.value = ''
  try {
    summary.value = await savingsApi.saveGoal(name, value)
    dialog.value = null
    await achievements.load()
  } catch (value) {
    formError.value = value instanceof Error ? value.message : '目标保存失败，请稍后重试。'
  } finally {
    saving.value = false
  }
}

function normalizeTarget(raw: string): string | null {
  const trimmed = raw.trim()
  if (trimmed === '') return '0.00'
  if (!/^\d+(?:\.\d{1,2})?$/.test(trimmed)) return null
  const value = Number(trimmed)
  if (!Number.isFinite(value) || value < 0) return null
  return value.toFixed(2)
}

onMounted(load)
</script>

<template>
  <section class="savings-view" aria-label="存钱罐">
    <div class="savings-pane savings-pane--left">
      <header class="savings-pane__head">
        <img :src="jarIcon" alt="" aria-hidden="true" />
        <h1>存钱罐</h1>
      </header>
      <SavingsJar :balance="balance" :pieces="pieces" :deposit-sequence="depositSequence" :reduced-motion="reducedMotion" />
      <p v-if="loading" class="savings-note" role="status">正在读取储蓄…</p>
      <p v-else-if="error" class="savings-note savings-note--error" role="alert">
        {{ error }}
        <button class="savings-link" type="button" @click="load()">重试</button>
      </p>
      <p v-else-if="balanceNumber <= 0" class="savings-note">玻璃罐还是空的，先存入第一笔储蓄吧。</p>
    </div>

    <div class="savings-pane savings-pane--right">
      <section class="savings-card" aria-labelledby="savings-goal-title">
        <header class="savings-card__head">
          <img :src="targetIcon" alt="" aria-hidden="true" />
          <h2 id="savings-goal-title">储蓄目标</h2>
          <button class="savings-card__edit" type="button" @click="openDialog('goal')">编辑</button>
        </header>
        <p class="savings-goal__name">{{ goalText }}</p>
        <p class="savings-goal__target">
          目标：
          <EmeraldAmount v-if="goal && target > 0" :value="goal.target_amount" pixel />
          <span v-else class="savings-goal__unset">未设置</span>
        </p>
        <div
          class="savings-goal__bar" role="progressbar"
          :aria-valuenow="Math.round(progress)" aria-valuemin="0" aria-valuemax="100"
          :aria-label="`储蓄目标进度 ${Math.round(progress)}%`"
        >
          <span class="savings-goal__fill" :style="{ width: `${progress}%` }" />
          <em v-if="goal && target > 0" class="savings-goal__digits">
            <EmeraldAmount :value="summary?.balance ?? '0.00'" pixel />
            <span class="savings-goal__slash">/</span>
            <EmeraldAmount :value="goal.target_amount" pixel />
          </em>
          <em v-else class="savings-goal__digits savings-goal__digits--empty">还没有设置储蓄目标</em>
        </div>
      </section>

      <section class="savings-card" aria-labelledby="savings-ops-title">
        <header class="savings-card__head">
          <img :src="featherIcon" alt="" aria-hidden="true" />
          <h2 id="savings-ops-title">快速操作</h2>
        </header>
        <div class="savings-actions">
          <button class="savings-action savings-action--deposit" type="button" @click="openDialog('deposit')">
            <span aria-hidden="true">+</span> 存入
          </button>
          <button
            class="savings-action savings-action--withdraw" type="button"
            :disabled="balanceNumber <= 0" @click="openDialog('withdraw')"
          >
            <span aria-hidden="true">−</span> 取出
          </button>
        </div>
      </section>


    </div>

    <div v-if="dialog" class="savings-dialog-layer" @click.self="closeDialog">
      <form
        v-if="dialog === 'goal'" class="savings-dialog" @submit.prevent="submitGoal"
      >
        <h2>储蓄目标</h2>
        <label>
          <span>目标名称</span>
          <input v-model="goalName" type="text" maxlength="64" placeholder="例如：新键盘" />
        </label>
        <label>
          <span>目标金额</span>
          <input v-model="goalTarget" type="text" inputmode="decimal" placeholder="5000.00" />
        </label>
        <p v-if="formError" class="savings-dialog__error" role="alert">{{ formError }}</p>
        <div class="savings-dialog__actions">
          <button type="button" class="savings-dialog__cancel" @click="closeDialog">取消</button>
          <button type="submit" class="savings-dialog__submit" :disabled="saving">保存目标</button>
        </div>
      </form>
      <form v-else class="savings-dialog" @submit.prevent="submitEntry">
        <h2>{{ dialog === 'deposit' ? '存入储蓄' : '取出储蓄' }}</h2>
        <label>
          <span>金额</span>
          <input v-model="amount" type="text" inputmode="decimal" placeholder="100.00" autofocus />
        </label>
        <label>
          <span>备注</span>
          <input v-model="note" type="text" maxlength="120" placeholder="可选" />
        </label>
        <p v-if="formError" class="savings-dialog__error" role="alert">{{ formError }}</p>
        <div class="savings-dialog__actions">
          <button type="button" class="savings-dialog__cancel" @click="closeDialog">取消</button>
          <button type="submit" class="savings-dialog__submit" :disabled="saving">
            {{ dialog === 'deposit' ? '确认存入' : '确认取出' }}
          </button>
        </div>
      </form>
    </div>
  </section>
</template>


<style scoped>
/* Match the reference's two right-page panels; leave the left page untouched. */
.savings-pane--right {
  justify-content: center;
  gap: 18px;
  padding-top: 55px;
  padding-bottom: 14px;
}
.savings-pane--right .savings-card {
  position: relative;
  gap: 12px;
  padding: 16px 20px 19px;
  border: 3px solid #af8953;
  border-radius: 0;
  box-shadow: inset 3px 3px #fce5ae, inset -3px -3px #d1ac70, 2px 3px #77532d55;
  background: #f8dfaa88;
  clip-path: polygon(0 10px, 5px 10px, 5px 5px, 10px 5px, 10px 0,
    calc(100% - 10px) 0, calc(100% - 10px) 5px, calc(100% - 5px) 5px,
    calc(100% - 5px) 10px, 100% 10px, 100% calc(100% - 10px),
    calc(100% - 5px) calc(100% - 10px), calc(100% - 5px) calc(100% - 5px),
    calc(100% - 10px) calc(100% - 5px), calc(100% - 10px) 100%,
    10px 100%, 10px calc(100% - 5px), 5px calc(100% - 5px),
    5px calc(100% - 10px), 0 calc(100% - 10px));
}
.savings-pane--right .savings-card__head { gap: 12px; padding-bottom: 10px; }
.savings-pane--right .savings-card__head img { width: 42px; height: 42px; }
.savings-pane--right .savings-card__head h2 { font-size: clamp(24px, 2vw, 34px); }
.savings-pane--right .savings-goal__name { font-size: clamp(25px, 2.1vw, 35px); margin-top: 3px; }
.savings-pane--right .savings-goal__target { font-size: clamp(22px, 1.8vw, 30px); }
.savings-goal__target :deep(.emerald-amount) { flex-direction: row-reverse; }
.savings-goal__target :deep(.emerald-amount img) { width: 30px; height: 30px; }
.savings-pane--right .savings-goal__bar {
  height: 44px;
  flex: none;
  margin-top: 4px;
  border-color: #5c5746;
  box-shadow: inset 0 2px #fff7db, inset 0 -3px #22231b;
  background: #55544e;
}
.savings-pane--right .savings-goal__digits { font-size: clamp(22px, 1.8vw, 30px); }
.savings-goal__digits :deep(.emerald-amount img) { display: none; }
.savings-pane--right .savings-goal__digits--empty { font-size: 17px; }
.savings-pane--right .savings-goal__fill { background: linear-gradient(#35cf09, #18a500); }
@media (max-height: 800px) and (min-width: 1101px) {
  .savings-pane--right { gap: 14px; padding-top: 48px; padding-bottom: 0; }
  .savings-pane--right .savings-card { gap: 9px; padding: 12px 14px 15px; }
  .savings-pane--right .savings-card__head img { width: 36px; height: 36px; }
  .savings-pane--right .savings-goal__bar { height: 38px; }
}
@media (max-width: 1100px) {
  .savings-pane--right { padding-top: 0; }
}
</style>

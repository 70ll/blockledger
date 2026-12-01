<script setup lang="ts">
import { computed, watch, ref, onBeforeUnmount } from 'vue'
import { gsap } from 'gsap'
import emerald from '@/assets/minecraft/ledger/emerald.png'
import jarBack from '@/assets/minecraft/savings/glass_jar/glass_jar_back.png'
import jarFront from '@/assets/minecraft/savings/glass_jar/glass_jar_front.png'
import jarMask from '@/assets/minecraft/savings/glass_jar/glass_jar_interior_mask.png'
import jarPedestal from '@/assets/minecraft/savings/glass_jar/glass_jar_pedestal.png'

const props = withDefaults(
  defineProps<{ balance: string | null; pieces?: number; reducedMotion?: boolean; depositSequence?: number }>(),
  { pieces: 0, reducedMotion: false, depositSequence: 0 },
)

const MAX_PIECES = 14
const count = computed(() => Math.max(0, Math.min(MAX_PIECES, Math.round(props.pieces))))
const emeralds = computed(() => Array.from({ length: count.value }, (_, index) => index))

/** Fixed resting positions: overlap like a pile, stable across refreshes. */
// Sprite includes transparent margins: overlap the image boxes generously so
// the visible facets touch. Front bottom pieces cover the feet of the back row.
const positions = [
  [10, 8, 33, -12], [26, 7, 35, 7], [43, 8, 34, -7], [59, 9, 32, 12],
  [17, 18, 34, 10], [35, 19, 36, -8], [53, 18, 34, 9],
  [10, 25, 32, -10], [28, 29, 36, 4], [49, 27, 34, -10],
  [62, 26, 30, 11], [19, 36, 33, -8], [38, 39, 35, 7], [54, 36, 32, -6],
]

function pieceStyle(index: number) {
  const [left, bottom, width, rotation] = positions[index]!
  return { left: `${left}%`, bottom: `${bottom}%`, width: `${width}%`,
    transform: `rotate(${rotation}deg)`, zIndex: MAX_PIECES - index }
}

const formattedBalance = computed(() => {
  if (props.balance === null) return '暂无数据'
  const number = Number(props.balance)
  if (!Number.isFinite(number)) return props.balance
  return number.toLocaleString('zh-CN', { maximumFractionDigits: 2 })
})

const layer = ref<HTMLElement | null>(null)
let timeline: gsap.core.Timeline | undefined
function stopAnimation() {
  timeline?.kill()
  timeline = undefined
  layer.value?.querySelectorAll<HTMLElement>('.savings-jar__emerald').forEach((node, i) => {
    gsap.set(node, { clearProps: 'translate,scale,opacity,visibility,transform' })
    node.style.transform = `rotate(${positions[i]![3]}deg)`
  })
}
watch(
  () => [props.depositSequence, count.value, props.reducedMotion] as const,
  ([sequence, size], [previousSequence, previousSize]) => {
    stopAnimation()
    if (props.reducedMotion || sequence === previousSequence || !size || !layer.value) return
    const nodes = [...layer.value.querySelectorAll<HTMLElement>('.savings-jar__emerald')]
    // A small deposit can stay in the same density band; animate its top piece once.
    const start = size > previousSize ? previousSize : size - 1
    const height = layer.value.clientHeight
    timeline = gsap.timeline({ onComplete: stopAnimation })
    nodes.slice(start).forEach((node, i) => {
      const index = start + i
      const rotation = positions[index]![3]
      const offset = i * .12
      timeline!.fromTo(node,
        { x: (50 - positions[index]![0]! - positions[index]![2]! / 2) * layer.value!.clientWidth / 100,
          y: -height * .8, rotation: rotation! - 35, autoAlpha: 0 },
        { x: 0, y: 0, rotation, autoAlpha: 1, duration: .72, ease: 'bounce.out' }, offset)
    })
  },
  { flush: 'post' },
)
onBeforeUnmount(stopAnimation)
</script>

<template>
  <figure
    class="savings-jar"
    :aria-label="balance === null ? '存钱罐，储蓄余额暂无数据' : `存钱罐，总储蓄 ${balance}`"
  >
    <img class="savings-jar__pedestal" :src="jarPedestal" alt="" aria-hidden="true" />
    <img class="savings-jar__jar savings-jar__back" :src="jarBack" alt="" aria-hidden="true" />
    <div
      ref="layer" class="savings-jar__emeralds"
      :style="{ maskImage: `url(${jarMask})`, WebkitMaskImage: `url(${jarMask})` }"
      aria-hidden="true"
    >
      <img
        v-for="index in emeralds" :key="index" class="savings-jar__emerald"
        :src="emerald" alt="" :style="pieceStyle(index)"
      />
    </div>
    <img class="savings-jar__jar savings-jar__front" :src="jarFront" alt="" aria-hidden="true" />
    <figcaption class="savings-jar__plaque">
      <span class="savings-jar__plaque-label">总储蓄：</span>
      <img class="savings-jar__plaque-coin" :src="emerald" alt="" aria-hidden="true" />
      <span class="savings-jar__plaque-value">{{ formattedBalance }}</span>
    </figcaption>
  </figure>
</template>

<style scoped>
.savings-jar {
  position: relative;
  flex: none;
  width: min(100%, 512px);
  aspect-ratio: 512 / 510;
  margin: auto;
}

.savings-jar img,
.savings-jar__emeralds {
  position: absolute;
  display: block;
  image-rendering: pixelated;
  pointer-events: none;
}

.savings-jar__pedestal {
  top: 68.627%;
  left: 0;
  width: 100%;
}

.savings-jar__jar,
.savings-jar__emeralds {
  top: 0;
  left: 12.5%;
  width: 75%;
  height: 81.569%;
}

.savings-jar__back { z-index: 1; }
.savings-jar__front { z-index: 3; }
.savings-jar__plaque { z-index: 4; }
.savings-jar__emeralds {
  z-index: 2;
  mask-size: 100% 100%;
  mask-repeat: no-repeat;
  -webkit-mask-size: 100% 100%;
  -webkit-mask-repeat: no-repeat;
}

/* 参考图里玻璃罐周围的闪光，纯装饰。 */
.savings-jar::before,
.savings-jar::after {
  content: '✦';
  position: absolute;
  color: #ffe38a;
  font-size: clamp(14px, 2vw, 26px);
  line-height: 1;
  text-shadow: 0 0 8px #ffd75a99, 1px 1px 0 #8a6a1e;
  animation: savings-twinkle 2.6s ease-in-out infinite;
  pointer-events: none;
}

.savings-jar::before {
  left: 8%;
  top: 30%;
}

.savings-jar::after {
  right: 6%;
  top: 46%;
  animation-delay: 1.1s;
}

@keyframes savings-twinkle {
  0%, 100% { opacity: .4; transform: scale(.82); }
  50% { opacity: 1; transform: scale(1); }
}

.savings-jar__emerald {
  position: absolute;
  filter: drop-shadow(1px 2px 0 #0d2b10aa);
}

.savings-jar__plaque {
  position: absolute;
  top: 82%;
  left: 16%;
  display: flex;
  align-items: center;
  justify-content: flex-start;
  gap: 7px;
  width: 70%;
  height: 11%;
  padding-left: 6%;
  color: #2c1c0e;
  font-family: 'SimHei', 'Microsoft YaHei', sans-serif;
  font-size: clamp(12px, 1.5vw, 30px);
  font-weight: 900;
  -webkit-text-stroke: .5px currentColor;
  text-shadow: 1px 1px #ffe0a0;
}

.savings-jar__plaque-label {
  flex: none;
}

.savings-jar .savings-jar__plaque-coin {
  position: static;
  width: 1.7em;
  height: 1.7em;
  flex: none;
  filter: drop-shadow(1px 2px 0 #00000033);
}

.savings-jar__plaque-value {
  font-family: 'BlockLedger Minecraft Numeric', Consolas, monospace;
  font-size: 1.15em;
  font-synthesis: none;
  letter-spacing: 0;
}

@media (prefers-reduced-motion: reduce) {
  .savings-jar::before,
  .savings-jar::after { animation: none; opacity: .8; }
}
</style>

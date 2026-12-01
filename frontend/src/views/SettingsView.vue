<script setup lang="ts">
import { nextTick, ref, watch } from 'vue'
import gearIcon from '@/assets/blockledger/ledger/gear_icon.svg'
import musicIcon from '@/assets/blockledger/ledger/icon_music.svg'
import soundIcon from '@/assets/blockledger/ledger/icon_sound.svg'
import displayIcon from '@/assets/blockledger/ledger/icon_display.svg'
import scaleIcon from '@/assets/blockledger/ledger/icon_book_user.svg'
import brightnessIcon from '@/assets/blockledger/ledger/icon_brightness.svg'
import accountIcon from '@/assets/blockledger/ledger/icon_person.svg'
import chestIcon from '@/assets/blockledger/ledger/chest_icon.png'
import redBookIcon from '@/assets/blockledger/ledger/icon_book_red.svg'
import wrenchIcon from '@/assets/blockledger/ledger/icon_wrench.svg'
import calendarIcon from '@/assets/blockledger/ledger/calendar.svg'
import globeIcon from '@/assets/blockledger/ledger/icon_globe.svg'
import booksIcon from '@/assets/blockledger/ledger/icon_books.svg'
import { useAuthStore } from '@/stores/auth'
import { BRIGHTNESS_RANGE, SCALE_RANGE, useSettingsStore } from '@/stores/settings'
import { musicStatus } from '@/services/backgroundMusic'
import { APP_VERSION } from '@/version'

const auth = useAuthStore()
const settings = useSettingsStore()

const aboutDialog = ref<HTMLDialogElement | null>(null)
const aboutOpen = ref(false)

watch(aboutOpen, async (open) => {
  await nextTick()
  if (open && !aboutDialog.value?.open) aboutDialog.value?.showModal()
  if (!open && aboutDialog.value?.open) aboutDialog.value.close()
})

function onScale(event: Event) {
  settings.update({ scale: Number((event.target as HTMLInputElement).value) / 100 })
}

function onBrightness(event: Event) {
  settings.update({ brightness: Number((event.target as HTMLInputElement).value) / 100 })
}

function logout() {
  auth.logout()
}
</script>

<template>
  <section class="book-spread setting-spread" aria-label="设置书页">
    <div class="book-pane book-pane--left setting-pane">
      <header class="book-pane__heading">
        <img :src="gearIcon" alt="" aria-hidden="true" />
        <h1>设置</h1>
      </header>

      <section class="setting-panel" aria-labelledby="sound-panel">
        <h2 id="sound-panel" class="setting-panel__title">
          <img :src="musicIcon" alt="" aria-hidden="true" /><span>声音设置</span>
        </h2>
        <div class="setting-row">
          <img class="setting-row__icon" :src="musicIcon" alt="" aria-hidden="true" />
          <span class="setting-row__label">背景音乐</span>
          <button
            class="setting-toggle" :class="{ 'setting-toggle--on': settings.music }"
            type="button" role="switch" :aria-checked="settings.music" aria-label="背景音乐"
            @click="settings.update({ music: !settings.music })"
          ><span>{{ settings.music ? '开' : '关' }}</span></button>
        </div>
        <div class="setting-row">
          <img class="setting-row__icon" :src="soundIcon" alt="" aria-hidden="true" />
          <span class="setting-row__label">音效</span>
          <button
            class="setting-toggle" :class="{ 'setting-toggle--on': settings.sound }"
            type="button" role="switch" :aria-checked="settings.sound" aria-label="音效"
            @click="settings.update({ sound: !settings.sound })"
          ><span>{{ settings.sound ? '开' : '关' }}</span></button>
        </div>
      </section>

      <section class="setting-panel" aria-labelledby="display-panel">
        <h2 id="display-panel" class="setting-panel__title">
          <img :src="displayIcon" alt="" aria-hidden="true" /><span>显示设置</span>
        </h2>
        <label class="setting-row setting-row--slider">
          <img class="setting-row__icon" :src="scaleIcon" alt="" aria-hidden="true" />
          <span class="setting-row__label">界面缩放</span>
          <input
            class="setting-slider" type="range" aria-label="界面缩放"
            :min="SCALE_RANGE.min * 100" :max="SCALE_RANGE.max * 100" :step="SCALE_RANGE.step * 100"
            :value="settings.scale * 100" :aria-valuetext="`${settings.scalePercent}%`"
            @input="onScale"
          />
        </label>
        <label class="setting-row setting-row--slider">
          <img class="setting-row__icon" :src="brightnessIcon" alt="" aria-hidden="true" />
          <span class="setting-row__label">界面亮度</span>
          <input
            class="setting-slider" type="range" aria-label="界面亮度"
            :min="BRIGHTNESS_RANGE.min * 100" :max="BRIGHTNESS_RANGE.max * 100" :step="BRIGHTNESS_RANGE.step * 100"
            :value="settings.brightness * 100" :aria-valuetext="`${settings.brightnessPercent}%`"
            @input="onBrightness"
          />
        </label>
      </section>

      <p class="setting-footnote">
        <template v-if="musicStatus === 'missing'">背景音乐等待添加主菜单音频。</template>
        <template v-else-if="musicStatus === 'error'">背景音乐加载失败，请检查音频文件。</template>
        <template v-else-if="settings.music && musicStatus === 'ready'">点击页面后开始播放背景音乐。</template>
        缩放与亮度保存在本机；选中音效已接入；备份与提醒暂未接入。
      </p>
    </div>

    <div class="book-pane book-pane--right setting-pane setting-pane--right">
      <section class="setting-panel" aria-labelledby="account-panel">
        <h2 id="account-panel" class="setting-panel__title">
          <img :src="accountIcon" alt="" aria-hidden="true" /><span>数据与账户</span>
        </h2>
        <div class="setting-row">
          <img class="setting-row__icon" :src="scaleIcon" alt="" aria-hidden="true" />
          <span class="setting-row__label">账号信息</span>
          <span class="setting-row__value">{{ auth.user ? `玩家： ${auth.user.username}` : '未登录' }}</span>
        </div>
        <div class="setting-row">
          <img class="setting-row__icon" :src="chestIcon" alt="" aria-hidden="true" />
          <span class="setting-row__label">数据备份</span>
          <button class="setting-button" type="button" disabled title="备份接口将在后续阶段接入">备份/恢复</button>
        </div>
        <div class="setting-row">
          <img class="setting-row__icon" :src="redBookIcon" alt="" aria-hidden="true" />
          <span class="setting-row__label">退出账号</span>
          <button class="setting-button setting-button--danger" type="button" :disabled="!auth.user" @click="logout">退出登录</button>
        </div>
      </section>

      <section class="setting-panel" aria-labelledby="other-panel">
        <h2 id="other-panel" class="setting-panel__title">
          <img :src="wrenchIcon" alt="" aria-hidden="true" /><span>其他</span>
        </h2>
        <div class="setting-row">
          <img class="setting-row__icon" :src="calendarIcon" alt="" aria-hidden="true" />
          <span class="setting-row__label">记账提醒</span>
          <button
            class="setting-toggle" :class="{ 'setting-toggle--on': settings.reminder }"
            type="button" role="switch" :aria-checked="settings.reminder" aria-label="记账提醒"
            @click="settings.update({ reminder: !settings.reminder })"
          ><span>{{ settings.reminder ? '开' : '关' }}</span></button>
        </div>
        <div class="setting-row">
          <img class="setting-row__icon" :src="globeIcon" alt="" aria-hidden="true" />
          <span class="setting-row__label">语言</span>
          <button class="setting-button" type="button" disabled title="当前仅提供简体中文">简体中文</button>
        </div>
        <div class="setting-row">
          <img class="setting-row__icon" :src="booksIcon" alt="" aria-hidden="true" />
          <span class="setting-row__label">关于本应用</span>
          <button class="setting-button" type="button" @click="aboutOpen = true">查看</button>
        </div>
      </section>

      <p class="setting-version">{{ APP_VERSION }}</p>
    </div>
  </section>

  <dialog ref="aboutDialog" class="setting-about" aria-labelledby="about-title" @close="aboutOpen = false">
    <header class="setting-about__heading">
      <img :src="booksIcon" alt="" aria-hidden="true" />
      <h2 id="about-title">关于本应用</h2>
      <button class="setting-about__close" type="button" aria-label="关闭关于窗口" @click="aboutOpen = false">×</button>
    </header>
    <dl class="setting-about__list">
      <div><dt>名称</dt><dd>BlockLedger · 我的像素账本</dd></div>
      <div><dt>版本</dt><dd>{{ APP_VERSION }}</dd></div>
      <div><dt>数据</dt><dd>账目保存在本地 FastAPI + MySQL，按登录账号隔离</dd></div>
      <div><dt>素材</dt><dd>原版纹理来源见 assets/minecraft/ledger/SOURCE.md</dd></div>
    </dl>
    <button class="book-action setting-about__action" type="button" @click="aboutOpen = false">关闭</button>
  </dialog>
</template>


<style scoped>
.setting-panel__title img,
.setting-row__icon {
  object-fit: contain;
  image-rendering: pixelated;
  filter: drop-shadow(1px 2px 0 #33291b55);
}
.setting-panel__title img { width: 44px; height: 44px; }
.setting-row__icon { width: 40px; height: 40px; }
@media (max-height: 800px) {
  .setting-panel__title img { width: 34px; height: 34px; }
  .setting-row__icon { width: 32px; height: 32px; }
}
</style>

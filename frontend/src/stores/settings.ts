import { defineStore } from 'pinia'

export interface UserSettings {
  /** 背景音乐开关（播放用户提供的 menu 音频） */
  music: boolean
  /** 界面选中音效开关 */
  sound: boolean
  /** 界面缩放，1 为原始大小 */
  scale: number
  /** 界面亮度，1 为原始亮度 */
  brightness: number
  /** 记账提醒开关（提醒功能接入后生效） */
  reminder: boolean
  language: 'zh-CN'
}

export const STORAGE_KEY = 'blockledger_settings'
export const SCALE_RANGE = { min: 0.9, max: 1.1, step: 0.05 } as const
export const BRIGHTNESS_RANGE = { min: 0.7, max: 1.2, step: 0.05 } as const

export const defaultSettings: UserSettings = {
  music: true,
  sound: true,
  scale: 1,
  brightness: 1,
  reminder: true,
  language: 'zh-CN',
}

function clamp(value: number, min: number, max: number): number {
  return Math.min(max, Math.max(min, value))
}

function roundToStep(value: number, step: number): number {
  return Math.round(value / step) * step
}

function readSettings(): UserSettings {
  const fallback: UserSettings = { ...defaultSettings }
  if (typeof localStorage === 'undefined') return fallback
  try {
    const raw = localStorage.getItem(STORAGE_KEY)
    if (!raw) return fallback
    const parsed = JSON.parse(raw) as Partial<UserSettings>
    return {
      music: typeof parsed.music === 'boolean' ? parsed.music : fallback.music,
      sound: typeof parsed.sound === 'boolean' ? parsed.sound : fallback.sound,
      scale: typeof parsed.scale === 'number'
        ? clamp(roundToStep(parsed.scale, SCALE_RANGE.step), SCALE_RANGE.min, SCALE_RANGE.max)
        : fallback.scale,
      brightness: typeof parsed.brightness === 'number'
        ? clamp(roundToStep(parsed.brightness, BRIGHTNESS_RANGE.step), BRIGHTNESS_RANGE.min, BRIGHTNESS_RANGE.max)
        : fallback.brightness,
      reminder: typeof parsed.reminder === 'boolean' ? parsed.reminder : fallback.reminder,
      language: 'zh-CN',
    }
  } catch {
    return fallback
  }
}

/** 只改界面表现：缩放与亮度通过 CSS 变量作用在书页外壳上，不动任何财务数据。 */
export function applySettings(settings: UserSettings): void {
  if (typeof document === 'undefined') return
  const root = document.documentElement
  root.style.setProperty('--ui-scale', settings.scale.toFixed(2))
  root.style.setProperty('--ui-brightness', settings.brightness.toFixed(2))
  root.classList.toggle('ui-scaled', settings.scale !== 1)
  root.classList.toggle('ui-dimmed', settings.brightness !== 1)
}

export const useSettingsStore = defineStore('settings', {
  state: (): UserSettings => readSettings(),
  getters: {
    scalePercent: (state) => Math.round(state.scale * 100),
    brightnessPercent: (state) => Math.round(state.brightness * 100),
  },
  actions: {
    apply() {
      applySettings(this)
    },
    update(patch: Partial<UserSettings>) {
      if (patch.scale !== undefined) {
        patch.scale = Math.round(clamp(roundToStep(patch.scale, SCALE_RANGE.step), SCALE_RANGE.min, SCALE_RANGE.max) * 100) / 100
      }
      if (patch.brightness !== undefined) {
        patch.brightness = Math.round(clamp(roundToStep(patch.brightness, BRIGHTNESS_RANGE.step), BRIGHTNESS_RANGE.min, BRIGHTNESS_RANGE.max) * 100) / 100
      }
      Object.assign(this, patch, { language: 'zh-CN' as const })
      this.save()
    },
    reset() {
      Object.assign(this, defaultSettings)
      this.save()
    },
    save() {
      const data: UserSettings = {
        music: this.music,
        sound: this.sound,
        scale: this.scale,
        brightness: this.brightness,
        reminder: this.reminder,
        language: this.language,
      }
      try {
        localStorage.setItem(STORAGE_KEY, JSON.stringify(data))
      } catch {
        // 隐私模式下写入会失败，只保留当前会话内的表现。
      }
      applySettings(data)
    },
  },
})

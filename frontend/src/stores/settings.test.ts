import { beforeEach, describe, expect, it } from 'vitest'
import { createPinia, setActivePinia } from 'pinia'
import { BRIGHTNESS_RANGE, SCALE_RANGE, STORAGE_KEY, defaultSettings, useSettingsStore } from './settings'

describe('界面设置', () => {
  beforeEach(() => {
    localStorage.clear()
    document.documentElement.className = ''
    document.documentElement.removeAttribute('style')
    setActivePinia(createPinia())
  })

  it('没有存档时使用默认值且不改变页面外观', () => {
    const settings = useSettingsStore()
    expect(settings.music).toBe(defaultSettings.music)
    expect(settings.scale).toBe(1)
    expect(settings.brightness).toBe(1)
    expect(document.documentElement.classList.contains('ui-scaled')).toBe(false)
    expect(document.documentElement.classList.contains('ui-dimmed')).toBe(false)
  })

  it('更新开关与亮度时写入本地存档并作用到外壳', () => {
    const settings = useSettingsStore()
    settings.update({ music: false, brightness: 0.7 })
    expect(settings.music).toBe(false)

    const stored = JSON.parse(localStorage.getItem(STORAGE_KEY) ?? '{}')
    expect(stored).toMatchObject({ music: false, brightness: 0.7, language: 'zh-CN' })
    expect(document.documentElement.classList.contains('ui-dimmed')).toBe(true)
    expect(document.documentElement.style.getPropertyValue('--ui-brightness')).toBe('0.70')
  })

  it('缩放与亮度超出范围时被夹到允许区间', () => {
    const settings = useSettingsStore()
    settings.update({ scale: 4, brightness: 0.1 })
    expect(settings.scale).toBe(SCALE_RANGE.max)
    expect(settings.brightness).toBe(BRIGHTNESS_RANGE.min)
  })

  it('存档损坏时回到默认值，重置后清除自定义外观', () => {
    localStorage.setItem(STORAGE_KEY, '{not json')
    expect(useSettingsStore().scale).toBe(1)

    const settings = useSettingsStore()
    settings.update({ scale: 1.1, brightness: 0.8 })
    expect(document.documentElement.classList.contains('ui-scaled')).toBe(true)
    settings.reset()
    expect(settings.scale).toBe(1)
    expect(settings.brightness).toBe(1)
    expect(document.documentElement.classList.contains('ui-scaled')).toBe(false)
    expect(document.documentElement.classList.contains('ui-dimmed')).toBe(false)
    expect(JSON.parse(localStorage.getItem(STORAGE_KEY) ?? '{}')).toMatchObject(defaultSettings)
  })
})

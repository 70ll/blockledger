import { describe, expect, it } from 'vitest'
import { mount } from '@vue/test-utils'
import EmeraldAmount from './EmeraldAmount.vue'

describe('Minecraft amount display', () => {
  it('formats only the displayed value while preserving decimal cents', () => {
    const whole = mount(EmeraldAmount, { props: { value: '2000.00', sign: '+', pixel: true } })
    const cents = mount(EmeraldAmount, { props: { value: '2452.25', sign: '-', pixel: true } })
    const balance = mount(EmeraldAmount, { props: { value: '-179.00', pixel: true } })
    expect(whole.get('.emerald-amount__number').text()).toBe('+2,000')
    expect(cents.get('.emerald-amount__number').text()).toBe('-2,452.25')
    expect(balance.get('.emerald-amount__number').text()).toBe('-179')
  })

  it('keeps the plain currency display available for other views', () => {
    const wrapper = mount(EmeraldAmount, { props: { value: '100.00' } })
    expect(wrapper.get('.emerald-amount__number').text()).toBe('¥100.00')
  })
})

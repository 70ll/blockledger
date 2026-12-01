import { describe, expect, it } from 'vitest'
import router, { navigation } from './index'

describe('phase-one routes', () => {
  it('provides all six named pages', () => {
    expect(navigation.map(({ path }) => path)).toEqual([
      '/ledger', '/history', '/savings', '/statistics', '/achievements', '/settings',
    ])
    for (const { path, label } of navigation) {
      expect(router.resolve(path).meta.title).toBe(label)
    }
  })

  it('redirects the root to the current ledger', () => {
    const root = router.getRoutes().find((route) => route.path === '/')
    expect(root?.redirect).toBe('/ledger')
  })
})

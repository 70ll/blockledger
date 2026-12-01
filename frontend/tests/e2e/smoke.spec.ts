import { expect, test } from '@playwright/test'

test('opens the ledger and switches every section', async ({ page }) => {
  await page.goto('/')
  await expect(page).toHaveURL(/\/ledger$/)
  await expect(page.getByRole('heading', { name: '本月记账' })).toBeVisible()

  for (const [label, path] of [
    ['往期账单', '/history'],
    ['存钱罐', '/savings'],
    ['统计与图表', '/statistics'],
    ['成就', '/achievements'],
    ['设置', '/settings'],
  ] as const) {
    await page.getByRole('navigation', { name: '主导航' }).getByRole('link', { name: label }).click()
    await expect(page).toHaveURL(new RegExp(`${path}$`))
    await expect(page.getByRole('heading', { name: label, exact: true })).toBeVisible()
  }
})

test('navigation is reachable by keyboard', async ({ page }) => {
  await page.goto('/ledger')
  await page.keyboard.press('Tab')
  await expect(page.getByRole('link', { name: '跳转到页面内容' })).toBeFocused()
  await page.keyboard.press('Tab')
  await expect(page.getByRole('link', { name: '本月记账' })).toBeFocused()
  await page.keyboard.press('Tab')
  await page.keyboard.press('Enter')
  await expect(page).toHaveURL(/\/history$/)
})

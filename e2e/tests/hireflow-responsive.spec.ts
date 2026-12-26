import { test, expect } from '@playwright/test'

const pages = [
  '/dashboard',
  '/jobs',
  '/candidates',
  '/applications',
  '/interviews',
  '/evaluations',
  '/departments',
  '/reports',
  '/team',
  '/profile',
  '/about',
  '/settings',
  '/auth/login',
  '/auth/signup',
  '/auth/recover-password',
]

for (const path of pages) {
  test(`${path} mobil ve tablet görünümünde taşmıyor`, async ({ page }) => {
    await page.goto(path)
    await expect(page.locator('#app')).toBeVisible()

    const dimensions = await page.evaluate(() => ({
      viewport: document.documentElement.clientWidth,
      document: document.documentElement.scrollWidth,
      body: document.body.scrollWidth,
    }))

    expect(
      dimensions.document,
      `${path}: belge genişliği ekranı aşıyor. ${JSON.stringify(dimensions)}`,
    ).toBeLessThanOrEqual(dimensions.viewport + 1)

    expect(
      dimensions.body,
      `${path}: sayfa gövdesi ekranı aşıyor. ${JSON.stringify(dimensions)}`,
    ).toBeLessThanOrEqual(dimensions.viewport + 1)
  })
}

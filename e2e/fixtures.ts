import { test as base, expect } from '@playwright/test'

type Fixtures = {
  authenticatedPage: import('@playwright/test').Page
}

export const test = base.extend<Fixtures>({
  authenticatedPage: async ({ page, request }, use) => {
    const email = process.env.E2E_EMAIL?.trim()
    const password = process.env.E2E_PASSWORD
    const apiBase = process.env.E2E_API_BASE_URL ?? 'http://localhost:8010/api/v1'

    if (!email || !password) {
      throw new Error('E2E_EMAIL ve E2E_PASSWORD ortam değişkenleri tanımlanmalı.')
    }

    const response = await request.post(`${apiBase}/auth/login`, {
      data: { email, password },
      headers: { 'Content-Type': 'application/json' },
    })

    if (!response.ok()) {
      const errorBody = await response.text()
      throw new Error(`E2E girişi başarısız: HTTP ${response.status()} — ${errorBody}`)
    }

    const result = await response.json()

    if (!result.access_token) {
      throw new Error('Giriş yanıtında access_token bulunamadı.')
    }

    await page.addInitScript((token: string) => {
      localStorage.setItem('hireflow_access_token', token)
      localStorage.setItem('hireflow_locale', 'tr')
    }, result.access_token)

    await use(page)
  },
})

export { expect }

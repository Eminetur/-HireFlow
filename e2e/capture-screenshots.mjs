import { chromium } from '@playwright/test'
import { mkdir } from 'node:fs/promises'

const apiBase = process.env.E2E_API_BASE_URL ?? 'http://localhost:8010/api/v1'
const appBase = process.env.E2E_BASE_URL ?? 'http://localhost:5173'
const email = process.env.E2E_EMAIL?.trim()
const password = process.env.E2E_PASSWORD

if (!email || !password) {
  throw new Error('E2E_EMAIL ve E2E_PASSWORD tanımlanmalı.')
}

const response = await fetch(`${apiBase}/auth/login`, {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ email, password }),
})

if (!response.ok) {
  throw new Error(`API girişi başarısız. HTTP ${response.status}`)
}

const auth = await response.json()

if (!auth.access_token) {
  throw new Error('API yanıtında access_token bulunamadı.')
}

const outputDir = 'docs/screenshots'
await mkdir(outputDir, { recursive: true })

const pages = [
  { path: '/dashboard', name: 'dashboard' },
  { path: '/jobs', name: 'jobs' },
  { path: '/candidates', name: 'candidates' },
  { path: '/applications', name: 'applications' },
  { path: '/interviews', name: 'interviews' },
  { path: '/evaluations', name: 'evaluations' },
  { path: '/departments', name: 'departments' },
  { path: '/team', name: 'team' },
  { path: '/reports', name: 'reports' },
  { path: '/settings', name: 'settings' },
]

const browser = await chromium.launch({ headless: true })

try {
  const context = await browser.newContext({
    viewport: { width: 1440, height: 1000 },
    deviceScaleFactor: 1,
  })

  await context.addInitScript((token) => {
    localStorage.setItem('hireflow_access_token', token)
    localStorage.setItem('hireflow_locale', 'en')
  }, auth.access_token)

  const page = await context.newPage()

  for (const item of pages) {
    const url = `${appBase}${item.path}`

    console.log(`Ekran açılıyor: ${item.path}`)

    await page.goto(url, { waitUntil: 'domcontentloaded' })
    await page.locator('body').waitFor()
    await page.waitForTimeout(1200)

    if (/\/(login|signin)(\/|$)/i.test(new URL(page.url()).pathname)) {
      throw new Error(`${item.path} sayfasında oturum açılamadı.`)
    }

    await page.evaluate(() => document.fonts.ready)

    const file = `${outputDir}/${item.name}.png`

    await page.screenshot({
      path: file,
      fullPage: true,
      animations: 'disabled',
    })

    console.log(`Kaydedildi: ${file}`)
  }

  await context.close()
} finally {
  await browser.close()
}

console.log('Tüm ekran görüntüleri hazır.')

import { test, expect } from '@playwright/test'

const pages = [
  { path: '/dashboard', title: 'Genel Bakış' },
  { path: '/jobs', title: 'İş İlanları' },
  { path: '/candidates', title: 'Adaylar' },
  { path: '/applications', title: 'Başvurular' },
  { path: '/interviews', title: 'Mülakat Takvimi' },
  { path: '/evaluations', title: 'Değerlendirmeler' },
  { path: '/departments', title: 'Departmanlar' },
  { path: '/reports', title: 'Raporlar' },
  { path: '/team', title: 'Kullanıcılar ve Yetkiler' },
  { path: '/profile', title: 'Profilim' },
  { path: '/about', title: 'HireFlow Hakkında' },
  { path: '/settings', title: 'Ayarlar' },
  { path: '/auth/login', title: 'Giriş' },
  { path: '/auth/signup', title: 'Kayıt' },
  { path: '/auth/recover-password', title: 'Şifre' },
]

for (const item of pages) {
  test(`${item.title} sayfası açılıyor`, async ({ page }) => {
    const pageErrors: string[] = []

    page.on('pageerror', (error) => {
      if (error.message.includes('ResizeObserver loop completed with undelivered notifications')) {
        return
      }

      pageErrors.push(error.message)
    })

    await page.goto(item.path)
    await expect(page.locator('#app')).toBeVisible()
    await expect(page.locator('#app')).not.toBeEmpty()

    expect(pageErrors, `${item.title} sayfasında JavaScript hatası`).toEqual([])
  })
}

test('Ana sayfaya gidildiğinde dashboard açılıyor', async ({ page }) => {
  await page.goto('/')
  await expect(page).toHaveURL(/dashboard/)
  await expect(page.locator('#app')).toBeVisible()
})

test('Geçersiz adres dashboard sayfasına yönlendiriliyor', async ({ page }) => {
  await page.goto('/bu-sayfa-mevcut-degil')
  await expect(page).toHaveURL(/dashboard/)
})

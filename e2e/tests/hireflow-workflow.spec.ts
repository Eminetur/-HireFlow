import { test, expect } from '@playwright/test'

test('HireFlow adaydan değerlendirmeye uçtan uca iş akışı', async ({ page }) => {
  const unique = Date.now()
  const candidateName = `Test Aday ${unique}`
  const candidateEmail = `test.${unique}@hireflow.dev`
  const jobTitle = `Test Backend Developer ${unique}`

  await page.goto('/candidates')

  await page.getByRole('button', { name: /Aday ekle/ }).click()

  const candidateModal = page.locator('.candidate-modal')
  await candidateModal.locator('input[placeholder*="Ayşe"]').fill(candidateName)
  await candidateModal.locator('input[type="email"]').fill(candidateEmail)
  await candidateModal.locator('select').selectOption({ label: 'Backend Developer' })
  await candidateModal.locator('input[placeholder*="3 yıl"]').fill('2 yıl')
  await candidateModal.getByRole('button', { name: /Adayı kaydet/ }).click()

  await expect(page.getByText(candidateName).first()).toBeVisible()

  await page.goto('/jobs')
  await page.getByRole('button', { name: /Yeni ilan oluştur/ }).click()

  const jobModal = page.locator('.modal-backdrop .modal').last()
  await jobModal.locator('input').first().fill(jobTitle)
  await jobModal.locator('select').nth(0).selectOption({ label: 'Yazılım' })
  await jobModal.locator('select').nth(1).selectOption({ label: 'Uzaktan' })
  await jobModal.locator('select').nth(2).selectOption({ label: 'Tam zamanlı' })
  await jobModal.getByRole('button', { name: 'Taslak oluştur' }).click()

  await expect(page.getByText(jobTitle).first()).toBeVisible()

  await page.goto('/applications')
  await page.getByRole('button', { name: /Başvuru ekle/ }).first().click()

  const applicationModal = page.locator('.modal-backdrop .modal').last()
  await applicationModal.locator('select').selectOption({ label: `${candidateName} — ${candidateEmail}` })
  await applicationModal.getByRole('button', { name: 'Başvuru oluştur' }).click()

  await expect(page.getByText(candidateName).first()).toBeVisible()

  await page.getByText(candidateName).first().click()
  const applicationDetail = page.locator('.modal-backdrop .modal').last()
  await applicationDetail.locator('.stage-select').selectOption({ label: 'İncelemede' })
  await expect(page.locator('.modal-backdrop')).toHaveCount(0)

  await page.goto('/interviews')
  await page.getByRole('button', { name: /Mülakat planla/ }).first().click()

  const interviewModal = page.locator('.modal-backdrop .modal').last()
  const tomorrow = new Date()
  tomorrow.setDate(tomorrow.getDate() + 1)
  const interviewDate = [
    tomorrow.getFullYear(),
    String(tomorrow.getMonth() + 1).padStart(2, '0'),
    String(tomorrow.getDate()).padStart(2, '0'),
  ].join('-')

  await interviewModal.locator('select').first().selectOption({ label: `${candidateName} — ${candidateEmail}` })
  await interviewModal.locator('input[type="date"]').fill(interviewDate)
  await interviewModal.locator('input[type="time"]').fill('14:00')
  await interviewModal.locator('select').nth(1).selectOption({ label: '60 dk' })
  await interviewModal.locator('select').nth(2).selectOption({ label: 'Teknik mülakat' })
  await interviewModal.locator('input').last().fill('Test Görüşmeci')
  await interviewModal.getByRole('button', { name: 'Mülakatı kaydet' }).click()

  await expect(page.getByText(candidateName).first()).toBeVisible()

  await page.goto('/evaluations')
  await page.getByRole('button', { name: /Değerlendirme ekle/ }).click()

  const evaluationModal = page.locator('.modal-backdrop .modal').last()
  await evaluationModal.locator('select').first().selectOption({ label: `${candidateName} — ${candidateEmail}` })
  await evaluationModal.locator('input[placeholder="Ad Soyad"]').fill('Test Değerlendirici')

  for (const rating of await evaluationModal.locator('.rating-row select').all()) {
    await rating.selectOption('4')
  }

  await evaluationModal.locator('textarea').nth(0).fill('Teknik açıdan güçlü.')
  await evaluationModal.locator('textarea').nth(1).fill('İleri seviye deneyim kazanabilir.')
  await evaluationModal.locator('textarea').nth(2).fill('Uçtan uca test değerlendirmesi.')
  await evaluationModal.locator('select').last().selectOption({ label: 'Olumlu' })
  await evaluationModal.getByRole('button', { name: 'Değerlendirmeyi kaydet' }).click()

  await expect(page.getByText(candidateName).first()).toBeVisible()

  await page.reload()

  const savedData = await page.evaluate(() => {
    const raw = localStorage.getItem('hireflow_app_data')
    return raw ? JSON.parse(raw) : null
  })

  expect(savedData).not.toBeNull()
  expect(savedData.candidates.some((item: { email: string }) => item.email === candidateEmail)).toBe(true)
  expect(savedData.applications.some((item: { email: string }) => item.email === candidateEmail)).toBe(true)
  expect(savedData.interviews.some((item: { candidate: string }) => item.candidate === candidateName)).toBe(true)
  expect(savedData.evaluations.some((item: { name: string }) => item.name === candidateName)).toBe(true)
})

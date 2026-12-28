import { test, expect } from '../fixtures'

test('HireFlow adaydan değerlendirmeye uçtan uca iş akışı', async ({ authenticatedPage: page }) => {
  const unique = Date.now()
  const candidateName = `Test Aday ${unique}`
  const candidateEmail = `test.${unique}@hireflow.dev`
  const jobTitle = `Test Backend Developer ${unique}`

  // 1. Aday oluştur
  await page.goto('/candidates')
  await page.getByRole('button', { name: /aday ekle/i }).click()

  const candidateModal = page.locator('.candidate-modal')
  await candidateModal.locator('input').nth(0).fill(candidateName)
  await candidateModal.locator('input[type="email"]').fill(candidateEmail)
  await candidateModal.locator('select').selectOption('Backend Developer')
  await candidateModal.locator('button[type="submit"]').click()

  await expect(page.getByText(candidateName).first()).toBeVisible()

  // 2. İlan oluştur
  await page.goto('/jobs')
  await page.locator('.page-header button').first().click()

  const jobModal = page.locator('.modal-backdrop form.modal').last()
  await jobModal.locator('input').first().fill(jobTitle)
  await jobModal.locator('select').nth(0).selectOption('Software')
  await jobModal.locator('select').nth(1).selectOption('Remote')
  await jobModal.locator('select').nth(2).selectOption('full_time')
  await jobModal.locator('button[type="submit"]').click()

  await expect(page.getByText(jobTitle).first()).toBeVisible()

  // Taslak ilanı yayınla ve durum değişikliğini doğrula
  await page.getByRole('button', { name: `${jobTitle} change status` }).click()

  const publishedJob = page.locator('.job-row').filter({ hasText: jobTitle }).locator('.status.live')

  await expect(publishedJob).toBeVisible({ timeout: 15000 })

  // 3. Başvuru oluştur
  const jobsResponsePromise = page.waitForResponse(
    (response) => response.url().includes('/api/v1/jobs') && response.request().method() === 'GET' && response.ok(),
  )

  await page.goto('/applications')

  const jobsResponse = await jobsResponsePromise
  const loadedJobs = await jobsResponse.json()
  const createdJob = loadedJobs.find((job: { title: string; status: string }) => job.title === jobTitle)

  expect(createdJob?.status).toBe('published')

  await page
    .getByRole('button', { name: /başvuru ekle/i })
    .first()
    .click()

  const applicationModal = page.locator('.modal-backdrop .modal').last()
  await applicationModal
    .locator('select')
    .nth(0)
    .selectOption({
      label: `${candidateName} — ${candidateEmail}`,
    })
  const jobSelect = applicationModal.locator('select').nth(1)
  const jobOption = jobSelect.locator('option').filter({ hasText: jobTitle })

  await expect(jobOption).toHaveCount(1, { timeout: 15000 })
  const jobValue = await jobOption.getAttribute('value')

  expect(jobValue).toBeTruthy()
  await jobSelect.selectOption({ value: jobValue! })
  await expect(jobSelect).toHaveValue(jobValue!)
  await applicationModal.locator('button[type="submit"]').click()
  await expect(applicationModal).toBeHidden()

  // 4. Mülakat planla
  await page.goto('/interviews')
  await page.locator('.page-header button').click()

  const interviewModal = page.locator('.modal-backdrop form.modal').last()

  const tomorrow = new Date()
  tomorrow.setDate(tomorrow.getDate() + 1)

  const interviewDate = [
    tomorrow.getFullYear(),
    String(tomorrow.getMonth() + 1).padStart(2, '0'),
    String(tomorrow.getDate()).padStart(2, '0'),
  ].join('-')

  await interviewModal
    .locator('select')
    .nth(0)
    .selectOption({
      label: `${candidateName} — ${jobTitle}`,
    })
  await interviewModal.locator('input[type="date"]').fill(interviewDate)
  await interviewModal.locator('input[type="time"]').fill('14:00')
  await interviewModal.locator('select').nth(1).selectOption('60 dk')
  await interviewModal.locator('select').nth(2).selectOption('technical')
  await interviewModal.locator('button[type="submit"]').click()

  await expect(interviewModal).toBeHidden()

  // 5. Değerlendirme oluştur
  await page.goto('/evaluations')
  await page.locator('.page-header button').click()

  const evaluationModal = page.locator('.modal-backdrop form.modal').last()

  await evaluationModal
    .locator('select')
    .first()
    .selectOption({
      label: `${candidateName} — ${jobTitle}`,
    })

  for (const rating of await evaluationModal.locator('.rating-row select').all()) {
    await rating.selectOption('4')
  }

  await evaluationModal.locator('textarea').nth(0).fill('Teknik açıdan güçlü.')
  await evaluationModal.locator('textarea').nth(1).fill('İleri seviye deneyim kazanabilir.')
  await evaluationModal.locator('textarea').nth(2).fill('Uçtan uca test değerlendirmesi.')

  await evaluationModal.locator('button[type="submit"]').click()

  await expect(evaluationModal).toBeHidden()
  await expect(page.getByText(candidateName).first()).toBeVisible()
})

import { test, expect } from '@playwright/test'

test('Departman ve ekip yönetimi: CRUD ve ilişki kuralları', async ({ page }) => {
  const unique = Date.now()
  const departmentName = `Test Departman ${unique}`
  const updatedDepartmentName = `Güncel Departman ${unique}`
  const memberName = `Test Kullanıcı ${unique}`
  const memberEmail = `admin.${unique}@hireflow.dev`

  await page.goto('/departments')
  await page.getByRole('button', { name: /Departman ekle/ }).click()

  const departmentModal = page.locator('.modal-backdrop .modal').last()
  await departmentModal.locator('input').nth(0).fill(departmentName)
  await departmentModal.locator('textarea').fill('Otomatik test departmanı')
  await departmentModal.locator('input').nth(1).fill('Test Yönetici')
  await departmentModal.locator('input[type="number"]').nth(0).fill('5')
  await departmentModal.getByRole('button', { name: 'Kaydet' }).click()

  const departmentCard = page.locator('.department-card').filter({ hasText: departmentName })
  await expect(departmentCard).toBeVisible()

  await departmentCard.getByRole('button', { name: 'Düzenle' }).click()
  const editModal = page.locator('.modal-backdrop .modal').last()
  await editModal.locator('input').nth(0).fill(updatedDepartmentName)
  await editModal.getByRole('button', { name: 'Kaydet' }).click()

  const updatedCard = page.locator('.department-card').filter({ hasText: updatedDepartmentName })
  await expect(updatedCard).toBeVisible()

  await updatedCard.getByRole('button', { name: 'Pasifleştir' }).click()
  await expect(updatedCard.getByText('Pasif')).toBeVisible()
  await updatedCard.getByRole('button', { name: 'Aktifleştir' }).click()
  await expect(updatedCard.getByText('Aktif')).toBeVisible()

  await page.goto('/team')
  await page.getByRole('button', { name: /Kullanıcı davet et/ }).click()

  const teamModal = page.locator('.modal-backdrop .modal').last()
  await teamModal.locator('input').nth(0).fill(memberName)
  await teamModal.locator('input[type="email"]').fill(memberEmail)
  await teamModal.locator('select').nth(0).selectOption({ label: 'Görüşmeci' })
  await teamModal.locator('select').nth(1).selectOption({ label: updatedDepartmentName })
  await teamModal.getByRole('button', { name: 'Kullanıcıyı ekle' }).click()

  const memberRow = page.locator('tbody tr').filter({ hasText: memberEmail })
  await expect(memberRow).toBeVisible()

  await page.getByPlaceholder('İsim, e-posta veya departman ara...').fill(memberName)
  await expect(memberRow).toBeVisible()
  await page.getByPlaceholder('İsim, e-posta veya departman ara...').fill('')

  await page.goto('/departments')
  const currentDepartmentCard = page.locator('.department-card').filter({ hasText: updatedDepartmentName })
  await currentDepartmentCard.locator('button.more').click()

  page.once('dialog', dialog => dialog.accept())
  await page.locator('.detail-modal').getByRole('button', { name: 'Departmanı sil' }).click()
  await expect(page.locator('.detail-modal')).toBeVisible()

  await page.goto('/team')
  await page.locator('tbody tr').filter({ hasText: memberEmail }).click()
  page.once('dialog', dialog => dialog.accept())
  await page.locator('.detail-modal').getByRole('button', { name: 'Kullanıcıyı sil' }).click()
  await expect(page.locator('tbody tr').filter({ hasText: memberEmail })).toHaveCount(0)

  await page.goto('/departments')
  await page.locator('.department-card').filter({ hasText: updatedDepartmentName }).locator('button.more').click()
  page.once('dialog', dialog => dialog.accept())
  await page.locator('.detail-modal').getByRole('button', { name: 'Departmanı sil' }).click()
  await expect(page.locator('.department-card').filter({ hasText: updatedDepartmentName })).toHaveCount(0)
})

test('Rapor dönemi seçimi ve CSV dışa aktarma', async ({ page }) => {
  await page.goto('/reports')

  const periodSelect = page.locator('select.period-select')
  await expect(periodSelect).toHaveValue('Son 6 ay')

  await periodSelect.selectOption({ label: 'Son 3 ay' })
  await expect(periodSelect).toHaveValue('Son 3 ay')

  await periodSelect.selectOption({ label: 'Son 12 ay' })
  await expect(periodSelect).toHaveValue('Son 12 ay')

  const downloadPromise = page.waitForEvent('download')
  await page.getByRole('button', { name: /CSV dışa aktar/ }).click()
  const download = await downloadPromise

  expect(download.suggestedFilename()).toBe('hireflow-ise-alim-raporu.csv')
})

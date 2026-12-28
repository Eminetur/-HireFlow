import { test, expect } from '../fixtures'

test('Departman ve ekip yönetimi', async ({ authenticatedPage: page }) => {
  const unique = Date.now()
  const departmentName = `Test Departman ${unique}`
  const updatedDepartmentName = `Güncel Departman ${unique}`
  const memberName = `Test Kullanıcı ${unique}`
  const memberEmail = `admin.${unique}@hireflow.dev`

  await page.goto('/departments')

  await page.getByRole('button', { name: /departman ekle/i }).click()

  const departmentModal = page.locator('.modal-backdrop .modal').last()
  await departmentModal.locator('input').first().fill(departmentName)
  await departmentModal.locator('textarea').fill('Otomatik test departmanı')
  await departmentModal.locator('button[type="submit"]').click()

  let departmentCard = page.locator('.department-card').filter({ hasText: departmentName })
  await expect(departmentCard).toBeVisible()

  await departmentCard.locator('button.button-light').click()

  const editModal = page.locator('.modal-backdrop .modal').last()
  await editModal.locator('input').first().fill(updatedDepartmentName)
  await editModal.locator('button[type="submit"]').click()

  departmentCard = page.locator('.department-card').filter({ hasText: updatedDepartmentName })
  await expect(departmentCard).toBeVisible()

  await departmentCard.locator('button.button-outline').click()
  await expect(departmentCard).toContainText('Pasif')

  await departmentCard.locator('button.button-outline').click()
  await expect(departmentCard).toContainText('Aktif')

  await page.goto('/team')
  await page.locator('.page-header button').first().click()

  const teamModal = page.locator('.modal-backdrop .modal').last()
  await teamModal.locator('input').nth(0).fill(memberName)
  await teamModal.locator('input[type="email"]').fill(memberEmail)
  await teamModal.locator('input[type="password"]').fill('HireflowTest2026!')
  await teamModal.locator('select').nth(0).selectOption('recruiter')
  await teamModal.locator('select').nth(1).selectOption({ label: updatedDepartmentName })
  await teamModal.locator('button[type="submit"]').click()

  const memberRow = page.locator('tbody tr').filter({ hasText: memberEmail })
  await expect(memberRow).toBeVisible()
})

test('Rapor dönemi seçimi ve CSV dışa aktarma', async ({ authenticatedPage: page }) => {
  await page.goto('/reports')

  const periodSelect = page.locator('select.period-select')

  await expect(periodSelect).toHaveValue('6')

  await periodSelect.selectOption('3')
  await expect(periodSelect).toHaveValue('3')

  await periodSelect.selectOption('12')
  await expect(periodSelect).toHaveValue('12')

  const downloadPromise = page.waitForEvent('download')
  await page.getByRole('button', { name: /csv dışa aktar/i }).click()
  const download = await downloadPromise

  expect(download.suggestedFilename()).toBe('hireflow-ise-alim-raporu.csv')
})

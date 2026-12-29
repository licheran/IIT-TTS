import { expect, test } from '@playwright/test'
import { resolve } from 'node:path'

const L6 = resolve(import.meta.dirname, '../../backend/tests/fixtures/l6/l6.xlsx')

test('a period time is checked before saving and can be picked', async ({ page }) => {
  await page.goto('/')
  await expect(page.getByRole('option', { name: 'academic_weekly' })).toBeAttached()
  await page.getByLabel('Name').fill('Times')
  await page.getByRole('button', { name: 'Create' }).click()
  await page.getByRole('link', { name: 'Times' }).click()
  await page.getByRole('link', { name: 'Import / export' }).click()
  await page.getByLabel('Workbook file').setInputFiles(L6)
  await page.getByRole('button', { name: 'Import', exact: true }).click()
  await expect(page.getByText('Imported.')).toBeVisible()
  await page.getByRole('link', { name: 'Tables' }).click()
  await page.getByRole('tab', { name: 'Periods' }).click()

  const cell = page.locator('[role=row][data-key="P01"] [data-column=end]')
  await cell.dblclick()
  const field = page.getByLabel('end of P01', { exact: true })
  await field.fill('9.45')
  await field.press('Enter')
  await expect(page.getByText(/"9.45" is not a time/)).toBeVisible()

  // Picked by mouse: the step of the minutes follows the periods there already.
  await page.getByRole('button', { name: 'Pick end of P01' }).click()
  const panel = page.getByRole('dialog', { name: 'Time for end of P01' })
  await panel.getByLabel('Hour').selectOption('09')
  await panel.getByLabel('Minute').selectOption('30')
  await panel.getByRole('button', { name: 'Done' }).click()
  await expect(field).toHaveValue('09:30')
  await field.press('Enter')
  await expect(cell).toHaveText('09:30')
})

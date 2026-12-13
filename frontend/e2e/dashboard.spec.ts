import { expect, test, type Page } from '@playwright/test'

const pages = [
  { path: '/', heading: /Stunting layanan turun, tetapi ketimpangan/i },
  { path: '/peta', heading: /Sebaran stunting 2024/i },
  { path: '/ketimpangan', heading: /Median turun, jarak antardaerah melebar/i },
  { path: '/layanan', heading: /Tingkat tinggi tidak selalu berarti beban terbesar/i },
  { path: '/determinan', heading: /Asosiasi yang tahan uji/i },
  { path: '/kualitas', heading: /Apa yang perlu dibaca dengan hati-hati/i },
  { path: '/metodologi', heading: /Cara membaca dashboard ini/i },
]

function trackErrors(page: Page): string[] {
  const errors: string[] = []
  page.on('console', (message) => {
    if (message.type() === 'error') errors.push(message.text())
  })
  page.on('pageerror', (error) => errors.push(error.message))
  return errors
}

for (const item of pages) {
  test(`${item.path} memuat tanpa error konsol`, async ({ page }) => {
    const errors = trackErrors(page)
    await page.goto(item.path)
    await expect(
      page.getByRole('heading', { level: 1, name: item.heading }),
    ).toBeVisible()
    await expect(page.getByRole('navigation', { name: 'Navigasi utama' })).toBeVisible()
    await page.waitForTimeout(800)
    expect(errors).toEqual([])
  })
}

test('peta merender 27 wilayah dan tabel', async ({ page }) => {
  await page.goto('/peta')
  await expect(
    page.getByRole('heading', { level: 1, name: /Sebaran stunting/i }),
  ).toBeVisible()
  await expect(page.locator('canvas').first()).toBeVisible()
  await page.getByText('Lihat tabel data').first().click()
  await expect(page.locator('table').first().locator('tbody tr')).toHaveCount(27)
})

test('explorer filter tahun mengubah URL', async ({ page }) => {
  await page.goto('/eksplorer')
  await page.getByLabel('Tahun').selectOption('2023')
  await expect(page).toHaveURL(/tahun=2023/)
  await expect(page.locator('table tbody tr')).toHaveCount(27)
})

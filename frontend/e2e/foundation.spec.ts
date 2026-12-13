import { expect, test, type Page } from '@playwright/test'

const routes = [
  { path: '/status-gizi', heading: /Status gizi balita/i },
  { path: '/ibu-hamil-persalinan', heading: /Layanan dan risiko maternal/i },
  { path: '/bayi-asi', heading: /Praktik bayi dan beban BBLR/i },
  { path: '/sanitasi-infeksi', heading: /Lingkungan dan diare/i },
  { path: '/layanan-pemantauan', heading: /Kapasitas dan penimbangan/i },
]

function trackErrors(page: Page): string[] {
  const errors: string[] = []
  page.on('console', (message) => {
    if (message.type() === 'error') errors.push(message.text())
  })
  page.on('pageerror', (error) => errors.push(error.message))
  return errors
}

for (const item of routes) {
  test(`${item.path} foundation memuat tanpa error`, async ({ page }) => {
    const errors = trackErrors(page)
    await page.goto(item.path)
    await expect(page.getByRole('heading', { level: 1, name: item.heading })).toBeVisible()
    await expect(page.getByRole('navigation', { name: 'Navigasi utama' })).toBeVisible()
    await expect(page.getByText(/Hubungan diuji, tidak terdeteksi/i)).toBeVisible()
    await page.waitForTimeout(500)
    expect(errors).toEqual([])
  })
}

test('filter URL global terbaca di halaman tema', async ({ page }) => {
  await page.goto('/status-gizi?tahun=2023&wilayah=3201')
  await expect(page.getByRole('combobox', { name: 'Tahun' })).toHaveValue('2023')
  await expect(page.getByRole('combobox', { name: 'Wilayah' })).toHaveValue('3201')
})

test('status gizi menampilkan batas survei dan patahan deret', async ({ page }) => {
  await page.goto('/status-gizi')
  await expect(page.getByText('Bukan prevalensi survei (SSGI/SKI)')).toBeVisible()
  await expect(page.getByText(/peristiwa patahan deret/i)).toBeVisible()
  await expect(page.getByText(/Garis putus-putus = patahan deret/i)).toBeVisible()
})

test('dashboard menampilkan banner survei dan Metodologi mencatat Karawang', async ({ page }) => {
  await page.goto('/')
  await expect(page.getByText('Bukan prevalensi survei (SSGI/SKI)')).toBeVisible()
  await page.goto('/metodologi')
  await expect(page.getByText(/Kab\. Karawang/i).first()).toBeVisible()
  await expect(page.getByText(/bukan estimasi prevalensi populasi/i)).toBeVisible()
  await page.goto('/layanan-pemantauan')
  await expect(page.getByText(/Bogor 6\.231.*patahan/i)).toBeVisible()
})

test('rute lama tetap tersedia', async ({ page }) => {
  await page.goto('/peta')
  await expect(page.getByRole('heading', { level: 1, name: /Sebaran stunting/i })).toBeVisible()
})

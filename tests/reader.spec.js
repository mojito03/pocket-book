const { test, expect } = require('@playwright/test')

// Run against a local server initialized with seed_notes.
const address = 'http://127.0.0.1:8000/'
test.use({ channel: 'chrome', viewport: { width: 1440, height: 960 } })

test('desktop reader and revisiting saved notes', async ({ page }) => {
  const errors = []
  page.on('pageerror', e => errors.push(e.message))
  await page.goto(address)
  await expect(page.locator('h1')).toHaveText('HashMap 的底层原理')
  await expect(page.locator('.markdown img')).toHaveJSProperty('complete', true)
  expect(await page.locator('.markdown img').evaluate(el => el.naturalWidth)).toBeGreaterThan(0)
  await page.screenshot({path:'test-results/desktop.png'})
  await page.locator('#save').click()
  await page.locator('#master').click()
  await page.keyboard.press('Control+k')
  await page.locator('#query').fill('三次握手')
  await page.locator('#results a').filter({hasText:'TCP 三次握手'}).click()
  await expect(page.locator('h1')).toHaveText('TCP 三次握手')
  await page.locator('#favorites').click()
  await page.locator('#results a').first().click()
  await expect(page.locator('#master')).toHaveAttribute('aria-pressed', 'true')
  await page.locator('.outline-panel a').nth(1).click()
  await expect(page.locator('.outline-panel a.active')).toHaveText('哈希与下标计算')
  await page.locator('#theme').click()
  await page.reload()
  await expect(page.locator('html')).toHaveAttribute('data-theme', 'dark')
  expect(errors).toEqual([])
})

test('mobile drawer and article widths', async ({ page }) => {
  await page.setViewportSize({width:390, height:844})
  await page.goto(address)
  await expect(page.locator('#sidebar')).toBeHidden()
  await page.screenshot({path:'test-results/mobile.png'})
  for (const width of [320,375,768,820,821,1024,1081,1280]) {
    await page.setViewportSize({width, height:800})
    expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(width)
  }
  await page.setViewportSize({width:375,height:800})
  await page.locator('.small-toc summary').click()
  await page.locator('.small-toc a').nth(1).click()
  await expect(page.locator('.markdown h2').nth(1)).toBeInViewport()
  await page.locator('#menu').click()
  await expect(page.locator('#sidebar')).toBeVisible()
  await page.locator('.tree summary').filter({hasText:'MySQL'}).click()
  await page.getByRole('link', {name:'事务隔离级别'}).click()
  await expect(page.locator('h1')).toHaveText('事务隔离级别')
  await expect(page.locator('#master')).toBeVisible()
})

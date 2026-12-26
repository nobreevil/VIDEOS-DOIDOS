import puppeteer from 'puppeteer-core'
import { servir } from './server.js'
import assert from 'node:assert/strict'
const browser = await puppeteer.launch({
  executablePath: process.env.CHROME || '/usr/bin/chromium',
  args: [
    '--enable-unsafe-swiftshader',
    ...(process.env.NO_SANDBOX ? ['--no-sandbox'] : []),
  ],
})
const srv = await servir()
try {
  const page = await browser.newPage()
  const erros = []
  page.on('pageerror', (e) => erros.push(e.message))
  page.on('console', (msg) => {
    if (msg.type() === 'error') erros.push(msg.text())
  })
  const url = 'http://127.0.0.1:' + srv.address().port + '/out/Jelly-Rush.html'
  await page.goto(url)
  await page.waitForFunction(
    () => document.querySelector('output').value !== '',
  )
  await page.click('#som')
  await page.click('footer button')
  assert.equal(
    await page.$eval('#som', (b) => b.getAttribute('aria-pressed')),
    'true',
  )
  await page.$eval('input', (b) => {
    b.value = '12.5'
    b.dispatchEvent(new Event('input'))
  })
  assert.equal(await page.$eval('output', (b) => b.value), '12.5 s')
  await page.click('footer button')
  await page.goto(url + '?render&w=1080')
  await page.waitForFunction(() => window.estudio !== undefined)
  const same = await page.evaluate(() => {
    const a = window.estudio.frame(1)
    window.estudio.frame(19)
    return (
      a === window.estudio.frame(1) &&
      document.querySelector('canvas').height === 1920
    )
  })
  assert.ok(same)
  assert.deepEqual(erros, [])
  console.log(
    'Player portátil, pausa, áudio, busca e repetição de quadro em 1080 × 1920 OK.',
  )
} finally {
  srv.close()
  await browser.close()
}

import { efeitos } from './som.js'
import { prova } from './corrida.js'
import { mkdir, writeFile } from 'node:fs/promises'
import { spawn } from 'node:child_process'
import { once } from 'node:events'
import puppeteer from 'puppeteer-core'
import { servir } from './server.js'
const [modo = 'preview', ...tempos] = process.argv.slice(2)
const [w, fps] =
  {
    abertura: [1080, 60],
    preview: [360, 60],
    hd: [720, 60],
    final: [1080, 60],
    frames: [540, 30],
  }[modo] || []
if (!w) throw Error('Escolha abertura, preview, hd, final ou frames')
await mkdir('out', { recursive: true })
const srv = await servir()
let browser, enc
try {
  browser = await puppeteer.launch({
    executablePath: process.env.CHROME || '/usr/bin/chromium',
    args: [
      '--enable-unsafe-swiftshader',
      '--disable-dev-shm-usage',
      ...(process.env.NO_SANDBOX ? ['--no-sandbox'] : []),
    ],
  })
  const page = await browser.newPage()
  let erro
  page.on('pageerror', (e) => {
    erro = e
    console.error(e)
  })
  page.on('console', (m) => {
    if (m.type() === 'error' && !m.text().includes('404')) {
      erro = Error(m.text())
      console.error(erro)
    }
  })
  await page.goto(
    'http://127.0.0.1:' +
      srv.address().port +
      '/?render&w=' +
      w +
      (modo === 'abertura' || process.env.ESCOLHA ? '&escolha' : ''),
  )
  await page.waitForFunction(() => !!window.estudio)
  const duracao = await page.evaluate(() => window.estudio.duracao)
  async function frame(t) {
    const b64 = await page.evaluate((t) => window.estudio.frame(t), t)
    if (erro) throw erro
    return Buffer.from(b64, 'base64')
  }
  if (modo === 'frames') {
    for (const t of tempos.length ? tempos : [0, 3, 6, 12, 18]) {
      if (!Number.isFinite(+t) || +t < 0 || +t > duracao)
        throw Error('Tempo inválido')
      await writeFile('out/' + Number(t) + '.jpg', await frame(+t))
    }
  } else {
    await writeFile(
      'out/' + modo + '.f32',
      modo === 'abertura' ? new Float32Array(48000 * duracao) : efeitos(prova),
    )
    enc = spawn(
      'ffmpeg',
      [
        '-v',
        'error',
        '-y',
        '-f',
        'image2pipe',
        '-framerate',
        String(fps),
        '-vcodec',
        'mjpeg',
        '-i',
        '-',
        '-f',
        'f32le',
        '-ar',
        '48000',
        '-ac',
        '1',
        '-i',
        'out/' + modo + '.f32',
        '-c:a',
        'aac',
        '-b:a',
        '160k',
        '-c:v',
        'libx264',
        '-crf',
        modo === 'preview' ? '18' : '16',
        '-pix_fmt',
        'yuv420p',
        '-movflags',
        '+faststart',
        'out/' + modo + '.mp4',
      ],
      { stdio: ['pipe', 'inherit', 'inherit'] },
    )
    const fim = once(enc, 'close').catch((e) => {
      erro = e
      return [1]
    })
    enc.stdin.on('error', (e) => {
      erro = e
    })
    for (let i = 0; i < duracao * fps; i++) {
      if (i % fps === 0) console.log(i / fps, '/', duracao)
      const bytes = await frame(i / fps)
      if (erro) throw erro
      await new Promise((resolve, reject) =>
        enc.stdin.write(bytes, (e) => (e ? reject(e) : resolve())),
      )
    }
    enc.stdin.end()
    if ((await fim)[0] !== 0) throw Error('FFmpeg falhou')
  }
} finally {
  enc?.kill()
  await browser?.close()
  srv.close()
}

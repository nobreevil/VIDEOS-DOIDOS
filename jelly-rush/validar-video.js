import { execFileSync, spawn } from 'node:child_process'
import { createInterface } from 'node:readline'
import { once } from 'node:events'
import assert from 'node:assert/strict'
import { prova } from './corrida.js'

const arquivo = process.argv[2] || 'out/final.mp4'
const streams = JSON.parse(
  execFileSync(
    'ffprobe',
    ['-v', 'error', '-show_streams', '-of', 'json', arquivo],
    { encoding: 'utf8' },
  ),
).streams
const video = streams.find((s) => s.codec_type === 'video')
const audio = streams.find((s) => s.codec_type === 'audio')
assert.equal(video.avg_frame_rate, '60/1')
assert.equal(video.r_frame_rate, '60/1')
assert.equal(video.width * 16, video.height * 9)
const duracao = Number(process.argv[3] || prova.duracao)
assert.equal(Number(video.nb_frames), duracao * 60)
assert.ok(Math.abs(+audio.duration - duracao) < 0.02)
const decodificador = spawn(
  'ffmpeg',
  [
    '-v',
    'error',
    '-xerror',
    '-i',
    arquivo,
    '-map',
    '0:v:0',
    '-f',
    'framemd5',
    '-',
  ],
  { stdio: ['ignore', 'pipe', 'inherit'] },
)
const fim = once(decodificador, 'close')
let anterior,
  lidos = 0,
  repetidos = 0
for await (const linha of createInterface({ input: decodificador.stdout })) {
  if (linha.startsWith('#')) continue
  const assinatura = linha.split(',').at(-1).trim()
  if (assinatura === anterior) repetidos++
  anterior = assinatura
  lidos++
}
assert.equal((await fim)[0], 0)
assert.equal(lidos, duracao * 60)
console.log({
  largura: video.width,
  altura: video.height,
  fps: video.avg_frame_rate,
  segundos: video.duration,
  lidos,
  repetidos,
})
assert.equal(repetidos, 0)

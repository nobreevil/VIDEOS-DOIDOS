import { abertura } from './escolha.js'
import { efeitos, taxa } from './som.js'
import { prova } from './corrida.js'

import { motor } from './motor.js'
document.fonts.load('60px Jelly').then(iniciar)
function iniciar() {
  const q = new URLSearchParams(location.search)
  const canvas = document.querySelector('canvas')
  const { quadro, duracao } = (q.has('escolha') ? abertura : motor)(
    canvas,
    Number(q.get('w')) || 540,
  )
  if (q.has('render')) {
    window.estudio = {
      duracao,
      frame(t) {
        quadro(t)
        return canvas.toDataURL('image/jpeg', 0.96).split(',')[1]
      },
    }
  } else {
    const btn = document.querySelector('footer button'),
      barra = document.querySelector('input'),
      visor = document.querySelector('output')
    let t = 0,
      agora = performance.now(),
      rodando = true
    barra.max = duracao
    const som = document.querySelector('#som')
    let ctx,
      buffer,
      fonte,
      ativo = false
    function sincronizar() {
      fonte?.stop()
      fonte = null
      if (!ativo || !rodando) return
      fonte = ctx.createBufferSource()
      fonte.buffer = buffer
      fonte.loop = true
      fonte.connect(ctx.destination)
      fonte.start(0, t % duracao)
    }
    som.onclick = () => {
      if (!ctx) {
        ctx = new AudioContext()
        const amostras = efeitos(prova)
        buffer = ctx.createBuffer(1, amostras.length, taxa)
        buffer.copyToChannel(amostras, 0)
      }
      ctx.resume()
      ativo = !ativo
      som.textContent = ativo ? 'Som on' : 'Som off'
      som.setAttribute('aria-pressed', String(ativo))
      sincronizar()
    }
    function mostrar() {
      quadro(t)
      barra.value = t
      visor.value = t.toFixed(1) + ' s'
    }
    btn.onclick = () => {
      rodando = !rodando
      sincronizar()
      btn.textContent = rodando ? 'Pausar' : 'Reproduzir'
    }
    barra.oninput = () => {
      t = +barra.value
      sincronizar()
      mostrar()
    }
    function loop(ms) {
      if (rodando) {
        t = (t + Math.max(0, ms - agora) / 1000) % duracao
        mostrar()
      }
      agora = ms
      requestAnimationFrame(loop)
    }
    requestAnimationFrame(loop)
  }
}

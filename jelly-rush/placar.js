import * as T from 'three'
import { elenco } from './corrida.js'

// Uma única textura para a tipografia. Não entra na perspectiva da câmera.
export function placar(p) {
  const overlay = new T.Scene(),
    cam = new T.OrthographicCamera(-1, 1, 1, -1, 0, 2)
  const c = document.createElement('canvas')
  c.width = 1080
  c.height = 480
  const ctx = c.getContext('2d')
  const tex = new T.CanvasTexture(c)
  tex.colorSpace = T.SRGBColorSpace
  const painel = new T.Mesh(
    new T.PlaneGeometry(2, 0.5),
    new T.MeshBasicMaterial({ transparent: true, map: tex, depthTest: false }),
  )
  painel.position.set(0, 0.75, -1)
  overlay.add(painel)
  let anterior
  function texto(str, y, size, cor) {
    ctx.font = '1000 ' + size + 'px "Arial Black", "DejaVu Sans", sans-serif'
    ctx.textAlign = 'center'
    ctx.lineJoin = 'round'
    ctx.strokeStyle = '#20154f'
    ctx.lineWidth = size * 0.18
    ctx.strokeText(str, 540, y + 10)
    ctx.strokeText(str, 540, y)
    ctx.fillStyle = cor
    ctx.fillText(str, 540, y)
  }
  return (render, t) => {
    const i = p.queda.indexOf(Infinity)
    const contagem = Math.ceil((p.inicio - t) * 2)
    const n = p.queda.filter((q) => q > t).length
    const titulo =
      t >= p.chegada
        ? elenco[i][0].toUpperCase() + ' WINS!'
        : t < p.inicio - 1.5
          ? 'PICK ONE!'
          : contagem > 0
            ? String(contagem)
            : t < p.inicio + 0.62
              ? 'GO!'
              : null
    const id = titulo || n
    if (id !== anterior) {
      ctx.clearRect(0, 0, 1080, 480)
      if (titulo) {
        texto('JELLY RUSH', 175, 54, '#95faff')
        texto(titulo, 344, Math.min(162, 1190 / titulo.length), '#fff46c')
      } else {
        ctx.fillStyle = '#14113acc'
        ctx.beginPath()
        ctx.roundRect(290, 128, 500, 98, 49)
        ctx.fill()
        elenco.forEach(([, cor], k) => {
          const x = 350 + 76 * k
          ctx.beginPath()
          ctx.arc(x, 177, 26, 0, Math.PI * 2)
          ctx.fillStyle = t < p.queda[k] ? cor : '#413765'
          ctx.fill()
          ctx.strokeStyle = t < p.queda[k] ? '#fff' : '#675d92'
          ctx.lineWidth = 5
          ctx.stroke()
        })
      }
      tex.needsUpdate = true
      anterior = id
    }
    render.autoClear = false
    render.render(overlay, cam)
    render.autoClear = true
  }
}

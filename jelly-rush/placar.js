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
    ctx.font = size + 'px Jelly, sans-serif'
    ctx.textAlign = 'center'
    ctx.lineJoin = 'round'
    ctx.save()
    ctx.translate(540, y)
    ctx.rotate(-0.045)
    ctx.shadowBlur = 23
    ctx.shadowOffsetY = 14
    ctx.shadowColor = '#20134766'
    ctx.strokeStyle = '#44186e'
    ctx.lineWidth = size * 0.16
    ctx.strokeText(str, 0, size * 0.045)
    ctx.shadowColor = 'transparent'
    ctx.strokeStyle = '#211952'
    ctx.strokeText(str, 0, 0)
    ctx.strokeStyle = '#fffaff'
    ctx.lineWidth = size * 0.078
    ctx.strokeText(str, 0, 0)
    const g = ctx.createLinearGradient(0, -size * 0.64, 0, 0)
    g.addColorStop(0, cor ? '#fff3a2' : '#dcfeff')
    g.addColorStop(0.55, cor ? '#ffcc28' : '#60f5ff')
    g.addColorStop(1, cor ? '#ff7926' : '#078aff')
    ctx.fillStyle = g
    ctx.fillText(str, 0, 0)
    ctx.restore()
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
        if (titulo.length > 3) texto('JELLY RUSH', 156, 62, false)
        texto(titulo, 299, Math.min(202, 1350 / titulo.length), true)
      } else {
        ctx.fillStyle = '#120e46aa'
        ctx.beginPath()
        ctx.roundRect(290, 125, 500, 98, 49)
        ctx.fill()
        elenco.forEach(([, cor], k) => {
          const x = 350 + 76 * k
          ctx.beginPath()
          ctx.arc(x, 174, 27, 0, Math.PI * 2)
          const shine = ctx.createRadialGradient(x - 10, 162, 0, x, 174, 32)
          shine.addColorStop(0, 'white')
          shine.addColorStop(0.36, cor)
          shine.addColorStop(0.82, cor)
          shine.addColorStop(1, '#16084a')
          ctx.fillStyle = t < p.queda[k] ? shine : '#413765'
          ctx.fill()
          ctx.strokeStyle = t < p.queda[k] ? '#fff' : '#675d92'
          ctx.lineWidth = 5
          ctx.stroke()
        })
      }
      tex.needsUpdate = true
      anterior = id
    }
    const fase = (p.inicio - t) * 2
    const escala = contagem > 0 && contagem <= 3 ? 0.87 + 0.19 * (fase % 1) : 1
    painel.scale.setScalar(escala)
    render.autoClear = false
    render.render(overlay, cam)
    render.autoClear = true
  }
}

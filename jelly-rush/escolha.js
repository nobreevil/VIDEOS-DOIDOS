import * as T from 'three'
import { estado, trans } from './corrida.js'
import { contato } from './fisica.js'
import { cameraPontes } from './camera.js'
import { motor } from './motor.js'

// Sete segundos de abertura. A sequência seguinte começa no segundo 3 do episódio.
export const duracaoEscolha = 7
export const numero = (t) => (t < 2 ? null : Math.ceil(duracaoEscolha - t))
function convite() {
  const cena = new T.Scene(),
    cam = new T.OrthographicCamera(-1, 1, 1, -1, 0, 2)
  const canvas = document.createElement('canvas')
  canvas.width = 1080
  canvas.height = 1920
  const c = canvas.getContext('2d')
  const tex = new T.CanvasTexture(canvas)
  tex.colorSpace = T.SRGBColorSpace
  tex.generateMipmaps = false
  tex.minFilter = T.LinearFilter
  const painel = new T.Mesh(
    new T.PlaneGeometry(2, 2),
    new T.MeshBasicMaterial({ map: tex, transparent: true, depthTest: false }),
  )
  painel.position.z = -1
  cena.add(painel)
  function titulo(str, y, size) {
    c.save()
    c.translate(540, y)
    c.rotate(-0.042)
    c.textAlign = 'center'
    c.font = size + 'px Jelly'
    c.lineJoin = 'round'
    c.strokeStyle = '#231750'
    c.lineWidth = size * 0.15
    c.strokeText(str, 0, 7)
    c.strokeText(str, 0, 0)
    c.strokeStyle = 'white'
    c.lineWidth = size * 0.065
    c.strokeText(str, 0, 0)
    const g = c.createLinearGradient(0, -size * 0.66, 0, 0)
    g.addColorStop(0, '#fffab2')
    g.addColorStop(0.52, '#ffd633')
    g.addColorStop(1, '#ff7626')
    c.fillStyle = g
    c.fillText(str, 0, 0)
    c.restore()
  }
  return (render, t) => {
    c.clearRect(0, 0, 1080, 1920)
    const n = numero(t)
    c.textAlign = 'center'
    c.font = '66px Jelly'
    c.strokeStyle = '#221653'
    c.lineWidth = 14
    c.lineJoin = 'round'
    c.strokeText('JELLY RUSH', 540, 163)
    c.fillStyle = '#9cfaff'
    c.fillText('JELLY RUSH', 540, 163)
    if (n === null) titulo('PICK ONE!', 355, 154)
    else {
      const fase = t % 1
      titulo(String(n), 384, 245 + 39 * Math.exp(-fase * 9))
      c.lineWidth = 17
      c.lineCap = 'round'
      for (let j = 0; j < 5; j++) {
        c.strokeStyle = j < n ? '#ffcc32' : '#42396280'
        c.beginPath()
        c.moveTo(341 + j * 84, 445)
        c.lineTo(401 + j * 84, 445)
        c.stroke()
      }
    }
    c.save()
    c.globalAlpha = 1 - trans(5.35, 5.75, t)
    c.fillStyle = '#21164eea'
    c.beginPath()
    c.roundRect(92, 1372, 844, 172, 60)
    c.fill()
    c.font = '66px Jelly'
    c.fillStyle = 'white'
    c.fillText('DOUBLE TAP YOUR PICK', 514, 1450)
    c.font = '49px Jelly'
    c.fillStyle = '#ffb6db'
    c.fillText('TO LIKE THE VIDEO', 540, 1514)
    c.translate(300, 1495)
    const pulso =
      1 +
      0.24 *
        (Math.exp(-13 * (t % 1)) + Math.exp(-13 * Math.abs((t % 1) - 0.21)))
    c.scale(pulso, pulso)
    c.fillStyle = '#ff477d'
    c.fill(new Path2D('M0 22 C-44 -9 -14 -32 0 -14 C14 -32 44 -9 0 22'))
    c.restore()
    tex.needsUpdate = true
    render.autoClear = false
    render.render(cena, cam)
    render.autoClear = true
  }
}
export function abertura(canvas, w) {
  let relogio = 0
  const cena = motor(canvas, w, {
    pose(i, t, p) {
      const a = estado(i, t, p)
      if (relogio < 4) {
        const fase = relogio * 1.125 + i * 0.135
        const s = contato(i, fase, 0.75, 0.118)
        Object.assign(a, {
          y: s.y,
          escala: s.escala,
          onda: s.onda,
          fase: (fase * 2 * Math.PI) / 0.75,
        })
      }
      return a
    },
    enquadrar(t, estados, p) {
      const cam = cameraPontes(t, estados, p)
      if (relogio < 4) cam.giro = 0.04 * Math.sin((relogio * Math.PI) / 2)
      return cam
    },
    hud: () => {
      const desenhar = convite()
      return (render) => desenhar(render, relogio)
    },
  })
  return {
    duracao: duracaoEscolha,
    quadro(t) {
      relogio = t
      cena.quadro(Math.max(0, t - 4))
    },
  }
}

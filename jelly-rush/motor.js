import { placar } from './placar.js'
import * as T from 'three'
import { elenco, prova, estado } from './corrida.js'
import { personagem } from './gel.js'
import { arena } from './arena.js'

import { lente } from './lente.js'
import { cameraPontes } from './camera.js'
export { cameraPontes }
export function motor(
  canvas,
  largura = 540,
  {
    projeto = prova,
    palco = arena,
    pose = estado,
    enquadrar = cameraPontes,
    hud = placar,
  } = {},
) {
  const cena = new T.Scene()
  const render = new T.WebGLRenderer({
    canvas,
    // O MSAA é aplicado ao alvo de profundidade em lente.js.
    antialias: false,
    preserveDrawingBuffer: true,
  })
  render.setSize(largura, (largura * 16) / 9, false)
  const cam = new T.PerspectiveCamera(39, 9 / 16, 0.1, 200)
  const foto = lente(render)
  const painel = hud(projeto)
  const atualizar = palco(cena, projeto)
  const atores = elenco.map((_, i) => personagem(cena, i))
  function quadro(t) {
    const estados = atores.map((_, i) => pose(i, t, projeto))
    atualizar(t, estados)
    const {
      x,
      y,
      z,
      largura,
      elevacao,
      giro,
      campo = 1,
    } = enquadrar(t, estados, projeto)
    const d = largura / (2 * cam.aspect * Math.tan((cam.fov * Math.PI) / 360))
    cam.position.set(
      x + d * Math.cos(elevacao) * Math.sin(giro),
      y + d * Math.sin(elevacao),
      z + d * Math.cos(elevacao) * Math.cos(giro),
    )
    cam.lookAt(x, y, z)
    atores.forEach((fn, i) => fn(t, estados[i], giro, elevacao))
    foto(cena, cam, d, campo)
    painel(render, t)
  }
  return { quadro, duracao: projeto.duracao }
}

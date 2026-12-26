import { placar } from './placar.js'
import * as T from 'three'
import { elenco, prova, estado, mix, trans } from './corrida.js'
import { personagem } from './gel.js'
import { arena } from './arena.js'

// A largura enquadrada no alvo é independente da resolução de saída.
export function cameraPontes(t, estados, p) {
  const abrir = trans(1.43, p.inicio - 0.43, t)
  const alvo = estados[p.queda.indexOf(Infinity)].lane
  const xs = estados.map((a) => mix(a.lane, alvo, trans(0.65, 1.55, a.queda)))
  const xmin = Math.min(...xs),
    xmax = Math.max(...xs)
  const foco = trans(p.chegada - 1, p.chegada + 0.55, t)
  const x = (xmin + xmax) / 2
  const z = mix(
    -1.62,
    Math.max(0, Math.min(t, p.chegada) - p.inicio) * p.velocidade,
    trans(1.98, p.inicio, t),
  )
  const largura = mix(mix(6.14, xmax - xmin + 3.95, abrir), 3.65, foco)
  return {
    x,
    z: z + 0.12,
    y: mix(0.72, 1.07, foco),
    largura,
    elevacao: mix(
      mix(0.66, 0.87, abrir) + 0.08 * Math.sin(t * 1.7) * abrir,
      0.27,
      foco,
    ),
    giro: abrir * 0.135 * Math.sin(t * 1.22),
  }
}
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
    antialias: true,
    preserveDrawingBuffer: true,
  })
  render.setSize(largura, (largura * 16) / 9, false)
  const cam = new T.PerspectiveCamera(39, 9 / 16, 0.1, 200)
  const painel = hud(projeto)
  const atualizar = palco(cena, projeto)
  const atores = elenco.map((_, i) => personagem(cena, i))
  function quadro(t) {
    const estados = atores.map((_, i) => pose(i, t, projeto))
    atualizar(t, estados)
    const { x, y, z, largura, elevacao, giro } = enquadrar(t, estados, projeto)
    const d = largura / (2 * cam.aspect * Math.tan((cam.fov * Math.PI) / 360))
    cam.position.set(
      x + d * Math.cos(elevacao) * Math.sin(giro),
      y + d * Math.sin(elevacao),
      z + d * Math.cos(elevacao) * Math.cos(giro),
    )
    cam.lookAt(x, y, z)
    atores.forEach((fn, i) => fn(t, estados[i], giro, elevacao))
    render.render(cena, cam)
    painel(render, t)
  }
  return { quadro, duracao: projeto.duracao }
}

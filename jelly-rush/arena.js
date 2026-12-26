import * as T from 'three'
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js'
import { elenco, trans, prova } from './corrida.js'
import { mesh, gel } from './gel.js'

function piscina(cena) {
  const tempo = { value: 0 }
  const agua = new T.ShaderMaterial({
    uniforms: { tempo },
    vertexShader: `varying vec2 q;
 void main(){q=position.xy;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
    fragmentShader: `
 varying vec2 q;
 uniform float tempo;
 void main(){
 vec2 p=q*2.;
 float t=tempo*.8;
 p+=.38*sin(p.yx*1.8+t)+.14*cos(p.yx*4.-t);
 float a=sin(p.x+t)+sin(p.y)+sin(p.x*.9+p.y*1.4-t);
 float c=1./(1.+30.*a*a);
 vec3 col=mix(vec3(.015,.51,.76),vec3(.12,.96,.93),.5+.35*sin(q.y+q.x*.47+t));
 gl_FragColor=vec4(col+vec3(.34,.23,.17)*c,1.);
 }`,
  })
  mesh(cena, new T.PlaneGeometry(260, 260), agua, 0, -2.35).rotation.x =
    -Math.PI / 2
  return tempo
}
function sombra() {
  const c = document.createElement('canvas')
  c.width = c.height = 128
  const ctx = c.getContext('2d'),
    g = ctx.createRadialGradient(64, 64, 0, 64, 64, 64)
  g.addColorStop(0, '#201744bb')
  g.addColorStop(0.6, '#2e17535a')
  g.addColorStop(1, '#431a6600')
  ctx.fillStyle = g
  ctx.fillRect(0, 0, 128, 128)
  return new T.CanvasTexture(c)
}
const esmalte = (color) =>
  new T.MeshPhongMaterial({ color, specular: 0xffffff, shininess: 38 })
export function arena(cena, p = prova) {
  const tempo = piscina(cena)
  cena.background = new T.Color('#85e5ff')
  cena.fog = new T.FogExp2(0xb2eeff, 0.021)
  cena.add(new T.HemisphereLight(0xfffaff, 0x89bcff, 1.8))
  const sol = new T.DirectionalLight(0xffeadc, 1.65)
  sol.position.set(-4, 7, 3)
  cena.add(sol)
  const branco = esmalte(0xe5dff0),
    ouro = esmalte(0xffaf13)
  const fim = (p.chegada - p.inicio) * p.velocidade
  const arco = new T.TorusGeometry(3, 0.38, 12, 40, Math.PI)
  for (let z = -12; z < fim + 14; z += 6) {
    for (let s of [-1, 1]) {
      const x = s * 9
      mesh(cena, arco, branco, x, -1, z).rotation.y = Math.PI / 2
      mesh(
        cena,
        new T.CylinderGeometry(0.38, 0.47, 2, 16),
        branco,
        x,
        -2,
        z + 3,
      )
      mesh(cena, new T.SphereGeometry(0.53, 16, 12), ouro, x, -0.84, z + 3)
    }
  }
  for (let x = -12; x <= 12; x += 6) mesh(cena, arco, branco, x, -0.2, -8)
  const tex = sombra()
  for (let i = 0; i < 6; i++) {
    const sh = mesh(
      cena,
      new T.PlaneGeometry(2.18, 2.18),
      new T.MeshBasicMaterial({
        map: tex,
        transparent: true,
        depthWrite: false,
      }),
      0,
      -2.31,
      0,
    )
    sh.rotation.x = -Math.PI / 2
    sh.name = 'sombra' + i
  }
  const pista = new RoundedBoxGeometry(1.29, 0.23, 2.96, 2, 0.1)
  const ponte = new T.BoxGeometry(1.14, 0.04, 2.62)
  const base = new T.CylinderGeometry(0.81, 0.72, 0.43, 48)
  const aro = new T.TorusGeometry(0.68, 0.035, 8, 48)
  const gota = new T.SphereGeometry(0.095, 10, 8)
  const splash = new T.MeshBasicMaterial({ color: 0xecffff })
  const raias = elenco.map(([, cor], i) => {
    const mat = gel(cor),
      piso = esmalte(cor)
    const pad = mesh(cena, base, branco)
    mesh(pad, aro, mat, 0, 0.22).rotation.x = Math.PI / 2
    const sombraChao = mesh(
      cena,
      new T.PlaneGeometry(1.57, 1.02),
      new T.MeshBasicMaterial({
        map: tex,
        transparent: true,
        depthWrite: false,
      }),
    )
    sombraChao.rotation.x = -Math.PI / 2
    const fundo = mesh(
      cena,
      new T.PlaneGeometry(1.7, fim),
      new T.MeshBasicMaterial({
        color: 0x0063ac,
        transparent: true,
        opacity: 0.26,
      }),
      (i - 2.5) * 1.68,
      -2.32,
      fim / 2,
    )
    fundo.rotation.x = -Math.PI / 2
    const partes = Array.from({ length: Math.ceil(fim / 3) }, (_, j) => {
      const bloco = mesh(cena, pista, mat, (i - 2.5) * 1.68, 0, 2.21 + j * 3)
      mesh(bloco, ponte, piso, 0, 0.104)
      if (j === Math.ceil(fim / 3) - 1) {
        bloco.scale.z = 0.54
        bloco.position.z -= 0.69
      }
      return bloco
    })
    const gotas = Array.from({ length: 19 }, () => mesh(cena, gota, splash))
    return (t, a) => {
      fundo.visible = t > 2.18 && a.queda < 0.4
      pad.position.set(a.x, -0.215, t < p.inicio ? a.z : 0)
      cena
        .getObjectByName('sombra' + i)
        .position.set(a.x, -2.31, pad.position.z)
      sombraChao.position.set(a.x, 0.025, a.z)
      sombraChao.visible = a.queda < 0.03
      sombraChao.material.opacity = 1 - 0.67 * Math.max(0, a.y)
      for (const [j, b] of partes.entries()) {
        const atraso = Math.abs(
          (p.queda[i] - p.inicio) * p.velocidade - b.position.z,
        )
        const dt = Math.max(0, a.queda + 0.09 - atraso * 0.026)
        b.visible = t > 1.8 && dt < 0.85
        b.position.y = -0.117 - 3 * (1 - trans(1.8, 2.9, t)) - dt * dt * 15
        b.rotation.z = dt * (j % 2 ? 4 : -4)
        b.rotation.x = dt * 2
      }
      const u = a.queda - 0.57
      gotas.forEach((g, k) => {
        g.visible = u >= 0 && u < 1.25
        if (!g.visible) return
        const r = u * (1.1 + (k % 4) * 0.64)
        g.position.set(
          a.x + r * Math.sin(k * 4),
          -2.3 + u * (5 + (k % 6) * 1.45 - 10 * u),
          a.z - u * 1.65 + r * Math.cos(k * 4),
        )
        g.scale.set(0.92, 1.7 + Math.sin(k), 0.92)
      })
    }
  })
  mesh(
    cena,
    new RoundedBoxGeometry(11, 0.55, 3.5, 3, 0.21),
    branco,
    0,
    -0.28,
    fim + 0.97,
  )
  for (let j = 0; j < 26; j++)
    mesh(
      cena,
      new T.BoxGeometry(0.4, 0.012, 0.4),
      j % 2 ? branco : esmalte(0x231749),
      0.4 * (j - 12.5),
      0.005,
      fim - 0.51,
    )
  const confete = new T.BoxGeometry(0.065, 0.13, 0.01)
  const cores = elenco.map(([, color]) => new T.MeshBasicMaterial({ color }))
  const festa = Array.from({ length: 110 }, (_, k) =>
    mesh(cena, confete, cores[k % 6]),
  )
  return (t, estados) => {
    tempo.value = t
    raias.forEach((fn, i) => fn(t, estados[i]))
    const alvo = estados.find((a) => a.vitoria)
    festa.forEach((m, k) => {
      m.visible = !!alvo
      if (!alvo) return
      const dt = t - p.chegada
      m.position.set(
        alvo.x + Math.sin(k * 133) * 2.8,
        5 - ((dt * (1.9 + (k % 4) * 0.35) + k * 0.472) % 6),
        fim + 2 * Math.cos(k * 15),
      )
      m.rotation.set(k + dt * 6, k + dt * 3, k)
    })
  }
}

import { montar } from './obstaculos.js'
import { premio } from './coroa.js'
import { impacto } from './impacto.js'
import * as T from 'three'
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js'
import { elenco, trans, prova, eventos } from './corrida.js'
import { mesh, gel } from './gel.js'

import { piscina, cristal, palacio } from './cristal.js'
function sombra() {
  const c = document.createElement('canvas')
  c.width = c.height = 128
  const ctx = c.getContext('2d'),
    g = ctx.createRadialGradient(64, 64, 0, 64, 64, 64)
  g.addColorStop(0, '#22104bfd')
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
  const coroar = premio(cena, p)
  const desafios = montar(cena, p)
  cena.background = new T.Color('#85e5ff')
  cena.fog = new T.FogExp2(0xabbaed, 0.032)
  cena.add(new T.HemisphereLight(0xfffaff, 0xdfacfa, 1.69))
  const sol = new T.DirectionalLight(0xffedc2, 1.96)
  sol.position.set(-4, 7, -3)
  cena.add(sol)
  const branco = esmalte(0xe5dff0),
    ouro = esmalte(0xffaf13)
  const fim = (p.chegada - p.inicio) * p.velocidade
  palacio(cena, fim, branco, ouro)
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

  const base = new T.CylinderGeometry(0.81, 0.72, 0.43, 48)
  const aro = new T.TorusGeometry(0.68, 0.035, 8, 48)
  const gota = new T.SphereGeometry(0.076, 12, 8)
  const splash = gel('#87edff')
  const raias = elenco.map(([, cor], i) => {
    const mat = gel(cor),
      piso = cristal(cor, tempo)
    const pad = mesh(cena, base, branco)
    mesh(pad, aro, mat, 0, 0.22).rotation.x = Math.PI / 2
    mesh(
      pad,
      new T.TorusGeometry(0.77, 0.032, 10, 64),
      mat,
      0,
      0.01,
    ).rotation.x = Math.PI / 2
    mesh(
      pad,
      new T.TorusGeometry(0.78, 0.022, 10, 64),
      ouro,
      0,
      -0.06,
    ).rotation.x = Math.PI / 2
    const sombraChao = mesh(
      cena,
      new T.PlaneGeometry(1.39, 1.32),
      new T.MeshBasicMaterial({
        map: tex,
        transparent: true,
        depthWrite: false,
      }),
    )
    sombraChao.rotation.x = -Math.PI / 2
    // Sombra elíptica projetada na direção oposta à luz principal.
    const projetada = mesh(
      cena,
      new T.PlaneGeometry(2.6, 3.2),
      new T.ShaderMaterial({
        transparent: true,
        depthWrite: false,
        uniforms: {
          altura: { value: 0 },
          centro: { value: 0 },
          raio: { value: 1 },
          base: { value: 0 },
        },
        vertexShader: `varying vec2 local; varying vec3 world;
      void main(){local=position.xy;vec4 w=modelMatrix*vec4(position,1.);world=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`,
        fragmentShader: `varying vec2 local; varying vec3 world;
      uniform float altura,centro,raio,base;
      void main(){
       float h=max(0.,altura);
       vec2 q=local+vec2(-.32,.48)*(.81+h);
       float dist=length(q*vec2(1.,.78));
       float a=(1.-smoothstep(.28*raio,.73*raio+.15*h,dist))*.65/(1.+h);
       if(base>.5 && length(local)>.79)discard;
       if(base<.5 && base>-.5 && abs(world.x-centro)>.635)discard;
       gl_FragColor=vec4(.009,.004,.052,a);
      }`,
      }),
    )
    projetada.rotation.x = -Math.PI / 2
    const contatos = [-1, 1].map(() => {
      const m = mesh(
        cena,
        new T.PlaneGeometry(0.57, 0.64),
        new T.MeshBasicMaterial({
          map: tex,
          transparent: true,
          depthWrite: false,
        }),
      )
      m.rotation.x = -Math.PI / 2
      return m
    })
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
      const bloco = mesh(cena, pista, piso, (i - 2.5) * 1.68, 0, 2.21 + j * 3)

      if (j === Math.ceil(fim / 3) - 1) {
        bloco.scale.z = 0.54
        bloco.position.z -= 0.69
      }
      return bloco
    })
    const ondas = impacto(cena)
    const gotas = Array.from({ length: 37 }, () => mesh(cena, gota, splash))
    return (t, a) => {
      piso.uniforms.pos.value.set(a.x, a.y, a.z)
      fundo.visible = t > 1.8 && a.queda < 0.5
      fundo.material.opacity =
        0.41 * trans(1.8, 2.7, t) * (1 - trans(0.11, 0.5, a.queda))
      pad.position.set(a.x, -0.215, t < p.inicio ? a.z : 0)
      cena
        .getObjectByName('sombra' + i)
        .position.set(a.x, -2.31, pad.position.z)
      const altura = (t < p.inicio ? 0.009 : 0.016) + a.flexao
      sombraChao.position.set(a.x, altura, a.z)
      projetada.position.copy(sombraChao.position)
      projetada.visible = a.queda < 0.03
      const uS = projetada.material.uniforms
      uS.altura.value = a.y
      uS.centro.value = a.lane
      uS.raio.value = 1 / Math.sqrt(a.escala)
      uS.base.value = t < p.inicio ? 1 : a.z > fim - 0.7 ? -1 : 0
      contatos.forEach((m, k) => {
        const lado = k * 2 - 1
        m.position.set(
          a.x + 0.22 * lado,
          altura + 0.002,
          a.z + 0.12 + a.recuo + lado * 0.19 * Math.sin(a.fase * 0.5 + i),
        )
        m.visible = a.queda < 0.04
        m.material.opacity = 0.86 * Math.exp(-6 * Math.max(0, a.y))
      })
      sombraChao.visible = a.queda < 0.03
      sombraChao.material.opacity = 1 - 0.46 * Math.max(0, a.y)
      for (const [j, b] of partes.entries()) {
        const atraso = Math.abs(
          (p.queda[i] - p.inicio) * p.velocidade - b.position.z,
        )
        const dt = Math.max(0, a.queda + 0.012 - atraso * 0.026)
        b.visible = t > 1.8 && dt < 0.85
        b.position.y =
          -0.117 -
          3 * (1 - trans(1.8, 2.9, t)) -
          dt * dt * 15 +
          a.flexao * (1 - trans(1.12, 1.95, Math.abs(a.z - b.position.z)))
        const lado = j % 2 ? 1 : -1
        b.rotation.z = dt * [4 * lado, 0, 1.5, 2 * lado, 8, 0][i]
        b.rotation.x = dt * [2, 5 * lado, 0, 2, 0, 5][i]
        b.rotation.y = dt * [0, 0, 6 * lado, 1, 0, 3][i]
        b.position.x = a.lane + dt * dt * [0, 0, 4 * lado, 0, 0, 6][i]
        if (i === 2) b.scale.x = 1 - Math.min(1, dt * 3)
        if (i === 5) b.position.y += dt * 1.6
      }
      const u = a.impacto
      ondas(u, a.x, a.pontoAgua)
      gotas.forEach((g, k) => {
        g.visible = u >= 0 && u < 1.25
        if (!g.visible) return
        const r = u * (1.1 + (k % 4) * 0.64)
        g.position.set(
          a.x + r * Math.sin(k * 4),
          -2.3 + u * (a.velocidadeAgua * (0.43 + (k % 6) * 0.135) - 10 * u),
          a.pontoAgua + r * Math.cos(k * 4),
        )
        g.scale.set(0.6 + 0.5 * Math.sin(k), 1.35 + Math.sin(k), 0.74)
        g.rotation.z = 0.5 * Math.cos(k * 2)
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
  const faiscas = Array.from({ length: 10 }, (_, k) =>
    mesh(
      cena,
      new T.OctahedronGeometry(1),
      new T.MeshBasicMaterial({ color: k % 2 ? 0xffef79 : 0xffffff }),
    ),
  )
  return (t, estados) => {
    const ev = eventos(p).find((e) => t >= e.t && t < e.t + 0.34)
    faiscas.forEach((m, k) => {
      m.visible = !!ev
      if (!ev) return
      const [a, b] = ev.ids.map((i) => estados[i])
      const u = (t - ev.t) / 0.34
      const ang = ((k % 5) - 2) * 0.43 + (k >= 5 ? Math.PI : 0)
      const r = 0.17 + 1.25 * (1 - (1 - u) ** 2)
      m.position.set(
        (a.lane + b.lane) / 2 + Math.sin(ang) * r,
        1.16 + r * Math.cos(ang),
        (a.z + b.z) / 2 + 0.54,
      )
      m.rotation.z = -ang
      m.scale.set(0.044, 0.215, 0.038).multiplyScalar((1 - u) ** 1.5)
    })
    tempo.value = t
    coroar(t, estados)
    desafios(t)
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

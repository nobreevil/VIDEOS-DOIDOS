import * as T from 'three'
import { mesh, gel } from './gel.js'
import { trans, elenco } from './corrida.js'

export function premio(cena, p) {
  const grupo = new T.Group()
  cena.add(grupo)
  const ouro = gel('#ff9900'),
    joia = gel('#ff3274')
  ouro.side = T.DoubleSide
  // Cada uma das cinco pontas nasce na mesma fita de ouro.
  const fita = new T.PlaneGeometry(1, 1, 80, 4)
  const pts = fita.attributes.position
  for (let k = 0; k < pts.count; k++) {
    const a = (pts.getX(k) + 0.5) * 2 * Math.PI
    const h = pts.getY(k) + 0.5
    const r = 0.246 + 0.057 * h
    pts.setXYZ(
      k,
      Math.sin(a) * r,
      h * (0.14 + 0.17 * ((1 + Math.cos(a * 5)) * 0.5) ** 3),
      Math.cos(a) * r,
    )
  }
  fita.computeVertexNormals()
  mesh(grupo, fita, ouro)
  mesh(grupo, new T.TorusGeometry(0.25, 0.032, 12, 48), ouro).rotation.x =
    Math.PI / 2
  for (let i = 0; i < 5; i++) {
    const a = (i * 2 * Math.PI) / 5
    mesh(
      grupo,
      new T.SphereGeometry(0.038, 14, 10),
      ouro,
      0.303 * Math.sin(a),
      0.31,
      0.303 * Math.cos(a),
    )
    mesh(
      grupo,
      new T.OctahedronGeometry(0.063),
      joia,
      0.274 * Math.sin(a),
      0.101,
      0.274 * Math.cos(a),
    ).scale.y = 1.24
  }
  const idx = p.queda.indexOf(Infinity)
  return (t, estados) => {
    const a = estados[idx]
    const dt = t - p.chegada
    grupo.visible = dt > 0.31
    if (!grupo.visible) return
    const k = trans(0.31, 0.93, dt)
    const y =
      (elenco[idx][3] * 2 + [0.03, 0, 0.37, 0.13, 0.19, 0.52][idx]) * a.escala +
      0.34
    grupo.position.set(
      a.x,
      a.y + y + (1 - k) * 0.85 + 0.038 * Math.sin(9 * dt),
      a.z,
    )
    grupo.scale.setScalar(trans(0.31, 0.64, dt) * (1 + 0.12 * Math.sin(dt * 8)))
    grupo.rotation.set(
      0.13,
      Math.PI * 2 * k + 0.23 * Math.sin(dt * 5),
      -0.16 + 0.08 * Math.sin(dt * 9),
    )
  }
}

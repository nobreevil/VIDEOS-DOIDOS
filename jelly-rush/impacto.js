import * as T from 'three'
import { mesh, gel } from './gel.js'

// Lâmina ondulada da coroa e anéis que se expandem depois do mergulho.
export function impacto(cena) {
  const regua = new T.PlaneGeometry(1, 1, 72, 6)
  const pos = regua.attributes.position
  for (let k = 0; k < pos.count; k++) {
    const a = (pos.getX(k) + 0.5) * Math.PI * 2
    const v = pos.getY(k) + 0.5
    const r = 0.74 + v * v * (0.22 + 0.05 * Math.sin(7 * a))
    const y =
      v *
      (0.39 +
        0.48 * (0.5 + 0.5 * Math.sin(a * 11)) ** 3 +
        0.14 * Math.cos(a * 5))
    pos.setXYZ(k, r * Math.cos(a), y, r * Math.sin(a))
  }
  regua.computeVertexNormals()
  const material = gel('#74eafe')
  material.side = T.DoubleSide
  const coroa = mesh(cena, regua, material)
  const ondas = [0, 1].map(() => {
    const anel = mesh(
      cena,
      new T.TorusGeometry(1, 0.036, 8, 68),
      new T.MeshBasicMaterial({
        color: 0xc9ffff,
        transparent: true,
        depthWrite: false,
      }),
    )
    anel.rotation.x = Math.PI / 2
    return anel
  })
  return (u, x, z) => {
    coroa.visible = u > 0 && u < 0.51
    if (coroa.visible) {
      const r = 0.25 + u * 2.7
      coroa.position.set(x, -2.39, z)
      coroa.scale.set(r, 1.24 * Math.sin((Math.PI * u) / 0.51), r)
    }
    ondas.forEach((m, k) => {
      const v = u - 0.085 * k
      m.visible = v > 0 && v < 0.87
      if (!m.visible) return
      m.position.set(x, -2.32, z)
      m.scale.setScalar(0.27 + v * 3)
      m.material.opacity = 0.94 * (1 - v / 0.87) ** 2
    })
  }
}

import * as T from 'three'
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js'
import { mesh, gel } from './gel.js'
import { estado, trans } from './corrida.js'
import { desafios } from './episodio.js'

export function montar(cena, p) {
  const amarelo = gel('#ffb400'),
    vermelho = gel('#fc274c'),
    azul = gel('#314798')
  const neve = new T.MeshPhongMaterial({ color: 0xffffff })
  const bloco = (pai, x, y, z, w, h, d, mat) =>
    mesh(pai, new RoundedBoxGeometry(w, h, d, 3, 0.068), mat, x, y, z)
  const bola = (pai, x, y, z, r, mat) =>
    mesh(pai, new T.SphereGeometry(r, 28, 16), mat, x, y, z)
  const objetos = desafios.map(([tempo, i, tipo]) => {
    const raiz = new T.Group()
    cena.add(raiz)
    const a = estado(i, tempo, p)
    raiz.position.set(a.lane, 0, a.z)
    let atualizar
    if (tipo === 'soco') {
      const lado = i === 0 ? -1 : 1
      bloco(raiz, lado * 1.67, 0.6, 0, 0.51, 1.84, 0.88, azul)
      for (const y of [0.14, 0.48, 0.82, 1.16])
        bloco(
          raiz,
          lado * 1.67,
          y,
          0.46,
          0.42,
          0.14,
          0.06,
          amarelo,
        ).rotation.z = -lado * 0.38
      const luva = new T.Group()
      raiz.add(luva)
      bola(luva, 0, 0, 0, 0.48, vermelho)
      bola(luva, -lado * 0.11, -0.19, 0.32, 0.22, vermelho)
      bloco(luva, lado * 0.45, 0, 0, 0.26, 0.72, 0.71, neve)
      bloco(luva, lado * 0.6, 0, 0, 0.16, 0.66, 0.65, vermelho)
      const pistao = bloco(raiz, 0, 0.8, 0, 1, 0.31, 0.31, azul)
      atualizar = (u) => {
        const golpe = trans(-0.19, 0.025, u) * (1 - trans(0.1, 0.44, u))
        luva.position.set(lado * (1.16 - 0.68 * golpe), 0.82, 0)
        pistao.position.x = lado * (1.45 - 0.31 * golpe)
        pistao.scale.x = 0.3 + 0.68 * golpe
      }
    } else if (tipo === 'banana') {
      for (let k = 0; k < 3; k++) {
        const casca = bloco(raiz, 0, 0.105, 0, 0.24, 0.13, 0.66, amarelo)
        const ang = (k * 2 * Math.PI) / 3
        casca.rotation.y = ang
        casca.position.set(0.29 * Math.sin(ang), 0.1, 0.29 * Math.cos(ang))
      }
      bloco(raiz, 0, 0.23, 0, 0.152, 0.48, 0.15, amarelo).rotation.z = 0.24
      bola(raiz, -0.06, 0.47, 0, 0.084, azul)
      atualizar = (u) => {
        const v = Math.max(0, u)
        raiz.position.y = 4 * v - 9 * v * v
        raiz.position.x = a.lane + v * 2.1
        raiz.rotation.z = v * 11
      }
    } else if (tipo === 'muro') {
      raiz.position.z += 0.48
      const cubos = []
      for (let j = 0; j < 4; j++)
        for (let k = -1; k <= 1; k++) {
          const x = k * 0.49,
            y = 0.207 + j * 0.422
          cubos.push({
            obj: bloco(
              raiz,
              x,
              y,
              0,
              0.48,
              0.41,
              0.33,
              (j + k) % 2 ? azul : gel('#43e4ff'),
            ),
            x,
            y,
            k,
            j,
          })
        }
      atualizar = (u) => {
        const v = Math.max(0, u)
        for (const { obj, x, y, k, j } of cubos) {
          obj.position.set(
            x + v * (k === 0 ? (j % 2 ? 1 : -1) * 2 : k * 3.4),
            y + v * (1 + j - 10 * v),
            v * (1 + j),
          )
          obj.rotation.set(v * (4 + j), v * k * 6, v * (k + j))
        }
      }
    } else if (tipo === 'barra') {
      for (const s of [-1, 1])
        bloco(raiz, s * 0.65, 0.37, 0, 0.12, 0.74, 0.22, azul)
      for (let j = -3; j <= 3; j++)
        bloco(
          raiz,
          j * 0.19,
          0.59,
          0,
          0.196,
          0.21,
          0.22,
          j % 2 ? vermelho : neve,
        )
    } else if (tipo === 'prensa') {
      for (const s of [-1, 1])
        bloco(raiz, s * 0.82, 1.18, 0, 0.16, 2.88, 0.22, azul)
      const martelo = new T.Group()
      raiz.add(martelo)
      bloco(martelo, 0, 0.22, 0, 1.52, 0.55, 0.69, amarelo)
      for (let j = -2; j <= 2; j++)
        bloco(
          martelo,
          j * 0.298,
          0.22,
          0.351,
          0.135,
          0.46,
          0.03,
          azul,
        ).rotation.z = -0.42
      bloco(martelo, 0, 1.2, 0, 0.37, 1.5, 0.37, azul)
      atualizar = (u) =>
        (martelo.position.y =
          2.44 - 0.43 * Math.sin(8 * u) - 1.97 * trans(-0.21, 0.09, u))
    } else if (tipo === 'pendulo') {
      const haste = new T.Group()
      raiz.add(haste)
      haste.position.y = 3.54
      bloco(haste, 0, -1.25, 0, 0.105, 2.5, 0.105, azul)
      bola(haste, 0, -2.59, 0, 0.54, vermelho)
      for (let j = -1; j <= 1; j++)
        mesh(
          haste,
          new T.TorusGeometry(0.54 - 0.04 * Math.abs(j), 0.036, 8, 44),
          amarelo,
          0,
          -2.59 + j * 0.18,
          0,
        ).rotation.x = Math.PI / 2
      atualizar = (u) => (haste.rotation.z = -0.84 * Math.sin(4.7 * u))
    } else {
      for (const [r, mat] of [
        [1.32, amarelo],
        [1.45, neve],
      ])
        mesh(raiz, new T.TorusGeometry(r, 0.079, 12, 64), mat, 0, 2.23, 0)
      for (let k = 0; k < 12; k++)
        bola(
          raiz,
          1.45 * Math.sin((k * Math.PI) / 6),
          2.23 + 1.45 * Math.cos((k * Math.PI) / 6),
          0,
          0.126,
          amarelo,
        )
      bloco(raiz, 0, 0.47, 0, 0.42, 0.94, 0.41, vermelho)
      atualizar = (u) => raiz.scale.multiplyScalar(1 + 0.19 * trans(0, 0.3, u))
    }
    return (t) => {
      const u = t - tempo
      raiz.visible = u >= -1.45 && u < 0.91
      if (!raiz.visible) return
      raiz.scale.setScalar(trans(-1.45, -1.12, u) * (1 - trans(0.67, 0.91, u)))
      atualizar?.(u)
    }
  })
  return (t) => objetos.forEach((f) => f(t))
}

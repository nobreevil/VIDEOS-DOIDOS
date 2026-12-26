import { mix, trans, eventos } from './corrida.js'

// Planos gerais para orientar a torcida e travellings junto às eliminações.
export function cameraPontes(t, estados, p) {
  const rank = estados.slice().sort((a, b) => b.queda - a.queda)
  const winner = rank.at(-1)
  const media =
    Math.min(Math.max(t - p.inicio, 0), p.chegada - p.inicio) * p.velocidade
  function geral() {
    const abrir = trans(1.41, 2.72, t)
    const xs = estados.map((a) =>
      mix(a.lane, winner.lane, trans(0.5, 1.3, a.queda)),
    )
    const ini = Math.min(...xs),
      fim = Math.max(...xs)
    return {
      x: (ini + fim) / 2,
      z: mix(-1.66, media, trans(1.98, p.inicio, t)),
      y: 0.75,
      largura: mix(5.81 - 0.27 * trans(0, 1.46, t), fim - ini + 2.76, abrir),
      elevacao: mix(0.58, 0.8, abrir) + 0.043 * Math.sin(t * 2),
      giro: 0.07 * Math.sin(t * 1.98),
      campo: 2.45,
    }
  }
  if (t < 3.54) return geral()
  const ev = eventos(p).find(
    (e) =>
      t >= e.alvo - 0.76 &&
      t < e.alvo + 0.61 &&
      e.ids.every((i) => estados[i].queda < -0.47),
  )
  if (ev) {
    const [a, b] = ev.ids.map((i) => estados[i])
    const u = t - ev.t
    const pulso =
      Math.max(0, Math.sin(32 * u)) *
      Math.exp(-12 * Math.max(0, u)) *
      (u > 0 ? 1 : 0)
    return {
      x: (a.x + b.x) / 2,
      z: (a.z + b.z) / 2,
      y: 1.05 + 0.065 * pulso,
      largura: 4.25 - 0.94 * Math.exp(-u * u * 12) + 0.22 * pulso,
      giro: 0.17 * Math.sin(3 * u),
      elevacao: 0.19 + 0.12 * Math.sin(u * 3 + ev.ids[0]),
      campo: 1.12,
    }
  }
  for (const [ini, ate, i, altura, largura, az] of [
    [4.91, 5.54, 0, 0.42, 3.64, 0.52],
    [8.41, 9.54, 2, 0.55, 3.7, -0.27],
    [11.91, 13.54, 5, 0.34, 3.56, -0.78],
    [14.9, 17.54, 1, 0.36, 3.93, 0.52],
    [18.9, 19.04, 4, 0.25, 4.18, 0.26],
    [20.41, 21.54, 4, 0.39, 4.18, -0.36],
    [22.89, 24, 3, 0.31, 3.75, -0.68],
  ]) {
    if (t >= ini && t < ate && estados[i].queda < -0.45) {
      const a = estados[i]
      return {
        x: a.x,
        z: a.z + 0.24,
        y: i === 3 ? 1.35 : 1.04,
        largura,
        elevacao: altura,
        giro: az + 0.12 * Math.sin(4 * t),
        campo: 1.55,
      }
    }
  }
  const fim = t - p.chegada
  if (fim >= -1.11) {
    const f = trans(-1.08, 0.53, fim)
    return {
      x: winner.x,
      z: media,
      y: mix(0.8, 1.36, f),
      largura: mix(3.33, 2.32, f) + 0.14 * Math.sin(fim * 2),
      elevacao: mix(0.45, 0.075, f),
      giro: 0.35 * Math.sin(fim * 1.26),
      campo: 0.91,
    }
  }
  const ator = rank.find((a) => a.queda < 0.9)
  const u = ator.queda
  if (u < -1.53 || ator === winner) {
    if (t < 4.47) {
      const s = trans(3.52, 4.47, t)
      return {
        x: mix(1.18, -1.08, s),
        z: media,
        y: 1.04,
        largura: 4.44,
        elevacao: 0.09,
        giro: 0.43 - 0.54 * s,
        campo: 1.18,
      }
    }
    return geral()
  }
  const lado = Math.sign(ator.lane) || 1
  const f = trans(-1.53, -0.21, u)
  const cair = trans(0, 0.81, u)
  const plano = rank.indexOf(ator)
  const angulo =
    mix([0.43, -0.28, 0.27, -0.41, 0.44][plano], 0.095, f) + cair * 0.19
  return {
    x: ator.x - lado * (0.76 * (1 - f) + 0.15),
    z: ator.z + 0.07,
    y: mix(1.07, -1.49, cair),
    largura: mix(3.94, 2.35, f) + cair * 1.69,
    elevacao:
      mix(
        [0.24, 0.57, 0.092, 0.42, 0.19][plano],
        [0.11, 0.28, 0.13, 0.08, 0.18][plano],
        f,
      ) +
      [0.48, 0.76, 0.35, 0.58, 0.45][plano] * cair,
    giro: lado * angulo,
    campo: 0.86,
  }
}

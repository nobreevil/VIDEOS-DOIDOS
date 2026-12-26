import { desafios } from './episodio.js'
import { eventos } from './corrida.js'
import { mergulho } from './fisica.js'
// Efeitos curtos de contato, largada e água sintetizados no tempo do vídeo.
export const taxa = 48000
export function efeitos(p) {
  const audio = new Float32Array(taxa * p.duracao)
  let seed = 12
  const ruido = () =>
    (seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0) / 2147483648 - 1
  function fx(t, d, f0, f1, g, r = 0) {
    let fase = 0,
      filtro = 0
    const ini = Math.round(t * taxa)
    for (let k = 0; k < d * taxa && ini + k < audio.length; k++) {
      const u = k / (d * taxa)
      fase += (Math.PI * 2 * (f1 + (f0 - f1) * (1 - u) ** 3)) / taxa
      filtro = 0.72 * filtro + 0.28 * ruido()
      audio[ini + k] +=
        g *
        Math.min(1, k / 140) *
        (1 - u) ** 2 *
        ((1 - r) * Math.sin(fase) + r * filtro)
    }
  }
  for (let i = 1; i <= 3; i++) fx(p.inicio - i * 0.5, 0.16, 740, 610, 0.23)
  fx(p.inicio, 0.46, 1370, 1310, 0.28)
  fx(p.inicio - 0.3, 0.7, 60, 160, 0.48, 0.88)
  for (let t = p.inicio; t < p.chegada; t += 0.5) {
    fx(t, 0.15, 180, 50, 0.16, 0.28)
    fx(t + 0.03, 0.12, 320, 580, 0.063)
  }
  for (const { t, j } of eventos(p)) {
    fx(t, 0.21, 610, 83, 0.38, 0.16)
    fx(t + 0.046, 0.28, 115, 315 + j * 47, 0.22)
    fx(t + 0.115, 0.155, 1200, 750, 0.064)
  }
  for (const [t, , tipo] of desafios) {
    if (tipo === 'barra' || tipo === 'anel') {
      fx(t - 0.38, 0.35, 165, 835, 0.17, 0.17)
      fx(t + 0.33, 0.2, 275, 74, 0.24, 0.26)
      if (tipo === 'anel') fx(t, 0.55, 1820, 1640, 0.09)
    } else if (tipo === 'banana') {
      fx(t, 0.54, 300, 1460, 0.17)
      fx(t + 0.25, 0.35, 1420, 114, 0.13)
    } else if (tipo === 'muro') {
      fx(t, 0.64, 106, 31, 0.68, 0.6)
      for (let j = 0; j < 17; j++)
        fx(t + j * 0.018, 0.11, 480 + ruido() * 410, 71, 0.16, 0.6)
    } else {
      fx(t - 0.18, 0.23, 340, 90, 0.39, 0.91)
      fx(t - 0.02, 0.42, 127, 36, 0.44, 0.42)
    }
  }
  for (let k = 0; k < 3; k++) fx(22.88 + 0.095 * k, 0.14, 335, 130, 0.15)
  for (const t of p.queda.filter(Number.isFinite)) {
    fx(t - 0.08, 0.38, 130, 28, 0.5, 0.45)
    fx(t, 0.52, 720, 78, 0.17)
    const agua = t + mergulho(p.queda.indexOf(t), 0, 0).entrada
    fx(agua, 1.2, 105, 58, 0.71, 0.95)
    for (let j = 0; j < 19; j++)
      fx(agua + 0.34 * (1 + ruido()), 0.1, 510 + ruido() * 314, 1520, 0.065)
  }
  fx(p.chegada, 0.8, 95, 48, 0.55, 0.57)
  for (let j = 0; j < 45; j++)
    fx(
      p.chegada + 0.76 * (1 + ruido()),
      0.15,
      1300 + ruido() * 300,
      250,
      0.12,
      0.75,
    )
  for (let t = p.chegada; t < p.duracao; t += 0.75) fx(t, 0.31, 245, 680, 0.18)
  return audio.map((x) => Math.tanh(x))
}

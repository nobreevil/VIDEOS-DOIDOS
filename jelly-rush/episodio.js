// Instante de contato, raia e tipo de obstáculo.
export const desafios = [
  [6, 0, 'soco'],
  [9.32, 2, 'banana'],
  [12.25, 5, 'muro'],
  [14, 5, 'soco'],
  [15.7, 1, 'barra'],
  [16.64, 1, 'barra'],
  [18, 1, 'prensa'],
  [22, 4, 'pendulo'],
  [23.4, 3, 'anel'],
]
const smooth = (x) => {
  x = Math.max(0, Math.min(1, x))
  return x * x * (3 - 2 * x)
}
export function interpretar(a, i, t) {
  const janela = (ini, fim, r = 0.2) =>
    smooth((t - ini) / r) * smooth((fim - t) / r)
  a.estilo = i
  a.punho = 0
  const mover = (v) => (a.inclinar = (a.inclinar || 0) + v)
  const pular = (tempo, duracao, h) => {
    const u = (t - tempo) / duracao + 0.5
    if (u < 0 || u > 1) return
    const f = Math.sin(Math.PI * u)
    a.y = a.y * (1 - f) + 4 * h * u * (1 - u)
    a.bracos = Math.max(a.bracos, f)
    a.escala = 1 + (a.escala - 1) * (1 - f) + 0.09 * Math.sin(u * Math.PI * 2)
  }
  if (i === 0) {
    if (t < 5.91) a.medo = false
    a.punho = janela(4.93, 6.02) * (0.7 + 0.3 * Math.sin(t * 16))
    mover(-0.19 * janela(5.12, 6))
  }
  if (i === 2) {
    mover(0.19 * Math.sin(t * 11))
    const u = janela(9.3, 10.15, 0.13)
    a.giro += u * 1.24 * Math.sin((t - 9.28) * 9)
    a.medo ||= t > 9.31
    a.bracos = Math.max(a.bracos, u)
  }
  if (i === 5) {
    a.punho = janela(11.8, 12.78, 0.15)
    a.bracos = Math.max(a.bracos, janela(11.86, 13.68))
    mover(-0.25 * janela(11.76, 12.24) + 0.23 * janela(12.22, 12.65))
  }
  if (i === 1) {
    for (const tc of [15.7, 16.64]) {
      pular(tc, 0.84, 1.17)
      a.escala *= 1 - 0.24 * janela(tc - 0.65, tc - 0.37, 0.14)
    }
    a.escala *= 1 - 0.36 * janela(17.72, 18.14, 0.13)
  }
  if (i === 4) {
    const espiar = janela(18.93, 19.68) + janela(20.6, 21.87)
    mover(espiar * 0.25)
    a.olhar = -espiar * 0.55
    a.piscar = espiar > 0.85 && Math.sin(t * 10) > 0.3
  }
  if (i === 3) {
    const medo = 1 - smooth((t - 22.85) / 0.26)
    a.medo = medo > 0.3
    mover(0.045 * Math.sin(t * 49) * medo)
    a.bracos = Math.max(a.bracos, 0.69 * medo)
    a.escala *= 1 - 0.29 * janela(22.72, 23.06, 0.16)
    pular(23.4, 0.93, 1.39)
  }
  return a
}

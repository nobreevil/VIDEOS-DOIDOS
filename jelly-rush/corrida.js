// Tempo absoluto em segundos. Origem na largada, gravidade em unidades de cena/s².
export const elenco = [
  ['Blox', '#ff1827', 0.56, 0.56],
  ['Zippy', '#009efe', 0.435, 0.71],
  ['Sprout', '#7ddd00', 0.56, 0.58],
  ['Drip', '#ffbd00', 0.54, 0.61],
  ['Hex', '#a42bff', 0.58, 0.55],
  ['Bunny', '#ff56ae', 0.51, 0.5],
]
export const prova = {
  inicio: 3,
  chegada: 18,
  duracao: 21,
  velocidade: 3,
  queda: [6, 13, 9, Infinity, 16, 11],
}
export const mix = (a, b, t) => a + (b - a) * t
export function trans(a, b, t) {
  const f = Math.min(1, Math.max(0, (t - a) / (b - a)))
  return f * f * (3 - 2 * f)
}
export function salto(t, periodo, altura) {
  const fase = (t / periodo) % 1
  const ar = Math.max(0, (fase - 0.22) / 0.78)
  // Trajetória balística e oscilador amortecido após cada impacto.
  const impacto = Math.exp(-fase * 7) * Math.sin(15 * fase)
  return {
    y: 4 * altura * ar * (1 - ar),
    escala: 1 - 0.33 * impacto + 0.128 * Math.sin(Math.PI * 2 * ar),
  }
}
export function estado(i, t, p = prova) {
  const lane = (i - 2.5) * 1.68
  const x = mix(((i % 3) - 1) * 1.69, lane, trans(1.5, p.inicio - 0.48, t))
  const queda = t - p.queda[i]
  const tempo = Math.min(t, p.queda[i], p.chegada)
  const corrida = Math.max(0, tempo - p.inicio)
  const vitoria = t >= p.chegada && queda < 0
  const z =
    mix(i < 3 ? -4.15 : 0.2, 0, trans(1.98, p.inicio, t)) +
    corrida * p.velocidade +
    Math.sin(corrida * (1.5 + i * 0.15) + i) *
      0.85 *
      trans(0, 1, corrida) *
      (1 - trans(p.chegada - 2, p.chegada, tempo))
  const fase =
    t < p.inicio
      ? t + i * 0.135 * (1 - trans(1.5, p.inicio, t))
      : vitoria
        ? t - p.chegada
        : corrida +
          0.019 *
            (i - 2.5) *
            trans(0, 0.65, corrida) *
            (1 - trans(-0.7, 0, queda)) *
            (1 - trans(p.chegada - 0.6, p.chegada, t))
  const pulando = salto(
    fase,
    t < p.inicio ? 0.75 : vitoria ? 0.75 : 0.5,
    t < p.inicio ? 0.14 : vitoria ? 0.8 : 0.37,
  )
  const dt = Math.max(0, queda)
  const medo = queda > -0.45 || (i === 3 && !vitoria)
  return {
    x,
    z: z + dt * 1.65,
    y: pulando.y + dt * (1.7 - 10 * dt),
    escala: pulando.escala,
    fase: (fase * 2 * Math.PI) / (t < p.inicio || vitoria ? 0.75 : 0.5),
    queda,
    vitoria,
    medo,
    visivel: queda < 0.72,
    lane,
  }
}

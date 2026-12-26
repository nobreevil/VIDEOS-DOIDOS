import { interpretar } from './episodio.js'
import { simular, reagir } from './colisao.js'
import { contato, mergulho } from './fisica.js'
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
  encontros: [
    [4.3, 0, 1, 2.6, 1.95, 0.84],
    [7.8, 2, 3, 1.7, 2.48, 0.78],
    [11.3, 4, 5, 2.13, 2.56, 0.88],
    [19.8, 3, 4, 2.58, 1.55, 0.94],
  ],
  chegada: 24,
  duracao: 27,
  velocidade: 3,
  queda: [6, 18, 10, Infinity, 22, 14],
}
export const mix = (a, b, t) => a + (b - a) * t
export function trans(a, b, t) {
  const f = Math.min(1, Math.max(0, (t - a) / (b - a)))
  return f * f * (3 - 2 * f)
}
export function salto(t, periodo, altura) {
  const { y, escala } = contato(0, t, periodo, altura)
  return { y, escala }
}
function base(i, t, p) {
  const lane = (i - 2.5) * 1.68
  const x = mix(((i % 3) - 1) * 1.69, lane, trans(1.5, p.inicio - 0.48, t))
  const queda = t - p.queda[i]
  const tempo = Math.min(t, p.queda[i], p.chegada)
  const corrida = Math.max(0, tempo - p.inicio)
  const vitoria = t >= p.chegada && queda < 0
  const percurso = (corrida, tempo) =>
    mix(i < 3 ? -4.15 : 0.2, 0, trans(1.98, p.inicio, t)) +
    corrida * p.velocidade +
    Math.sin(corrida * (1.5 + i * 0.15) + i) *
      0.85 *
      (1 - trans(14.2, 14.9, tempo)) *
      trans(0, 1, corrida) *
      (1 - trans(p.chegada - 2, p.chegada, tempo))
  const z = percurso(corrida, tempo)
  const vz =
    queda >= 0 ? (z - percurso(corrida - 0.001, tempo - 0.001)) / 0.001 : 0
  const agua = mergulho(i, queda, vz)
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
  const periodo = t < p.inicio || vitoria ? 0.75 : 0.5
  const altura =
    t < p.inicio
      ? 0.118
      : vitoria
        ? 0.76
        : [0.29, 0.414, 0.375, 0.337, 0.316, 0.45][i]
  const pulando = contato(i, fase, periodo, altura)
  const dt = Math.max(0, queda)
  const fasePasso = ((fase + dt) * Math.PI * 2) / periodo
  const flexao =
    t >= p.inicio && t < p.chegada && queda < 0
      ? pulando.flexao *
        trans(0, 1.2, z) *
        (1 -
          trans(
            (p.chegada - p.inicio) * p.velocidade - 1.6,
            (p.chegada - p.inicio) * p.velocidade,
            z,
          ))
      : 0
  const impacto = queda >= 0 ? t - p.queda[i] - agua.entrada : -Infinity
  const deslocamento = queda >= 0 ? agua.distancia : 0
  const apoio = pulando.apoio
  const recuo =
    t >= p.inicio && !vitoria && queda < 0
      ? p.velocidade *
        (apoio * 0.5 -
          Math.min(apoio, pulando.local) +
          apoio * trans(apoio, periodo, pulando.local))
      : 0
  const medo = queda > -0.45 || (i === 3 && !vitoria)
  return {
    x,
    z: z + deslocamento,
    impacto,
    pontoAgua: z + agua.alcance,
    velocidadeAgua: agua.velocidade,
    giro: agua.angulo,
    flexao,
    recuo,
    onda: pulando.onda,
    bracos: Math.max(
      trans(-0.17, 0.14, queda),
      trans(p.chegada, p.chegada + 0.24, t),
    ),

    y: pulando.y + agua.y + flexao,
    escala: pulando.escala + 0.12 * trans(0.04, 0.43, dt),
    fase: fasePasso,
    queda,
    vitoria,
    medo,
    visivel: impacto < 0.24,
    lane,
  }
}

const cache = new WeakMap()
export function eventos(p = prova) {
  if (!cache.has(p))
    cache.set(
      p,
      (p.encontros || [])
        .map((d) => simular(d, (i, t) => base(i, t, p), elenco))
        .filter(Boolean),
    )
  return cache.get(p)
}
export function estado(i, t, p = prova) {
  const a = base(i, t, p)
  const ev = eventos(p).find(
    (e) => t >= e.alvo - 0.54 && t <= e.alvo + 0.65 && e.ids.includes(i),
  )
  if (!ev) return interpretar(a, i, t)
  const outro = ev.ids.find((k) => k !== i)
  return interpretar(reagir(a, i, t, ev, base(outro, t, p)), i, t)
}

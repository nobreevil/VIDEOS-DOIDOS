// Massa relativa, frequência angular da mola e amortecimento por segundo.
export const perfis = [
  [1.26, 32, 11],
  [0.84, 36, 9],
  [0.98, 29, 7.7],
  [0.91, 27, 8],
  [1.12, 34, 9.7],
  [0.79, 31, 7.3],
]
export const gravidade = 20
export const nivelAgua = -2.35
// Solução da mola subamortecida com impulso inicial unitário.
function resposta(t, w, b) {
  return t <= 0 ? 0 : Math.exp(-b * t) * Math.sin(w * t)
}
export function contato(i, tempo, periodo, altura) {
  const [massa, w, b] = perfis[i]
  const local = tempo % periodo
  const g = Math.max(gravidade, (8 * altura) / (periodo * 0.8) ** 2)
  const voo = Math.sqrt((8 * altura) / g)
  const apoio = periodo - voo
  const ar = Math.max(0, local - apoio)
  const impulso = g * voo * 0.5
  const ganho = impulso / 3.9
  const y = ar * (impulso - 0.5 * g * ar)
  // O impulso se propaga da base até o topo com um pequeno atraso.
  const impacto = resposta(local, w, b)
  const impulsoSaida = resposta(local - apoio, w, b)
  const amortecer = Math.min(1, (periodo - local) / 0.065)
  const escala =
    1 + ganho * amortecer * (-0.395 * impacto + 0.165 * impulsoSaida)
  const onda =
    ganho *
    amortecer *
    (resposta(local - 0.033, w, b) - impacto + 0.37 * impulsoSaida)
  return {
    y,
    escala,
    onda,
    apoio,
    local,
    impulso,
    flexao: -massa * 0.083 * ganho * resposta(local, 38, 13) * amortecer,
  }
}

export function mergulho(i, t, vz) {
  const massa = perfis[i][0]
  const vy = 1.45 / massa
  const entrada =
    (vy + Math.sqrt(vy * vy - 2 * gravidade * nivelAgua)) / gravidade
  const u = Math.max(0, t)
  const y = u * (vy - gravidade * u * 0.5)
  return {
    y,
    entrada,
    distancia: vz * u,
    alcance: vz * entrada,
    velocidade: gravidade * entrada - vy,
    angulo: [5, -2, -7, 5, 8, 3][i] * u,
  }
}

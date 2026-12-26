import { perfis } from './fisica.js'

// Impulso normal unidimensional. Os dois corpos trocam o mesmo momento.
export function choque(m1, m2, v1, v2, e) {
  const j = ((1 + e) * Math.max(0, v1 - v2)) / (1 / m1 + 1 / m2)
  return { j, saida: [v1 - j / m1, v2 + j / m2] }
}

// Simulação lateral a passo fixo, independente da ordem de busca dos quadros.
const hz = 240
export function simular([alvo, i, k, v1, v2, e], pose, elenco) {
  const ids = [i, k],
    m = ids.map((n) => perfis[n][0])
  const inicio = alvo - 0.22
  const v = [v1, -v2],
    x = [0, 0]
  const amostras = []
  let evento
  for (let f = 0; f <= 210; f++) {
    const t = inicio + f / hz
    const [a, b] = ids.map((n) => pose(n, t))
    if (a.queda >= 0 || b.queda >= 0) return null
    if (f > 0)
      for (let l = 0; l < 2; l++) {
        if (!evento) v[l] = [v1, -v2][l] * Math.min(1, f / 20)
        else v[l] += (-108 * x[l] - 15 * v[l]) / hz
        x[l] += v[l] / hz
      }
    const dz = (b.z - a.z) * (1 - alinhar(t - alvo))
    const dy = b.y + elenco[k][3] * b.escala - a.y - elenco[i][3] * a.escala
    const dx = b.x + x[1] - a.x - x[0]
    const raio =
      elenco[i][2] / Math.sqrt(a.escala) + elenco[k][2] / Math.sqrt(b.escala)
    if (!evento && Math.hypot(dx, dy, dz) <= raio) {
      const { j, saida } = choque(...m, ...v, e)
      evento = { t, j, ids, inicio, amostras, alvo }
      v.splice(0, 2, ...saida)
    }
    amostras.push([...x])
  }
  return evento
}
function suave(x) {
  const u = Math.max(0, Math.min(1, x))
  return u * u * (3 - 2 * u)
}
function alinhar(d) {
  return suave((d + 0.54) / 0.49) * (1 - suave((d - 0.11) / 0.54))
}

export function reagir(a, i, t, ev, par) {
  const l = ev.ids.indexOf(i),
    s = l === 0 ? -1 : 1
  const u = t - ev.t
  const tempo = Math.max(0, u)
  const f = Math.max(
    0,
    Math.min(209.999, (t - ev.inicio - 0.106 * suave((u + 0.012) / 0.18)) * hz),
  )
  const n = Math.floor(f)
  const dx = ev.amostras[n][l] * (1 - f + n) + ev.amostras[n + 1][l] * (f - n)
  const intensidade = ev.j / perfis[i][0] / 3.5
  const impacto =
    Math.min(1.25, intensidade) * Math.exp(-tempo * 6) * Math.sin(tempo * 24)
  const envelope = 1 - suave((t - ev.alvo - 0.53) / 0.12)
  a.x += (dx - s * 0.16 * Math.max(0, impacto)) * envelope
  a.z += (par.z - a.z) * 0.5 * alinhar(t - ev.alvo)
  a.batida = u
  a.amassar = impacto * envelope
  a.inclinar =
    s *
    (0.21 * suave((t - ev.inicio) / 0.2) * Math.exp(-tempo * 13) -
      0.48 * impacto) *
    envelope
  a.onda += s * 0.54 * impacto * envelope
  a.bracos = Math.max(
    a.bracos,
    suave((u + 0.09) / 0.14) * (1 - suave((u - 0.14) / 0.33)),
  )
  a.y +=
    0.17 * intensidade * Math.max(0, 4 * (tempo / 0.28) * (1 - tempo / 0.28))
  a.medo ||= u > 0.085 && u < 0.39
  return a
}

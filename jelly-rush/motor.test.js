import test from 'node:test'
import assert from 'node:assert/strict'
import { prova, estado, elenco, salto } from './corrida.js'
import { cameraPontes } from './motor.js'
import { efeitos, taxa } from './som.js'
test('cada um dos seis pode vencer, sem alterar a câmera ou as outras rotinas', () => {
  for (let i = 0; i < elenco.length; i++) {
    const p = { ...prova, queda: prova.queda.slice() }
    const k = p.queda.indexOf(Infinity)
    ;[p.queda[k], p.queda[i]] = [p.queda[i], p.queda[k]]
    for (let f = 0; f <= p.duracao * 60; f++) {
      const t = f / 60
      const estados = elenco.map((_, j) => estado(j, t, p))
      assert.ok(
        Object.values(cameraPontes(t, estados, p)).every(Number.isFinite),
      )
      for (const a of estados) {
        assert.ok([a.x, a.y, a.z, a.escala, a.fase].every(Number.isFinite))
        assert.ok(a.escala > 0)
      }
      if (t >= p.chegada) {
        assert.deepEqual(
          estados.filter((a) => a.vitoria),
          [estados[i]],
        )
        assert.equal(estados[i].z, (p.chegada - p.inicio) * p.velocidade)
      }
    }
  }
})
test('saltos pousam e o corpo recupera a altura', () => {
  for (const periodo of [0.5, 0.75]) {
    assert.deepEqual(salto(periodo, periodo, 0.8), { y: 0, escala: 1 })
    assert.ok(salto(0.6 * periodo, periodo, 0.8).y > 0.79)
  }
})
test('áudio é repetível e cobre toda a duração', () => {
  const a = efeitos(prova)
  assert.equal(a.length, prova.duracao * taxa)
  assert.ok(a.some((x) => x > 0.1))
  assert.ok(a.every((x) => Math.abs(x) <= 1))
  assert.deepEqual(a, efeitos(prova))
})

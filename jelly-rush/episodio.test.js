import test from 'node:test'
import assert from 'node:assert/strict'
import { prova, estado, elenco } from './corrida.js'
import { desafios } from './episodio.js'

test('todos os competidores enfrentam desafios enquanto ainda estão na corrida', () => {
  assert.equal(new Set(desafios.map((d) => d[1])).size, elenco.length)
  assert.equal(desafios.length, 9)
  for (const [t, i] of desafios) {
    assert.ok(t > prova.inicio && t <= prova.queda[i] && t < prova.chegada)
    assert.equal(estado(i, t).visivel, true)
  }
})
test('Zippy supera as duas barras e Drip atravessa o aro depois de vencer o medo', () => {
  for (const t of [15.7, 16.64]) assert.ok(estado(1, t).y > 1)
  assert.ok(estado(3, 22.85).medo)
  const salto = estado(3, 23.4)
  assert.ok(!salto.medo && salto.y > 1.3)
})
test('Blox e Bunny erguem os punhos, Sprout escorrega e Hex espia', () => {
  assert.ok(estado(0, 5.2).punho > 0.5)
  assert.ok(estado(5, 12.25).punho > 0.9)
  assert.ok(Math.abs(estado(2, 9.5).giro) > 0.8)
  assert.ok(estado(4, 21.1).olhar < -0.4)
})

import assert from 'node:assert/strict'
import test from 'node:test'
import { choque } from './colisao.js'
import { estado, eventos, prova } from './corrida.js'

test('impulso conserva momento e respeita a restituição', () => {
  const [a, b] = choque(1.25, 0.8, 2, -1, 0.7).saida
  assert.ok(Math.abs(1.25 * a + 0.8 * b - 1.7) < 1e-10)
  assert.ok(Math.abs(b - a - 2.1) < 1e-10)
  assert.equal(choque(1, 1, -1, 1, 0.7).j, 0)
})
test('quatro contatos, com compressão, recuperação e busca reproduzível', () => {
  assert.equal(eventos().length, 4)
  for (const { ids, t, alvo } of eventos()) {
    const [a, b] = ids.map((i) => estado(i, t + 0.05))
    assert.ok(a.x < b.x && b.x - a.x < 1.2)
    assert.ok(a.amassar > 0 && b.amassar > 0)
    for (const i of ids) {
      const fim = estado(i, alvo + 0.66)
      assert.ok(Math.abs(fim.x - fim.lane) < 1e-10)
      assert.deepEqual(estado(i, t + 0.05), i === ids[0] ? a : b)
    }
  }
})
test('pares que não se aproximam ou já saíram da corrida não geram eventos', () => {
  assert.equal(
    eventos({
      ...prova,
      encontros: [
        [4.3, 0, 1, 0, 0, 0.9],
        [8, 0, 1, 2, 2, 0.9],
      ],
    }).length,
    0,
  )
})

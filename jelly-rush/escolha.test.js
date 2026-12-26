import test from 'node:test'
import assert from 'node:assert/strict'
import { numero, duracaoEscolha } from './escolha.js'

test('o convite dura 120 quadros e cada número dura 60', () => {
  const quadros = Array.from({ length: duracaoEscolha * 60 }, (_, f) =>
    numero(f / 60),
  )
  assert.equal(quadros.length, 420)
  for (const [i, n] of [null, null, 5, 4, 3, 2, 1].entries()) {
    assert.ok(quadros.slice(i * 60, (i + 1) * 60).every((v) => v === n))
  }
})

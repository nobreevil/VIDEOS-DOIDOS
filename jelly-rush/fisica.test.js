import test from 'node:test'
import assert from 'node:assert/strict'
import { contato, mergulho, nivelAgua, perfis } from './fisica.js'
import { prova, estado } from './corrida.js'
test('o corpo comprime no pouso e recupera a forma antes do próximo apoio', () => {
  const escalas = perfis.map((_, i) => {
    const pouso = contato(i, 0.04, 0.5, 0.36)
    assert.ok(pouso.escala < 1 && pouso.flexao < 0 && pouso.onda < 0)
    assert.ok(Math.abs(contato(i, 0.5 - 1e-7, 0.5, 0.36).escala - 1) < 1e-6)
    return pouso.escala
  })
  assert.equal(new Set(escalas).size, 6)
})
test('a trajetória intercepta a água onde e quando começam as ondas', () => {
  prova.queda.forEach((t, i) => {
    if (!Number.isFinite(t)) return
    const { entrada } = mergulho(i, 0, 0)
    const a = estado(i, t + entrada)
    assert.ok(Math.abs(a.y - nivelAgua) < 1e-9)
    assert.ok(Math.abs(a.impacto) < 1e-9)
    assert.ok(Math.abs(a.z - a.pontoAgua) < 1e-9)
    assert.equal(estado(i, t + entrada + 0.1).pontoAgua, a.pontoAgua)
  })
})
test('o mergulho conserva a velocidade horizontal da corrida', () => {
  for (const [i, t] of prova.queda.entries()) {
    if (!Number.isFinite(t)) continue
    const z = (dt) => estado(i, t + dt).z
    const antes = (z(0) - z(-0.001)) / 0.001
    const depois = (z(0.25) - z(0)) / 0.25
    assert.ok(Math.abs(antes - depois) < 1e-7)
  }
})

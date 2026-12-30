import test from 'node:test'
import assert from 'node:assert/strict'
import { comparer, compter, km } from './comparer.js'

const pt = (v, lat, lon = 0) => ({ v, lat, lon })

test('distance Paris-Lyon', () => assert.ok(Math.abs(km(pt(0, 48.86, 2.35), pt(0, 45.76, 4.84)) - 392) < 3))

test('accord, divergence, absence de voisin', () => {
  const etat = (v, corpus, rayon = 30) => comparer([pt(v, 45)], corpus, rayon)[0].etat
  assert.equal(etat('1', [pt('1', 45.1)]), 'concordant')
  assert.equal(etat('1', [pt('0', 45.1)]), 'divergent')
  assert.equal(etat('1', [pt('0', 45.1), pt('1', 45.1)]), 'concordant') // moitié-moitié : pas de divergence
  assert.equal(etat('1/0', [pt('0', 45.1)]), 'concordant')
  assert.equal(etat('1', [pt('0', 46)]), 'seul') // 111 km
  assert.equal(etat('1', [pt('0', 46)], 120), 'divergent')
  assert.equal(etat('1', [pt('?', 45.1)]), 'seul') // valeur non tranchée ou masquée
})

test('comptage', () => assert.deepEqual(
  compter(comparer([pt('1', 45), pt('0', 45), pt('1', 60)], [pt('1', 45)], 30)), { concordant: 1, divergent: 1, seul: 1 }))

export const NUM = { 0: 0, '1/0': 0.5, 1: 1 }

export function km(a, b) {
  const r = Math.PI / 180
  const h = Math.sin(((b.lat - a.lat) * r) / 2) ** 2
    + Math.cos(a.lat * r) * Math.cos(b.lat * r) * Math.sin(((b.lon - a.lon) * r) / 2) ** 2
  return 12742 * Math.asin(Math.sqrt(h))
}

/**
 * Pour chaque point de l'étude, les points du corpus à moins de `rayon` km.
 * Divergence : écart de plus de 0,5 entre la valeur de l'étude et la moyenne des voisins,
 * le seuil des « points contraires » de src/carte.py. Un 1/0 n'est donc jamais divergent.
 */
export function comparer(etude, corpus, rayon) {
  const sur = corpus.filter((p) => p.v in NUM)
  return etude.filter((p) => p.v in NUM).map((p) => {
    const voisins = sur.map((q) => ({ q, d: km(p, q) })).filter((x) => x.d <= rayon).sort((a, b) => a.d - b.d)
    if (!voisins.length) return { p, voisins, etat: 'seul' }
    const moyenne = voisins.reduce((s, x) => s + NUM[x.q.v], 0) / voisins.length
    return { p, voisins, moyenne, etat: Math.abs(NUM[p.v] - moyenne) > 0.5 ? 'divergent' : 'concordant' }
  })
}

export const compter = (R) => R.reduce((n, r) => ({ ...n, [r.etat]: n[r.etat] + 1 }), { concordant: 0, divergent: 0, seul: 0 })

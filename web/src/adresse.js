import { useState } from 'react'

// L'état de l'affichage vit dans l'adresse, après #, pour retrouver ou citer une carte.
const params = new URLSearchParams(location.hash.slice(1))
let minuterie
// une adresse collée dans l'onglet déjà ouvert ; replaceState ne déclenche pas cet événement
addEventListener('hashchange', () => location.reload())

export function ecrire(cle, valeur) {
  valeur ? params.set(cle, valeur) : params.delete(cle)
  clearTimeout(minuterie)
  minuterie = setTimeout(() => history.replaceState(null, '', params.size ? `#${params}` : location.pathname), 250)
}

/** useState gardé dans l'adresse. `lire` rend undefined si le texte n'est pas valable, `texte` rend '' pour la valeur par défaut. */
export function useAdresse(cle, defaut, lire = (s) => s, texte = (v) => (v === defaut ? '' : String(v))) {
  const [v, setV] = useState(() => (params.has(cle) ? lire(params.get(cle)) ?? defaut : defaut))
  return [v, (n) => { setV(n); ecrire(cle, texte(n)) }]
}

export const parmi = (valeurs) => (s) => (valeurs.includes(s) ? s : undefined)
export const oui = [(s) => s === '1', (v) => (v ? '1' : '')]
export const ensemble = (valeurs) => [(s) => new Set(s.split(',').filter((x) => valeurs.includes(x))), (e) => [...e].join()]
export const entre = (min, max) => (s) => (Number.isFinite(+s) && +s >= min && +s <= max ? +s : undefined)

export const VUE = { longitude: 2.5, latitude: 44.2, zoom: 4.15 }
const lireVue = (s) => {
  const [longitude, latitude, zoom] = s.split(',').map(Number)
  if (Math.abs(longitude) <= 60 && latitude >= 25 && latitude <= 60 && zoom >= 3.5 && zoom <= 12) return { longitude, latitude, zoom }
}
export const vueInitiale = (v) => Object.keys(VUE).every((k) => Math.abs(v[k] - VUE[k]) < 0.01)
export const useVue = () => useAdresse('vue', VUE, lireVue,
  (v) => (vueInitiale(v) ? '' : [v.longitude.toFixed(3), v.latitude.toFixed(3), v.zoom.toFixed(2)].join()))

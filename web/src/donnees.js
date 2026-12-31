import { useEffect, useState } from 'react'

const cache = new Map()

export function charger(nom) {
  if (!cache.has(nom)) {
    const p = fetch(`${import.meta.env.BASE_URL}data/${nom}.json`).then((r) => {
      // Vite sert index.html à la place d'un fichier absent
      if (!r.ok || !r.headers.get('content-type')?.includes('json')) throw new Error(`${nom}.json introuvable`)
      return r.json()
    })
    p.catch(() => cache.delete(nom))
    cache.set(nom, p)
  }
  return cache.get(nom)
}

/** Fichiers demandés, ou null tant qu'ils ne sont pas tous là. */
export function useDonnees(noms) {
  const cle = noms.join()
  const [etat, setEtat] = useState({})
  useEffect(() => {
    let actif = true
    Promise.all(noms.map(charger)).then(
      (d) => actif && setEtat({ cle, d }),
      (erreur) => actif && setEtat({ cle, erreur }))
    return () => { actif = false }
  }, [cle])
  if (etat.cle === cle && etat.erreur) throw etat.erreur
  return etat.cle === cle ? etat.d : null
}

const [UN, ZERO] = ['#f47230', '#257de0']
// valeur : couleurs de la moitié gauche et de la moitié droite, puis libellé
export const VALEURS = { 1: [UN, UN, 'innovation présente'], '1/0': [UN, ZERO, 'les deux résultats'], 0: [ZERO, ZERO, 'innovation absente'], '?': ['#8a8a8a', '#8a8a8a', 'non tranché ou masqué'] }
export const ORDRE = ['1', '1/0', '0', '?']
export const pastille = (v, valeurs = VALEURS) => ({ background: `linear-gradient(90deg, ${valeurs[v][0]} 50%, ${valeurs[v][1]} 50%)` })
export const ORIGINES = { étude: 'Étude 2025', confirmé: 'Études de zone', ALF: 'ALF', atlas: 'Atlas sonore, forme lue', 'à revoir': 'Études de zone', 'ALF proposé': 'ALF', texte: 'Point pilote' }
export const GROUPES = {
  etude: { nom: 'Étude 2025', forme: 'carre', origines: ['étude'] },
  confirme: { nom: 'Corpus, confirmé', forme: 'rond', origines: ['confirmé', 'ALF', 'atlas'] },
  revoir: { nom: 'Corpus, à revoir', forme: 'rond', creux: true, origines: ['à revoir', 'ALF proposé', 'texte'] },
}
export const groupeDe = Object.fromEntries(Object.entries(GROUPES).flatMap(([g, { origines }]) => origines.map((o) => [o, g])))
export const FORMES = { carre: 'M4 4H20V20H4Z', rond: 'M12 4A8 8 0 1 1 12 20A8 8 0 1 1 12 4Z' }
export const JEUX = { etude: ['Étude 2025', '#4a3aa7'], corpus: ['Corpus', '#191919'] }

export const sansAccent = (s) => s.normalize('NFD').replace(/\p{M}/gu, '').toLowerCase()
export const nb = (n) => n.toLocaleString('fr-FR')

export const lieuComplet = ({ ville, dep }) => (dep && dep !== ville ? `${ville}, ${dep}` : ville)
/** « ALP, point 38 », « Quint et al. 2023, p. 130 » */
export const nomSource = ({ source, ref }, biblio) => [biblio?.[source]?.court ?? source, ref].filter(Boolean).join(', ')

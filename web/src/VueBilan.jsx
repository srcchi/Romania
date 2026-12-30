import { useDeferredValue, useMemo } from 'react'
import { entre, oui, parmi, useAdresse } from './adresse.js'
import { comparer, compter } from './comparer.js'
import { useDonnees } from './donnees.js'

const COLONNES = { id: 'Trait', concordant: 'Concordants', divergent: 'Divergents', seul: 'Sans voisin', part: 'Part concordante' }

export default function VueBilan({ index, ouvrir }) {
  const tout = useDonnees(['tout'])?.[0]
  const [rayon, setRayon] = useAdresse('rayon', 30, entre(5, 100))
  const [confirmes, setConfirmes] = useAdresse('confirmes', false, ...oui)
  const [tri, setTri] = useAdresse('tri', 'divergent', parmi(Object.keys(COLONNES)))
  const lent = useDeferredValue(rayon)
  const lignes = useMemo(() => tout && index.traits.filter((t) => t.etude).map((t) => {
    const P = tout[t.id].map(([lon, lat, v, o]) => ({ lon, lat, v, o }))
    const n = compter(comparer(P.filter((p) => !p.o), P.filter((p) => p.o === 1 || (p.o === 2 && !confirmes)), lent))
    const compares = n.concordant + n.divergent
    return { ...t, ...n, compares, part: compares ? n.concordant / compares : -1 }
  }).filter((l) => l.compares), [tout, lent, confirmes])
  if (!lignes) return <main className="bilan"><p>Chargement…</p></main>
  const triees = [...lignes].sort((a, b) => (tri === 'id' ? a.id.localeCompare(b.id) : tri === 'part' ? a.part - b.part || b.compares - a.compares : b[tri] - a[tri] || a.id.localeCompare(b.id)))
  const somme = (k) => lignes.reduce((s, l) => s + l[k], 0)
  const total = somme('compares')
  return (
    <main className="bilan">
      <h2>L’étude face au corpus voisin</h2>
      <p>Chaque point de l’étude est comparé, trait par trait, aux points du corpus situés autour de lui. Il diverge si sa valeur s’écarte de plus de 0,5 de la moyenne des voisins ; un « 1/0 » ne diverge donc jamais.</p>
      <div className="barre">
        <label className="rayon">Voisins à moins de <b>{rayon} km</b><input type="range" min="5" max="100" step="5" value={rayon} onChange={(e) => setRayon(+e.target.value)} /></label>
        <label className="case"><input type="checkbox" checked={confirmes} onChange={(e) => setConfirmes(e.target.checked)} />Valeurs confirmées du corpus seulement</label>
      </div>
      {total ? <p><b className="grand">{Math.round((100 * somme('concordant')) / total)} %</b> des {total.toLocaleString('fr-FR')} comparaisons concordent, sur {lignes.length} traits.</p>
        : <p>Aucune comparaison possible à cette distance.</p>}
      <p className="note">Un écart peut venir du codage, de la date des enquêtes, du mot choisi ou d’une vraie limite dialectale : plus le rayon est grand, plus ce dernier cas est fréquent. {!confirmes && 'La plupart des valeurs du corpus restent à revoir.'}</p>
      <table>
        <thead><tr>{Object.entries(COLONNES).map(([k, n]) => <th key={k} aria-sort={tri === k ? (k === 'id' || k === 'part' ? 'ascending' : 'descending') : undefined}><button onClick={() => setTri(k)}>{n}</button></th>)}</tr></thead>
        <tbody>
          {triees.map((l) => (
            <tr key={l.id}>
              <td><button onClick={() => ouvrir(l.id)}><code>{l.id}</code> <span className="api">{l.nom}</span></button></td>
              <td>{l.concordant}</td><td>{l.divergent}</td><td>{l.seul}</td>
              <td><span className="jauge"><i style={{ width: `${100 * l.part}%` }} /></span>{l.concordant} / {l.compares}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </main>
  )
}

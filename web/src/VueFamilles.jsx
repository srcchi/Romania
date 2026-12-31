import { useMemo } from 'react'
import { parmi, useAdresse, useVue } from './adresse.js'
import Carte from './Carte.jsx'
import { nb, useDonnees } from './donnees.js'

const AUCUN = []
// les lignes se distinguent par le trait et par leur nom, la couleur reste aux points
const LIGNES = ['#191919', '#8c1d4f', '#6b5a1e', '#5a6472']
const liste = [(s) => s.split(',').filter(Boolean), (c) => c.join()]

export default function VueFamilles({ index, ouvrir }) {
  const [id, setId] = useAdresse('famille', index.familles[0].id, parmi(index.familles.map((f) => f.id)))
  const [seuls, setSeuls] = useAdresse('seuls', AUCUN, ...liste)       // rangs des aboutissements isolés, aucun = tous
  const [lignes, setLignes] = useAdresse('lignes', ['0'], liste[0], (c) => c.join() || 'aucune')
  const [vue, setVue] = useVue()
  const famille = index.familles.find((f) => f.id === id)
  const donnees = useDonnees([`familles/${id}`])?.[0]
  const A = famille.aboutissements
  const rang = useMemo(() => Object.fromEntries(A.map((a, i) => [a.nom, i])), [A])

  // deux aboutissements au plus dans un symbole ; la fiche les nomme tous
  const [points, valeurs] = useMemo(() => {
    const valeurs = {}
    const points = (donnees?.points ?? AUCUN).filter((p) => !seuls.length || p.v.some((a) => seuls.includes(String(rang[a])))).map((p) => {
      const [g, d = g] = p.v.map((a) => A[rang[a]])
      const v = `${id}:${p.v.map((a) => rang[a]).join('+')}`
      valeurs[v] ??= Object.assign([g.couleur, d.couleur, p.v.join(' et ')], { suite: [g.suite, d.suite] })
      return { ...p, v, codes: Object.entries(p.traits).map(([t, x]) => `${t} = ${x}`).join(', ') }
    })
    return [points, valeurs]
  }, [donnees, seuls, A, rang, id])
  const isos = useMemo(() => (donnees?.isos ?? AUCUN).map((i, n) => ({ ...i, id: `${id}-${i.id}`, couleur: LIGNES[n] })).filter((_, n) => lignes.includes(String(n))), [donnees, lignes, id])
  const basculer = (l, x) => (l.includes(x) ? l.filter((y) => y !== x) : [...l, x])
  const rubriques = [...new Set(index.familles.map((f) => f.rubrique))]

  return (
    <main className="vue-faisceaux">
      <div className="titre">
        <div className="barre">
          <select className="choix-famille" aria-label="Fait latin" value={id} onChange={(e) => { setId(e.target.value); setSeuls([]); setLignes(['0']) }}>
            {rubriques.map((r) => <optgroup key={r} label={r}>{index.familles.filter((f) => f.rubrique === r).map((f) => <option key={f.id} value={f.id}>{f.titre}</option>)}</optgroup>)}
          </select>
          <span>{famille.exemple}, {nb(famille.total)} lieux</span>
        </div>
        <div className="barre" role="group" aria-label="Aboutissements">
          {A.map((a, i) => (
            <button key={a.nom} className="aboutissement" aria-pressed={seuls.includes(String(i))} onClick={() => setSeuls(basculer(seuls, String(i)))}>
              <i className={a.suite ? 'pastille suite' : 'pastille'} style={{ background: a.couleur }} />{a.nom} <small>{nb(a.n)}</small>
            </button>
          ))}
          {seuls.length > 0 && <button className="lien" onClick={() => setSeuls([])}>Tout montrer</button>}
        </div>
        <div className="barre" role="group" aria-label="Isoglosses">
          {(donnees?.isos ?? AUCUN).map((l, i) => (
            <span className="couche" key={l.id}>
              <label><input type="checkbox" checked={lignes.includes(String(i))} onChange={() => setLignes(basculer(lignes, String(i)))} />
                <i className="ligne" style={{ background: LIGNES[i] }} />{l.nom}</label>
              <button className="lien" onClick={() => ouvrir(l.id)} aria-label={`Ouvrir la carte de ${l.id}`}>{l.id}</button>
            </span>
          ))}
        </div>
      </div>
      <div className="cartes n1"><Carte trait={famille.titre} points={points} valeurs={valeurs} isos={isos} villes={index.villes} biblio={index.biblio} couverts={donnees?.points} vue={vue} setVue={setVue} /></div>
      <p className="legende">Faits classés d’après les repères du cours d’Hervé Lieutard, « Initiation à la linguistique romane ». Cliquer sur un aboutissement pour l’isoler. Symbole coupé en deux : les deux résultats au même lieu. Symbole creux : valeur à revoir. Bleu : état latin conservé. Point central : étape suivante de la même série. Gris : détail non codé. Zone grisée : aucun point à moins de 90 km. Les isoglosses sont interpolées entre les points, elles ne viennent d’aucun atlas.</p>
    </main>
  )
}

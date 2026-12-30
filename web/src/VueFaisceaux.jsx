import { useMemo } from 'react'
import { entre, parmi, useAdresse, useVue } from './adresse.js'
import Carte from './Carte.jsx'
import { JEUX, useDonnees } from './donnees.js'

const AUCUN = []
const JEUX_TRACES = { tout: 'Étude et corpus réunis', etude: 'Étude seule', corpus: 'Corpus seul', cote: 'Côte à côte' }

export default function VueFaisceaux({ index, ouvrir }) {
  const [n, setN] = useAdresse('faisceau', 0, entre(0, index.faisceaux.length - 1))
  const [caches, setCaches] = useAdresse('sans', AUCUN, (s) => s.split(','), (c) => c.join())
  const [jeu, setJeu] = useAdresse('trace', 'tout', parmi(Object.keys(JEUX_TRACES)))
  const [vue, setVue] = useVue()
  const faisceau = index.faisceaux[n] ?? index.faisceaux[0]
  const donnees = useDonnees(faisceau.traits.map((t) => `traits/${t.id}`))
  const tracer = (jeu) => (donnees ?? AUCUN).map((d, i) => ({ id: d.id, iso: d.iso[jeu], couleur: faisceau.traits[i].couleur })).filter((x) => !caches.includes(x.id))
  const cartes = useMemo(() => (jeu === 'cote' ? ['etude', 'corpus'].map((j) => ({ titre: JEUX[j][0], isos: tracer(j) })) : [{ isos: tracer(jeu) }]), [donnees, caches, jeu])
  return (
    <main className="vue-faisceaux">
      <div className="titre">
        <h2>Faisceaux d’isoglosses</h2>
        <div className="barre">
          <div className="segments" role="group" aria-label="Faisceau">
            {index.faisceaux.map((f, i) => <button key={f.titre} aria-pressed={n === i} onClick={() => { setN(i); setCaches([]) }}>{f.titre}</button>)}
          </div>
          <div className="segments" role="group" aria-label="Données du tracé">
            {Object.entries(JEUX_TRACES).map(([k, nom]) => (
              <button key={k} aria-pressed={jeu === k} onClick={() => setJeu(k)}>{nom}</button>))}
          </div>
        </div>
        <div className="barre">
          {faisceau.traits.map((t) => (
            <span className="couche" key={t.id}>
              <label><input type="checkbox" checked={!caches.includes(t.id)} onChange={() => setCaches(caches.includes(t.id) ? caches.filter((x) => x !== t.id) : [...caches, t.id])} />
                <i className="ligne" style={{ background: t.couleur }} />{t.nom}</label>
              <button className="lien" onClick={() => ouvrir(t.id)} aria-label={`Ouvrir la carte de ${t.nom}`}>{t.id}</button>
            </span>
          ))}
        </div>
      </div>
      <div className={`cartes n${cartes.length}`}>{cartes.map((c, i) => <Carte key={i} {...c} points={AUCUN} villes={index.villes} vue={vue} setVue={setVue} />)}</div>
      <p className="legende">Tracés interpolés entre les points codés, confirmés ou non. Ils ne viennent d’aucun atlas. Trait plein : 0 et 1 à moins de 30 km. Tirets : 90 km. Tirets fins : 250 km, simple ordre de grandeur.</p>
    </main>
  )
}

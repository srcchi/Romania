import { useDeferredValue, useEffect, useMemo, useRef, useState } from 'react'
import { ensemble, entre, oui, parmi, useAdresse, useVue } from './adresse.js'
import Carte from './Carte.jsx'
import { comparer, compter, NUM } from './comparer.js'
import { FORMES, GROUPES, groupeDe, JEUX, lieuComplet, nb, nomSource, ORDRE, ORIGINES, pastille, sansAccent, useDonnees, VALEURS } from './donnees.js'

const MODES = { superpose: 'Superposés', cote: 'Côte à côte', etude: 'Étude seule', corpus: 'Corpus seul' }
const VIDE = new Set()
const AUCUN = []
const SANS_TRACE = {}
const basculer = (ens, x) => { const s = new Set(ens); s.has(x) ? s.delete(x) : s.add(x); return s }

function Symbole({ groupe }) {
  const { forme, creux } = GROUPES[groupe]
  return <svg width="14" height="14" viewBox="0 0 24 24" aria-hidden="true"><path d={FORMES[forme]} fill={creux ? '#fff' : '#555'} stroke="#555" strokeWidth={creux ? 4 : 0} /></svg>
}

function Case({ coche, mixte = false, changer, n, children }) {
  return <label className="case"><input type="checkbox" checked={coche} ref={(e) => { if (e) e.indeterminate = mixte }} onChange={changer} />{children}<small>{nb(n)}</small></label>
}

function Legende({ groupes, valeurs, isos, confirmesSeuls, partiel, cernes, ouverte }) {
  return (
    <details className="legende" open={ouverte && innerWidth > 700}>
      <summary>Légende</summary>
      <div className="legende-points">
        {valeurs.map((v) => <span key={v}><i className="pastille" style={pastille(v)} /><b>{v}</b>&nbsp;{VALEURS[v][2]}</span>)}
        {groupes.map((g) => <span key={g}><Symbole groupe={g} />{GROUPES[g].nom}</span>)}
        {cernes && <span><i className="cerne" />Étude et corpus divergents</span>}
        <span><i className="voile" />Aucun point à moins de 90 km</span>
      </div>
      {isos.map((k) => <span key={k}><i className="ligne" style={{ background: JEUX[k][1] }} />Isoglosse, {k === 'etude' ? 'étude' : confirmesSeuls ? 'corpus confirmé' : 'corpus'}</span>)}
      <p>Tracé interpolé, jamais une donnée. Plein : 0 et 1 à moins de 30 km. Tirets : 90 km. Tirets fins : 250 km.{partiel && ' Il ne suit pas tous les filtres en cours.'}</p>
    </details>
  )
}

function ListeTraits({ traits, trait, setTrait }) {
  const [texte, setTexte] = useState('')
  const [type, setType] = useState('')
  const [communs, setCommuns] = useState(false)
  const types = [...new Set(traits.map((t) => t.type))]
  const cherche = sansAccent(texte.trim())
  const liste = traits.filter((t) => (!type || t.type === type) && (!communs || (t.etude && t.confirme + t.revoir))
    && sansAccent(`${t.id} ${t.nom} ${t.innovation ?? ''} ${t.exemple ?? ''}`).includes(cherche))
  return (
    <aside className="traits">
      <input type="search" placeholder="Chercher un trait" aria-label="Chercher un trait" value={texte} onChange={(e) => setTexte(e.target.value)} />
      <select aria-label="Type de trait" value={type} onChange={(e) => setType(e.target.value)}>
        <option value="">Tous les types</option>
        {types.map((t) => <option key={t}>{t}</option>)}
      </select>
      <label className="case"><input type="checkbox" checked={communs} onChange={(e) => setCommuns(e.target.checked)} />Présents dans l’étude et le corpus</label>
      <p className="note">{liste.length} trait{liste.length > 1 && 's'}. Nombre de points : étude + corpus.</p>
      <ul>
        {liste.map((t) => (
          <li key={t.id}>
            <button aria-current={t.id === trait || undefined} onClick={() => setTrait(t.id)} className={t.parent ? 'subordonne' : ''}>
              <code>{t.id}</code><span className="api">{t.nom}</span><small>{t.etude} + {nb(t.confirme + t.revoir)}</small>
            </button>
          </li>
        ))}
      </ul>
    </aside>
  )
}

function Comparaison({ resultat, rayon, setRayon, aller }) {
  const n = compter(resultat)
  const compares = n.concordant + n.divergent
  const divergents = resultat.filter((r) => r.etat === 'divergent')
  return (
    <section>
      <h3>Étude et corpus</h3>
      <label className="rayon">Voisins à moins de <b>{rayon} km</b>
        <input type="range" min="5" max="100" step="5" value={rayon} onChange={(e) => setRayon(+e.target.value)} /></label>
      {compares ? <p><b className="grand">{n.concordant} / {compares}</b> points de l’étude concordent avec le corpus voisin.</p>
        : <p>Aucun point du corpus affiché à cette distance d’un point de l’étude.</p>}
      {n.seul > 0 && <p className="note">{n.seul} points de l’étude sans voisin.</p>}
      {divergents.length > 0 && <>
        <p className="note">Divergents, cerclés sur la carte :</p>
        <ul className="divergents">
          {divergents.map(({ p, voisins }) => (
            <li key={p.lieu + p.source + p.ref}><button onClick={() => aller(p)}><b>{p.lieu}</b> étude {p.v}, corpus{' '}
              {['1', '1/0', '0'].map((v) => [v, voisins.filter((x) => x.q.v === v).length]).filter(([, k]) => k).map(([v, k]) => `${v} (${k})`).join(', ')}
              <small>le plus proche : {voisins[0].q.lieu}, {Math.round(voisins[0].d)} km</small></button></li>
          ))}
        </ul></>}
    </section>
  )
}

function Tableau({ points, aller, biblio }) {
  return (
    <div className="tableau">
      <table>
        <thead><tr><th>Lieu</th><th>Valeur</th><th>Origine</th><th>Formes relevées</th><th>Source</th><th>Remarque</th></tr></thead>
        <tbody>{points.map((p, i) => (
          <tr key={i}><td><button onClick={() => aller(p)}>{lieuComplet(p)}</button></td><td>{p.v}</td><td>{ORIGINES[p.origine]}{groupeDe[p.origine] === 'revoir' && ', à revoir'}</td><td className="api">{p.formes.join(' ; ')}</td><td>{nomSource(p, biblio)}</td><td className="api">{p.note}</td></tr>
        ))}</tbody>
      </table>
    </div>
  )
}

export default function VueTrait({ index, trait, setTrait }) {
  const [mot, setMot] = useAdresse('mot', '')
  const [modeVoulu, setMode] = useAdresse('mode', 'superpose', parmi(Object.keys(MODES)))
  const [vue, setVue] = useVue()
  const [sansValeur, setSansValeur] = useAdresse('sansvaleur', VIDE, ...ensemble(ORDRE))
  const [sansOrigine, setSansOrigine] = useAdresse('sansorigine', VIDE, ...ensemble(Object.keys(ORIGINES)))
  const [sourceVoulue, setSource] = useAdresse('source', '')
  const [contraires, setContraires] = useAdresse('contraires', false, ...oui)
  const [rayon, setRayon] = useAdresse('rayon', 30, entre(5, 100))
  const [tableau, setTableau] = useAdresse('tableau', false, ...oui)
  const [cible, setCible] = useState(null)
  const [lieu, setLieu] = useState('')
  const t = index.traits.find((x) => x.id === trait)
  const fichier = mot && t.mots[mot] ? `${trait}_${mot}` : trait
  const lu = useDonnees([`traits/${fichier}`])?.[0]
  // on garde la carte précédente à l'écran pendant le chargement
  const [d, setD] = useState(null)
  useEffect(() => { if (lu) { setD(lu); setCible(null) } }, [lu])
  function choisir(id) { setMot(''); setSource(''); setLieu(''); setTrait(id) }

  const tous = d?.points ?? AUCUN
  const compte = (cle, ...vs) => tous.filter((p) => vs.includes(p[cle])).length
  const sources = useMemo(() => [...new Set(tous.filter((p) => p.origine !== 'étude').map((p) => p.source))].sort(), [tous])
  const lieux = useMemo(() => [...new Set(tous.map((p) => p.lieu))], [tous])
  const source = sources.includes(sourceVoulue) ? sourceVoulue : ''
  const nEtude = compte('origine', 'étude')
  const comparable = nEtude > 0 && nEtude < tous.length
  const mode = comparable ? modeVoulu : 'superpose'

  const rayonLent = useDeferredValue(rayon)
  const { retenus, visibles } = useMemo(() => {
    const retenus = tous.filter((p) => !sansOrigine.has(p.origine) && (!source || p.source === source || p.origine === 'étude'))
    return { retenus, visibles: retenus.filter((p) => !sansValeur.has(p.v) && (!contraires || p.contraire)) }
  }, [tous, sansOrigine, source, sansValeur, contraires])
  // comparaison et voile suivent les filtres d'origine et de source, pas ceux de valeur
  const jeux = useMemo(() => {
    const couper = (L) => ({ superpose: L, etude: L.filter((p) => p.origine === 'étude'), corpus: L.filter((p) => p.origine !== 'étude') })
    return { points: couper(visibles), couverts: couper(retenus.filter((p) => p.v in NUM)) }
  }, [visibles, retenus])
  const resultat = useMemo(() => comparer(jeux.couverts.etude, jeux.couverts.corpus, rayonLent), [jeux, rayonLent])
  const cernes = useMemo(() => {
    const vus = new Set(visibles)
    return resultat.filter((r) => r.etat === 'divergent' && vus.has(r.p)).map((r) => r.p)
  }, [resultat, visibles])

  const confirmesSeuls = GROUPES.revoir.origines.every((o) => sansOrigine.has(o))
  const presentes = Object.keys(ORIGINES).filter((o) => compte('origine', o))
  const cachees = presentes.filter((o) => sansOrigine.has(o))
  const replies = (source ? 1 : 0) + (contraires ? 1 : 0)
  const filtre = sansValeur.size + sansOrigine.size + replies > 0
  // l'isoglosse n'a que deux versions du corpus : tout, ou sans les valeurs à revoir
  const partiel = sansValeur.size > 0 || replies > 0 || cachees.some((o) => !(confirmesSeuls && groupeDe[o] === 'revoir'))

  const vueCourante = useRef(vue)
  vueCourante.current = vue
  function aller(p) { setVue({ longitude: p.lon, latitude: p.lat, zoom: Math.max(vueCourante.current.zoom, 7.5) }); setCible({ ...p }) }
  function chercherLieu(nom) {
    setLieu(nom)
    const p = tous.find((x) => x.lieu === nom)
    if (p) aller(p)
  }
  const vider = () => { setSansValeur(VIDE); setSansOrigine(VIDE); setSource(''); setContraires(false) }
  function basculerGroupe(origines) {
    const s = new Set(sansOrigine)
    const montrer = origines.some((o) => s.has(o))
    origines.forEach((o) => (montrer ? s.delete(o) : s.add(o)))
    setSansOrigine(s)
  }

  const tracees = { superpose: ['corpus', 'etude'], cote: ['corpus', 'etude'], etude: ['etude'], corpus: ['corpus'] }[mode].filter((k) => (k === 'etude' ? nEtude : nEtude < tous.length))
  // les deux tracés sont toujours montés, dans le même ordre, pour que l'étude reste au-dessus
  const isos = (affiches) => ['corpus', 'etude'].map((k) => ({ id: k, iso: d && affiches.includes(k) ? d.iso[k === 'corpus' && confirmesSeuls ? 'confirme' : k] : SANS_TRACE, couleur: JEUX[k][1] }))
  const cartes = mode === 'cote' ? ['etude', 'corpus'] : [mode]
  const valeurs = ORDRE.filter((v) => compte('v', v))
  const groupes = Object.keys(GROUPES).filter((g) => compte('origine', ...GROUPES[g].origines))

  // longues listes, à ne pas recalculer à chaque image pendant un déplacement de la carte
  const liste = useMemo(() => <ListeTraits traits={index.traits} trait={trait} setTrait={choisir} />, [index, trait])
  const options = useMemo(() => <datalist id="lieux">{lieux.map((l) => <option key={l} value={l} />)}</datalist>, [lieux])
  const lignes = useMemo(() => tableau && <Tableau points={visibles} aller={aller} biblio={index.biblio} />, [tableau, visibles])

  return (
    <main className="vue-trait">
      {liste}
      <div className="centre">
        <div className="titre">
          <h2><code>{t.id}</code> <span className="api">{t.nom}</span></h2>
          <p>{t.type}{t.parent && <>, précise <button className="lien" onClick={() => choisir(t.parent)}>{t.parent}</button></>}
            {t.innovation && t.innovation !== t.nom && <>. <span lang="en" className="api">{t.innovation}</span></>}
            {t.exemple && <>. <span lang="en" className="api">{t.exemple}</span></>}
            {t.propose === 1 && <small> (intitulé français à valider)</small>}</p>
          {t.rappel && <p className="api">{t.rappel}</p>}
          <div className="barre">
            {comparable && (
              <div className="segments" role="group" aria-label="Comparer l’étude et le corpus">
                {Object.entries(MODES).map(([k, n]) => <button key={k} aria-pressed={mode === k} onClick={() => { setMode(k); setCible(null) }}>{n}</button>)}
              </div>
            )}
            {Object.keys(t.mots).length > 0 && (
              <select aria-label="Mot de l’ALF" value={mot} onChange={(e) => setMot(e.target.value)}>
                <option value="">Toutes les sources</option>
                {Object.entries(t.mots).map(([c, titre]) => <option key={c} value={c}>ALF {c}, « {titre} » seul</option>)}
              </select>
            )}
            <button aria-pressed={tableau} onClick={() => setTableau(!tableau)}>Tableau des points</button>
          </div>
        </div>
        <div className={`cartes n${cartes.length}`}>
          {cartes.map((k, i) => (
            <Carte key={i} titre={JEUX[k]?.[0]} trait={t.nom} points={jeux.points[k]} couverts={jeux.couverts[k]} isos={isos(k === 'superpose' ? tracees : [k])}
              cernes={mode === 'superpose' || mode === 'cote' ? cernes : AUCUN} villes={index.villes} biblio={index.biblio} vue={vue} setVue={setVue}
              cible={cible && jeux.points[k].some((p) => p.lieu === cible.lieu && p.v === cible.v && p.source === cible.source && p.ref === cible.ref) ? cible : null}>
              {i === 0 && d && <Legende key={cartes.length} ouverte={cartes.length === 1} {...{ groupes, valeurs, confirmesSeuls, partiel }} isos={tracees} cernes={cernes.length > 0 && mode !== 'etude' && mode !== 'corpus'} />}
            </Carte>
          ))}
        </div>
        {lignes}
      </div>
      <aside className="filtres">
        <section>
          <h3>Filtres <small>{nb(visibles.length)} points sur {nb(tous.length)}</small></h3>
          <input type="search" list="lieux" placeholder="Aller à un lieu" aria-label="Aller à un lieu" value={lieu} onChange={(e) => chercherLieu(e.target.value)} />
          {options}
          <h4>Valeur</h4>
          {valeurs.map((v) => (
            <Case key={v} coche={!sansValeur.has(v)} changer={() => setSansValeur(basculer(sansValeur, v))} n={compte('v', v)}>
              <i className="pastille" style={pastille(v)} /><span><b>{v}</b> {VALEURS[v][2]}</span></Case>
          ))}
          <h4>Origine</h4>
          {groupes.map((g) => {
            const origines = GROUPES[g].origines.filter((o) => presentes.includes(o))
            const absentes = origines.filter((o) => sansOrigine.has(o)).length
            return (
              <Case key={g} coche={!absentes} mixte={absentes > 0 && absentes < origines.length} changer={() => basculerGroupe(GROUPES[g].origines)} n={compte('origine', ...origines)}>
                <Symbole groupe={g} /><span>{GROUPES[g].nom}</span></Case>
            )
          })}
          {filtre && <button className="lien" onClick={vider}>Effacer les filtres</button>}
        </section>
        {comparable && <Comparaison resultat={resultat} rayon={rayon} setRayon={setRayon} aller={aller} />}
        {nEtude < tous.length && (
          <details>
            <summary>Autres filtres{replies > 0 && ` (${replies} en cours)`}</summary>
            <h4>Détail des origines du corpus</h4>
            {presentes.filter((o) => o !== 'étude').map((o) => (
              <Case key={o} coche={!sansOrigine.has(o)} changer={() => setSansOrigine(basculer(sansOrigine, o))} n={compte('origine', o)}>
                <Symbole groupe={groupeDe[o]} /><span>{ORIGINES[o]}{groupeDe[o] === 'revoir' && ', à revoir'}</span></Case>
            ))}
            <h4>Source</h4>
            <select aria-label="Source du corpus" value={source} onChange={(e) => setSource(e.target.value)}>
              <option value="">Toutes les sources du corpus</option>
              {sources.map((s) => <option key={s} value={s}>{s} ({compte('source', s)})</option>)}
            </select>
            {source && index.biblio[source] && <p className="note">{index.biblio[source].ref}</p>}
            <Case coche={contraires} changer={() => setContraires(!contraires)} n={compte('contraire', 1)}><span>Contraires à leur voisinage seulement</span></Case>
          </details>
        )}
        {d?.manque.length > 0 && <details><summary>Non localisés, absents de la carte ({d.manque.length})</summary><p className="note">{d.manque.join(', ')}</p></details>}
      </aside>
    </main>
  )
}

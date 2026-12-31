import { useEffect, useMemo, useState } from 'react'
import { Layer, Map, Marker, NavigationControl, Popup, ScaleControl, Source } from 'react-map-gl/maplibre'
import { VUE, vueInitiale } from './adresse.js'
import { FORMES, GROUPES, groupeDe, lieuComplet, nomSource, pastille, useDonnees, VALEURS } from './donnees.js'

const FOND = import.meta.env.BASE_URL
const STYLE = {
  version: 8,
  sources: {
    pays: { type: 'geojson', data: `${FOND}data/pays.json` },
    departements: { type: 'geojson', data: `${FOND}data/departements.json` },
  },
  layers: [
    { id: 'mer', type: 'background', paint: { 'background-color': '#e6edf2' } },
    { id: 'pays', type: 'fill', source: 'pays', paint: { 'fill-color': '#fbfaf8' } },
    { id: 'departements', type: 'line', source: 'departements', paint: { 'line-color': '#dcd9d2', 'line-width': 0.7 } },
    { id: 'frontieres', type: 'line', source: 'pays', paint: { 'line-color': '#9a9a9a', 'line-width': 0.9 } },
  ],
}
const LIMITES = [[-45, 20], [55, 63]]
const TRAITS = { plein: { l: 2.6 }, tirets: { l: 1.8, d: [3, 2] }, points: { l: 1.1, d: [2, 3] } }
const LIGNE_RONDE = { 'line-join': 'round' }

function icones(carte, valeurs) {
  for (const [g, { forme, creux }] of Object.entries(GROUPES)) for (const [v, couleurs] of Object.entries(valeurs)) {
    const c = document.createElement('canvas')
    c.width = c.height = 48
    const x = c.getContext('2d')
    x.scale(2, 2)
    const trace = new Path2D(FORMES[forme])
    x.lineWidth = creux ? 6 : 3
    x.strokeStyle = x.fillStyle = '#fff'
    x.stroke(trace)
    x.fill(trace)
    for (const moitie of [0, 1]) {
      x.save()
      x.beginPath()
      x.rect(12 * moitie, 0, 12, 24)
      x.clip()
      x.fillStyle = x.strokeStyle = couleurs[moitie]
      x.lineWidth = 3.4
      creux ? x.stroke(trace) : x.fill(trace)
      x.restore()
      if (!couleurs.suite?.[moitie]) continue      // étape suivante d'une série : point central, lisible sans la couleur
      x.beginPath()
      x.arc(couleurs[0] === couleurs[1] ? 12 : 8.5 + 7 * moitie, 12, 2.4, 0, 7)
      x.fillStyle = '#191919'
      x.fill()
    }
    const nom = `${g}|${v}`
    if (!carte.hasImage(nom)) carte.addImage(nom, x.getImageData(0, 0, 48, 48), { pixelRatio: 2 })
  }
}

// Voile sur les pays romans, percé à 90 km autour de chaque point. Projection de Mercator, comme la carte.
const LACUNE = 90
const [O, E, S, N] = [-11, 20, 34.5, 53]
const merc = (lat) => Math.log(Math.tan(Math.PI / 4 + (lat * Math.PI) / 360)) * (180 / Math.PI)
const LARGEUR = 1000
const ECHELLE = LARGEUR / (E - O)
const COINS = [[O, N], [E, N], [E, S], [O, S]]

function voile(pays, points) {
  const c = document.createElement('canvas')
  c.width = LARGEUR
  c.height = Math.round((merc(N) - merc(S)) * ECHELLE)
  const x = c.getContext('2d')
  const px = (lon, lat) => [(lon - O) * ECHELLE, (merc(N) - merc(lat)) * ECHELLE]
  x.fillStyle = 'rgba(92, 100, 112, .26)'
  for (const f of pays.features) if (f.properties.roman) {
    x.beginPath()
    for (const poly of f.geometry.coordinates) for (const anneau of poly) anneau.forEach((p, i) => x[i ? 'lineTo' : 'moveTo'](...px(...p)))
    x.fill('evenodd')
  }
  x.globalCompositeOperation = 'destination-out'
  x.fillStyle = '#000'
  for (const p of points) {
    x.beginPath()
    x.arc(...px(p.lon, p.lat), (LACUNE / 111.2 / Math.cos((p.lat * Math.PI) / 180)) * ECHELLE, 0, 7)
    x.fill()
  }
  return c.toDataURL()
}

function Voile({ points }) {
  const pays = useDonnees(['pays'])?.[0]
  const url = useMemo(() => pays && voile(pays, points), [pays, points])
  return url && (
    <Source id="voile" type="image" url={url} coordinates={COINS}>
      <Layer id="voile" type="raster" beforeId="departements" paint={{ 'raster-fade-duration': 0 }} />
    </Source>
  )
}

const collection = (features) => ({ type: 'FeatureCollection', features })
const point = (p, properties) => ({ type: 'Feature', properties, geometry: { type: 'Point', coordinates: [p.lon, p.lat] } })

function Isoglosse({ id, iso, couleur }) {
  const donnees = useMemo(() => collection(Object.entries(iso).map(([classe, lignes]) => (
    { type: 'Feature', properties: { classe }, geometry: { type: 'MultiLineString', coordinates: lignes } }))), [iso])
  return (
    <Source id={`iso-${id}`} type="geojson" data={donnees}>
      <Layer id={`iso-${id}-lisere`} type="line" layout={LIGNE_RONDE} paint={{ 'line-color': '#fff', 'line-width': 5.5, 'line-opacity': 0.85 }} />
      {Object.entries(TRAITS).map(([classe, { l, d }]) => (
        <Layer key={classe} id={`iso-${id}-${classe}`} type="line" filter={['==', ['get', 'classe'], classe]} layout={LIGNE_RONDE}
          paint={{ 'line-color': couleur, 'line-width': l, ...(d && { 'line-dasharray': d }) }} />
      ))}
    </Source>
  )
}

const aRevoir = (origine) => groupeDe[origine] === 'revoir'

function Fiche({ groupe, trait, biblio, complet, valeurs }) {
  return groupe.map((p, i) => (
    <article className="fiche" key={i}>
      <h4><i style={pastille(p.v, valeurs)} />{lieuComplet(p)}</h4>
      <p className="fiche-trait api">{trait}<small>{valeurs === VALEURS && `${p.v}, `}{valeurs[p.v][2]}{p.contraire ? ', contraire à son voisinage' : ''}</small></p>
      {(p.sources ?? [p]).map((s, n) => {
        const ref = complet && biblio?.[s.source]
        return (
          <div className="fiche-source" key={n}>
            {s.formes.length ? <ul className="fiche-formes api">{s.formes.map((f) => <li key={f}>{f}</li>)}</ul> : <p className="fiche-vide">Aucune forme notée</p>}
            <p className="fiche-ref">{nomSource(s, biblio)}{s.origine !== 'étude' && (aRevoir(s.origine) ? ' (à revoir)' : ' (confirmé)')}</p>
            {complet && s.note && <p className="fiche-ref api">Remarque : {s.note}</p>}
            {ref && <p className="fiche-ref">{ref.ref}{ref.lien && <> <a href={ref.lien} target="_blank" rel="noreferrer">Ouvrir la source</a></>}</p>}
          </div>
        )
      })}
      {complet && p.codes && <p className="fiche-ref">Codage : {p.codes}</p>}
    </article>
  ))
}

/** Carte : points et isoglosses. `vue` et `setVue` viennent du parent, pour synchroniser deux cartes. */
export default function Carte({ titre, trait, points = [], isos, villes, biblio, vue, setVue, cible, cernes, couverts, valeurs = VALEURS, children }) {
  const [pret, setPret] = useState(false)
  const [survol, setSurvol] = useState(null)
  const [fixe, setFixe] = useState(null)
  useEffect(() => { setSurvol(null); setFixe(null) }, [points])
  useEffect(() => { if (cible) setFixe([cible]) }, [cible])

  useEffect(() => { if (pret) icones(pret, valeurs) }, [pret, valeurs])

  const donnees = useMemo(() => collection(points.map((p, i) => point(p, {
    i, icone: `${groupeDe[p.origine]}|${p.v}`, rang: p.v === '?' ? 0 : p.origine === 'étude' ? 3 : p.v === '1/0' ? 2 : 1 }))), [points])
  const anneaux = useMemo(() => collection((cernes ?? []).map((p) => point(p, {}))), [cernes])

  // le point le plus proche du pointeur à moins de 8 px, avec ceux qui partagent son emplacement
  function sousPointeur(e) {
    if (!pret) return null
    const { x, y } = e.point
    const trouves = e.target.queryRenderedFeatures([[x - 8, y - 8], [x + 8, y + 8]], { layers: ['points'] }).map((f) => points[f.properties.i]).filter(Boolean)
    if (!trouves.length) return null
    const ecart = (p) => { const q = e.target.project([p.lon, p.lat]); return Math.hypot(q.x - x, q.y - y) }
    const pres = trouves.reduce((a, b) => (ecart(b) < ecart(a) ? b : a))
    return points.filter((p) => p.lon === pres.lon && p.lat === pres.lat)
  }
  const survoler = (e) => {
    const g = sousPointeur(e)
    if (g?.[0] !== survol?.[0]) setSurvol(g)
  }
  const bulle = fixe ?? survol

  return (
    <div className="carte" role="region" aria-label={titre}>
      <Map {...vue} onMove={(e) => setVue(e.viewState)} mapStyle={STYLE} maxBounds={LIMITES} minZoom={3.5} maxZoom={12}
        dragRotate={false} pitchWithRotate={false} touchPitch={false} attributionControl={false}
        onLoad={(e) => { icones(e.target, valeurs); e.target.touchZoomRotate.disableRotation(); setPret(e.target) }}
        onMouseMove={survoler} onMouseOut={() => setSurvol(null)} onClick={(e) => { setFixe(sousPointeur(e)) }}
        cursor={survol ? 'pointer' : 'grab'}>
        <NavigationControl showCompass={false} position="top-right" />
        <ScaleControl position="bottom-right" />
        {pret && couverts && <Voile points={couverts} />}
        {pret && (
          <Source id="cernes" type="geojson" data={anneaux}>
            <Layer id="cernes" type="circle" paint={{ 'circle-radius': 13, 'circle-color': 'rgba(0,0,0,0)', 'circle-stroke-color': '#191919', 'circle-stroke-width': 2 }} />
          </Source>
        )}
        {pret && (
          <Source id="points" type="geojson" data={donnees}>
            <Layer id="points" type="symbol" layout={{
              'icon-image': ['get', 'icone'], 'icon-allow-overlap': true, 'icon-ignore-placement': true, 'symbol-sort-key': ['get', 'rang'],
              'icon-size': ['interpolate', ['linear'], ['zoom'], 4, 0.26, 6, 0.5, 9, 0.9] }} />
          </Source>
        )}
        {pret && isos.map((i) => <Isoglosse key={i.id} {...i} />)}
        {villes.map(([nom, lat, lon]) => <Marker key={nom} longitude={lon} latitude={lat} anchor="left" className="ville"><span>{nom}</span></Marker>)}
        {bulle && (
          <Popup longitude={bulle[0].lon} latitude={bulle[0].lat} offset={12} maxWidth="340px" closeOnClick={false}
            closeButton={!!fixe} onClose={() => setFixe(null)} className={fixe ? 'fixe' : 'survol'} focusAfterOpen={false}>
            <Fiche groupe={bulle} trait={trait} biblio={biblio} complet={!!fixe} valeurs={valeurs} />
            {!fixe && <p className="aide">Cliquer pour garder la fiche, voir les remarques et la référence</p>}
          </Popup>
        )}
      </Map>
      {titre && <h3 className="carte-titre">{titre}</h3>}
      {!vueInitiale(vue) && <button className="ensemble" onClick={() => setVue(VUE)}>Vue d’ensemble</button>}
      {children}
    </div>
  )
}

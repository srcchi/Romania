import { Component } from 'react'
import { ecrire, parmi, useAdresse } from './adresse.js'
import { useDonnees } from './donnees.js'
import VueTrait from './VueTrait.jsx'
import VueFaisceaux from './VueFaisceaux.jsx'
import VueBilan from './VueBilan.jsx'
import VueFamilles from './VueFamilles.jsx'

const ONGLETS = { familles: 'Cartes fusionnées', trait: 'Carte par trait', faisceaux: 'Faisceaux d’isoglosses', bilan: 'Bilan étude / corpus' }

class Garde extends Component {
  state = {}
  static getDerivedStateFromError(erreur) { return { erreur } }
  render() {
    if (!this.state.erreur) return this.props.children
    return <main className="panne"><h1>Affichage impossible</h1><p>{this.state.erreur.message}</p>
      <p>Si les données manquent, lancer <code>npm run donnees</code> dans <code>web/</code>, puis recharger la page.</p></main>
  }
}

function Atlas() {
  const index = useDonnees(['index'])?.[0]
  const [onglet, setOnglet] = useAdresse('page', 'familles', parmi(Object.keys(ONGLETS)))
  const [trait, setTrait] = useAdresse('trait', 'f003')
  if (!index) return <main className="panne"><p>Chargement…</p></main>
  const ouvrir = (id) => { ecrire('mot', ''); ecrire('source', ''); setTrait(id); setOnglet('trait') }
  const connu = index.traits.some((t) => t.id === trait) ? trait : 'f003'
  return (
    <>
      <header className="entete">
        <h1>Continuum roman</h1>
        <nav>
          {Object.entries(ONGLETS).map(([k, n]) => <button key={k} aria-current={onglet === k ? 'page' : undefined} onClick={() => setOnglet(k)}>{n}</button>)}
        </nav>
      </header>
      {onglet === 'familles' && <VueFamilles index={index} ouvrir={ouvrir} />}
      {onglet === 'trait' && <VueTrait index={index} trait={connu} setTrait={setTrait} />}
      {onglet === 'faisceaux' && <VueFaisceaux index={index} ouvrir={ouvrir} />}
      {onglet === 'bilan' && <VueBilan index={index} ouvrir={ouvrir} />}
      <footer>
        Étude : Boula de Mareüil, Evrard, François et Romano 2025, <a href="https://doi.org/10.5565/rev/isogloss.423">Isogloss 11(3)/8</a>.
        Atlas sonore : <a href="https://atlas.lisn.upsaclay.fr/">LISN</a> (ex-LIMSI), CC BY-NC-SA 4.0. ALF : CartoDialect.
        VerbaAlpina, CC BY-SA 4.0. Lieux : GeoNames, CC BY 4.0. Fonds : Natural Earth ; IGN, INSEE via france-geojson.
      </footer>
    </>
  )
}

export default function App() { return <Garde><Atlas /></Garde> }

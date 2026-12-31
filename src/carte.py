"""Points d'un trait et isoglosse calculée, pour src/exporter_web.py. Lancé seul (python src/carte.py), vérifie le tracé.

Lit    data/brut/etudes_zone.csv, data/produit/matrice_enrichie.csv
       data/produit/alf/*_relecture.csv, si le trait y a une colonne (tri de Sami, relu)
       data/brut/atlas_lus.csv : formes lues dans les textes de l'atlas, validées par Sami
       data/brut/geonames/ et data/brut/fonds/, téléchargés au premier lancement
       (Natural Earth, domaine public ; départements : france-geojson, données IGN et INSEE)

L'isoglosse est une interpolation entre points, jamais une donnée : aucune valeur n'en est tirée.
"""
import csv, json, math, re, urllib.request
from collections import defaultdict
from functools import lru_cache

import numpy as np

from maillage import ALF_CORRIGES, RACINE, choisir, cle, dans_emprise

FONDS = RACINE / "data/brut/fonds"
URL = {"pays": "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_admin_0_countries.geojson",
       "departements": "https://raw.githubusercontent.com/gregoiredavid/france-geojson/master/departements-version-simplifiee.geojson"}
CADRE = (-10, 18.7, 36.5, 51.2)  # longitudes, latitudes
NUM = {"0": 0, "1/0": .5, "1": 1}
PAS, PLEIN, TIRETS, MAX = 5, 30, 90, 250  # km : maille, trait plein, tirets, au-delà pas de tracé
CONTROLES = {"tirage_papanti.csv": "144-163", "tirage_verbaalpina.csv": "164-183", "tirage_revu.csv": "302-311"}
ROMANS = "FRA ESP PRT ITA CHE BEL LUX AND MCO SMR VAT JEY GGY".split()     # pas de tracé ailleurs
RAPPEL = {"f003": "CA latin. 0 = [k] ; 1 = [tʃ], [ʃ], [ts], [s], [θ] ou palatale [c]. ALF : « chanter » et « chat » ; 1/0 quand les deux mots divergent."}
# faisceaux classiques de la dialectologie romane : présentation seulement, ni pondération ni groupes de parlers
FAISCEAUX = [
    ("Autour de la ligne La Spezia-Rimini", {"f051": "Sonorisation des occlusives intervocaliques", "f145": "Dégémination", "f096": "Pluriels en -e, -i au lieu de -s", "f059": "CT latin > [jt]"}),
    ("Gaule du Nord", {"f003": "CA latin palatalisé", "f108": "Infinitif du 1er groupe en -[e]", "f008": "Chute de S implosif", "f066": "E long latin > [wɛ]"}),
    ("De la Gaule à l'Italie du Nord", {"f033": "U long latin > [y]", "f056": "Voyelles nasales", "f088": "Chute des voyelles finales autres que -a", "f078": "Pronom sujet exprimé"}),
    ("Gascogne, Pyrénées et péninsule Ibérique", {"f010": "F latin > [h]", "f053": "Bétacisme, V > [b]", "f057": "Chute de N intervocalique", "f058": "Chute de N final"}),
]
LIGNES = ["#2a78d6", "#eb6834", "#1baf7a", "#4a3aa7"]
VILLES = {"Bordeaux": (44.84, -.58), "Toulouse": (43.6, 1.44), "Limoges": (45.83, 1.26), "Lyon": (45.76, 4.84),
          "Marseille": (43.3, 5.37), "Genève": (46.2, 6.15), "Paris": (48.86, 2.35), "Nancy": (48.69, 6.18), "Lille": (50.63, 3.06),
          "Caen": (49.18, -.37), "Nantes": (47.22, -1.55), "Dijon": (47.32, 5.04), "Turin": (45.07, 7.69), "Milan": (45.46, 9.19),
          "Gênes": (44.41, 8.93), "Venise": (45.44, 12.33), "Barcelone": (41.39, 2.17), "Valence": (39.47, -.38), "Saragosse": (41.65, -.88)}


def xy(lat, lon):
    return (lon - CADRE[0]) * 111.2 * math.cos(math.radians(44)), (CADRE[3] - lat) * 111.2


def fond(nom):
    """Télécharge le fond au premier lancement."""
    f = FONDS / f"{nom}.geojson"
    if not f.exists():
        FONDS.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(URL[nom], f.with_suffix(".part"))
        f.with_suffix(".part").replace(f)


@lru_cache(None)
def lire(chemin):
    """Table gardée en mémoire : l'export prépare 230 cartes d'après les mêmes fichiers."""
    with open(RACINE / chemin, encoding="utf-8-sig") as f: return list(csv.DictReader(f))


def aveugle():
    """Lignes tirées pour un contrôle dont l'export de Sami n'est pas encore arrivé."""
    return {(r["lieu"], r["trait"], r["source"]) for f, lot in CONTROLES.items()
            if not any((RACINE / d / f"relecture_{lot}.csv").exists() for d in ("data/brut/controle", "data/produit/controle"))
            for r in lire(f"data/brut/controle/{f}")}


def points(trait, noms, etude, carte=""):
    """Points localisés {lieu, valeur, x, y, texte...} et lieux non localisés. carte : un seul mot de l'ALF, sans autre source."""
    pts, manque, masques = [], [], aveugle()
    def ajoute(lieu, v, lat, lon, origine, detail):
        x, y = xy(lat, lon)
        pts.append(dict(lieu=lieu, v=v, x=x, y=y, origine=origine, detail=detail))
    for r in lire("data/brut/etudes_zone.csv"):
        if r["trait"] != trait: continue
        cand = [c for c in noms[cle(r["lieu"])] if dans_emprise(c, re.match(r"\w+", r["source"])[0])]
        if not cand: manque.append(f"{r['lieu']} ({r['valeur']})"); continue
        m, homonyme = choisir(cand)
        if (r["lieu"], trait, r["source"]) in masques:
            ajoute(r["lieu"], "?", m[1], m[2], "à revoir", r["source"] + " ; relecture à l'aveugle en cours, valeur masquée")
            continue
        ajoute(r["lieu"], r["valeur"], m[1], m[2], "confirmé" if "confirmé par Sami" in r["statut"] else "à revoir",
               " ; ".join(filter(None, (r["source"], r["note"], "homonyme possible, place à vérifier" if homonyme else ""))))
    L = list(csv.reader(open(RACINE / "data/produit/matrice_enrichie.csv", encoding="utf-8-sig")))
    ligne = next((l for l in L[4:] if l[0] == trait), None)
    for i, v in enumerate(ligne[3:] if ligne else []):
        if v not in NUM: continue
        dialecte, nom, lon, lat = (l[i + 3] for l in (L[2], L[1], L[3], L[4]))
        if i in etude: ajoute(nom, v, *etude[i][1:3], "étude", f"Boula de Mareüil et al. 2025, {dialecte}")
        elif lat: ajoute(nom, v, float(lat), float(lon), "texte", f"point pilote codé sur la fable, {dialecte}")
        else: manque.append(f"{nom} ({v})")
    alf = {str(p["spIdentifier"]): p for p in json.loads((RACINE / "data/brut/alf/points.json").read_text(encoding="utf-8"))}
    formes = defaultdict(list)      # point ALF -> formes de toutes les cartes lues
    for f in sorted((RACINE / "data/produit/alf").glob("*_relecture.csv")):
        for r in lire(f.relative_to(RACINE)):
            if trait in r and r["valeur_proposee"] not in ("", "Ø", "autre mot") and r[trait] != "so" and carte in ("", r["carte"]): formes[r["point_propose"]].append(r)
    for n, rr in formes.items():
        q, vs = alf[n], {r[trait] for r in rr if r[trait] in NUM}
        gris = not vs or any(r[trait] not in NUM and not r.get("lecteur") for r in rr)      # tri de Sami non tranché : on attend
        lat, lon = ALF_CORRIGES.get(n) or (float(q["latitude"]), float(q["longitude"]))
        ajoute(q["placeName"], "?" if gris else vs.pop() if len(vs) == 1 else "1/0", lat, lon,
               "ALF" if any(r.get("lecteur") != "Claude" for r in rr) else "ALF proposé",
               f"ALF, point {n}\n" + "\n".join(f"{r['titre'].lower()} [{r['valeur_proposee']}]{' (lecture de Claude, à valider)' if r.get('lecteur') == 'Claude' else ''} {r['motif']}" for r in rr))
    for r in lire("data/brut/atlas_lus.csv"):
        if r["trait"] == trait: ajoute(r["lieu"], r["valeur"], float(r["lat"]), float(r["lon"]), "atlas", " ; ".join(filter(None, (f"{r['source']} : {r['formes']}", r["note"]))))
    return ([p for p in pts if p["origine"].startswith("ALF")], []) if carte else (pts, manque)


def surface(P, V, X, Y):
    """Moyenne des valeurs pondérée par l'inverse de la distance puissance 4, lissée sur 8 km."""
    dx, dy = X[..., None] - P[:, 0], Y[..., None] - P[:, 1]
    w = dx * dx + dy * dy + 64.
    w = 1 / (w * w)
    return (w * V).sum(-1) / w.sum(-1)


MAILLES = {}        # masque, calculé une fois par processus


def isoglosse(P, V, terre=None):
    """Segments où la surface passe par 0,5 (marching squares), avec la distance au plus éloigné des deux camps.
    terre : masque au km [y, x] ; ailleurs, rien n'est calculé."""
    xs, ys = np.arange(0, xy(0, CADRE[1])[0], PAS), np.arange(0, xy(CADRE[2], 0)[1], PAS)
    utile = np.ones((len(ys), len(xs)), bool)
    if terre is not None:       # mailles à moins de deux pas d'une terre, pour que la côte soit complète
        if id(terre) not in MAILLES:
            MAILLES[id(terre)] = np.array([[terre[max(0, int(y) - 2 * PAS):int(y) + 2 * PAS, max(0, int(x) - 2 * PAS):int(x) + 2 * PAS].any() for x in xs] for y in ys])
        utile = MAILLES[id(terre)]
    dx2 = ((xs[:, None] - P[:, 0]) ** 2 + 64.).astype(np.float32)     # même calcul que surface(), ligne par ligne : cinq fois plus rapide
    py, V32 = P[:, 1].astype(np.float32), V.astype(np.float32)
    Z = np.full(utile.shape, np.nan)
    for i, y in enumerate(ys):
        if not utile[i].any(): continue
        w = dx2[utile[i]] + (np.float32(y) - py) ** 2
        w = 1 / (w * w)
        Z[i, utile[i]] = w @ V32 / w.sum(-1) - .5 + 1e-9
    non, oui = P[V <= .5], P[V >= .5]
    if not len(non) or not len(oui): return []
    seg = []
    coins = sum((Z > 0)[a:len(ys) - 1 + a, b:len(xs) - 1 + b].astype(int) for a in (0, 1) for b in (0, 1))
    connus = sum(np.isfinite(Z)[a:len(ys) - 1 + a, b:len(xs) - 1 + b].astype(int) for a in (0, 1) for b in (0, 1))
    for i, j in zip(*np.where((coins > 0) & (coins < 4) & (connus == 4))):
        c = [(xs[j], ys[i], Z[i, j]), (xs[j + 1], ys[i], Z[i, j + 1]), (xs[j + 1], ys[i + 1], Z[i + 1, j + 1]), (xs[j], ys[i + 1], Z[i + 1, j])]
        t = [(a[0] + (b[0] - a[0]) * a[2] / (a[2] - b[2]), a[1] + (b[1] - a[1]) * a[2] / (a[2] - b[2]))
             for a, b in zip(c, c[1:] + c[:1]) if (a[2] > 0) != (b[2] > 0)]
        for a, b in zip(t[::2], t[1::2]):
            d = max(np.hypot(*(q - a).T).min() for q in (non, oui))
            if d <= MAX: seg.append((a, b, d))
    return seg


if __name__ == "__main__":
    # deux colonnes de points opposés : la limite doit passer au milieu, à x = 100
    essai = isoglosse(np.array([(80., y) for y in range(0, 200, 10)] + [(120., y) for y in range(0, 200, 10)]), np.array([0.] * 20 + [1.] * 20))
    assert essai and all(abs(a[0] - 100) < 1 for a, _, d in essai if a[1] < 200)
    print("isoglosse vérifiée")

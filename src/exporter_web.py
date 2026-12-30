"""Exporte les données de l'application web (web/) : un JSON par trait, un index, un fond de carte.

Usage, depuis la racine du projet :  python src/exporter_web.py            tous les traits (environ 2 min 30)
                                     python src/exporter_web.py f003 f008  ces traits seulement, index inchangé

Reprend les points et l'isoglosse de src/carte.py. Noms des traits ajoutés : data/brut/traits_ajoutes.csv ;
intitulés français de ceux de l'étude : data/brut/traits_francais.csv, l'original anglais reste affiché.
Écrit  web/public/data/ (hors git). Une valeur en cours de relecture à l'aveugle est exportée sans sa valeur.
"""
import csv, json, math, re, sys
from collections import Counter, defaultdict
from multiprocessing import Pool

import numpy as np

import carte
import familles
from carte import CADRE, FAISCEAUX, FONDS, LIGNES, NUM, PLEIN, RAPPEL, ROMANS, TIRETS, VILLES, xy
from maillage import RACINE, charger_geonames, localiser_etude

SORTIE = RACINE / "web/public/data"
CONTROLES = {"tirage_papanti.csv": "144-163", "tirage_verbaalpina.csv": "164-183"}
A_REVOIR = ("à revoir", "ALF proposé", "texte")      # points pilotes : codés par règles, non relus
TYPES = {"RSC": "Changement phonétique régulier", "ISC": "Changement phonétique irrégulier", "Morph": "Morphologie",
         "Lex": "Lexique", "Synt": "Syntaxe", "Phras/Phon": "Phonétique de phrase"}


def lire(chemin):
    return list(csv.DictReader(open(RACINE / chemin, encoding="utf-8-sig")))


def lonlat(x, y):
    """Inverse de carte.xy."""
    return round(x / (111.2 * math.cos(math.radians(44))) + CADRE[0], 4), round(CADRE[3] - y / 111.2, 4)


def aveugle():
    """Lignes tirées pour un contrôle dont l'export de Sami n'est pas encore arrivé."""
    return {(r["lieu"], r["trait"], r["source"]) for f, lot in CONTROLES.items()
            if not any((RACINE / d / f"relecture_{lot}.csv").exists() for d in ("data/brut/controle", "data/produit/controle"))
            for r in lire(f"data/brut/controle/{f}")}


def terre():
    """Masque des pays romans au km près, [y, x] : l'isoglosse n'est pas tracée en mer ni ailleurs."""
    larg, haut = (math.ceil(v) for v in xy(CADRE[2], CADRE[1]))
    inversions = np.zeros((haut, larg + 1), np.int32)
    for o in json.loads((FONDS / "pays.geojson").read_text(encoding="utf-8"))["features"]:
        if o["properties"]["ADM0_A3"] not in ROMANS: continue
        g = o["geometry"]
        for poly in g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]:
            for anneau in poly:
                P = [xy(p[1], p[0]) for p in anneau]
                for (x0, y0), (x1, y1) in zip(P, P[1:]):
                    bas, sup = sorted((y0, y1))
                    for l in range(max(0, math.ceil(bas - .5)), min(haut, math.ceil(sup - .5))):
                        x = x0 + (l + .5 - y0) * (x1 - x0) / (y1 - y0)
                        inversions[l, min(larg, max(0, math.ceil(x - .5)))] += 1
    return inversions.cumsum(1)[:, :larg] % 2 == 1


def relier(segments):
    """Segments bout à bout -> lignes continues, pour que les tirets soient réguliers."""
    S = [tuple((round(p[0], 2), round(p[1], 2)) for p in s) for s in segments]
    voisins, libres, lignes = defaultdict(list), set(range(len(S))), []
    for i, s in enumerate(S):
        for p in s: voisins[p].append(i)
    while libres:
        ligne = list(S[libres.pop()])
        for _ in range(2):      # prolonge un bout, puis l'autre
            while (i := next((i for i in voisins[ligne[-1]] if i in libres), None)) is not None:
                libres.discard(i)
                ligne.append(S[i][1] if S[i][0] == ligne[-1] else S[i][0])
            ligne.reverse()
        lignes.append(ligne)
    return lignes


def trace(pts, masque):
    pts = [p for p in pts if p["v"] in NUM]
    if not pts: return {}
    seg = carte.isoglosse(np.array([(p["x"], p["y"]) for p in pts]), np.array([NUM[p["v"]] for p in pts]), masque)
    classes = defaultdict(list)
    for a, b, d in seg:
        x, y = int((a[0] + b[0]) / 2), int((a[1] + b[1]) / 2)
        if y < masque.shape[0] and x < masque.shape[1] and masque[y, x]:
            classes["plein" if d <= PLEIN else "tirets" if d <= TIRETS else "points"].append((a, b))
    return {k: [[lonlat(*p) for p in l] for l in relier(s)] for k, s in classes.items()}


def source(p):
    if p["origine"] == "étude": return "Étude 2025"
    if p["origine"] == "texte": return "Points pilotes"
    if p["origine"] == "atlas": return "Atlas sonore"
    return re.match(r"\w+", p["detail"])[0]


def exporter(cle):
    trait, _, mot = cle.partition("_")
    pts, manque = carte.points(trait, NOMS, ETUDE, mot)
    for p in pts:
        if any(p["lieu"] == l and trait == t and p["detail"].split(" ; ")[0] == s for l, t, s in AVEUGLE):
            p.update(v="?", detail=p["detail"].split(" ; ")[0] + " ; relecture à l'aveugle en cours, valeur masquée")
    pts.sort(key=lambda p: carte.cle(p["lieu"]))
    sures = [p for p in pts if p["v"] in NUM]
    if sures:
        P, V = np.array([(p["x"], p["y"]) for p in sures]), np.array([NUM[p["v"]] for p in sures])
        for p, v, s in zip(sures, V, carte.surface(P, V, P[:, 0], P[:, 1])): p["contraire"] = bool(abs(v - s) > .5)
    corpus = [p for p in pts if p["origine"] != "étude"]
    jeux = {"tout": pts, "etude": [p for p in pts if p["origine"] == "étude"], "corpus": corpus,
            "confirme": [p for p in corpus if p["origine"] not in A_REVOIR]}
    points = []
    for p in pts:
        lon, lat = lonlat(p["x"], p["y"])
        points.append(dict(lieu=p["lieu"], v=p["v"], lon=lon, lat=lat, origine=p["origine"], source=source(p),
                           detail=p["detail"], contraire=int(p.get("contraire", 0))))
    iso = {k: trace(j, MASQUE) for k, j in jeux.items()}
    (SORTIE / "traits" / f"{cle}.json").write_text(json.dumps(dict(
        id=cle, points=points, iso=iso, manque=manque), ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return cle, (points, iso["tout"])


def preparer():
    global NOMS, ETUDE, MASQUE, AVEUGLE
    NOMS, _ = charger_geonames()
    ETUDE, MASQUE, AVEUGLE = localiser_etude(NOMS)[0], terre(), aveugle()


def fusionner(famille, faits):
    """Une carte par famille de traits : à chaque emplacement, les aboutissements déduits de l'ensemble des traits."""
    rubrique, titre, exemple, _, _, isos = familles.FAMILLES[famille]
    lieux = defaultdict(lambda: defaultdict(list))
    for t in familles.traits(famille):
        for p in faits.get(t, ((), {}))[0]:
            if p["v"] in NUM: lieux[p["lon"], p["lat"]][t].append(p)
    points = []
    for (lon, lat), T in lieux.items():
        v = {t: P[0]["v"] if len({p["v"] for p in P}) == 1 else "1/0" for t, P in T.items()}
        if not (a := familles.classer(famille, v)): continue
        P = [p for ps in T.values() for p in ps]
        notes = dict.fromkeys(p["detail"] for p in P)       # le même mot sert souvent à plusieurs traits
        points.append(dict(lieu=P[0]["lieu"], lon=lon, lat=lat, v=a, source=P[0]["source"], traits=v,
                           origine=next((o for o in ("étude", "confirmé", "ALF", "atlas") if any(p["origine"] == o for p in P)), P[0]["origine"]), detail="\n".join(list(notes)[:4])))
    (SORTIE / "familles" / f"{famille}.json").write_text(json.dumps(dict(points=points, isos=[dict(id=t, nom=n, iso=faits[t][1]) for t, n in isos if t in faits]),
                                                                    ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    compte = Counter(a for p in points for a in p["v"])
    return dict(id=famille, rubrique=rubrique, titre=titre, exemple=exemple, total=len(points), traits=familles.traits(famille),
                aboutissements=[dict(nom=a, couleur=c, suite=int(s), n=compte[a]) for a, (c, s) in familles.legende(famille).items() if compte[a]])


def fond():
    """Pays et départements touchant le cadre, coordonnées arrondies au millième."""
    for nom in ("pays", "departements"):
        carte.fond(nom)     # télécharge au premier lancement
        objets = []
        for o in json.loads((FONDS / f"{nom}.geojson").read_text(encoding="utf-8"))["features"]:
            g = o["geometry"]
            polys = [p for p in (g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]])
                     if max(c[0] for c in p[0]) >= CADRE[0] - 5 and min(c[0] for c in p[0]) <= CADRE[1] + 5
                     and max(c[1] for c in p[0]) >= CADRE[2] - 4 and min(c[1] for c in p[0]) <= CADRE[3] + 4]
            if polys:
                objets.append({"type": "Feature", "properties": {"roman": o["properties"].get("ADM0_A3") in ROMANS}, "geometry": {"type": "MultiPolygon",
                    "coordinates": [[[[round(c[0], 3), round(c[1], 3)] for c in a] for a in p] for p in polys]}})
        (SORTIE / f"{nom}.json").write_text(json.dumps({"type": "FeatureCollection", "features": objets}, separators=(",", ":")), encoding="utf-8")


def bibliographie():
    B = {}
    for abr, ref in re.findall(r"^\| (\w+) \| (.+) \|$", (RACINE / "BIBLIOGRAPHIE.md").read_text(encoding="utf-8"), re.M):
        if abr == "Abréviation": continue
        lien = re.search(r"\]\((https?://[^)]+)\)", ref)
        B[abr] = dict(ref=re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", ref).replace("*", "").removesuffix(". Points des Alpes et de leurs marges seulement"), lien=lien and lien[1])
    return B


def main():
    ajoutes = {r["id"]: r for r in lire("data/brut/traits_ajoutes.csv")}
    codes = {r["trait"] for r in lire("data/brut/etudes_zone.csv")}
    etude = lire("data/produit/traits.csv")
    sans_nom = codes - set(ajoutes) - {r["id"] for r in etude}
    if sans_nom: raise SystemExit(f"À nommer dans data/brut/traits_ajoutes.csv : {', '.join(sorted(sans_nom))}")
    titres = {r["id"]: r for r in lire("data/brut/traits_francais.csv")}
    francais = {t: r["nom"] for t, r in titres.items()} | {t: n for _, traits in FAISCEAUX for t, n in traits.items()}
    traits = []
    for r in etude:
        exemples = [x for x in dict.fromkeys(r["contexte"].split(" | ")) if x not in ("TRUE", "FALSE", r["innovation"])]
        traits.append(dict(id=r["id"], nom=francais.get(r["id"], r["innovation"]), innovation=r["innovation"],
                           propose=int(titres.get(r["id"], {}).get("statut") == "proposé par Claude"), type=TYPES[r["type"]],
                           exemple=exemples[0] if exemples else "", rappel=RAPPEL.get(r["id"], "")))
    traits += [dict(id=t, nom=a["nom"], type="Trait ajouté", parent=a["parent"]) for t, a in ajoutes.items() if t in codes]
    mots = defaultdict(dict)        # trait -> {carte de l'ALF: titre}, si plusieurs cartes le portent
    for f in sorted((RACINE / "data/produit/alf").glob("*_relecture.csv")):
        R = lire(f.relative_to(RACINE))
        for t in R[0].keys() & {x["id"] for x in traits}: mots[t][R[0]["carte"]] = R[0]["titre"].lower()
    mots = {t: m for t, m in mots.items() if len(m) > 1}

    for d in ("traits", "familles"): (SORTIE / d).mkdir(parents=True, exist_ok=True)
    fond()
    cles = sys.argv[1:] or [t["id"] for t in traits] + [f"{t}_{c}" for t, m in mots.items() for c in m]
    with Pool(6, preparer) as pool: faits = dict(pool.imap_unordered(exporter, cles))
    if not sys.argv[1:]:
        for t in traits:
            o = Counter("etude" if p["origine"] == "étude" else "revoir" if p["origine"] in A_REVOIR else "confirme" for p in faits[t["id"]][0])
            t.update(etude=o["etude"], confirme=o["confirme"], revoir=o["revoir"], mots=mots.get(t["id"], {}))
        # une ligne par point, pour le bilan : longitude, latitude, valeur, 0 étude, 1 corpus confirmé, 2 corpus à revoir
        tout = {t["id"]: [[p["lon"], p["lat"], p["v"], 0 if p["origine"] == "étude" else 2 if p["origine"] in A_REVOIR else 1]
                          for p in faits[t["id"]][0] if p["v"] in NUM] for t in traits}
        for nom, d in (("tout", tout), ("index", dict(
                traits=traits, familles=[fusionner(f, faits) for f in familles.FAMILLES], villes=[[n, *c] for n, c in VILLES.items()], biblio=bibliographie(),
                faisceaux=[dict(titre=n, traits=[dict(id=t, nom=x, couleur=c) for (t, x), c in zip(T.items(), LIGNES)]) for n, T in FAISCEAUX]))):
            (SORTIE / f"{nom}.json").write_text(json.dumps(d, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"{len(faits)} cartes, {sum(len(p) for p, _ in faits.values())} points -> {SORTIE.relative_to(RACINE)}")


if __name__ == "__main__":
    # un carré : quatre segments en désordre donnent une seule ligne fermée
    essai = relier([((0, 0), (1, 0)), ((1, 1), (0, 1)), ((1, 0), (1, 1)), ((0, 0), (0, 1))])
    assert len(essai) == 1 and len(essai[0]) == 5 and essai[0][0] == essai[0][-1]
    main()

"""Code f091 (négation postverbale) d'après les phrases négatives de l'ALF et de l'AIS dépouillées par Pescarini (2022).

Usage, depuis la racine :  python src/negation.py            compte, compare à l'étude, n'écrit rien
                           python src/negation.py --ecrire   remplace ses propres lignes encore « à revoir » dans etudes_zone.csv

Lit data/brut/negation/pescarini_2022.csv (Zenodo 5820466, CC BY-NC-SA). NEG1 = marque préverbale, NEG2 = marque postverbale.
f091 = 1 si la phrase a une marque postverbale, avec ou sans « ne » : c'est ainsi que l'étude code Najac, Sanary, Pomaretto ou Lugano.
Phrases à indéfini négatif (plus, jamais, rien, personne, ni) et réponses incomplètes écartées.
"""
import csv, io, json, re, sys
from collections import Counter, defaultdict

from maillage import ALF_CORRIGES, EMPRISES, RACINE, charger_geonames, choisir, cle, dans_emprise, km, localiser_etude, xyz
from tppsr import STATUT, ZONE, valeur
from verbaalpina import AJOUTS, nommer

FICHIER = RACINE / "data/brut/negation/pescarini_2022.csv"


def lire():
    """{(atlas, point): Counter(NEG1 + NEG2)}, {(atlas, point): (lat, lon)}"""
    N, XY = defaultdict(Counter), {}
    for r in csv.DictReader(io.StringIO(FICHIER.read_bytes().decode("mac_roman")), delimiter=";"):
        p = r["primary.source"], r["DatapointID"]
        XY[p] = tuple(float(r[c].replace(",", ".")) for c in "YX")
        if r["NPI.type"] == "no.NPI" and {r["NEG1"], r["NEG2"]} <= {"0", "1"} and "1" in r["NEG1"] + r["NEG2"]: N[p][r["NEG1"] + r["NEG2"]] += 1
    return N, XY


def lieux(XY, lignes, noms):
    """{(atlas, point): lieu}, lieux ajoutés. Reprend le nom déjà donné au même point d'atlas, sinon le nom de l'ALF ou de l'index de NavigAIS, sinon la localité la plus proche"""
    connus = {tuple(r["source"].split(" pt ")): r["lieu"] for r in lignes if r["source"].startswith(("ALF pt ", "AIS pt "))}
    alf = {str(p["spIdentifier"]): p for p in json.loads((RACINE / "data/brut/alf/points.json").read_text(encoding="utf-8"))}
    habites = [(xyz(*r[1:3]), r[6]) for r in {r[1:3]: r for v in noms.values() for r in v if r[3] == "P" and r[4] > 0 and r[0] in ("IT", "CH")}.values()]
    ais = {r["point"]: r["localite"] for r in csv.DictReader(open(FICHIER.parent / "ais_localites.csv", encoding="utf-8"))}     # index de NavigAIS
    P, proches, exacts, ajouts = {}, {}, {}, {}
    for p, c in XY.items():
        if p in connus: continue
        if p[0] == "ALF":
            if q := alf.get(p[1]): c = ALF_CORRIGES.get(p[1]) or (float(q["latitude"]), float(q["longitude"]))
            P[p] = (q["placeName"] if q else "sans nom"), *c
        elif p[1] in ais:
            exacts[p] = f"{ais[p[1]]}, AIS {p[1]}"
            ajouts[exacts[p]] = *c, "IT"
        else:
            proches[p] = f"{min(habites, key=lambda h: km(h[0], xyz(*c)))[1]}, AIS {p[1]}"
            ajouts[proches[p]] = *c, "IT"
    EMPRISES["ALF"] = EMPRISES["Neg22"]        # nommer cherche dans l'emprise de l'atlas, ici toute la France romane
    nom, neufs = nommer(P, noms)
    nom = {p: n for p, n in (connus | proches | exacts | nom).items() if p in XY}
    sources = defaultdict(set)
    for r in lignes: sources[r["lieu"]].add(re.match(r"\w+", r["source"])[0])
    for p, n in nom.items():                   # nom pris ailleurs par un homonyme : on ajoute le numéro
        ici = P[p][1:] if p in P else XY[p]
        loin = lambda c, d: c and km(xyz(*min(c, key=lambda r: km(xyz(*r[1:3]), xyz(*ici)))[1:3]), xyz(*ici)) > d
        ou = [r for r in noms[cle(n)] if dans_emprise(r, "Neg22")]
        if ", A" not in n and (loin([choisir(ou)[0]] if ou else [], 8) or p in P and any(loin([r for r in noms[cle(n)] if dans_emprise(r, s)], 15) for s in sources.get(n, ()))):
            nom[p] = f"{n}, {p[0]} {p[1]}"; neufs[nom[p]] = *ici, "FR"
    return nom, ajouts | neufs, set(proches)


def main():
    lignes = list(csv.DictReader(open(ZONE, encoding="utf-8-sig", newline="")))
    N, XY = lire(); noms, _ = charger_geonames()
    garde = [r for r in lignes if not (r["source"].startswith("Neg22 ") and r["statut"] == STATUT)]
    nom, ajouts, proches = lieux(XY, garde, noms)
    neuf, V = [], {}
    for p, c in N.items():
        n1, n0 = c["01"] + c["11"], c["10"]
        if n1 + n0 < 2: continue              # une seule phrase ne suffit pas
        V[p] = valeur(n1, n0)
        note = f"ne… pas {c['11']}, pas seul {c['01']}, ne seul {c['10']} phrases" + (" ; localité la plus proche du point, nom absent de la source" if p in proches else "")
        neuf.append(dict(lieu=nom[p], trait="f091", valeur=V[p], source=f"Neg22 {p[0]} pt {p[1]}", statut=STATUT, note=note))
    print(len(neuf), "valeurs", {a: dict(Counter(v for p, v in V.items() if p[0] == a)) for a in ("ALF", "AIS")}, len(ajouts), "lieux ajoutés")
    L = list(csv.reader(open(RACINE / "data/brut/matrice_etude.csv", encoding="utf-8-sig")))
    f = next(x for x in L if "f091" in x)
    for col, m in localiser_etude(noms)[0].items():
        d, p = min((km(xyz(*XY[p]), xyz(*m[1:3])), p) for p in V)
        if d < 25: print(f"  {'ok   ' if V[p] == f[col + 9] else 'ÉCART'} {m[6]} {f[col + 9]} / {p[0]} {p[1]} ({d:.0f} km) {V[p]} {dict(N[p])}")
    if "--ecrire" in sys.argv:
        caducs = {r["lieu"] for r in lignes} - {r["lieu"] for r in garde + neuf}      # renommés depuis le dernier passage
        anciens = {r["lieu"]: (r["lat"], r["lon"], r["pays"]) for r in csv.DictReader(open(AJOUTS, encoding="utf-8")) if r["lieu"] not in caducs}
        with open(AJOUTS, "w", encoding="utf-8", newline="") as g:
            w = csv.writer(g, lineterminator="\n"); w.writerow(["lieu", "lat", "lon", "pays"]); w.writerows([k, *v] for k, v in sorted((anciens | ajouts).items()))
        with open(ZONE, "w", encoding="utf-8-sig", newline="") as g:
            w = csv.DictWriter(g, list(lignes[0]), lineterminator="\r\n"); w.writeheader(); w.writerows(garde + neuf)


if __name__ == "__main__":
    main()

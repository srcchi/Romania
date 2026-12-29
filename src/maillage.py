"""Mesure le maillage géographique : écart entre points codés et couverture du territoire.

Usage, depuis la racine du projet :  python src/maillage.py

Lit    data/brut/etudes_zone.csv, data/brut/matrice_etude.csv
       data/brut/geonames/*.zip, téléchargés au premier lancement (GeoNames, CC BY 4.0, environ 18 Mo)
Écrit  rien : les résultats, les lieux non localisés et les homonymes s'affichent.

Un lieu est cherché par son nom dans l'emprise de sa source (EMPRISES). Une nouvelle source doit y être ajoutée.
"""
import csv, math, re, statistics, unicodedata, urllib.request, zipfile
from collections import defaultdict
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
GEO = RACINE / "data/brut/geonames"
PAYS = {"France": "FR", "Belgium": "BE", "Switzerland": "CH", "Spain": "ES", "Italy": "IT", "Andorre": "AD"}

# source : pays, latitudes min et max, longitudes min et max
CROISSANT = ("FR", 45.6, 47, 0, 4)
EMPRISES = {
    "Q21": CROISSANT, "QGB23": CROISSANT, "B21": CROISSANT, "G20": CROISSANT, "Q97": CROISSANT,
    "C76": ("FR", 44.8, 46.2, 0, 2), "L": ("FR", 45, 46, 1, 2),
    "D38": ("FR", 44.6, 46.6, 2, 4.6), "D06": ("FR", 44.8, 46.3, 2.2, 4),
    "R20": ("FR", 44.8, 46.2, 2.4, 3.7), "R77": ("FR", 45.1, 45.5, 2.3, 2.8),
    "M16": ("FR", 44.7, 45.6, 4.6, 5.6), "G22": ("FR", 44.8, 45.4, 4.3, 5),
    "Cl83": ("FR", 44.8, 45.2, 4.4, 5), "Bo73": ("FR", 44.6, 44.9, 5.2, 5.6),
    "ChR77": ("FR", 44.2, 45.1, 6.2, 7.1), "DG22": ("FR", 43.6, 44.3, 6.7, 7.6),
    "Fl13": ("FR", 42.4, 45.2, -1.8, 2.2), "Le80": ("FR", 42.8, 43.7, -1, .1),
    "Ay79": ("FR", 44.2, 44.5, 2.4, 2.8), "Sal12": ("FR", 42.3, 43.3, 2.2, 3.2),
    "GrRo": ("FR", 42.3, 42.9, 1.8, 3.2), "GrOc": ("ES AD FR", 40.4, 43, -.5, 2.2),
    "GrOr": ("ES", 40.9, 42.6, .6, 3.4), "GrVa": ("ES", 38, 40.6, -1, .7),
    "TPPSR": ("CH FR", 45.8, 47.6, 5.8, 7.7), "Gil81": ("CH", 45.9, 46.5, 6.8, 7.8),
    "Ku35": ("FR", 45, 45.5, 6.2, 7.1), "Ad81": ("FR", 47.7, 49.6, 5, 7.4), "Gue99": ("FR", 48.7, 49.5, -1.3, .5),
    "Sch03": ("IT FR", 43.7, 46, 6.8, 9.2), "Nic29": ("IT", 45.9, 46.3, 8, 8.5),
    "Bert05": ("IT", 44.4, 44.8, 10.7, 11.1), "Gar10": ("IT CH", 45.5, 47.1, 8.5, 13.7)}
ZONES = {"Croissant": "Q21 QGB23 B21 G20 Q97", "Limousin": "C76 L", "Auvergne": "D38 D06 R20 R77",
         "Vivarais et Drôme": "M16 G22 Cl83 Bo73", "Alpes d'oc et Nice": "ChR77 DG22", "Gascogne": "Fl13 Le80",
         "Corbières et Roussillon": "Sal12 GrRo", "Catalogne et Franja": "GrOc GrOr", "Pays valencien": "GrVa",
         "Suisse romande": "TPPSR Gil81", "Lorraine": "Ad81", "Calvados": "Gue99", "Piémont et Ligurie": "Sch03 Nic29"}
# Homonymes parmi les points de l'étude : département d'après le dialecte de la matrice (poitevin, angevin)
ETUDE_DEP = {"Saint-Pardoux": "79", "Athée": "53"}
DEP_OC = set("03 04 05 06 07 09 11 12 13 15 16 19 23 24 26 30 31 32 33 34 40 43 46 47 48 63 64 65 81 82 83 84 87".split())


def cle(s):
    s = unicodedata.normalize("NFD", re.sub(r"\(.*?\)", "", s.lower().replace("œ", "oe")))
    s = re.sub(r"[-'’.]", " ", "".join(c for c in s if not unicodedata.combining(c)))
    return " ".join(re.sub(r"\bste\b", "sainte", re.sub(r"\bst\b", "saint", s)).split())


def charger_geonames():
    """Index nom -> lieux (pays, lat, lon, classe, population, département), et communes de France."""
    GEO.mkdir(parents=True, exist_ok=True)
    noms, communes = defaultdict(list), []
    for p in PAYS.values():
        z = GEO / f"{p}.zip"
        if not z.exists():
            tmp = z.with_suffix(".part")
            urllib.request.urlretrieve(f"https://download.geonames.org/export/dump/{p}.zip", tmp)
            tmp.replace(z)
        for ligne in zipfile.ZipFile(z).open(f"{p}.txt"):
            f = ligne.decode().rstrip("\n").split("\t")
            if f[6] not in "PA" or f[7] in ("PPLX", "ADM1", "ADM2", "ADM3H", "ADM4H") or (p == "FR" and f[7] == "ADM3"): continue
            r = (p, float(f[4]), float(f[5]), f[6], int(f[14] or 0), f[11], f[1])
            for n in {cle(f[1]), *map(cle, f[3].split(","))}: noms[n].append(r)
            if p == "FR" and f[7] == "ADM4": communes.append(r)
    return noms, communes


def xyz(lat, lon):
    a, b = math.radians(lat), math.radians(lon)
    return math.cos(a) * math.cos(b), math.cos(a) * math.sin(b), math.sin(a)


def km(a, b):
    return 12742 * math.asin(min(1, math.dist(a, b) / 2))


def choisir(cand):
    """Commune plutôt que hameau, puis la plus peuplée. Dit aussi si un homonyme est à plus de 8 km."""
    cand = [r for r in cand if r[3] == "A"] or cand
    m = max(cand, key=lambda r: r[4])
    return m, any(km(xyz(*r[1:3]), xyz(*m[1:3])) > 8 for r in cand)


def dans_emprise(r, source):
    pays, s, n, o, e = EMPRISES[source]
    return r[0] in pays.split() and s <= r[1] <= n and o <= r[2] <= e


def france_romane(c):
    """Exclut Alsace, Corse, Basse-Bretagne et Pays basque, à grands traits."""
    lat, lon, dep = c[1], c[2], c[5]
    return (dep < "96" and dep not in ("67", "68", "2A", "2B", "29")
            and not (dep in ("22", "56") and lon < -2.9) and not (dep == "64" and lat < 43.5 and lon < -.9))


def resume(d):
    d = sorted(d)
    return f"moyenne {statistics.mean(d):5.1f}  médiane {statistics.median(d):5.1f}  9e décile {d[int(.9 * len(d))]:5.1f}"


def voisins(pts):
    return [km(a, min((b for j, b in enumerate(pts) if j != i), key=lambda b: math.dist(a, b))) for i, a in enumerate(pts)]


def couverture(pts, communes):
    return [km(c, min(pts, key=lambda p: math.dist(c, p))) for c in communes]


def main():
    assert abs(km(xyz(48.857, 2.352), xyz(43.296, 5.370)) - 661) < 3  # Paris-Marseille
    noms, communes = charger_geonames()
    sources, traits = defaultdict(set), defaultdict(set)
    for r in csv.DictReader(open(RACINE / "data/brut/etudes_zone.csv", encoding="utf-8-sig")):
        sources[r["lieu"]].add(re.match(r"\w+", r["source"])[0])
        traits[r["lieu"]].add(r["trait"])
    inconnues = set().union(*sources.values()) - EMPRISES.keys()
    if inconnues: raise SystemExit(f"Sources sans emprise, à ajouter dans EMPRISES : {sorted(inconnues)}")

    pts, manque, douteux, confondus = {}, [], [], []
    for lieu, ss in sources.items():
        par_source = {s: [r for r in noms[cle(lieu)] if dans_emprise(r, s)] for s in ss}
        trouves = [v for v in par_source.values() if v]
        if not trouves: manque.append(lieu); continue
        m, homonyme = choisir(sum(trouves, []))
        if homonyme: douteux.append(lieu)
        if any(min(km(xyz(*x[1:3]), xyz(*y[1:3])) for x in a for y in b) > 15 for a in trouves for b in trouves):
            confondus.append(lieu)
        pts[lieu] = xyz(*m[1:3])

    lignes = list(csv.reader(open(RACINE / "data/brut/matrice_etude.csv", encoding="utf-8-sig")))
    etude, absents, suspects = [], [], []
    for pays, nom in zip(lignes[2][9:], lignes[3][9:]):
        if pays not in PAYS: continue
        cand = [r for r in noms[cle(nom)] if r[0] == PAYS[pays] and r[5].startswith(ETUDE_DEP.get(nom, ""))]
        if not cand: absents.append(nom); continue
        m, homonyme = choisir(cand)
        if homonyme: suspects.append(f"{nom} ({m[6]}, {m[5]})")
        etude.append(xyz(*m[1:3]))

    print(f"{len(pts)} lieux localisés sur {len(sources)}, {len(etude)} points de l'étude\n")
    print("ÉCART AU PLUS PROCHE VOISIN, en km")
    tous = list(pts.values())
    print(f"{'Tous':26}{len(tous):4}  {resume(voisins(tous))}")
    surs = [p for l, p in pts.items() if l not in douteux]
    print(f"{'Sans homonyme possible':26}{len(surs):4}  {resume(voisins(surs))}")
    for z, ss in ZONES.items():
        p = [pts[l] for l in pts if sources[l] & set(ss.split())]
        print(f"{z:26}{len(p):4}  {resume(voisins(p))}")

    print("\nCOUVERTURE : distance d'une commune de France au point le plus proche, en km")
    riches = [p for l, p in pts.items() if len(traits[l]) >= 5]
    france = [c for c in communes if france_romane(c)]
    for titre, zone in (("Départements d'oc et du Croissant", [c for c in france if c[5] in DEP_OC]), ("France romane", france)):
        print(f"{titre}, {len(zone)} communes")
        cc = [xyz(*c[1:3]) for c in zone]
        for nom, p in (("étude seule", etude), ("étude et lieux ajoutés", etude + tous), (f"  dont 5 traits ou plus ({len(riches)})", etude + riches)):
            d = couverture(p, cc)
            print(f"  {nom:32}{resume(d)}  à moins de 25 km : {sum(x <= 25 for x in d) / len(d):.0%}")
            if zone is not france and p == etude + tous:
                par_dep = defaultdict(list)
                for c, x in zip(zone, d): par_dep[c[5]].append(x)
                trous = sorted(((statistics.mean(v), k) for k, v in par_dep.items()), reverse=True)[:8]
    print("Départements d'oc les moins couverts : " + ", ".join(f"{k} ({v:.0f} km)" for v, k in trous))

    print(f"\nNON LOCALISÉS ({len(manque)}) : {', '.join(manque)}")
    print(f"HOMONYME POSSIBLE ({len(douteux)}) : {', '.join(douteux)}")
    print(f"MÊME NOM POUR DEUX LIEUX SELON LA SOURCE ({len(confondus)}) : {', '.join(confondus)}")
    print(f"ÉTUDE, non localisés : {', '.join(absents) or 'aucun'} ; homonyme possible : {', '.join(suspects)}")


if __name__ == "__main__":
    main()

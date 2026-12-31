"""Contenu d'une infobulle : ville et département, formes relevées, source, remarque. Commun à exporter_web.py et romania.py.

Usage, depuis la racine :  python src/fiches.py    vérifie le découpage des notes et les départements, montre ce qui passe pour une forme

Le département (France), la province (Italie, Espagne, Belgique), le canton ou le district (Suisse, Portugal) est celui de la localité GeoNames
la plus proche du point. Le découpage ne change aucune donnée : ce qui n'est pas reconnu comme une forme reste dans la remarque.
"""
import json, math, pickle, re, sys, zipfile
from collections import Counter, defaultdict
from functools import cache

from maillage import GEO, PAYS, RACINE

PREFIXE = re.compile(r"^(?:Prov[ií]nci[ae]|Province|Provincie|Distrito|Canton|Kanton|Citt[àa] metropolitana|Metropolitan City|Libero consorzio comunale)(?: (?:di|of|de la|de l'|de|da|do|du|del|della|dell'))? ?", re.I)
# mots d'une remarque en français : une suite de mots qui en contient un n'est pas une liste de formes
FRANCAIS = re.compile(r"\b(?:selon|dans|pour|avec|sans|seule?s?|valeur|article|forme|formes|auteur|devant|après|énoncé|emprunt|dérivés|non|par|sur|imparfait|influence|constant|parler|groupe|texte|carte|témoins|"
                      r"initiale?|finale?|tableau|mots?|limite|commune|homonyme|règle|exemple|note|noté|toujours|parfois|partout|aussi|mais|type|signe|locuteurs?|timbre|voyelle|consonne|pronom|sujet|verbe|pluriel|"
                      r"singulier|glossaire|enquête|prétérit|participe|graphie|et|ou|du|des|au|est|cas|VerbaAlpina|souvenir|relevé|sporadique|douteux|jeunes|ancien|vieilli|décrit|ailleurs|toniques?|nasale|vers|comme|réalisation|seulement|quasi\w*|systématique|reste|gard\w+|exclues|aire|diverge|apical|affriqué|diphtongue|génération|isolé|français|castillan|ici|tantôt|identiques|zone|réduit|peut|lu|stade|étape|tombe|passée|hésitation|palatalisé|existe)\b", re.I)
# sources dont les notes viennent d'un script : « mot [forme] » ou « mot : forme », sans prose devant
RELEVES = {"AtlR", "AtlS", "Pap75", "AISn", "AIS", "ALPI", "ALD", "ALF", "ALP", "ALJA", "ASLEF", "Kru14", "COSER", "Fl13", "TPPSR", "COD"}
ATLAS = {"AISn": "AIS", "AtlR": "Atlas sonore", "AtlS": "Atlas sonore", "Atlas": "Atlas sonore"} | {a: a for a in ("AIS", "ALF", "ALD", "ALP", "ALJA", "ASLEF", "ALPI", "TPPSR", "COSER", "COD", "DCVB")}


@cache
def grille():
    """{case de 0,1 degré : [(lat, lon, département)]}"""
    f = GEO / f"regions_{'_'.join(PAYS.values())}.pickle"       # produit ici même ; à supprimer si les .zip changent
    if f.exists(): return pickle.loads(f.read_bytes())
    fr = {o["properties"]["code"]: o["properties"]["nom"] for o in json.loads((RACINE / "data/brut/fonds/departements.geojson").read_text(encoding="utf-8"))["features"]}
    G = defaultdict(list)
    for p in PAYS.values():
        L = [l.decode().split("\t") for l in zipfile.ZipFile(GEO / f"{p}.zip").open(f"{p}.txt")]
        niveau = 1 if p in ("CH", "PT") else 2
        noms = {tuple(c[10:10 + niveau]): PREFIXE.sub("", c[1]) for c in L if c[7] == f"ADM{niveau}"}
        for c in L:
            if c[6] != "P": continue
            d = fr.get(c[11]) if p == "FR" else "Andorre" if p == "AD" else noms.get(tuple(c[10:10 + niveau]))
            if d: la, lo = float(c[4]), float(c[5]); G[round(la * 10), round(lo * 10)].append((la, lo, d))
    f.write_bytes(pickle.dumps(dict(G), -1))
    return G


@cache
def departement(lat, lon):
    i, j, k = round(lat * 10), round(lon * 10), math.cos(math.radians(lat)) ** 2
    pres = [((la - lat) ** 2 + k * (lo - lon) ** 2, d) for a in (-1, 0, 1) for b in (-1, 0, 1) for la, lo, d in grille().get((i + a, j + b), ())]
    return min(pres)[1] if pres else ""


def ville(lieu):
    return re.sub(r", (?:atlas sonore|(?:COSER|AIS|ALPI|ALD|ALF|ALP|ALJA|ASLEF) [\d._]+[a-z*]?)$", "", lieu)


def court(abr, ref):
    """Nom lisible d'une source : sigle d'un atlas, sinon auteur et année."""
    if abr in ATLAS: return ATLAS[abr]
    if m := re.match(r"RL(\d+)$", abr): return f"Revista Lusitana {m[1]}"
    m = re.match(r"([^,(]+)([^(]*)\((\d{4}(?:-\d*)?)\)", ref)
    return f"{m[1].strip()}{' et al.' if ' et ' in m[2] else ''} {m[3].rstrip('-')}" if m else ref.split(",")[0]


def est_forme(x, abr=""):
    if re.match(r"n écrit|f\d{3}|\[ə\] final|\[h\] |timbre|consonnes|diverge|même forme|« ch? ", x) or " > " in x or re.search(r"= \[", x): return False
    if abr not in RELEVES and FRANCAIS.search(x.split("[")[0].split(" : ")[0]): return False
    if "[" in x: return not x.startswith(("d'après", "voyelle", "valeur")) and len(x) < 160
    if re.match(r"[^«»:]{1,45} : .", x) or re.match(r"\d+ (?:sans|avec|mots en) |ne… pas \d|« .* fois", x): return True
    return abr not in RELEVES and len(x) < 70 and x == x.lower() and not re.search(r"\d", x) and not FRANCAIS.search(x)


def fiche(origine, detail):
    """(source, formes, remarque) d'une note de carte.points"""
    if origine == "étude": return "", [], detail.split(", ", 1)[1]
    if origine == "texte": return "", [], detail
    if origine.startswith("ALF"):
        tete, *lignes = detail.split("\n"); formes, notes = [], []
        for l in lignes:
            m = re.match(r"(.*\])(?: (\(lecture[^)]*\)))? ?(.*)$", l)
            formes.append(m[1] if m else l); notes += [x.strip("()") for x in m.groups()[1:] if x] if m else []
        return tete.removeprefix("ALF, "), formes, " ; ".join(dict.fromkeys(notes))
    if origine == "atlas":
        m = re.match(r"(?:atlas sonore, )?(\S+) : (.*?)(?: ; (.*))?$", detail)
        return (m[1], [m[2]], m[3] or "") if m else ("", [], detail)
    tete, *reste = detail.split(" ; ")
    abr, _, ref = re.match(r"(\w+)(,? ?)(.*)", tete).groups()
    formes, notes = [], []
    for s in reste:
        if s == "VerbaAlpina": ref += ", via VerbaAlpina"; continue
        for x in re.split(r";\s(?![^\[]*\])| / (?=\w[^\[/]* [\[:]|\d)", s):      # « ; » entre crochets : deux formes du même mot
            if x := x.strip(): (formes if est_forme(x, abr) else notes).append(x)
    return re.sub(r"\bpt\b", "point", ref), formes, " ; ".join(dict.fromkeys(notes))


if __name__ == "__main__":
    f = lambda d, o="à revoir": fiche(o, d)
    assert f("ALP pt 13 ; vache [vatsɔ] ; VerbaAlpina") == ("point 13, via VerbaAlpina", ["vache [vatsɔ]"], "")
    assert f("COSER 3211, 1996 ; feu : fuego, fuegos; vie : vida") == ("3211, 1996", ["feu : fuego, fuegos", "vie : vida"], "")
    assert f("AISn pt 717 ; chien [u kɛnə; li kɛnə] ; lecture de Claude sur la carte") == ("point 717", ["chien [u kɛnə; li kɛnə]"], "lecture de Claude sur la carte")
    assert f("ChR77 p. 9 ; énoncé pour tout le Queyras; [tʃ]") == ("p. 9", ["[tʃ]"], "énoncé pour tout le Queyras")
    assert f("ALF, point 762\nchat [g] CATTU > gat", "ALF") == ("point 762", ["chat [g]"], "CATTU > gat")
    assert [departement(*c) for c in ((44.35, 2.57), (42.14, -0.41), (46.52, 6.63))] == ["Aveyron", "Huesca", "Vaud"]
    print("départements :", len(D := {d for v in grille().values() for *_, d in v}), sorted(d for d in D if re.search(r"[Pp]rov|[Dd]istr|[Cc]anton|Metro|Conso| of ", d)))
    import csv
    C, R, vide = Counter(), Counter(), Counter()
    for r in csv.DictReader(open(RACINE / "data/brut/etudes_zone.csv", encoding="utf-8-sig")):
        ref, formes, note = f(" ; ".join(filter(None, (r["source"], r["note"])))); s = r["source"].split()[0]
        vide[s, bool(formes)] += 1
        for x in formes:
            if "[" not in x and " : " not in x and s not in ("COSER", "Neg22"): C[s, x] += 1
        for x in formes:
            if ("[" in x or " : " in x): R[re.sub(r"\[.*", "[", x.split(" : ")[0]) if " : " in x else re.sub(r"\[.*", "[", x)] += 1
    print("sans forme :", {s: f"{vide[s, False]}/{vide[s, False] + vide[s, True]}" for s, k in vide if vide[s, False]})
    if "--formes" in sys.argv:
        print("\nmots sans crochets :", " | ".join(f"{s}: {x}" for s, x in C)); print("\navant la forme :", " | ".join(f"{x} {n}" for x, n in R.most_common()))

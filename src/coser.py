"""Code les traits lisibles dans les entretiens du COSER (Corpus oral y sonoro del español rural) : centre, sud et nord de l'Espagne de langue castillane.

Usage, depuis la racine :  python src/coser.py --telecharger   reprend les transcriptions (9 Mo)
                           python src/coser.py                 compte, compare à l'étude, n'écrit rien
                           python src/coser.py --formes        montre les formes rangées dans chaque classe
                           python src/coser.py --ecrire        remplace ses propres lignes encore « à revoir » dans etudes_zone.csv

Fernández-Ordóñez (dir.), CC BY-NC-ND, dans data/brut/coser/, hors git. Transcription orthographique : la notice dit que les suppressions et ajouts de sons
et la morphologie sont notés (comprao, cantá, juegaba), mais ni les changements de timbre, ni voyelle nasale, ni v/b, seseo, yeísmo, S affaibli, [h] ou [x].
Aucun trait qui en dépend n'est codé. Seule la parole des témoins est lue. Un mot compte une fois ; f042, f063 et f064 comptent les emplois.
"""
import csv, io, re, sys, urllib.request, zipfile
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor

from maillage import RACINE, charger_geonames, choisir, cle, km, localiser_etude, matrice_etude, xyz
from tppsr import STATUT, ZONE, ecrire_zone, valeur

DOSSIER = RACINE / "data/brut/coser"
URL = "https://corpusrural.fe.uam.es/coser-editor/download-TXT-LATIN1.php"
# province : préfixe GeoNames. Galice, Catalogne, Guipuscoa, Baléares et Canaries absentes : castillan non local, ou hors carte
PROVINCES = {"Álava": "VI", "Albacete": "AB", "Alicante": "A", "Almería": "AL", "Ávila": "AV", "Badajoz": "BA", "Burgos": "BU", "Cáceres": "CC", "Cádiz": "CA",
             "Cantabria": "S", "Castellón": "CS", "Ciudad Real": "CR", "Córdoba": "CO", "Cuenca": "CU", "Granada": "GR", "Guadalajara": "GU", "Huelva": "H", "Huesca": "HU", "Jaén": "J",
             "La Rioja": "LO", "León": "LE", "Madrid": "M", "Málaga": "MA", "Murcia": "MU", "Navarra": "NA", "Palencia": "P", "Salamanca": "SA", "Segovia": "SG", "Sevilla": "SE",
             "Soria": "SO", "Teruel": "TE", "Toledo": "TO", "Valencia": "V", "Valladolid": "VA", "Vizcaya": "BI", "Zamora": "ZA", "Zaragoza": "Z"}      # Asturies absentes aussi : témoins en castillan, parler local asturien
# localités de langue catalane, galicienne ou basque dans ces provinces
AUTRE_LANGUE = {"0303", "0304", "1308", "1319", "1320", "4306", "4317", "2235", "2237", "4146", "4724", "0543", "4501", "4503", "4504", "4508", "4510", "3214",
                "2206", "2207", "2222", "2650", "4617", "4622", "4636"}      # haut Aragon, ouest léonais : témoins en castillan, parler local différent
N = "(?!)"
PRET = r"(?:lleg|mat|cas|empez|qued|compr|pas|llev|mand|tom|ech|entr|acab|cont|dej|enseñ|encontr|habl)"
# trait : {mot : (forme qui vaut 1, forme qui vaut 0)}, sur le mot entier, ou sur le texte si le motif commence par « ~ »
REGLES = {
    "f002": {"plus": (N, "más")}, "f004": {"soleil": (N, "sol")}, "f055": {"jour": (N, "días?")}, "f006": {"chaque": (N, "~\\bcada (?:un[oa]|cual|casa|familia|vecino)\\b")},
    "f005": {"était": (N, "eran?|yeran?")}, "f112": {"était": ("yeran?", "eran?")},
    "f007": {"être": ("estaban?|está|están", "(?:staban?|stá)"), "école": ("escuelas?", "scuelas?"), "étable, étoile": ("establos?|estrellas?", N)},
    "f010": {"faire": ("hacer|hacían?", "facer|facían?"), "farine": ("harina", "farina"), "fils": ("hij[oa]s?", "fi(?:ll|y)[oau]s?|fíu"), "four": ("hornos?", "forn[ou]s?"), "feuille": ("hojas?", "fueyas?|fuellas?|follas?"),
             "faim": ("hambre", "fam[be]?r?e?"), "figue": ("higos?|higueras?", "fig[ou]s?|figueras?"), "haricot": ("habas?", "fabas?"), "fumée": ("humo", "fumo|fumu"), "foin": ("heno", "feno")},
    "f012": {"terre": ("tierras?", "terras?"), "porte": ("puertas?", "portas?"), "temps": ("tiempos?", "tempos?"), "feu": ("fuego", "fogo|foc"), "œuf": ("huevos?", "ovos?|ous?"), "bon": ("buen[oa]s?", "bon[oa]s?"),
             "neuf": ("nueve|nuev[oa]s?", "nove|nov[oa]s?"), "fer": ("hierro", "ferro"), "vieux": ("viej[oa]s?", "vell[oa]s?|vei?x[oa]s?")},
    "f035": {"pleuvoir, pluie": ("llov\\w+|llueve|lluvias?|chov\\w+|chueve", "plov\\w+|pluev\\w*|pluvia"), "plein": ("llen[oa]s?|chen[oa]s?", "plen[oa]s?"), "clé": ("llaves?|chaves?", "claus?"), "appeler": ("llama\\w*|chama\\w*", "clam[aá]\\w*"),
             "flamme": ("llamas|chamas", "flamas?")},
    "f045": {"souffler": ("sopl(?:ar?|as|an|á|ao|aba[ns]?|ando|ó|e)", "sofl\\w+|sufl\\w+")},
    "f096": {m: ("(?!)", q) for m, q in {"choses": "cosas", "années": "años", "femmes": "mujeres", "maisons": "casas", "jours": "días"}.items()},
    "f060": {"lait": ("leche", "leit[ei]?"), "nuit": ("noches?", "nueit[ei]?|noite"), "huit": ("ocho", "ueito|oito"), "fait": ("hech[oa]s?", "feit[oa]s?"), "dit": ("dich[oa]s?", "di?eito")},
    "f059": {"lait": ("leche|leit[ei]?", "llet"), "nuit": ("noches?|nueit[ei]?|noite", "nit"), "huit": ("ocho|ueito|oito", "vuit"), "fait": ("hech[oa]s?|feit[oa]s?", "fets?")},
    "f073": {"laisser": ("de[jx]\\w+", "ll?[ae]i?x\\w+")}, "f138": {"homme": ("hombres?", "homes?|omes?")}, "f128": {"connaître": ("conoc\\w+|conozc\\w+", "coñec\\w+|coneix\\w+")},
    "f057": {"farine": (N, "harina|farina"), "poule": (N, "gallinas?"), "voisine": (N, "vecin[oa]s?"), "une": ("ũa|ua", "una")},
    "f047": {"tout": (N, "tod[oa]s?|tó")}, "f082": {"vu": ("vistos?", "vido|veíd[oa]|veyid[oa]")}, "f083": {"vu": (N, "vistos?")}, "f090": {"-ITATE": ("(?:ver|ciu|mi|cali|canti|navi|nave|e|liber|socie|necesi|enferme)da?[dá]", N)},
    "f120": {"premier": ("primer[oa]?s?|primé", N)}, "f070": {"démonstratif": ("aquel(?:l[oa]s?)?", N)}, "f123": {"eux": (N, "ellos")},
    "f074": {"imparfait en -ABA-": ("\\w{2,}áa[ns]?", "(?!estaba|pregunta|acaba)\\w{3,}aban?")}, "f076": {"imparfait en -ABA-": (N, "(?!acaba)\\w{3,}aban?")},
    "f075": {"imparfait en -EBA-": ("ten[íi]an?|hab[íi]an?|hac[íi]an?|ven[íi]an?|dec[íi]an?|com[íi]an?", "ten[ei]ban?|hab[ei]ban?|hac[ei]ban?|ven[ei]ban?|dec[ei]ban?|com[ei]ban?|traíban?|caíban?")},
    **{t: {"prétérit de 1re conjugaison": (N, PRET + "ó")} for t in ("f079", "f080", "f081")},
    "f016": {"article": ("~\\b(?:el|la|los|las) (?!su|mi|tu|que|de)\\w{3,}", N)}, "f017": {"article": ("~\\b(?:es|sa) (?=cas|dona|pare\\b)", "~\\b(?:el|la|los|las) (?!su|mi|tu|que|de)\\w{3,}")},
    "f111": {"article": (N, "~\\b(?:el|la|los|las) (?!su|mi|tu|que|de)\\w{3,}")},
    # relevés aussi dans les textes de l'atlas (fable.py)
    "c01a": {"une, casa": (N, "una|casa")}, "v03": {"une, casa": (N, "una|casa")}, "k05": {"une, casa": (N, "una|casa")},
    "f071": {"dans": (N, "~\\ben (?:la|el|una|casa)\\b")}, "f072": {"dans": (N, "~\\ben (?:la|el|una|casa)\\b")}, "f094": {"avec": (N, "~\\bcon (?:la|el|los|las|un|una)\\b")}, "f095": {"avec": (N, "~\\bcon (?:la|el|los|las|un|una)\\b")},
    "f102": {"se": ("~\\bsi (?:llama|hac|pon|iba)\\w*", "~\\bse (?:llama|hac|pon|iba)\\w*")}, "f106": {"connaître": (N, "conocer|conocía")}, "f130": {"IN- initial": ("ense[ñn]\\w+|enferm\\w+|entonces|enton", "insi?[ñn]\\w+|inferm\\w+|intonces")},
    "f132": {"et": ("~\\by (?:el|la|los|las)\\b", "~\\be (?:el|la|los|las)\\b")},
    "f033": {"une": (N, "una"), "lune": (N, "lunas?"), "mule": (N, "mul[oa]s?"), "mûr": (N, "madur[oa]s?"), "fumée": (N, "humo|fumo")},
    "f051": {"feu": ("fuegos?|fueu", "fuecos?"), "vie": ("vidas?", "vitas?"), "ami": ("amig[oa]s?", "amic[oa]s?"), "savoir": ("saber|sabía", "saper|sapeba"), "tête": ("cabezas?", "capezas?"), "loup": ("lob[oa]s?", "lop[oa]s?")},
    "r01": {"filet (LUMBU)": ("lomos?", "lombos?"), "pigeon (PALUMBU)": ("palom[oa]s?", "palomb[oa]s?")},
    "r02": {"quand": ("cuann?o", "cuando"), "rond": ("redonn?[oa]s?", "redond[oa]s?"), "second": ("segunn?[oa]s?", "segund[oa]s?"), "vendre": ("venn?er", "vender")},
    "r03": {"année": ("años?", "ann?os?"), "roseau": ("cañas?", "cannas?"), "drap": ("paños?", "pann?os?"), "cabane": ("cabañas?", "cabann?as?")},
    "f101": {"mon, son": ("~\\b(?:la|el|las|los) (?:su|mi|tu)s? (?!que|no|y|se|me|es|en|de)\\w{3,}", "~\\b(?:de|en|con|a|por|para|pa) (?:su|mi)s? \\w{3,}")},
    **{t: {"son": (r, "~\\bsus? (?=casa|padre|madre|marido|hij|mujer|herman|famil|tierr|puebl)\\w+")} for t, r in (("f097", "~\\bson (?=padre|marido|hij|herman)\\w+"), ("f098", "~\\bse[ou] (?=padre|marido|hij|herman)\\w+"))},
    "f137": {"son": ("~\\bsus? (?=casa|madre|mujer|hermana|marido|padre)\\w+", "~\\bs[uo]a (?=casa|madre|mujer|hermana)\\w+")},
}
PREP = r"\b(?:a|de|pa|para|por|sin|quiero|quería|puede|podía|hay que|había que|tenía que|tiene que|tenías que|tienes que) "
# décomptes d'emplois : -r des infinitifs en -ar, -d des noms en -dad, -d- des participes en -ado
# noms, pas participes : écartés avec ou sans d, sinon le compte penche d'un côté
NOMS_ADO = r"\b(?!(?:híga|gana|merca|superm\w*|esta|sena|aboga|pra|sába|gra|peca|dicta|hela|solda|juzga|la|bacala|sara|bilba|estanisla|wencesla)d?o\b)"
EMPLOIS = {"f042": (PREP + r"(?!estar|az[uú]car|hogar|lugar|pajar|allá|está|verdá|navidá|papá|mamá|ciudá|edá|quizá|será|jorná|canadá|mitá|calidá|enfermedá)\w{2,}[bcdgjlmnñprstvyzu]á(?![\w’'])", PREP + r"(?!estar|az[uú]car|hogar|lugar|pajar|allá|está|verdá|navidá|papá|mamá|ciudá|edá|quizá|será|jorná|canadá|mitá|calidá|enfermedá)\w{2,}[bcdgjlmnñprstvyzu]ar(?![\w’'])"),
           "f063": (r"\b(?:ver|ciu|mi|canti|cali|navi|e|enferme|necesi|liber|socie|uni|humani|fertili|electrici|humeda)dá\b", r"\b(?:ver|ciu|mi|canti|cali|navi|e|enferme|necesi|liber|socie|uni|humani|fertili|electrici)dad\b"),
           "f064": (NOMS_ADO + r"\w{2,}ao\b", NOMS_ADO + r"\w{2,}ado\b")}
NOTE = {"f096": "s écrit : [s], [h] ou zéro, la source ne distingue pas", "f012": "diphtongue transcrite comme dans l'orthographe, une monophtongue serait notée", "f010": "h écrit : [h] ou zéro, la source ne distingue pas", "f042": "emplois après préposition ou verbe modal",
        "f064": "participes en -ATU, emplois", "f063": "noms en -ITATE, emplois"}
N_FINAL = (r"\b(?:tambié|quié|jamó|corazó|camió|razó|cajó|jabó|ningú|algú|sarté)(?!\w)", r"\b(?:también|quién|jamón|corazón|camión|razón|cajón|jabón|ningún|algún|sartén)\b")
SEUIL = .1      # les deux résultats : le moins fréquent fait au moins deux emplois et 10 % du total


def lire():
    """{code: (localité, province, année, parole des témoins)}"""
    X = {}
    for f in sorted(DOSSIER.glob("*.TXT")):
        s = f.read_bytes().decode("cp1252", "replace"); code = f.name[6:10]
        p = re.search(r"Provincia:\s*(.*)", s)[1].strip()
        if p not in PROVINCES or code in AUTRE_LANGUE: continue
        nom = re.sub(r"\s*\(\d{4}\)\s*$", "", re.search(r"Enclave:\s*(.*)", s)[1]).strip()
        an = re.search(r"Fecha:.*?(\d{4})", s)
        t = " ".join(re.findall(r"(?m)^\s*I\d?:(.*)$", s))
        t = re.sub(r"\[HS:(?!I)[^\[\]]*(?:\[[^\[\]]*\][^\[\]]*)*\]", " ", t); t = re.sub(r"\[LT-[^\]]*\]", " ", t); t = re.sub(r"\[[^\s\]]*|\]|\w+[-–](?=[\s.,…])", " ", t)
        n, q, a, avant = X.get(code, (nom, p, an[1] if an else "?", ""))
        X[code] = n, q, a, avant + " " + re.sub(r"\s+", " ", t).lower()
    return X


def coder(X):
    sortie, classes = {}, defaultdict(Counter)
    for c, (_, _, _, t) in X.items():
        mots = Counter(re.findall(r"[^\W\d_]+", t))
        for trait, M in REGLES.items():
            un, zero = [], []
            for mot, qs in M.items():
                f = [Counter(m[0] for m in re.finditer(q[1:], t)) if q[0] == "~" else Counter({m: n for m, n in mots.items() if re.fullmatch(q, m)}) for q in qs]
                for k, x in zip("10", f): classes[trait].update({(k, mot, m): n for m, n in x.items()})
                a, b = sum(f[0].values()), sum(f[1].values())
                if trait == "f101" and a >= 2 and a / (a + b) >= SEUIL: (un.append(f"article : {', '.join(m for m, _ in f[0].most_common(3))} ({a})"), zero.append(f"sans article ({b})") if a / (a + b) < 1 - SEUIL else None); continue
                if a or b: (un if a > b else zero).append(f"{mot} : {', '.join(m for m, _ in f[a <= b].most_common(2))}")
            if v := valeur(len(un), len(zero)): sortie[c, trait] = v, un, zero
        for trait, (q1, q0) in EMPLOIS.items():
            a, b = (Counter(m.split()[-1] for m in re.findall(q, t)) for q in (q1, q0)); na, nb = sum(a.values()), sum(b.values())
            for k, x in (("1", a), ("0", b)): classes[trait].update({(k, "", m): n for m, n in x.items()})
            if na + nb < 5: continue
            v = "1/0" if min(na, nb) >= 2 and min(na, nb) >= SEUIL * (na + nb) else "1" if na > nb else "0"
            sortie[c, trait] = v, [f"{na} sans la consonne ({', '.join(m for m, _ in a.most_common(3))})"] if na else [], [f"{nb} avec ({', '.join(m for m, _ in b.most_common(3))})"] if nb else []
        na, nb = (len(re.findall(q, t)) for q in N_FINAL)
        if nb >= 5 and na < SEUIL * (na + nb): sortie[c, "f058"] = "0", [], [f"{nb} mots en -n (también, jamón), {na} sans -n"]      # là où -n tombe, la voyelle peut être nasale : vide
    return sortie, classes


def nommer(X, noms):
    """Nom cherché dans sa seule province, à défaut la commune entre parenthèses. Homonymes à plus de 8 km départagés par cette commune, sinon pas de place."""
    ajouts, sans = {}, []
    for c, (n, p, _, _) in X.items():
        ici = lambda s: [r for r in noms.get(cle(s), []) if r[0] == "ES" and r[5] == PROVINCES[p]]
        court, com = re.sub(r"\s*\(.*|/.*", "", n), re.search(r"\((.*?)\)", n)
        C, K = ici(court), ici(com[1]) if com else []
        if not C and " - " in court: C = [r for x in court.split(" - ") for r in ici(x)]
        for d in ("El ", "La ", "Los ", "Las "): C = C or ici(d + court)
        if K:
            k, _ = choisir(K); C = [r for r in C if km(xyz(*r[1:3]), xyz(*k[1:3])) < 25] or [k]
            m = min(C, key=lambda r: km(xyz(*r[1:3]), xyz(*k[1:3])))
        elif C:
            m, _ = choisir(C)
            if [r for r in C if km(xyz(*r[1:3]), xyz(*m[1:3])) > (20 if r[3] != m[3] else 8) and r[4] * 5 >= m[4]]: sans.append(n); continue
        else: sans.append(n); continue
        ajouts[c] = f"{court}, COSER {c}", m[1], m[2], m[0]
    return ajouts, sans


def main():
    if "--telecharger" in sys.argv:
        DOSSIER.mkdir(parents=True, exist_ok=True); z = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(URL, timeout=300).read()))
        for i in z.namelist():
            if re.fullmatch(r"COSER-\d{4}-\d\d\.TXT", i): (DOSSIER / i).write_bytes(z.read(i))
        return
    X = lire(); sortie, classes = {}, defaultdict(Counter)
    with ProcessPoolExecutor(4) as ex:
        for s, k in ex.map(coder, [dict(list(X.items())[i::4]) for i in range(4)]):
            sortie |= s
            for t, n in k.items(): classes[t] += n
    sortie = dict(sorted(sortie.items()))
    if "--formes" in sys.argv:
        for t, c in classes.items():
            for k in "10": print(t, k, "|", " ".join(f"{m}×{n}" for (kk, _, m), n in c.most_common() if kk == k)[:420])
        return
    noms, _ = charger_geonames(); ajouts, sans = nommer(X, noms)
    for t in [*REGLES, *EMPLOIS, "f058"]: print(t, dict(Counter(v[0] for (_, tt), v in sortie.items() if tt == t)), end=" ; ")
    print(f"\n{len(X)} localités, {len(ajouts)} placées ; sans place sûre : {', '.join(sans)}")
    M = matrice_etude()
    ok = 0
    for col, m in localiser_etude(noms)[0].items():
        if m[0] != "ES": continue
        for (c, t), v in sortie.items():
            if t in M and c in ajouts and (d := km(xyz(*ajouts[c][1:3]), xyz(*m[1:3]))) < 45:
                if M[t][col + 9] == v[0]: ok += 1
                else: print(f"  écart {t} {m[6]} {M[t][col + 9]} / {ajouts[c][0]} ({d:.0f} km) {v}")
    print(ok, "accords avec l'étude à moins de 45 km")
    lignes = list(csv.DictReader(open(ZONE, encoding="utf-8-sig", newline="")))
    garde = [r for r in lignes if not (r["source"].startswith("COSER ") and r["statut"] == STATUT)]
    neuf = [dict(lieu=ajouts[c][0], trait=t, valeur=v, source=f"COSER {c}, {X[c][2]}", statut=STATUT, note=" / ".join("; ".join(x) for x in (un, zero) if x) + (f" ; {NOTE[t]}" if t in NOTE else ""))
            for (c, t), (v, un, zero) in sortie.items() if c in ajouts]
    print(len(neuf), "valeurs")
    if "--ecrire" in sys.argv:
        ecrire_zone(garde + neuf, {a[0]: a[1:] for a in ajouts.values()})


if __name__ == "__main__":
    main()

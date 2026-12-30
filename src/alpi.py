"""Code les traits lisibles dans trois phrases de l'ALPI (enquêtes 1931-1954) : Galice, Portugal, Asturies, León, Castille du nord, Estrémadure.

Usage, depuis la racine :  python src/alpi.py            compte, compare à l'étude, n'écrit rien
                           python src/alpi.py --formes   montre les formes rangées dans chaque classe
                           python src/alpi.py --ecrire   remplace ses propres lignes encore « à revoir » dans etudes_zone.csv

Lit data/brut/alpi/ : « Abandonaron a su tío » (Zenodo 13898138), « ¿Queréis callar / lavaros? », « Volved », « Bebed este vaso » (22707751),
Dubert-García d'après l'ALPI-CSIC, CC BY 4.0. Un mot compte une fois ; un mot aux deux résultats au même point ne compte pas.
"""
import csv, html, re, sys, unicodedata, zipfile
from collections import Counter, defaultdict

from maillage import RACINE, charger_geonames, choisir, cle, km, localiser_etude, xyz
from tppsr import STATUT, ZONE, valeur
from verbaalpina import AJOUTS

DOSSIER = RACINE / "data/brut/alpi"
# province : préfixe du code GeoNames
PROVINCES = {"La Coruña": "C", "A Coruña": "C", "Lugo": "LU", "Pontevedra": "PO", "Orense": "OR", "Oviedo": "O", "Asturias": "O", "León": "LE", "Zamora": "ZA",
             "Salamanca": "SA", "Cáceres": "CC", "Badajoz": "BA", "Santander": "S", "Cantabria": "S", "Palencia": "P", "Burgos": "BU", "Valladolid": "VA",
             "Segovia": "SG", "Ávila": "AV", "Aveiro": "01", "Beja": "02", "Braga": "03", "Bragança": "04", "Castelo Branco": "05", "Coimbra": "06", "Évora": "07",
             "Faro": "08", "Guarda": "09", "Leiria": "10", "Lisboa": "11", "Portalegre": "12", "Porto": "13", "Santarém": "14", "Setúbal": "15",
             "Viana do Castelo": "16", "Vila Real": "17", "Vila Real / Porto": "17 13", "Viseu": "18"}
# graphie du jeu : nom de GeoNames
ALIAS = {"103": "Oleiros", "112": "Lavacolla", "141": "Irixo", "220": "Sobreiró de Baixo", "267": "Belver", "275": "Alcabideche", "325": "Lillo del Bierzo", "346": "Losacio",
         "351": "El Campo de Peñaranda", "352": "Hinojosa de Duero", "365": "Herrera de Alcántara", "376": "Valencia del Mombuey", "420": "Villalba de Losa"}
V = "[aɑɐæeɛəɘɨiɪoɔuʉʊøœɵ]"
ARTICLE = r"\b(?:[oó]|al|el) (?=s[eou]|t[ií])"      # « a seu tío » sans article : a est la préposition
# trait : {mot : (phrase, forme qui vaut 1, forme qui vaut 0)}. Phrases : A abandonner, O orthographe de A, Q vouloir, B boire, R revenir
REGLES = {
    "f098": {"seu": ("A", "s[jç]?[eɛəøœ][wu]?(?=ti)", "s[jç]?(?:[oɔɵ][wu]?|u)(?=ti)")},
    "f099": {"seu": ("A", "s(?:[oɔɵ][wu]?)(?=ti)", "s(?:[jç]?[eɛəøœ][wu]?|u)(?=ti)")},
    "f101": {"seu": ("O", r"\b(?:o|ó|al|el|no) (?:seu|sou|so|su) t", "(?!)")},
    "f016": {"article": ("O", ARTICLE, "(?!)")}, "f017": {"article": ("O", "(?!)", ARTICLE)},
    "f111": {"article": ("O", r"\b[oó] (?=s[eou]|t[ií])", r"\b(?:al|el) (?=s[eou]|t[ií])")},
    "f116": {"abandonner": ("A", f"[βb][aɑɐ]n+[oɔuɵ]n", f"[βb][aɑɐ]nd[oɔuɵ]")},
    "f115": {"aguardiente": ("B", f"[ɾɹrl][ðd]j?{V}j?nd", f"[ɾɹrl][ðd]j?{V}j?n?t"), "pronto": ("R", "p[ɾɹr][oɔuɵ]nd", "p[ɾɹr][oɔuɵ]n?t")},
    "f012": {"aguardiente": ("B", f"[ɾɹrl][ðd]j[eɛə]", f"[ɾɹrl][ðd][eɛə]"), "luego": ("R", "(?:l|ʎ|ts|ʃ)w[eɛoɔ]", "(?:l|ʎ|ts|ʃ)[oɔ][ɣwʁg]")},
    "f122": {"abandonner": ("A", "(?!)", f"{V}[nŋ]a(?=s|lt|lst)")},
    "f015": {"laver": ("Q", f"(?:ʎ|tsʰ?|ʃ)[aɐ][βv]", f"l[aɐ][βv]"), "luego": ("R", "(?:ʎ|ts|ʃ)[wuo]", "l(?:w|[oɔ][ɣwʁ])")},
    "f053": {"vaso": ("B", f"[βb]{V}s[ouʉ]", f"v{V}s[ouʉ]"), "revenir": ("R", "^[βbɡgɣɢ][oɔuɵ]l", "^v"), "vos": ("Q", f"[βb]{V}[sʃzʒ]", f"[vf]{V}[sʃzʒ]")},
    "f118": {"este": ("B", f"[eɛɨiə]?ʃt[eɨiəa]?", f"st[eɨiəa]"), "vos": ("Q", f"[βvb]{V}ʃ(?=k)", f"[βvbs]{V}s(?=k)")},
    "f008": {"este": ("B", "(?!)", "[sʃ]t[eɨiəa]?")},
    "f042": {"callar": ("Q", f"[lʎʝʒ]ʷ?[aɑɐ]$", f"[lʎʝʒs][aɑɐ](?:[ɾɹrl]{V}?)$")},
    "f046": {"revenir": ("R", "^.[u]l", "^.[oɔ]l")},
    "f088": {"vaso, copo": ("B", "(?!)", f"(?:[βbv]{V}s|k[wu]?[oɔ]p)[ouʉɨøœ]")},
}
NOTE = {"f098": "pronom masculin singulier", "f099": "pronom masculin singulier", "f101": "article lu dans la transcription orthographique du jeu", "f118": "S devant consonne sourde",
        "f053": "V initial, clitique vos compris", "f122": "verbe suivi de voyelle", "f012": "Ĕ, Ŏ toniques", "f016": "article lu dans la transcription orthographique du jeu",
        "f017": "article lu dans la transcription orthographique du jeu", "f111": "article lu dans la transcription orthographique du jeu"}


def feuilles(f):
    """Lignes des feuilles d'un classeur, {colonne: texte}"""
    z = zipfile.ZipFile(f)
    texte = lambda x: html.unescape("".join(re.findall(r"<t[^>]*>(.*?)</t>", x, re.S)))
    chaines = [texte(x) for x in re.findall(r"<si>(.*?)</si>", z.read("xl/sharedStrings.xml").decode(), re.S)]
    for n in sorted(x for x in z.namelist() if x.startswith("xl/worksheets/sheet")):
        for r in re.findall(r"<row .*?</row>", z.read(n).decode(), re.S):
            yield {ref: chaines[int(v[1])] if 't="s"' in a else html.unescape(v[1])
                   for ref, a, b in re.findall(r'<c r="([A-Z]+)\d+"([^>]*?)(?:/>|>(.*?)</c>)', r, re.S) if (v := re.search(r"<v>(.*?)</v>", b or ""))}


def norme(a):
    a = "".join(c for c in unicodedata.normalize("NFD", a.split("\t")[0]) if not unicodedata.combining(c))
    return re.sub(r"[ˈ'ː:;ʰʲ︢ʷ\s]", "", a)


def lire():
    """{point: {phrase: [formes]}}, {point: (localité, province)}"""
    F, P = defaultdict(lambda: defaultdict(list)), {}
    for f in ("abandonaron", "quereis_bebed"):
        for r in feuilles(DOSSIER / f"{f}.xlsx"):
            if not (m := re.match(r"(\d{3}(?:\.\d)?)(?:-I)? (.+)", r.get("A", ""))): continue
            p = m[1]; P.setdefault(p, (m[2].strip(), r["B"].strip()))
            if f == "abandonaron":
                F[p]["A"].append(norme(r.get("E", ""))); F[p]["O"].append(r.get("F", ""))
            elif re.match(f"k{V}", norme(r["D"])) or "k" in norme(r["D"])[:5]:
                F[p]["Q"].append(norme(r["D"])); F[p]["R"].append(norme(r.get("G", "")))
            else: F[p]["B"].append(norme(r["D"]))
    return F, P


def coder(F):
    sortie, classes = {}, defaultdict(Counter)
    for p, phrases in F.items():
        for t, mots in REGLES.items():
            if t in ("f098", "f099") and p >= "300" and any("seti" in x for x in phrases["A"]): continue      # « se tío » : seu ou su affaibli
            un, zero = [], []
            for mot, (ph, r1, r0) in mots.items():
                if t == "f012" and mot == "aguardiente" and p < "300": r1 = "(?!)"      # Galice, Portugal : -iente y est un castillanisme
                f1, f0 = ([m[0] for x in phrases[ph] if (m := re.search(q, x))] for q in (r1, r0))
                for f, k in ((f1, "1"), (f0, "0")): classes[t].update((k, mot, x) for x in f)
                if bool(f1) != bool(f0): (un if f1 else zero).append(f"{mot} [{(f1 or f0)[0]}]" if ph != "O" else (f1 or f0)[0][:-2])
            if t in ("f008", "f118") and any(re.search("[hɦ]", x) for ph in "QB" for x in phrases[ph] if ph == "Q" or not re.search("[xɣ]h", x)): continue   # S aspiré : ni conservé ni tombé
            if v := valeur(len(un), len(zero)): sortie[p, t] = v, un, zero
    return sortie, classes


def nommer(P, noms):
    """{point: lieu}, lieux ajoutés, points sans place sûre. Le nom est cherché dans sa seule province ; deux homonymes à plus de 8 km : pas de place."""
    nom, ajouts, sans = {}, {}, []
    for p, (n, prov) in P.items():
        nom[p] = f"{n}, ALPI {p}"
        c = [r for r in noms.get(cle(ALIAS.get(p, n)), []) if r[0] in ("ES", "PT") and any(r[5].startswith(x) if x.isdigit() else r[5] == x for x in PROVINCES[prov].split())]
        if not c: sans.append((p, n, prov, 0)); continue
        m, _ = choisir(c)
        # un chef-lieu ou un lieu peuplé l'emporte sur des hameaux sans population
        rivaux = [r for r in c if km(xyz(*r[1:3]), xyz(*m[1:3])) > (15 if r[3] != m[3] else 8) and r[4] * 5 >= m[4]]      # une commune et son bourg peuvent être à 15 km
        if rivaux: sans.append((p, n, prov, len(rivaux) + 1)); continue
        ajouts[nom[p]] = m[1], m[2], m[0]
    return nom, ajouts, sans


def main():
    F, P = lire(); sortie, classes = coder(F)
    if "--formes" in sys.argv:
        for t, c in classes.items():
            for k in "10": print(t, k, "|", " ".join(f"{m[:6]}:{a}×{n}" for (kk, m, a), n in c.most_common() if kk == k)[:900])
        return
    noms, _ = charger_geonames(); nom, ajouts, sans = nommer(P, noms)
    for t in REGLES: print(t, dict(Counter(v[0] for (_, tt), v in sortie.items() if tt == t)), end=" ; ")
    print(f"\n{len(P)} points, {len(ajouts)} placés ; sans place sûre : " + ", ".join(f"{p} {n} ({q}{f', {k} homonymes' if k else ''})" for p, n, q, k in sans))
    L = list(csv.reader(open(RACINE / "data/brut/matrice_etude.csv", encoding="utf-8-sig")))
    M = {x: r for r in L[4:] for x in r if re.fullmatch(r"f\d{3}", x)}
    for col, m in localiser_etude(noms)[0].items():
        if m[0] not in ("ES", "PT"): continue
        for (p, t), v in sortie.items():
            if nom[p] in ajouts and (d := km(xyz(*ajouts[nom[p]][:2]), xyz(*m[1:3]))) < 30 and M[t][col + 9] != v[0]: print(f"  écart {t} {m[6]} {M[t][col + 9]} / {nom[p]} ({d:.0f} km) {v}")
    lignes = list(csv.DictReader(open(ZONE, encoding="utf-8-sig", newline="")))
    garde = [r for r in lignes if not (r["source"].startswith("ALPI ") and r["statut"] == STATUT)]
    neuf = [dict(lieu=nom[p], trait=t, valeur=v, source=f"ALPI pt {p}", statut=STATUT,
                 note=" / ".join(", ".join(x) for x in (un, zero) if x) + (f" ; {NOTE[t]}" if t in NOTE else "")) for (p, t), (v, un, zero) in sortie.items()]
    print(len(neuf), "valeurs")
    if "--ecrire" in sys.argv:
        anciens = {r["lieu"]: (r["lat"], r["lon"], r["pays"]) for r in csv.DictReader(open(AJOUTS, encoding="utf-8")) if ", ALPI " not in r["lieu"]}
        with open(AJOUTS, "w", encoding="utf-8", newline="") as g:
            w = csv.writer(g, lineterminator="\n"); w.writerow(["lieu", "lat", "lon", "pays"]); w.writerows([k, *v] for k, v in sorted((anciens | ajouts).items()))
        with open(ZONE, "w", encoding="utf-8-sig", newline="") as g:
            w = csv.DictWriter(g, list(lignes[0]), lineterminator="\r\n"); w.writeheader(); w.writerows(garde + neuf)


if __name__ == "__main__":
    main()

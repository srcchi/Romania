"""Code les traits lisibles dans Krüger 1914, Studien zur Lautgeschichte westspanischer Mundarten : Estrémadure du nord et ouest de Zamora, enquêtes de 1912.

Usage, depuis la racine :  python src/krueger.py            compte, compare à l'étude et à l'ALPI, n'écrit rien
                           python src/krueger.py --formes   montre les formes rangées dans chaque classe
                           python src/krueger.py --ecrire   remplace ses propres lignes encore « à revoir » dans etudes_zone.csv

Lit data/brut/krueger/ : texte numérisé d'archive.org (studienzurlautge00krge), hors git. L'auteur donne chaque forme phonétique suivie des numéros
de ses villages : « [hilu] 1, 3, 8 ». La numérisation abîme les signes rares, jamais utilisés seuls ici. h = [h], x = [x], c = [tʃ], l' = [ʎ], n' = [ɲ].
"""
import csv, re, sys
from collections import Counter, defaultdict

from maillage import RACINE, charger_geonames, choisir, cle, dans_emprise, km, xyz
from tppsr import STATUT, ZONE, ecrire_zone, valeur

TEXTE = RACINE / "data/brut/krueger/studienzurlautge00krge_djvu.txt"
# numéro du village, p. 15-17. 20, « Zarza, bei Mérida », n'est pas identifié ; 5 et 7 sont deux habitants du même village
LIEUX = {1: "Zarza de Granadilla", 2: "Granadilla", 3: "Ahigal", 4: "Mohedas de Granadilla", 5: "Casar de Palomero", 6: "Pozuelo de Zarzón", 7: "Casar de Palomero", 8: "Torre de Don Miguel",
         9: "Cambroncino", 10: "Villanueva de la Sierra", 11: "Castillo", 12: "Gata", 13: "Villa del Campo", 14: "Guijo de Galisteo", 15: "Montehermoso", 16: "Morcillo", 17: "Pinofranqueado",
         18: "Torrejoncillo", 19: "Acehúche", 21: "Ceclavín", 22: "Zarza la Mayor", 23: "Piedras Albas", 24: "Alcántara", 25: "Estorninos", 26: "Garrovillas", 30: "Bermillo de Sayago", 31: "Cibanal",
         32: "Fermoselle", 33: "Pinilla de Fermoselle", 34: "Fornillos de Fermoselle", 35: "Palazuelo de Sayago", 36: "Mámoles", 37: "Fariza", 38: "Cozcurrita", 39: "Badilla", 40: "Torregamones",
         41: "Villardiegua de la Ribera", 42: "Villadepera", 43: "Moralina", 44: "Moral de Sayago", 45: "Villalcampo", 46: "Carbajosa", 47: "Castro de Alcañices", 48: "Villarino Tras la Sierra",
         49: "Latedo", 50: "Viñas"}
N = "(?!)"
# mots en F- : radical sans l'initiale
F = {"farine": "arin", "figue": "ig[ouQ]", "fil": "[iï]l[ouQü]", "fumée": "[uü]m[ouü]", "four": "[oQ]rn[ouQ]", "fourmi": "[ouQ]rmig", "foie": "[ií]gad?[aouQ]", "faim": "a(?:mbr[ei]|me)", "fond": "ond[ouQ]", "fève": "aba", "fenouil": "[ie]n[oöQ][xh]", "fils": "i[xh][ouQ]"}
# trait : {mot : (forme qui vaut 1, forme qui vaut 0)}, formes entières
REGLES = {
    "f003": {"chèvre": (N, "kabra"), "maison": (N, "ka[sz]a"), "cheval": (N, "kaba.*"), "tête": (N, "kabe.*")},
    "f008": {"deux": ("do", "dos"), "trois": ("tre", "tres"), "lundi": ("lun[ie]", "lun[ie]s"), "mardi": ("mart[eij]", "mart[ei]s"), "mercredi": ("myerk[ou]l[ei]", "myerk[ou]l[ei]s"), "mois": ("mes[ei]", "mes[ei]s"),
             "six": ("sei", "seis"), "même": ("m[ei]m+[ouQ]", "m[ei][zs]m[ouQ]"), "Pâques": ("pakwa", "paskwa")},
    "f010": {m: (f"(?:h|l?){r}.*", f"f{r}.*") for m, r in F.items()},
    "f011": {m: (f"l?{r}.*", f"[fh]{r}.*") for m, r in F.items()},
    "f012": {"porte": ("pwert.*", "pQ?o?rt.*"), "temps": ("t[xyi]emp.", "temp."), "pont": ("pwent[ei]", "pont[ei]"), "neuf": ("nweb.*", "nob[ei]"), "terre, fer, etc.": ("[hf]?[xyi]er[ouQ]", "[hf]?er[ouQ]")},
    "f014": {"cheval": ("kab[ae]?a?(?:l'|y).", N), "selle": ("si(?:l'|y)a", "sil?a"), "coq": ("ga(?:l'|y).", "gal."), "poulet": ("pol'.", "pol.")},
    "f015": {"lune, lundi": ("l'un.*", "lun.*"), "loup": ("l'ob[ouQa]", "lob.*"), "laitue": ("l'[eij]cuga", "[lj]*[eijQ]cuga"), "lait": ("l'ec[ei]", "lec[ei]"), "langue": ("l'e[ig]+[jg]*wa", "leijgwa"), "lèvre": ("l'ab.*", "lab[ij]?[uo]")},
    "f031": {"quarante, quart": (N, "kwar(?:en|t).*"), "carême": (N, "kwared?[sz]ma")},
    "c01a": {"lune": (N, "l'?una"), "chèvre": (N, "kabra"), "farine": (N, "[fhl]?arina")}, "v03": {"lune": (N, "l'?una"), "chèvre": (N, "kabra"), "farine": (N, "[fhl]?arina")}, "k05": {"lune": (N, "l'?una"), "chèvre": (N, "kabra"), "farine": (N, "[fhl]?arina")},
    "f033": {"lune, lundi": (N, "l'?un(?:a|[ie]s?)"), "plume": (N, "p[lr]uma"), "une": (N, "una"), "mule": (N, "mula")},
    "f034": {"plante": ("pranta", "planta"), "plume": ("pruma", "pluma"), "plomb": ("prom[ou]", "plom[ou]"), "clair": ("k?raro|kraru|kralo", "klar[ou]"), "blanc": (r"[. ]*brank[ou]", r"[. ]*blank[ou]"),
             "double": ("dobr[ei]", "dobl[ei]"), "village": ("pwebr[ou]", "pwebl[ou]"), "église": ("igre?s[iy]a", "igi?l?es[iy]a|iglesya")},
    "f036": {"flamme": ("l'ama|yama", N), "pleurer": ("l'ora|yora", N), "pluie": ("l'ubia|yubia", "[pc]ubia"), "clef": ("(?:l'|y)ab[ei]", "[pkc]l?ab[ei]")},
    "f037": {"flamme": ("yama", "l'ama"), "pleurer": ("yora", "l'ora"), "pluie": ("yubia", "l'ubia")},
    "f042": {"nager": (N, "nadar|nadal"), "chanter": (N, "kantar|kantal"), "acheter": (N, "komprar|komprare")},
    "f046": {"fourmi": ("[fh]?urmiga", "[fhl]?[oQ][rl]miga"), "bague": ("surti[xh]a", "s[oQ][rl]ti[xh]a|soltiha"), "abeille ou brebis": ("ube[xh]a", "[oQp]b[e§#][xh]a"), "nous": ("nusotr.*", "nosotr.*"), "oreille": ("ure(?:y|h|x)a", "[oQ]-?re(?:y|h|x)a")},
    "f051": {"tête (CAPITIA)": ("kabe.*", "kape.*"), "abeille": ("[ao]b[ei][xhly].*", "[ao]p[ei][xhly].*"), "figue": ("[fhl]?ig[ouQ]", "[fhl]?ik[ouQ]")},
    "f053": {"vingt": ("bein?t[ei$]|benti", N), "voyage": ("b[iy]a[xh][ei]", N), "vieille": ("bye[xh]a", N), "neige": ("nyeba", N)},
    "f057": {"lune": (N, "l'?una"), "farine": (N, "[fhl]?arina"), "semaine": (N, "s[ei]mana")},
    "f058": {"pain": ("pa", "pan"), "charbon": ("karbo", "karbon")},
    "f060": {"nuit": ("n[oQ]c[ei]", "noit[ei]"), "huit": ("[oq]c[ouq]", "oit[ou]"), "lait": ("lec[ei]", "leit[ei]"), "toit": ("tec[ou]", "teit[ou]"), "droite": ("dereca", "dereita"), "étroite": ("estreca", "estreita"), "truite": ("truca", "truita")},
    "f088": {"nuit": (N, "n[oQ]c[ei]"), "neuf": (N, "nweb[ei]"), "lait": (N, "lec[ei]"), "pont": (N, "pwent[ei]")},
    "f134": {"œil": ("o[xh][ouQ]", "o(?:l'|y)[ouQ]"), "abeille": ("ab[ei][xh]a", "abe(?:l'|y|li)a"), "oreille": ("[ouQ]-?re[xh]a", "[ou]re(?:l'|y|li)a"), "femme": ("mu[xh]e[rl]?[ei]?", "mu(?:l'|y)er.?"), "paille": ("pa[xh]a", "pa(?:l'|y)a"), "tuile": ("te[xh]a", "te(?:l'|y)a")},
    "f135": {"tête": (r"kabe(?:/>|\^|£|\$|ß)a", "kabesa"), "quinze": (r"kin(?:/>|\^|£|#|\$)e", "kinse"), "bras": (r"bra(?:/>|\^|£)[oQu]", "bras[ou]"), "treize": (r"tre(?:/>|\^|£|jf)e", "trese"), "cinq": (r"(?:/>|\^|£)i\S+ko", "si\\w+ko"), "doux": (r"dul(?:/>|\^|£)[ie]", "dulse"), "huile": (r"a(?:/>|\^|£)[ei]+t[ei]", "aseit[ei]")},
}
NOTE = {"f008": "[h] ni conservé ni tombé, non compté ; la forme finale dépend du mot suivant", "f010": "[h] ou zéro comptés 1", "f011": "[h] compté 0", "f134": "[x] ou [h] comptés 1", "f015": "", "f135": "d'après l'opposition entre s et le signe de l'interdentale",
        "f046": "O prétonique", "f034": "L après consonne", "f014": "[ʎ] ou [j] comptés 1"}


def formes():
    """{numéro de village : {formes}}"""
    t = re.sub(r"\s+", " ", re.sub(r"-\s*\n\s*", "", TEXTE.read_text(encoding="utf-8")))
    num = r"\d{1,2}(?:\*{1,2})?(?: ?[—-] ?\d{1,2}\*?)?"
    F = defaultdict(set)
    for f, n in re.findall(rf"[\[|(f{{]([^\[\]|(){{}}\d]{{2,22}})[\]|J)}}l5'\*]{{1,2}},? ?({num}(?:[,;] ?{num})*)(?= ?[;,.\[:)|]| [A-Zc(])", t[t.index("B. Die haupttonigen Vokale", 20000):]):
        for x in re.split("[,;]", n):
            m = [int(k) for k in re.findall(r"\d+", x)]
            for k in range(m[0], m[-1] + 1) if len(m) == 2 else m:
                if k in LIEUX: F[LIEUX[k]].add(f.strip())
    return F


def coder(F):
    sortie, classes = {}, defaultdict(Counter)
    for lieu, fs in F.items():
        for t, mots in REGLES.items():
            un, zero = [], []
            for mot, (r1, r0) in mots.items():
                f1, f0 = (sorted(x for x in fs if re.fullmatch(r, x)) for r in (r1, r0))
                classes[t].update(("1", x) for x in f1); classes[t].update(("0", x) for x in f0)
                if f1: un.append(f"{mot} [{', '.join(f1)}]")
                if f0: zero.append(f"{mot} [{', '.join(f0)}]")
            if v := valeur(len(un), len(zero)): sortie[lieu, t] = v, un, zero
    return sortie, classes


def main():
    F = formes(); sortie, classes = coder(F)
    if "--formes" in sys.argv:
        for t, c in classes.items():
            for k in "10": print(t, k, ", ".join(f"{f} {n}" for (kk, f), n in c.most_common() if kk == k))
        return
    noms, _ = charger_geonames(); place = {}
    for l in F:
        c = [r for r in noms[cle(l)] if dans_emprise(r, "Kru14")]
        if c: place[l] = choisir(c)[0]
        else: print("sans place :", l)
    for t in REGLES: print(t, dict(Counter(v[0] for (_, tt), v in sortie.items() if tt == t)), {k: ", ".join(l for (l, tt), v in sortie.items() if tt == t and v[0] == k)[:230] for k in ("1/0",)})
    neuf = [dict(lieu=l, trait=t, valeur=v, source=f"Kru14 {', '.join(str(k) for k, x in LIEUX.items() if x == l)}", statut=STATUT,
                 note=re.sub(r"[$#§]", "?", (f"{len(un)} mots contre {len(zero)} ; " if un and zero else "") + " / ".join(", ".join(x[:6]) for x in (un, zero) if x)) + (f" ; {NOTE[t]}" if NOTE.get(t) else ""))
            for (l, t), (v, un, zero) in sortie.items() if l in place]
    lignes = list(csv.DictReader(open(ZONE, encoding="utf-8-sig", newline="")))
    alpi = defaultdict(list)
    for r in lignes:
        if r["source"].startswith("ALPI"): alpi[r["lieu"]].append(r)
    acc = Counter(); lieux = {r["lieu"]: (float(r["lat"]), float(r["lon"])) for r in csv.DictReader(open(RACINE / "data/brut/lieux_ajoutes.csv", encoding="utf-8"))}
    for r in neuf:
        for a, L in alpi.items():
            if a in lieux and km(xyz(*place[r["lieu"]][1:3]), xyz(*lieux[a])) < 12:
                for q in L:
                    if q["trait"] == r["trait"]:
                        acc[q["valeur"] == r["valeur"]] += 1
                        if q["valeur"] != r["valeur"]: print("  écart ALPI", r["trait"], r["lieu"], r["valeur"], r["note"][:80], "/", a, q["valeur"])
    print("ALPI à moins de 12 km :", dict(acc)); print(len(neuf), "valeurs,", len({r["lieu"] for r in neuf}), "lieux")
    if "--ecrire" in sys.argv:
        garde = [r for r in lignes if not (r["source"].startswith("Kru14 ") and r["statut"] == STATUT)]
        ecrire_zone(garde + neuf)


if __name__ == "__main__":
    main()

"""Code les traits lisibles dans les textes de l'atlas sonore pour le domaine d'oïl : Wallonie, Picardie, Lorraine, Normandie, Ouest, Bourgogne, Franche-Comté.

Usage, depuis la racine :  python src/atlas_oil.py            compte, compare à l'étude, n'écrit rien
                           python src/atlas_oil.py --formes   montre les formes rangées dans chaque classe
                           python src/atlas_oil.py --ecrire   remplace ses propres lignes encore « à revoir » dans etudes_zone.csv

Lit data/produit/atlas_points.csv. Seulement des mots dont la graphie, Feller ou locale, dit la prononciation sans doute possible, et des faits de morphologie
ou de lexique. Rien n'est déduit d'une graphie calquée sur le français. Un mot compte une fois par lieu ; valeurs : mêmes règles que src/tppsr.py.
"""
import csv, re, sys
from collections import Counter, defaultdict

from maillage import RACINE, charger_geonames, km, localiser_etude, xyz
from tppsr import STATUT, ZONE, valeur
from verbaalpina import AJOUTS

G = r"(?<![\w])"       # début de mot
MANT, PAL = r"m[aäåo]n?(?:in)?t", r"(?:mant|pal|cab|cas|cap|pard|pèl|saur|cot|frak)"
PRET = r"\b(?:b[ou]\w*f+|s[ou]+f+l*|ch?o\w*fl|c\w*m\w+n[cç]h?|q\w*m\w*n[cç]h?|r?e?r?a?n?\w*n[ou]+n[cç]h?|h[ao]l|d[ée]hal|out|ôt|tir)"
AUX = r"(?:\ba|\bè|\bé|\bo|\bot|\best?|\bs[oae]+n?t?|\bse|\bsont|\bsant|\bs['’]|\bs['’]? ?ont) ?"
# trait : {mot : (forme qui vaut 1, forme qui vaut 0)}
N = "(?!)"
REGLES = {
    "f002": {"plus": (G + r"p(?:l?[uûë]|és)s?s?e?\b", N)},
    "f003": {"chauffer": (r"(?:tçh|tcch|t?ch|[çs]h|hh?|tj)[aâåäoôòûeéè]+[uwo]?f+(?!\w?l|oug)\w*", r"(?:[kc]|qu)(?:[aâåäoôòûeéèœ]+[uwo]?)f+(?!\w?l|oug|ou|ur|û)\w*"), "chaud": (r"\bt?ch[aâåäoôû]+u?w?[dt]\w?\b", r"\b[kc](?:a[uwo]|â[uw]?|å|ô)d\b"),
             "réchandi": (r"\br\w{0,3}['’]?t?c?h[ao]n?di\w*", N), "choir": (r"\btchaî?[iî]?r\b|\btcheû\w?\b", N)},
    "f008": {"était": (r"\bét(?:ait|aient|aint|aet|ot|ôt|out|oût|ote|étent|otent|ét|èt|eut|eot|oit|oét|oait|ât|â)\b|\bat(?:out|oût|ot|ôt|ét)\b|['’]t(?:ait|aient|aet)\b", r"\b(?:[èeéa]st)(?:eut|eût|eu?ve|eûve|év[eé]?|év|ot|ôt|out|oût|ét|èt|ait|ént|ént?|în|int)\b")},
    "f012": {"fort": (r"\bfw[aâåeêéè]+rts?\b|\bfwar\b", r"\bf[oô]rts?\b")},
    "f023": {"manteau": (rf"\b{MANT}(?:iau|iô|iaw|iow|iao|iaü|auw|ieu)\b", rf"\b{MANT}(?:ea|ia|ê|é|è|ez|ai|ay|e|ë)\b")},
    "f024": {"manteau": (rf"\b{MANT}(?:ea|ia|ya)\b", rf"\b{MANT}(?:ia[uoüw]|iô|ê|é|è|ez|ieu|ai)\b")},
    "f025": {"manteau": (rf"\b{MANT}(?:ê|é|è|ez|ai)\b", rf"\b{MANT}(?:ia[uoüw]|iô|ea|ia|ya|ieu)\b")},
    "f032": {"commencer": (r"\b(?:[ck]|qu)\S{0,5}m(?:[aeiëïéoîâ]+n?)?ch\w*", r"\b(?:[ck]|qu)\S{0,4}m(?:[aeiëïéîâ]+n?)?[cs](?!h)[îiïéèea]\w*"), "force": (r"\bf[oôuûwaâ]+\w{0,2}ches?\b", r"\bf[oôuûwaâåèéê]+\w{0,2}ces?\b"), "renoncer": (r"\b\w*r?['’]?n[oôu]+nch\w*", r"\b\w{0,3}['’]?n[oôu]+n[cs](?!h)\w+")},
    "f042": {"souffler": (r"(?:\bà|\ba|\bè|\bd['’]) ?(?:s|ch|sh)\w*f+l?y?i?[éèêîàë]+y?(?![\wrz])", N)},
    "f045": {"souffler": (r"(?:s|ch|sh)[ou]\w*p+l\w*", r"\b(?:s|ch|sh|çh|h)[ouôeéû]\w{0,3}f+['’]?[liy]\w*")},
    "f074": {"souffler": (r"\b(?:s|ch|sh|çh)\w*f+l?i?\w?(?:ait|eut|eût|oit|oait|ot|out|oût|et|eot|ét|wot)\b", r"\b(?:s|ch|sh|çh)\w*f+l\w?[éèeî]+v[eé]?\b"), "serrer": (r"\br['’]?\w{0,3}s\w{1,2}r+(?:ait|eut|eût|oit|oait|ot|out|et|eot|ét)\b|\bs\wrr(?:ait|eut|eût|oit|oait|ot|out|et|eot|ét)\b", r"\b\w{0,3}s[eèéa]r+[éèeî]+v[eé]?\b"),
             "avancer": (r"\w*van[cç]h?e?(?:ait|eut|eût|oit|oait|ot|out|et|eot|ét)\b", r"\w*van[cç]\w?[éèeî]+v[eé]?\b")},
    "f077": {"imparfait, 3e pers. du pl.": (r"\b(?!\w*m[iéeaî]+n|parv|r?at\w*nt|conv|dev|rev|\w*chur|conn)\w{4,}(?:[iïîy]nn?t|aint|ént|[îï]t)\b|\bdisp\w+[iîé]n['’]?(?!\w)|\b\w{4,}[iîé]n['’](?=,)", r"\b\w{3,}(?:aient|ott?['’]?nt|eott['’]nt|iont|oint|ouent|oétent|eutent)\b")},
    "f080": {"prétérit": (PRET + r"it(?:ent|ant)?\b", PRET + r"a\b")},
    "f083": {"vu": (r"\bv[eèéoë]\w{0,2}y(?:u|û|ou|ë)\b|\bv[uûë]\b|\bv[eé][uû]\b", r"\bvist\w?\b")},
    "f097": {"son": (rf"\b(?:sin|sen|son|sun|san|sén|soun|s['’]n|sïn|sôn)(?= ?['’]?{PAL})", rf"\b(?:si|sé|su|së|sè|se|so)(?= {PAL})")},
    "f099": {"son": (rf"\b(?:so|sou|sau)(?= {PAL})", rf"\b(?:sin|sen|son|sun|san|sén|soun|si|sé|su|së|sè|se)(?= {PAL})")},
    "f113": {"celui qui": (r"\b(?:l['’]?|le|li|lu|lé|él|el|èl)\s?(?:sien|syin|syi[nñ]|si[eé]n)\b", r"\b(?:c[iîéèu]|ç[uoiî]|ch?['’]?t[iîu]|cti|çti|sti|cén|cia|cel?|ceu|ceû|celu\w*|çta|sute|cht\w+|tchi|ceuss?|chti)['’]? ?(?:l[aoà] ?)?(?=k|q|c?h?['’]?k|qu)")},
    "f120": {"premier": (r"\bp[rëeéuèoi'’]{1,4}m[iîyéèeoë]{1,3}r?\b", N)},
    "f124": {"d'accord": (r"\bd['’] ?as+[eaé]n\w*", r"\bd['’] ?(?:e|è|a|ai|é)['’]?[ck]+w?[oôåâaèéêuö]\S*")},
    "f125": {"reconnaître": (r"\b[aeéèo]r['’]?[ck](?![hr])\w{0,3}n+\w*", r"\br[eèéiuë]?\w?['’]?(?:c|k|qu)(?![ham])\w{0,3}['’]?n\w*")},
    "f131": {"moment": (r"\bm[ou]+m[aâä]+n\w*", r"\bm[ou]+m[iïî]n\w*"), "vent": (r"\bvant\b", r"\b(?:[lʻ]['’]|li|lu|le|lé|el|èl|èche|ech|éch|ch['’]) ?v[iïî]nt\b")},
    "f133": {"mettre": (AUX + r"m[iïî]n[st]?\b", AUX + r"(?:m[iî][st]|m[eèé]t+(?:u|û|ou|ë)e?)\b")},
}
NOTE = {"f008": "S devant T dans « était »", "f077": "première phrase seulement", "f012": "O ouvert entravé dans « fort »", "f076": "même forme que f074 : l'imparfait en -eve se maintient ou cède", "f131": "graphies « vent, moment » non comptées, calquées sur le français", "f097": "devant « manteau, paletot, etc. »", "f099": "devant « manteau, paletot, etc. »",
        "f133": "prétérit ou participe", "f080": "seulement si le récit est au prétérit"}
EXCLUS = re.compile("français|deutsch|English|nederlands")


def lire():
    T = defaultdict(list)
    for r in csv.DictReader(open(RACINE / "data/produit/atlas_points.csv", encoding="utf-8-sig")):
        try: lo, la = float(r["lon"]), float(r["lat"])
        except ValueError: continue
        if not (46.45 < la < 51.5 and -5.5 < lo < 7.7) or r["affiche"] != "1" or r["motif"] or not r["texte"] or r["texte_identique_a"] or EXCLUS.search(r["nom"]) or r["nom"] == "Paris": continue
        if r["dialecte_atlas"].split()[:1] in (["bre"], ["als"]): continue
        nom = re.sub(r"- ", "-", re.sub(r"\d+$", "", r["nom"])).strip()
        T[nom].append((r["id"], la, lo, "FR" if r["pays_atlas"].startswith(("France", "luxembourg france")) else "BE" if r["pays_atlas"].startswith("Belg") and not nom.startswith("Rieux") else "CH" if r["pays_atlas"].startswith("Su") else "GB" if la > 49 and lo < -2 else "FR", " ".join(r["texte"].split())))
    return T


def coder(T):
    sortie, classes = {}, defaultdict(Counter)
    for lieu, L in T.items():
        for t, mots in REGLES.items():
            un, zero = [], []
            for mot, (r1, r0) in mots.items():
                f1, f0 = ([m[0].strip() for *_, x in L for m in re.finditer(q, x[:140] if t == "f077" else x, re.I)] for q in (r1, r0))
                for f, k in ((f1, "1"), (f0, "0")): classes[t].update((k, mot, x.lower()) for x in f)
                if f1: un.append(f"{mot} : {', '.join(dict.fromkeys(f1[:4]))}")
                if f0: zero.append(f"{mot} : {', '.join(dict.fromkeys(f0[:4]))}")
            if v := valeur(len(un), len(zero)):
                sortie[lieu, t] = v, un, zero
                if t == "f074": sortie[lieu, "f076"] = v, un, zero
    return sortie, classes


def main():
    T = lire(); sortie, classes = coder(T)
    if "--formes" in sys.argv:
        for t, c in classes.items():
            for k in "10": print(t, k, ", ".join(f"{f} {n}" if n > 1 else f for (kk, m, f), n in c.most_common() if kk == k)[:900])
        return
    L = list(csv.reader(open(RACINE / "data/brut/matrice_etude.csv", encoding="utf-8-sig")))
    M = {x: r for r in L[4:] for x in r if re.fullmatch(r"f\d{3}", x)}
    noms, _ = charger_geonames(); ref = [(m[6], xyz(*m[1:3]), c) for c, m in localiser_etude(noms)[0].items()]
    bilan, pres = defaultdict(Counter), {}
    for lieu, X in T.items():
        if q := [(km(xyz(*X[0][1:3]), p), n, c) for n, p, c in ref if km(xyz(*X[0][1:3]), p) < 4]: pres[lieu] = min(q)
    for (l, t), v in sortie.items():
        if l in pres and (e := M[t][pres[l][2] + 9]) in ("0", "1"):
            bilan[t][v[0] == e] += 1
            if v[0] != e: print(f"  écart {t} {l} : étude {e}, texte {v}")
    print("accords :", sum(b[True] for b in bilan.values()), "écarts :", sum(b[False] for b in bilan.values()), "| points de l'étude :", sorted(pres))
    for t in [*REGLES, "f076"]: print(t, dict(Counter(v[0] for (l, tt), v in sortie.items() if tt == t)), "étude", dict(bilan[t]))
    neuf = []
    for (l, t), (v, un, zero) in sortie.items():
        if l in pres: continue          # déjà codé par l'étude, sur le même texte
        neuf.append(dict(lieu=f"{l}, atlas sonore", trait=t, valeur=v, source=f"AtlS {' '.join(dict.fromkeys(x[0] for x in T[l]))}", statut=STATUT, note=" / ".join(filter(None, ("; ".join(un), "; ".join(zero)))) + (f" ; {NOTE[t]}" if t in NOTE else "") + " ; relevé dans le texte"))
    print(len(neuf), "valeurs,", len({r['lieu'] for r in neuf}), "lieux nouveaux")
    if "--ecrire" in sys.argv:
        lignes = list(csv.DictReader(open(ZONE, encoding="utf-8-sig", newline="")))
        garde = [r for r in lignes if not (r["source"].startswith("AtlS ") and r["statut"] == STATUT)]
        with open(ZONE, "w", encoding="utf-8-sig", newline="") as g:
            w = csv.DictWriter(g, list(lignes[0]), lineterminator="\r\n"); w.writeheader(); w.writerows(garde + neuf)
        A = [r for r in csv.DictReader(open(AJOUTS, encoding="utf-8"))]; ici = {r["lieu"] for r in neuf}
        A = [r for r in A if not r["lieu"].endswith(", atlas sonore")] + [dict(lieu=f"{l}, atlas sonore", lat=X[0][1], lon=X[0][2], pays=X[0][3]) for l, X in T.items() if f"{l}, atlas sonore" in ici]
        with open(AJOUTS, "w", encoding="utf-8", newline="") as g:
            w = csv.DictWriter(g, ["lieu", "lat", "lon", "pays"], lineterminator="\n"); w.writeheader(); w.writerows(A)


if __name__ == "__main__":
    main()

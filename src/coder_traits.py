"""Code des traits de Boula de Mareüil et al. (2025) depuis les transcriptions
orthographiques de l'atlas sonore. Valeurs : 1, 0, ou vide si le texte ne tranche pas.

Usage, depuis la racine du projet :  python src/coder_traits.py

Lit    data/brut/matrice_etude.csv, data/brut/textes.json
Écrit  data/produit/codage_long.csv      une ligne par case codée, avec sa source
       data/produit/matrice_enrichie.csv  matrice de l'étude + nouveaux points
       data/produit/traits.csv            liste des 145 traits et mode de codage
"""
import csv, json, re
from pathlib import Path
B = r"(?<![\w’'])"
# id: (motif présent -> 1, motif contraire -> 0) ; aucun des deux -> vide
R = {
 "f002": (B+r"(pus|plus|p[iì]) f", B+r"(mai|mei|mès|mae) [fh]"),
 "f003": (r"\bch(ascun|acun|aquin|ap\b|aut)|[eé]schau|ch[aâ]vâ", r"\bcad|\bcap\b|scau|calor|\bcauh"),
 "f004": (r"\bso[lr](elh|eu|ei|élh|éll?)\b", r"\bsol\b"),
 "f005": (r"\b(esteu|ét[eé]t|étot|èstéve|estava)\b", r"\b[eèé]r(a|e|ia|i[aà])?\b"),
 "f006": (r"\bc(h)?(ad)?a?scun\b|\bchacun|\bchaquin", r"\bcadun\b"),
 "f010": (r"\b(hòrt|har|hèr|hant)\b|b[ou]h[aà]", r"\bf(ò|o)rt\b"),
 "f019": (r"\bsor(elh|eu)", r"\bsol"),
 "f022": (r"\beth\b|èth\b", r"mant(è|e|é|ia)(l|lh|u)\b|\bmanto\b"),
 "f023": (r"mant(è|e|ia)u\b", r"mant[èeé]l(h)?\b"),
 "f057": (r"\bua\b", r"\buna\b|tramontana|tramountano"),
 "f072": (r"\b(dins|dens|dinc|den)\b", r"\b(hens|ënt|en)\b"),
 "f081": (r"\b\w{3,}(cè|què|iè|èc|ec)\b", r"\b\w{3,}[èe]t\b"),
 "f085": (r"\b(a|à|s'a|an|l'ant|at) (\w+ )?\w{3,}(at|ut|à|ù|ai)\b.*\b(a|à|an|at) \w{3,}(at|ut|à|ù|ai)\b", r"\b(bis[ae]|sole\w+|sorelh|vent|aura|cisampa|mistrau)\b[^.;]{0,25}\w+(èt|et|èc|cè|què|ec)\b"),
 "f087": (r"\b(v[oi]\w*|chamin|m\w+)aire\b", r"viat?jador|voia(t|tg|g)j?(or|ur|uer|eur)\b|viatgèr"),
 "f097": (r"\b(son|sun|sòn) (mant|saile|abre|abric)", r"\bseu\b"),
 "f101": (r"\b(lo|la|era|eth|l) (son|sua|sòn) ", r"(?<!lo )(?<!eth )\b(son|sun) (mant|saile|abre)"),
 "f102": (r"\bsi (deb|met)", r"\bs[eë] \w+(av|èt|et|ev|an)"),
 "f104": (r"\bpaletot\b", r"\bmant|\bsaile|\babr"),
 "f106": (r"con\w*(istre|itre|eùtre|âte)\b", r"con\w*(sser|sher)\b"),
 "f108": (r"\b\w{3,}(er|é|è) (de|a) tot|\bs[o]f\w*er\b", r"\bb[ou][fh]ar\b|\bsouflâ\b"),
 "f120": (r"\bp[a-zéèòôù]*[rm]+[iìe]+[eèé]*r\b", r"$^"),
}
def code(t):
    t = re.sub(r"\s+", " ", t.lower().replace("’", "'"))
    o = {}
    for k, (y, n) in R.items():
        a, b = bool(re.search(y, t)), bool(re.search(n, t))
        o[k] = "1" if a else "0" if b else ""
    return o

RACINE = Path(__file__).resolve().parent.parent
BRUT, PROD = RACINE / "data/brut", RACINE / "data/produit"
COL0 = 9    # première colonne de point dans la matrice de l'étude
LIG0 = 4    # première ligne de trait
POINTS_OC = ["gas", "gas_1", "lan", "pro", "noc", "noc_1", "cro"]

def ecrire(nom, lignes):
    with open(PROD / nom, "w", newline="", encoding="utf-8-sig") as f:
        csv.writer(f).writerows(lignes)

def valider(refs, traits, codes):
    ok = tot = vides = 0; err = []
    for p in refs:
        c = code(p["texte"]); i = codes.index(p["ref"])
        for x in traits:
            if x[0] not in c: continue
            if c[x[0]] == "" or x[i] == "NA": vides += 1; continue
            tot += 1
            if c[x[0]] == x[i]: ok += 1
            else: err.append(f"{x[0]} {p['ref']} : codé {c[x[0]]}, étude {x[i]}")
    print(f"validation : {ok}/{tot} = {ok/tot:.0%}, indécidables {vides}")
    for e in sorted(err): print("  écart", e)

def main():
    with open(BRUT / "matrice_etude.csv", encoding="utf-8") as f: r = list(csv.reader(f))
    pts = json.loads((BRUT / "textes.json").read_text(encoding="utf-8"))
    codes, traits = r[1], r[LIG0:]
    PROD.mkdir(exist_ok=True)
    valider([p for p in pts if p.get("ref")], traits, codes)
    new = [(p, code(p["texte"])) for p in pts if not p.get("ref")]
    n = len(codes) - COL0
    ent = [["id", "type", "innovation"] + codes[COL0:] + [p["code"] for p, _ in new],
           ["", "", "point"] + r[3][COL0:] + [p["nom"] for p, _ in new],
           ["", "", "dialecte"] + r[0][COL0:] + [p["dial"] for p, _ in new],
           ["", "", "longitude"] + [""] * n + [p["lon"] for p, _ in new],
           ["", "", "latitude"] + [""] * n + [p["lat"] for p, _ in new]]
    ecrire("matrice_enrichie.csv", ent + [[x[0], x[2], x[3]] + x[COL0:] + [c.get(x[0], "") for _, c in new] for x in traits])
    ecrire("codage_long.csv", [["point", "trait", "valeur", "source", "methode", "statut"]] +
           [[p["code"], k, v, "atlas LISN", "texte", "auto_non_relu"] for p, c in new for k, v in c.items() if v])
    oc = [codes.index(c) for c in POINTS_OC]
    ecrire("traits.csv", [["id", "type", "innovation", "contexte", "varie_en_oc", "codable_par_texte"]] +
           [[x[0], x[2], x[3], " | ".join(v for v in x[4:COL0] if v), int(len({x[i] for i in oc}) > 1), int(x[0] in R)] for x in traits])
    print(f"nouveaux points : {len(new)}, traits codables par le texte : {len(R)}/{len(traits)}")

if __name__ == "__main__":
    main()

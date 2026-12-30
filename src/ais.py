"""Code les traits d'après des cartes de l'AIS (Sardaigne, sud de l'Italie, Sicile) lues une à une sur NavigAIS (https://navigais-web.pd.istc.cnr.it).

Usage, depuis la racine :  python src/ais.py            compte, compare à l'étude, n'écrit rien
                           python src/ais.py --ecrire   remplace ses propres lignes encore « à revoir » dans etudes_zone.csv

Lit data/brut/ais/*.csv : carte, titre, mot, point, api, lecteur. Une lecture se corrige dans ce fichier, puis on relance.
Un mot compte une fois ; un mot aux deux résultats au même point ne compte pas. Source écrite « AISn pt 937 », pour ne pas la mêler à VerbaAlpina (« AIS pt »).
"""
import csv, re, sys
from collections import Counter, defaultdict

from maillage import RACINE, charger_geonames, choisir, cle, dans_emprise, km, localiser_etude, xyz
from tppsr import STATUT, ZONE, valeur
from verbaalpina import AJOUTS

V = "[aeiouɛɔãõũ]"
JAMAIS = "(?!)"
K = "[kɡɣχʔ]"
ARTICLE = {m: (r"^(?:[ae] )?i?s?s[aou]s? |^s [iɔa]|^is |^sas? ", r"^(?:a )?[lr][aeiu] |^(?:a )?(?:l+|r|ʎ)?[aeiouɔə] (?!s[aou] )") for m in ("chien", "poule", "clé", "soleil", "lune", "échelle", "feuille", "feu")}
PLURIEL = {"chien": ("li .*i$|; (?:[lrʎj]?[ieə]|u) .*[iəj]$", "s[ae]?$"), "clé": ("l[ei] .*i$|; (?:[lrʎj]?[ieə]|u) .*[iəej]$", "; .*[sz]e?$|^is .*s$"), "fleur": ("li .*i$|; (?:[lrʎj]?[ieə] )?.*[iə]$", "(?:; |^|i ).*r?[eo]?is$|es$"), "feuille": ("li .*i$", "; .*a[sz]a?$")}
# trait : {mot : (forme qui vaut 1, forme qui vaut 0)}
REGLES = {
    "f003": {"chien": ("(?:tʃ|ts|ʃ)[ãi]?", f"{K}w?[aãæɛeɔ]"), "vache": ("(?:tʃ|ts|ʃ)a?$", "(?:kk?|ʔ)[aə]?(?:sa)?$")},
    "f007": {"échelle": ("^(?:s )?i[sχ]", "a (?:[sʃ]k|χχ)")},
    "f008": {"échelle": (JAMAIS, "[sʃ]k")},
    "f010": {"feu": ("ssu o|u h", "[fv][oɔwu]"), "feuille": ("^s[a]? ɔ", "[fv]ɔ|foʈ"), "fils": ("^h", "f[iye]")},
    "f011": {"feu": ("ssu o", "[fv][oɔwu]|u h"), "feuille": ("^s[a]? ɔ", "[fv]ɔ|foʈ"), "fils": (JAMAIS, "^h|f[iye]")},
    "f012": {"nuit": ("n[wj]", "n(?:[oɔ]|ɛe)tt"), "sept": ("s[ij]ɛ", "sə?[ɛea]tt?")},        # Ŏ et Ĕ sans -u ni -i final
    "f013": {"feu": ("f[wu][oɔɛeə]|hu", "[fv]?[oɔ][kɡɣχʔ][uoə]"), "cent": ("[ij][ɛeaə]n", "^(?:t?ʃ|k)[ɛe]n"), "dents": ("[ij][ɛeaə]n", "[dðtrɽ][ɛe]n"), "huit": ("(?:w[oɔɛ]|u[oaə])t|wojt", JAMAIS)},
    "f014": {"poule": ("ʎ|gaj", "ɖɖ?|ll|dd?i"), "vache": ("^kija", "ɖ|ll|dd?a")},
    "f015": {"lune": ("ʎ", "a l")},
    "f016": {m: (z, u) for m, (u, z) in ARTICLE.items()},
    "f017": ARTICLE,
    "f019": {"soleil": ("s[oɔu][rɽ]", "[sz][oɔua][lw]|sovəl"), "échelle": ("[aɛ][rʀɽ][aɛ]", "[aɔɛ]l|aw")},
    "f033": {"lune": ("[lr]y", "[lrʀ][uũ]")},
    "f034": {"fleur": ("[fvʃ]r", "[fv][lij]|[ʃçj][ouɔaœɛ]"), "clé": (f"{K}r", f"{K}l|tʃ|a j|[cɟç]")},
    "f035": {"fleur": ("[fv][ij]|[ʃçj][ouɔaœɛ]", "[fvʃ][rl]"), "clé": ("tʃ|a j|[cɟç]", f"{K}[rl]")},
    "f038": {"fleur": ("fj", JAMAIS), "clé": ("[cɟç]", JAMAIS)},
    "f046": {"nuit": ("nutt[aɛ]", "nott[aɛ]"), "feu": (JAMAIS, "[fh][oɔ]kul")},
    "f048": {"poule": ("ɖ|dd|adi", "ll"), "vache": ("ɖ|dd|eda", "ll")},
    "f049": {"poule": ("dd|adi", "ɖ"), "vache": ("dd|eda", "ɖ")},
    "f051": {"feu": ("o[ɡɣ]+[uw]", "[oɔuɛeə][kχʔ](?!ul)")},
    "f054": {"chien": ("^(?:su|lu) [ɣɡχ]", "^[slrʎ]?[uoə] k"), "poule": ("a β", "a p")},
    "f057": {"chien": ("ãi", "an[ei]"), "poule": ("ĩa", "[ijy][nɲ]n?[aə]"), "nuit": ("^ũa", "^una"), "lune": ("ũa$", "una$")},
    "f059": {"nuit": ("jt", "tt"), "huit": ("jt", "tt")},
    "f060": {"nuit": (JAMAIS, "tt|jt"), "huit": ("tʃ", "tt|jt")},
    "f061": {"nuit": ("tt[eiəoua]", "jt"), "huit": ("tt", "jt"), "sept": ("tt", JAMAIS)},
    # [ə] final compte comme une chute, comme dans l'étude (Naples, Isernia = 1)
    "f088": {"nuit": (r"tt?$|^(?:i?n?a )n\S{1,2}ttə$", r"[oɔ]tt[eiu]$"), "cent": ("n[td]?ə?$", "n[td][uoi]$"), "feu": ("[kw]ə?$", "[kɡɣχʔ][uo]$"), "dents": ("n[td]ə?$|tʃ$", "n[tdɟ]i$"),
             "quand": ("n[nd]?ə?$", "n[nd][uo]$"), "sept": ("tt?ə?$", "tt?[eiu]$"), "huit": ("tt?ə?$", "tt?[uo]$")},
    "f096": PLURIEL,
    "f111": {m: (f"^(?:a )?[uoɔ] {c}" if g == "m" else f"^a {c}", f"^(?:a )?(?:l+|r|ʎ)[uoaə] {c}") for m, g, c in (("chien", "m", "k"), ("feu", "m", "[fh]"), ("soleil", "m", "s"), ("poule", "f", ""), ("clé", "f", ""), ("échelle", "f", "[sʃ]"))},
    "f115": {"cent": ("nd", "nt[uə]"), "dents": ("n[dɟ]", "nt[iə]"), "poindre": ("nd", "nt")},
    "f116": {"quand": ("nn|anə$", "nd")},
    "f118": {"échelle": ("ʃk", "sk"), "poindre": ("ʃp", "sp")},
    "f126": {"dents": (r"^\S+ [rɽ]", r"^\S+ [dðt]")},
    "f144": {"cent": ("^t[ʃs]|^ʃ|^s", "^k")},
    "f145": {"vache": (f"{V}ka", "kk|tʃtʃ"), "nuit": ("[oɔ]t[ei]?$", "tt"), "sept": ("[ɛe]tu?$", "tt"), "poule": ("a[dɖ]i", "ll|ɖɖ|dd")},
}
# Faeto (francoprovençal) et Guardia Piemontese (occitan) : diphtongue et -tt- de ces mots dépendent d'un [jt] plus ancien ou du contact, la règle ne peut pas trancher
ECARTE = {(p, t) for p in ("715", "760") for t in ("f012", "f059", "f060", "f061")} - {("760", "f060")}
NOTE = {"f007": "« sa skala » : aucune voyelle après l'article", "f016": "article défini", "f017": "article défini", "f019": "r intervocalique particulier noté à Milis",
        "f051": "d'après le seul mot « feu »", "f054": "initiale après l'article", "f118": "S devant consonne sourde", "f013": "diphtongue devant -U ou -I seulement ; [u] et [i] monophtongues non comptés", "f088": "[ə] final compté comme chute, comme dans l'étude", "f111": "article défini", "f126": "D initial de DENTES après l'article", "f145": "d'après la longueur notée par l'AIS"}


def coder():
    F = defaultdict(lambda: defaultdict(list))
    for f in sorted((RACINE / "data/brut/ais").glob("*.csv")):
        for r in csv.DictReader(open(f, encoding="utf-8")): F[r["point"]][r["mot"]] += [r["api"]]
    sortie = {}
    for p, mots in F.items():
        for t, regles in REGLES.items():
            if (p, t) in ECARTE: continue
            un, zero = [], []
            for mot, (r1, r0) in regles.items():
                f1, f0 = (any(re.search(q, x) for x in mots.get(mot, ())) for q in (r1, r0))
                if f1 != f0: (un if f1 else zero).append(f"{mot} [{'; '.join(mots[mot])}]")
            if v := valeur(len(un), len(zero)): sortie[p, t] = v, un, zero
        if sortie.get((p, "f013"), "0")[0] != "0" and sortie.get((p, "f012"), "?")[0] != "0": del sortie[p, "f013"]       # diphtongue peut-être spontanée
    return sortie


def main():
    sortie = coder(); noms, _ = charger_geonames()
    for t in REGLES: print(t, {k: " ".join(p for (p, tt), v in sortie.items() if tt == t and v[0] == k) for k in ("1", "0", "1/0") if any(tt == t and v[0] == k for (_, tt), v in sortie.items())})
    lignes = list(csv.DictReader(open(ZONE, encoding="utf-8-sig", newline="")))
    lieu = {r["point"]: r["localite"] for r in csv.DictReader(open(RACINE / "data/brut/negation/ais_localites.csv", encoding="utf-8-sig"))}
    lieu |= {r["source"].split()[3]: r["lieu"] for r in lignes if r["source"].startswith("Neg22 AIS pt ")}       # même nom que pour f091
    place = {r["lieu"]: (float(r["lat"]), float(r["lon"])) for r in csv.DictReader(open(AJOUTS, encoding="utf-8"))}
    for n in {lieu[p] for p, _ in sortie} - set(place):       # nom simple, donné par GeoNames
        place[n] = choisir([r for r in noms[cle(n)] if dans_emprise(r, "AISn")])[0][1:3]
    L = list(csv.reader(open(RACINE / "data/brut/matrice_etude.csv", encoding="utf-8-sig")))
    M = {x: r for r in L[4:] for x in r if re.fullmatch(r"f\d{3}", x)}
    accord = 0
    for col, m in localiser_etude(noms)[0].items():
        for (p, t), v in sortie.items():
            if km(xyz(*place[lieu[p]]), xyz(*m[1:3])) < 6 and (e := M[t][col + 9]) in ("0", "1"):
                if v[0] == e: accord += 1
                else: print(f"  écart {t} {m[6]} {e} / {lieu[p]} {v}")
    print(accord, "accords avec l'étude à moins de 6 km")
    garde = [r for r in lignes if not (r["source"].startswith("AISn ") and r["statut"] == STATUT)]
    neuf = [dict(lieu=lieu[p], trait=t, valeur=v, source=f"AISn pt {p}", statut=STATUT,
                 note=(f"{len(un)} mots contre {len(zero)} ; " if un and zero else "") + " / ".join(", ".join(x) for x in (un, zero) if x) + (f" ; {NOTE[t]}" if t in NOTE else "") + " ; lecture de Claude sur la carte")
            for (p, t), (v, un, zero) in sortie.items()]
    print(len(neuf), "valeurs,", len({r["lieu"] for r in neuf}), "lieux")
    if "--ecrire" in sys.argv:
        with open(ZONE, "w", encoding="utf-8-sig", newline="") as g:
            w = csv.DictWriter(g, list(lignes[0]), lineterminator="\r\n"); w.writeheader(); w.writerows(garde + neuf)


if __name__ == "__main__":
    main()

"""Code les traits lisibles dans les Tableaux phonétiques des patois suisses romands (1925), 62 points, 480 mots en API.

Usage, depuis la racine :  python src/tppsr.py            compte les valeurs, compare à etudes_zone.csv, n'écrit rien
                           python src/tppsr.py --formes   montre les formes rangées dans chaque classe, pour contrôler les règles
                           python src/tppsr.py --ecrire   remplace ses propres lignes encore « à revoir » dans etudes_zone.csv

Lit data/brut/tppsr/formes.csv, tiré de https://github.com/lexibank/tppsr (CC BY 4.0) : numéro, mot, étymon, lieu, notation d'origine, API.
Chaque trait repose sur plusieurs mots. Valeur : docs/codage.md, règles 2 et 3 (`1/0` à deux mots de chaque côté, ou un contre un).
"""
import csv, re, sys, unicodedata
from collections import Counter, defaultdict
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
ZONE = RACINE / "data/brut/etudes_zone.csv"
AJOUTS = RACINE / "data/brut/lieux_ajoutes.csv"     # lieux que GeoNames ne donne pas, ou pas sans ambiguïté
STATUT = "attesté au point, proposé par Claude, à revoir"
T = "\u0303"                                # tilde : voyelle nasale
V = "[aeiouyøœɔɛɪʊʏʉæɑɒəɐɞʌ]"
FIN_A = (137, 201, 99, 189, 421, 151, 251)  # laine, farine, porte, herbe, tête, corde, prune ; pas « vache » : -A s'y réduit régulièrement après palatale
CH = "ts|tʃ|tɕ|cç|c|s|ʃ|ɕ|tʲ|tθ|θ"
CA = (2, 56, 178, 462, 174, 147, 180)      # chaud, champ, chèvres, chat, cheval, char, cher
CA2 = (2, 56, 462, 174, 147)               # sans chèvres ni cher : [i] ou [j] suivant y donne [tʃ] partout, même là où CA > [ts]
PAL = "ts|tʃ|tɕ|cç|dz|dʒ|dʑ|θ|ð|ç|s|ʃ|z|ʒ|f"
def debut(mots, un, zero): return {m: (f"^({un})", f"^({zero})") for m in mots}
def fin(mots, un, zero): return {m: (f"({un})$", f"({zero})$") for m in mots}

SEVE = {257: (f"^[sʃ]{V}+v", f"^[sʃ]{V}+[pb]"), 119: (f"^(k|tʲ){V}+v", f"^k{V}+p"), 65: (f"^[rʀ]{V}+v", f"^[rʀ]{V}+p"), 317: (f"^[sʃ]{V}+v", f"^[sʃ]{V}+p")}  # sève, cuve, rive, savoir

# trait : {numéro du mot: (motif pour 1, motif pour 0)}, motifs lus sur le dernier mot de la réponse ; aucun des deux : forme non comptée
REGLES = {
    "f003": {**debut(CA, CH, "k"), 176: (f"^v?w?{V}+({CH})", f"^v{V}+k")},
    "c02a": {**debut(CA2, "ts|s|θ|tθ", "tʃ|tɕ|cç|c|ʃ|ɕ"), 176: (f"^v?w?{V}+(ts|s|θ|tθ)", f"^v{V}+(tʃ|tɕ|cç|c|ʃ|ɕ)")},
    "c02b": {**debut(CA2, "s|ʃ|θ|ɕ", "ts|tʃ|tɕ|cç|tθ"), 176: (f"^v?w?{V}+(s|ʃ|θ|ɕ)", f"^v?w?{V}+(ts|tʃ|tɕ|cç|tθ)")},
    "f136": {**debut(CA2, "θ", "ts|tʃ|tɕ|cç|s|ʃ|ɕ"), 176: (f"^v{V}+θ", f"^v?w?{V}+(ts|tʃ|tɕ|cç|s|ʃ|ɕ)")},
    "f007": {m: ("^[eɛəɪia]", "^s[ptk]") for m in (272, 32, 66)},                        # épines, étoiles, étroite
    "f008": {421: (f"^t{V}+t", "[sʃ]t"), 272: ("^[eɛəɪia]p", "[sʃ]p"), 32: ("^[eɛəɪia]t", "[sʃ]t"), 95: (f"{V}t", "[sʃ]t"), 417: (f"^k{V}+t", "[sʃ]t")},
    "f010": debut((187, 201, 95, 195), "h", "f"),                                         # foin, farine, fenêtre, feuille
    "f025": fin((126, 455), "[eɛ][iɪ]?", "[oɔ]"),                                         # couteau, oiseau
    "f026": fin((126, 455), "[oɔ]", "[eɛiɪ]"),
    "f031": debut((331, 470), f"k{V}|tʲ", "kw"),                                             # quand, quatre
    "f032": debut((471, 480, 210), "ʃ|tʃ", "s|θ|ts"),                                     # cinq, cent, cendres
    "f033": {m: (f"[yʏʉ]{T}?k?$", f"[uʊ]{T}?k?$") for m in (218, 430, 102, 243, 175)},    # cru, nu, perdu, bu, vendu
    "f035": debut((103, 234, 41, 261, 240, 270), "a?r?(kʎ|gʎ|klʲ|glʲ|kʲ|dʲ|çl?ʲ?|tʲ|ʎ|j|kj|gj|θ|ð)|p[ʎjçθʝ]|plʲ", "kl(?!ʲ)|gl(?!ʲ)|pl(?!ʲ)"),
    "f038": debut((240, 242, 270, 461, 323, 340, 10), "pj|pç|pʝ", "pʎ|pl|pθ|pʟ|pf"),         # plein, pleine, plante, plumes, pleurer, pleure, pleut
    "f042": fin((315, 58, 167, 323, 324), f"{V}{T}?", "[rʀ]"),                            # chanter, passer, garder, pleurer, sauter
    "f051": SEVE,
    "f052": SEVE,
    "f053": debut((176, 233, 390, 294, 43, 379), "b", "v"),                               # vache, vin, venir, vigne, vent, veut
    "f056": fin((75, 215, 431, 233, 56, 480), f"{V}{T}{V}?{T}?[nŋ]?", f"{V}[nŋ]"),        # pont, pain, main, vin, champ, cent
    "f057": {31: (f"^l{V}+$", "[nŋ]"), 201: (f"^f{V}+r{V}+$", "[nŋ]"), 200: (f"^a?v?{V}+$", "[nŋ]"), 137: (f"^l{V}+$", "[nŋ]"), 272: (f"p{V}+$", "[nŋ]")},
    "f058": fin((215, 431, 233, 187, 278, 207), f"^[^{T}nŋ]*{V}", f"{T}.*|{V}[nŋ]"),    # pain, main, vin, foin, chien, charbon
    "f060": {m: (f"(tʃ|ts|tɕ|cç|dʒ){V}?$", f"[td]{V}*$") for m in (146, 66, 225)},        # droite, étroite, cuite
    "f064": {156: ("^[rʀ][^tdðθkʃ]*$", f"[tdðθ]{V}?$"), 136: ("^[sʃ][^tdðθkʃ]*$", f"[tdðθ]{V}?$"), 106: ("^p[^dʒ]*[dʒ][^tdðθkʃ]*$", f"[tdðθ]{V}?$")},   # roue, soie, perdue
    "f066": {m: (f"w[ɛeæaɔ]", f"^[^w]*{V}") for m in (213, 136, 135, 469, 284)},          # soif, soie, toile, trois, croit
    "f068": debut((167, 444, 401), "g", "v|w"),                                           # garder, guêpe, guérir
    "f088": {473: (f"^[sʃ]{V}+t?$", f"t{V}$"), **fin((75, 56, 233, 215), f"{T}{V}?{T}?[nŋ]?", f"{V}{T}?[tdpn]{V}")},   # sept, pont, champ, vin, pain
    "f108": fin((315, 167, 323, 324), "[eɛ]", "[aɑɒɔo]"),
    "f109": fin((304, 355), "[eɛ]", "[aɑɒɔo]"),                                           # chanté, arrivé
    "f135": debut((471, 480, 210), "θ", "s|ʃ|ts"),
    "f139": {**fin((276, 380, 277, 111, 333), f"({PAL})[iɪ]", f"({PAL})[eɛaæɑɒɔo]")},   # manger, changer, chasser, chercher, coucher
    "c10": {**debut((119, 415, 426), "tʲ|cç|c|kj|kʲ|kç|tɕ", "k[yʏʉøœ]")},                       # cuve, cœur, cul, si la voyelle est d'avant
    "c01a": {m: (f"(ə|[^aeiouyøœɔɛɪʊʏʉæɑɒəɐɞʌ{T}])$", "[aɑɒɔoeɛuʊ]$") for m in FIN_A},
    "c01b": {m: (f"[^aeiouyøœɔɛɪʊʏʉæɑɒəɐɞʌ{T}]$", "ə$") for m in FIN_A},
    "v03": {m: ("[ɔouʊ]$", "[aɑɒeɛə]$") for m in FIN_A},
    "k05": {m: ("[ɛe]$", "[aɑɒɔoəuʊ]$") for m in FIN_A},
    # relus le 31/12/2026
    "f005": {20: (f"^{V}?s?t", f"^j?[eɛiɪæ][rʀɾ]")},                                             # était
    "f011": debut((187, 201, 95, 195), "(?!)", "[fh]"),
    "f012": {99: (f"^p[wɥj]{V}", f"^p{V}[rʀ]"), 151: (f"^k[wɥj]{V}", f"^k{V}[rʀ]"), 189: (f"^j{V}[rʀ]", f"^{V}[rʀ]")},         # porte, corde, herbe
    "f015": debut((31, 450, 420), "ʎ", "l"),                                              # lune, loup, langue
    "f016": {-m: ("^l", "(?!)") for m in (75, 99, 151, 174)}, "f017": {-m: ("(?!)", "^l") for m in (75, 99, 151, 174)},
    "f019": fin((112, 135), "[rʀɾ]{V}?".replace("{V}", V), f"[lɫʎ]{V}?"),                              # pelle, toile
    "f034": debut((234, 240, 270, 461, 323), "[pk][rʀ]", "[pk]?ʲ?[lʎjçθ]"),
    "f036": debut((240, 270, 461, 323), "ʎ", "p"), "f037": debut((240, 270, 461, 323), "j", "p"),
    "f041": {**debut((240, 270, 461, 323), "ʃ", "p"), **debut((103, 234), "ʃ", "[kt]")},
    "f047": {312: (f"^t[uyʊʏ]", f"^t[oɔ]")},                                               # toutes
    "f115": {315: (f"^[^d]*{T}[nŋ]?d", f"^[^d]*{T}[nŋ]?t"), 299: (f"^[^d]*{T}[nŋ]?d", f"^[^d]*{T}[nŋ]?t")},                    # chanter, chante
    "f116": {175: (f"{T}?[nŋ]+[yʏu]$", f"{V}{T}?[nŋ]?d"), 210: ("(?!)", f"{V}{T}?[nŋ]?d")},                          # vendu, cendres
    "f134": debut((195,), f"f{V}+[xχh]", f"f[wj]?{V}+[ʎj]"),
}
NOTE = {"f051": "d'après P intervocalique, devenu [v]", "f038": "[pç] compté comme [pj] assourdi", "c02b": "affriquée = 0",
        "f139": "finales en [ie], [jɛ] non comptées", "c10": "devant voyelle d'avant", "c01a": "« vache » non compté : -A réduit après palatale dans tout le domaine"}
# un son concurrent dans ces mots, au même point, rend le trait sans réponse : ST > [θ] n'est pas une chute de S, S > [ʃ] partout n'est pas CE > [ʃ]
VETO = {"f008": ((421, 272, 32, 95, 417), f"{V}{T}?[θhf]"), "f032": ((473, 136, 213), "^ʃ")}
SUBORDONNE = {"c02a": "f003", "c02b": "f003", "f136": "f003", "c01b": "c01a"}   # sans objet si le parent vaut 0


def valeur(n1, n0):
    if not n1 + n0: return ""
    if min(n1, n0) >= 2 or n1 == n0: return "1/0"
    return "1" if n1 > n0 else "0"


def ecrire(chemin, lignes, **format):
    """Écrit à côté puis remplace : une interruption laisse l'ancien fichier entier."""
    tmp = chemin.with_suffix(".part")
    with open(tmp, "w", newline="", encoding=format["encoding"]) as f:
        w = csv.DictWriter(f, list(lignes[0]), lineterminator=format["fin"]); w.writeheader(); w.writerows(lignes)
    tmp.replace(chemin)


def ecrire_zone(lignes, ajouts={}):
    """Réécrit etudes_zone.csv, et lieux_ajoutes.csv avec les nouveaux `ajouts`. Seul un lieu qui ne sert plus à aucune ligne en sort.
    Une valeur validée par Sami l'emporte sur celle qu'un script repropose ; refus si une ligne validée manque ou a changé."""
    cle = lambda r: (r["lieu"], r["trait"], re.match(r"\w+", r["source"])[0])      # l'abréviation seule : pages et colonnes peuvent changer
    with open(ZONE, encoding="utf-8-sig", newline="") as f: validees = {tuple(r.values()) for r in csv.DictReader(f) if r["statut"] != STATUT}
    if perdues := validees - {tuple(r.values()) for r in lignes}: raise SystemExit(f"Rien n'est écrit : {len(perdues)} lignes validées seraient perdues, dont {sorted(perdues)[0]}")
    tranche = {cle(r) for r in lignes if r["statut"] != STATUT}
    lignes = [r for r in lignes if r["statut"] != STATUT or cle(r) not in tranche]
    lieux = {r["lieu"] for r in lignes}
    ecrire_ajouts({l: v for l, v in (lire_ajouts() | ajouts).items() if l in lieux})
    ecrire(ZONE, lignes, encoding="utf-8-sig", fin="\r\n")


def lire_ajouts():
    with open(AJOUTS, encoding="utf-8") as f: return {r["lieu"]: (r["lat"], r["lon"], r["pays"]) for r in csv.DictReader(f)}


def ecrire_ajouts(ajouts):
    """{lieu: (lat, lon, pays)}, liste complète"""
    ecrire(AJOUTS, [dict(lieu=l, lat=a, lon=o, pays=p) for l, (a, o, p) in sorted(ajouts.items())], encoding="utf-8", fin="\n")


def lire():
    formes = defaultdict(list)      # (lieu, numéro) -> [(mot, notation, API du dernier mot)]
    for r in csv.DictReader(open(RACINE / "data/brut/tppsr/formes.csv", encoding="utf-8")):
        api = unicodedata.normalize("NFD", r["api"]).replace("ː", "").replace("c\u0327", "ç").split("+")[-1]
        formes[r["lieu"], int(r["numero"])].append((r["mot"], r["notation"], api))
        if "+" in r["api"]: formes[r["lieu"], -int(r["numero"])].append((r["mot"], r["notation"], unicodedata.normalize("NFD", r["api"]).split("+")[0]))      # numéro négatif : l'article
    return formes


def coder(formes):
    """{(lieu, trait): (valeur, [formes pour 1], [formes pour 0])}"""
    sortie, classes = {}, defaultdict(Counter)
    for lieu in dict.fromkeys(l for l, _ in formes):
        for trait, mots in REGLES.items():
            un, zero = [], []
            for m, (r1, r0) in mots.items():
                for mot, _, api in formes.get((lieu, m), [])[:1]:       # première réponse seulement, les suivantes sont des variantes
                    k = "1" if re.search(r1, api) else "0" if re.search(r0, api) else "?"
                    classes[trait][k, mot, api] += 1
                    if k != "?": (un if k == "1" else zero).append(f"{mot} [{unicodedata.normalize('NFC', api)}]")
            v = valeur(len(un), len(zero))
            if trait in SUBORDONNE and sortie.get((lieu, SUBORDONNE[trait]), ("",))[0] in ("0", ""): v = ""
            if trait in VETO and any(re.search(VETO[trait][1], a) for m in VETO[trait][0] for _, _, a in formes.get((lieu, m), [])[:1]): v = ""
            if v: sortie[lieu, trait] = v, un, zero
    return sortie, classes


def main():
    assert [valeur(*x) for x in ((3, 1), (1, 1), (2, 5), (0, 2), (0, 0))] == ["1", "1/0", "1/0", "0", ""]
    sortie, classes = coder(lire())
    if "--formes" in sys.argv:
        for t, c in classes.items():
            for k in "10?":
                print(t, k, "|", " ".join(f"{m.split()[-1][:7]}:{unicodedata.normalize('NFC', a)}×{n}" for (kk, m, a), n in c.most_common() if kk == k)[:900])
        return
    for t in REGLES: print(t, dict(Counter(v[0] for (_, tt), v in sortie.items() if tt == t)))
    with open(ZONE, encoding="utf-8-sig", newline="") as f: lignes = list(csv.DictReader(f))
    # les lignes à page (« col. 315, p. 104 ») ont été relevées à la main : elles restent, avec leur page
    garde = [r for r in lignes if not (r["source"].startswith("TPPSR ") and " p. " not in r["source"] and r["statut"] == STATUT)]
    tenues = {(r["lieu"], r["trait"]) for r in garde if r["source"].startswith("TPPSR ")}
    for r in lignes:
        if r["source"].startswith("TPPSR ") and (v := sortie.get((r["lieu"], r["trait"]))) and v[0] != r["valeur"]: print("DIVERGE", r["lieu"], r["trait"], "ancien", r["valeur"], "nouveau", v)
    nouvelles = []
    for (l, t), (v, un, zero) in sortie.items():
        if (l, t) in tenues: continue
        compte = f"{len(un)} mots contre {len(zero)} ; " if un and zero else ""
        detail = " / ".join(", ".join(x) for x in (un, zero) if x)
        nouvelles.append(dict(lieu=l, trait=t, valeur=v, source="TPPSR col. " + ", ".join(str(abs(m)) for m in REGLES[t]), statut=STATUT,
                              note=compte + detail + (f" ; {NOTE[t]}" if t in NOTE else "")))
    print(len(nouvelles), "valeurs,", len({r["lieu"] for r in nouvelles}), "lieux")
    if "--ecrire" in sys.argv:
        ecrire_zone(garde + nouvelles)


if __name__ == "__main__":
    main()

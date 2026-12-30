"""Code les traits lisibles dans les formes d'atlas rassemblées par VerbaAlpina (AIS, ALF, ALD, ASLEF, ALJA, ALP) : arc alpin et ses marges.

Usage, depuis la racine :  python src/verbaalpina.py            compte, compare à l'étude, n'écrit rien
                           python src/verbaalpina.py --formes   montre les formes rangées dans chaque classe, pour contrôler les règles
                           python src/verbaalpina.py --ecrire   remplace dans etudes_zone.csv les lignes de ces atlas encore « à revoir »

Lit data/brut/verbaalpina/formes.csv et points.csv, extraits de la base VerbaAlpina 23/2 (CC BY-SA 4.0, https://data.ub.uni-muenchen.de/507/).
Une ligne par point et par atlas. Un mot compte une fois ; un mot aux deux résultats dans le même point ne compte pas.
ALP, cartes chaudière et étable : graphie normalisée, écartées.
"""
import csv, re, sys, unicodedata
from collections import Counter, defaultdict

from maillage import EMPRISES, RACINE, charger_geonames, choisir, cle, dans_emprise, km, localiser_etude, xyz
from tppsr import STATUT, ZONE, valeur

DOSSIER = RACINE / "data/brut/verbaalpina"
AJOUTS = RACINE / "data/brut/lieux_ajoutes.csv"     # lieux que GeoNames ne donne pas, ou pas sans ambiguïté
ATLAS = {"AIS": "AIS", "ALF": "ALF", "ALD-I": "ALD", "ALD-II": "ALD", "ASLEF": "ASLEF", "ALJA": "ALJA", "ALP": "ALP"}

# mot : cartes. « * » après une carte : seulement la question au pluriel, « ! » : seulement au singulier
MOTS = {
    "vache": "AIS1045 ALD-I756! ALF1349 ALJA593 ALP671 ASLEF3914", "vaches": "ALD-I756*", "chien": "AIS1097 ALF277", "cheval": "AIS1062 ALF269",
    "champ": "AIS1416 ALF225 ASLEF3607", "chat": "ALF250", "viande": "AIS993", "châtaigne": "AIS1291 ALF251", "chaudière": "AIS1210 ALD-I76 ASLEF4000",
    "chaîne": "ALF221", "chèvre": "AIS1079 ALP763 ASLEF1095", "lait": "AIS1199 ALD-I348! ALF746 ALJA675 ALP720", "lune": "AIS361 ALF788",
    "loup": "AIS434 ALF783", "lard": "AIS1095 ALF753", "mulet": "AIS1067", "cru": "AIS992 AIS993", "farine": "AIS255 ALF539", "foin": "ALD-I252 ALF586",
    "feuille": "AIS562 ALF559", "fourmi": "AIS464 ALF605", "épine": "AIS563 ALF476", "guêpe": "AIS463 ALF672", "épine (ALF)": "ALF476", "guêpe (ALF)": "ALF672", "écorce": "AIS564 ALF442", "mouche": "AIS477",
    "étable": "AIS1165 ALJA644 ALP704", "été": "AIS312 ALF491", "août": "AIS323 ALF47", "bois": "AIS530", "colare": "AIS1201 ALD-I139 ASLEF3930 ALP722", "salare": "AIS1217", "sel": "AIS1009",
    "macinare": "AIS254", "tuonare": "AIS396", "aile": "ALF18", "veau": "AIS1046! ALD-I791! ALJA595 ALP672", "veaux": "ALD-I791*", "agneau": "AIS1071 ALF11 ALJA717",
    "oiseau": "AIS513", "soleil": "AIS360 ALF1241", "oignon": "AIS1368", "cerise": "AIS1282 ALF217", "pleuvoir": "AIS366", "pluie": "ALF1039", "fleur": "ALF582 AIS256",
    "glace": "AIS381 ALF647", "gland": "AIS593 ALF648", "poivre": "AIS1010", "ortie": "AIS622", "vinaigre": "AIS1011", "vent": "AIS399 ALF1369", "vallée": "AIS428",
    "pain": "AIS986", "grenouille": "AIS453", "poule": "AIS1122", "mars": "AIS318", "pré": "AIS1415 ALF1087 ASLEF3608", "montagne": "AIS421 ALF874", "racine": "AIS558",
    "terre": "AIS420", "herbe": "ALF686", "porc": "ALF1061", "porc (AIS)": "AIS1088", "poule (LL)": "AIS1122", "écume": "ALP721 ALJA687", "présure": "ALP735 ALJA707", "fromage": "ALP769 ALP738 ALJA706", "écrémer": "ALP733"}
V = "[aeiouyøœɔɛɪʊʏʉæɑɒəɐɞʌ]"
N = "\u0303"
CH = "ts|tʃ|tjʃ|tɕ|cç|tç|cʃ|kç|kʲ|kɣ|c|st(?=[ɛøœaəã])|s|ʃ|ɕ|ç|tθ|θ|h"
VIDE = "(?!)"      # ne correspond à rien
S, TS = "ts|st|s|θ|tθ", "tʃ|tjʃ|tɕ|cç|tç|c|ʃ|ɕ|ç|kʲ"          # c02a : arrivés à la série dentale, ou restés palataux
def ca(un, zero):
    """CA latin : à l'initiale de « cheval, champ, chat, viande, châtaigne, chaîne », et dans « vache ».
    « Chivau » n'est pas compté : [tʃi] y paraît jusqu'en Provence, où « vaco » garde [k] : emprunt probable."""
    return {**{m: (f"^(?:{un}){f}", f"^(?:{zero}){f}") for m, f in (("cheval", f"j?(?!i){V}{N}?(?:v|{V}|w|l)"), ("champ", f"j?{V}{N}?[mnɲŋᵐⁿ]?p?(?:[sʃ]|$)"), ("chat", f"j?{V}t?s?$"),
             ("viande", f"j?{V}[rʀ]"), ("châtaigne", f"j?{V}(?:[sʃ]?t|{V}|h)"), ("chaudière", f"j?{V}[lɫɭuʊwd]?{V}?[dlð]"))},
            "vache": (f"^(?:v|vβ|uβ|β|b|w|u)?[aɑɔ](?:{un})j?{V}?[sʃ]?$", f"^(?:v|vβ|uβ|β|b|w|u)?[aɑɔ](?:{zero})j?{V}?[sʃ]?$")}
SC = {"épine": f"[eɛiɪəøœa]j?%s[pfx]{V}", "guêpe": f"^(?:g|v|w|b|gw)?{V}+j?%s[pf]{V}", "écorce": f"^{V}?%sk{V}+r", "mouche": f"^m{V}+%sk", "été": f"^[eɛiɪaɑ]%st(?!s|ʃ)", "châtaigne": f"^(?:k|{CH}){V}%st"}
SI = "[sʃzʒɕɿ]"
def sc(un, zero, mots): return {m: ((SC[m] if SC[m][0] == "^" else "^" + SC[m]) % un, (SC[m] if SC[m][0] == "^" else "^" + SC[m]) % zero) for m in mots}
FA = {"farine": f"^f{V}?r{V}*n", "lune": f"^[lʎʟ]{V}*n", "épine (ALF)": f"pj?{V}*n", "guêpe (ALF)": f"^(?:g|v|w|b){V}+j?{SI}?p", "aile": "^[aɑɔ][lrɾ]", "chèvre": "[vbw][rʀ]", "étable": f"^{SI}t{V}l", "grenouille": f"^[rʀ]{V}+n"}
def final(un, zero): return {m: (f"{x}(?:{un})$", f"{x}(?:{zero})$") for m, x in FA.items()}
INF = {"écrémer": f"^{V}?s?k[rʀ]{V}m", "colare": "^k[ouʊɔ]e?[lɭrɾʀ]?", "salare": "^[sʃhɕ][aɑ][lrɾ]", "macinare": "^m[aɑ][zʒsʃh][eiɪə]?n", "tuonare": "^tr?[ouʊɔøœ][nŋ]"}
PJ = f"p[jç]{V}"

REGLES = {
    "f003": ca(CH, "k(?!j)|kh"),
    "c02a": ca(S, TS), "c02b": ca("s|ʃ|ɕ|θ|ç", "ts|tʃ|tjʃ|tɕ|cç|tç|c|tθ"), "f136": ca("θ", "ts|tʃ|tjʃ|tɕ|cç|tç|c|s|ʃ|ɕ|ç"),
    "f007": {"épine": (f"^[eɛiɪəøœa]j?{SI}?[pfx]", f"^{SI}p"), "écorce": (f"^[eɛiɪəøœa]j?{SI}?[kg]", f"^{SI}k"), "étable": (f"^[eɛiɪəøœ]j?{SI}?t{V}", f"^{SI}t{V}"), "écume": (f"^[eɛiɪəøœ]{SI}?k{V}", f"^{SI}k{V}")},
    "f008": {**sc("", SI, ("guêpe", "écorce", "mouche")), "épine": (f"^[eɛiɪəøœa]j?[pfx]{V}", f"^{V}?{SI}[pf]"), "étable": (f"^[eɛiɪəøœ]j?t{V}", f"^{V}?j?{SI}t{V}"), "écume": (f"^[eɛiɪəøœ]k{V}", f"^{V}?{SI}k{V}")},
    "f010": {**{m: ("^h", "^f") for m in ("farine", "foin", "feuille", "fourmi")}, "fromage": (f"^h[rʀ]{V}m", f"^f[rʀ]{V}m")},
    "f011": {**{m: (VIDE, "^[fh]") for m in ("farine", "foin", "feuille", "fourmi")}, "fromage": (VIDE, f"^[fh][rʀ]{V}m")},
    # syllabe fermée : la diphtongue n'y est pas celle de la syllabe libre (type « cuore »)
    "f012": {"terre": (f"^t(?:j|i|ɪ)[eɛaɑæ]r+{V}$", f"^t[eɛæ]r+{V}$"), "herbe": ("^j[eɛ]rb", "^[eɛa]rb"), "porc": (f"^p(?:w|ɥ|u|j|i|y){V}(?:[rʀ]|k|ᵏ|t|$)", "^p[oɔ][rʀ][ktsʃᵏ]?$")},
    "f013": {"vent": (f"^v[jiɪ][eɛæ]n", "^v[eɛæ]n"), "porc (AIS)": (f"^p[wɥuijy][aɑɐeɛ][rʀ](?:k|t|ʃ|s)", "^p[oɔ][rʀ](?:k|t|ʃ|s|θ)\\S?s?[ouʊi]?$")},
    "f016": {"article": ("l", VIDE)}, "f017": {"article": (VIDE, "l")},
    "f015": {m: ("^ʎ", "^[lʟɫ]") for m in ("lune", "loup", "lard")},
    "f018": {"grenouille": (f"^ʀ{V}", f"^r{V}"), "racine": (f"^ʀ{V}", f"^r{V}")},                        # AIS seulement, l'ALF ne distingue pas toujours
    "f019": {"colare": ("^k[ouʊɔ][rɾʀ][aɑɛe]", "^k[ouʊɔ][lɭ]˺?[aɑɛe]"), "aile": (f"^[aɑɔ][rɾ]{V}+$", f"^[aɑɔ][lɿ]{V}+$"), "salare": ("^[sʃhɕ][aɑ][rɾ][aɑɛe]", "^[sʃhɕ][aɑ]l[aɑɛe]")},
    "f021": {"chaudière": (f"^(?:k|{CH})j?(?:[aɑɔo][uʊw]|[uʊo])(?:[dð]|l$)", f"^(?:k|{CH})j?[aɑouʊ][lɫɭ][dð]")},
    "f025": {m: ("[^jiɪ][eɛ]$", f"[oɔøœ]$|[eɛ][wuʊlɫʎrt]$") for m in ("veau", "agneau")},
    "f026": {m: ("(?:v|ɲ|d)[jʝ]?[oɔøœ]$", "[eɛ][lɫʎwuʊrt]?$") for m in ("veau", "agneau")},
    "f023": {m: ("[eɛ](?:u|w|ʊ)[oɔ]?$", "[eɛ](?:l|ɫ|ʎ|ɭ|r|t|j)?[oɔ]?$") for m in ("veau", "agneau")},
    "f022": {m: (VIDE, "[eɛ](?:l|ɫ|ʎ|ɭ|r|w|u|ʊ)[oɔ]?$") for m in ("veau", "agneau")},      # « agnet » peut être un diminutif : jamais 1
    "f032": {"oignon": (f"^ʃ{V}", f"^(?:tʃ|ts|s|θ|tθ|tɕ){V}"), "cerise": (f"^ʃ{V}", f"^(?:tʃ|ts|s|θ|tθ|tɕ){V}")},
    "f135": {"oignon": (f"^t?θ{V}", f"^(?:tʃ|ts|s|ʃ|tɕ){V}"), "cerise": (f"^t?θ{V}", f"^(?:tʃ|ts|s|ʃ|tɕ){V}")},
    "f144": {"oignon": (f"^(?:ʃ|tʃ|ts|s|θ|tθ|tɕ){V}", f"^k{V}"), "cerise": (f"^(?:ʃ|tʃ|ts|s|θ|tθ|tɕ){V}", VIDE)},          # « kerscha », emprunt à l'alémanique
    "f033": {"lune": ("^[lʎʟ][yʏøœ]", "^[lʎʟ][uʊo]"), "mulet": ("^m[yʏøœ]+[lj]", "^m[uʊ]+[lj]"), "cru": ("^kr[yʏøœ]", "^kr[uʊo]"), "écume": ("k[yʏ]m", "k[uʊ]m"), "présure": ("p[rʀ].z[yʏøœ][rʀɹ]", "p[rʀ].z[uʊ][rʀɹ]")},
    "f034": {m: ("^[pfkh][rɾʀ]", "^[pfkh][lʎjçɭ]") for m in ("pluie", "pleuvoir")} | {"fleur": ("^fr[ouøœ]", "^f[lʎj]")},
    "f036": {m: (f"^ʎ{V}", "^(?:p|k|tʃ|c|ʃ)") for m in ("pluie", "pleuvoir")}, "f037": {m: (f"^j{V}", "^(?:p|k|tʃ|c|ʃ|ʎ)") for m in ("pluie", "pleuvoir")},
    "f041": {**{m: (f"^ʃ{V}", "^(?:p|k|tʃ|c|ʎ|j)") for m in ("pluie", "pleuvoir")}, "fleur": ("^ʃ[uʊoø]r", "^f[lʎjr][ouøœ]")},
    "f048": {"veau": ("[eɛ]ɖ+[ou]?$", "^[vb](?!.*[eɛ]ɖ+[ou]?$).*[eɛ]"), "poule (LL)": ("ɖ", f"^(?:g|dʒ|dʑ|j|k|ɟ){V}[lʟɭ]")},
    "f134": {"feuille": (f"^[fhɸ]{V}.*[xχ]", f"^[fhɸ].*(?:ʎ|j|ʟ|ʝ){V}?s?$")},
    "f035": {"pleuvoir": (f"^(?:p[jçʎʃ]|tʃ|ʃ|c|kj){V}", "^pl"), "pluie": (f"^(?:p[jçʎθʃ]|tʃ|ʃ|kj){V}", "^pl"), "fleur": (f"^(?:f[jʎ]|ʃ|ɕ|sj|hj){V}", "^(?:fl|hl)"),
             "glace": (f"^(?:gʎ|gj|dʒj?|dʑ|dj|ʎ|j|ʒ){V}", f"^[gd]l{V}"), "gland": (f"^a?(?:gʎ|gj|dʒj?|dʑ|dj|ʎ|j|ʒ){V}", f"^a?gl{V}")},
    "f038": {"pleuvoir": (f"^(?:{PJ}|tʃ|kj|c)", "^p[lʎ]"), "pluie": (f"^(?:{PJ}|tʃ|kj|c)", "^p[lʎ]")},
    "f039": {"pleuvoir": (f"^(?:kj|c){V}", "^(?:p[ljʎ]|tʃ)"), "pluie": (f"^(?:kj|c){V}", "^(?:p[ljʎ]|tʃ)")},
    "f040": {"pleuvoir": (f"^p?tʃ{V}", "^(?:p[ljʎ]|kj|c)"), "pluie": (f"^p?tʃ{V}", "^(?:p[ljʎ]|kj|c)")},
    # accent noté « ' » devant la voyelle : les infinitifs se distinguent ainsi de la 3e personne
    "f042": {m: (f"@{x}'[aɑæɐɛe]$", f"@{x}'[aɑæɐɛe][rʀɾl][eiɪə]?$") for m, x in INF.items()},
    "f089": {m: (f"@{x}'[aɑæɐɛe][rʀɾl]?$", f"@{x}'[aɑæɐɛe]r+[eiɪəu]$") for m, x in INF.items()},
    "f044": {"colare": ("^k[ouʊɔ]e?˺?[ij]?[aɑɛe]", "^k[ouʊɔ][lɭrɾʀ]˺?[aɑɛe]"), "aile": (f"^aa$", f"^[aɑɔ][lrɾɿ]{V}+$")},
    "f046": {"colare": ("^k[uʊ][lɭrɾʀ]", "^k[oɔ][lɭrɾʀ]"), "fourmi": ("^f[uʊ]r", "^f[oɔ]r"), "montagne": (f"^m[uʊ]{N}? ?[nŋ]?t[aɑɔ]", f"^m[oɔ]{N}?n?t[aɑɔ]")},
    "f051": {"fourmi": (f"^f.*m[iɪyøʏe]+(?:[gɣ]{V}*|j?[aɑɐəɛeɔ])$", f"^f.*m[iɪyøʏe]+k{V}$"), "ortie": (f"^[ouʊyʏøɔ]rt[iɪyøʏe]+(?:[gɣ]{V}*|j?[aɑɐəɛeɔ])$", f"^[ouʊyʏøɔ]rt[iɪyøʏe]+k{V}$"),
             "chèvre": (f"^(?:k|{CH})j?{V}+[vwb]{V}?[rʀ]", f"^kr?{V}p|^k{V}rp"), "poivre": (f"^p{V}+j?[vbw]", f"^p{V}+p"), "vinaigre": (f"^{V}?[zʒðdʃ]{V}+[dð]?{V}?t?$", f"^{V}?(?:tʃ|ts|ʃ)?{V}t[ouʊə]$"),
             "loup": (f"^l{V}+[vb]{V}$", f"^l{V}+p[oueəaʊ]$")},
    "f052": {"chèvre": (f"^(?:k|{CH})j?{V}+[vw]{V}?[rʀ]", f"^(?:k|{CH})j?r?{V}+[bp]"), "poivre": (f"^p{V}+j?v", f"^p{V}+j?[bp]"), "loup": (f"^l{V}+v{V}$", f"^l{V}+[bp]{V}$")},
    "f053": {"vache": ("^b[aɑɔ](?:kk?|tʃ|ts|tɕ)", "^[vw]"), "vent": ("^b[eɛ]n", "^[vw]"), "veau": ("^b[eɛ]d", "^[vwf]"), "vallée": ("^b[aɑ]l", "^[vw]")},
    "f056": {m: (f"^{x}{N}.?.?.?$", f"^{x}[nŋɲm]p?t?ʃ?s?{V}?$") for m, x in {"champ": f"(?:k|{CH})j?{V}", "vent": f"[vw]{V}+", "foin": f"f{V}+", "chien": f"(?:k|{CH})j?{V}+", "pain": f"p{V}+"}.items()},
    "f057": {"lune": (f"^[lʎ][yuʏʊ]{V}+$", "[nŋɲ]"), "farine": (f"^f{V}?r[iɪeɛ]{V}$", "[nŋɲ]"), "épine": (f"^{V}?{SI}?p[iɪeɛ]{V}$", "p.*[nŋɲ]"), "poule": (f"^g{V}l[iɪ]{V}$", "[nŋɲ]")},
    "f058": {m: (f"^{x}{V}?$", f"^{x}(?:{N}.*|{V}?[nŋɲm])$") for m, x in {"foin": f"f{V}", "chien": f"(?:k|{CH})j?{V}", "pain": f"p{V}"}.items()},
    "f059": {"lait": (f"^[lʎ]{V}+(?:j?tʃj?|tɕ|ts|tʂ)$|^[lʎ][aɑɛeæ][ij]t[sʃ]?$|^[lʎ][ɛe]t?$", f"^[lʎ][aɑ]t+[eoɔiɪəɑa]?$")},
    "f060": {"lait": (f"^[lʎ]{V}+j?(?:tʃj?|tɕ|ts|tʂ)$", f"^[lʎ]{V}+j?t+{V}?$")},
    "f061": {"lait": (f"^[lʎ][aɑ]tt{V}$", f"^[lʎ]{V}+j?(?:tʃj?|tɕ|ts|tʂ)$|^[lʎ][aɑɛeæ][ij]t$|^[lʎ][ɛe]t?$")},
    "f063": {"été": (f"^{V}?{SI}?t[aɑɛe]$", f"^{V}?{SI}?t[aɑɛe][tdð]$"), "pré": (f"^p[rʀɾʢ]{V}$", f"^p[rʀɾʢ]{V}[tdð]$")},      # -T devenu final après la chute de la voyelle
    "f088": {"vent": (f"^[vwb]{V}+{N}?[nŋⁿ]?(?:tʃ?|ᵗ)?s?$", f"^[vwb]{V}+nt[ouəeʊɔ]$"), "champ": (f"^(?:k|{CH})j?{V}+{N}?[mⁿᵐ]?p?ʃ?s?$", f"^(?:k|{CH})j?{V}+mp[ouəeʊɔ]$"),
             "lait": (f"^[lʎ]{V}+j?(?:tʃj?|tɕ|ts|t)$", f"^[lʎ]{V}+j?t+[eiɪəoɛ]$"), "mars": ("^m[aɑɛɐ][rʀ](?:s|ts|tʃ|ʃ|θ|f|h)$", "^m[aɑɛɐ][rʀ](?:s|ts|tʃ|ʃ|θ)[ouʊəɔe]$"),
             "loup": (f"^l{V}+[wfvp]?$", f"^l{V}+[pvb][ouʊəɔ]$")},
    "f096": {"vaches": (f"[kçcɣ]?[aɑ].*[eiɪɛə]$", "[sʃz]$"), "veaux": (f"^v.*(?:[iɪj]|ʎ)$", "[sʃz]$")},
    "f118": {m: ("^" + x % "ʃ", "^" + x % "s") for m, x in {"épine": f"{V}?%sp", "guêpe": f"(?:g|v|w|b|gw)?{V}+%sp", "mouche": f"m{V}+%s(?:k|tɕ|tʃ|c)", "châtaigne": f"(?:k|{CH}){V}%st", "étable": f"%st{V}"}.items()},
    "f145": {"étable": (f"^{SI}t[aɑɐ]l{V}$", f"^{SI}t[aɑɐ]ll{V}$"), "vache": (f"^[vb][aɑ](?:k|tʃ|tɕ){V}$", f"^[vb][aɑ]kk{V}$"), "lait": (f"^l[aɑ]t{V}$", f"^l[aɑ]tt{V}$")},
    "f004": {"soleil": (f"^[sʃθhɕ][ouʊɔœøəey]*[lrɾɿʟ][eɛiɪaɑœø]+(?:[lʎ][iɪ]?|[jiɪuwoɔʊ]+)$", f"^[sʃθhɕ][oɔuʊ][lwrɾ]?$")},     # [sole], [sule] : SOLE ou SOLICULU, non comptés
    "c01a": final("|ə", "[aɑɒɐɔoeɛuʊ]"), "c01b": final("", "ə"), "v03": final("[ɔouʊɒ]", "[aɑɐeɛə]"), "k05": final("[ɛe]", "[aɑɐɒɔoəuʊ]"),
}
# S > [ʃ] partout (« sale » [ʃal]) : [ʃ] ne prouve alors ni CE > [ʃ] ni la palatalisation de S en coda
VETO = {t: (("salare", "sel", "soleil"), "^ʃ") for t in ("f032", "f118")}
SUBORDONNE = {"c02a": "f003", "c02b": "f003", "f136": "f003", "c01b": "c01a"}
EXCLU = {("f018", a) for a in ("ALF", "ALP", "ALJA", "ALD", "ASLEF")} | {("f145", a) for a in ("ALF", "ALP", "ALJA", "ALD", "ASLEF")}
NOTE = {"f051": "vélaire, labiale ou dentale intervocalique", "f145": "d'après la longueur notée par l'AIS", "f118": "S devant consonne sourde"}


ARTICLE = re.compile(f"[lʟʎɭrɾ]{V}?s?|{V}[lʟɫɭrɾ]?s?|n{V}?|{V}n|[dl]{V}?l?|sa|su")


def norme(a, accent=False):
    a = unicodedata.normalize("NFD", a)
    for x, y in (("ʧ", "tʃ"), ("ʤ", "dʒ"), ("ʦ", "ts"), ("ʣ", "dz"), ("ʨ", "tɕ"), ("ʥ", "dʑ"), ("ɡ", "g"), ("c\u0327", "ç")): a = a.replace(x, y)
    a = "".join(c for c in a if c == N or not (unicodedata.combining(c) or c in "ˌːˑ·˺\t" or unicodedata.category(c) == "Cf")).strip()
    return re.sub("ˈ+", "'", a) if accent else a.replace("ˈ", "")


def lire():
    """{(atlas, point): {mot: [(forme, forme accentuée, notation)]}}, {(atlas, point): (localité, lat, lon)}"""
    cartes = defaultdict(list)
    for mot, l in MOTS.items():
        for c in l.split():
            nu = c.rstrip("*!"); a = max((x for x in ATLAS if nu.startswith(x)), key=len)
            cartes[a, nu[len(a):]].append((mot, c[len(nu):]))
    enonces = defaultdict(list)
    for r in csv.DictReader(open(DOSSIER / "formes.csv", encoding="utf-8")):
        for mot, nombre in cartes.get((r["atlas"], r["carte"]), ()):
            pluriel = r["atlas"].startswith("ALD") and bool(re.match(r"(?:le|i) ", r["question"]))
            if nombre == "*" and not pluriel or nombre == "!" and pluriel: continue
            enonces[ATLAS[r["atlas"]], r["point"], mot, r["enonce"]].append((norme(r["api"]), norme(r["api"], True), r["notation"]))
    F = defaultdict(lambda: defaultdict(list))
    for (a, p, mot, _), f in enonces.items():
        if len(f) > 1: F[a, p]["article"] += [x for x in f if re.fullmatch(f"[lʟɭ]{V}|{V}[lʟɭ]", x[0])]
        F[a, p][mot] += [x for x in f if not ARTICLE.fullmatch(x[0])] or f         # l'article seulement s'il est seul
    P = {}
    for r in csv.DictReader(open(DOSSIER / "points.csv", encoding="utf-8")): P[ATLAS[r["atlas"]], r["point"]] = r["localite"], float(r["lat"]), float(r["lon"])
    # VerbaAlpina les place hors de leur province ; coordonnées de Pescarini (2022)
    P["AIS", "126"], P["AIS", "654"] = (P["AIS", "126"][0], 45.72694, 8.27369), (P["AIS", "654"][0], 41.84156, 13.09448)
    return F, P


def coder(F):
    sortie, classes = {}, defaultdict(Counter)
    for p, mots in F.items():
        for trait, regles in REGLES.items():
            if (trait, p[0]) in EXCLU: continue
            un, zero = [], []
            for mot, (r1, r0) in regles.items():
                acc = r1[0] == "@"; q1, q0 = r1.lstrip("@"), r0.lstrip("@")
                f1, f0 = (list(dict.fromkeys(f[0] for f in mots.get(mot, ()) if f[0] and re.search(q, f[acc]))) for q in (q1, q0))
                for f, k in ((f1, "1"), (f0, "0")):
                    for x in f: classes[trait][k, mot, x] += 1
                if bool(f1) != bool(f0): (un if f1 else zero).append(f"{mot} [{unicodedata.normalize('NFC', ', '.join((f1 or f0)[:2]))}]")
            v = valeur(len(un), len(zero))
            if trait in VETO and any(re.search(VETO[trait][1], f[0]) for m in VETO[trait][0] for f in mots.get(m, ())): v = ""
            if trait in SUBORDONNE and sortie.get((p, SUBORDONNE[trait]), "0")[0] == "0": v = ""
            if v: sortie[p, trait] = v, un, zero
        if sortie.get((p, "f013"), "0")[0] != "0" and sortie.get((p, "f012"), "0")[0] != "0": del sortie[p, "f013"]      # diphtongue spontanée
    return sortie, classes


def nommer(P, noms):
    """{point: nom}, lieux ajoutés. Nom de GeoNames s'il désigne sans ambiguïté le même endroit, sinon « nom, atlas n° »"""
    nom, ajouts = {}, {}
    zone = [r for v in noms.values() for r in v if r[3] in "AP"]
    for p, (brut, lat, lon) in P.items():
        ici = xyz(lat, lon)
        parties = [x.strip(' "') for x in re.split(r"[/,=]| - ", re.sub(r"\(.*", "", brut)) if x.strip(' "')]
        for x in parties:
            c = [r for r in noms.get(cle(x), []) if dans_emprise(r, p[0])]
            if c and km(xyz(*choisir(c)[0][1:3]), ici) < 8: nom[p] = x; break
        else:
            nom[p] = f"{parties[0]}, {p[0]} {p[1]}"
            ajouts[nom[p]] = lat, lon, EMPRISES[p[0]][0].split()[0]      # pays : sert seulement à passer le filtre de l'emprise
    return nom, ajouts


def main():
    assert norme("lˈaʧ") == "latʃ" and norme("kolˈaːr", True) == "kol'ar"
    F, P = lire(); sortie, classes = coder(F)
    if "--formes" in sys.argv:
        for t, c in classes.items():
            for k in "10": print(t, k, "|", " ".join(f"{m[:6]}:{unicodedata.normalize('NFC', a)}×{n}" for (kk, m, a), n in c.most_common() if kk == k)[:700])
        return
    noms, _ = charger_geonames(); nom, ajouts = nommer(P, noms)
    for t in REGLES: print(t, dict(Counter(v[0] for (_, tt), v in sortie.items() if tt == t)), end=" ; ")
    # comparaison avec les points de l'étude à moins de 6 km
    L = list(csv.reader(open(RACINE / "data/brut/matrice_etude.csv", encoding="utf-8-sig")))
    M = {r[1] if r[1][:1] == "f" else r[0]: r for r in L[4:]}
    M = {next(x for x in r if re.fullmatch(r"f\d{3}", x)): r for r in L[4:] if any(re.fullmatch(r"f\d{3}", x) for x in r)}
    accord, ecarts = 0, []
    for col, m in localiser_etude(noms)[0].items():
        for (p, t), v in sortie.items():
            if t in M and km(xyz(*P[p][1:]), xyz(*m[1:3])) < 6 and (e := M[t][col + 9]) in ("0", "1"):
                if v[0] == e: accord += 1
                else: ecarts.append(f"{t} {m[6]}/{p[0]} {p[1]} : {v[0]}, étude {e} ({'; '.join(v[1] + v[2])})")
    print(f"\nÉTUDE à moins de 6 km : {accord} accords, {len(ecarts)} écarts\n  " + "\n  ".join(ecarts))
    lignes = list(csv.DictReader(open(ZONE, encoding="utf-8-sig", newline="")))
    garde = [r for r in lignes if not (r["source"].split(" ")[0] in ATLAS.values() and r["statut"] == STATUT)]
    deja = {(r["lieu"], r["trait"], r["source"].split(" ")[0]) for r in garde}
    neuf = []
    for (p, t), (v, un, zero) in sortie.items():
        if (nom[p], t, p[0]) in deja: continue
        compte = f"{len(un)} mots contre {len(zero)} ; " if un and zero else ""
        neuf.append(dict(lieu=nom[p], trait=t, valeur=v, source=f"{p[0]} pt {p[1]}", statut=STATUT,
                         note=compte + " / ".join(", ".join(x) for x in (un, zero) if x) + (f" ; {NOTE[t]}" if t in NOTE else "") + " ; VerbaAlpina"))
    print(len(neuf), "valeurs,", len({r["lieu"] for r in neuf}), "lieux, dont", len({r["lieu"] for r in neuf} - {r["lieu"] for r in garde}), "nouveaux ;", len(ajouts), "lieux ajoutés hors GeoNames")
    if "--ecrire" in sys.argv:
        ajouts = {r["lieu"]: (r["lat"], r["lon"], r["pays"]) for r in csv.DictReader(open(AJOUTS, encoding="utf-8"))} | ajouts     # garde ceux de negation.py
        with open(AJOUTS, "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f, lineterminator="\n"); w.writerow(["lieu", "lat", "lon", "pays"]); w.writerows([k, *v] for k, v in sorted(ajouts.items()))
        with open(ZONE, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, list(lignes[0]), lineterminator="\r\n"); w.writeheader(); w.writerows(garde + neuf)


if __name__ == "__main__":
    main()

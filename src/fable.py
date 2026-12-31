"""Relit les textes de la fable de l'atlas sonore, toute la Romania, pour les traits que leur auteur n'a pas commentés mais que les mots montrent.

Usage, depuis la racine :  python src/fable.py            compte, compare à l'étude, n'écrit rien
                           python src/fable.py --formes   montre les formes rangées dans chaque classe
                           python src/fable.py --ecrire   remplace ses propres lignes encore « à revoir » dans etudes_zone.csv

Lit data/produit/atlas_points.csv. Une règle ne vaut que pour les graphies où la lettre prouve le son : v ne prouve pas [v] en graphie classique,
castillane ou italienne du Sud ; seul un b écrit y prouve le bétacisme. Rien n'est déduit de l'aire. Un mot compte une fois par lieu.
Le domaine d'oïl reste à src/atlas_oil.py pour ses 23 traits ; ici, il ne reçoit que des traits absents de ce script.
"""
import csv, re, sys
from collections import Counter, defaultdict

import atlas_oil
from maillage import RACINE, charger_geonames, km, localiser_etude, matrice_etude, xyz
from tppsr import STATUT, ZONE, ecrire_zone, lire_ajouts, valeur

# groupes de graphies : C oc classique, M oc mistralienne ou à la française, O oïl, F francoprovençal, T catalan, B ibérique, N Italie du Nord et Ligurie, U frioulan,
#                       R romanche et ladin, S Italie du Centre et du Sud, K corse, gallurais et sassarais, D sarde
HORS = re.compile(r"alger|oran$|tunis|berbere|tanger|judeo|istrorom|nador|gibraltar|guadeloup|martiniq|guyane|reunion|tayo|^paris$|carloforte")
FRP = {"420", "422", "423", "323", "362", "473", "640", ":57", "H:5", "H:6", "H:7"}
OC = {"636", "638", "647", "651", "870", "871"}
MANT = r"(?=(?:mant|tabar|cap|sail|abri))"
SOL = r"(?:s?s(?:[oòóôuùú]|ou|a[uù]|àu)l(?!id|t|d)\w*|s[oó]r[ei]\w*|sour\w+|sùu)"
VENT, TRAM = r"v[iy]?[eèéiëa]{1,2}", r"tr[ae]m\w{1,3}"
V1 = r"b(?:i?e|i)n(?:t[uie]?|du)|b[ei]doun|b[ei]s[eé]nt|b[ei]gu[eèé]\w+|bistiu|bisto|beyoron|beniba|bia[cjg]\w+|biay\w+|biady\w+|biaxador\w*|bidd?u"
PLUS1, PLUSC, PLUST, PLUS0 = r"pi[uùüòóo]|pì|pio|piü|pjü", r"c?chi[uùúu]\w?", r"c?ci[uùü]", r"pl[uüùiîö]s?|plui"
FORT = r"f(?:[oòóôöûu]|ou|oû|w[aeèéôo]|ua|oua|uo|oue|ouo|ouò)r"
INF = r"(?:s[ou]+f+i?|souf|b[ou]+f|c?ciusci|[sʃ]c[ah][lu]|le[vb]|[gc]av|tir|ti[rř]|fa|parl|s[cg]iald|scjald|scaud|cavud)"
AV = r"\b(?:a|à|di|d'|de|da|dë|per|pe|pi|pë|par|e) "
FA = r"(?:n?[uü]n|t[oòuü]+[td]+|f[oòóôu][uw]?[aeoò]?(?:r[sçcz]+|[çz]+)|tr[ae]m\w+n|b[iî][szjʒ]+|capp?)"      # radical d'un féminin en -A
DINS = r"(?:d[eéèë]?)?d[iîïe]n[ts]?z?|dans|dintre|dyê|dedeun"
VET = r"(?:[\wàâêîôû']+ ){0,2}(?:[ld]'|s')?(?:mant|cap[aoeò]|capp|tabar|pal\w{0,2}t|sail|giacc|jaqu|chaqu)\w*"
IMP = r"(?:[\w]{0,3}(?:put|pit|puch|sput)|s[oòu]+f+l{0,2}|b[ou]+[fh]{1,2}|sopl|sarr|assur|as+egur|abrig|litig)"
IMP2 = r"(?:p[ouò]+[dt]|v[ou]+l|h?av|di[sczg]|fa[sczg]|hac|hab|t[ei]n|v[ei]n|quer|d[ei]v|sap|sab)"
QD = r"(?<!\w)(?:[ckq]u?an(?:t|d|d[uo]|do|nu?|t[ue]?)?|tyaind|cuan[dt]o?|quor[ao]|coura)\b['’]?"
AVU = r"(?:h?[aeoàãáé]n[tu]?|ont?|ani|anta|h?avian?|av[aàeiî]+nt?|ia?n|son|v[eiéëy][gdkjsi]?[aeiéèouëóò]\w*|v[iï]n?t?r?[eoaè]?n?t?|v[iu]d\w+|veg\w+|v[iî]r\w+|v[ií]ttir\w+)(?![\w'])"
REFL = r"(?:disp\w+|desp\w+|dich\w+|lit\w+|m[ie][st]+\w*|so[nò]?t?|sun|van?|vo[lu]\w+|barall\w+|pel\w+|l[eiu]v?[auò]\w*|str[iî]n\w+|s[ae]rr\w+|tap\w+|abri\w+|avan\w+|av[iì]cin\w+|ap+\w+ch\w+|mit)(?![\w'])"
PART1 = r"(?:r[eéi]?[sz]?ch?au[fd]\w*|r?[ei]?s?ch?au[fd]|r?i?s?cald|env\w*lou?p+|(?:s|a[ck]|in|en)?(?:c|k|qu)[oueë]*m+[eiaoué]*n[csçz]+i?|r[eëié]?n[ou]+n[csçz]+i?|calent|escalf)"
PERS = r"(?:crist|crëst|viagg?|via[tgx]|viand|pass|[ou]?[ou]mm?[eëuio]|caminant|foras|furest|pellegr|manti?[eè]|capp|giacc)\w*"
# trait : [(groupes, mot, forme qui vaut 1, forme qui vaut 0)] ; motifs sur le mot entier, ou sur le texte si le motif commence par « ~ »
N = "(?!)"
REGLES = {
    "f002": [("CMTB", "plus", r"~\b(?:pus|plus?|pu|pì|pi|pe) [fh]", r"~\b(?:mai|m[eèé]i?s?|m[aá]i?s) [fh]"), ("NSKRUDF", "plus", rf"{PLUS1}|{PLUSC}|{PLUST}|{PLUS0}|pü|prus|pi", N)],
    "f003": [("C", "chaque", r"chasc\w+|chadun\w*", r"cadun\w*"), ("C", "chauffer", r"e?schau\w+|chau[fd]\w+", r"escau\w+|escal[fd]\w+|cauh\w+"), ("M", "chauffer", r"e?schau\w+|chaout?", r"e?scau\w+"), ("M", "chaque", r"chasc\w+", r"cadun\w*"),
             ("NSKDTB", "chaud, chauffer", N, r"s?cal[dl]\w*|r?iscald\w+|s?caud\w*|escalf\w+|kald\w+|calenta\w+"), ("R", "chaud, chauffer", r"cha[du]\w*|chald\w*|s-?chald\w*|scha?ld\w+", r"cauld|s?cald\w+|stgald\w+"), ("U", "chaud, chauffer", r"s?cja\w+", r"s?cald\w+")],
    "f004": [("CMNSKDURTB", "soleil", r"s[ou]+[lr][eéèëa](?:lh?|i|y|u|gl|ls|li)|soulèu|soulelh?e?|sulèu|soreli", r"s[oòóuùú]l[eéiíuaë]?|s[oó]r[ei]|saul[ueë]?|soulë?|s[oó]lle|sùu")],
    "f005": [("CMOF", "était", r"esteu\w*|ét(?:ait|ot|eut|èt|ét|out|oit|at)|êtot|ètat|ètot|èsteve", r"[eèé]r[aeoiáà]|iér[ea]|ir[aeè]"), ("NSKDURTB", "était", N, r"(?:i|j)?[eéè]r[aeëi]|jer|i[eè]r")],
    "f006": [("CMOF", "chacun", r"ch[aeä]i?sc[uo]n|chac[uo]n|chaquin|chakon|châk[uo]n", r"cadun"), ("TB", "chacun", r"cadasc[úu]n?", N), ("NSK", "chacun", N, r"ogn'?[iu][dn]?\w*")],
    "f007": [("CM", "*sC initial", r"es(?:ch|c|tr|p)[aeiou]\w{3,}", r"s(?:ch|c|t|p)[aeiouré]\w{3,}"), ("TB", "*sC initial", r"es(?:c|t|p)[aeiour]\w{3,}", N), ("D", "*sC initial", r"is(?:c|t|p)\w{3,}", N), ("NSKU", "*sC initial", r"ë[sʃ](?:c|t|p)\w{3,}", r"s(?:c|t|p)(?![ei])\w{3,}")],
    "f008": [("NSKDU", "S devant consonne", N, r"\w*(?:disp|quest|chist|bast|vist|crist|stess|trist)\w*")],
    "f010": [("CM", "fort", r"h[òo]rt", r"f\w{0,3}rt"), ("CM", "force", r"h[òo]r[sç]a", r"f\w{0,3}r[sç]\w+"), ("NKURTBOF", "fort", N, rf"{FORT}t[eëiuh]*"), ("S", "force, dehors", r"h[ou]r[zsa]\w*|husta", r"f\w{1,2}r?zz?[aë]"), ("S", "fort", r"h\w{1,2}rt\w?", r"f\w{1,2}rt\w?")],
    "f012": [("M", "fort", r"fou[aoòe]rt", r"f[oò]rt"), ("U", "fort", r"fuart", r"fort"), ("B", "fort", r"fu[eo]rtes?", r"fortes?"), ("NRTK", "fort", N, r"f[oòóôö]r?t[eëi]?|f[oô]lt[ie]|fòltis?"), ("S", "fort", N, r"f[oòóö]rt[eëi]?|fott[ie]")],
    "f013": [("SKD", "vent", r"v[iy][eëa]n[dt]\w?", r"[vb][eèéi]n[dt]\w?")],
    "f016": [("CMNSKURTBO", "le soleil, le vent", rf"~\b(?:l[oueiëa]?|lou|ll[ua]|il|[eèaië]l|ul|[eu]r|r[ou]|ju|igl|eth?|'?[lr]|[oua]) '?(?:{SOL}|{VENT}n[td]\w?|{TRAM}\w+|bis[aeo])\b", N), ("D", "le soleil, le vent", N, r"~\bs[ua] (?:sol\w*|sor\w*|[vb]\w*nt\w|'?entu|tram\w+)")],
    "f017": [("DT", "le soleil, le vent", r"~\b(?:s[ua]|es) (?:sol\w*|sor\w*|[vb]\w*nt\w?|'?entu|tram\w+)", r"~\b(?:el|lo|lu|la) (?:sol|sor\w|vent|tram\w+)"),
             ("CMNSKURBO", "le soleil, le vent", N, rf"~\b(?:l[oueiëa]?|lou|ll[ua]|il|[eèaië]l|ul|[eu]r|r[ou]|ju|igl|eth?|'?[lr]|[oua]) '?(?:{SOL}|{VENT}n[td]\w?|{TRAM}\w+|bis[aeo])\b")],
    "f019": [("CMNSKD", "soleil", r"s[ou]+r[eéèi](?:lh?|i|u|li)?|sóri", r"s[oòóuùú]+l(?:[eéièíëa]\w*)")],
    "f022": [("CMTN", "manteau", r"mant[èe]th", r"mant[èeéëi]+(?:l\w*|u)|mant[ée]")],
    "f023": [("CMNUTKSD", "manteau", r"mant[èeéë]u|mantiau", r"mant[eèéëi]+l+\w?|mantèth|mant[éèe]|mant[ei]+dd\w+"), ("F", "manteau", r"mantiau", r"mant[eèéë]l*|mantel")],
    "f025": [("MNFU", "manteau", r"mant[éèêe]i?", r"mant\w*[lu]\w{0,2}|mantèth|mant\w*ô")],
    "f026": [("F", "manteau", r"mant\w{0,3}ô", r"mant[éèêe]i?|mant\w+l\w?")],
    "f031": [("NKDTB", "quand", r"[ck]an[td]\w?", r"[qck][uw]an[tdn]\w*|quan"), ("S", "quand", N, r"c?c?[qck]uan[tdn]\w*")],
    "f033": [("N", "un, plus", r"ün[aou]?|c?ciü|pi?ü|plü|püs\w+|v[iü]dü\w?|\w*[ck]ün|\w*gnün|s[cg]?i?ü|(?:a|dë?u?e?)vüu?", N), ("R", "un, plus", r"\w*ün[ae]?|(?:da)?pl?ü|vidü|sü|st[u]?v?ü", N), ("F", "un, plus", r"\w*ün|pl?üs?", N), ("TB", "un, une", N, r"un[ao]?|nuna|ningun[oa]"), ("U", "un, une", N, r"un[ae]?"), ("MO", "plus, vu", r"pl?us?|v[uû]|veg[uû]", N), ("SKD", "un, plus", N, r"unu|una|c?chi[uù]|pi[uù]|prus|c?ciù")],
    "f034": [("D", "plus", r"prus?", r"plus?")],
    "f035": [("NSK", "plus", rf"{PLUS1}|{PLUSC}|{PLUST}", PLUS0), ("RU", "plus", N, PLUS0)],
    "f038": [("NSK", "plus", rf"{PLUS1}|{PLUSC}|{PLUST}", PLUS0), ("RU", "plus", N, PLUS0)],
    "f039": [("NSK", "plus", PLUSC, rf"{PLUS1}|{PLUST}|{PLUS0}"), ("RU", "plus", N, PLUS0)],
    "f040": [("NSK", "plus", PLUST, rf"{PLUS1}|{PLUSC}|{PLUS0}"), ("RU", "plus", N, PLUS0)],
    "f042": [("NSKUM", "infinitif", rf"~{AV}{INF}\w*(?:[àáâèé]|aa)(?![\w'])", rf"~{AV}{INF}\w*[aàáèeé]r[eiëa]?\b")],
    "f045": [("CMNSKRUTBF", "souffler", r"s[oòu]+[pb]l\w+|s[uo]pi\w+|sioul\w+|sopr[aoó]\w*", r"s[oòóuù]+f+[lij]?\w+|suffrav\w+")],
    "f046": [("M", "soleil, tomber", r"soul\w+|sourel\w*|toumb\w+", N), ("NSKD", "tramontane", r"tr[ae]mun[td]\w+", N)],
    "f047": [("NSKUM", "tout, toute", r"t[uü]t+[ioauë]?|tout[oe]?s?", r"tot[aou]?s?"), ("TB", "tout, toute", N, r"tot[as]?s?|tod[oa]s?"), ("F", "tout, toute", N, r"tot?|tot[ae]|tôt[ae]?")],
    "f048": [("SKD", "manteau", r"mant[ie]+[dḍ]{1,2}h?\w?", r"mant[ieèéëa]+l+[oueëi]?"), ("SKD", "celui, lui", r"[cqi][hu]?u?[ie]d+[aouië]|idd[ua]", r"[cqk]h?u?[ie]ll?[aouë]")],
    "f053": [("CMFNUR", "vent, voir, voyageur", V1, N), ("MOFNUR", "vent, voir, voyageur", N, r"v[eéièoëua]\w+|vi\w+|vyu|vu"), ("SKDB", "vent, voir, voyageur", V1, N)],
    "f056": [("O", "manteau, vent", r"mant\w+|v[ei]nt|vant", N)],
    "f057": [("CM", "una", r"ua", r"un[ao]"), ("NSKTUB", "una, tramontane", r"ũa", r"una|tr[ae]m[ou]n[td]\w*an[aeëo]")],
    # ajoutés le 31/12/2026 : A final atone, morphologie et lexique de la fable
    **{k: [(g, "-A final", un, zero) for g, un, zero in v] for k, v in {
        "c01a": [("M", rf"{FA}e", rf"{FA}[aoòóôàu]"), ("O", r"(?:t[oôòuû]+[td]|f[oôòûuw][aâoôeèêé]?r?[csç]h?|b[iîé]+[jsz]h?|[eè]?u?nn?)e", rf"{FA}[aoò]"), ("F", r"t[ou]+te|(?:eu|u)ne", r"tota|bij?za|una"), ("NU", N, rf"(?!t\w+[eo]){FA}[aoòåe]"), ("S", r"tr[ae]m\w+ë|\w?unë", N), ("B", N, rf"{FA}a")],
        "v03": [("M", rf"{FA}[oòóôu]", rf"{FA}[ae]"), ("NU", rf"(?!t){FA}[oòå]", rf"(?!t\w+e){FA}[ae]"), ("F", N, r"tota|biza|una"), ("B", N, rf"{FA}a")],
        "k05": [("M", N, rf"{FA}[aoòóôu]"), ("N", r"tramu?o?nt?an[eè]", rf"(?!t\w+o){FA}[aoòå]"), ("U", rf"{FA}e", rf"{FA}[ao]"), ("F", N, r"tota|biza|una"), ("B", N, rf"{FA}a")]}.items()},
    "f050": [("CMNSKDUTBOF", "voyageur", r"cr[eiëé]s[ct]\w*n\w{0,2}", r"v(?:[iy][aâà]|o[iyïéèua]|w[aèâ])\w*(?:[jgxz]|dy|nd)\w*[rouûùôòöüèéiëe]")],
    "f055": [("CMNSKDUTB", "jour", r"jorn|jou\w{0,2}rn?|[zg]i?orn\w?|gn?n?i?u?[ou]rn[ouë]|jurn[ouë]", r"dì|dí|d[ií]as?"), ("D", "jour", N, r"die")],
    "f064": [("C", "-ATA, -UTA", r"\w{3,}(?:aa|(?<![gq])[uü]a)", r"\w{3,}[au]da"), ("M", "-ATA, -UTA", N, r"\w{3,}[au]d[ao]"), ("T", "-ATA, -UTA", N, r"\w{4,}[au]da"), ("SK", "participe", N, r"\w{4,}[aiu]t[oua]"), ("B", "participe", r"\w{4,}au", N)],
    "f071": [("CMOFT", "dans", rf"~\b(?:hens|la?guens|ahens) {VET}", rf"~\b(?:{DINS}|en) {VET}"), ("N", "dans", rf"~(?:\bint|\bin t|'?\bnt|\bent)[aeou]?l?'? {VET}", rf"~\b(?:en|nel) {VET}"), ("S", "dans", rf"~(?:\bi|\bd[ie]|')?[nṇ][tṭ][rṛ]?[aeouë]'? {VET}", rf"~\b(?:in|nel|nella) {VET}"), ("B", "dans", N, rf"~\ben {VET}")],
    "f072": [("CMOFT", "dans", rf"~\b(?:{DINS}) {VET}", rf"~\b(?:hens|la?guens|ahens|en) {VET}"), ("N", "dans", N, rf"~(?:\bint|\bin t|'?\bnt|\bent)[aeou]?l?'? {VET}|\b(?:en|nel) {VET}"), ("B", "dans", N, rf"~\ben {VET}")],
    "f074": [("CM", "imparfait", rf"(?!s\w+fi[àoé]){IMP}i(?:á|à|a|é|è|e|ó|o|í|ì)(?:n|nt)?", rf"{IMP}[aàá][vb][aáàeèëoòiu]\w{{0,2}}"), ("TNSUB", "imparfait", N, rf"{IMP}i?[aàá][vb][aáàeèëoòiu]\w{{0,2}}"), ("K", "imparfait", r"suf+iaia", r"suf+iava"), ("F", "imparfait", r"s[ou]+f+l\w?ô|sarô", r"\w*(?:s[ou]+f+l[iy]?|sarr?)[âaèéeë]y?v\w*")],
    "f075": [("CM", "imparfait", rf"{IMP2}[iìí][áàaéèeoòó](?:n|nt)?", rf"{IMP2}[eèéia]v\w{{1,3}}"), ("TBSKN", "imparfait", rf"{IMP2}[iìíeé]+a(?:n[ouië]?)?", rf"{IMP2}[eèéiìíaë]+[vb][aeiouë]\w{{0,2}}"), ("U", "imparfait", N, r"(?:p[ou]d|d[ou]v|v|vol)ev\w+"), ("O", "imparfait", r"av(?:ait|ét|èt|ot|eut|oit|aet|out)", r"av[eéè]?[uû]?v\w{1,3}")],
    "f076": [("CM", "imparfait", rf"(?!s\w+fi[àoé]){IMP}i(?:á|à|a|é|è|e|ó|o|í|ì)(?:n|nt)?", rf"{IMP}[aàá][vb][aáàeèëoòiu]\w{{0,2}}"), ("TNSUB", "imparfait", N, rf"{IMP}i?[aàá][vb][aáàeèëoòiu]\w{{0,2}}")],
    "f078": [("CMOFN", "quand ils ont vu", rf"~{QD} ?(?:qu?[e'] ?)?(?:ils?|ilhs?|is|i|y|a|e|é|eus|al|él|ai|o|u|et|at)(?:['’] ?| |(?<=y))(?:{AVU})", rf"~{QD} (?:que )?(?:{AVU})"), ("SBTD", "quand ils ont vu", N, rf"~{QD} (?:que )?(?:{AVU})")],
    "f084": [("CM", "dû", r"d[ea][iuy]?g[uü]t|d[ea]u?[pvb]u[td]|dëgu|dagu", N), ("OF", "dû", r"~\b(?:a|è|é|o|ot|at|â) (?:d[uûü]|dyu|d['eèé]?v[ou]?[uoû])\b", N), ("NSKU", "dû", r"d[ouëe]vüu?|d[ou]vu[td][ou]?|dovût|d[ou]vutë", N)],
    "f085": [("CMOFNSKUDTB", m, rf"~(?<![\w'])(?:l'|r'|gh'|al |el |s')?(?:h?an?|h?à|ha[dtn]?|o|at|ât|é|è|hè|es|ei|est|s?'?ê) {r}(?:[àáâéèêëîóôoiaeè]|at[ouëi]?|ad[ou]?|au|ào|àu|ou|ât|ié|iè|iâ|yâ|ya)?(?![\w'])", rf"~(?<!an )(?<!va )(?<!a )(?<!à )(?<!ha )\b{r}(?:è[ct]?|[eé]t|it|ó|ò|au|iau|àu|èttë?|iò|íu|iu|oj)(?![\w'])")
             for m, r in (("commencer", r"(?:s|ac?|in|an|en|n|r)?(?:c|k|qu?)[oueë']*m+[eiaoué]*n[csçztx]+h?i?"), ("renoncer", r"[aëe]?r['eëiouaè]*n[ou]+n[csçz]+h?i?"))] + [("O", "commencer", N, r"(?:c|k|qu?)[oue]*m+[eio]*n[cç]h?a"), ("O", "renoncer", N, r"r[ie]?n[ou]+n[cç]a"), ("T", "commencer", N, r"~\bva començar|començà\b")],
    "f087": [("CM", "voyageur", r"v\w*a[iï]r[eëi]", r"v\w*(?:ador|adour|dour|eur|eür|eûr|ur|adou)"), ("OF", "voyageur", N, r"v[owyi]\w+(?:eur|eû|eûr|eu|eus|eux|ou|eû|o|ou)"), ("NSKBU", "voyageur", N, r"v[ij]?a\w+(?:tor\w?|dor\w?|tur\w|tù|ero|dou|du)")],
    "f094": [("CMT", "avec", r"d?amb[eéè]?|emb[eéè]?|dab|embé", r"avec|aveque"), ("OF", "avec", N, r"d?av[eèéouû]+c?q?"), ("NSKDUBR", "avec", N, r"~\b(?:cc?[ouë]n?|chë|kun) (?:t|d)[ouüû]+t\w+|\bc[ou]n\b")],
    "f095": [("CMT", "avec", r"avec|aveque", r"d?amb[eéè]?|emb[eéè]?|dab|embé"), ("OF", "avec", r"d?av[eèéouû]+c?q?", N), ("NSKDUBR", "avec", N, r"~\b(?:cc?[ouë]n?|chë|kun) (?:t|d)[ouüû]+t\w+|\bc[ou]n\b")],
    "f102": [("CNSKUMO", "se", rf"~\bsi {REFL}", N), ("NSKUMOTBF", "se", N, rf"~\bs[eëéè] {REFL}")],
    "f104": [("CMNSKDUTBOFR", "manteau", r"p[aâo]r?l[eèé]?t[oóôòaåeöuû]\w{0,2}|pal'?t[oôò]t?", r"capa|cape|capot\w?|c+ap+[ou]t+\w|mant[eèéaiëoêîì]\w+|manto|tabar\w*")],
    "f105": [("CMNSKUTBOF", "commencer", r"(?:s|a[ck]?|in|an|en|n)?(?:c|k|qu?)[oueë]*m+[eiaoué]*n[csçztx]\w+", N)],
    "f106": [("CMFTNSKUD", "reconnaître", r"[aeëè]?r\w*[ckqg]\w*n(?!t)\w+tr\w{0,2}", r"[aeëè]?r\w*[ckqg][ouëe]+n+\w*(?:ss?|sh|sci?|x|c|sch|h)[eëéèi]\w{0,3}")],
    "f109": [("CMTBSK", "participe", N, PART1 + r"(?:at\w?|ad[oa])"), ("O", "participe", PART1 + r"(?:é|ée|è|ë|ê|ey|ei)", PART1 + r"(?:at|â|ô)"), ("NU", "participe", PART1 + r"(?:è|é|ê)", PART1 + r"(?:à|â|aa|ât|at|ad[oau]?|àu|au|ou|ato|atu)")],
    "f125": [("CMFNSKDUTB", "reconnaître", r"[aeèéoë]r+[ckqg][ou]*n\w{2,}", r"r[eéèëiouaê]{1,2}[ckqg]+[ouaeûë]*n\w{2,}")],
    "f128": [("CMFNSKDUTB", "reconnaître", r"(?:[raeë]\w*)?[ckqg][ouë]+n+[aoeéèëêôöu]\w{2,}", r"[raeë]\w*[ckqg][ouëe]*(?:nh|gn|ny|ñ|gh?n)\w{2,}")],
    "f129": [("SKDNUTB", "un voyageur", rf"~(?<![\w'])(?:'?n[uoaë]|nn[ua]) {PERS}", rf"~(?<![\w'])[uü]n[ouaë]?'? ?{PERS}")],
    "f130": [("CMTBNSKDU", "IN- initial", r"e(?!nfin|nvec)[nm][vbpf]\w{4,}", r"i(?!nv[eèéi]+r|nvec|nfin)[nm][vbpf]\w{4,}")],
    "f132": [("TB", "et le soleil", r"~(?<![\w'])(?:y|i) (?:el|es|lo|al|la) s\w+", N), ("NSKDUM", "et le soleil", N, r"~(?<![\w'])(?:e|è|et|ed|é|ë) (?:l[oue]|lou|ll?u|'?u|'?l|il|r[ou]|er|ul|su|i) s\w+")],
    "f141": [("NM", "le vent, le soleil", rf"~\b(?:{SOL}|{VENT}n[td]\w?|{TRAM}\w*|bis[aeo]|ariass|aur[oa]) (?:u|ul|al|'l|el|la|i|ilh|ou|o(?= l'))(?![\w']) ?(?:[lrhs]'|'?l )?\w{{2,}}", rf"~\b(?:{SOL}|{VENT}n[td]\w?|{TRAM}\w*|bis[aeo]|aur[oa]) (?:h?à|ha|è|s'è|(?:s|in|a)?c[uo]m\w+[òèa])(?![\w'])")],
    # Corse exclue : la graphie garde t, p, c là où la prononciation peut être sonore. Italie : pas « arrivare », [v] même en Toscane
    "f051": [("CMT", "arriver", r"a?r+[iu]b\w{2,}|ar+[iu]v\w+", r"ar+ip\w+"), ("O", "arriver", r"ar+[iëu]v\w+", N), ("F", "arriver", r"ar+[eéioëu]+v\w+|arv[rea]\w*", N),
             ("CMT", "participe en -ATA, -UTA", r"\w{3,}(?:a|(?<!a)u)d[aoe]", r"\w{3,}[au]ta"), ("CMTBN", "savoir, pouvoir", r"s[ao][bv][eé]r?\w{0,3}|p[ou]d[eéiíüè]\w*", r"sap[eé]r\w*"), ("CM", "sûr", r"s[ei]gur?", N),
             ("RU", "savoir, pouvoir", r"pud[aieu]\w+|sab\w+|sav[êeé]\w*", N), ("B", "participe en -ATU, -ITU", r"\w{4,}[ai]d[oa]", r"\w{4,}[ai]t[oa]"), ("SD", "participe", r"\w{3,}[aiu]d[ou]|\w{4,}ada", r"(?!s+[uùúû]b)\w{4,}[aiu]t[oua]"),
             ("N", "participe", r"(?!s|c[ou]st)\w{4,}[au]d[aou]", N)],
    "f058": [("OF", "chacun", N, r"(?:t?ch|k)[aâàäeéèi]+[sʃ]?(?:c|k|q|qh|qu)[uioeêéë]+n"), ("OFMNUR", "fin", r"fi|fì", r"f(?:i|é|e|ë|â|ei|éi)n"), ("SK", "fin", N, r"fin[eë]"), ("OM", "bien", r"b[éè]|bi[éè]", r"b(?:i|e|é|è|ei|ie|ié)n"), ("FNU", "bien", N, r"b(?:i|e|é|è|ei|ie|ié)n"),
             ("NSK", "chacun", N, r"ognun[ou]?"), ("M", "chacun", r"chascu", r"chascun|chacun"), ("T", "fin", r"fi", r"fin")],
    "f059": [("CM", "fait, dit", r"(?:fa|di|fè)ch\w?|fatch|fait\w?|h[eè]it", N), ("SK", "fait, dit", N, r"(?:fa|di|ri)tt[ouië]")],
    "f060": [("CM", "fait, dit", r"(?:fa|di|fè)ch\w?|fatch", r"fait\w?|h[eè]it"), ("SK", "fait, dit", N, r"(?:fa|di|ri)tt[ouië]")],
    "f061": [("CM", "fait, dit", N, r"(?:fa|di|fè)ch\w?|fatch|fait\w?|h[eè]it"), ("SK", "fait, dit", r"(?:fa|di|ri)tt[ouië]", N)],
    "f082": [("CMNSKDUTB", "vu", r"[vb]ist[ouie]?u?", r"[vb](?:eg|ej|e|i|ü|io)[ü]?[dt]?[uüûù]+t?s?|vu|viodût|vedut\w")],
    "f083": [("CMNSKDUTB", "vu", r"v(?:eg|ej|e|i|ü|io)[ü]?[dt]?[uüûù]+t?s?|vu|viodût|vedut\w", r"[vb]ist[ouie]?u?")],
    "f088": [("CMNSUKDRTBO", "fort", rf"{FORT}t[ëh]?", rf"{FORT}t[eiu]"), ("NSKDTBR", "vent", rf"[vb]\w{{1,2}}n[dt]ë?", r"[vb]\w{1,2}n[dt][ouie]"), ("NSKDU", "soleil", r"s[oóòuù]u?l[ë]?|saul", r"s[oóòuù]+[lr][eiu]|solle"), ("NSKDRU", "quand", r"c?c?[qck]u?an[dt]ë?", r"c?c?[qck]u?an[dtn][ouie]")],
    "f089": [("NSKUD", "infinitif", rf"~{AV}{INF}\w*(?:[àáâèé]|aa|[aàáèe]r)(?![\w'])", rf"~{AV}{INF}\w*[aàáèeé]r[ei]\b")],
    "f097": [("CMNSKUFR", "son", rf"~\b(?:son|soun|sun|sin|sën|sen|san) {MANT}", rf"~\b(?:s[eéèouòói]{{1,3}}|suj|sowë) {MANT}")],
    "f098": [("CMNSKURTBFD", "son", rf"~\b(?:s[eéè]u?|sei|si?eu|si[éè]u|siu) {MANT}", rf"~\b(?:s[ouòó]{{1,2}}o?|soun?|son|sun|sin|sen|suj|sowë) {MANT}")],
    "f099": [("CMNSKUTFD", "son", rf"~\b(?:sò?ö?[ouòó]{{0,2}}|su) {MANT}", rf"~\b(?:s[eéè]u?|sei|si?eu|si[éè]u|siu|soun|son|sin|sen) {MANT}")],
    "f101": [("B", "le son manteau", rf"~\b(?:[aàoó]|n[ao]|d[ao]) s(?:ua|uya|eu) {MANT}", rf"~\b(?:de|en) su {MANT}"), ("CMNSKUTFR", "le son manteau", rf"~\b(?:l[oueë]?|lou|il|[eèaië]l|ul|er|r[ou]|ju|igl|eth?|'[lr]|[ou]|[nsd][ou]|[dn]al|del|nel) s\w{{1,3}} {MANT}", rf"~\b(?:di?e?|d[ei]nt?s?|en|in|int'|dan|a|à|indë?|ente?|levar?|tirar?) s\w{{1,3}} {MANT}")],
    "f111": [("NSKTB", "le soleil, le vent", rf"~(?<![\w'])[ou] (?:{SOL}|{VENT}n[td]\w?)\b", rf"~\b(?:l[oueië]|ll[ua]|il|[eèaië]l|ul|'?l) (?:{SOL}|{VENT}n[td]\w?)\b")],
    "f115": [("SNKD", "vent", r"[vb]i?[eèéiëa]nd[eëiou]?", r"[vb]i?[eèéiëa]nt[eëiou]?"), ("SNKD", "tramontane", r"tr[ae]m\w{1,2}n?d\w+", r"tr[ae]m\w{1,2}nt\w+")],
    "f116": [("SNKD", "quand", r"c?c?[qk]uann\w?", r"c?c?[qck]u?and[ouëie]?")],
    "f117": [("B", "una", r"n?uma", r"n?una|n?unha|n?ua"), ("TNSK", "una", N, r"una")],
    "f120": [("CMTBNSKDUROF", "premier", r"p[a-zéèòôùëì]{1,3}[rm]+[iìey]+[eèéêë]*r[uoei]?", r"p?p?rim+[uoei]?|prin")],
    "f126": [("S", "de, deux", r"r[ui]?[ie]", r"d[ui]?[ie]")],
    "f143": [("D", "souffler", r"surva\w+|sruba\w+", r"sul+a\w+")],
}
NOTE = {"f051": "d'après la graphie", **dict.fromkeys(("c01a", "v03", "k05", "f050", "f064", "f074", "f075", "f076", "f102", "f106", "f128", "f130", "f132"), "d'après la graphie"), "f078": "clitique après « quand »", "f085": "commencer et renoncer seulement", "f087": "seulement sur le mot voyageur", "f007": "e- d'EX- (escalfar, eschaurat) et e- prothétique confondus, à sourcer", "f053": "V initial ; v écrit compté 0 seulement là où la graphie le permet", "f088": "[ə] compté comme chute", "f056": "graphie à la française", "f033": "u contre ou dans la graphie, ou ü écrit", "f013": "VENTU, -U final", "f058": "n écrit : nasale prononcée ou voyelle nasale ; en Italie, -n- devant voyelle finale maintenue"}


def groupe(i, la, lo, r):
    t, d = r["texte"].lower(), r["dialecte_atlas"]
    if re.search(r"sulegl|sulagl|sulai\b", t) or d == "ladin": return "R"
    if re.search(r"Franco|^frp", d) or i in FRP: return "F"
    if "Retorom" in d or "Friul" in d or i == "671": return "U"
    if i in (":9", "676", "691", "381", "382", "383", "687", "669", "670", "699") or la < 42.75 and .2 < lo < 5 and re.search(r"\bvan\b", t) and re.search(r"\bm[ée]s\b", t): return "T"
    if lo < .2 and la < (43.6 if lo < -2 else 42.9) and i not in ("33", "412"): return "B"
    if i == "40" or d == "cor" or i in ("34", "36", "37", "38", "39", ":30", ":227"): return "K"
    if "Sardo" in d: return "D"
    if (i[0] == ":" and i != ":65" or i in ("637", "650", "659")) and la < 44 and lo > 10: return "S"
    if "classique" in r["graphie"]: return "C"
    if re.search("mistral|fébus|oïlis", r["graphie"]) or i in OC or "Occitano" in d: return "M"
    if i == "121": return "M" if "fort q" in t else "C"
    if i[0] in ":H" or i in ("35", "50", "51", "501", "502") or 635 <= int(i) <= 659: return "N"
    if d[:3] in ("poi", "gal", "nor", "mai", "ang", "pic", "wal", "lor", "cha", "frc", "bou", "cen") or la > 46.6 and d != "cro": return "O"
    if "ò" in t and re.search(r"[lnt]h\b|lh|nh|\blo\b|\bquand? ils an\b|çon|ç", t): return "C"
    return "O"


def lire():
    """{lieu: [(id, lat, lon, pays, texte, groupe)]} ; deux entrées du même nom à moins de 5 km : un seul lieu"""
    oil = {x[0] for X in atlas_oil.lire().values() for x in X}
    T = defaultdict(list)
    for r in csv.DictReader(open(RACINE / "data/produit/atlas_points.csv", encoding="utf-8-sig")):
        try: la, lo = float(r["lat"]), float(r["lon"])
        except ValueError: continue
        if r["affiche"] != "1" or not r["texte"] or not (35.9 < la < 51.5 and -10 < lo < 19) or "non roman" in r["motif"] or HORS.search(r["lieu"]) or r["lieu"] == "laboule": continue
        if r["texte_identique_a"] and r["lieu"] != "issoire" or r["pays_atlas"].startswith(("Deutsch", "Allem", "Autri", "Denm", "luxem", "Belgique Al", "Belgique Ne", "Belgique Lu", "EU")): continue
        if r["dialecte_atlas"].split()[:1] in (["bre"], ["als"]) or atlas_oil.EXCLUS.search(r["nom"]): continue
        i = r["id"][6:]      # atlas:12 > 12, AtlasI:12 > :12, AtlasCH:12 > H:12
        g = "O" if r["id"] in oil and r["dialecte_atlas"] != "frp" else groupe(i, la, lo, r)
        nom = re.sub(r"- ", "-", re.sub(r"\s*\(.*|\s+/ .*|[\d_]+$", "", r["nom"])).strip()
        cle = next((n for n in T if n.lower() == nom.lower() and km(xyz(*T[n][0][1:3]), xyz(la, lo)) < 5), nom)
        pays = {"R": "CH", "S": "IT", "U": "IT", "D": "IT"}.get(g) or ("PT" if r["pays_atlas"].startswith("Port") else "AD" if nom.startswith("Andorra") else "ES" if g in "BT" and "Esp" in r["pays_atlas"] or nom == "Vielha" else "CH" if i[0] == "H" or r["pays_atlas"].startswith("Suisse") else "IT" if r["pays_atlas"].startswith("Ital") and i not in (":228",) else "BE" if r["pays_atlas"].startswith("Belg") and la > 49.4 else "FR")
        T[cle].append((r["id"], la, lo, pays, " ".join(r["texte"].lower().replace("’", "'").replace("‘", "'").split()), g))
    return T


def coder(T):
    sortie, classes, deja_oil = {}, defaultdict(Counter), set(atlas_oil.REGLES) | {"f076"}
    for lieu, X in T.items():
        for t, regles in REGLES.items():
            un, zero = defaultdict(set), defaultdict(set)
            for _, _, _, _, x, g in X:
                if g == "O" and t in deja_oil: continue
                mots = set(re.findall(r"[^\W\d_]+(?:-[^\W\d_]+)?(?!'?\w)", x))      # « vent'i » : voyelle élidée, le mot ne compte pas
                for groupes, mot, r1, r0 in regles:
                    if g not in groupes: continue
                    for q, d, k in ((r1, un, "1"), (r0, zero, "0")):
                        f = {m[0].strip() for m in re.finditer(q[1:], x)} if q[0] == "~" else {m for m in mots if re.fullmatch(q, m)}
                        if f: d[mot] |= f
                        classes[t].update((k, g, m) for m in f)
            for m in set(un) & set(zero):      # les deux formes du même mot : en graphies parallèles ou dans le même texte, il ne tranche pas
                if t not in ("f053",): del un[m], zero[m]
                else: del zero[m]              # un b écrit suffit, le v à côté peut être orthographique
            dire = lambda d: [f"{m} : {', '.join(sorted(f)[:4])}" for m, f in d.items()]
            if v := valeur(len(un), len(zero)): sortie[lieu, t] = v, dire(un), dire(zero)
        if sortie.get((lieu, "f013"), "0")[0] != "0" and sortie.get((lieu, "f012"), "?")[0] != "0": del sortie[lieu, "f013"]      # diphtongue peut-être spontanée
    return sortie, classes


def main():
    T = lire(); sortie, classes = coder(T)
    if "--formes" in sys.argv:
        for t, c in classes.items():
            for k in "10": print(t, k, " ".join(f"{g}:{f}×{n}" for (kk, g, f), n in c.most_common() if kk == k)[:1500])
        return
    M = matrice_etude()
    noms, _ = charger_geonames(); ref = [(m[6], xyz(*m[1:3]), c) for c, m in localiser_etude(noms)[0].items()]
    bilan, pres = defaultdict(Counter), {}
    for lieu, X in T.items():
        if q := [(km(xyz(*X[0][1:3]), p), n, c) for n, p, c in ref if km(xyz(*X[0][1:3]), p) < 4]: pres[lieu] = min(q)
    for (l, t), v in sortie.items():
        if l in pres and t in M and (e := M[t][pres[l][2] + 9]) in ("0", "1"):
            bilan[t][v[0] == e] += 1
            if v[0] != e: print(f"  écart {t} {l} {T[l][0][5]} : étude {e}, texte {v}")
    print("accords :", sum(b[True] for b in bilan.values()), "écarts :", sum(b[False] for b in bilan.values()), "|", len(pres), "points de l'étude ; groupes", dict(Counter(X[0][5] for X in T.values())))
    for t in REGLES: print(t, dict(Counter(v[0] for (l, tt), v in sortie.items() if tt == t)), "étude", dict(bilan[t]))
    lus = [(r["trait"], xyz(float(r["lat"]), float(r["lon"]))) for r in csv.DictReader(open(RACINE / "data/brut/atlas_lus.csv", encoding="utf-8-sig"))]
    neuf = []
    for (l, t), (v, un, zero) in sortie.items():
        if (l, t) == ("Viroinval", "f058"): continue      # retiré : inaudible à l'écoute de Sami (lot 312-326)
        if l in pres or any(q == t and km(xyz(*T[l][0][1:3]), p) < 2 for q, p in lus): continue          # déjà codé sur le même texte
        neuf.append(dict(lieu=f"{l}, atlas sonore", trait=t, valeur=v, source=f"AtlR {' '.join(dict.fromkeys(x[0] for x in T[l]))}", statut=STATUT,
                         note=" / ".join(filter(None, ("; ".join(un), "; ".join(zero)))) + (f" ; {NOTE[t]}" if t in NOTE and (un or t != "f007") else "") + " ; relevé dans le texte"))
    print(len(neuf), "valeurs,", len({r["lieu"] for r in neuf}), "lieux")
    if "--ecrire" in sys.argv:
        lignes = list(csv.DictReader(open(ZONE, encoding="utf-8-sig", newline="")))
        garde = [r for r in lignes if not (r["source"].startswith("AtlR ") and r["statut"] == STATUT)]
        ecrire_zone(garde + neuf, {f"{l}, atlas sonore": X[0][1:4] for l, X in T.items()} | lire_ajouts())


if __name__ == "__main__":
    main()

"""Code les traits que la graphie distingue dans Papanti (1875), I parlari italiani in Certaldo : un même conte dans ~450 communes.

Usage, depuis la racine :  python src/papanti.py            compte, montre les communes non placées, n'écrit rien
                           python src/papanti.py --formes   montre les formes rangées dans chaque classe
                           python src/papanti.py --ecrire   ajoute à etudes_zone.csv ce qui n'y est pas (« à revoir »)

Lit data/brut/papanti/papanti.txt, texte numérisé (iparlariitalian00unkngoog, archive.org), téléchargé au premier lancement.
Une forme compte une fois par mot, pas par occurrence. Valeurs : mêmes règles que src/tppsr.py.
Quand la graphie du trait absent est celle de l'italien, elle ne prouve rien : f046, f053, f115 et f145 ne reçoivent que des 1,
et -o, -are, « quando » ne valent pas 0 (Naples écrit « tempo » et dit [ə]).
Compare aux points de l'étude à moins de 12 km. Non codé, car la graphie ne tranche pas : [y], timbre des voyelles, CT > [jt] sous « fat », clitiques sujets.
"""
import csv, re, sys, urllib.request
from collections import Counter, defaultdict
from difflib import SequenceMatcher

from maillage import RACINE, charger_geonames, choisir, cle, dans_emprise, km, localiser_etude, matrice_etude, xyz
from tppsr import STATUT, ZONE, ecrire_zone, valeur

TEXTE = RACINE / "data/brut/papanti/papanti.txt"
URL = "https://archive.org/download/iparlariitalian00unkngoog/iparlariitalian00unkngoog_djvu.txt"
# province de 1875 (début du nom, tolère le texte numérisé) : commune qui sert de centre
CENTRES = {"ABRUZZO C": "Chieti", "ABRUZZO ULTERIORE I": "Teramo", "ABRUZZO ULTERIORE II": "L'Aquila", "BASILICATA": "Potenza", "CALABRIA C": "Cosenza",
           "CALABRIA ULTERIORE I": "Reggio Calabria", "CALABRIA ULTERIORE II": "Catanzaro", "CAPITANATA": "Foggia", "GIRGENTI": "Agrigento", "MOLISE": "Campobasso",
           "MASSA": "Massa", "PORTO M": "Imperia", "PRINCIPATO C": "Salerno", "PRINCIPATO U": "Avellino", "REGGIO D": "Reggio Emilia", "TERRA DI B": "Bari",
           "TERRA DI L": "Caserta", "TERRA DI O": "Lecce", "UMBRIA": "Perugia", "PESARO": "Pesaro", "ASCOLI": "Ascoli Piceno"}
RAYON = 95      # km autour du centre de la province
# noms trop abîmés, ou hors des provinces du royaume : lus par Claude, commune d'aujourd'hui
CORRIGE = {"XEDIGINA": "Medicina", "POBBETTA": "Porretta Terme", "MONTEGHIABO SUL CHIESE": "Montichiari", "SALÒ": "Salò", "LUCERÀ DI PUGLIA": "Lucera", "COBTEMIOLIÀ": "Cortemilia",
           "CUNEO": "Cuneo", "TICCHIO": "Vicchio", "CESENA": "Cesena", "CANICATTÌ": "Canicattì", "CIANCIANA": "Cianciana", "GIBOENTI": "Agrigento", "SANTA FIORA": "Santa Fiora", "LITOENO": "Livorno",
           "LODI": "Lodi", "MILANO": "Milano", "PANANO": "Fanano", "TIGNOLA": "Vignola", "PADOVA": "Padova", "PADOYA": "Padova", "PORTO MAURIZIO": "Imperia", "FAENZJL": "Faenza", "A LATRI": "Alatri", "ADRIA": "Adria",
           "TIRANO": "Tirano", "ABPINO": "Arpino", "LEGGE": "Lecce", "ITEEA": "Ivrea", "VAICHIUSEIIA": "Valchiusa", "TAIPERGA": "Valperga", "I AZARA": "Mazara del Vallo", "SALAPARUTA": "Salaparuta", "TEAPANI": "Trapani",
           "CASTELFRANCO TENETO": "Castelfranco Veneto", "TITTORIO": "Vittorio Veneto", "ART A": "Arta Terme", "CITIDALE": "Cividale del Friuli", "BURANO": "Burano", "BOLO": "Dolo", "FUMANE": "Fumane", "VICENZA": "Vicenza",
           "BOLOGNA": "Bologna", "AURONZO": "Auronzo di Cadore", "GORIZIA": "Gorizia", "MUGGIA": "Muggia", "TRIESTE": "Trieste", "TRENTO": "Trento", "STRIGNO": "Strigno", "RE VÒ": "Revò", "TUÈNO": "Tuenno",
           "FAIDO": "Faido", "LOC ARNO": "Locarno", "LUGANO": "Lugano", "POSCHIÀVO": "Poschiavo",
           "MOÈNA": "Moena", "GBOPELLO": "Gropello Cairoli", "BOBOOTABO": "Borgo Val di Taro", "HELEZET": "Melezet", "FRA MOLLE": "Pramollo", "PATULLO": "Pavullo nel Frignano",
           "MA MAGO": "Maniago", "BAGNACATALLO": "Bagnacavallo", "MONTE SAN GIULIANO": "Erice"}
REJET = {"ATENONE", "MABOLA"}      # rapprochement trompeur : Avenone, Marola
# textes albanais, grecs, slaves, germaniques, lus un à un. Les textes d'oïl, d'oc, savoyards et catalans de l'appendice ne sont pas placés
NON_ROMANS = {"Barile", "Santa Caterina dello Ionio", "Spezzano Albanese", "Palazzo Adriano", "Bova", "Calimera", "Sternatia", "Acquaviva Collecroce", "Selva di Progno", "Bosco Mesola"}
LETTRES = str.maketrans("YB", "VR")     # confusions courantes des petites capitales, appliquées des deux côtés

# trait : {mot: (motif pour 1, motif pour 0)} ; motifs sur le mot entier, en minuscules
PART = "(?:a?nd|st|(?:ar)?r+iv|torn|insult|ing[iu]+ri|o[lu]?tragg?i|maltratt?|vendic|capit|avanz)"
SONORE = {"fatica": ("fadi\\w*", "fati[ck]\\w*"), "participe en -ATA": (PART + "(?:ada|aa|àa|aja|aia|eda|èda|ae)", PART + "ata"),
          "sapere": ("sav(?:e\\w*|[èéùi]|i[rt]\\w*|ud\\w*)", "sap(?:e\\w*|i[rt]\\w*|ut\\w*)"), "venuta": ("(?:ve|vi|v)?[gn]+(?:u|ü|ù)da", "vi?e?nuta")}
CT = {"fatto": ("fai[tc]\\w{0,2}|fac'?h?|facc", "fatt[ou]")}
PJ, KJ, TCH, PL = "pi[ùuüòö]", "c?chi[ùuòó]", "ci[ùuü]", "plui?s?|pl[ùüi]s?"      # formes de PLUS ; « ciò » est un démonstratif, « pio » un adjectif
VIDE = "(?!)"      # ne correspond à rien
# article devant « re » ou « primo », contractions comprises (al, dal, del). « o re » peut être un vocatif : écarté dès que « al re » paraît dans le même texte
ROI = r"(?:r+[eèé][ij]?|pr[iu]m+[oue]?i?\w{0,2}) "
ILLE_L = r"\b(?:il|el|ol|ul|[adn]\w{0,2}l|l+[uoe]|(?:da|de|ne|a)?ll[uoe])"
ILLE = rf"(?:{ILLE_L}|\b(?:[eaud]r|d[ae]r|r[uo]|[adn]?u)|(?<!\w)u)"
F10 = {"femme": (r"h[eèéi]m+[ie]?n\w", r"f[eéèiou]m+[ie]?n\w"), "fait": (r"h[ae]tt?[oua]|h[ae]cc?[iu]\w*|har[ei]", r"fatt?[oua]|fa[cr][ei]\w*|fait\w?"), "fin": ("h[iì]n[aouei]", "f[iì]n[aouei]"), "force, hors, fort": (r"h[ou]r[zt]?[aei]\w?", r"f[ou]r[zt]?[aei]\w?"), "fatigue": (r"hat[iì]\w+", r"fa[td][iì]\w+")}
REGLES = {
    "f051": SONORE,
    "f053": {"vendetta": ("b[ei]n[dn][ei]\\w+", VIDE), "venire": ("b[ei]n(?:ir\\w*|ut\\w*|ud\\w*)", VIDE), "vedere": ("b[ei]d(?:e(?!t)|i)\\w*|bist[oau]", VIDE)},
    "f088": {"quando": ("quand|quann?", "quan[dn]+u"), "tempo": ("temps?", "tempu"), "primo": ("prim", "primu"), "poco": ("po[ck]h?", "pocu"), "tanto": ("tant?", "tan[td]u"), "fatto": ("fai?tt?|fac[ch]?", "fat[ou]|fai?t+u")},
    # « @ » : mot précédé de di, per, pouvoir (pas « a », clitique sujet dans le Nord) : infinitif sûr, car « suppurtà » peut être un participe
    "f089": {"andare": ("@(?:a?ndar|a?nd[àèé])", "@a?ndari"), "fare": ("@(?:far|fà)", "@fari"), "vendicare": ("@v[ei]n+d?[ei]c?g?(?:ar|[àèé]|aa)", "@v[ei]n+d?[ei][cg]ari"), "supporter": ("@s[ou]p+[ou]rt(?:ar|er|[àèé]|aa)", "@s[ou]p+[ou]rtari"), "consolare": ("@c[ou]ns[ou]l(?:ar|[àèé]|aa)", "@c[ou]ns[ou]lari")},
    "f042": {"andare": ("@a?nd[àèé]", "@a?ndari?"), "fare": ("@fà", "@fari?"), "vendicare": ("@v[ei]n+d?[ei]c?g?(?:[àèé]|aa)", "@v[ei]n+d?[ei][cg]ari?"), "supporter": ("@s[ou]p+[ou]rt(?:[àèé]|aa)", "@s[ou]p+[ou]rt[ae]ri?"), "consolare": ("@c[ou]ns[ou]l(?:[àèé]|aa)", "@c[ou]ns[ou]lari?")},
    "f046": {"conquista": ("cunqu\\w+", VIDE), "supporter": ("s[ou]p+urt\\w+", VIDE), "consolare": ("cuns\\w+", VIDE)},
    "f048": {"quella": ("(?:qu|ch|k)[ei]dd+[aouie]", "(?:qu|ch|k)[ei]ll?[aouie]"), "spalle": ("spadd+[eiu]", "spall?[eiu]")},
    "f060": {"fatto": ("fac[ch]?|fac'?h", "fai?tt?[oua]?")},
    "f061": {"fatto": ("fatt[ou]", CT["fatto"][0])},
    "f059": CT,
    "f035": {"più": (f"{PJ}|{KJ}|{TCH}", PL), "piangere": ("pian[zgs]\\w+|piagn\\w+|c?chian[gcnz]\\w+|c?chiagn\\w+|cian[zs]\\w+", "plan[zgs]\\w+|plaiz\\w+")},
    # comme dans l'étude, [kj] et [tʃ] supposent un stade [pj] : f039 = 1 ou f040 = 1 entraîne f038 = 1
    "f038": {"più": (f"{PJ}|{KJ}|{TCH}", PL), "piangere": ("pian[zgs]\\w+|piagn\\w+|c?chian[gcnz]\\w+|c?chiagn\\w+|cian[zs]\\w+", "plan[zgs]\\w+")},
    "f039": {"più": (KJ, f"{PJ}|{TCH}|{PL}"), "piangere": ("c?chian[gcnz]\\w+|c?chiagn\\w+", "pian[zgs]\\w+|piagn\\w+|cian[zs]\\w+|plan[zgs]\\w+")},
    "f040": {"più": (TCH, f"{KJ}|{PJ}|{PL}"), "piangere": ("cian[zs]\\w+", "c?chian[gcnz]\\w+|c?chiagn\\w+|pian[zgs]\\w+|piagn\\w+|plan[zgs]\\w+")},
    "f115": {"santo": ("sand[oue]?", VIDE)},             # pas « tandu », qui veut dire « alors » dans le Sud
    "f116": {"quando": ("quan+[oue]", "quand[ui]?"), "vendetta": ("[vb][ei]nn[ei]tt?\\w+", VIDE), "piangendo": ("(?:pia|chia)\\w+[ei]nn[ou]", "(?:pian[zs]|chia)\\w+[ei]nd[ou]?")},
    "f145": {"donna": ("(?:d|f)[oóuò]+na", VIDE), "spalle": ("spal[eiaì]", VIDE), "vendetta": ("[vb][ei]n[dn][eéèi]ta", VIDE), "quella": ("(?:qu|ch|k)[eéèi]l[ai]", VIDE), "fatta": ("fata", VIDE)},
    # ajoutés le 31/12/2026 ; « ~ » : motif cherché dans le texte, pas sur un mot
    "f005": {"était": (VIDE, "[eéè]ra|[éè]re|(?:i|j)[eéè]r[ae]")},
    "f007": {"stato": ("(?:i|e)st(?:ad|at)[aou]s?", "st(?:at|ad)[aoue]"), "spalle": ("(?:i|e)spal\\w+", "spa[ld][ld]?[aeiou]\\w*")},
    "f010": F10, "f011": {m: (VIDE, r0) for m, (_, r0) in F10.items()},        # F ou [h] conservé : pas de chute
    "f012": {"terra": ("t(?:i[eéèa]|j[eéè])rr?[ae]", "t[eéè]rr?[ae]"), "morta, forte": ("(?:m|f)(?:uo|uó|ue|ua)rt[ae]", "(?:m|f)[oóò]rt[ae]"), "corpo, porta": ("p(?:uo|ue|ua)rta", "p[oóò]rta")},
    "f013": {"tempo": ("t[ij][eéè]mp[oueièò]?", "t[eéèi]mp[oui]")},
    "f016": {"le roi, le premier": (f"~{ILLE} {ROI}", VIDE), "le roi": (VIDE, f"~\\bsu {ROI}")},
    "f017": {"le roi, le premier": (f"~\\bsu {ROI}", f"~{ILLE} {ROI}")},
    "f019": {"douleur": ("d[ou]r[ouó]r\\w*", "d[ou]l[ouóù]+r\\w*"), "consoler": ("c[ou]ns[ou]r\\w+", "c[ou]ns[ou]l\\w+"), "malheur, mal": (VIDE, "mal[eiua]")},
    "f031": {"quando": ("[ck]an[dt][ou]?", "(?:qu|cu|k[uw])an[dtn]\\w{0,2}")},
    "f047": {"tutto": ("tutt?[aeiou]?", "tott?[aeou]?s?")},
    "f057": {"una": (VIDE, "un+a"), "corona": ("c[ou]r[ouóò]+a", "c[ou]?r[ouóò]+n+a"), "persona": (VIDE, "p[ei]rs[ouóò]+n+[aei]")},
    "f058": {"alcuno, nessuno": ("(?:n[ei]s+|alc|verg|ogn|quac\\w*d)[uüùöò]", "(?:n[ei]s+|n[ei]sci|alc|verg|ogn|quac\\w*d)[iu]?[uüùoöó]n[oui]?"), "bene": (VIDE, "b[eéèi]n[ei]?"),
             "pellegrino": ("p[ei]l+[ei]gr[iìí]", "p[ei]l+[ei]gr[iìí]n[oui]?"), "fine": ("f[ìí]", "fin[ei]?")},      # -n- devant voyelle finale maintenue : pas de chute
    "f075": {"faisait, disait": ("(?:fac|dic)(?:ìa|ían|iìa|[iì]a(?:n+[uo]|n))", "(?:fa[csz]|di[csgz])[eéiè]v\\w{1,3}"), "avait": ("av[iìí]a(?:n+[uo])?", "av[eéè]v[aeo]\\w{0,2}")},
    "f101": {"sa couronne": ("~\\b(?:l?la|ra|[dn]\\w*[li]a|al+a) s\\w{1,3}'? c[ou]?r[ouóò]+n+a", "~\\b(?:di?|de|d|per|ed) s\\w{1,3} c[ou]?r[ouóò]+n+a")},
    "f094": {"avec": (VIDE, "con|cun")}, "f095": {"avec": (VIDE, "con|cun")},
    "f102": {"se": ("~\\bsi (?:mis|part|fic|sfog|lagn|pens|pinz|n'and|n'er)\\w*", "~\\bs[eëé] (?:mis|part|fic|sfog|lagn|pens|pinz|n'and|n'er)\\w*")},
    "f110": {"pèlerin, pèlerinage": ("(?:im|m|n)?[pb][eëi]?d?l+[ei]?[gr]r?[iìí]\\w+", "(?:im|m|n)?[pb][eëi]r[ei]gr[iìí]\\w+")},
    "f129": {"une dame": ("~(?<![\\w'])n+[ua] (?:donn|fimm|femm|sign|gent|bell|gran)\\w*", "~(?<![\\w'])una (?:donn|fimm|femm|sign|zent|gent|bell|gran)\\w*")},
    "f111": {"le roi, le premier": (f"~(?:(?<![\\w'])u|\\b[adn]u|\\bô|\\bo) {ROI}", f"~{ILLE_L} {ROI}")},
    "f120": {"premier": ("pr[eiu]m+i[eéè]\\w{0,2}", "prim+[aoeiu]?|prin")},
    "f126": {"dire": ("ri(?:ss[ie]\\w{0,4}|tt[oui]|ci(?:a|t|nn)\\w*)", "di(?:ss[ie]\\w{0,4}|tt[oui]|ci(?:a|t|nn)\\w*)"), "dopo": ("rop+[ou]", "dop+[ouei]?"), "donna": ("r[ou]nn[aeu]", "d[ou]nn[aeu]")},
}
NOTE = "d'après la graphie de 1875"


def morceaux():
    """[nom imprimé, province, page approchée, texte du conte sans les notes]"""
    if not TEXTE.exists():
        TEXTE.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(URL, TEXTE.with_suffix(".part")); TEXTE.with_suffix(".part").replace(TEXTE)
    L = [re.sub(r"\s+", " ", l).strip() for l in TEXTE.read_text(encoding="utf-8").split("\n")]
    debut = next(i for i, l in enumerate(L) if l.startswith("PROVINCIA DI ABRUZZO"))
    titre = re.compile(r"^\W{0,3}([A-ZÀ-Ý][A-ZÀ-Ý'’ .\-]{2,45}?)\s*(\([^)]{2,60}\)?)?\s*[*'’(0-9)]{0,4}\s*[—–]\s*(.*)")
    prov, page, sortie = "", 52, []
    for l in L[debut:]:
        if l.startswith("Digitized"): page += 1         # une mention par page ; l'en-tête imprimé recale quand il est lisible
        n = re.match(r"^(\d{2,3}) SAGGI|.*(?:PROV|PRINC|TERRA|SAGGI).* (\d{2,3})$", l)
        if n and abs(int(n[1] or n[2]) - page) < 4: page = int(n[1] or n[2])
        if m := re.match(r"^\W*PROVINCIA (?:DI|D ?['’]|DELLA) ?(.+)", l): prov = re.sub(r"[^A-ZÀ-Ý ]", "", m[1].split("(")[0]).strip(); continue
        if "SAGGI MODERNI" in l or re.match(r"^(Digitized|Google|by\b)", l): continue
        if (m := titre.match(l)) and "SAGG" not in m[1]: sortie.append([m[1].strip(" .-"), prov, page, [m[3]]])
        elif sortie: sortie[-1][3].append(l)
    for s in sortie:
        garde = []
        for l in s[3]:
            mots = sum(len(x.split()) for x in garde)
            if mots > 200 and (mots > 400 or re.match(r"^(Prof|Avv|Dott|Cav|Sac|Ing|Cont|March|Can|Ab|Don|Dr|Comm|Arc|Barone|\*|\(?1\)?[ .)])", l)): break
            garde.append(l)
        s[3] = re.sub(r"(\w)- (\w)", r"\1\2", " ".join(garde))
    return sortie


def centre(prov):
    c = [k for k in CENTRES if prov.startswith(k)]
    if prov.startswith(("ABRUZZO U", "CALABRIA U")): return CENTRES[prov.split(" ")[0] + (" ULTERIORE I" if re.search(r" I\.?$", prov) else " ULTERIORE II")]
    return CENTRES[max(c, key=len)] if c else prov.split("  ")[0].title()


def placer(S, noms):
    """Commune de GeoNames portant ce nom dans la province, ou à défaut le nom le plus proche à une ou deux lettres. {indice: (lieu, note)}, non placés"""
    par_nom = defaultdict(list)
    for v in noms.values():
        for r in v:
            if r[0] == "IT" and r[3] == "A": par_nom[r[6]].append(r)
    communes = [max(v, key=lambda r: r[4]) for v in par_nom.values()]
    places, manque = {}, []
    for i, (nom, prov, _, _) in enumerate(S):
        if nom in CORRIGE:
            c = [r for r in noms[cle(CORRIGE[nom])] if r[0] in ("IT", "CH")]
            if c: places[i] = (max(c, key=lambda r: (r[3] == "A", r[4])), f"« {nom} » dans le texte numérisé" if cle(nom) != cle(CORRIGE[nom]) else "")
            else: manque.append(f"{nom} (corrigé, introuvable)")
            continue
        if nom in REJET: manque.append(nom); continue
        c = max((r for r in noms.get(cle(centre(prov)), []) if r[0] == "IT"), key=lambda r: r[4], default=None)
        pres = [r for r in communes if c and km(xyz(*r[1:3]), xyz(*c[1:3])) < RAYON]
        exact = [r for r in noms.get(cle(nom), []) if r[0] == "IT" and c and km(xyz(*r[1:3]), xyz(*c[1:3])) < RAYON]
        if exact: places[i] = (max(exact, key=lambda r: (r[3] == "A", r[4])), ""); continue
        plat = lambda t: cle(t).upper().translate(LETTRES).replace(" ", "")
        notes = sorted(((SequenceMatcher(None, plat(nom), plat(r[6])).ratio(), r) for r in pres), key=lambda x: x[0], reverse=True)[:2]
        if len(notes) == 2 and notes[0][0] >= .8 and notes[0][0] - notes[1][0] >= .05: places[i] = (notes[0][1], f"« {nom} » dans le texte numérisé")
        else: manque.append(f"{nom} ({prov}{', proche de ' + notes[0][1][6] if notes else ''})")
    return places, manque


def coder(texte, classes):
    t = texte.lower().replace("’", "'")
    mots, sortie = set(re.findall(r"[a-zà-ÿ]+", t)), {}
    mots |= {"@" + m for m in re.findall(r"\b(?:di|de|d'|per|pe|pi|par|pa|po[dt]\w*|pol|po') ?([a-zà-ÿ]+)", t)}
    for trait, regles in REGLES.items():
        un, zero = [], []
        for etymon, (r1, r0) in regles.items():
            f1, f0 = (sorted({m[0].strip() for m in re.finditer(r[1:], t)} if r[0] == "~" else {m for m in mots if re.fullmatch(r, m)}) for r in (r1, r0))
            for f, k in ((f1, "1"), (f0, "0")):
                for m in f: classes[trait][k, etymon, m] += 1
            if bool(f1) != bool(f0): (un if f1 else zero).append(f"{etymon} : {', '.join((f1 or f0)[:3])}")    # les deux formes dans un texte : mot non compté
        if trait == "f145" and len(un) < 2: continue        # une consonne simple isolée peut être une négligence
        if v := valeur(len(un), len(zero)): sortie[trait] = v, un, zero
    if sortie.get("f013", "0")[0] != "0" and sortie.get("f012", "?")[0] != "0": del sortie["f013"]      # diphtongue peut-être spontanée, comme dans fable.py
    return sortie


def main():
    S = morceaux(); noms, _ = charger_geonames()
    places, manque = placer(S, noms)
    classes, nouvelles, vus, homonymes, exclus = defaultdict(Counter), [], set(), [], []
    with open(ZONE, encoding="utf-8-sig", newline="") as f: lignes = list(csv.DictReader(f))
    garde = [r for r in lignes if not (r["source"].startswith("Pap75 ") and r["statut"] == STATUT)]
    for i, (r, note) in places.items():
        lieu = r[6]
        if lieu in vus: continue                    # seconde version au même lieu : la première seulement
        m, _ = choisir([x for x in noms[cle(lieu)] if dans_emprise(x, "Pap75")])
        if km(xyz(*m[1:3]), xyz(*r[1:3])) > 8: homonymes.append(lieu); continue     # la carte le placerait ailleurs
        vus.add(lieu)
        if lieu in NON_ROMANS or len(S[i][3].split()) < 120: exclus.append(lieu); continue
        for t, (v, un, zero) in coder(S[i][3], classes).items():
            compte = f"{len(un)} mots contre {len(zero)} ; " if un and zero else ""
            if t == "f058" and v == "0" and not re.search(r"n\b", " ".join(zero)): compte += "voyelle finale conservée, N non final ; "
            nouvelles.append(dict(lieu=lieu, trait=t, valeur=v, source=f"Pap75 p. {S[i][2]}", statut=STATUT,
                                  note=compte + " / ".join(", ".join(x) for x in (un, zero) if x) + f" ; {NOTE}" + (f" ; {note}" if note else "")))
    M, bilan = matrice_etude(), defaultdict(Counter)
    ref = [(xyz(*m[1:3]), c, m[6]) for c, m in localiser_etude(noms)[0].items()]
    for i, (r, _) in places.items():        # communes à moins de 12 km d'un point de l'étude : la variété peut différer
        for p, c, voisin in ref:
            if r[6] in vus and r[6] not in exclus and km(p, xyz(*r[1:3])) < 12:
                for t, v in coder(S[i][3], defaultdict(Counter)).items():
                    if (e := M[t][c + 9]) in "01":
                        bilan[t][v[0] == e] += 1
                        if v[0] != e: print(f"  écart {t} {r[6]} / {voisin} : étude {e}, texte {v}")
    if "--formes" in sys.argv:
        for t, c in classes.items():
            for k in "10": print(t, k, "|", " ".join(f"{m}×{n}" for (kk, _, m), n in c.most_common() if kk == k)[:600])
        return
    print(len(S), "textes,", len(places), "placés,", len(vus), "communes ; non placés :", "; ".join(manque), "\nHOMONYMES écartés :", homonymes, "\nLANGUE ou longueur, écartés :", exclus)
    for t in REGLES: print(t, dict(Counter(r["valeur"] for r in nouvelles if r["trait"] == t)), "étude", dict(bilan[t]))
    print(len(nouvelles), "valeurs")
    if "--ecrire" in sys.argv:
        ecrire_zone(garde + nouvelles)


if __name__ == "__main__":
    main()

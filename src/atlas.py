"""Assemble le tableau complet de l'atlas sonore du LISN et repère les parlers du périmètre.

Usage, depuis la racine du projet :  python src/atlas.py

Lit    data/brut/atlas/*.json, copies de https://atlas.lisn.upsaclay.fr/ (CC BY-NC-SA 4.0)
Écrit  data/produit/atlas_points.csv, une ligne par texte. Rien n'est supprimé :
       les entrées écartées gardent perimetre=0 et un motif.
"""
import csv, html, json, re, unicodedata
from collections import defaultdict
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
BRUT, PROD = RACINE / "data/brut/atlas", RACINE / "data/produit"
FICHIERS = ["atlas", "AtlasI", "AtlasCH", "AtlasG", "AtlasBO"]
COLS = ["id", "nom", "lieu", "variante", "pays_atlas", "dialecte_atlas", "lon", "lat", "affiche",
        "perimetre", "motif", "graphie", "texte", "texte_identique_a", "son"]

# Début de fable en germanique, breton, basque, cornique, slave, albanais, etc.
NON_ROMAN = re.compile(r"\b(s[ouüùúòóö]+e?nn?[aeäáuùiå]*|z[ouóòö]+n(ne?)?|zunne?|zunn?[ae]|sunnä|schonna|sónnó|"
                       r"heol|howl|eki\w*|eguzki\w*|iguzki\w*|iduzki\w*|wiat[e]r\w*|wětřik|severák|vareia|vorés|zùna|"
                       r"nord?wind|nòrd\w+|biis\w*|usersar|tramuntana[;] )\b", re.I)
ROMAN_MALGRE_TOUT = re.compile(r"\b(soleu|solelh|sorelh|soulèu|son mant)", re.I)
# Entrées dont le texte ne suffit pas (vide, bilingue, langue isolée), relues à la main.
NON_ROMAN_NOMS = {"Lauterbrunnen", "Gondo", "Calimera", "Sternatia", "Montecilfone", "Bozen", "Brixen", "Timau",
                  "Frascineto", "Spezzano", "Moerbeke", "LSF", "Sankt Vith2", "Sankt Vith3",
                  "Raeren_Hauset", "Raeren_Eynatten", "klal yiddish", "manouche", "arabe algérien", "arabe tunisien"}
# Îlots linguistiques rattachés à une aire du périmètre mais situés ailleurs.
ILOTS = {"Guardia Piemontese", "Celle di San Vito", "Alghero", "Carloforte", "Carloforte_1", "Bonifacio"}
LANGUES_NORD = re.compile(r"Gallo-italico|Occitano|Francoprov|Friulano|Veneto|ladin|Ligure", re.I)
HORS_EXPRES = {"français luxembourgeois", "français", "latin", "Latino sine flexione", "espéranto", "çcleonika",
               "Français (Neuchâtel)", "Genève", "Wahlain",
               "Guadeloupe", "Martinique", "Guyane", "Réunion", "tayo", "Istro-Romanian (Zheyanski)", "Istro-Romanian (Vlashki)"}

def net(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]*>", " ", s or ""))).strip()

def cle(s):
    s = unicodedata.normalize("NFD", s.split("/")[0].lower())
    return re.sub(r"_?\d+$", "", re.sub(r"[^a-z0-9_]", "", s))

def dans_perimetre(nom, langue, lon, lat, texte):
    """(0/1, motif). Tri géographique large : dit quel parler regarder, pas à quel dialecte il appartient."""
    if nom in ILOTS: return 1, "îlot"
    if nom in HORS_EXPRES: return 0, "hors périmètre"
    if langue == "Walser" or "Albanese" in langue or nom in NON_ROMAN_NOMS: return 0, "non roman"
    if LANGUES_NORD.search(langue): return 1, ""
    debut = texte[:75]
    if NON_ROMAN.search(debut) and not ROMAN_MALGRE_TOUT.search(debut): return 0, "non roman"
    if not (-5 <= lon <= 14 and 38.5 <= lat <= 51.3): return 0, "hors périmètre"
    if lon < -1.3 and lat < 43.9: return 0, "hors périmètre"          # castillan, asturien, galicien
    if 8.4 < lon < 9.7 and lat < 43.1: return 0, "hors périmètre"      # Corse, Sardaigne
    if lon > 9.7 and lat < 44 and nom != "Novafeltria": return 0, "hors périmètre"  # sud de La Spezia-Rimini
    if "Istria" in langue: return 0, "à trancher : istriote"
    return 1, ""

# Points de l'étude hors périmètre ; tous les autres doivent être retrouvés dans l'atlas.
ETUDE_HORS = set("gle por cas ast cor tos laz umb mac sal cal sic abr cam mol pug luc gsa sar sab".split())

EXONYMES = {"Huesca": "Uesca", "Padua": "Padova", "Milan": "Milano"}

def controler(lignes):
    with open(BRUT.parent / "matrice_etude.csv", encoding="utf-8") as f: r = list(csv.reader(f))
    lieux = {l["lieu"] for l in lignes if l["perimetre"] and l["texte"]}
    attendus = {c: EXONYMES.get(n, n) for c, n in zip(r[1][9:], r[3][9:]) if c not in ETUDE_HORS}
    manque = [f"{c} {n}" for c, n in attendus.items() if cle(n) not in lieux]
    print(f"points de l'étude retrouvés : {len(attendus) - len(manque)}/{len(attendus)}", *manque, sep="\n  absent ")

def charger(nom):
    return json.loads((BRUT / f"{nom}.json").read_text(encoding="utf-8-sig"), strict=False)["tabres"]

def main():
    codes = {}
    for m in charger("AtlasWords"):
        p = re.match(r"items/([a-z]{3}(?:_?\d)?)_", m["soundfile"])
        if p: codes[cle(net(m["name"]))] = p[1]
    lignes = []
    for f in FICHIERS:
        for n, r in enumerate(charger(f)):
            nom, langue = net(r["name"]), net(r.get("language"))
            if langue in ("???", "XXXX"): langue = ""
            lon, lat = float(r["lon"]), float(r["lat"])
            for v in ("", "1", "2", "3"):
                texte = net(r.get("text" + v))
                if v and not texte: continue
                ok, motif = dans_perimetre(nom, langue, lon, lat, net(r["text"]))
                if f in ("AtlasG", "AtlasBO"): ok, motif = 0, "hors périmètre"
                lignes.append(dict(id=f"{f}:{n}", nom=nom, lieu=cle(nom), variante=v or "0", pays_atlas=net(r["country"]),
                    dialecte_atlas=langue or codes.get(cle(nom), ""), lon=lon, lat=lat, affiche=int(bool(r["display"])),
                    perimetre=ok, motif=motif, graphie=net(r.get("graphie" + v)), texte=texte, son=r.get("soundfile" + v, "")))
    par_texte = defaultdict(list)
    for l in lignes:
        if l["texte"]: par_texte[l["texte"]].append(l)
    for l in lignes:
        l["texte_identique_a"] = " | ".join(sorted({a["nom"] for a in par_texte.get(l["texte"], []) if a["lieu"] != l["lieu"]}))
    with open(PROD / "atlas_points.csv", "w", newline="", encoding="utf-8-sig") as s:
        w = csv.DictWriter(s, COLS); w.writeheader(); w.writerows(lignes)
    controler(lignes)
    p = [l for l in lignes if l["perimetre"]]
    utiles = [l for l in p if l["texte"] and l["affiche"]]
    print(f"{len({l['id'] for l in lignes})} entrées, {len(lignes)} textes ; périmètre : {len({l['id'] for l in p})} entrées, "
          f"{len({l['lieu'] for l in p})} lieux, dont {len({l['lieu'] for l in utiles})} affichés avec texte")

if __name__ == "__main__":
    main()

"""Carte d'un trait : valeurs 0, 1/0, 1 aux points codés, et isoglosse calculée.

Usage, depuis la racine du projet :  python src/carte.py f003 [autre trait...]
       un seul mot de l'ALF, sans autre source :  python src/carte.py f003:0250
       les 16 grandes isoglosses et leur page d'ensemble :  python src/carte.py romania

Lit    data/brut/etudes_zone.csv, data/produit/matrice_enrichie.csv, data/produit/traits.csv
       data/produit/alf/*_relecture.csv, si le trait y a une colonne (tri de Sami, relu)
       data/brut/atlas_lus.csv : formes lues dans les textes de l'atlas, validées par Sami
       data/brut/geonames/ et data/brut/fonds/, téléchargés au premier lancement
       (Natural Earth, domaine public ; départements : france-geojson, données IGN et INSEE)
Écrit  data/produit/cartes/<trait>.html, et romania.html

L'isoglosse est une interpolation entre points, jamais une donnée : aucune valeur n'en est tirée.
"""
import csv, html, json, math, re, sys, urllib.request
from collections import Counter, defaultdict

import numpy as np

from maillage import ALF_CORRIGES, RACINE, charger_geonames, choisir, cle, dans_emprise, localiser_etude

FONDS = RACINE / "data/brut/fonds"
URL = {"pays": "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_admin_0_countries.geojson",
       "departements": "https://raw.githubusercontent.com/gregoiredavid/france-geojson/master/departements-version-simplifiee.geojson"}
CADRE = (-10, 18.7, 36.5, 51.2)  # longitudes, latitudes
NUM = {"0": 0, "1/0": .5, "1": 1}
COULEUR = {"0": "#257de0", "1/0": "#00b894", "1": "#f47230"}
PAS, PLEIN, TIRETS, MAX = 5, 30, 90, 250  # km : maille, trait plein, tirets, au-delà pas de tracé
GRIS = "#8a8a8a"
CONTROLES = {"tirage_papanti.csv": "144-163", "tirage_verbaalpina.csv": "164-183"}
ROMANS = "FRA ESP PRT ITA CHE BEL LUX AND MCO SMR VAT JEY GGY".split()     # pas de tracé ailleurs
RAPPEL = {"f003": "CA latin. 0 = [k] ; 1 = [tʃ], [ʃ], [ts], [s], [θ] ou palatale [c]. ALF : « chanter » et « chat » ; 1/0 quand les deux mots divergent."}
# faisceaux classiques de la dialectologie romane : présentation seulement, ni pondération ni groupes de parlers
FAISCEAUX = [
    ("Autour de la ligne La Spezia-Rimini", {"f051": "Sonorisation des occlusives intervocaliques", "f145": "Dégémination", "f096": "Pluriels en -e, -i au lieu de -s", "f059": "CT latin > [jt]"}),
    ("Gaule du Nord", {"f003": "CA latin palatalisé", "f108": "Infinitif du 1er groupe en -[e]", "f008": "Chute de S implosif", "f066": "E long latin > [wɛ]"}),
    ("De la Gaule à l'Italie du Nord", {"f033": "U long latin > [y]", "f056": "Voyelles nasales", "f088": "Chute des voyelles finales autres que -a", "f078": "Pronom sujet exprimé"}),
    ("Gascogne, Pyrénées et péninsule Ibérique", {"f010": "F latin > [h]", "f053": "Bétacisme, V > [b]", "f057": "Chute de N intervocalique", "f058": "Chute de N final"}),
]
LIGNES = ["#2a78d6", "#eb6834", "#1baf7a", "#4a3aa7"]
ORIGINES = {"confirmé": "● confirmé", "à revoir": "○ à revoir", "étude": "■ étude", "texte": "■ pilote", "ALF": "▲ ALF, trié ou validé par Sami", "ALF proposé": "△ ALF, proposé", "atlas": "◆ atlas sonore"}
VILLES = {"Bordeaux": (44.84, -.58), "Toulouse": (43.6, 1.44), "Limoges": (45.83, 1.26), "Lyon": (45.76, 4.84),
          "Marseille": (43.3, 5.37), "Genève": (46.2, 6.15), "Paris": (48.86, 2.35), "Nancy": (48.69, 6.18), "Lille": (50.63, 3.06),
          "Caen": (49.18, -.37), "Nantes": (47.22, -1.55), "Dijon": (47.32, 5.04), "Turin": (45.07, 7.69), "Milan": (45.46, 9.19),
          "Gênes": (44.41, 8.93), "Venise": (45.44, 12.33), "Barcelone": (41.39, 2.17), "Valence": (39.47, -.38), "Saragosse": (41.65, -.88)}


def xy(lat, lon):
    return (lon - CADRE[0]) * 111.2 * math.cos(math.radians(44)), (CADRE[3] - lat) * 111.2


def fond(nom, garde=None):
    f = FONDS / f"{nom}.geojson"
    if not f.exists():
        FONDS.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(URL[nom], f.with_suffix(".part"))
        f.with_suffix(".part").replace(f)
    d = []
    for o in json.loads(f.read_text(encoding="utf-8"))["features"]:
        if garde and o["properties"]["ADM0_A3"] not in garde: continue
        g = o["geometry"]
        for poly in g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]:
            lons, lats = zip(*(p[:2] for p in poly[0]))
            if max(lons) < CADRE[0] or min(lons) > CADRE[1] or max(lats) < CADRE[2] or min(lats) > CADRE[3]: continue
            d += ["M" + "L".join("%.1f %.1f" % xy(p[1], p[0]) for p in anneau) + "Z" for anneau in poly]
    return "".join(d)


def aveugle():
    """Lignes tirées pour un contrôle dont l'export de Sami n'est pas encore arrivé."""
    return {(r["lieu"], r["trait"], r["source"]) for f, lot in CONTROLES.items()
            if not any((RACINE / d / f"relecture_{lot}.csv").exists() for d in ("data/brut/controle", "data/produit/controle"))
            for r in csv.DictReader(open(RACINE / "data/brut/controle" / f, encoding="utf-8-sig"))}


def points(trait, noms, etude, carte=""):
    """Points localisés {lieu, valeur, x, y, texte...} et lieux non localisés. carte : un seul mot de l'ALF, sans autre source."""
    pts, manque, masques = [], [], aveugle()
    def ajoute(lieu, v, lat, lon, origine, detail):
        x, y = xy(lat, lon)
        pts.append(dict(lieu=lieu, v=v, x=x, y=y, origine=origine, detail=detail))
    for r in csv.DictReader(open(RACINE / "data/brut/etudes_zone.csv", encoding="utf-8-sig")):
        if r["trait"] != trait: continue
        cand = [c for c in noms[cle(r["lieu"])] if dans_emprise(c, re.match(r"\w+", r["source"])[0])]
        if not cand: manque.append(f"{r['lieu']} ({r['valeur']})"); continue
        m, homonyme = choisir(cand)
        if (r["lieu"], trait, r["source"]) in masques:
            ajoute(r["lieu"], "?", m[1], m[2], "à revoir", r["source"] + " ; relecture à l'aveugle en cours, valeur masquée"); pts[-1]["gris"] = 1
            continue
        ajoute(r["lieu"], r["valeur"], m[1], m[2], "confirmé" if "confirmé par Sami" in r["statut"] else "à revoir",
               " ; ".join(filter(None, (r["source"], r["note"], "homonyme possible, place à vérifier" if homonyme else ""))))
    L = list(csv.reader(open(RACINE / "data/produit/matrice_enrichie.csv", encoding="utf-8-sig")))
    ligne = next((l for l in L[4:] if l[0] == trait), None)
    for i, v in enumerate(ligne[3:] if ligne else []):
        if v not in NUM: continue
        dialecte, nom, lon, lat = (l[i + 3] for l in (L[2], L[1], L[3], L[4]))
        if i in etude: ajoute(nom, v, *etude[i][1:3], "étude", f"Boula de Mareüil et al. 2025, {dialecte}")
        elif lat: ajoute(nom, v, float(lat), float(lon), "texte", f"point pilote codé sur la fable, {dialecte}")
        else: manque.append(f"{nom} ({v})")
    alf = {str(p["spIdentifier"]): p for p in json.loads((RACINE / "data/brut/alf/points.json").read_text(encoding="utf-8"))}
    formes = defaultdict(list)      # point ALF -> formes de toutes les cartes lues
    for f in sorted((RACINE / "data/produit/alf").glob("*_relecture.csv")):
        for r in csv.DictReader(open(f, encoding="utf-8-sig")):
            if trait in r and r["valeur_proposee"] not in ("", "Ø", "autre mot") and r[trait] != "so" and carte in ("", r["carte"]): formes[r["point_propose"]].append(r)
    for n, rr in formes.items():
        q, vs = alf[n], {r[trait] for r in rr if r[trait] in NUM}
        gris = not vs or any(r[trait] not in NUM and not r.get("lecteur") for r in rr)      # tri de Sami non tranché : on attend
        lat, lon = ALF_CORRIGES.get(n) or (float(q["latitude"]), float(q["longitude"]))
        ajoute(q["placeName"], "?" if gris else vs.pop() if len(vs) == 1 else "1/0", lat, lon,
               "ALF" if any(r.get("lecteur") != "Claude" for r in rr) else "ALF proposé",
               f"ALF, point {n}\n" + "\n".join(f"{r['titre'].lower()} [{r['valeur_proposee']}]{' (lecture de Claude, à valider)' if r.get('lecteur') == 'Claude' else ''} {r['motif']}" for r in rr))
        if gris: pts[-1]["gris"] = 1
    for r in csv.DictReader(open(RACINE / "data/brut/atlas_lus.csv", encoding="utf-8-sig")):
        if r["trait"] == trait: ajoute(r["lieu"], r["valeur"], float(r["lat"]), float(r["lon"]), "atlas", " ; ".join(filter(None, (f"{r['source']} : {r['formes']}", r["note"]))))
    return ([p for p in pts if p["origine"].startswith("ALF")], []) if carte else (pts, manque)


def surface(P, V, X, Y):
    """Moyenne des valeurs pondérée par l'inverse de la distance puissance 4, lissée sur 8 km."""
    dx, dy = X[..., None] - P[:, 0], Y[..., None] - P[:, 1]
    w = dx * dx + dy * dy + 64.
    w = 1 / (w * w)
    return (w * V).sum(-1) / w.sum(-1)


MAILLES = {}        # masque, calculé une fois par processus


def isoglosse(P, V, terre=None):
    """Segments où la surface passe par 0,5 (marching squares), avec la distance au plus éloigné des deux camps.
    terre : masque au km [y, x] ; ailleurs, rien n'est calculé."""
    xs, ys = np.arange(0, xy(0, CADRE[1])[0], PAS), np.arange(0, xy(CADRE[2], 0)[1], PAS)
    utile = np.ones((len(ys), len(xs)), bool)
    if terre is not None:       # mailles à moins de deux pas d'une terre, pour que la côte soit complète
        if id(terre) not in MAILLES:
            MAILLES[id(terre)] = np.array([[terre[max(0, int(y) - 2 * PAS):int(y) + 2 * PAS, max(0, int(x) - 2 * PAS):int(x) + 2 * PAS].any() for x in xs] for y in ys])
        utile = MAILLES[id(terre)]
    dx2 = ((xs[:, None] - P[:, 0]) ** 2 + 64.).astype(np.float32)     # même calcul que surface(), ligne par ligne : cinq fois plus rapide
    py, V32 = P[:, 1].astype(np.float32), V.astype(np.float32)
    Z = np.full(utile.shape, np.nan)
    for i, y in enumerate(ys):
        if not utile[i].any(): continue
        w = dx2[utile[i]] + (np.float32(y) - py) ** 2
        w = 1 / (w * w)
        Z[i, utile[i]] = w @ V32 / w.sum(-1) - .5 + 1e-9
    non, oui = P[V <= .5], P[V >= .5]
    if not len(non) or not len(oui): return []
    seg = []
    coins = sum((Z > 0)[a:len(ys) - 1 + a, b:len(xs) - 1 + b].astype(int) for a in (0, 1) for b in (0, 1))
    connus = sum(np.isfinite(Z)[a:len(ys) - 1 + a, b:len(xs) - 1 + b].astype(int) for a in (0, 1) for b in (0, 1))
    for i, j in zip(*np.where((coins > 0) & (coins < 4) & (connus == 4))):
        c = [(xs[j], ys[i], Z[i, j]), (xs[j + 1], ys[i], Z[i, j + 1]), (xs[j + 1], ys[i + 1], Z[i + 1, j + 1]), (xs[j], ys[i + 1], Z[i + 1, j])]
        t = [(a[0] + (b[0] - a[0]) * a[2] / (a[2] - b[2]), a[1] + (b[1] - a[1]) * a[2] / (a[2] - b[2]))
             for a, b in zip(c, c[1:] + c[:1]) if (a[2] > 0) != (b[2] > 0)]
        for a, b in zip(t[::2], t[1::2]):
            d = max(np.hypot(*(q - a).T).min() for q in (non, oui))
            if d <= MAX: seg.append((a, b, d))
    return seg


def chemins(seg):
    """Tracés SVG de l'isoglosse selon l'écart entre les deux camps : plein, tirets, points."""
    trace = {"plein": "", "tirets": "", "points": ""}
    for a, b, d in seg:
        k = "plein" if d <= PLEIN else "tirets" if d <= TIRETS else "points"
        if k != "plein" and (a[0] // 15 + a[1] // 15) % 2: continue  # un carré de 15 km sur deux : effet de tirets
        trace[k] += "M%.1f %.1fL%.1f %.1f" % (*a, *b)
    return trace


def page(trait, noms, etude, carte=""):
    pts, manque = points(trait, noms, etude, carte)
    if not pts: raise SystemExit(f"{trait} : aucun point localisé")
    gris, tous, pts = [p for p in pts if "gris" in p], pts, [p for p in pts if "gris" not in p]
    P, V = np.array([(p["x"], p["y"]) for p in pts]), np.array([NUM[p["v"]] for p in pts])
    seg = isoglosse(P, V)
    s = surface(P, V, P[:, 0], P[:, 1])
    contre = sorted({p["lieu"] for p, a, b in zip(pts, V, s) if abs(a - b) > .5})
    ij = np.argwhere(np.triu((np.hypot(*(P[:, None] - P[None]).transpose(2, 0, 1)) < 3) & (V[:, None] != V[None])))
    divergents = [f"{pts[i]['lieu']} ({pts[i]['origine']} {pts[i]['v']}, {pts[j]['origine']} {pts[j]['v']})" for i, j in ij]
    trace = chemins(seg)
    larg, haut = xy(CADRE[2], CADRE[1])
    e = html.escape
    forme = {"étude": '<rect x="-4" y="-4" width="8" height="8"', "texte": '<rect x="-4" y="-4" width="8" height="8"', "ALF": '<path d="M0-4.2L4 3H-4Z"', "ALF proposé": '<path d="M0-4.2L4 3H-4Z"',
             "atlas": '<path d="M0-5L5 0 0 5-5 0Z"'}
    def marque(p):
        c = GRIS if "gris" in p else COULEUR[p["v"]]
        return forme.get(p["origine"], '<circle r="4"') + (f' fill="#fff" stroke="{c}" stroke-width="2"/>' if p["origine"] in ("à revoir", "ALF proposé") else f' fill="{c}" stroke="#fff" stroke-width=".7"/>')
    ordre = sorted(tous, key=lambda p: (not p["origine"].startswith("ALF"), p["origine"] in ("étude", "texte"), p["v"] == "1/0", "gris" in p))
    marques = "".join(f'<g class="m" data-x="{p["x"]:.1f}" data-y="{p["y"]:.1f}" data-t="{e(p["lieu"])} : {p["v"]} ({p["origine"]})&#10;{e(p["detail"])}">{marque(p)}</g>' for p in ordre)
    villes = "".join('<g class="v" data-x="%.1f" data-y="%.1f"><circle r="1.5"/><text x="4" y="3">%s</text></g>' % (*xy(*c), n) for n, c in VILLES.items())
    T = {r["id"]: r for r in csv.DictReader(open(RACINE / "data/produit/traits.csv", encoding="utf-8-sig"))}
    nom = T[trait]["innovation"] if trait in T else "trait ajouté, défini dans docs/"
    n, o = Counter(p["v"] for p in pts), Counter(p["origine"] for p in tous)
    cle_ = "".join(f'<span><svg width="12" height="12" viewBox="-6 -6 12 12"><circle r="5" fill="{c}"/></svg> {v} ({n[v]})</span>' for v, c in COULEUR.items())
    if gris: cle_ += f'<span><svg width="12" height="12" viewBox="-6 -6 12 12"><circle r="5" fill="{GRIS}"/></svg> non tranché, hors calcul ({len(gris)})</span>'
    origines = "".join(f"<span>{t} ({o[k]})</span>" for k, t in ORIGINES.items() if o[k])
    lignes = "".join(f'<tr><td>{e(p["lieu"])}<td>{p["v"]}<td>{p["origine"]}<td>{e(p["detail"])}' for p in sorted(tous, key=lambda p: cle(p["lieu"])))
    sortie = RACINE / "data/produit/cartes" / f"{trait}{carte and '_' + carte}.html"
    sortie.parent.mkdir(parents=True, exist_ok=True)
    sortie.write_text(f"""<!DOCTYPE html><html lang="fr"><meta charset="utf-8"><title>{trait} {carte}</title><style>
body{{margin:0 auto;padding:12px 16px;max-width:1300px;font:15px/1.45 system-ui,sans-serif;color:#191919;background:#fff}}h1{{font-size:20px;margin:0}}
.cle{{display:flex;flex-wrap:wrap;gap:4px 18px;margin:8px 0;color:#444}}#c{{width:100%;height:78vh;background:#eaf0f4;touch-action:none;cursor:grab;border:1px solid #ccc}}
.v text{{font-size:10px;fill:#666}}.v circle{{fill:#666}}.v{{pointer-events:none}}path{{vector-effect:non-scaling-stroke}}
#b{{position:fixed;display:none;max-width:340px;white-space:pre-line;background:#fff;border:1px solid #888;padding:6px 8px;font-size:13px;pointer-events:none}}
td,th{{text-align:left;padding:2px 10px 2px 0;vertical-align:top;border-top:1px solid #ddd}}</style>
<h1>{trait} : {e(nom)}{carte and ", ALF " + carte + " seulement"}</h1><p style="margin:4px 0">{RAPPEL.get(trait, "")}</p><div class="cle">{cle_}
{origines}
<span><b>—</b> isoglosse, 0 et 1 à moins de {PLEIN} km</span><span>- - supposée, de {PLEIN} à {TIRETS} km</span><span>- - fin : ordre de grandeur, jusqu'à {MAX} km</span></div>
<svg id="c" viewBox="0 0 {larg:.0f} {haut:.0f}"><defs><clipPath id="terre"><path d="{fond("pays", ROMANS)}"/></clipPath></defs>
<path d="{fond("pays")}" fill="#faf9f6" stroke="#8a8a8a" stroke-width="1"/><path d="{fond("departements")}" fill="none" stroke="#dcd9d2" stroke-width=".7"/>
<g clip-path="url(#terre)" fill="none" stroke="#191919" stroke-linecap="round"><path d="{trace["plein"]}" stroke-width="2.5"/><path d="{trace["tirets"]}" stroke-width="1.8" stroke="#666" stroke-linecap="butt"/><path d="{trace["points"]}" stroke-width="1" stroke="#777" stroke-linecap="butt"/></g>
{villes}{marques}</svg><div id="b"></div>
<p>Molette pour zoomer, glisser pour déplacer, survoler un point pour sa source. L'isoglosse est calculée par interpolation entre les points codés, elle ne vient d'aucune source et ne sert à remplir aucune case. Une zone sans point ne porte pas de tracé.</p>
<p>Points contraires à leur voisinage ({len(contre)}) : {e(", ".join(contre)) or "aucun"}.<br>Sources divergentes à moins de 3 km ({len(divergents)}) : {e(", ".join(divergents)) or "aucune"}.<br>Non localisés, absents de la carte ({len(manque)}) : {e(", ".join(manque)) or "aucun"}.</p>
<details><summary>Tableau des points ({len(tous)})</summary><table><tr><th>Lieu<th>Valeur<th>Origine<th>Source et note{lignes}</table></details>
<p>En gris ({len(gris)}) : {e(", ".join(p["lieu"] for p in gris)) or "aucun"}.</p><p><small>Fonds : Natural Earth ; départements IGN, INSEE, via france-geojson. Lieux : GeoNames, CC BY 4.0. Points carrés : Boula de Mareüil et al. (2025). Triangles : ALF, CartoDialect. Losanges : atlas sonore du LISN, CC BY-NC-SA 4.0.</small></p>
<script>
const c=document.getElementById('c'),b=document.getElementById('b'),W={larg:.0f},H={haut:.0f};let v=[0,0,W,H],g=null;
const ech=()=>Math.max(v[2]/c.clientWidth,v[3]/c.clientHeight);
function trace(){{c.setAttribute('viewBox',v.join(' '));const k=ech();document.querySelectorAll('.m,.v').forEach(e=>e.setAttribute('transform',`translate(${{e.dataset.x}} ${{e.dataset.y}}) scale(${{k}})`))}}
function km(e){{const p=new DOMPoint(e.clientX,e.clientY).matrixTransform(c.getScreenCTM().inverse());return[p.x,p.y]}}
c.onwheel=e=>{{e.preventDefault();const[x,y]=km(e),f=Math.min(W/v[2],Math.max(20/v[2],e.deltaY<0?.8:1.25));v=[x-(x-v[0])*f,y-(y-v[1])*f,v[2]*f,v[3]*f];trace()}};
c.onpointerdown=e=>{{g=[e.clientX,e.clientY,v[0],v[1]];c.setPointerCapture(e.pointerId)}};c.onpointerup=()=>g=null;
c.onpointermove=e=>{{if(g){{const k=ech();v[0]=g[2]-(e.clientX-g[0])*k;v[1]=g[3]-(e.clientY-g[1])*k;trace();return}}
const m=e.target.closest('.m');b.style.display=m?'block':'none';if(m){{b.textContent=m.dataset.t;b.style.left=Math.min(e.clientX+12,innerWidth-360)+'px';b.style.top=e.clientY+12+'px'}}}};
c.onpointerleave=()=>b.style.display='none';onresize=trace;trace()
</script></html>""", encoding="utf-8")
    print(f"{trait} : {len(tous)} points, {dict(n)}, {len(gris)} en gris, {dict(o)}, {len(contre)} contraires au voisinage, {len(divergents)} divergents, {len(manque)} non localisés -> {sortie.relative_to(RACINE)}")
    return dict(trace=trace, n=n, total=len(tous), revoir=o["à revoir"] + o["ALF proposé"], points=tous)


def ensemble(noms, etude):
    """Page des grandes isoglosses : une superposition par faisceau, puis une vignette par trait."""
    larg, haut = xy(CADRE[2], CADRE[1])
    terre = f'<path d="{fond("pays")}" fill="#faf9f6" stroke="#aaa" stroke-width=".8"/>'
    def carte(dessin, titre):
        return f'<svg viewBox="0 0 {larg:.0f} {haut:.0f}" role="img" aria-label="{html.escape(titre)}"><use href="#terre"/>{dessin}</svg>'
    def lignes(t, c, k=1):
        return f'<g clip-path="url(#cote)" fill="none" stroke="{c}"><path d="{t["plein"]}" stroke-width="{2.6 * k}"/><path d="{t["tirets"]}" stroke-width="{1.9 * k}"/><path d="{t["points"]}" stroke-width="{1.1 * k}"/></g>'
    corps = ""
    for titre, traits in FAISCEAUX:
        R = {t: page(t, noms, etude) for t in traits}
        cle_ = "".join(f'<label><input type="checkbox" checked data-l="{t}"><i style="background:{c}"></i>{html.escape(x)}</label>' for (t, x), c in zip(traits.items(), LIGNES))
        dessus = "".join(f'<g class="l-{t}">{lignes(R[t]["trace"], c)}</g>' for t, c in zip(traits, LIGNES))
        vign = ""
        for t, x in traits.items():
            r = R[t]
            pts = "".join(f'<circle cx="{p["x"]:.0f}" cy="{p["y"]:.0f}" r="11" fill="{GRIS if "gris" in p else COULEUR[p["v"]]}"/>' for p in r["points"])
            vign += f'<a href="{t}.html"><b>{html.escape(x)}</b>{carte(pts + lignes(r["trace"], "#191919"), x)}<small>{t}, {r["total"]} points : 1 = {r["n"]["1"]}, 1/0 = {r["n"]["1/0"]}, 0 = {r["n"]["0"]}<br>dont {r["revoir"]} à revoir</small></a>'
        corps += f'<section><h2>{html.escape(titre)}</h2><div class="cle">{cle_}</div>{carte(dessus, titre)}<div class="v">{vign}</div></section>'
    sortie = RACINE / "data/produit/cartes/romania.html"
    sortie.write_text(f"""<!DOCTYPE html><html lang="fr"><meta charset="utf-8"><title>Grandes isoglosses de la Romania</title><style>
body{{margin:0 auto;padding:12px 16px;max-width:1300px;font:15px/1.45 system-ui,sans-serif;color:#191919;background:#fff}}h1{{font-size:22px;margin:0}}h2{{font-size:18px;margin:32px 0 4px}}
svg{{width:100%;background:#eaf0f4;border:1px solid #ccc;display:block}}path{{vector-effect:non-scaling-stroke}}.cle{{display:flex;flex-wrap:wrap;gap:4px 20px;margin:6px 0}}
i{{display:inline-block;width:18px;height:4px;margin:0 6px 4px 2px}}.v{{display:grid;grid-template-columns:repeat(auto-fit,minmax(270px,1fr));gap:14px;margin-top:14px}}.v a{{color:inherit;text-decoration:none}}.v small{{color:#555}}.v b{{display:block;font-size:14px}}
</style><svg style="position:absolute;width:0;height:0;border:0"><defs><g id="terre">{terre}</g><clipPath id="cote"><path d="{fond("pays", ROMANS)}"/></clipPath></defs></svg>
<h1>Grandes isoglosses de la Romania</h1>
<p>Trait épais : 0 et 1 à moins de {PLEIN} km. Tirets : jusqu'à {TIRETS} km. Tirets fins : jusqu'à {MAX} km, simple ordre de grandeur. Les tracés sont calculés entre les points codés, ils ne viennent d'aucun atlas. Hors de France, il n'y a souvent qu'un point de l'étude par région. Le roumain, l'istro-roman et le dalmate n'ont aucun point.</p>
<p>Points : <i style="background:{COULEUR["1"]}"></i>1, trait présent <i style="background:{COULEUR["1/0"]}"></i>1/0, les deux <i style="background:{COULEUR["0"]}"></i>0, absent. Cliquer sur une vignette pour ouvrir la carte détaillée.</p>{corps}
<p><small>Fonds : Natural Earth. Points : Boula de Mareüil et al. (2025), études de zone, ALF (CartoDialect), atlas sonore du LISN (CC BY-NC-SA 4.0). Lieux : GeoNames, CC BY 4.0.</small></p>
<script>document.querySelectorAll('input').forEach(i=>i.onchange=()=>document.querySelector('.l-'+i.dataset.l).style.display=i.checked?'':'none')</script></html>""", encoding="utf-8")
    print(f"-> {sortie.relative_to(RACINE)}")


def main():
    if len(sys.argv) < 2: raise SystemExit(__doc__)
    # deux colonnes de points opposés : la limite doit passer au milieu, à x = 100
    essai = isoglosse(np.array([(80., y) for y in range(0, 200, 10)] + [(120., y) for y in range(0, 200, 10)]), np.array([0.] * 20 + [1.] * 20))
    assert essai and all(abs(a[0] - 100) < 1 for a, _, d in essai if a[1] < 200)
    noms, _ = charger_geonames()
    etude = localiser_etude(noms)[0]
    for a in sys.argv[1:]:
        if a == "romania": ensemble(noms, etude)
        else: page(*a.split(":")[:1], noms, etude, a.partition(":")[2])


if __name__ == "__main__":
    main()

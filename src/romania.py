"""Page des grandes isoglosses, hors application : python src/romania.py
Écrit data/produit/cartes/romania.html et la carte détaillée des 16 traits de FAISCEAUX. Lots à l'aveugle masqués par carte.points."""
import csv, html, json
from collections import Counter
from multiprocessing import Pool

import numpy as np

from carte import CADRE, FAISCEAUX, FONDS, LIGNES, MAX, NUM, PLEIN, RAPPEL, ROMANS, TIRETS, VILLES, isoglosse, points, surface, xy
import fiches
from exporter_web import A_REVOIR, bibliographie, lonlat, source, terre
from maillage import RACINE, charger_geonames, cle, localiser_etude

COULEUR = {"0": "#257de0", "1/0": "#00b894", "1": "#f47230"}
GRIS = "#8a8a8a"
BIBLIO = bibliographie()
ORIGINES = {"confirmé": "● confirmé", "à revoir": "○ à revoir", "étude": "■ étude", "texte": "■ pilote", "ALF": "▲ ALF, trié ou validé par Sami", "ALF proposé": "△ ALF, proposé", "atlas": "◆ atlas sonore"}


def fond(nom, garde=None):
    f = FONDS / f"{nom}.geojson"
    d = []
    for o in json.loads(f.read_text(encoding="utf-8"))["features"]:
        if garde and o["properties"]["ADM0_A3"] not in garde: continue
        g = o["geometry"]
        for poly in g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]:
            lons, lats = zip(*(p[:2] for p in poly[0]))
            if max(lons) < CADRE[0] or min(lons) > CADRE[1] or max(lats) < CADRE[2] or min(lats) > CADRE[3]: continue
            d += ["M" + "L".join("%.1f %.1f" % xy(p[1], p[0]) for p in anneau) + "Z" for anneau in poly]
    return "".join(d)


def chemins(seg):
    """Tracés SVG de l'isoglosse selon l'écart entre les deux camps : plein, tirets, points."""
    trace = {"plein": "", "tirets": "", "points": ""}
    for a, b, d in seg:
        k = "plein" if d <= PLEIN else "tirets" if d <= TIRETS else "points"
        if k != "plein" and (a[0] // 15 + a[1] // 15) % 2: continue  # un carré de 15 km sur deux : effet de tirets
        trace[k] += "M%.1f %.1fL%.1f %.1f" % (*a, *b)
    return trace


def page(trait):
    pts, manque = points(trait, NOMS, ETUDE)
    if not pts: raise SystemExit(f"{trait} : aucun point localisé")
    gris, tous, pts = [p for p in pts if p["v"] not in NUM], pts, [p for p in pts if p["v"] in NUM]
    P, V = np.array([(p["x"], p["y"]) for p in pts]), np.array([NUM[p["v"]] for p in pts])
    seg = isoglosse(P, V, MASQUE)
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
        c = COULEUR.get(p["v"], GRIS)
        return forme.get(p["origine"], '<circle r="4"') + (f' fill="#fff" stroke="{c}" stroke-width="2"/>' if p["origine"] in ("à revoir", "ALF proposé") else f' fill="{c}" stroke="#fff" stroke-width=".7"/>')
    ordre = sorted(tous, key=lambda p: (not p["origine"].startswith("ALF"), p["origine"] in ("étude", "texte"), p["v"] == "1/0", p["v"] not in NUM))
    titre = next(T[trait] for _, T in FAISCEAUX if trait in T)
    def bulle(p):
        ref, formes, _ = fiches.fiche(p["origine"], p["detail"]); d = fiches.departement(*lonlat(p["x"], p["y"])[::-1]); v = fiches.ville(p["lieu"]); s = source(p)
        return "\n".join((f"{v}, {d}" if d and d != v else v, f"{titre} : {p['v']}", *(formes or ["Aucune forme notée"]), ", ".join(filter(None, (BIBLIO.get(s, {}).get("court", s), ref))) + (" (à revoir)" if p["origine"] in A_REVOIR else "")))
    marques = "".join(f'<g class="m" data-x="{p["x"]:.1f}" data-y="{p["y"]:.1f}" data-c="{COULEUR.get(p["v"], GRIS)}" data-t="{e(bulle(p))}">{marque(p)}</g>' for p in ordre)
    villes = "".join('<g class="v" data-x="%.1f" data-y="%.1f"><circle r="1.5"/><text x="4" y="3">%s</text></g>' % (*xy(*c), n) for n, c in VILLES.items())
    T = {r["id"]: r for r in csv.DictReader(open(RACINE / "data/produit/traits.csv", encoding="utf-8-sig"))}
    nom = T[trait]["innovation"] if trait in T else "trait ajouté, défini dans docs/"
    n, o = Counter(p["v"] for p in pts), Counter(p["origine"] for p in tous)
    cle_ = "".join(f'<span><svg width="12" height="12" viewBox="-6 -6 12 12"><circle r="5" fill="{c}"/></svg> {v} ({n[v]})</span>' for v, c in COULEUR.items())
    if gris: cle_ += f'<span><svg width="12" height="12" viewBox="-6 -6 12 12"><circle r="5" fill="{GRIS}"/></svg> non tranché, hors calcul ({len(gris)})</span>'
    origines = "".join(f"<span>{t} ({o[k]})</span>" for k, t in ORIGINES.items() if o[k])
    lignes = "".join(f'<tr><td>{e(p["lieu"])}<td>{p["v"]}<td>{p["origine"]}<td>{e(p["detail"])}' for p in sorted(tous, key=lambda p: cle(p["lieu"])))
    sortie = RACINE / "data/produit/cartes" / f"{trait}.html"
    sortie.parent.mkdir(parents=True, exist_ok=True)
    sortie.write_text(f"""<!DOCTYPE html><html lang="fr"><meta charset="utf-8"><title>{trait}</title><style>
body{{margin:0 auto;padding:12px 16px;max-width:1300px;font:15px/1.45 system-ui,sans-serif;color:#191919;background:#fff}}h1{{font-size:20px;margin:0}}
.cle{{display:flex;flex-wrap:wrap;gap:4px 18px;margin:8px 0;color:#444}}#c{{width:100%;height:78vh;background:#eaf0f4;touch-action:none;cursor:grab;border:1px solid #ccc}}
.v text{{font-size:10px;fill:#666}}.v circle{{fill:#666}}.v{{pointer-events:none}}path{{vector-effect:non-scaling-stroke}}
#b{{position:fixed;display:none;max-width:340px;white-space:pre-line;background:#fff;border:1px solid #888;padding:6px 8px;font-size:13px;pointer-events:none}}#b i{{display:inline-block;width:11px;height:11px;border-radius:50%;margin-right:6px}}
td,th{{text-align:left;padding:2px 10px 2px 0;vertical-align:top;border-top:1px solid #ddd}}</style>
<h1>{trait} : {e(nom)}</h1><p style="margin:4px 0">{RAPPEL.get(trait, "")}</p><div class="cle">{cle_}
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
const m=e.target.closest('.m');b.style.display=m?'block':'none';if(m){{const[l,...r]=m.dataset.t.split('\\n'),i=document.createElement('i'),h=document.createElement('b');i.style.background=m.dataset.c;h.append(i,l);b.replaceChildren(h,'\\n'+r.join('\\n'));b.style.left=Math.min(e.clientX+12,innerWidth-360)+'px';b.style.top=e.clientY+12+'px'}}}};
c.onpointerleave=()=>b.style.display='none';onresize=trace;trace()
</script></html>""", encoding="utf-8")
    print(f"{trait} : {len(tous)} points, {dict(n)}, {len(gris)} en gris, {dict(o)}, {len(contre)} contraires au voisinage, {len(divergents)} divergents, {len(manque)} non localisés -> {sortie.relative_to(RACINE)}")
    return trait, dict(trace=trace, n=n, total=len(tous), revoir=o["à revoir"] + o["ALF proposé"], points=tous)


def ensemble(R):
    """Page des grandes isoglosses : une superposition par faisceau, puis une vignette par trait."""
    larg, haut = xy(CADRE[2], CADRE[1])
    terre = f'<path d="{fond("pays")}" fill="#faf9f6" stroke="#aaa" stroke-width=".8"/>'
    def carte(dessin, titre):
        return f'<svg viewBox="0 0 {larg:.0f} {haut:.0f}" role="img" aria-label="{html.escape(titre)}"><use href="#terre"/>{dessin}</svg>'
    def lignes(t, c, k=1):
        return f'<g clip-path="url(#cote)" fill="none" stroke="{c}"><path d="{t["plein"]}" stroke-width="{2.6 * k}"/><path d="{t["tirets"]}" stroke-width="{1.9 * k}"/><path d="{t["points"]}" stroke-width="{1.1 * k}"/></g>'
    corps = ""
    for titre, traits in FAISCEAUX:
        cle_ = "".join(f'<label><input type="checkbox" checked data-l="{t}"><i style="background:{c}"></i>{html.escape(x)}</label>' for (t, x), c in zip(traits.items(), LIGNES))
        dessus = "".join(f'<g class="l-{t}">{lignes(R[t]["trace"], c)}</g>' for t, c in zip(traits, LIGNES))
        vign = ""
        for t, x in traits.items():
            r = R[t]
            pts = "".join(f'<circle cx="{p["x"]:.0f}" cy="{p["y"]:.0f}" r="11" fill="{COULEUR.get(p["v"], GRIS)}"/>' for p in r["points"])
            vign += f'<a href="{t}.html"><b>{html.escape(x)}</b>{carte(pts + lignes(r["trace"], "#191919"), x)}<small>{t}, {r["total"]} points : 1 = {r["n"]["1"]}, 1/0 = {r["n"]["1/0"]}, 0 = {r["n"]["0"]}<br>dont {r["revoir"]} à revoir</small></a>'
        corps += f'<section><h2>{html.escape(titre)}</h2><div class="cle">{cle_}</div>{carte(dessus, titre)}<div class="v">{vign}</div></section>'
    sortie = RACINE / "data/produit/cartes/romania.html"
    sortie.write_text(f"""<!DOCTYPE html><html lang="fr"><meta charset="utf-8"><title>Grandes isoglosses de la Romania</title><style>
body{{margin:0 auto;padding:12px 16px;max-width:1300px;font:15px/1.45 system-ui,sans-serif;color:#191919;background:#fff}}h1{{font-size:22px;margin:0}}h2{{font-size:18px;margin:32px 0 4px}}
svg{{width:100%;background:#eaf0f4;border:1px solid #ccc;display:block}}path{{vector-effect:non-scaling-stroke}}.cle{{display:flex;flex-wrap:wrap;gap:4px 20px;margin:6px 0}}
i{{display:inline-block;width:18px;height:4px;margin:0 6px 4px 2px}}.v{{display:grid;grid-template-columns:repeat(auto-fit,minmax(270px,1fr));gap:14px;margin-top:14px}}.v a{{color:inherit;text-decoration:none}}.v small{{color:#555}}.v b{{display:block;font-size:14px}}
</style><svg style="position:absolute;width:0;height:0;border:0"><defs><g id="terre">{terre}</g><clipPath id="cote"><path d="{fond("pays", ROMANS)}"/></clipPath></defs></svg>
<h1>Grandes isoglosses de la Romania</h1>
<p>Trait épais : 0 et 1 à moins de {PLEIN} km. Tirets : jusqu'à {TIRETS} km. Tirets fins : jusqu'à {MAX} km, simple ordre de grandeur. Les tracés sont calculés entre les points codés, ils ne viennent d'aucun atlas. La densité des points varie beaucoup selon le trait et la région, et la plupart restent à revoir par Sami. Le roumain, l'istro-roman et le dalmate n'ont aucun point.</p>
<p>Points : <i style="background:{COULEUR["1"]}"></i>1, trait présent <i style="background:{COULEUR["1/0"]}"></i>1/0, les deux <i style="background:{COULEUR["0"]}"></i>0, absent. Cliquer sur une vignette pour ouvrir la carte détaillée.</p>{corps}
<p><small>Fonds : Natural Earth. Points : Boula de Mareüil et al. (2025), études de zone, ALF (CartoDialect), atlas sonore du LISN (CC BY-NC-SA 4.0). Lieux : GeoNames, CC BY 4.0.</small></p>
<script>document.querySelectorAll('input').forEach(i=>i.onchange=()=>document.querySelector('.l-'+i.dataset.l).style.display=i.checked?'':'none')</script></html>""", encoding="utf-8")
    print(f"-> {sortie.relative_to(RACINE)}")


def preparer():
    global NOMS, ETUDE, MASQUE
    NOMS, _ = charger_geonames()
    ETUDE, MASQUE = localiser_etude(NOMS)[0], terre()


if __name__ == "__main__":
    with Pool(6, preparer) as pool: ensemble(dict(pool.imap_unordered(page, [t for _, T in FAISCEAUX for t in T])))

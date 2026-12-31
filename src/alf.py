"""Découpe une carte de l'ALF en une vignette par point et prépare une page de tri locale.

Usage, depuis la racine du projet :  python src/alf.py 0233
Demande Pillow et numpy. La carte est téléchargée une seule fois (CartoDialect, Grenoble).

Lit    data/brut/alf/points.json, cartes.json, gabarit.csv (position des numéros sur la carte 0233)
       data/brut/alf/propositions/<carte>.csv, s'il existe : valeurs proposées par forme
Écrit  data/brut/alf/images/<carte>.png   carte en gris, gardée en cache
       data/produit/alf/<carte>.html      page de tri, à ouvrir dans un navigateur
"""
import base64, csv, io, json, sys, time, urllib.request
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

RACINE = Path(__file__).resolve().parent.parent
BRUT, PROD = RACINE / "data/brut/alf", RACINE / "data/produit/alf"
URL = "https://lig-tdcge.imag.fr/steamer/eclats/cartesALF/DZC/cartealf"
LARGEUR = 6192              # échelle de travail : celle de la carte 0233, 300 dpi
VW, VH = 190, 84            # taille d'une vignette
COURTS = {"0250": 24, "0746": 17}       # largeur minimale d'un mot, 40 par défaut : « chat » et « lait » n'ont que deux ou trois lettres
ECARTS = {"0929": 36}                    # espace maximal entre deux lettres, 16 par défaut : « toute la nuit » a trois mots

def charger_carte(carte):
    f = BRUT / "images" / f"{carte}.png"
    if not f.exists():
        def lire(u):
            for essai in range(3):
                try: return urllib.request.urlopen(u, timeout=20).read()
                except OSError:
                    if essai == 2: raise
                    time.sleep(1)
        base = URL + carte.lower()
        xml = lire(base + ".xml").decode("utf-8-sig")
        L, H = (int(xml.split(k + '="')[1].split('"')[0]) for k in ("Width", "Height"))
        niveau, im = int(np.ceil(np.log2(max(L, H)))), Image.new("L", (L, H), 255)
        cases = [(x, y) for x in range((L + 255) // 256) for y in range((H + 255) // 256)]
        print(f"téléchargement de {len(cases)} tuiles")
        with ThreadPoolExecutor(4) as ex:   # peu de requêtes à la fois : petit serveur de recherche
            for (x, y), o in zip(cases, ex.map(lambda c: lire(f"{base}_files/{niveau}/{c[0]}_{c[1]}.jpg"), cases)):
                im.paste(Image.open(io.BytesIO(o)).convert("L"), (max(0, x * 256 - 1), max(0, y * 256 - 1)))
        f.parent.mkdir(exist_ok=True); im.save(f)
    im = Image.open(f)
    return im if im.width == LARGEUR else im.resize((LARGEUR, round(im.height * LARGEUR / im.width)), Image.LANCZOS)

def composantes(b):
    """Taches 8-connexes de l'image binaire : tableau x0, y0, x1, y1, aire."""
    H, W = b.shape; p = np.zeros((H, W + 2), np.int8); p[:, 1:-1] = b
    d = np.diff(p, axis=1); r, s = np.nonzero(d == 1); e = np.nonzero(d == -1)[1]
    par = list(range(len(r)))
    def racine(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    deb, S, E = np.searchsorted(r, np.arange(H + 1)), s.tolist(), e.tolist()
    for y in range(1, H):
        i, j, fi, fj = deb[y - 1], deb[y], deb[y], deb[y + 1]
        while i < fi and j < fj:
            if S[i] <= E[j] and S[j] <= E[i]:
                a, c = racine(i), racine(j)
                if a != c: par[max(a, c)] = min(a, c)
            if E[i] < E[j]: i += 1
            else: j += 1
    u, k = np.unique([racine(i) for i in range(len(r))], return_inverse=True); n = len(u)
    x0, y0, x1, y1, a = np.full(n, 10**9), np.full(n, 10**9), *np.zeros((3, n), int)
    np.minimum.at(x0, k, s); np.maximum.at(x1, k, e); np.minimum.at(y0, k, r); np.maximum.at(y1, k, r + 1)
    np.add.at(a, k, e - s)
    return np.stack([x0, y0, x1, y1, a], 1)

def chaines(boites, ecart, dy):
    """Regroupe des boîtes voisines sur une même ligne."""
    B = sorted(map(tuple, boites)); libres, out = set(range(len(B))), []
    for i in range(len(B)):
        if i not in libres: continue
        libres.discard(i); g = [B[i]]
        for j in range(i + 1, len(B)):
            if B[j][0] > max(q[2] for q in g) + ecart: break
            if j in libres and abs((B[j][1] + B[j][3]) - (g[-1][1] + g[-1][3])) / 2 <= dy:
                libres.discard(j); g.append(B[j])
        out.append(g)
    return out

def cadre(g): g = np.array(g); return g[:, 0].min(), g[:, 1].min(), g[:, 2].max(), g[:, 3].max()
def centre(b): return np.array([(b[0] + b[2]) / 2, (b[1] + b[3]) / 2])

def numeros(c):
    """Candidats numéros de point : gras, droits, alignés."""
    w, h = c[:, 2] - c[:, 0], c[:, 3] - c[:, 1]; plein = c[:, 4] / (w * h)
    est = (h >= 20) & (h <= 29) & (w >= 9) & (w <= 48) & (plein > .38)
    return [g for g in chaines(c[est], 6, 4) if cadre(g)[2] - cadre(g)[0] <= 62 and len(g) <= 3]

def mots(c, boites, large=40, ecart=16):
    """Formes en italique : ce qui a la taille d'une lettre, hors numéros, cadres de départements et frontières."""
    w, h = c[:, 2] - c[:, 0], c[:, 3] - c[:, 1]
    cadres = c[(w > 70) & (h >= 28) & (h <= 60) & (c[:, 4] < .4 * w * h)]
    B = np.concatenate([np.array(boites), cadres[:, :4]])
    def libre(q):
        x, y = centre(q)
        return not ((B[:, 0] - 2 < x) & (x < B[:, 2] + 2) & (B[:, 1] - 2 < y) & (y < B[:, 3] + 2)).any()
    def aligne(g):      # des lettres partagent une ligne de base, pas les tirets d'une frontière
        bas = np.array([q[3] for q in g]); x0, _, x1, _ = cadre(g)
        return x1 - x0 >= large and len(g) >= 2 and max(np.sum(np.abs(bas - v) <= 4) for v in bas) >= max(2, .6 * len(g))
    G = chaines([tuple(q) for q in c if 13 <= q[3] - q[1] <= 48 and 5 <= q[2] - q[0] <= 90 and libre(q)], ecart, 15)
    return [cadre(g) for g in G if aligne(g)]

def ajuster(P, Q, deg):
    """Polynôme de degré deg qui envoie P sur Q."""
    def base(X):
        x, y = (np.asarray(X, float) / 5000).T
        return np.stack([x**i * y**j for i in range(deg + 1) for j in range(deg + 1 - i)], 1)
    k = np.linalg.lstsq(base(P), np.asarray(Q, float), rcond=None)[0]
    return lambda X: base(X) @ k

def modele_chiffre(b, q):
    return np.asarray(Image.fromarray(b[q[1]:q[3], q[0]:q[2]].astype(np.uint8) * 255).resize((14, 24), Image.BILINEAR), float).ravel()

def reperer(b, nums, attendu):
    """Associe chaque point à son numéro imprimé : position d'abord, puis relecture des chiffres."""
    ids, X = list(attendu), np.array(list(attendu.values())); N = np.array([centre(cadre(g)) for g in nums])
    f = lambda Z: Z
    for tour in range(8):                       # recalage de la carte sur le gabarit
        D = np.linalg.norm(f(X)[:, None] - N[None], axis=2); i, j = D.argmin(1), D.argmin(0)
        ok = [(a, i[a]) for a in range(len(ids)) if j[i[a]] == a and D[a, i[a]] < (120 if tour < 3 else 70)]
        f = ajuster(X[[a for a, _ in ok]], N[[z for _, z in ok]], 1 if tour < 3 else 2)
    ex = defaultdict(list)                      # modèles de chiffres appris sur la carte elle-même
    for a, z in ok:
        if len(nums[z]) == len(ids[a]):
            for ch, q in zip(ids[a], sorted(nums[z])): ex[ch].append(modele_chiffre(b, q))
    M = {ch: np.median(v, 0) for ch, v in ex.items()}
    def cout(num, g):
        """Écart moyen entre les chiffres imprimés et le numéro attendu, découpe forcée si les chiffres se touchent."""
        g = sorted(g)
        if len(g) != len(num):
            x0, y0, x1, y1 = cadre(g); poids = [.75 if ch == "1" else 1 for ch in num]; k = np.cumsum([0] + poids) / sum(poids)
            g = [(round(x0 + (x1 - x0) * k[t]), y0, round(x0 + (x1 - x0) * k[t + 1]), y1) for t in range(len(num))]
        return np.mean([np.abs(modele_chiffre(b, q) - M[ch]).mean() for ch, q in zip(num, g)])
    chiffres = "".join(sorted(M)); modeles = np.stack([M[ch] for ch in chiffres])
    def lire(g):        # lecture chiffre à chiffre, sans rien savoir de la position
        e = np.abs(np.stack([modele_chiffre(b, q) for q in sorted(g)])[:, None] - modeles).mean(2)
        return "".join(chiffres[k] for k in e.argmin(1)), e.min(1).max()
    lus = [lire(g) for g in nums]
    bon = np.percentile([lus[z][1] for a, z in ok if lus[z][0] == ids[a]], 97)
    # recalage local : numéros lus sans ambiguïté, dont le décalage s'accorde avec celui des voisins
    P, rang = f(X), {p: a for a, p in enumerate(ids)}
    for rayon in (400, 200, 120):
        A = [(rang[t], z) for z, (t, e) in enumerate(lus) if t in rang and e < bon and np.linalg.norm(N[z] - P[rang[t]]) < rayon]
        qui, dec = np.array([a for a, _ in A]), np.array([N[z] - P[a] for a, z in A])
        proches = np.argsort(np.linalg.norm(X[:, None] - X[qui][None], axis=2), axis=1)[:, :9]
        P = P + np.median(dec[proches], axis=1)
    paires = []
    D = np.linalg.norm(P[:, None] - N[None], axis=2)
    for a in range(len(ids)):
        for z in np.nonzero(D[a] < 110)[0]:
            # un numéro bien lu ne peut servir qu'à son propre point
            if lus[z][0] in rang and lus[z][1] < bon and lus[z][0] != ids[a]: continue
            paires.append((cout(ids[a], nums[z]) + D[a, z] * .12, a, z))
    pos, vus, sur = {}, set(), set()
    for k, a, z in sorted(paires):
        if ids[a] in pos or z in vus: continue
        pos[ids[a]] = z; vus.add(z)
        # chiffres collés entre eux : on accepte si la découpe forcée ressemble et que la position tombe juste
        colle = len(nums[z]) != len(ids[a]) and k - D[a, z] * .12 < bon and D[a, z] < 35
        if lus[z][0] == ids[a] or colle: sur.add(ids[a])
    autres = [nums[z] for z, (t, e) in enumerate(lus) if t in rang and e < bon and z not in vus and np.linalg.norm(N[z] - P[rang[t]]) < 110]
    return pos, sur, P, autres

def apparier(formes, pos):
    """Donne à chaque numéro la forme la plus proche, puis les formes restantes voisines."""
    W = formes; C = np.array([centre(w) for w in W]); couples = []
    for p, n in pos.items():
        cn = centre(n)
        for k in np.nonzero(np.abs(C - cn).max(1) < 170)[0]:
            w = W[k]
            dx = max(w[0] - n[2], n[0] - w[2], 0); dy = max(w[1] - n[3], n[1] - w[3], 0)
            couples.append((np.hypot(dx, dy) + .15 * abs(C[k][0] - cn[0]), p, k))
    out, vus = {}, set()
    for d, p, k in sorted(couples):
        if p not in out and k not in vus and d < 75: out[p] = [k]; vus.add(k)
    for d, p, k in sorted(couples):
        if k not in vus and d < 42: out.setdefault(p, []).append(k); vus.add(k)
    return {p: [W[k] for k in v] for p, v in out.items()}

def zone(g, w, partie):
    """Imagette normalisée du début, de la fin ou du mot entier, pour comparer les formes."""
    y = round((w[1] + w[3]) / 2)
    if partie == "mot": im = g.crop((w[0] - 4, y - 32, w[2] + 4, y + 32)).resize((66, 32), Image.BILINEAR)
    else:
        x = w[0] - 4 if partie == "debut" else w[2] - 34
        im = g.crop((x, y - 32, x + 38, y + 32)).resize((22, 32), Image.BILINEAR)
    return 255 - np.asarray(im.filter(ImageFilter.GaussianBlur(.7)), float)

def grouper(V, seuil):
    """Classification ascendante, lien moyen, sur la corrélation maximale à petit décalage près."""
    def norme(A): A = A.reshape(len(A), -1); A = A - A.mean(1, keepdims=True); return A / (np.linalg.norm(A, axis=1, keepdims=True) + 1e-9)
    A, S = norme(V), None
    for dy in range(-3, 4):
        for dx in (-2, -1, 0, 1, 2):
            s = A @ norme(np.roll(V, (dy, dx), (1, 2))).T; S = s if S is None else np.maximum(S, s)
    S = (S + S.T) / 2; np.fill_diagonal(S, -9); G = {i: [i] for i in range(len(V))}
    while len(G) > 1:
        i, j = np.unravel_index(S.argmax(), S.shape)
        if S[i, j] < seuil: break
        a, c = len(G[i]), len(G[j]); m = (a * S[i] + c * S[j]) / (a + c)
        S[i], S[:, i] = m, m; S[j], S[:, j], S[i, i] = -9, -9, -9; G[i] += G.pop(j)
    return sorted(G.values(), key=len, reverse=True)

def analyser(carte):
    im = charger_carte(carte)
    fond = im.resize((im.width // 8, im.height // 8)).filter(ImageFilter.MedianFilter(9)).resize(im.size)
    b = np.asarray(fond, np.int16) - np.asarray(im, np.int16) > 55
    c = composantes(b); nums = numeros(c)
    with open(BRUT / "gabarit.csv", encoding="utf-8") as f: att = {r["point"]: (float(r["x"]), float(r["y"])) for r in csv.DictReader(f)}
    pos, sur, P, autres = reperer(b, nums, att)
    # numéro illisible (collé à une frontière) : on garde sa position attendue
    boites = {p: cadre(nums[pos[p]]) if p in pos else (x - 27, y - 13, x + 27, y + 13) for p, (x, y) in zip(att, P)}
    return im, set(att) - sur, apparier(mots(c, list(boites.values()) + [cadre(g) for g in autres], COURTS.get(carte, 40), ECARTS.get(carte, 16)), boites)

def vignette(im, w):
    x, y = centre(w); L = max(VW, w[2] - w[0] + 40)
    s = io.BytesIO(); im.crop((round(x - L / 2), round(y - VH / 2), round(x + L / 2), round(y + VH / 2))).save(s, "PNG", optimize=True)
    return base64.b64encode(s.getvalue()).decode()

def main(carte):
    titre = {c["mapId"]: c["mapTitle"] for c in json.loads((BRUT / "cartes.json").read_text(encoding="utf-8"))}[carte]
    pts = {str(p["spIdentifier"]): p for p in json.loads((BRUT / "points.json").read_text(encoding="utf-8"))}
    im, doute, formes = analyser(carte)
    F = [(p, k, w) for p, v in formes.items() for k, w in enumerate(v)]
    groupes = {}
    for partie, seuil in (("debut", .80), ("fin", .80), ("mot", .72)):
        G = grouper(np.stack([zone(im, w, partie) for _, _, w in F]), seuil); groupes[partie] = [0] * len(F)
        for n, g in enumerate(G):
            for i in g: groupes[partie][i] = n
        print(f"  groupes ({partie}) : {len(G)}, dont {sum(len(g) == 1 for g in G)} isolés")
    donnees = [dict(p=p, k=k, nom=pts[p]["placeName"], lat=pts[p]["latitude"], lon=pts[p]["longitude"], date=pts[p]["dateEnquete"],
                    doute=int(p in doute), img=vignette(im, w), **{z: groupes[z][i] for z in groupes}) for i, (p, k, w) in enumerate(F)]
    f = BRUT / "propositions" / f"{carte}.csv"     # valeurs proposées, à valider dans la page
    if f.exists():
        with open(f, encoding="utf-8") as h: prop = {(r["point"], int(r["rang"])): r for r in csv.DictReader(h)}
        for d in donnees:
            r = prop.get((d["p"], d["k"]))
            d.update(prop=r["valeur"], verif=int(r["a_verifier"]), ecart=float(r["ecart"])) if r else d.update(prop="?", verif=1, ecart=0)
    manque = sorted((p for p in pts if p not in formes), key=lambda p: p.zfill(4))
    page = (Path(__file__).with_name("alf_tri.html")).read_text(encoding="utf-8")
    page = page.replace("/*DONNEES*/null", json.dumps(dict(carte=carte, titre=titre, formes=donnees, manque=[f"{p} {pts[p]['placeName']}" for p in manque]), ensure_ascii=False).replace("</", "<\\/"))
    PROD.mkdir(parents=True, exist_ok=True); (PROD / f"{carte}.html").write_text(page, encoding="utf-8")
    print(f"carte {carte} {titre} : {len(formes)}/{len(pts)} points avec une forme, {len(F)} formes, "
          f"{sum(d['doute'] for d in donnees)} numéros douteux, {len(manque)} sans forme")

if __name__ == "__main__":
    if len(sys.argv) < 2: raise SystemExit(__doc__)
    main(sys.argv[1])

"""Code les traits d'après le Corpus oral dialectal (COD, Universitat de Barcelona) : conversations transcrites en phonétique
et en orthographe, 35 localités du domaine catalan, Baléares comprises. Licence CC BY-NC-ND : textes hors git, à citer.

Usage, depuis la racine :  python src/cod.py             compte, compare à l'étude et à Griera, n'écrit rien
                           python src/cod.py --mots      montre les formes rangées dans chaque classe
                           python src/cod.py --ecrire    remplace ses propres lignes encore « à revoir » dans etudes_zone.csv
                           python src/cod.py --telecharger   reprend les PDF de diposit.ub.edu (demande pdftotext)

Les deux transcriptions sont alignées mot à mot, puis chaque mot écrit donne une forme API.
Un mot compte une fois par localité, par sa forme majoritaire (trois quarts au moins). Valeurs : mêmes règles que src/tppsr.py.
"""
import csv, json, re, subprocess, sys, unicodedata, urllib.request
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache

from maillage import RACINE, charger_geonames, choisir, cle, dans_emprise, km, localiser_etude, xyz
from tppsr import STATUT, ZONE, valeur

TEXTES = RACINE / "data/brut/cod"
API = "https://diposit.ub.edu/server/api"
# nom du fichier : nom du lieu, quand ils diffèrent ; les numéros distinguent plusieurs locuteurs d'une même localité
LIEUX = {"Palma_Mallorca_": "Palma", "L_Alcora": "L'Alcora", "L_Alguer": "Alghero", "La_Seu_d_Urgell": "La Seu d'Urgell", "El_Pont_de_Suert": "Pont de Suert",
         "Móra_d_Ebre": "Móra d'Ebre", "Ceret": "Céret", "La_Vila_Joiosa": "La Vila Joiosa", "Tamarit_de_Llitera": "Tamarit de Llitera"}
# police du PDF : caractère extrait, signe API ; vérifié en comparant aux mots écrits
M={'ђ':'ə','ש':'ɾ','ᾩ':'ð','ѐ':'ɔ','ϯ':'ɛ','ѭ':'ʎ','Ћ':'ʒ','Ѐ':'ʃ','֙':'ɣ','֊':'ŋ','ਫ':'β','ց':'ɡ','ْ':'ɲ','։':'ː','⍧':'ː',
 '\uf0ab':'ə','\uf052':'ɾ','\uf044':'ð','\uf042':'β','\uf045':'ɛ','\uf053':'ʃ','\uf05a':'ʒ','\uf04e':'ŋ','\uf0b4':'ʎ','\uf0c4':'ɣ','\uf08d':'ɔ','\uf0f9':'ː','᭥':'ɣ','\uf035':'','ܕ':'j','\uf083':'','\uf03d':'','ׯ':'θ','\uf067':'ɡ','ٍ':'ɣ','ঀ':'x','\uf0f8':'ɲ','\uf04d':'ɱ','\uf08e':'','\uf0ef':'ɣ','\uf0c6':'ɣ','\uf054':'θ','\uf058':'x'}
TON = "[⎆⎅\uf0c8\uf0c7]"
DROP=set('⎆⎅⎂⍶\u202b\u202c\uf0c8\uf0c7')
def corps(f):
    t=open(f,encoding='utf-8').read(); i=t.rfind('deed.ca'); return t[i+7 if i>0 else 0:]
def tours(t):
    R=[]
    for s in re.split(r'(?m)^\s*\d+(?:\s*\.\s*|\s+)',t):
        s=re.split(r'(?<![A-Za-z])[EA]\s*:',s)[0]; R.append(re.sub(r'\bACT\s*:?|[A-Z]{2,4}\s*:','',s))
    return ' '.join(R)
def fon(f):
    # une ligne sans aucun accent tonique est de l'orthographe : question de l'enquêteur qui se poursuit
    t=tours('\n'.join(l for l in corps(f).split('\n') if re.search(TON,l) or not re.search(r'\w{2}',l))); t=''.join('' if c in DROP else M.get(c,'' if c>='\ue000' and c<='\uf8ff' else c) for c in t); return [w for w in re.sub(r'\(.*?\)',' ',t).split() if re.search(r'\w',w) and not re.search(r'[A-Zçàèéíòóúïü.,…?!’]',w)]
def ortho(f): return re.findall(r"[a-zàèéíòóúïüç·ł]+(?:[’'-])?",tours(corps(f)).lower().replace('l.l','l·l'))
def sk(w):
    w=unicodedata.normalize('NFD',w.lower()); w=''.join(c for c in w if not unicodedata.combining(c))
    for a,b in (('ny','n'),('ll','l'),('qu','k'),('ig','x'),('tx','x'),('ix','x')): w=w.replace(a,b)
    w=w.translate(str.maketrans({'ə':'a','ɾ':'r','ð':'d','ɔ':'o','ɛ':'e','ʎ':'l','ʒ':'j','ʃ':'x','ɣ':'g','ŋ':'n','β':'b','ɡ':'g','ɲ':'n','ː':None,'c':'k','ç':'s','z':'s','v':'b','h':None,'y':'i','·':None,'’':None,"'":None,'-':None}))
    return re.sub(r'(.)\1',r'\1',w)
def sim(a,b):
    p=[0]*(len(b)+1)
    for x in a:
        q=[0]
        for j,y in enumerate(b): q.append(max(p[j]+(1 if x not in 'aeiou' else .6) if x==y else 0,p[j+1],q[-1]))
        p=q
    W=lambda s:sum(1 if c not in 'aeiou' else .6 for c in s)
    return 2*p[-1]/(W(a)+W(b)+1e-9)
def c1(w):
    m=re.search('[^aeiou]',w); return m[0] if m else w[:1]
def aligne(F,O,B=60):
    # DP bande ; un mot phonétique peut couvrir 1 à 3 mots écrits
    sm=lru_cache(None)(sim)
    n,m=len(F),len(O); fs=[sk(x) for x in F]; ecr=[sk(x) for x in O]; INF=-1e9
    D={(0,0):(0,None)}; 
    for i in range(n+1):
        c=int(i*m/max(n,1))
        for j in range(max(0,c-B),min(m,c+B)+1):
            if (i,j) not in D and i+j: D[i,j]=(INF,None)
            v=D[i,j][0]
            if v<-1e8: continue
            def up(k,s,b):
                if k not in D or D[k][0]<s: D[k]=(s,b)
            if i<n: up((i+1,j),v-.25,(i,j,0))
            if j<m: up((i,j+1),v-.25,(i,j,0))
            if i<n:
                for k in (1,2,3):
                    if j+k<=m:
                        y=''.join(ecr[j:j+k])
                        if c1(y)!=c1(fs[i]) or not .5<(len(y)+1)/(len(fs[i])+1)<2: continue
                        z=sm(fs[i],y)
                        if z>.45: up((i+1,j+k),v+(z-.2)*(1+.35*(k-1)),(i,j,k))
    e=(n,m) if (n,m) in D else max(D); P=[]
    while D[e][1]:
        i,j,k=D[e][1]
        if k: P.append((' '.join(O[j:j+k]),F[i]))
        e=(i,j)
    return P[::-1]


K = "[kcɡɣ]"
CA, ATONE = "casa|cases|cap|cada|camp|camps|cara", "una|cosa|casa|festa|altra|molta|tota|aquella|aquesta|terra|persona|hora|vida|bona|dona|plaça"
# trait : (mots écrits, forme qui vaut 1, forme qui vaut 0)
REGLES = {
    "f003": (CA, "^t?ʃ|^ts", f"^{K}"),
    "c10": (CA, "^[cɟ]", "^[kɡɣ]"),
    "f007": ("està|estan|estar|estava|estat|estic|estiu|escola|escoles|espai", "^[əea]s", JAMAIS := "(?!)"),
    "f008": ("està|festa|festes|aquesta|costa|fusta|gust|hasta", JAMAIS, "[szʃ]t"),
    "f012": ("temps|set|nou|foc|lloc|bona|terra|mort|porta|home|cel|deu", "j[eɛ]|w[eɛ]", "^[^jw]*[eɛəɔo]"),
    "f014": ("vella|velles|vell|aquella|aquelles|aquell|ella|ell|ells|allà|allò|cavall|castell|cabell", "[ʎj]", "l"),
    "f015": ("lloc|llocs|llengua|lluna|llit|lluny|llarg|llavors|lluna|llet", "^[ʎj]", "^l"),
    "f019": ("escola|escoles|família|mala|volia|volien|català|catalana", "[ɾr][iaəɔo]", "l"),
    "f033": ("una|lluna|unes|alguna|ningú|madur", "y", "u"),
    "f034": ("plaça|clar|ple|plena|flor|blanc|plou|clau|plaça", "^[pkcfbβɡɣ][ɾr]", "^[pkcfbβɡɣ][lʎ]"),
    "f035": ("plaça|pllaça|clar|cllar|ple|plle|flor|fllor|blanc|bllanc|plou|pllou|clau|cllau", "^[pkcfbβɡɣ][ʎj]", "^[pkcfbβɡɣ]l"),
    "f042": ("anar|nar|comprar|parlar|passar|treballar|estar|començar|menjar|portar|trobar|donar|pagar|pujar|deixar", "[aeɛiə]$", "[ɾr]$"),
    "f046": ("comprar|començar|portar|poder|jovent|corrent|portava|trobar|posar|donar|comprava|començava|tomar|contents|formatge|voler|moment", "^[^aeɛiouəɔ]*u", "^[^aeɛiouəɔ]*[oɔ]"),
    "f051": ("vida|vegada|vegades|poder|podien|saber|amiga|amics|cada|anada|passada|seguit", "[ðɣβvdɡb]", JAMAIS),
    "f053": ("va|vaig|van|vull|vui|vol|veure|venir|vénen|vi|vida|vist|vint|vegada|vegades|volia|viu", "^[bβ]", "^v"),
    "f057": ("una|dona|bona|setmana|persona|lluna|semana", JAMAIS, "n"),
    "f060": ("fet|nit|vuit|dit|llet|fets", "tʃ", "[td]$|[td]s$"),
    "f088": ("tot|molt|set|vuit|nit|fet|dit|mort|temps", "[^aeɛiouəɔ]$", "[aeɛiouəɔ]$"),
    "f096": ("coses|cases|dies|festes|vegades|persones|dones|altres|moltes|totes|dos|tots", JAMAIS, "[szʃʒ]$"),
    "c01a": (ATONE, "ə$", "[aɛeɔo]$"),
    # relus le 31/12/2026
    "f010": (F := "fet|feta|fets|festa|festes|foc|família|fill|fills|filla|feina|fer|formatge|farina|fred", "^h", "^f"),
    "f011": (F, JAMAIS, "^[fh]"),
    "f031": ("quan|quatre|quaranta|quasi|qualsevol|quant|quants|quantes", "^k(?!w)", "^kw"),
    "f047": ("tota|totes|tot|tots", "^tu", "^t[oɔ]"),
    "f056": ("camp|camps|quan|tant|temps|gran|cent|vint|pont|contents|moment", "[ãẽĩõũ\u0303]", "[aɛeɔoiuə][nmŋɱ]"),
    "f058": ("pa|bé|vi|nin|demà|matí|algun|germà|jardí|camí", "[aɛeɔoiuə]$", "[nŋ]$"),
    "f115": ("contents|quaranta|cinquanta|setanta|cantar|muntanya|plantar|pintar|entrar|contar|festa", "n[dð]", "nt"),
    "f116": ("quan|venda|vendre|mandar|banda|tenda|dependre|grandet|merienda", JAMAIS, "n[dð]"),
}
NOTE = {"f046": "O prétonique, mots à I tonique écartés (harmonie régulière)", "f007": "un [s] initial seul n'est pas compté 0, la voyelle s'élide après voyelle", "f042": "le -r peut reparaître devant enclitique", "f051": "consonnes intervocaliques", "c01a": "timbre autre que [ə] compté 0", "c10": "/k/ initial devant A"}
# Formentera : le fichier « orthographique » en ligne est aussi la phonétique, donc rien à aligner ; formes relevées à la lecture
FORMENTERA = {t: ("1", m, []) for t, m in {
    "f017": ["sə pəstəɾaðə", "sə ʎet", "səs kaβɾəz"], "f007": ["əsta", "əspəsialz"], "f014": ["əkɛʎəs (aquelles)", "kəstəʎa"], "f015": ["ʎet", "ʎimo (llimó)"],
    "f042": ["mənʒa", "kubɾa", "puza"], "f046": ["kumənsam", "mument", "kubɾa"], "f051": ["pəstəɾaðə", "kaðə"], "f088": ["tot", "tems", "fet"], "c01a": ["unə", "bɔnə", "kaβɾə"]}.items()} | {
    t: ("0", [], m) for t, m in {
    "f003": ["kap", "kaβɾə", "kaðə"], "c10": ["kap", "kaβɾə", "kaðə"], "f008": ["əsta", "kɔstə"], "f012": ["bɔnə", "tɛrə", "tems"], "f033": ["unə", "sukɾə"], "f034": ["blaŋ", "plɔw", "blat"],
    "f035": ["blaŋ", "plɔw", "blat"], "f053": ["ve", "vaɾjus", "vəɾðuɾə"], "f057": ["unə", "bɔnə"], "f060": ["ʎet", "fet"], "f096": ["kaβɾəz", "fuəz"]}.items()}
ARTICLE = r"\b(?:sa|ses|es|la|les|el|els|lo|los)\b"


def telecharger():
    g = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read()
    TEXTES.mkdir(parents=True, exist_ok=True)
    for o in json.loads(g(f"{API}/discover/search/objects?query=%22Corpus%20oral%20dialectal%22&size=100"))["_embedded"]["searchResult"]["_embedded"]["objects"]:
        o = o["_embedded"]["indexableObject"]
        if not (m := re.search(r"COD\)\. ([^\d].*)", o["name"], re.I)): continue
        for b in json.loads(g(f"{API}/core/items/{o['uuid']}/bundles?embed=bitstreams"))["_embedded"]["bundles"]:
            for s in b["_embedded"]["bitstreams"]["_embedded"]["bitstreams"] if b["name"] == "ORIGINAL" else ():
                if not s["name"].lower().endswith(".pdf"): continue
                p = TEXTES / (re.sub(r"\W+", "_", m[1]) + ("_FO" if re.search("ortogr|_For", s["name"]) else "") + ".pdf")
                p.write_bytes(g(s["_links"]["content"]["href"]))
                subprocess.run(["pdftotext", "-enc", "UTF-8", "-layout", str(p), str(p.with_suffix(".txt"))], check=True)


def une(nom):
    f, o = fon(TEXTES / f"{nom}.txt"), ortho(TEXTES / f"{nom}_FO.txt")
    return nom, aligne(f, o), Counter(re.findall(ARTICLE, " ".join(o)))


def coder(mots, articles):
    sortie = {}
    for t, (liste, r1, r0) in REGLES.items():
        un, zero = [], []
        for m in liste.split("|"):
            f = [x.replace("ː", "") for x in mots.get(m, ())]
            n1, n0 = sum(bool(re.search(r1, x)) for x in f), sum(bool(re.search(r0, x)) and not re.search(r1, x) for x in f)
            if n1 + n0 and max(n1, n0) / (n1 + n0) >= .75: (un if n1 > n0 else zero).append(f"{m} [{Counter(x for x in f if re.search(r1 if n1 > n0 else r0, x)).most_common(1)[0][0]}]")
        un, zero = list(dict.fromkeys(un)), list(dict.fromkeys(zero))
        if len(un) + len(zero) >= 2 and (v := valeur(len(un), len(zero))): sortie[t] = v, un, zero
    sa, la = articles["sa"] + articles["ses"], articles["la"] + articles["les"]
    if sa >= 5: sortie["f017"] = "1", [f"« sa, ses » {sa} fois, « la, les » {la} fois (pronoms compris)"], []
    elif sa <= 1 and la >= 10: sortie["f017"] = "0", [], [f"« la, les » {la} fois"]; sortie["f016"] = "1", [f"« la, les » {la} fois"], []
    return sortie


def main():
    if "--telecharger" in sys.argv: telecharger()
    noms_f = sorted(p.stem for p in TEXTES.glob("*.txt") if not p.stem.endswith("_FO") and (TEXTES / f"{p.stem}_FO.txt").exists() and not p.stem.startswith("Formentera"))
    mots, art, sources = defaultdict(lambda: defaultdict(list)), defaultdict(Counter), defaultdict(int)
    with ProcessPoolExecutor(4) as ex:
        for nom, paires, a in ex.map(une, noms_f):
            b = re.sub(r"\d$", "", nom); lieu = LIEUX.get(b, b); art[lieu] += a; sources[lieu] += 1
            for o, f in paires: mots[lieu][o] += [f]
    sortie = {(l, t): v for l in mots for t, v in coder(mots[l], art[l]).items()}
    sortie |= {("Sant Francesc de Formentera", t): v for t, v in FORMENTERA.items()}; sources["Sant Francesc de Formentera"] = 3; mots["Sant Francesc de Formentera"]
    if "--mots" in sys.argv:
        for t, (liste, _, _) in REGLES.items(): print(t, {l: (v[0], v[1][:4], v[2][:4]) for (l, tt), v in sortie.items() if tt == t})
        return
    for t in [*REGLES, "f016", "f017"]: print(t, {k: ", ".join(l for (l, tt), v in sortie.items() if tt == t and v[0] == k) for k in ("1", "0", "1/0") if any(tt == t and v[0] == k for (_, tt), v in sortie.items())})
    noms, _ = charger_geonames(); lignes = list(csv.DictReader(open(ZONE, encoding="utf-8-sig", newline="")))
    place = {l: choisir([r for r in noms[cle(l)] if dans_emprise(r, "COD")])[0] for l in mots}
    L = list(csv.reader(open(RACINE / "data/brut/matrice_etude.csv", encoding="utf-8-sig")))
    M = {x: r for r in L[4:] for x in r if re.fullmatch(r"f\d{3}", x)}; accord = 0
    ref = [(m[6], xyz(*m[1:3]), col) for col, m in localiser_etude(noms)[0].items()]
    for (l, t), v in sortie.items():
        for n, p, col in ref:
            if km(xyz(*place[l][1:3]), p) < 6 and t in M and (e := M[t][col + 9]) in ("0", "1"):
                if v[0] == e: accord += 1
                else: print(f"  écart avec l'étude {t} {n} {e} / {l} {v}")
    print(accord, "accords avec l'étude"); accord = 0
    for r in lignes:
        if not r["source"].startswith("COD") and (v := sortie.get((r["lieu"], r["trait"]))):
            if v[0] == r["valeur"]: accord += 1
            else: print(f"  écart avec {r['source']} {r['lieu']} {r['trait']} {r['valeur']} / {v}")
    print(accord, "accords avec les autres sources au même lieu")
    garde = [r for r in lignes if not (r["source"].startswith("COD ") and r["statut"] == STATUT)]
    neuf = [dict(lieu=l, trait=t, valeur=v, source=f"COD {l}", statut=STATUT,
                 note=(f"{len(un)} mots contre {len(zero)} ; " if un and zero else "") + " / ".join(", ".join(x[:6]) for x in (un, zero) if x) + (f" ; {NOTE[t]}" if t in NOTE else "") + f" ; {sources[l]} locuteur(s), vers 1995-2010")
            for (l, t), (v, un, zero) in sortie.items()]
    print(len(neuf), "valeurs,", len(mots), "lieux")
    if "--ecrire" in sys.argv:
        with open(ZONE, "w", encoding="utf-8-sig", newline="") as g:
            w = csv.DictWriter(g, list(lignes[0]), lineterminator="\r\n"); w.writeheader(); w.writerows(garde + neuf)


if __name__ == "__main__":
    main()

"""Page de relecture à l'aveugle : python src/controle.py 01-10
Lit data/brut/controle/cas_<lot>.json, extraits/<rang><a,b,c>.jpg et extraits/pages/ (pages entières).
Les valeurs codées ne sont jamais écrites dans la page, sauf pour un cas à trancher (clé `choix`)."""
import base64, html, json, sys
from pathlib import Path

R = Path(__file__).resolve().parent.parent
D = R / 'data/brut/controle'
if len(sys.argv) < 2: raise SystemExit(__doc__)
lot = sys.argv[1]
cas = json.loads((D / f'cas_{lot}.json').read_text(encoding='utf-8'))
e = html.escape
blocs = []
for c in cas:
    imgs = sorted((D / 'extraits').glob(f"{c['rang']:02d}[a-z].jpg"))
    assert imgs or c.get('cle'), f"ni extrait ni formes pour le cas {c['rang']}"      # atlas numérisés : les formes tiennent lieu d'extrait
    assert not {'valeur', 'statut'} & set(c), 'la valeur codée ne doit pas figurer dans la page'
    img = lambda i: f'<img alt="{e(c["ou"])}" src="data:image/jpeg;base64,{base64.b64encode(i.read_bytes()).decode()}">'
    figs = ''.join(map(img, imgs))
    pages = ''.join(map(img, sorted((D / 'extraits/pages').glob(f"{c['rang']:02d}[a-z].jpg"))))
    if pages:
        figs += f'<details><summary>Voir les pages entières</summary>{pages}</details>'
    if c.get('son'): figs = f'<audio controls preload="none" style="width:100%" src="{e(c["son"])}"></audio>' + figs
    cle = ''.join('<tr>' + ''.join(f'<td>{e(x)}</td>' for x in l) + '</tr>' for l in c.get('cle', []))
    if cle:
        cle = f'<table><caption>Clé de notation</caption><tr><th>Signe</th><th>Valeur API</th><th>Défini où</th></tr>{cle}</table>'
    choix = c.get('choix') or [('1', f"1 : {c['un']}"), ('0', f"0 : {c['zero']}"), ('1/0', '1 et 0 : les deux'),
             ('non dit', 'La source ne le dit pas pour ce lieu'), ('illisible', 'Je ne peux pas trancher')]
    radios = ''.join(f'<label><input type="radio" name="r{c["rang"]}" value="{v}"> {e(t)}</label>' for v, t in choix)
    if 'choix' not in c and imgs:
        cite = [('oui', 'Oui, avec un mot ou une forme'), ('groupe', "Oui, dans une liste, un groupe ou une limite, sans forme propre"),
                ('non', "Non, il faut le déduire d'une aire ou d'une carte")]
        radios += '</fieldset><fieldset><legend>La source nomme-t-elle ce lieu ?</legend>' + ''.join(
            f'<label><input type="radio" name="c{c["rang"]}" value="{v}"> {e(t)}</label>' for v, t in cite)
    blocs.append(f'''<section data-rang="{c['rang']}" data-lieu="{e(c['lieu'])}" data-trait="{c['code']}">
<h2>{c['rang']}. {e(c['lieu'])}</h2><p class="q">{e(c['question'])}</p>
<p class="aide" style="white-space:pre-line">{e(c['aide'])}</p><p class="src">{e(c['ou'])}</p>{cle}{figs}
<fieldset><legend>Ta lecture</legend>{radios}</fieldset>
<label class="com">Remarque (facultatif)<textarea rows="2"></textarea></label></section>''')
bis = all('choix' in c for c in cas)
titre = f"{'Cas à trancher' if bis else "Relecture à l'aveugle"}, {lot}"
intro = ('Mon codage et mon avis sont donnés, choisis ce que je dois faire.' if bis else
         "Lis l'extrait et réponds d'après la source seule. Mes valeurs ne sont pas dans cette page.")
page = f'''<!DOCTYPE html><html lang="fr"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>{titre}</title><style>
body{{font:17px/1.5 Georgia,serif;max-width:900px;margin:0 auto;padding:1em 1em 6em;color:#222;background:#fff}}
section{{border-top:2px solid #444;margin-top:2.5em}} img{{width:100%;display:block;margin:.6em 0;border:1px solid #bbb}}
.q{{font-weight:bold;font-size:1.15em}} .src{{color:#555}} table{{border-collapse:collapse;width:100%;font-size:.95em}} caption{{text-align:left;font-weight:bold}} th,td{{border:1px solid #bbb;padding:.25em .5em;text-align:left}} summary{{cursor:pointer;padding:.5em 0;color:#034a8a}} fieldset{{border:1px solid #999;margin:.6em 0}} fieldset label{{display:block;padding:.3em}}
textarea{{width:100%;box-sizing:border-box;font:inherit}} footer{{position:fixed;bottom:0;left:0;right:0;background:#eee;padding:.7em;text-align:center;border-top:1px solid #999}}
button{{font:inherit;padding:.3em 1em}}</style>
<h1>{titre}</h1>
<p>{intro} Les réponses restent dans ce navigateur jusqu'à l'export.</p>
{''.join(blocs)}
<footer><span id="n" aria-live="polite"></span> <button id="x">Exporter le CSV</button></footer>
<script>
const K='controle_{lot}',S=[...document.querySelectorAll('section')];
let d={{}};try{{d=JSON.parse(localStorage.getItem(K))||{{}}}}catch(_){{}}
const fini=s=>{{const o=d[s.dataset.rang]||{{}};return o.v&&(o.n||!s.querySelector('[name^=c]'))}};
const maj=()=>n.textContent=S.filter(fini).length+' / '+S.length+' répondus';
S.forEach(s=>{{const r=s.dataset.rang,o=d[r]||{{}},t=s.querySelector('textarea');t.value=o.c||'';
s.querySelectorAll('input').forEach(i=>i.checked=i.value===(i.name[0]==='c'?o.n:o.v));
s.oninput=()=>{{d[r]={{v:s.querySelector('[name^=r]:checked')?.value||'',n:s.querySelector('[name^=c]:checked')?.value||'',c:t.value}};try{{localStorage.setItem(K,JSON.stringify(d))}}catch(_){{}}maj()}}}});maj();
x.onclick=()=>{{const q=v=>'"'+String(v).replace(/"/g,'""').replace(/\\s*\\n\\s*/g,' ')+'"';
const l=['rang,lieu,trait,lecture,lieu_nomme,remarque',...S.map(s=>{{const o=d[s.dataset.rang]||{{}};return [s.dataset.rang,s.dataset.lieu,s.dataset.trait,o.v||'',o.n||'',o.c||''].map(q).join(',')}})];
const a=document.createElement('a');a.href=URL.createObjectURL(new Blob(['\\ufeff'+l.join('\\r\\n')],{{type:'text/csv'}}));a.download='relecture_{lot}.csv';a.click()}};
</script></html>'''
out = R / f'data/produit/controle/relecture_{lot}.html'
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(page, encoding='utf-8')
print(out, len(cas), 'cas')

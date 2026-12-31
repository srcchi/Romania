# Continuum roman

Cartographier le continuum entre parlers romans : noyaux, zones de transition, faisceaux d'isoglosses. On part de la matrice de Boula de Mareüil et al. (2025), 145 innovations par rapport au latin × 61 points, et on ajoute des points géographiques.

Périmètre : occitan, gascon et Croissant, francoprovençal et oïl, catalan et aragonais, nord de l'Italie et rhéto-roman.

## Où on en est

- **Étape 1, en cours : ajouter des points.** 6 points pilotes d'oc et du Croissant, codés sur 21 traits au plus.
- Étape 2, pas commencée : classer et pondérer les traits. Ne pas l'anticiper.
- Livrables visés : tableau parlers × traits, carte des aires, synthèse rédigée, analyse calculée.

## Décisions prises par Sami

- La liste des 145 traits de l'étude est gardée telle quelle.
- On enrichit d'abord les points, à partir de plusieurs sources. La pondération se discute ensuite.
- La réalisation phonétique compte, pas la graphie : un « ch » écrit peut valoir [tʃ], [ʃ], [ts], [s] ou [θ].
- Études de zone (validé le 28/12/2026) : on exploite les descriptions dialectologiques, dialecte par dialecte, en commençant par le Croissant. Claude propose les traits retenus avec source et page, Sami confirme avant tout codage. Trois conditions :
  1. Relever l'extension géographique de chaque trait, pas la liste des traits d'une zone.
  2. Distinguer « attesté au point » et « déduit de l'aire ». Entre deux limites divergentes, laisser vide.
  3. Le silence d'une source ne vaut pas 0. Noter la date des données.
- Sources : académiques d'abord, institutionnelles ensuite, en accès ouvert légal. Si un compte est nécessaire, le signaler à Sami.
- Les 145 traits restent la base commune, sans modification. Les traits ajoutés sont à part ; un ajout qui précise un trait existant lui est subordonné, jamais mis au même niveau (sinon double compte).

- CA latin (validé) : f003 inchangé, réalisation codée en chaîne subordonnée, c02a [tʃ] > [ts], c02b désaffrication, puis f136 [θ]. « Sans objet » si f003 = 0. Forme API conservée à côté.

- Nasale finale (validé) : f058, puis c09a voyelle nasalisée, puis c09b consonne effacée et c09c nasale pleine. c10 = palatalisation secondaire de /k/ (picard), distincte de f003.

- Pas de déduction par zone (30/12/2026) : ne pas affecter à un point les traits connus de son aire. En revanche, relever dans un texte localisé les traits non commentés par l'auteur est admis, avec validation par lot HTML.

- Priorité (28/12/2026) : bibliographie des autres zones d'abord. L'ALF vient après, sur quelques cartes ciblées. La notation brute de l'ALF est illisible pour Sami : ne plus lui faire trier de formes, lui soumettre des lectures en API. Carte 0823 MATIN mise de côté, lectures non confirmées, à ne pas fusionner.
- Zones plus fines que les grands dialectes, demandé par Sami. Ce sont des lots de lecture, jamais des valeurs à coder ni des groupes posés d'avance.

**[kj] (validé le 30/12/2026) :** 273, 274 comme 282, 294, 295, f003 = 0 et c10 = 1 ; 199, 291, f003 = 1. Imparfait d'Éguzon laissé vide.

## Commande

```
python src/coder_traits.py   # codage des traits
python src/atlas.py          # tableau complet de l'atlas
python src/tppsr.py          # Suisse romande, 50 traits (--formes, --ecrire)
python src/verbaalpina.py    # arc alpin, 6 atlas en API, 57 traits (--formes, --ecrire : remplace ses propres lignes à revoir)
python src/negation.py       # négation postverbale f091, ALF et AIS (--ecrire)
python src/alpi.py           # Galice, Portugal, nord-ouest de l'Espagne, 17 traits (--formes, --ecrire)
python src/ais.py            # cartes de l'AIS lues sur NavigAIS, data/brut/ais/ (Sardaigne, sud de l'Italie, Sicile, --ecrire)
python src/cod.py            # domaine catalan et Baléares, Corpus oral dialectal, 30 traits (--mots, --ecrire, 1 min 20)
python src/coser.py          # Espagne castillane, entretiens du COSER, 192 lieux, une quarantaine de traits (--telecharger, --formes, --ecrire, 40 s)
python src/atlas_oil.py      # domaine d'oïl, textes de l'atlas sonore, 23 traits (--formes, --ecrire)
python src/krueger.py        # Estrémadure et ouest de Zamora, Krüger 1914, 20 traits (--formes, --ecrire)
python src/papanti.py        # Italie, conte de 1875, 35 traits (--formes, --ecrire)
python src/fable.py          # textes de l'atlas sonore hors oïl, source AtlR (--formes, --ecrire)
python src/familles.py       # familles de traits des cartes fusionnées : vérifie les règles
python src/alf.py 0233       # page de tri d'une carte de l'ALF
python src/maillage.py       # écart entre points, couverture, homonymes confondus (30 s)
python src/carte.py          # vérifie le tracé des isoglosses (les cartes se regardent dans l'application web)
python src/test_ecriture.py  # vérifie que l'écriture des données protège les valeurs validées
python src/exporter_web.py   # données de l'application web, à relancer après tout changement de données (1 min, ou un trait : f003)
python src/romania.py        # data/produit/cartes/romania.html, 16 grandes isoglosses et leurs cartes, à relancer après tout changement de données (25 s)
cd web; npm run dev          # application web : cartes, filtres, comparaison étude / corpus (première fois : npm install)
```

Python 3 et numpy, utilisé par presque tous les scripts. En plus : Pillow pour `alf.py`, `pdftotext` pour `cod.py --telecharger`. `coder_traits.py` valide le codeur sur 7 points de l'étude, puis régénère `data/produit/`. Résultat actuel : 117/122, 25 indécidables. Relancer après toute modification des règles et expliquer chaque nouvel écart. `maillage.py` cherche chaque lieu dans l'emprise de sa source : ajouter toute nouvelle source à `EMPRISES`. Index GeoNames en cache (`data/brut/geonames/index_*.pickle`), à supprimer si les .zip changent.

## Fichiers

- `data/brut/matrice_etude.csv` : copie de la matrice publiée. Ligne 1 dialectes, 2 codes, 3 pays, 4 localités, traits dès la ligne 5, points dès la 10e colonne. Valeurs 0, 1, NA. Ne pas modifier.
- `data/brut/textes.json` : fables. `ref` = point de l'étude servant à valider, `code` = nouveau point. Les dialectes des nouveaux points ont été attribués par Claude, à vérifier.
- `data/brut/atlas/` : six JSON de l'atlas, copiés le 28/12/2026. Ne pas modifier.
- `data/produit/` : fichiers générés, ne pas les éditer à la main.
  - `codage_long.csv` : une ligne par case codée, avec source, méthode et statut
  - `matrice_enrichie.csv` : étude + nouveaux points
  - `atlas_points.csv` : tout l'atlas, une ligne par texte. `perimetre` = tri large du périmètre, `motif` = raison de l'exclusion, `affiche=0` = entrée masquée sur le site, `lieu` = clé de dédoublonnage
  - `traits.csv` : les 145 traits, s'ils varient en oc, s'ils sont codables par le texte
- `data/brut/etudes_zone.csv` : traits attestés au point dans les études de zone. Valeurs 1, 0 ou `1/0` = « les deux » (règle et seuil de deux mots dans `docs/codage.md`, validés le 29/12/2026, application rétrospective en cours, voir `docs/a_revoir.md`). Colonne `statut` : « confirmé par Sami » (2606 lignes) ou « proposé par Claude, à revoir » (53060). Ne pas utiliser les secondes sans le dire. Pas encore fusionné dans la matrice
- `data/brut/alf/` : listes des cartes et des points, `gabarit.csv` (position des numéros), images en cache. `data/produit/alf/<carte>.html` : page de tri
- `data/brut/controle/` : relecture à l'aveugle par Sami. `tirage.csv` = 60 lignes tirées au hasard dans tout `etudes_zone.csv`, validées ou non (graine 20261229, ne pas refaire le tirage ; contient les valeurs codées). `cas_<lot>.json` et `extraits/` = questions et images. `python src/controle.py <lot>` produit `data/produit/controle/relecture_<lot>.html`, sans les valeurs. Lot `_bis` (clé `choix`) = cas déjà relus à trancher, avec l'avis de Claude. Clé `cle` = tableau des signes non API, avec la page où l'auteur les définit : obligatoire pour chaque cas. Lots 01-10, 01-10_bis et 11-20 relus et tranchés, 21-30 relus et tranchés, 31-40 relus et tranchés, 41-50 relus et tranchés, 51-60 relus et tranchés. Lots de décisions 61-82, 83-87, 88-92 et 93-106 (et leurs `_bis`) répondus et appliqués. Lot 125-140 (CA latin) et complément 141-143 appliqués. Lot 107-124 (textes de Chabrand) : export attendu. Lot 144-163 (Papanti, à l'aveugle) : export attendu, valeurs codées dans `tirage_papanti.csv`. Lot 164-183 (atlas VerbaAlpina, à l'aveugle) : export attendu, valeurs dans `tirage_verbaalpina.csv`. Ne pas montrer ces valeurs à Sami avant. Lot 184-185 (définition de f091, trait « ne maintenu ») lot 186-197 (12 cartes sardes de l'AIS), lot 198-212 (sud et Sicile, 15 cartes) lot 213-216 (Palerme, San Fratello, Alghero, article salat de l'Empordà), lot 217-228 (12 textes d'oïl de l'atlas sonore) lot 229-242 (Krüger, Portugal, frontière) et lot 243-256 (réanalyse des sources déjà codées) et lot 257-263 (seuils et exclusions du COSER, f058, traits r01 à r03 à créer ou non, f003 et accent) et lot 264-271 (Adam 1881, morphologie) et lot 272-277 (ALF 746 LAIT, CT latin) et lot 278-281 (ALF 929 TOUTE LA NUIT) : exports attendus. Prochain rang libre : 282. Une lecture corrigée se change dans `data/brut/ais/sardaigne.csv` ou `sud.csv`, puis relancer `ais.py --ecrire`. **Les exports de Sami arrivent dans `data/produit/controle/relecture_<lot>.csv`**, à copier dans `data/brut/controle/`. Toute décision demandée à Sami passe par un lot HTML de ce type, page de la source sous les yeux. « Confirmé par Sami » = tableau validé, pas source relue
- `src/carte.py` : points de chaque trait et isoglosse, pour l'export web. L'isoglosse est interpolée entre points (pleine à moins de 30 km des deux camps, tirets jusqu'à 90 km, tirets fins jusqu'à 250 km) : illustration, jamais une source de valeurs. Lit aussi l'ALF (`*_relecture.csv`, `lecteur` = Claude si non validé, `1/0` si les mots divergent) et `data/brut/atlas_lus.csv` (formes lues dans les textes de l'atlas, validées). `src/romania.py` s'en sert pour `romania.html` et ses 16 cartes. Les autres pages de `data/produit/cartes/` ne sont plus produites : périmées, certaines montrent des valeurs des lots à l'aveugle
- `web/` : application React et Vite (MapLibre). Lit `web/public/data/`, produit par `src/exporter_web.py` et hors git. Onglet d'accueil « Cartes fusionnées » (`VueFamilles.jsx`) : 29 faits, 71 traits, une couleur par aboutissement, regroupement et ordre du menu définis dans `src/familles.py`, ordre expliqué dans `docs/priorites.md`. C'est un affichage, ni une pondération ni un regroupement des 145 traits. Règle de comparaison étude / corpus dans `web/src/comparer.js` (`npm test`). Masque les valeurs des lots à l'aveugle tant que l'export de Sami n'est pas arrivé
- `data/brut/traits_francais.csv` : intitulés français des traits de l'étude pour l'application, proposés par Claude. Lot `intitules` (`relecture_intitules.html`) : export attendu. Une fois validé, vider `statut`, l'application retire alors la mention « à valider »
- `data/brut/traits_ajoutes.csv` : nom et parent des traits ajoutés, recopiés de `docs/` par Claude. À compléter à chaque nouveau code, sinon l'export web s'arrête
- `data/brut/lieux_ajoutes.csv` : généré par `verbaalpina.py`, `negation.py`, `alpi.py`, `atlas_oil.py`, `fable.py` et `coser.py`, chacun gardant les lieux des autres, les places fixées priment sur les homonymes de GeoNames ; quinze lieux d'Adam 1881 ajoutés à la main ; coordonnées des points d'atlas nommés « localité, AIS 144 » parce que GeoNames ne les donne pas sans ambiguïté
- `data/brut/cod/` : textes du Corpus oral dialectal, CC BY-NC-ND, hors git, à ne pas redistribuer. `python src/cod.py --telecharger` les reprend
- `data/brut/coser/` : transcriptions du COSER, CC BY-NC-ND, hors git, à ne pas redistribuer. `python src/coser.py --telecharger` les reprend
- `data/brut/krueger/` : texte numérisé de Krüger 1914, hors git, à reprendre sur archive.org (`studienzurlautge00krge`, fichier `_djvu.txt`)
- `docs/codage.md` : toutes les conventions de codage, validées par Sami le 29/12/2026. À lire avant de coder, à compléter à chaque nouveau choix
- `docs/priorites.md` : ordre d'affichage des faits d'après le cours de Lieutard, faits mal couverts, traits à proposer
- `docs/bibliographie.md` : sources consultées et à lire.
- `BIBLIOGRAPHIE.md` : références complètes, clé des abréviations de la colonne `source`. À compléter à chaque nouvelle source codée
- `docs/a_revoir.md` : **à lire en premier**, décisions et valeurs fragiles en attente de Sami, documents à récupérer
- `docs/autres_zones.md` : toutes les zones hors Croissant, limousin et auvergnat. Codées par Claude seul le 29/12/2026, à revoir, sauf Salow (validé)
- `docs/vivarais_drome.md` : nord Drôme (Morin), haut-vivarois (Garnier), Pontgibaud et Chilhac (Roux). Validé par Sami et codé le 29/12/2026
- `docs/croissant.md` : traits du Croissant, confirmés et codés dans `etudes_zone.csv`
- `docs/limousin.md` : isoglosses du limousin (l01 à l15), confirmées et codées dans `etudes_zone.csv`, point Chamberet compris (parler de Delpastre). Aires et cantons non codés
- `docs/auvergnat.md` : isoglosses de l'auvergnat (a01 à a09), confirmées et codées dans `etudes_zone.csv`. Sections F (Dauzat 1938, a10, a11) et G (Vebret, a12 à a14) codées, à revoir

## Règles de codage

- Une case sans preuve reste **vide**. Vide ne veut pas dire 0. Ne jamais la remplir d'après l'étiquette dialectale : cela rendrait circulaire tout regroupement ultérieur.
- Chaque case ajoutée garde sa source (étude, texte, atlas, monographie avec page, écoute).
- Ne pas déduire la phonétique de la graphie. La graphie classique de l'occitan cache notamment la chute de -t et -n finals, b/v, les nasales et le type de r.
- Si deux sources divergent, garder les deux valeurs et le signaler à Sami.
- Les traits se fixent avant de regarder les regroupements.

## Écriture des données

Tout script qui écrit `etudes_zone.csv` ou `lieux_ajoutes.csv` passe par `ecrire_zone(lignes, ajouts)` (`src/tppsr.py`), qui écrit les deux : remplacement atomique, refus si une ligne validée par Sami manque ou change, et une valeur validée l'emporte sur celle que le script repropose. Si Sami fait **retirer** une valeur, ajouter une exclusion dans le script, sinon il la reproposera. Ne pas rouvrir ces fichiers en écriture ailleurs. Le masquage des lots à l'aveugle est dans `carte.points`, donc valable pour toute l'application.

## Pièges connus

- Les 96 % d'accord sont optimistes : les règles ont été écrites en voyant les 7 textes de validation. Il faut les tester sur des points de l'étude pas encore vus, et hors du domaine d'oc.
- Les expressions régulières visent la graphie occitane. Elles ne sont pas validées pour l'oïl, l'italien, le catalan ou le francoprovençal.
- 47 traits varient entre les 7 points d'oc et du Croissant ; 17 sont codables par le texte. Sur les 30 autres, 18 sont phonétiques.
- L'étude dit partir d'enregistrements et de leurs transcriptions, sans préciser si le codage s'est fait à l'oreille, en API ou sur la graphie. Un locuteur par point, pas de taux d'accord entre annotateurs.
- `npm run build` copie `web/public/data/` : le lancer après `exporter_web.py`, jamais en même temps, sinon l'application construite garde les anciennes données.
- Atlas : `liste.html` ne charge pas `AtlasI.json` (Italie). Partir des JSON, pas du tableau affiché. Un même lieu peut y figurer deux fois (« France » et « Occitanie »), parfois avec un texte différent, comme Vielha. La colonne « Pays » n'est pas fiable comme aire : Annonay y est classé « Croissant ». Le dialecte n'y figure pas ; il ne se trouve que dans `AtlasI.json` (champ `language`) et `AtlasWords.json` (préfixe des fichiers son), d'où la colonne `dialecte_atlas`, vide pour la moitié des lieux. Le tableau contient aussi des langues non romanes et construites (longitudes > 1000).
- Atlas, textes recopiés d'un autre lieu (`texte_identique_a`) : Laboule (07) et Issoire (63) ont le même texte, ne pas coder Laboule sans écoute. Vérifier cette colonne avant tout codage.

- ALF (`src/alf.py`) : l'outil découpe et regroupe, il ne transcrit pas ; c'est Sami qui donne les valeurs. Testé sur 0233 (624/637 points) et 0823 (628/637). Les numéros douteux sont en rouge, les vérifier sur la vignette : il y reste des formes du point voisin et des bouts de frontière. Notation : ṣ = [θ], c barré = [ʃ], y = [j], ṅ = [ŋ] (notice de l'ALF, p. 19). Tilde simple = nasale, tilde ondulé = demi-nasale, petit caractère = son incomplet, lettres superposées = son intermédiaire. Toujours livrer à Sami une carte pré-étiquetée (`data/brut/alf/propositions/<carte>.csv` : point, rang, valeur, a_verifier, ecart), jamais 600 formes à trier une à une. Apprentissage supervisé testé sur 0233 (plus proche voisin, étiquettes de Sami corrigées) : 96,7 % en retirant un point à la fois, 93 % avec 60 étiquettes, mais 0 sur 5 pour les sons représentés par 1 ou 2 exemples de type [f], [t], [tθ], [kj]. Une vignette peut contenir deux formes de points différents (957/968). Tri de 0233 fait, relecture à confirmer (`docs/croissant.md`, F). Le tri vit dans le navigateur tant que le CSV n'est pas exporté.

## Prochaines étapes

Liste à jour : `docs/a_revoir.md`, « Prochaine session ». Ci-dessous, les grandes étapes.

1. Fait : tableau complet de l'atlas, trié et dédoublonné (`src/atlas.py`).
2. Tester le codeur sur les autres points de l'étude, puis adapter les règles par aire.
3. Coder les nouveaux points sur les traits lisibles à l'écrit.
4. Compléter la phonétique par ALF, THESOC et monographies. Préparer pour Sami une grille d'écoute courte par point.

## Droits

Textes et audio de l'atlas : CC BY-NC-SA 4.0, donc attribution, pas d'usage commercial, partage à l'identique. Créditer aussi l'étude Isogloss. La licence propre au Google Sheet n'est pas indiquée.

## Style

Répondre en français, virgules plutôt que tirets cadratins. Sami a un master LLCER occitan et une formation en sciences cognitives : employer la terminologie linguistique sans la définir. Dire clairement ce qui est impossible ou incertain.

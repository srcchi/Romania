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

- Priorité (28/12/2026) : bibliographie des autres zones d'abord. L'ALF vient après, sur quelques cartes ciblées. La notation brute de l'ALF est illisible pour Sami : ne plus lui faire trier de formes, lui soumettre des lectures en API. Carte 0823 MATIN mise de côté, lectures non confirmées, à ne pas fusionner.
- Zones plus fines que les grands dialectes, demandé par Sami. Ce sont des lots de lecture, jamais des valeurs à coder ni des groupes posés d'avance.

**À trancher avec Sami :** f003 et c10 pour [kj] à 199, 273, 274 et 291, source à trouver (`docs/croissant.md`, F). Imparfait d'Éguzon laissé vide.

## Commande

```
python src/coder_traits.py   # codage des traits
python src/atlas.py          # tableau complet de l'atlas
python src/alf.py 0233       # page de tri d'une carte de l'ALF
python src/maillage.py       # écart entre points, couverture, homonymes confondus (30 s)
```

Python 3 sans dépendance, sauf `alf.py` (Pillow, numpy). `coder_traits.py` valide le codeur sur 7 points de l'étude, puis régénère `data/produit/`. Résultat actuel : 117/122, 25 indécidables. Relancer après toute modification des règles et expliquer chaque nouvel écart. `maillage.py` cherche chaque lieu dans l'emprise de sa source : ajouter toute nouvelle source à `EMPRISES`.

## Fichiers

- `data/brut/matrice_etude.csv` : copie de la matrice publiée. Ligne 1 dialectes, 2 codes, 3 pays, 4 localités, traits dès la ligne 5, points dès la 10e colonne. Valeurs 0, 1, NA. Ne pas modifier.
- `data/brut/textes.json` : fables. `ref` = point de l'étude servant à valider, `code` = nouveau point. Les dialectes des nouveaux points ont été attribués par Claude, à vérifier.
- `data/brut/atlas/` : six JSON de l'atlas, copiés le 28/12/2026. Ne pas modifier.
- `data/produit/` : fichiers générés, ne pas les éditer à la main.
  - `codage_long.csv` : une ligne par case codée, avec source, méthode et statut
  - `matrice_enrichie.csv` : étude + nouveaux points
  - `atlas_points.csv` : tout l'atlas, une ligne par texte. `perimetre` = tri large du périmètre, `motif` = raison de l'exclusion, `affiche=0` = entrée masquée sur le site, `lieu` = clé de dédoublonnage
  - `traits.csv` : les 145 traits, s'ils varient en oc, s'ils sont codables par le texte
- `data/brut/etudes_zone.csv` : traits attestés au point dans les études de zone. Valeurs 1, 0 ou `1/0` = « les deux » (règle et seuil de deux mots dans `docs/codage.md`, validés le 29/12/2026, application rétrospective en cours, voir `docs/a_revoir.md`). Colonne `statut` : « confirmé par Sami » (2302 lignes) ou « proposé par Claude, à revoir » (2023). Ne pas utiliser les secondes sans le dire. Pas encore fusionné dans la matrice
- `data/brut/alf/` : listes des cartes et des points, `gabarit.csv` (position des numéros), images en cache. `data/produit/alf/<carte>.html` : page de tri
- `data/brut/controle/` : relecture à l'aveugle par Sami. `tirage.csv` = 60 lignes tirées au hasard dans tout `etudes_zone.csv`, validées ou non (graine 20261229, ne pas refaire le tirage ; contient les valeurs codées). `cas_<lot>.json` et `extraits/` = questions et images. `python src/controle.py <lot>` produit `data/produit/controle/relecture_<lot>.html`, sans les valeurs. Lot `_bis` (clé `choix`) = cas déjà relus à trancher, avec l'avis de Claude. Clé `cle` = tableau des signes non API, avec la page où l'auteur les définit : obligatoire pour chaque cas. Lots 01-10, 01-10_bis et 11-20 relus et tranchés, 21-30 relus et tranchés, 31-40 relus et tranchés, 41-50 relus et tranchés, 51-60 relus et tranchés. « Confirmé par Sami » = tableau validé, pas source relue
- `docs/codage.md` : toutes les conventions de codage, validées par Sami le 29/12/2026. À lire avant de coder, à compléter à chaque nouveau choix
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

## Pièges connus

- Les 96 % d'accord sont optimistes : les règles ont été écrites en voyant les 7 textes de validation. Il faut les tester sur des points de l'étude pas encore vus, et hors du domaine d'oc.
- Les expressions régulières visent la graphie occitane. Elles ne sont pas validées pour l'oïl, l'italien, le catalan ou le francoprovençal.
- 47 traits varient entre les 7 points d'oc et du Croissant ; 17 sont codables par le texte. Sur les 30 autres, 18 sont phonétiques.
- L'étude dit partir d'enregistrements et de leurs transcriptions, sans préciser si le codage s'est fait à l'oreille, en API ou sur la graphie. Un locuteur par point, pas de taux d'accord entre annotateurs.
- Atlas : `liste.html` ne charge pas `AtlasI.json` (Italie). Partir des JSON, pas du tableau affiché. Un même lieu peut y figurer deux fois (« France » et « Occitanie »), parfois avec un texte différent, comme Vielha. La colonne « Pays » n'est pas fiable comme aire : Annonay y est classé « Croissant ». Le dialecte n'y figure pas ; il ne se trouve que dans `AtlasI.json` (champ `language`) et `AtlasWords.json` (préfixe des fichiers son), d'où la colonne `dialecte_atlas`, vide pour la moitié des lieux. Le tableau contient aussi des langues non romanes et construites (longitudes > 1000).
- Atlas, textes recopiés d'un autre lieu (`texte_identique_a`) : Laboule (07) et Issoire (63) ont le même texte, ne pas coder Laboule sans écoute. Vérifier cette colonne avant tout codage.

- ALF (`src/alf.py`) : l'outil découpe et regroupe, il ne transcrit pas ; c'est Sami qui donne les valeurs. Testé sur 0233 (624/637 points) et 0823 (628/637). Les numéros douteux sont en rouge, les vérifier sur la vignette : il y reste des formes du point voisin et des bouts de frontière. Notation : ṣ = [θ], c barré = [ʃ], y = [j], ṅ = [ŋ] (notice de l'ALF, p. 19). Tilde simple = nasale, tilde ondulé = demi-nasale, petit caractère = son incomplet, lettres superposées = son intermédiaire. Toujours livrer à Sami une carte pré-étiquetée (`data/brut/alf/propositions/<carte>.csv` : point, rang, valeur, a_verifier, ecart), jamais 600 formes à trier une à une. Apprentissage supervisé testé sur 0233 (plus proche voisin, étiquettes de Sami corrigées) : 96,7 % en retirant un point à la fois, 93 % avec 60 étiquettes, mais 0 sur 5 pour les sons représentés par 1 ou 2 exemples de type [f], [t], [tθ], [kj]. Une vignette peut contenir deux formes de points différents (957/968). Tri de 0233 fait, relecture à confirmer (`docs/croissant.md`, F). Le tri vit dans le navigateur tant que le CSV n'est pas exporté.

## Prochaines étapes

1. Fait : tableau complet de l'atlas, trié et dédoublonné (`src/atlas.py`).
2. Tester le codeur sur les autres points de l'étude, puis adapter les règles par aire.
3. Coder les nouveaux points sur les traits lisibles à l'écrit.
4. Compléter la phonétique par ALF, THESOC et monographies. Préparer pour Sami une grille d'écoute courte par point.

## Droits

Textes et audio de l'atlas : CC BY-NC-SA 4.0, donc attribution, pas d'usage commercial, partage à l'identique. Créditer aussi l'étude Isogloss. La licence propre au Google Sheet n'est pas indiquée.

## Style

Répondre en français, virgules plutôt que tirets cadratins. Sami a un master LLCER occitan et une formation en sciences cognitives : employer la terminologie linguistique sans la définir. Dire clairement ce qui est impossible ou incertain.

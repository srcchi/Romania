# Romania

Projet d'études de corpus linguistiques et de classification dialectale de la Romania.

L'objectif est de cartographier le continuum entre parlers romans : noyaux, zones de transition, faisceaux d'isoglosses. Le point de départ est la matrice de Boula de Mareüil, Evrard, François et Romano (2025), qui code 145 innovations par rapport au latin dans 61 points d'enquête. Le projet y ajoute des points géographiques et des traits tirés d'études dialectologiques.

**Périmètre :** occitan, gascon et Croissant, francoprovençal et oïl, catalan et aragonais, nord de l'Italie et rhéto-roman.

## État d'avancement (29 décembre 2026)

Travail en cours. Les données sont provisoires.

- **Étape 1, en cours :** ajouter des points. Les traits relevés dans les études de zone comptent 4291 valeurs, pour 827 lieux et 137 traits.
- **Étape 2, pas commencée :** pondérer les traits, puis calculer les regroupements.

Ces valeurs ne sont pas encore fusionnées avec la matrice de l'étude. La colonne `statut` de `data/brut/etudes_zone.csv` distingue 2197 valeurs confirmées et 2094 valeurs à revoir, qui ne doivent pas être utilisées sans le signaler. « Confirmé » veut dire que le codage proposé a été validé, pas que chaque source a été relue.

Les relevés et les scripts ont été préparés avec l'aide d'un assistant IA (Claude), puis soumis à validation. Lors d'une relecture à l'aveugle de 60 valeurs tirées au hasard, 58 ont été conservées, soit environ 3 % de corrections (intervalle à 95 % : 0,4 à 11,5 %). Ce contrôle porte sur la lecture des passages, pas sur les oublis.

## Principes de codage

- Valeurs : `1` innovation attestée, `0` innovation absente, `1/0` les deux résultats attestés au même point. Une case vide veut dire « pas de preuve », jamais `0`.
- Chaque valeur garde sa source, avec la page.
- Seul ce qui est attesté au point est codé, rien n'est déduit de l'étiquette dialectale.
- La réalisation phonétique compte, pas la graphie.

Toutes les conventions sont dans [docs/codage.md](docs/codage.md).

## Contenu

| Chemin | Contenu |
|---|---|
| `data/brut/matrice_etude.csv` | copie de la matrice de l'étude, 145 traits × 61 points |
| `data/brut/etudes_zone.csv` | traits relevés dans les études dialectologiques |
| `data/brut/atlas/`, `data/brut/textes.json` | données et textes de l'atlas sonore du LISN |
| `data/brut/alf/` | listes des cartes et des points de l'*Atlas linguistique de la France* (ALF) |
| `data/brut/controle/` | relecture à l'aveugle : tirage, questions, réponses |
| `data/produit/` | fichiers générés par les scripts, et exports du tri des cartes de l'ALF |
| `docs/` | conventions, relevés par zone, bibliographie, points à revoir |
| `src/` | scripts |

## Utilisation

Python 3. Seul `alf.py` demande des bibliothèques externes : Pillow et numpy.

```
python src/coder_traits.py    # code les traits lisibles dans les textes, régénère data/produit/
python src/atlas.py           # assemble le tableau complet de l'atlas
python src/alf.py 0233        # télécharge une carte de l'ALF et prépare sa page de tri
python src/controle.py 51-60  # prépare une page de relecture (extraits de sources requis)
```

Les PDF des sources, les images de pages et les cartes numérisées ne sont pas dans le dépôt. Les références sont dans [docs/bibliographie.md](docs/bibliographie.md).

## Sources et droits

- **Étude et matrice :** Philippe Boula de Mareüil, Marc Evrard, Alexandre François et Antonio Romano (2025), *Computer modelling of innovations relative to Latin in contemporary Romance dialects*, Isogloss 11(3)/8, [DOI 10.5565/rev/isogloss.423](https://doi.org/10.5565/rev/isogloss.423).
- **Atlas sonore :** [LISN, Université Paris-Saclay](https://atlas.lisn.upsaclay.fr/), sous licence [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.fr). Les textes de l'atlas et les fichiers qui en dérivent restent soumis à cette licence : attribution, pas d'usage commercial, partage à l'identique.
- **ALF :** Jules Gilliéron et Edmond Edmont, cartes consultées sur [CartoDialect](https://lig-tdcge.imag.fr/cartodialect5/).

Aucune licence n'est encore fixée pour le reste du dépôt.

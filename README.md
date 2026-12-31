# Romania

**Où finit un parler roman, où commence le suivant ?** Entre l'occitan, le français, le catalan ou les parlers d'Italie, il y a rarement une frontière nette : les traits changent d'un village à l'autre, et pas tous au même endroit.

Ce projet rassemble des données, lieu par lieu, pour cartographier ce continuum et repérer :

- les **noyaux**, où les parlers partagent beaucoup de traits ;
- les **zones de transition**, où les traits se mélangent ;
- les **faisceaux d'isoglosses**, où plusieurs limites se superposent.

**Méthode.** Chaque lieu est décrit par une série de traits, par exemple « le *c* latin de *cantare* est-il devenu *ch* ? ». Le point de départ est la matrice de Boula de Mareüil, Evrard, François et Romano (2025) : 145 innovations par rapport au latin, relevées dans 61 lieux. Le projet y ajoute d'autres lieux et des traits plus fins, tirés d'études dialectologiques publiées de 1873 à aujourd'hui.

**Domaine couvert :** occitan (gascon compris), Croissant, francoprovençal, oïl, catalan, aragonais, parlers du nord de l'Italie et rhéto-roman.

**À terme :** un tableau parlers × traits, une carte des aires, une analyse calculée et une synthèse rédigée.

## État d'avancement (31 décembre 2026)

Travail en cours. Les données sont provisoires.

- **Étape 1, en cours :** ajouter des points. Les traits relevés dans les études de zone comptent 55087 valeurs, pour 3584 lieux et 194 traits.
- **Étape 2, pas commencée :** pondérer les traits, puis calculer les regroupements.

Ces valeurs ne sont pas encore fusionnées avec la matrice de l'étude. La colonne `statut` de `data/brut/etudes_zone.csv` distingue 2606 valeurs confirmées et 52481 valeurs à revoir, qui ne doivent pas être utilisées sans le signaler. « Confirmé » veut dire que le codage proposé a été validé, pas que chaque source a été relue.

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
| `data/brut/negation/` | négation dans l'ALF et l'AIS, Pescarini 2022 (CC BY-NC-SA) |
| `data/brut/ais/` | lectures en API de cartes de l'AIS (NavigAIS, CNR) |
| `data/brut/alpi/` | phrases de l'ALPI, Dubert-García (CC BY 4.0) |
| `data/brut/verbaalpina/` | formes de l'AIS, de l'ALF, de l'ALD, de l'ASLEF, de l'ALJA et de l'ALP extraites de VerbaAlpina (CC BY-SA 4.0) |
| `data/brut/atlas/`, `data/brut/textes.json` | données et textes de l'atlas sonore du LISN |
| `data/brut/alf/` | listes des cartes et des points de l'*Atlas linguistique de la France* (ALF) |
| `data/brut/controle/` | relecture à l'aveugle : tirage, questions, réponses |
| `data/produit/` | fichiers générés par les scripts, et exports du tri des cartes de l'ALF |
| `BIBLIOGRAPHIE.md` | références complètes et clé des abréviations de sources |
| `docs/` | conventions, relevés par zone, carnet de lecture, points à revoir |
| `src/` | scripts |
| `web/` | application web, React et Vite |

## Utilisation

Python 3. Bibliothèques externes : numpy pour `alf.py` et `carte.py`, Pillow pour `alf.py`.

```
python src/coder_traits.py    # code les traits lisibles dans les textes, régénère data/produit/
python src/atlas.py           # assemble le tableau complet de l'atlas
python src/alf.py 0233        # télécharge une carte de l'ALF et prépare sa page de tri
python src/maillage.py        # mesure le maillage : écart entre points, couverture, trous
python src/carte.py f003      # carte d'un trait : points 0, 1/0, 1 et isoglosse interpolée
python src/fable.py            # relit les textes de l'atlas sonore, hors oïl, pour d'autres traits
python src/coser.py            # Espagne castillane, entretiens du COSER (--telecharger au premier lancement)
python src/familles.py         # cartes fusionnées : regroupement des traits pour l'affichage, vérifie ses règles
python src/exporter_web.py    # prépare les données de l'application web
python src/controle.py 51-60  # prépare une page de relecture (extraits de sources requis)
```

L'application web (cartes fusionnées, cartes par trait, filtres, comparaison entre l'étude et le corpus) demande Node.js 22 ou plus :

```
cd web
npm install
npm run donnees    # 1 min 30, à relancer quand les données changent
npm run dev
```

Les PDF des sources, les images de pages et les cartes numérisées ne sont pas dans le dépôt. Les références sont dans [BIBLIOGRAPHIE.md](BIBLIOGRAPHIE.md), et les notes de lecture dans [docs/bibliographie.md](docs/bibliographie.md).

## Sources et droits

- **Étude et matrice :** Philippe Boula de Mareüil, Marc Evrard, Alexandre François et Antonio Romano (2025), *Computer modelling of innovations relative to Latin in contemporary Romance dialects*, Isogloss 11(3)/8, [DOI 10.5565/rev/isogloss.423](https://doi.org/10.5565/rev/isogloss.423).
- **Atlas sonore :** [LISN, Université Paris-Saclay](https://atlas.lisn.upsaclay.fr/), sous licence [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.fr). Les textes de l'atlas et les fichiers qui en dérivent restent soumis à cette licence : attribution, pas d'usage commercial, partage à l'identique.
- **COSER :** Inés Fernández-Ordóñez (dir.), *Corpus Oral y Sonoro del Español Rural*, [corpusrural.es](https://www.corpusrural.es/), CC BY-NC-ND. Les transcriptions ne sont pas dans le dépôt, seulement les valeurs relevées, avec le numéro de l'enquête.
- **ALF :** Jules Gilliéron et Edmond Edmont, cartes consultées sur [CartoDialect](https://lig-tdcge.imag.fr/cartodialect5/).
- **GeoNames :** coordonnées utilisées par `maillage.py` et `carte.py`, [GeoNames](https://www.geonames.org/), sous licence [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.fr). Les fichiers sont téléchargés au premier lancement, pas copiés dans le dépôt.
- **Fonds de carte :** [Natural Earth](https://www.naturalearthdata.com/), domaine public, et [france-geojson](https://github.com/gregoiredavid/france-geojson), données IGN et INSEE. Téléchargés au premier lancement de `carte.py`, pas copiés dans le dépôt.

Aucune licence n'est encore fixée pour le reste du dépôt.

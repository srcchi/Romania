# Conventions de codage

Une seule page pour toutes les zones. Les fiches de zone (`croissant.md`, `limousin.md`, `auvergnat.md`) donnent les traits, les communes et les cas particuliers.

## Validé par Sami
1. Les 145 traits de l'étude ne changent pas. Les ajouts sont à part : c01 à c10 (`croissant.md`), l01 à l15 (`limousin.md`), a01 à a09 (`auvergnat.md`).
2. On relève l'extension de chaque trait. Seul ce qui est attesté au point est codé, pas ce qui est déduit de l'aire. Entre deux limites divergentes : vide.
3. Le silence d'une source ne vaut pas 0. Vide ne vaut pas 0. La date des données est notée.
4. Jamais de valeur tirée de l'étiquette dialectale.
5. La réalisation phonétique compte, pas la graphie.
6. Deux sources divergentes : une ligne par source, les deux valeurs gardées (Noth, c05).
7. Un trait qui en précise un autre lui est subordonné. Parent à 0 : « sans objet », ni 0 ni vide.

| Parent | Subordonnés | Tableau des valeurs |
|---|---|---|
| f003 CA latin | c02a avancée, c02b désaffrication, f136 [θ] | `croissant.md`, B |
| f058 -n final | c09a voyelle nasalisée, c09b consonne effacée, c09c nasale pleine (demi-nasale = 0) | `croissant.md`, E |
| c01a A posttonique | c01b [ə] > zéro | `croissant.md`, B |
| l08 S, Z chuintés en contexte | l08b hors contexte | `limousin.md`, C |
| a01 -L- vélarisé | a01b [w] ; a01e [rl] | `auvergnat.md`, D ; `vivarais_drome.md`, D |
| a04 F, V palatalisés devant [i] | a04b [fs], [vz] | `auvergnat.md`, D |
| f008 = 0 (-s conservé) | a06 -SCA > chuintante simple | `auvergnat.md`, D |

8. c10, palatalisation secondaire de /k/, est distincte de f003.
9. v06, -TR- > [r] (*père* [par], contre [ˈpajre]), ajouté le 29/12/2026 (`vivarais_drome.md`, D).
10. f036 à f041 visent PL (exemple de l'étude : PLUS). CL > [tʃ] se code à part, i05 (`autres_zones.md`).
11. **Timbre du -A final** : c01a ([ə], jusqu'à la chute), v03 ([o], [ɔ], [u]) et k05 ([ɛ], [e]) sont des **timbres concurrents d'un même trait, à compter une seule fois**. Un seul vaut 1, sauf alternance (Maury) ; tous à 0 : [a] conservé ou autre timbre plein. Un changement de timbre sans réduction ne donne pas c01a = 1. Seul c01b (chute de [ə]) est subordonné à c01a.

## Choix d'application, validés par Sami le 29/12/2026
1. **Aire ou canton** : « bas-limousin », « haut-limousin » ou « canton de » ne sont pas codés, même si l'auteur est catégorique. Exemple : l11 n'a que des 0.
2. **« Les deux »**, `1/0`, validé par Sami le 29/12/2026 : une même source atteste les deux résultats au point, en alternance libre, ou selon les mots si chaque résultat apparaît dans **au moins deux mots** donnés pour ce lieu (Latour-de-France, c01a et v03). Distinct de la case vide. Compte des mots en note. **Égalité un mot contre un mot** : aussi `1/0`, avec « un mot de chaque côté » en note (Cubières et Mouthoumet, f014). Ne s'applique pas à un mot isolé face à une majorité (règle 3), à une forme que l'auteur dit empruntée ou refaite (non comptée), à un contexte phonétique régulier (règle 4), ni à deux sources ou deux états de langue en désaccord (une ligne chacun). Remplace les deux lignes 1 et 0 ; anciens cas à convertir après accord de Sami. Poids dans le calcul : à décider à l'analyse. La matrice de l'étude n'a pas cette modalité.
3. **Exceptions lexicales ou réalisation non constante** : valeur majoritaire selon l'auteur, exception en note, sauf si la règle 2 s'applique (Nontron l06 et f058, gardés par Sami malgré deux exceptions, Limoges l08).
4. **Contexte partiel** : 1, contexte en note (Piégut l07, devant [y] seulement).
5. **Forme connue par la graphie seule** : admise si la graphie note la différence en cause, avec « d'après la graphie » en note (Chamberet l06, l10, l11). C'est une exception à la règle 5 ci-dessus, validée, l06 compris.
6. **Localisation approximative** : codée à la commune citée, formule de l'auteur en note (« du côté de Piégut »).
7. **Parler d'un seul locuteur** : codé à sa commune, locuteur en note (Chamberet, Delpastre).
8. **« Sans objet »** n'est pas écrit dans `etudes_zone.csv` : il se déduit du parent. À calculer lors de la fusion.

## Ajouté par Claude le 29/12/2026, à valider
1. **Statut « proposé par Claude, à revoir »** : valeur codée sans confirmation. Le filtrer suffit à revenir aux valeurs confirmées.
2. **Nouveaux codes** : a01c, a01d, a10 à a14 (`auvergnat.md`, F et G) ; v, g, k, p, o, i (`autres_zones.md`). Subordonnés : g01 à f022, o01 à f035, i01 à f033.
3. **Homonymes** : précision entre parenthèses (Dompierre (Fribourg), Roche (Vaud)).
4. **Variation selon le mot dans un groupe de contextes** : valeur majoritaire, détail en note, sauf si la règle « les deux » s'applique (f038 dans 19 communes du Calvados, `1/0`).
5. **p01** : -V- intervocalique seulement, B et P latins devenus [v] compris ; V- initial non compté. Validé par Sami avec Gilliéron.

## Ajouté par Claude le 31/12/2026, à valider

- COSER, f042, f063, f064 et f101 : on compte les emplois, pas les mots. `1/0` si le résultat minoritaire a au moins deux emplois et 10 % du total.
- f058 en Italie : -n- maintenu devant une voyelle finale (*bene*) = 0.
- Textes wallons en rifondou (orthographe commune : *foirt, bijhe, voyaedjeu*) : écartés s'ils ont au moins trois de ces formes, la graphie ne dit pas la prononciation du lieu (cas 300).
- f042 : un participe (*a soufflè*) n'est pas un infinitif, il faut une préposition et un verbe devant.
- f007 : un mot en EX- (*escalfar, eschaurat*) garde la valeur 1, « à sourcer » en note (Sami, cas 301).
- **Validé par Sami le 31/12/2026** (lot 282-301) : un mot d'allure française ou italienne compte dans le 1/0 comme forme endogène, sauf si l'auteur le dit emprunté (cas 282). [ʉ] vaut 1 pour f033, timbre en note (290). [kç] se code comme [kj] (287). Désaccord avec l'étude : garder les deux valeurs (286). États datés : une ligne par date (288). f003 = 1, et non 1/0, si [k] ne reste qu'avant l'accent (296). CT latin : [ts], [tθ] valent [tʃ] ; [lE] donne f060 = 0 ; [nE], [nœ] donnent f060 vide (298).
- **Traits créés** (285) : r01 MB > [m] et r02 ND > [n], subordonnés à f116 ; r03 NN > [ɲ], à part ; r04 « ne » maintenu, subordonné à f091, sans objet si f091 = 0. Codés par `coser.py`, `cod.py` et `negation.py`.
- f059 en catalan : *fet, llet, vuit* = 1, le [e] ou le [j] venant du yod, comme pour « lait » [lɛ] dans les Alpes.

## Où est quoi
- `data/brut/etudes_zone.csv` : une ligne par valeur, colonnes lieu, trait, valeur, source avec page, statut, note.
- Abréviations des sources (C76, L, Q21, etc.) : en tête de la fiche de zone et dans `bibliographie.md`.
- ALF : lectures dans `data/produit/alf/`, non versées dans `etudes_zone.csv`.

## Relevé de tous les traits dans les corpus déjà au dossier (31/12/2026)

Demandé par Sami. Relevé mot par mot dans chaque texte localisé, rien n'est déduit de l'aire. Tout est « à revoir ». 8054 valeurs, surtout f033, f051, c01a / v03 / k05 et une trentaine de traits de morphologie et de lexique.

- **Laissé vide exprès** : graphie classique de l'occitan pour f033 et c01a (u et -a ne prouvent pas le son), [y] dans Papanti (aucun ü dans le texte numérisé), -a final du Sud écrit -a, -a corse et catalan, f051 en Corse (t, p, c écrits, parfois sonores), prétérits f079 à f081, f070 hors COSER, f086, f093, f100.
- **Choix à connaître** : « arrivare » ne compte pas pour f051 en Italie ; -e écrit de l'oïl compte c01a = 1, sans dire [ə] ou zéro ; « dins, dans, dedins » = f072, « hens, laguens, intu, nta » = f071 ; f085 d'après commencer et renoncer seulement ; f102 vide en graphie classique quand se est écrit.
- **Écarts avec l'étude à regarder** : f129 à Lecce, Gizzeria (nu cristianu, étude 0) ; f071 à Najac (dins, étude 1 pour f071 et f072) ; f110 à Naples (mpellerinaggio dans Papanti, étude 0) ; f051 à Uesca (acalorato, étude 1), non codé car le point est déjà dans l'étude.

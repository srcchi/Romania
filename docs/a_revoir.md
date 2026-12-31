# À revoir par Sami

Travail fait sans Sami dans la nuit du 28 au 29/12/2026. `data/brut/etudes_zone.csv` contient 55279 lignes au 31/12/2026 : 2606 confirmées, **52673 à revoir**, dont 2643 des TPPSR, 7288 de Papanti, 16864 d'atlas (VerbaAlpina), 1041 de Pescarini 2022, 2566 de l'ALPI, 2291 de l'atlas sonore (oïl), 5976 de l'atlas sonore (reste du domaine, AtlR), 675 de Krüger 1914, 221 de Leite de Vasconcellos et de la Revista Lusitana (saisies à la main) et 510 lues sur l'AIS en Sardaigne ajoutées par script. Rien n'est fusionné à la matrice. Pour annuler une source, supprimer ses lignes : la colonne `source` commence par son abréviation.

**Contrôle terminé** : 60 lignes au hasard relues à l'aveugle par Sami sur l'image de la source (`data/brut/controle/`), 58 valeurs conservées. Erreur estimée à 3 %, intervalle de confiance à 95 % de 0,4 à 11,5 %. Le contrôle ne mesure ni les oublis ni les extractions automatiques.

## Prochaine session (consigné le 31/12/2026)

But constant : resserrer le maillage sur toute la Romania. Règle : Claude propose, Sami confirme.

**Sami**
- **Exports attendus**, dans `data/produit/controle/` : 144-163 et 164-183 (à l'aveugle, ne pas ouvrir avant les anciennes pages de `data/produit/cartes/`).
- **Lots 282-301 et 302-311 répondus et appliqués le 31/12/2026.** Contrôle au hasard : 9 accords sur 9, un cas que Sami ne peut pas trancher (305, [nɥi] à Grandpré).
- **Lot 312-326, écoutes de « bien », appliqué le 31/12/2026.** Orale, f058 = 1 : Jalhay, Beauvechain, Grez-Doiceau, Saint-Étienne-de-Mer-Morte, Nieul-le-Dolent, Cherves, Moncoutant, Romans. Nasale sans consonne, f058 = 0, c09a = c09b = 1 : Yvetot, Tôtes, Neufchâteau, Saint-Ghislain. Viroinval, inaudible : retiré. Sivry-Rance et Aubigny : « bien » oral, « chacun » à voyelle nasale, f058 = 1/0 et c09a = 1, confirmés à l'écoute. c09b vide : consonne finale non précisée.
- **À discuter avec Sami, rien n'est appliqué :**
  - 283, Chabrand : tranché en discussion et codé le 31/12/2026. Laissés vides : timbre de -A final à Oulx et Fenestrelle, -r des infinitifs à Embrun et La Condamine.
  - 284, définition de f091. Le codage actuel reste.
  - 293, seuil du COSER : Sami coche « deux mots partout » mais préfère 10 % en remarque. Le seuil de 10 % reste.
  - 294, COSER : Sami veut tout réintégrer et demande la raison de l'exclusion. Les exclusions restent en attendant.
  - 305, [nɥi] et [ni] de la carte NUIT (163 points) : f060 = 0 suppose que [i] vient de [jt]. La question 298 ne les citait pas, ils restent « Claude ».
- **Relevé de tous les traits dans les corpus au dossier (31/12/2026)** : 8054 valeurs à revoir. Choix, vides volontaires et écarts avec l'étude en fin de `codage.md`.
- **À sourcer :** f007 là où seul un mot en EX- le montre (Sami garde 1, cas 301). [lat] « lait » : fait, voir CT latin, à valider.
- **Demandes de Sami :** vue temporelle dans les cartes (cas 288) ; isoglosse par mot pour un même trait, *dos, tres* contre les autres mots, avec d'autres mots candidats (cas 289).
- **F- > [h] > zéro au Val d'Aran (Sami, 31/12/2026), à traiter.** Sami : l'aranais a le degré zéro, la carte ne le montre pas. État du dossier, rien n'est changé :
  - Un seul point aranais, Vielha, et il vient de l'étude : f010 = 1, f011 = 0. La carte « F latin à l'initiale » l'affiche donc [h]. La matrice de l'étude ne se modifie pas : une valeur divergente s'ajoute à côté, avec sa source.
  - Le texte de l'atlas sonore à Vielha ne tranche pas : à l'initiale, seulement *fòrt* et *fòrça*, avec [f] ; aucun mot en h-. Il n'a pas été relevé pour ce trait.
  - Bagnères-de-Luchon, juste au nord, est codé f010 = 0 d'après le seul *fòrt*. *fòrt* et *fòrça* peuvent garder [f] là où *hèr*, *hilh*, *hònt* ont [h] ou zéro : reprendre les points gascons codés sur ces seuls mots (Luchon, Bordeaux, Casteljaloux, Gimat, Verdelais), et Artiguemy, `1/0`, que la carte fusionnée affiche [f].
  - À chercher : une source localisée village par village, avec la date. De mémoire et à vérifier, [h] se maintiendrait à Bausen et Canejan et serait tombé ailleurs. Pistes : Coromines, *El parlar de la Vall d'Aran* ; ALF ; atlas de la Gascogne (ALG) ; atlas catalans.
- **Méthode de calcul des isoglosses, à choisir avec Sami (31/12/2026).** Aujourd'hui (`src/carte.py`, `surface` et `isoglosse`) : moyenne des valeurs 0, ½, 1 pondérée par l'inverse de la distance puissance 4, lissée sur 8 km, maille de 5 km, ligne à 0,5 ; pleine à moins de 30 km des deux camps, tirets jusqu'à 90, tirets fins jusqu'à 250. À discuter :
  - tous les points pèsent autant, quels que soient la source, la date, le nombre de mots et le statut (étude, confirmé, à revoir) ;
  - un point isolé crée un îlot, une zone dense l'emporte sur une zone clairsemée ;
  - `1/0` vaut ½, donc attire la ligne au lieu de marquer une zone de transition ;
  - le relief et les frontières ne comptent pas ;
  - les changements à étapes ([f], [h], zéro) sont tracés trait par trait ;
  - une isoglosse par mot, déjà demandée (cas 289), changerait aussi le calcul.
- Le lot 282-301 remplace 107-124, 184-185, 186-197, 198-212, 213-216, 217-228, 229-242, 243-256, 257-263, 264-271, 272-277, 278-281 et `intitules` : inutile de les remplir. Si l'un d'eux est exporté quand même, ses réponses priment.
- Cas de lecture relus une seconde fois par Claude : `data/brut/controle/revu_deux_fois.csv`. Statut « revu deux fois par Claude », qui n'est **pas** « confirmé par Sami » : la colonne `statut` de `etudes_zone.csv` ne change pas. Les deux lectures ont le même lecteur, une erreur systématique peut passer. Le tirage 302-311 (valeurs dans `tirage_revu.csv`) ne couvre ni Krüger, faute de scan, ni le Portugal, ni Chabrand.
- f003 `1/0` ou 1 selon l'accent : posé dans le lot 257-263, cas 263. Trois points AIS sur 18 suivent la règle accentuelle, les 15 autres non.
- « dataset NEG ALL withTYPES.csv », à la racine, est identique à `data/brut/negation/pescarini_2022.csv` : peut être supprimé.

**Claude, dans l'ordre**
1. Appliquer les exports arrivés.
2. Lot HTML 257-263 : **préparé le 31/12/2026**, réponses attendues. Rien n'est appliqué.
3. Adam 1881 : **codé le 31/12/2026**, réponses au lot 264-271 attendues.
4. CT latin en France : carte ALF 746 LAIT **lue le 31/12/2026**, réponses au lot 272-277 attendues. Carte 929 TOUTE LA NUIT **lue le 31/12/2026**, lot 278-281. Pour départager f060 en Provence et en Limousin, il faut un mot où CT est resté entre voyelles : LA MAIN DROITE (ALF 427 A et B).
5. Pluriel (f096) en France et au Portugal, puis les autres manques listés dans `priorites.md`.
6. Guerlin 1899, f056, sur image.

## Liste plus ancienne (état au 29/12/2026)

Règle : Claude propose, Sami confirme avant toute modification de valeur.

**À faire par Claude, dans l'ordre**
1. Application rétrospective de `1/0` : **fait le 30/12/2026** (lots 61-82 et 61-82_bis).
2. Valeurs fondées sur une formule collective : liste dressée le 30/12/2026, **fait le 30/12/2026** pour Chabrand (lots 83-87 et 83-87_bis).
3. Relire ce qui reste de sources entamées : Chabrand, Villard-Saint-Pancrace et les 17 valeurs du Queyras propres à une commune (p. 9). Fleischer et Saxon f044 : faits.
4. Lots 144-163 (Papanti) et 164-183 (atlas VerbaAlpina), 20 valeurs au hasard chacun, à l'aveugle : exports attendus de Sami. À décider : f003 en Surselva, `1/0` ou 1 (contexte accentuel). Contrôle par échantillon des TPPSR à préparer. Relire les 1824 valeurs plus anciennes à revoir, surtout Adam (357), Schädel 1903 (296), TPPSR (248), Dauzat 1938 (229), Guerlin (187). Traits à signe fin à lire sur image, pas dans le texte numérisé.
   Lot 184-185 : définition de f091 et trait subordonné « ne maintenu », à trancher. Lot 186-197 : lectures des douze cartes sardes, à valider. Lot 198-212 : quinze mots ou titres du sud et de la Sicile, à valider. Lot 213-216 : Palerme, San Fratello, Alghero, article salat de l'Empordà, à trancher.
   Lot 217-228 : douze textes d'oïl de l'atlas sonore. Lot 229-242 : trois villages de Krüger, cinq villages portugais ou frontaliers, et six questions : -S final variable en Estrémadure, ü portugais pour f033 (deux cas), á > é à Avis, -S final à Cabanas de Tavira, possessif sõu à Chaves.
   Hors lot, à savoir : f125 (métathèse de re-) sort 1 à Dour et Labaroche où l'étude met 0, f124 et f133 sortent 0 où l'étude met 1. Le texte ne donne qu'un mot, la règle est peut-être plus large que celle de l'étude.
5. Recouper Châteauneuf-sur-Isère (f058) avec Bouvier 1976, à récupérer (section 7).
6. Plus tard : homonymes (section 4), zones vides (section 6), puis fusion dans la matrice. La pondération des traits est l'étape 2, à ne pas anticiper. Les points de transition restent dans l'échantillon, décision de Sami.

**À décider par Sami**
- Licence du dépôt GitHub, aujourd'hui public et sans licence.
- Prénoms de Garnier et Morin, manquants dans `BIBLIOGRAPHIE.md`.
- Copie de sauvegarde hors GitHub des PDF et de `data/brut/controle/extraits/`, exclus du dépôt.
- Nouveau tirage de contrôle ou non, voir ci-dessous.

## 1. Décisions à prendre d'abord
1. **f003 en Italie.** L'étude met f003 = 1 à Milan, Lugano et Bologne, où CA latin reste [k]. Son exemple est *chacun* : elle code sans doute l'emprunt *ciascun*. J'ai codé 0 à Turin, Gênes, Modène, Chiavenna, Portogruaro, etc. À la fusion, les deux codages ne seront pas comparables. Garder notre lecture et le signaler, ou laisser f003 vide en Italie ?
   - **Sami :** est-ce que le « cia » représente un tch du coup ? C'est une graphie italienne, c'est acceptable.
   - **Claude :** oui, *ciascun* a [tʃ], le *i* est purement graphique. Compris comme : les 1 de l'étude restent, nos 0 aussi, avec un signalement à la fusion.
2. **f093.** L'intitulé dit Ŏ tonique, l'exemple est *voyageur*, et l'étude met 0 à Milan, où Ŏ donne [œ]. J'ai laissé f093 vide et créé i04. D'accord ?
   - **Sami :** si i04 est [œ] c'est ok.
   - **Claude :** oui, sauf La Spezia, codée 1 alors que la source donne un stade ultérieur [e]. **Réglé**, ligne retirée.
3. **f012 à Rodez.** Codé 1 (*cuors, puorc*), mais l'étude met 0 à Najac, tout proche. Portée du trait à préciser.
   - **Sami :** ok. **Réglé**, 1 conservé.
4. **f038 avec CL et PL différents.** Dans le Piémont, PL > [pj] mais CL > [tʃ]. J'ai codé f038 = 1 et laissé f040 vide.
   - **Sami :** alors il faut peut-être écrire une modalité différente pour PL et pour CL ?
   - **Claude :** oui. À Milan, Lugano et Corio, l'étude met f038 = 1 et f040 = 0 : son exemple est PLUS, elle code donc PL. Proposition : f036 à f041 réservés à PL, nouveau code i05, CL > [tʃ]. i05 = 1 à Acqui, Bistagno, Moncalvo, Mondovì, Torino, Saluzzo, Modena, Chiavenna, Portogruaro, et aux 12 points où CL et PL donnent tous deux [tʃ] (f040 = 1, Tenda à Ormea). En Lorraine, f038 repose désormais sur PL, BL (Adam p. 18-19), 0 à Lay-Saint-Remy, validé par Sami le 29/12/2026. **Validé et codé.** Le 29/12/2026, Sami a fait retirer i05 à Acqui, Bistagno, Moncalvo, Mondovì, Torino et Saluzzo : déduit de l'aire (Schädel p. 40), aucun mot en CL cité.
5. **Nouveaux codes** v, g, k, p, o, i : 31 traits (`autres_zones.md`). Certains sont à peine attestés (v01, v04, v05) : garder, fusionner ou supprimer ?
   - **Sami :** on garde pour l'instant, on verra dans un second temps. **Réglé.**

## 2. Divergences avec l'étude
Huit cases seulement sont comparables, deux divergent :
- **El Vendrell, f053** : 1 dans l'étude, 0 chez Griera (1919), qui note [v] conservé. Écart de date possible.
  - **Sami :** potentiellement écart de date, ou bien écart de réalisation du locuteur enregistré dans l'atlas du LISN. On ne sait pas comment les locuteurs sont identifiés à leur parler : quelqu'un qui a grandi dans le département d'à côté, mais qui est enregistré dans le village où il habite, sera probablement noté comme parlant la variante de ce village et non de son village d'origine.
- **Saint-Pardoux, f108** : 0 dans l'étude, 1 chez Dauzat 1938. Ce n'est sans doute pas la même commune, homonyme à lever.
  - **Sami :** idem.

## 3. Valeurs fragiles, par zone
**Auvergnat**
- Vebret : enquête sommaire selon son auteur. Valeurs reprises de Petiot 1908 à travers Dauzat.
- Riom (CA) vide ; a07 réduit à SUDARE ; a03 = 0 peut-être régressif ; Orsonnette, *pala* ou *pava* ; Bourg-Lastic, [tʃ] et [ts].
- a06 = 1 à Montaigut-le-Blanc et Champeix, alors que f008 y est vide.
- Localités identifiées par supposition : Saint-Georges, Le Vernet, Saint-Maurice, Glaine-Montaigut, Aubusson, Dauzat-sur-Vodable, Villeneuve, Solignat.

**Vivaro-alpin**
- Queyras : traits donnés pour la vallée, étendus aux sept communes. C'est contraire à ta règle sur les aires si tu ne juges pas l'auteur assez précis.
- « Briançon », « Barcelonnette », « Embrun » : environs ou vallée. Villard-Saint-Pancrace : identification supposée de « Grand-Villard ».
- Die et Gilhoc : d'après la graphie. l01 à Die et Aiguilles avec nasale maintenue.

**Languedocien**
- Salow : valeurs données par groupes de villages, attribuées à chaque village du groupe (1168 lignes). **Réglé**, tout validé par Sami le 29/12/2026 : Salow a enquêté dans chacun des 60 villages et numérote les exceptions (p. 9-11). Scan contrôlé pour le -A final et f014 (archive.org, IA41544727_0001) : le texte numérisé confondait [ə] et [ɔ]. Latour-de-France passe à c01a = 1, Maury alterne, f014 est codé en languedocien. Les autres sources lues en texte numérisé peuvent cacher la même confusion.
- Rodez : valeurs décrites pour l'arrondissement ; l01 = 1 y désigne [ɔ] oral.

**Gascon**
- Fleischer dépend de l'ALF : ne pas le compter en plus de l'ALF. f057 et g05 varient selon le mot.

**Catalan**
- k05 : notation peu claire. c01a = 1 à La Vila Joiosa et Vinaròs, de seconde main.
- f058 = 0 en Ribagorce : castillanisme possible. f135 : dit récent par l'auteur.
- Parler apitxat étendu à des communes limites.

**Francoprovençal**
- Genève, Commugny, Saint-Martin-de-la-Porte : [s] ou [θ] à lire sur l'image, donc f136 en suspens.
- Neuchâtel et Jura : [tɕ] ou [tʃ], codés de la même façon.
  - **Sami :** est-ce un problème ? Peut-être, non ?
  - **Claude :** non pour f003, c02a et c02b, qui ont la même valeur dans les deux cas. La différence serait perdue seulement si on voulait un trait [tɕ] / [tʃ]. La note garde les deux lectures.

**Oïl**
- Calvados : extraction automatique, contrôlée par sondage sur trois communes. f003 d'après *cloche*, f032 d'après *glace*.
- Lorraine : graphies de correspondants. Le « ch » est lu [ʃ], le « hh » [χ]. « cht » à Mandray reste à interpréter.

**Italie du Nord et rhéto-roman**
- i04 vaut surtout devant palatale (*nocte*). f031 à Gênes d'après *quasi*, peu populaire.
- Elva, Acceglio, Castelmagno, Sampeyre : formes de Biondelli, XIXe siècle. Ces points sont occitans, ils devraient passer dans la zone vivaro-alpine.
- f145 = 0 à Modène : géminées notées par Bertoni, mais Schädel les tient ailleurs pour graphiques. L'étude met 1 à Bologne.
- Savognin i01 : stade [ek] ou [ej] rattaché à [i].
  - **Sami :** comment ça ?
  - **Claude :** Gartner y donne *dekr* pour DURU. U y serait passé à [y], puis [i], et aurait ensuite suivi le sort de Ī : diphtongaison [ej], puis durcissement du yod en [k], [ek]. i01 = 1 code l'étape [i], reconstruite, pas la forme de surface. **Réglé**, 1 gardé avec « [i] reconstruit » en note. Forme lue dans un texte numérisé, à vérifier sur l'image p. 20.

## 4. Homonymes à lever avant la fusion
Saint-Pardoux, Rochefort, Latour, Chambon, Champs, Beauregard, Neuville, Saint-Hilaire, Saint-Romain, Saint-Clément, Court, Lens, Cambrils, Viure, Molines, Fosse, Celles, Serres, Bures, Dampierre, Landes.
Déjà distingués : Auzat (Puy-de-Dôme) et Auzat (Ariège), point ALF 791, Dompierre, Dompierre (Fribourg), Dompierre (Vosges), Roche (Vaud), Saint-Martin (Gers), Saint-Martin (Valais).

## 5. Restes des séances précédentes
- Imparfait d'Éguzon vide ; l15 à Chamberet vide ; l08b à écouter chez Delpastre ; carte ALF 0823 de côté.

- Châteauneuf-sur-Isère, f058 : 1 et 0, Morin se contredit entre texte et tableau. Provisoire, jugé problématique par Sami. À recouper avec Bouvier 1976.

## 6. Zones encore vides ou presque
Provençal rhodanien et maritime, languedocien hors Rodez et Corbières, aragonais hors Franja, Savoie, Dauphiné et Val d'Aoste, picard, champenois, bourguignon, Ouest d'oïl, Vénétie, Romagne.

## 7. Documents gratuits à récupérer
Ces sites refusent l'accès automatique, un navigateur suffit. Ordre de priorité :
1. Reçus le 29/12/2026 : Garnier (article et thèse), Roux 2020 (tel-03264341, sur l'Auvergne et non l'Ardèche), Morin 2016. Traits validés et codés (`vivarais_drome.md`)
2. Bouvier 1976, *Les parlers provençaux de la Drôme* : source de Morin et de Garnier, accès libre à vérifier
3. Tomás Arias, aragonais, gascon, catalan : https://www.tesisenred.net/handle/10803/401328
4. Bouvier 1966, RLiR 30, p. 122-133, sur e-periodica.ch
5. Briançonnais : https://hal-ephe.archives-ouvertes.fr/hal-01296784/document
6. Chantemerle-les-Blés : https://www.shs-conferences.org/articles/shsconf/pdf/2014/05/shsconf_cmlf14_01022.pdf
7. Del Giudice, niçois, sur HAL : hal-03137348, hal-03137350, hal-03137355
8. Benincà et Haiman, *The Rhaeto-Romance Languages* : https://library.oapen.org/handle/20.500.12657/24085
9. Russo et Premat, voyelles finales, sur HAL : halshs-03188567
10. Sur archive.org, erreurs de serveur cette nuit : Umphrey, *The Aragonese Dialect* (`aragonesedialect00umphuoft`) ; Butlletí de Dialectologia Catalana, premiers volumes (`boletndedialec1113instuoft`) ; Grammont, *Le patois de la Franche-Montagne* (`lepatoisdelafran00gramuoft`)
11. Pertinence à vérifier, je n'ai pas pu les ouvrir : https://hal.archives-ouvertes.fr/hal-02556909/document ; https://core.ac.uk/download/223789421.pdf ; https://www.ddl.cnrs.fr/fulltext/Amaro/Amaro_2014_these.pdf

## Modalité « les deux » : application rétrospective (29/12/2026)

Appliqué après accord de Sami : Latour-de-France, Maury, Vingrau, Cassagnes, Périllos (c01a, v03) ; Cubières et Mouthoumet (f014, un mot contre un mot) ; f038 retiré à Audrieu, Bréville, Bucéels, Mathieu, Saint-Contest, Tilly-sur-Seulles (preuve sur CL, GL seulement).

- **Calvados, f038, relu sur scan (Gue99 p. 45-67), passé à `1/0` après accord de Sami.** Mots distincts en [Cj] / [Cʎ], formes dites francisées ou influencées exclues : Anctoville 8/15, Brémoy 9/4, Caumont 14/2, Colombières 10/10, Cormolain 13/9, Feuguerolles-sur-Seulles 8/3, Grimbosq 17/3, Livry 9/14, Longraye 6/11, Maisons 4/14, Monfréville 19/2, Orbois 7/3, Rully 2/4, Saint-Denis-Maisoncelles 5/18, Saint-Georges-d'Aunay 9/10, Saint-Martin-des-Besaces 18/12, Torteval 14/7, Tracy-sur-Mer 7/14, Villers-Bocage 2/11. Marges coupées sur le scan (p. 50, 54, 56, 60, 63, 64) : comptes minimaux.
- **Fleischer, f057 et g05**, relu sur scan et confirmé : aucun `1/0`, 29 valeurs ajoutées, mots cités en note. Ses autres traits ne sont pas relus.
- **Gilliéron 1881**, relu sur scan et appliqué après accord de Sami : p01 `1/0` à Vex, Verbier, Lourtier, 0 ajouté à Mase, Saint-Martin, Vernamiège, Évolène, Orsières (moins sûrs) ; f044 `1/0` à Lourtier et Verbier ; p02 et p03 confirmés. Lecture supposée : les pointillés du tableau p. 22 valent *v* conservé. Planches en couleur non consultées.
- **M16, C76, R20, GrRo k11, Aramits g01, Chamberet c02b** : relus le 30/12/2026, propositions ci-dessous.

### Dernières sources relues le 30/12/2026 : propositions du lot 61-82, tranchées par Sami

Relu : M16 p. 220-227, 238-239, 248-250, 257-258 sur image, annexe 4 (p. 514-527) dans le texte du PDF ; GrRo p. 39-40 sur scan ; C76, R20, L, Le80, Gil81 dans le texte seulement.

**Réponses de Sami, appliquées le 30/12/2026.** Tout est suivi, sauf Châteauneuf-sur-Isère f060, mis à `1/0`. Nontron : f008 `1/0`, f058 reste 1, l06 reste 0. Lot 61-82_bis : Chilhac a03 `1/0`, Saint-Nazaire-en-Royans c01a et v03 `1/0`.
- **Anneyron, [ə] maintenu ou non :** Morin n'explique pas le maintien, elle parle de « polymorphisme » (p. 224-225). Aucun contexte consonantique régulier : *feuille* [fØjə] / *abeille* [aˈbɛj], *lièvre* [ljɛrə] / *chèvre* [ʃjɛr], *chouette* [niʃulə] / *poule* [pul]. Dans *chemise*, « le e est à peine audible » (p. 515).
- **Saint-Nazaire-en-Royans, témoins :** F. G. (n° 8) y est né ; son épouse (n° 9) est née à Beauregard-Barret, compétences « très partielles » (p. 218). Les formes en [ɔ] sont toutes dans la colonne de F. G.

**A. À passer en `1/0`** (les deux lignes 1 et 0 deviennent une seule, sauf k11 et c01b à Saint-Martin, où il n'y a qu'une ligne)

| Point | Trait | Preuve | Page |
|---|---|---|---|
| Anneyron | f058 | *lapin, chemin* en [i] et en [ɛ̃] ; *vin* seulement [vɛ̃] | M16 p. 239 |
| Moras (Isère) | f058 | *lapin, chemin* en [i] et en [ɛ̃] ; *vin* seulement [vɛ̃] ; locuteur très partiel | M16 p. 239 |
| Anneyron | c01b | chute : *langue, jambe, cuisse, vache, poule* ; [ə] : *chemise, neige* [plɛvə], *feuille, cheminée* | M16 p. 514-519 |
| Saint-Nazaire-en-Royans | c01b | chute : *épine, avoine, cuite, droite* ; [ə] : *chouette, pluie, neige, feuille* | M16 p. 522-525 |
| Bougé-Chambalud | c01b | chute : *femme, vache* ; [ə] : *chèvre, droite* (*droite* attribué par la position dans le tableau) | M16 p. 226-227, 250 |
| Saint-Martin-en-Vercors | c01b | un mot de chaque côté : *femme* [fɛn], *chèvre* [ˈʃjurə] ; aujourd'hui codé 1 | M16 p. 226 |
| Châteauneuf-de-Galaure | f139 | *manger* [miˈʒe] et [miˈʒa] | M16 p. 220-222 |
| Châteauneuf-sur-Isère | c10 | *ici* [aˈki] et [aˈtʃi] | M16 p. 249 |
| Chilhac | a03 | palatalisé : *degun, begut* ; non palatalisé : *agulhada, gusar, gulha* | R20 p. 471 |
| Chamberet | c02b | [s] : *chantar* ; [ts] : *vacha* ; [(t)s] : *chavau* | L p. 7, 8, 10 |
| Serrallonga | k11 | [u] : *puça, pols, plom, cotó, nou, solc* ; [o] : *llop, joves, roure, flor, ploma, capó*, etc. ; « vacil·lació entre ú i ó » ; aujourd'hui codé 0 | GrRo p. 39-40 |

**B. Un seul mot alterne, les autres mots vont tous du même côté.** Proposé `1/0`, moins sûr
- Anneyron, f139 : *manger* [miˈʒø] et [miˈʒa], mais *coucher, changer, accrocher* en [a] (p. 221-222, 518-519).
- Anneyron, f012 : *pied* [pje], [pi], [pɛ], [pe], mais *lièvre* [ljɛrə], *miel* [mjɑ] (p. 257, 514-517).

**C. À ne pas convertir**
- Aramits, g01 : garder 0 (Luchaire, cité par Lespy), **retirer la ligne 1**. Lespy écrit que *etch* s'entend « dans cette partie du Béarn » : c'est une aire, pas la commune (Le80 p. 76).
- Châteauneuf-sur-Isère, f060 : garder 1, **retirer la ligne 0**. *Droite* et *cuite* en [ts], *faite* [ˈfɛtə] isolé (M16 p. 249).
- Saxon, f044 : garder les deux lignes, ce sont deux générations, donc deux états de langue (Gil81 p. 18). Point 3 de la reprise réglé si Sami est d'accord.
- Châteauneuf-sur-Isère, f058 : toujours en attente de Bouvier 1976.
- Limoges l08 : garder 1, l'auteur dit le changement « plus ordinaire que le maintien » et ne cite aucun mot en [s] (C76 p. 79).
- Nontron l08 : garder 0. [ʒ] dans *meijou, preijou, sireijo* répond à un contexte régulier, le yod transposé (C76 p. 81). Nontron l15, *aigo* / *eigâ* : garder 0, alternance liée à l'accent. Nontron f023, *beû* / *bê* : garder 1, [ɛ] est la réduction de [ɛw].

**D. Nontron, à trancher par Sami.** Chabaneau donne une règle et des exceptions, au moins deux mots de chaque côté. Au sens strict, et comme à Monfréville (19 contre 2), ce serait `1/0` :
- f008 : S tombé (*têto*) ; conservé, parfois changé en [r], dans *espri, juste, jusquo* (p. 78). Ces mots peuvent être savants ou empruntés, Chabaneau ne le dit pas.
- f058 : -N tombé (*fe, be, vezi, mati*) ; voyelle restée nasale dans *ren, seren* (p. 104). La note actuelle « vin, fin possibles selon les mots » est à corriger : Chabaneau donne *fi* pour Nontron et ne garde la nasale après I que dans les emprunts au français.
- l06 : *pial, mial* seulement, contre la règle générale (p. 57).

**E. Valeurs absentes du tableau, trouvées en relisant Morin**
- Saint-Nazaire-en-Royans : un locuteur a [ɔ] final (*fenière* [feˈnɛrɔ], [baˈnardɔ] « lièvre », *corbeau* [ˈgrajɔ]), les autres [ə] ou zéro (p. 521-522). Proposé : c01a `1/0` au lieu de 1, v03 `1/0` à ajouter.
- Saint-Sorlin-en-Valloire : *chèvre* [ʃjɛr], *vache* [vɔʃ]. Proposé : c01a = 1, c01b = 1.
- Montmiral : *vache* [vaʃ], *chèvre* [ˈʃurə]. Proposé : c01a = 1, c01b `1/0`, un mot de chaque côté.
- Un mot isolé, à mettre en note sans changer la valeur : *chèvre* en [ɔ] à Oriol et Clérieux, en [ə] à Saint-Agnan et Châteauneuf-de-Galaure (p. 226). Les formes de ce tableau sont attribuées aux communes par leur ordre.

## Valeurs fondées sur une formule collective (30/12/2026) : propositions, rien n'est appliqué

Lu dans les textes numérisés pour Nicolet, Chabrand et Griera. Pour les autres sources, tri d'après les notes déjà présentes dans le CSV.

**1. Le lieu est nommé dans la formule : garder**
- **Nicolet, 12 lignes** (Antronapiana et Bognanco, § 66-73). L'auteure écrit « in Antr. Tal Bogn. » : les deux points sont nommés à part. « Tal » désigne « la plupart » des villages de la vallée sans Antrona (p. 9), donc aucun village précis : ne jamais s'en servir seul. f042 à Bognanco : le § 73 ne nomme pas le lieu, mais « -ARE [...] in Antr. Tal Bogn. : *andá, maná* » (p. 12) le fait.
- **Nicolet, Tappia, f038** : la note « preuve sur BL seulement » est à compléter, *pyümp* PLUMBU y est donné (p. 76-77).
- **Griera, parler apitxat, 16 lignes** : Gandia, Algar, Sagunt, Olocau nommés comme inclus, Sueca et Cullera comme exclus (GrVa p. 24). Betxí, nommé aussi, n'est pas codé.
- **Griera, k06, 22 lignes** : villages énumérés un par un (GrOc p. 45-46).

**Réponses de Sami sur Chabrand, appliquées le 30/12/2026.** Queyras : 81 lignes gardées, sept points indépendants. f078 = 1 ajouté aux cinq autres communes. Briançon : 9 lignes gardées, formule en note. Restent à revoir au Queyras les 17 valeurs relevées commune par commune (p. 9), non posés dans le lot.
- **Barcelonnette et Embrun, rien n'est retiré :** la réponse cochée (« retirer ») et la remarque (« on peut déduire ») se contredisaient. **Réglé** (lot 83-87_bis) : les dix valeurs de Barcelonnette passent à La Condamine-Châtelard, avec f078 = 0 (Sami : langue pro-drop, les pronoms de la p. 7 existent sans être obligatoires) ; Embrun gardé d'après le texte p. 157 ; Briançon f042 reste 1.
- **Textes manqués à la première lecture :** Chabrand p. 150-159. Proverbes de Briançon, paraboles d'Oulx, du Pragelas (Fenestrelle), du Monêtier, d'Embrun, de la vallée de Barcelonnette (traduite par le curé de la Condamine). Ils nomment presque tous un lieu : Oulx, Fenestrelle et Le Monêtier peuvent devenir des points, à proposer à Sami.
- **Recoupement possible :** l'ALF a un point à Aiguilles (981), Guillestre (980), Barcelonnette (889) et Chorges (879).

**2. Chabrand, Queyras : 81 lignes, tranché.** L'énoncé vaut pour le Queyras, soit le canton d'Aiguilles, dont les sept communes sont nommées p. 4. C'est contraire à la règle sur les cantons. En faveur du maintien : l'auteur signale les écarts commune par commune (Arvieux, Ristolas, Aiguilles, Château-Ville-Vieille). Proposé : garder, formule en note.
- f078 à Molines et Saint-Véran : 0 confirmé, les deux communes sont nommées dans la grammaire (p. 17). « Dans les autres communes, au contraire », le pronom est exprimé : f078 = 1 pourrait être ajouté aux cinq autres. Mais la p. 7 dit que le Queyras conjugue « généralement sans le pronom » : les deux passages se contredisent.

**3. Chabrand, vallées et environs : 20 lignes à retirer**, sauf si Sami applique la règle de la localisation approximative
- Barcelonnette, 10 lignes : « la vallée de Barcelonnette ».
- Embrun, 6 lignes : « l'Embrunais ».
- Briançon, 4 lignes sur 9 : f008 (« environs de Briançon »), f078 (« le Briançonnais »), v03 et c01a (aucune forme de singulier donnée pour Briançon). Garder f025, f042, f063, v02 et c05 : « à Briançon », avec formes (p. 6-7).

**4. Déjà confirmé par Sami, signalé sans proposition de retrait**
- Adam, f038 : 105 communes, « dans toutes les communes », sans forme propre au lieu.
- Schädel, i05 : 11 points nommés dans l'aire, exemples en PL seulement. Six autres points ont été retirés pour une raison voisine.
- Dauzat 1938, c02b : 8 communes limites, côté déduit du texte.
- Gilliéron, p01 : 5 villages, « recueillis partout ».
- Fleischer, f057 : 3 points nommés par leur région (Benauge, Pays de Buch, Bordelais).

## Fleischer, traits restants, relus sur scan le 30/12/2026, tranchés par Sami et appliqués (lot 88-92)

- **f058, erreur de Claude** : 24 points codés 1, alors qu'une voyelle finale nasale ou demi-nasale vaut 0 (`croissant.md`, E). Proposé : 0 à neuf points, `1/0` à trois, 1 confirmé à douze (p. 62). À ajouter : 0 à Bagnères-de-Luchon, [ŋ] (p. 63). **Appliqué**, avec `1/0` aussi à Aas, Castillon, Le Mas-d'Azil et Moissac, choix de Sami : plusieurs formes orales, une nasale. Formes de chaque point en note. c09a et c09b sont laissés vides aux sept points `1/0`.
- **g04** : à ajouter à Aas, Aureilhan, Artix, Saint-Gaudens et Tramezaïgues (p. 121-122). **Ajouté.**
- **g03** (8 points), **g06** (10 points), **f022 et g01** (7 points) : valeurs retrouvées sur scan. Encore « à revoir », non posées dans le lot. Note corrigée pour f022 et g01 à Aas, Luchon et Castillon : [tʃ] et [tʃj], pas [tj].

## Lot HTML en attente (30/12/2026) : textes de Chabrand, p. 150-160

`data/produit/controle/relecture_107-124.html` : 137 valeurs nettes en six cas (nouveaux points Oulx, Fenestrelle, Le Monêtier-les-Bains ; compléments à Briançon, Embrun, La Condamine-Châtelard), puis douze points douteux. Rien n'est codé avant la réponse. Avant d'appliquer : élargir l'emprise de `ChR77` à l'Italie dans `src/maillage.py` (Oulx, Fenestrelle).

## Vu sur les cartes des grandes isoglosses (romania.html)

- **Modène, f145 = 0** (Bert05, proposé par Claude) : crée seul une boucle de géminées au nord de La Spezia-Rimini. La note dit déjà que les géminées sont peut-être graphiques. À vider ou à confirmer sur la page.
- **Valeurs isolées de l'étude**, à ne pas modifier : Badia f051 = 0, Montsauche f078 = 0.

## CA latin, lot 125-140, réponses de Sami appliquées le 30/12/2026

- **Cas 141 à 143, répondus et appliqués :** formes palatalisées de *chat* = 1, [f] de Lanslebourg compris ; points sans forme nette laissés vides ; Normandie, îles et pays de Bray (29 points, *chat* [k], *chanter* [ʃ]) = `1/0`, un mot de chaque côté.
- **ALF 250 *chat* :** `data/produit/alf/0250_f003_relecture.csv`. Toutes les formes sont validées. Sans forme : 40, 57, 75, 76, 872, 918.
- **Saint-Pol (284), Vélines (634) :** `1/0`, un mot de chaque côté.
- **Guerlin :** 22 valeurs 1 retirées, *klyoch* étant « la forme francisée ou relevant du territoire où c + a > ch » (p. 35) ; 20 communes en [k] ajoutées à 0 (p. 35 et 41).
- **Atlas :** 70 formes validées, `data/brut/atlas_lus.csv`. Milan, Lugano, Bologne : deux valeurs gardées, étude 1, atlas 0.
- **[kj] :** Vélu, Roeux f003 = 0, c10 = 1 ; Wavre, Godarville f003 = 1, c10 vide, c02a et c02b vides. Remarque de Sami : [k] + petit e est peut-être la prémisse de [kj].

## Vérification de f003, demandée par Sami (30/12/2026)

Règle de Sami : [k] = 0 ; [tʃ], [ʃ], [ts], [s] = 1 ; [kj] incertain.

- **Trous :** f003 n'existe qu'à 288 lieux sur 838 dans `etudes_zone.csv`, car les autres sources codées n'y donnent pas de mot en CA. Le tri de l'ALF 233 (*chanter*) n'était pas sur la carte. Il y est maintenant, ainsi que 70 formes de l'atlas, `data/brut/controle/propositions_f003.csv`, **non validées**.
- **Contrôle :** 297 valeurs ont un point ALF à moins de 25 km, 18 divergent : 17 de Guerlin (*cloche* [k], *chanter* [ʃ]) et Réville (étude 0, ALF [ʃ]). Vignettes normandes relues, le tri est juste. *Chanter* y est sans doute la forme française : il faut un autre mot, *chat* (ALF 250) ou *vache* (ALF 1349).
- **Étude contredite par l'atlas :** Milan (*cavà, cald*), Lugano (*caminava, cald*), Bologne (*caparèla*) ont [k], l'étude met 1. En gris sur la carte, matrice inchangée.
- **[kj] :** Wavre, Godarville, Vélu, Roeux en gris. Templeuve, Thieulain et Linselles restent à 0, avec c10 = 1, comme validé.

## Adam 1881, relu le 30/12/2026, lot 93-106 tranché par Sami et appliqué

Pages lues sur scan : 20 à 26, 29 à 38, 313 ; dans le texte numérisé : 27, 28, 309 à 312. Scan : n = p. + 59.

- **Appliqué :** o01 `1/0` aux 30 points du groupe 2 ; o02 corrigé à quatre points, ajouté à 21 points (0), 45 points (1) et 4 points (`1/0`) ; c10 à Thézey, Martincourt, Saales, Saint-Blaise-la-Roche (0), Allain, Affracourt (`1/0`), gardé à 1 à Mandray, Provenchères et Lusse ; f035 et o01 à Circourt-sur-Mouzon, Saint-Amé, Raville, Lay-Saint-Remy ; f003, c02a, c02b à Rupt et Saulxures-sur-Moselotte, sur un seul mot. Notes de Laneuvelotte et Art-sur-Meurthe corrigées.
- **Vide :** o02 à Mazelay (h « guttural », son entre [j] et [ʃ]) ; c02a et c02b à Mandray (graphie « cht »).
- **Cause des erreurs d'o02 :** codé sur les mots isolés des p. 25-27, sans les listes par commune des p. 29 à 38.
- **Conformes à la source :** 318 des 357 valeurs de départ. Elles restent « à revoir » tant que Sami ne les a pas validées. f003, c02a et c02b reposent sur la graphie de correspondants, souvent un seul mot par commune ; o02 à Crévic et Saint-Amé sur un ou deux mots.

## Réanalyse des sources déjà codées (31/12/2026)

Demande de Sami : chercher dans les sources déjà utilisées les autres traits que leurs mots permettent de trancher. 15956 valeurs nouvelles, détail dans `docs/autres_zones.md`. Lot 243-256 à répondre.

- **Trois valeurs « à revoir » changées** avec les nouveaux mots de VerbaAlpina : Nonio f007 (0 devient `1/0`), Bruzolo f008 (`1/0` devient 0), Pontechianale f007 (1 devient `1/0`). Aucune valeur confirmée n'a bougé.
- **Écarts avec l'étude, deux valeurs gardées.** Papanti : f126 et f111 à Naples et Palerme, f116 à Macerata, Treia et Palerme, f019 à Rome, f101 à Valperga et Corio, f012 à Spilimbergo. Fable : 29 écarts pour 839 accords. VerbaAlpina : 24 pour 335.
- **ALPI, f111** : l'étude met 0 à Vilalba, l'ALPI a *o* dans toute la Galice. Article lu dans la transcription orthographique du jeu, pas en API.
- **ALPI, f116 à Grândola** : 1 sur une seule forme, [ɐβɐnunaɾu], isolée au Portugal, peut-être un accident de transcription.
- **ALPI, f012** : *aguardiente* en -iente n'est pas compté en Galice ni au Portugal, castillanisme.
- **ALPI, f056 et f058 non codés** : le tilde y est noté en Galice comme au Portugal, consonne nasale présente. Rien ne permet de trancher.
- **Adam 1881, glossaire comparé** : essai abandonné, le texte numérisé mêle formes et titres. À lire sur image.
- **Encore vides** : f053 au centre et au sud de l'Espagne ; f058 dans le domaine d'oïl et en Italie péninsulaire. Dans Papanti, le *v* écrit ne prouve pas l'absence de bétacisme.

## Audit du 31/12/2026

Contrôle : chaque script a été rejoué dans une copie du projet, puis comparé ligne à ligne. Les valeurs enregistrées correspondent toutes aux règles actuelles, y compris Papanti (7527) et les Tableaux romands (2891).

Corrigé :
- `atlas_oil.py --ecrire` aurait effacé les coordonnées de 302 lieux ajoutés par `fable.py`. Rien n'a été perdu, le cas ne s'était pas produit.
- Écriture des données regroupée dans `src/tppsr.py`, atomique, avec refus si une ligne validée manque ou change.
- COSER, f064 : les noms en *-ado* (*ganado, mercado, soldado*) étaient écartés, mais pas leurs formes en *-ao*. Le compte penchait vers 1. Cinq lieux passent de 1 à `1/0` : Santaella, Puebla de Don Fadrique, Zufre, Alcalá de la Selva, San Mateo de Gállego.
- Les pages de `carte.py` montraient les valeurs des lots 144-163 et 164-183, relus à l'aveugle. Elles sont masquées, comme dans l'application. Si tu as ouvert ces pages avant de répondre, dis-le dans l'export.
- Sassari, point 922 de l'AIS, figurait sous deux noms : un seul maintenant.
- Clés COSER, RL2 à RL26 et Atlas absentes de la bibliographie de l'application.

Reste, sans correction : 61 lieux non localisés, donc absents des cartes (liste donnée par `maillage.py`).

## Second audit du 31/12/2026

Contrôle : les 12 scripts rejoués dans une copie, aucune valeur changée. Une validation simulée de Sami sur six sources est conservée au relancement.

- Une valeur corrigée par Sami n'est plus doublée par celle que le script repropose. Papanti et les Tableaux romands remplacent désormais leurs propres lignes, sauf celles relevées à la main avec la page.
- Waimes, Éghezée et Gouvy : chaque village a maintenant son point (Ovifat, Sourbrodt, Taviers, Hanret, Sterpigny).
- 21 lieux ajoutés mais inutilisés retirés de `lieux_ajoutes.csv`.
- COSER : pluriel en -s (f096) ajouté, 192 valeurs. Le *s* écrit ne dit pas s'il est prononcé.
- `romania.html` et ses 16 cartes détaillées sont de nouveau produites, par `src/romania.py` (demande de Sami, 31/12/2026). Les autres pages HTML de `carte.py` supprimées du code, l'application les remplace. **Perdu avec elles :** la liste des sources divergentes à moins de 3 km. Les 44 anciennes pages restent dans `data/produit/cartes/` : ne pas les ouvrir avant d'avoir rendu les lots 144-163 et 164-183.
- Cartes fusionnées : 29 faits, classés d'après le cours de Lieutard (`priorites.md`).

## CT latin (31/12/2026)

La carte fusionnée « CT latin » donne trois aboutissements : [tt], [jt] et [tʃ]. Elle passe de 546 à 1236 lieux : le COSER, sept lieux catalans (f059 ajouté au Corpus oral dialectal, *fet, llet, vuit*), et environ 500 points qui étaient codés mais non affichés.
- « [t] simple, sans [j] » (236) : Ladin, Frioul, Grisons, type [lat]. La source ne dit pas si [t] vient de [tt].
- Gris (259) : la source exclut [tʃ] sans permettre de choisir entre [tt] et [jt] (Papanti au nord, Suisse romande, Catalogne). Rien n'est déduit de l'aire.
- **France, ALF 746 LAIT** (31/12/2026, lecture de Claude, à revoir, lot 272-277) : 637 points lus sur image, `data/produit/alf/0746_ct_relecture.csv`. 396 avec yod ou ce qui en vient (f059 = 1, f060 = 0), 46 avec affriquée (f060 = 1, dont 16 [ts] et 2 [tθ]), 72 indécidables en [la], [lat], [lɔ], laissés vides, 123 dérivés type *lasé, lafé*, non codés. [E] = timbre non distingué.
  - Contrôle : même aboutissement aux 37 points de l'ALF que VerbaAlpina donne en API pour ce mot, et aux 19 points de l'étude proches d'un point codé. Écarts avec les sources voisines : frontière de Menton, Drôme (mot différent), Trièves, val Pellice.
  - [lat] (628, 713, 715, 717, 720) sourcé par ALF 427 A LA MAIN DROITE : « droite » y est [dretso], [dretsɔ]. CT y donne une affriquée, réduite en finale. f060 = 1 proposé, `0427A_ct_relecture.csv`. La même carte peut départager les points en [la].
  - Divergence de règle : pour [lE] (931, 940), `verbaalpina.py` laisse f060 vide, l'ALF met 0. Cas 272. Si Sami choisit « vide », 272 points changent.
  - Saint-Amour (918) : le gabarit le plaçait dans le Rhône, le numéro est imprimé dans le Jura, entre 927 et 928. Gabarit corrigé. La proposition de la carte 0823 à ce point date d'avant la correction.
- **France, ALF 929 TOUTE LA NUIT** (31/12/2026, lecture de Claude, à revoir, lot 278-281) : 637 points, `data/produit/alf/0929_ct_relecture.csv`. 255 avec yod (f059 = 1, f060 = 0), 35 avec affriquée (f060 = 1), 278 avec voyelle issue du yod mais finale tombée ou réduite (f059 = 1, f060 vide), 38 indécidables, 31 dérivés ou autres mots.
  - f060 vide pour [nE], [nœ], [nɥE] : la voyelle est la même devant [jt] et devant [tʃ]. La carte ne départage donc pas f060 aux 72 points en [la] (un seul, 140), mais y donne f059 à 57.
  - Huit points du Languedoc ont [tʃ], [ts] ou [tθ] dans « lait » et [j] dans « nuit » : 649, 744, 753, 755, 757, 764, 777, 778. Affichés 1/0, cas 279.
  - Ensemble des deux cartes : f059 à 589 points, f060 à 453. Les 23 points de l'étude comparables s'accordent pour f059.
  - VerbaAlpina et la carte LAIT sont une seule et même source à ces 37 points : ne pas les compter deux fois.

## Soumis à Sami dans le lot 257-263, repris dans 282-301 (prochain rang libre : 327)

Cas 257 à 260 ci-dessous, puis 261 (MB et ND, r01 et r02 sous f116), 262 (NN > [ɲ], r03), 263 (f003 et accent).

1. COSER, seuil : `1/0` seulement si le résultat minoritaire fait au moins deux emplois et 10 % du total (f042, f063, f064, f101). C'est une dérogation à la règle des deux mots.
2. COSER, exclusions : Galice, Catalogne, Guipuscoa, Asturies, haut Aragon et ouest léonais, où les témoins répondent en castillan hors de leur parler.
3. f058 en Italie : *-ne* maintenu (*bene, pellegrino*) codé 0.
4. f058 en Wallonie et en Poitou : 1 sur un seul mot, *bé* ou *bié*. Fragile.

## Adam 1881, seconde relecture, codée le 31/12/2026, à revoir (lot 264-271)

387 valeurs, 104 lieux, pages 49-51, 81-82, 157-166 et 170-175 lues sur image. Scan p. 171 et 173 : marge gauche coupée. Seules les communes nommées sont codées.
- **Codés :** f016 = 1, f017 = 0, f111 = 0 (50 lieux) ; f078 = 1 (57) ; f074 = 1 (30) ; f075 = 1 (22, souvent le seul mot « fallait ») ; f079 = 0 (42) et 1 à Bouillonville ; f080 = 0 (43) ; f099 = 1, f097 et f098 = 0 (12) ; f042 = 1 (6).
- **Corrections par rapport à la première liste :** f108 n'est pas 0 dans les vallées de la Moselotte et de la Moselle, car *félè, breulè* ont /E/ sans palatale (cas 266). Le Tholy n'est pas nommé pour l'infinitif, seulement la « vallée de Cleurie » (cas 267). Courbessaux (*quoirir*, QUAERERE) et Ventron (verbe non traduit) écartés de f074.
- **Vides, à trancher :** f108 (266, 267), f081 (270). Vide aussi : f109, aucun participe donné ; f079 et f080 à Ramonchamp, où Adam se contredit ; f076, non étudié.
- **f078** repose sur des paradigmes, pas sur des phrases (cas 265).

**Lieux mal placés, corrigés.** La liste des correspondants d'Adam (p. IX à XVI) donne les noms complets. Rupt, Sainte-Barbe, Ménil, Dombasle, Laneuveville, Manoncourt, Raville, Roville, Saint-Remy, Aboncourt et Châtel tombaient sur un homonyme, jusqu'à 120 km plus loin ; Rehérey, Courbessaux, Ban-sur-Meurthe et Le Longuet (placé à Saint-Nabord) manquaient. Les cartes de Lorraine vues avant cette date sont donc fausses à ces points, valeurs inchangées.
**Même défaut au Portugal.** Les coordonnées de `lieux_ajoutes.csv` ne primaient pas sur un homonyme de GeoNames (`choisir`, `maillage.py`). Douze lieux bougent de moins de 7 km, Atalaia (RL11) de 160 km, vers la place déjà fixée près de Pinhel, à confirmer.

Guerlin 1899 : ses mots ont tous un groupe consonne + L. Seule piste, la voyelle nasale de *gland* et *blanc* (f056), à vérifier sur image : le texte numérisé perd les tildes.

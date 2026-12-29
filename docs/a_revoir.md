# À revoir par Sami

Travail fait sans Sami dans la nuit du 28 au 29/12/2026. `data/brut/etudes_zone.csv` contient 4325 lignes : 2302 confirmées, **2023 à revoir**. Rien n'est fusionné à la matrice. Pour annuler une source, supprimer ses lignes : la colonne `source` commence par son abréviation.

**Contrôle terminé** : 60 lignes au hasard relues à l'aveugle par Sami sur l'image de la source (`data/brut/controle/`), 58 valeurs conservées. Erreur estimée à 3 %, intervalle de confiance à 95 % de 0,4 à 11,5 %. Le contrôle ne mesure ni les oublis ni les extractions automatiques.

## Reprise : ce qu'il reste à faire (état au 29/12/2026)

Règle : Claude propose, Sami confirme avant toute modification de valeur.

**À faire par Claude, dans l'ordre**
1. Finir l'application rétrospective de `1/0` : Morin 2016 (M16, doubles lignes 1 et 0), C76, R20, GrRo k11, Aramits g01, Chamberet c02b.
2. Dresser la liste des valeurs qui reposent sur une formule collective (Nicolet, « Tal »), à valider avant tout retrait.
3. Relire ce qui reste de sources entamées : autres traits de Fleischer ; Saxon f044 (Gil81 p. 18) ; Chabrand (Queyras, Villard-Saint-Pancrace).
4. Relire les 2023 valeurs à revoir, surtout Adam (357), Schädel 1903 (296), TPPSR (248), Dauzat 1938 (229), Guerlin (187). Traits à signe fin à lire sur image, pas dans le texte numérisé.
5. Recouper Châteauneuf-sur-Isère (f058) avec Bouvier 1976, à récupérer (section 7).
6. Plus tard : homonymes (section 4), zones vides (section 6), puis fusion dans la matrice. La pondération des traits est l'étape 2, à ne pas anticiper. Les points de transition restent dans l'échantillon, décision de Sami.

**À décider par Sami**
- Licence du dépôt GitHub, aujourd'hui public et sans licence.
- Prénoms de Garnier, Morin et Lieutard, manquants dans `BIBLIOGRAPHIE.md`.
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
Saint-Pardoux, Rochefort, Latour, Chambon, Champs, Beauregard, Neuville, Saint-Hilaire, Saint-Romain, Saint-Clément, Court, Lens, Cambrils, Viure, Molines, Fosse, Celles, Serres, Dombasle, Saint-Remy, Laneuveville, Ménil, Bures, Dampierre, Landes.
Déjà distingués : Auzat (Puy-de-Dôme) et Auzat (Ariège), point ALF 791, Dompierre, Dompierre (Fribourg), Dompierre (Vosges), Roche (Vaud), Saint-Martin (Gers), Saint-Martin (Valais).

## 5. Restes des séances précédentes
- f003 et c10 pour [kj] à 199, 273, 274 et 291. L'est lorrain offre un parallèle : [kj] y est attesté dans *cœur* (Adam 1881, p. 24).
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
- **Sources à relire** : M16 (doubles lignes 1 et 0), C76, R20, GrRo k11, Aramits g01, Chamberet c02b.

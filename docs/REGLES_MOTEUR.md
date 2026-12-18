# Règles du moteur et règles git

Copie versionnée des règles décidées avec Alexandre, pour qu'elles survivent à la
mémoire de session de Claude et à la machine. Le détail fait foi dans
`video/CATALOGUE.md` et dans le code ; ici, l'essentiel et le pourquoi.

- Rédigé le 19/10/2026, état du dépôt : `683acf4`.
- Règles du moteur décidées du 17 au 19/10/2026.

## Règles du moteur

- **Bars, règle v3-phrase** (`BARS_RULE`, components.py) : la barre 1 monte dès le
  cadre posé ; chaque barre suivante ne monte qu'au début de la phrase qui contient
  son propre déclencheur (alignement réel, `briefs.with_voice`) et atteint sa hauteur
  sur ce mot ; 6 s au plus, sous 0,6 s elle surgit.
  *Pourquoi* : l'anticipation (« v2-anticipation », archivée) faisait monter la
  barre 3 pendant que la voix parlait de la 2 (EP001c, 5:32). La variante « v3 »
  (fin de la phrase précédente) a été essayée et rejetée : avec le plafond de 6 s
  elle ne changeait rien.
  Commits : `e78d1b0`, `bbab096` (catalogue).
- **Mise en avant au milieu de l'intervalle figé** : si l'écran resterait figé plus
  de 4 s entre l'arrivée de la barre g (étiquette + fondu de sa source) et la
  croissance de g+1, la barre g est encadrée au milieu de l'attente, calée sur le
  début du mot le plus proche, et revient à la normale quand g+1 monte. Jamais une
  barre pas encore montée, jamais avant la barre 1 ; en empilées, toute la colonne.
  Alexandre a **refusé la dérogation R6** : corriger la règle plutôt que déroger.
  Commits : `e78d1b0`, `a8c490b` (le cadre n'apparaît plus avant son heure).
- **Source par barre** : overlay ancre `source_g`, sous la catégorie, fondu 0,4 s à
  la fin de la croissance, une fois par source ; remplace la source globale `bas`.
  Commit : `e78d1b0`.
- **Plans de chaîne** `mention` et `ecran_fin` (plans_chaine.py) : sans
  manim_brief ni overlay_texte (refusés au check et au build) ; écran de fin
  prolongé en silence jusqu'à 20 s et animé jusqu'au bout ; zones réservées vidéo
  830×467 centre (1340, 540), abonnement Ø 300 centre (480, 600) ; gabarit
  `build/ecran_fin_zones.png`. Le bouton est un seul objet continu ; son
  enfoncement 0,9 s après « abonnez-vous » est voulu.
  Commits : `300c412`, `98299d2` (catalogue), `3e40004` (bouton continu).
- **Chapitres** (timeline.py) : mention, ouverture et cta forment un seul chapitre ;
  titres lus dans `metadonnees.md` ; le build bloque si le nombre de titres diffère
  ou si un chapitre dure moins de 10 s.
  Commits : `c8ca8dd`, `7ccd316` (catalogue).
- **R6 au moment de figer** (`non_regression.py --valider / --nouvelle-version`) :
  refus au-delà de 4 s figées au calendrier, sauf `--derogation-r6 "motif"` écrite
  dans la version. Chaque version de référence enregistre ses règles
  (`regle_cadre`, `regle_comparaison`, `regle_barres`).
  Commits : `a23c1d9` (R6 mesurée en pixels), `e78d1b0` (`--derogation-r6`).
- **Contrôle bloquant de `make check`** (11/11/2026, `check_nouveaute` dans
  build.py) : refus de tout plan, quel que soit son `type_visuel`, où plus de 4 s
  passent sans rien de nouveau à l'écran, de la première image à la fin de la voix.
  Jugé au calendrier du moteur, sans rendu ; ce qui s'anime hors de l'image ne
  compte pas (quatrième encart `centre`) ; l'argent qui circule compte ; l'écran
  de fin n'est jugé qu'en pixels. Le build, lui, ne refuse pas : il mesure en
  pixels et avertit. *Pourquoi* : l'EP004 rendu le 11/11 comptait 15 plages figées
  (135 s sur 503 s), dont 24 s sur un plan de typographie à 13 encarts.
- **Encarts « centre », règle `v2-zone`** (12/11/2026, `ENCART_RULE` dans
  components.py, placement dans scenes.add_overlays) : un encart ne recouvre jamais
  le graphique. Dès qu'un plan en porte un, la colonne de droite lui est réservée
  (centre x = 4,75, largeur 4,2) et le graphique s'arrête à x = 2,35 : aire de tracé
  de LineChart, Bars et Areas, colonnes de Comparaison, légende, nœuds de Flux
  (resserrés seulement si l'un déborde). Trois emplacements ; le quatrième encart
  prend la place du plus ancien, qui sort en fondu (0,35 s). Un plan sans encart ne
  change pas : les quatre plans validés à l'écran sont identiques au pixel près.
  `v1` (encarts à x = 4,15 par-dessus le graphique, empilés sans limite) est
  archivée. *Pourquoi* : sur l'EP004, les encarts cachaient la dernière jauge ou la
  dernière barre et sa valeur sur 11 plans, et le quatrième sortait de l'image.
- **Libellés de Flux** (12/11/2026) : chaque nom de nœud ou de lien est posé là où
  il ne touche rien (place habituelle, puis autres côtés, puis deux lignes), sans
  changer la taille des lettres. *Pourquoi* : EP004 S13, deux noms superposés.
  Depuis le 14/11/2026 (`_poser_libelle`, scenes.py), le placement respecte
  aussi la marge que `make check` exige d'un script au catalogue actuel :
  0,15 au moins d'un autre libellé et des encarts eux-mêmes (leurs boîtes,
  calculées comme la section « centre » les pose, `_boites_encarts`). Deux
  paliers : une place qui respecte aussi la marge, sinon une place qui au
  moins ne recouvre rien — jamais un recouvrement échangé contre une marge.
  La montée du nom (0,2) n'est pas jugée au placement, qui ignore l'ordre
  d'arrivée : essayée, elle déplaçait « Loyers » sur EP001c S12, que le
  contrôle accepte ; le contrôle en mouvement la juge. *Pourquoi* : le script
  refait de l'EP004 sera écrit contre le catalogue actuel. Effet sur l'EP004
  actuel : S09, S13 et S20 n'ont plus de faute de marge (seuls ces trois
  plans changent) ; reste S22, dont un nom monte sur deux nœuds qui
  apparaissent au même instant, que le contrôle nomme.
- **Contrôle bloquant de placement** (12/11/2026, `check_placement` dans build.py) :
  `make check` refuse tout encart ou libellé qui recouvre un élément, un autre
  encart ou libellé, ou sort de l'image ; jugé sans rendu, sur les boîtes
  englobantes. Sous la règle `v1`, il refuse 23 plans de l'EP004.
- **Ancrage des étiquettes de valeur, règle `v2-ancre`** (12/11/2026, `LABEL_RULE`
  dans components.py) : une étiquette reste collée à son point, de la couleur de sa
  série ; elle n'a de places que tout autour de lui, et le point le plus proche
  d'elle est toujours le sien (ni un autre point, ni la courbe d'une autre série, à
  0,05 près). Sans place libre : trait de rappel court, jamais au-delà de
  `ANCRE_MAX` = 0,60 unité. `make check` le refuse sinon (toutes familles).
  *Pourquoi* : EP004 S04, « 91,7 % » (courbe bleue) se lisait sur la courbe jaune
  et « 100 % » sous l'avant-dernier point — une étiquette lue près d'un autre point
  est un chiffre faux, même si chaque point était tracé à la bonne hauteur
  (vérifié : 0,00 d'écart). `v1` (trois crans d'éloignement sans trait) archivée.
- **LineChart : étiquettes des seuls points nommés** (12/11/2026) : dès qu'un
  `series_k_point_j` est nommé, les autres points ne servent qu'à tracer. Un plan
  sans point nommé (EP001b S09, validé) les marque tous, inchangé, dans la limite
  de 6 étiquettes (`ETIQUETTES_MAX`) : au-delà, `make check` refuse. *Pourquoi* :
  EP004 S10, 40 valeurs superposées.
- **Accolade d'écart** (12/11/2026) : hauteur réelle toujours ; sous 0,35 unité,
  pattes allongées, trait affirmé et avertissement au build.
- **Mention exclue de R6** (12/11/2026, décision d'Alexandre) : ni `make check` ni
  la carte de densité ne comptent le plan `mention` (`densite.EXCLUS_R6`) ; le
  build écrit sa mesure à part, « hors R6 ». La dérive reste à 2 %.
- **Typographie : rotation à trois, emplacements desserrés, marge minimale**
  (12 et 13/11/2026, scenes.add_overlays) : en `typo_cinetique`, trois textes
  `centre` au plus à l'écran, le quatrième remplace le plus ancien, qui sort en
  fondu (0,35 s). Emplacements `TYPO_Y` = 1,66 / −0,39 / −2,44, espacés de 2,05
  et centrés entre le titre et la source (avant : 0,95 / −0,95 / −2,85) ; deux
  textes : ±1,025 ; hauteur d'un texte plafonnée à 1,90. Le contrôle de
  placement s'applique à la typographie, avec une marge minimale de 0,15 unité
  (`MARGE_ENCART`, 20 px en 1080p) entre un texte et un autre texte, un
  libellé ou le bord. Depuis le 13/11/2026 (décision d'Alexandre), la marge
  vaut pour **tous les plans** : encart latéral contre élément du graphique,
  libellé, autre encart ou bord. Refus pour un script écrit contre le
  catalogue actuel (`meta.catalogue_md5`), simple remarque pour un script
  antérieur : EP004 S09 et S20 (encart à moins de 0,15 d'un nom de nœud) sont
  signalés, à corriger quand l'épisode sera refait. `fond_anime` et `broll` : empilement d'avant. *Pourquoi* :
  sur le plan d'essai à six encarts, deux grands textes voisins se touchaient
  presque et le troisième arrivait à 0,04 unité de la source, sans que le
  contrôle le voie. Outils : `video/outils/planche.py` (plan d'essai `.json`),
  `video/outils/identique.py` (comparaison image par image d'un épisode),
  `video/outils/essais/`.
- **Contrôle de placement en mouvement et marge entre libellés** (14/11/2026,
  demande d'Alexandre ; `mouvements` et `collisions` dans build.py) : le plan
  est rejoué sans rendu, chaque animation échantillonnée 12 fois par seconde ;
  un élément en mouvement — qui occupe une place qu'il n'aura plus à la fin de
  son animation — ne doit jamais passer sous un autre ni un autre sous lui,
  dès que l'un des deux est un texte, tant qu'ils sont visibles (20 %
  d'opacité). Toutes les familles. Et deux libellés ne s'approchent pas à
  moins de 0,15 (`MARGE_ENCART`). Refus pour un script au catalogue actuel et
  pour un plan d'essai, remarque pour un script antérieur (EP004 : six
  remarques). *Pourquoi* : sur l'aperçu de Distribution, des points tombaient
  derrière le compteur, et le titre de l'axe était à 0,11 de la source — la
  marge ne valait que pour les encarts, les libellés n'étaient refusés qu'en
  cas de recouvrement. Le nouveau contrôle a aussi trouvé, dans deux plans
  d'essai déjà validés, la valeur d'Erosion qui descendait sur la tranche
  avant son départ et un nom de Cascade à 0,14 de sa source : corrigés (la
  valeur attend la fin du glissement ; source à 0,50 sous le nom).
- **Mise en page avec encarts et sources longues** (15/11/2026, fautes
  trouvées sur le plan v4 de l'EP004, jugé en mode strict) :
  - Grille (S05, S21) : seules les grilles se réduisent, l'écart entre deux
    grilles (ou la valeur d'une grille seule) compte dans la place ; le nom
    d'un groupe ne déborde ni du cadre ni sur la colonne des encarts. Avant,
    la grille de droite entrait de 0,3 dans la marge de l'encart.
  - Erosion (S12) : faute de place, les noms des pertes passent sous leur
    montant, puis se resserrent ; noms des pertes et du total sur deux lignes
    plutôt que réduits ; le dessin s'arrête avant la colonne des encarts. Un
    plan qui tenait déjà n'est pas touché. Avant, le total « −4 % » et son nom
    passaient sous un encart.
  - Bars (S24) : une source sur plusieurs lignes fait remonter le graphique
    (0,30 par ligne en plus) et descendre le titre de l'axe ; l'axe part
    toujours de zéro — des barres toutes négatives sortaient du cadre par le
    haut et passaient sur le titre (défaut ancien, que le contrôle ne voit pas
    : il ne juge un libellé contre le graphique que pour Flux).
  - Flux (S17) : le placement des noms juge la montée du nom (0,2) contre le
    montant de son lien, déjà écrit quand le nom apparaît ; s'il passerait
    dessus, le nom prend une place plus loin (0,82 du tracé). Il passait sur le
    montant. Les autres plans ne changent pas (EP001c S03 compris).
  Plans d'essai figés : `essai_mise_en_page_grille_encarts`,
  `_erosion_encarts`, `_bars_sources`, `_flux_montant` ; chacun est refusé par
  le code d'avant et accepté par celui-ci.
- **Textes du graphique, traits de repère, pictogrammes** (15/11/2026, fautes
  vues sur les planches de l'EP004 v2, que `make check` laissait passer) :
  - Contrôle de placement étendu (`collisions`, build.py) aux textes que le
    moteur écrit dans le graphique (graduations, valeurs, compteur, part
    d'une zone, valeur de médiane), toutes familles : entre eux et contre les
    libellés, ni recouvrement ni moins de 0,15 (`MARGE_ENCART`), en distance
    réelle entre les boîtes (deux graduations en coin, à l'origine d'un
    LineChart, ne se serrent pas). Exception : le bloc d'une valeur et du nom
    que le moteur pose contre elle (ancre « telle quelle », `anchor_align`, ou
    `source_g`) — l'écart du bloc est celui de la famille (0,06 à 0,11), seul
    le recouvrement est refusé ; les porter à 0,15 aurait changé tous les
    plans validés. Traits de repère (`cues.traits` : seuil, médiane, cas d'une
    Distribution, prolongés jusqu'au rang de leur valeur) : aucun texte qui
    n'est pas le leur à moins de 0,15. Refus pour un script au catalogue
    actuel et un plan d'essai, remarque sinon. **Non jugé** : un texte contre
    un élément graphique quelconque (une valeur est à 0,14 de sa barre, une
    graduation sur sa ligne de grille : par construction, partout).
  - Distribution : graduations à 0,15 au moins, le pas grandit et se cale sur
    le seuil (EP004 S14 : « −45 %, 30 %, 15 % », signes moins masqués) ; part
    et nom de zone à 0,20 du seuil ; la valeur d'un repère glisse le long de
    son trait pour ne pas chevaucher un autre trait, son nom part du côté
    libre ; médiane et cas proches : celui de gauche au rang du haut, nom à
    gauche, celui de droite au rang du bas, nom à droite (avant : le nom de la
    médiane croisait le trait du cas, sur le plan d'essai validé lui-même).
    Nouvelles versions de `essai_distribution`, `_ecart`, `manque_distribution`.
  - Grille : un pictogramme tient dans 0,78 du pas (`GRILLE_PICTO_LARGE`) ;
    `banknote` chevauchait son voisin (EP004 S21). Les pictogrammes carrés ne
    changent pas.
  Plans d'essai figés : `essai_mise_en_page_distribution_graduations` (refusé
  par le contrôle avec le code d'avant), `essai_mise_en_page_grille_pictos`.
- **Étiquette du côté opposé à l'autre courbe** (17/11/2026, EP004 S10 plan
  b : « 423 », 0,14 sous « 441 » sur la dernière abscisse, se posait en haut
  à gauche, à 0,07 de la série 1 et 0,49 de son point) :
  - **Place à droite de la dernière abscisse** (`FIN_SERREE` = 0,60,
    `FIN_SERREE_DROITE` = 0,80) : quand deux séries finissent sur la dernière
    abscisse à moins de 0,60 l'une de l'autre à l'écran et que le script nomme
    leurs deux derniers points, l'aire de tracé laisse 0,80 à droite, comme
    pour une accolade ou un facteur (1,30, qui l'emporte). Avant, la dernière
    abscisse était le bord de la zone : sous le point, les deux courbes
    montaient raides depuis la gauche, aucune place libre. « 423 » se pose
    maintenant au-dessous et à droite de son point, « 441 » au-dessus.
  - **Repli du côté opposé** (`_cote_oppose`, `cote` dans
    `_chercher_place`) : dans le dernier repli, l'étiquette est d'abord
    cherchée entière du côté de son point opposé à la courbe voisine, plus
    près de son point que de toute autre courbe ; à défaut, le repli d'avant.
  - Le check donne la fin d'un tracé en temps du segment, comme le script.
    La fin d'un plan a est le mot du plan b (`coupe`, fin du fondu
    enchaîné), pas le début du fondu.
  Catalogue inchangé (rien à écrire dans le script). Non-régression : voir
  ci-dessous.
- **Glyphes, courbes sans étiquettes, fin du tracé** (17/11/2026, demande
  d'Alexandre avant le rendu de l'EP004 ; une règle au check par point) :
  - **Chaque caractère dans sa police** (`glyphes_absents`,
    `POLICES_FICHIERS`, build.py ; table des caractères lue par fontTools) :
    tout caractère non ASCII d'un texte affiché existe dans la police et la
    graisse de ce texte (Segoe UI normal = segoeui.ttf, semi-gras =
    seguisb.ttf…). Refus sinon, quel que soit l'âge du script ; une police
    absente de la table est aussi refusée. *Pourquoi* : le titre de S12,
    « Étalement », a été lu « Etalement ». Vérifié : le « É » est dans
    seguisb.ttf et dans la vidéo (EP004_v2.mp4 à 231,5 s, image pleine et
    image de 640 px) ; il disparaissait seulement sur la planche réduite à
    l'affichage. Rien à corriger dans le titre ; la règle couvre les vrais cas.
  - **`"etiquettes": false`** (LineChart) : courbes sans point ni valeur ;
    un `series_k_point_j` avec lui arrête le build.
  - **`series_k_fin`** : rendez-vous du dernier point, le tracé s'y termine ;
    avec lui seul, la courbe part à temps pour finir sur son mot. Ne change
    rien aux plans qui ne l'écrivent pas (non-régression identique).
  - **Un tracé finit 2 s au moins avant la fin de son plan**
    (`TRACE_FIN_MARGE`, `cues.fins_trace`) : refus (script au catalogue
    actuel et plan d'essai ; remarque sinon), qui propose `series_k_fin`.
    *Pourquoi* : EP004 S21 plan b, la série 2 finissait à la coupe. Le check
    trouve aussi EP004 S07 plan a (série 1, 1,47 s avant la fin).
  Non-régression : tout identique au pixel près. Nouveau plan d'essai, non
  figé (pas encore vu à l'écran) : `essai_linechart_sans_etiquettes` (EP004
  S21 plan b).
- **Graduations, axe coupé, accolade, trait de rappel** (17/11/2026, fautes
  vues sur le rendu de l'EP004 v2 du même jour, demande d'Alexandre : une
  règle au check pour chaque point) :
  - **Graduations exactes**, toutes familles (`_pas_exact`,
    `decimales_exactes`, components.py ; `lab.graduation`, plotting.py ;
    `nombre_ecrit`, build.py) : le nombre écrit est la valeur de sa
    position. Pas de 1, 2 ou 5 × 10ⁿ, 2,5 seulement s'il s'écrit sans
    décimale ; décimales écrites sous l'unité. LineChart : les cinq
    graduations d'avant restent si elles sont exactes à l'unité (aucun plan
    validé ne change) ; sinon pas exact et axe monté jusqu'au pas suivant.
    *Pourquoi* : EP004 S07 plan a, axe de 0 à 10 % gradué tous les 2,5,
    écrit « 2 % », « 5 % », « 8 % » — maintenant 0, 2, 4… 10 %. Refus de
    toute graduation fausse, quel que soit l'âge du script.
  - **`"y_min": v`** (LineChart seulement) : l'axe vertical part de v, avec
    une marque de coupure (deux traits obliques, `COUPURE_HAUT` = 0,22) au
    bas de l'axe ; v au plus la plus petite valeur ; ni avec un axe log.
    Interdit dans toutes les familles à barres, bandes ou jauges, qui
    partent toujours de 0 : refus au check (et le composant s'arrête),
    quel que soit l'âge du script ; axe coupé sans marque refusé.
  - **Accolade d'écart lisible** : sous `ECART_MIN` (0,35 unité), l'ancien
    avertissement du build devient un refus au check (script au catalogue
    actuel et plan d'essai ; remarque sinon), qui suggère `y_min`.
    *Pourquoi* : EP004 S10, accolades de 0,13 et 0,14 unité, lues comme
    un petit rectangle blanc.
  - **Accolade alignée sur ses points** : ses bouts sont calculés sur les
    points sources (`_interp` en x), plus sur la courbe échantillonnée, où
    un escalier sautait d'une marche à l'autre. *Pourquoi* : EP004 S04,
    l'accolade de « 50 % » descendait à 45 %. Refus si un bout s'écarte de
    plus de 0,005 de son point.
  - **Trait de rappel clair** (`couleur_rappel`, `RAPPEL_CONTRASTE` = 4,5,
    épaisseur 2,2, opacité 1) : la couleur de la série, éclaircie vers INK
    jusqu'au contraste voulu sur le fond. Il prenait `get_color()` du texte,
    une couleur de trait presque noire. *Pourquoi* : EP004 S04, le rappel de
    « 8,3 % » ne se voyait pas. Refus d'un trait plus terne.
  Non-régression : tout identique au pixel près sauf `essai_linechart_log`
  (v4, trait de rappel de « 1 $ » ; calendrier inchangé) — **pas encore vue
  à l'écran**. Nouveau plan d'essai, non figé (pas encore vu à l'écran) :
  `essai_linechart_y_min` (EP004 S10 plan a avec `"y_min": 95`).
- **Corrections du 17/11/2026** (fautes vues sur les aperçus de l'EP004,
  script v8 ; refus pour un script au catalogue actuel et un plan d'essai,
  remarque pour un script antérieur, sauf mention contraire) :
  - **Accent, jamais avant la révélation complète de son élément**
    (`_revelations`, `Presence`, `_accents`, components.py ;
    `cues.accents_avant`, build.py) : courbe tracée jusqu'au bout, barre à sa
    hauteur. `make check` refuse l'accent posé plus tôt ; le moteur, lui,
    n'encadre alors que ce qui est déjà à l'écran, et un tracé en cours
    s'estompe là où il en est (un `Transform` vers une copie lui rendait
    toute sa longueur : l'accent montrait ce que la voix n'avait pas dit).
    **La règle porte sur l'élément de l'accent seul** (`cues.distinct`) :
    dans une Grille, la valeur exacte est l'élément `valeur_k`, qui peut
    arriver après un accent sur `groupe_k`. *Pourquoi* : EP004 S19, accent
    sur `groupe_1` à 15,85 s, `valeur_1` sur « le chiffre est fragile » à
    19,86 s — vérifié à l'image : le cadre entoure la grille seule, « 61,5 % »
    n'apparaît que sur son mot, sous le cadre. Le refus était un faux positif.
    S10 (accents posés pendant le tracé des courbes) reste refusé par la règle.
  - **Légende : la pastille a la couleur de sa série**
    (`series_des_legendes`, scenes.py ; `cues.legend_order`) : `"serie": k`
    sur la légende ; sinon, pour un LineChart, la première légende à paraître
    nomme la première série à se tracer ; à défaut l'ordre d'écriture, comme
    avant. `make check` refuse plus de légendes que de séries, deux légendes
    pour une série, une pastille d'une autre couleur.
  - **Aucune courbe ne traverse un texte du graphique** (`croise`,
    `COURBE_JEU` = 0,04, `_chercher_place`, `poser_hors_courbes`) : valeur
    d'un point (sa propre courbe comprise), d'une accolade, facteur,
    graduation. Nouvelle place « levée » au bout d'un trait de rappel ; la
    valeur d'une accolade et le facteur changent de côté. Refus au check
    (`cues.courbes`).
  - **Ligne de base géométrique** : la valeur d'un point ne se pose plus sous
    l'axe ni à cheval sur lui, quelle que soit la valeur du point (le 16/11 :
    seulement pour un point sur la borne basse, `BASE_TOL`, supprimé). Dès
    que sa place y serait, au-dessus et à droite de son point. Refus quel que
    soit l'âge du script.
  - **Dernier repli d'une étiquette** (`repli` dans `_chercher_place`,
    `RAPPEL_MIN` = 0,20) : quand aucune place ne tient toutes les règles,
    l'étiquette prend la place la plus proche de son point où aucune courbe
    ne la traverse, au-dessus de l'axe, à `ANCRE_MAX` au plus, avec un trait
    de rappel dès 0,20 d'écart. Avant, elle retombait en haut à droite du
    point, sur la courbe voisine. *Pourquoi* : EP001c S27, « 55 € », au ras
    de l'axe sous la droite des versements : elle se lit maintenant contre
    son point, entre l'axe et la droite (à 0,14, donc sans trait). Le check
    la dit encore plus proche de la série 1 (0,06) que de son point : il n'y
    a pas d'autre place ; l'épisode est publié et ne sera pas re-rendu.
  - **Nombres insécables** (`nombres.insecables`, `coupures` ; `_mots`,
    `_wrap`, scenes.py) : aucun retour à la ligne ne coupe un nombre, ni
    entre ses groupes de chiffres ni avant son unité (signe, ou nom qui le
    suit ; les mots de liaison ne sont pas des unités). Refus d'un nombre
    coupé.
  - **Nom de lien de Flux sur trois lignes** (`_poser_libelle`) : dernier
    recours, seulement quand une et deux lignes recouvrent encore quelque
    chose (jamais pour gagner une marge : aucun plan validé ne change).
    *Pourquoi* : EP004 S02, « Un coût 7 fois sur 10 ? » — « 7 fois »
    insécable, le bloc de deux lignes s'élargit (2,3 de large) et recouvrait
    `link_5` (lien vertical, nœud voisin à gauche, colonne d'encarts à
    droite). Sur trois lignes il tient à droite du lien.
  - **Deux plans : aucun tracé du plan b avant qu'il soit en place** (fondu
    fini, titre écrit, axes posés ; `collisions`, `seg["_plan"] == "b"`).
    EP004 S16 et S21 sont refusés à ce titre : à corriger dans le script.
  - **R6 pour un trait fin** (densite.py : `SEUIL_TRAIT` = 60, `MIN_TRAIT` =
    4, `SUITE_TRAIT` = 5) : une paire d'images compte aussi comme active
    quand 4 pixels au moins y changent de plus de 60 niveaux, pendant 5
    paires de suite. *Pourquoi* : une courbe qui se trace lentement ne
    change que 6 à 15 pixels par paire, sous `MIN_PX` (EP004 S05 : 8,7 s
    signalées « figées » pendant un tracé). Sans une telle suite, la mesure
    est celle d'avant.
  Non-régression : tous les plans identiques au pixel près, sauf
  `essai_linechart_log`, qui passe en v3 (« 1 $ » levé au bout d'un trait de
  rappel, « 3,34 $ » écarté de la courbe ; calendrier inchangé) — **pas
  encore vue à l'écran**. Ce qui est dit plus bas d'EP001c S27 (« inchangé »)
  et de « 3,34 $ » (« où la courbe le frôle ») ne vaut plus.
- **LineChart : valeur d'un point posé sur la ligne de base** (16/11/2026,
  demande d'Alexandre ; `base` dans `_place_label_scored`, components.py) :
  elle ne descend jamais sous l'axe, parmi les graduations. Elle se pose
  au-dessus et à droite de son point dès que cette place est libre (même si
  la courbe passe dessous), sinon à une autre place au-dessus de l'axe. « Sur
  la ligne de base » : la valeur est la borne basse de l'axe (`BASE_TOL`).
  `make check` refuse une telle étiquette sous l'axe (`cues.ligne_de_base`,
  `collisions`), quel que soit l'âge du script. *Pourquoi* : EP004 S05 plan b,
  « 1 $ » (1871, borne basse de l'axe log) se lisait comme une graduation de
  l'axe des années. Un point au-dessus de la ligne de base garde ses places,
  dessous compris (EP001c S27, « 55 € » à 0,01 au-dessus de l'axe : inchangé).
  Effet sur l'EP004 : S05 plan b seul. `essai_linechart_log` passe en v2 ;
  « 3,34 $ », dont la place en haut à gauche est prise par « 1 $ », passe à
  droite de son point, où la courbe le frôle. Le catalogue ne change pas.
- **LineChart : axe logarithmique** (18/11/2026, demande d'Alexandre pour le
  plan b de l'EP004 S05, l'indice Shiller depuis 1871). `"echelle_y": "log"`
  (`ECHELLES_Y`, `_line_points` ; `plotting.FrameLog`, le même cadre dont
  seule la projection verticale change) : bornes et graduations sur les
  puissances de 10, au format de l'unité, une puissance sur deux au-delà de
  huit (`LOG_GRADUATIONS_MAX`) ; une graduation sous l'unité garde ses
  décimales. Nouveau format `dollar` (nombres.py : « 1 000 $ », « $1,000 » en
  anglais), donné par `axes.unite_y` `"USD"`. Valeur nulle ou négative : le
  composant s'arrête et le contrôle de placement la refuse, quel que soit
  l'âge du script ; `echelle_y: "log"` hors LineChart refusé de même. Les
  règles de placement et le contrôle des graduations sont ceux de l'axe
  linéaire, sans exception. Un LineChart sans `echelle_y` ne change pas. Plan
  d'essai figé : `essai_linechart_log` (153 points annuels, de 1 $ à
  574 534 $).
- **Deux plans dans un segment** (17/11/2026, spécification d'Alexandre :
  S05, S07, S16 et S21 de l'EP004 ont deux temps, la voix change de sujet en
  cours de segment). `manim_brief.plans` : exactement deux briefs ordinaires,
  chacun avec ses `overlay_texte`, le second avec un `declencheur`.
  - `briefs.sous_plans` découpe le segment en deux plans ordinaires
    (« Sxxa », « Sxxb »), instants ramenés au début de chaque plan, alignement
    de la voix décalé de même ; le script garde tous ses `t_rel_s` comptés
    depuis le début du segment. Le second plan entre sur son déclencheur, lu
    dans l'alignement réel (`instant_declencheur`), à défaut sur son `t_rel_s`
    (plan d'essai) ; le fondu enchaîné de 0,4 s (`FONDU_PLANS`) finit sur ce
    mot, son début calé sur une image. Chaque plan dure 4 s au moins
    (`PLAN_MIN`).
  - Rendu (`build.render_segment`) : chaque plan est rendu seul, puis les deux
    sont enchaînés par `xfade` ; même fichier `Sxx.mp4`, même durée à l'image
    près : audio, sous-titres, timeline et montage n'en savent rien.
  - Contrôles : `calendrier_nouveaute`, `collisions` et `fautes_sens`
    jugent chaque plan comme un plan entier (placement, sens, encarts, titre
    dans sa première seconde, accents) ; R6 sur la ligne de temps du segment,
    le fondu comptant comme du nouveau ; déclencheur introuvable dans
    l'alignement et élément du plan b écrit avant son entrée refusés.
  - La variété des familles n'est pas jugée par le moteur (c'est la rédaction
    qui la tient) : la règle « chaque plan compte pour un » est au catalogue.
  Un segment sans `plans` ne change pas. Plan d'essai figé :
  `essai_deux_plans` (Grille puis Comparaison à ligne de référence).
- **Fins de plan : révélations de sens, accent commun, titre dès le début**
  (17/11/2026, décisions d'Alexandre : R6 n'est pas assouplie, pas de
  mouvement artificiel ; Cowork cale une révélation sur la phrase de
  conclusion).
  - Inventaire des éléments de soulignement par famille au catalogue
    (« Tenir une fin de plan »).
  - **Accent commun** (`_accents`, components.py ; `build_objets.py`) :
    `"accents": [{"element": clé}]`, un ou deux, révélations `accent_1`,
    `accent_2`. Sur son mot, l'élément garde sa présence, le reste du
    graphique s'estompe à 0,45 (`ACCENT_ESTOMPE`) en 0,4 s (`ACCENT_RT`), un
    cadre fin l'entoure dans la couleur de sa nature (`ACCENT_COULEURS` :
    ambre, NEG, MANQUE, clair pour neutre), jusqu'à la fin du plan ; au second
    accent, le premier élément et son cadre restent. Posé après le composant,
    par un habillage commun de `COMPONENTS` : chaque famille déclare ses
    éléments par `cues.partie(clé, objets)` (LineChart `series_k`, Bars
    `bar_g`, Areas `band_g`, Comparaison `value_g`, Flux `node_k`/`link_k`,
    Erosion `capital`/`perte_k`/`cumul`, Cascade `depart`/`marche_k`/
    `arrivee`, Grille `groupe_k`, Distribution `zone`/`mediane`/`cas`). La
    nature est celle que le plan a déclarée pour l'élément (`cues.sens`).
    Contrôle : plus de deux accents refusé ; couleur du cadre vérifiée contre
    la nature (`fautes_sens`). Les particules d'un Flux (Courant) ne
    s'estompent pas. Un plan sans `accents` ne change pas : non-régression
    identique au pixel près.
  - **Titre** : un plan manim sans `titre_haut`, ou dont le titre arrive
    après 1,0 s (`TITRE_AVANT`, instant réel après recalage), est refusé
    (script au catalogue actuel et plan d'essai ; remarque sinon).
  - Outil : `video/outils/plages_figees.py EPxxx` écrit
    `build/plages_figees.md` — pour chaque plan manim simulé sans encart, les
    plages de plus de 3,5 s sans changement, les mots de la voix pendant
    chacune (alignement) et les éléments disponibles.
  Plan d'essai figé : `essai_accent`.
- **Encarts d'un plan manim : deux au plus, qui restent, sans reprendre la
  voix** (16/11/2026, règles d'Alexandre après avoir vu les aperçus de S07 et
  S22 de l'EP004 : la colonne d'encarts reprenait des morceaux de la voix et
  les faisait tourner, « un doublon raté des sous-titres »). Plans `manim`
  seulement ; `typo_cinetique` garde sa rotation à trois.
  - Deux encarts `centre` au plus par plan, titre et source non compris
    (`ENCARTS_MAX`, build.py) ; un encart reste jusqu'à la fin du plan, rien
    ne tourne ; un seul `titre_haut`, qui reste tout le plan (le moteur n'a
    jamais retiré un titre : vérifié).
  - Un encart ne contient pas trois mots consécutifs du `vo_fr` du segment
    (`REPRISE_MOTS`, `fautes_encarts`), casse, ponctuation et nombres en
    chiffres ignorés. Jugé sur les seuls encarts `centre` : les noms
    d'éléments (`option_k`, `noeud_k`, `lien_k`, axes, sources) reprennent
    les mots de la voix par nature (« Tout d'un coup ») et ne sont pas jugés.
  - Refus pour un script au catalogue actuel et un plan d'essai, remarque
    pour un script antérieur. Le moteur rend encore la rotation (quatrième
    encart à la place du plus ancien) pour les scripts antérieurs, afin que
    les épisodes publiés se re-rendent à l'identique.
  - R6 inchangée, vérifiée : un tracé en cours compte à chaque image, au
    calendrier (`calendrier_nouveaute` compte toute sa durée) comme en pixels
    (jauge suspendue de S07 et S22 : 59 images actives sur 59 pendant la
    descente, `densite.mesurer`). Ce n'est plus aux encarts de tenir l'écran.
  - Conséquence : les plans d'essai figés qui portent plus de deux encarts
    (`mise_en_page_grille_encarts`, `_erosion_encarts`,
    `_distribution_graduations`, `_grille_pictos`) restent figés au pixel près
    pour ce qu'ils vérifient (la mise en page à côté de la colonne), mais
    `controle.py` les refuse désormais sur ce point : ce ne sont pas des
    exemples d'écriture. `essai_comparaison_reference`, cité au catalogue,
    passe en v2 avec un seul encart.
- **Comparaison à ligne de référence** (16/11/2026, spécification
  d'Alexandre ; `_comparaison_reference`, components.py) : `"reference":
  {"option": k}` — l'option k est une ligne horizontale en pointillés neutres
  sur toute la largeur, nommée au bout gauche (`option_k`, calé à gauche),
  tracée dès le début (1,5 s), sans révélation ; l'autre option est une jauge
  suspendue dessous, de hauteur proportionnelle à l'écart (0,6 de la hauteur
  libre, ou `echelle`), `manque_a_gagner` (MANQUE hachuré, montant tel que le
  brief l'écrit) ou `perte` (NEG, signe moins). `donnees` : une seule ligne.
  Ni axe, ni graduation, ni zéro. Sans déclencheur, le nom de la référence
  arrive avec la ligne, celui de l'autre option avec sa jauge. Contrôle de
  sens (`fautes_sens`, quel que soit l'âge du script) : référence non neutre
  refusée ; jauge d'une autre nature refusée ; couleur et motif vérifiés ; et,
  **dans toute famille** (Comparaison, Bars, Grille), une valeur à 0 à côté
  d'un manque à gagner est refusée. *Pourquoi* : EP004 S07 et S22 réécrits en
  Comparaison avec « Tout d'un coup » en colonne à 0 — une colonne vide à côté
  d'une jauge à 4 % fait lire qu'étaler rapporte plus. Une Comparaison sans
  `reference` ne change pas (EP004 S12 et S13 re-rendus à l'identique, au
  pixel près). Plan d'essai figé : `essai_comparaison_reference` (brief de
  S07).
- **Montant d'un lien de Flux, cases d'une Grille** (16/11/2026, deux règles
  ciblées demandées par Alexandre, là où le contrôle général ne juge pas un
  texte contre un élément graphique) : le montant d'un lien ne croise jamais
  le trajet de ce lien, particules comprises — il recule le long de la
  normale jusqu'à laisser 0,06 (`FLUX_MONTANT_JEU`) entre sa boîte et les
  particules, et l'ancre `lien_k` recule d'autant ; `make check` refuse un
  montant à moins d'un rayon de particule de l'axe du lien (`cues.montants`).
  *Pourquoi* : EP004 S07, lien vertical, « 4 % » touchait les particules. Un
  montant qui tenait déjà ne bouge pas. Et `make check` refuse deux cases
  voisines d'une Grille qui se chevauchent (`cues.cases`), pour que la faute
  de S21 ne revienne pas. Plan d'essai figé :
  `essai_mise_en_page_flux_montant_vertical`. Refus pour un script au
  catalogue actuel et un plan d'essai, remarque sinon.
- **Manque à gagner interdit sur un lien de Flux** (15/11/2026, règle
  d'Alexandre) : un manque à gagner n'est pas un mouvement d'argent, c'est un
  écart. `fautes_sens` refuse `"nature": "manque_a_gagner"` sur un lien, quel
  que soit l'âge du script. Le dessin (pointillés `MANQUE`) reste dans le
  moteur, inchangé, pour les scripts antérieurs ; `essai_manque_flux` reste
  figé au pixel près mais est refusé par `controle.py` : ce n'est plus un
  exemple. *Pourquoi* : EP004 S07 et S22, la flèche orange arrivait sur le
  nœud du spectateur avec un montant sans signe et se lisait comme une somme
  reçue. Cowork change ces deux plans de famille.
- **Quatrième nature : manque à gagner** (15/11/2026, décision d'Alexandre ;
  `MANQUE` dans style.py, motifs dans components.py) : un écart défavorable
  avec une autre option, sans perte réelle de capital (« étaler rapporte 2 %
  de moins »), à distinguer de la perte (argent qui sort réellement). Couleur
  `MANQUE` = #BD6700, orange brûlé ; INTEREST et NEG inchangés. Écarts
  (teinte HSL, L* CIELAB, CIEDE2000 en vision normale / deutéranopie /
  protanopie, simulation de Machado 2009) : contre INTEREST −6°, −24,5,
  23,1 / 19,1 / 22,9 ; contre NEG +22°, −8,3, 19,1 / 10,7 / 12,8 (pour
  repère, INTEREST contre NEG : 29,9 / 14,3 / 20,7). Contraste sur le fond
  4,5:1. C'était le meilleur compromis parmi les oranges (teinte 18 à 34°)
  lisibles sur le fond ; l'écart avec NEG sous deutéranopie reste modeste,
  d'où le **second signal obligatoire** : pointillés pour un trait
  (`pointille`), hachures pour une surface (`Hachure`, `disque_hachure`, trame
  fixe dans l'image : une barre qui grandit ne voit pas ses rayures glisser).
  Familles : Bars (`natures`), Comparaison (`natures`), Grille,
  Distribution (`sous_seuil`), Cascade (marche) ; pas Erosion, et plus Flux (voir ci-dessus). Signe : tel
  qu'il est dit. `make check` refuse un manque à gagner hors `MANQUE` ou sans
  son motif (`a_motif`). Outil : `video/outils/daltonisme.py` (simulation sur
  une image). Essai : `video/outils/essais/sens_barres.json`.
- **Code couleur de sens, R10** (12/11/2026, décision d'Alexandre) : `CONTRIB`
  (bleu) = ce que l'on verse, `INTEREST` (ambre) = ce que l'on gagne, `NEG`
  (#E2725B) = ce que l'on perd ; une perte n'apparaît jamais en ambre ni en
  bleu. Liens de `Flux` : paramètre `nature` (`neutre` par défaut, `gain`,
  `perte`). `perte` : le lien part de celui qui perd, tracé en `NEG`, montant
  précédé du signe moins (U+2212), et le nœud qui perd rétrécit à 88 % quand
  le montant est écrit (plancher 70 %) ; `gain` : ambre, signe plus. La nature
  l'emporte sur `couleur`. **Contrôle bloquant** (`check_sens` dans build.py) :
  refus d'une perte déclarée ou dessinée hors `NEG` ou sans signe moins, d'un
  gain hors ambre ou sans signe plus ; jugé sur le brief et sur les objets
  posés, contre la charte (`style.py`). Un lien `NEG` sans `nature` est
  refusé si `meta.catalogue_md5` du script est celui du catalogue actuel,
  signalé sinon. Mise en avant : un lien estompé estompe aussi son montant
  (0,25, comme sa pointe et ses particules). Les plans d'essai hors épisode passent les mêmes
  contrôles par `video/outils/controle.py`. *Pourquoi* : EP004 S17, « 1,2 %
  perdus » illustrés par un flux entrant.
- **Erosion** (13/11/2026 ; validée à l'écran le jour même sur le plan d'essai
  `video/outils/essais/erosion.json`, sortie du verrou `PILOTES`, au
  catalogue) : un capital qui fond, famille par défaut d'une perte.
  Colonne aux couleurs du capital (jamais `NEG`) ; à chaque perte, une tranche
  proportionnelle se détache du haut, vire au `NEG`, glisse sur le côté avec
  son montant signé, s'estompe à 50 % et reste en fantôme ; la valeur
  restante défile en compteur. `annees` > 1 : une tranche par année, en
  accéléré. R3 : `reste` (ce qu'il reste après chaque perte) et `cumul` sont
  donnés par le brief, le moteur ne calcule rien ; entre deux valeurs
  sourcées, le compteur et les tranches annuelles suivent un taux constant
  (silhouette, comme le modèle d'épargne). Éléments : `capital`, `perte_k`
  (tracés, 6 s au plus), `reste` (étiquette), `cumul` (surgissement). Ancres
  d'overlay posées telles quelles (`cues.anchor_align`) : `capital`,
  `perte_k`, `cumul`. Chaque perte et le cumul passent le contrôle de sens.
  Essais : `video/outils/essais/erosion.json`, `erosion_trois_pertes.json`.
- **Cascade** (13/11/2026 ; validée à l'écran le jour même sur le plan d'essai
  `video/outils/essais/cascade.json`, sortie du verrou `PILOTES`, au
  catalogue, référence `essai_cascade` figée au pixel près) : du brut au net. Barre de départ pleine, puis une
  marche par étape depuis le niveau précédent (perte : descend, `NEG`, signe
  moins ; gain : monte, ambre, signe plus), fin trait pointillé entre les
  niveaux, barre d'arrivée pleine depuis zéro (en `NEG` si négative). `nature`
  obligatoire sur chaque marche ; 6 marches au plus. R3 : `arrivee` est donnée
  par le brief ; le moteur vérifie seulement qu'elle est celle où mènent les
  marches (à 0,011 ou 0,1 % près) et arrête le build sinon. Calendrier des
  barres (`BARS_RULE` v3-phrase, `_bars_after_voice`), mise en avant au
  milieu d'une attente de plus de 4 s, source par colonne (`source_g`), noms
  des colonnes en overlay (`depart`, `marche_k`, `arrivee`), tous à la taille
  du plus contraint. Essai : `video/outils/essais/cascade.json`.
- **Grille** (13/11/2026 ; validée à l'écran le jour même sur le plan d'essai
  `video/outils/essais/grille.json`, sortie du verrou `PILOTES`, au
  catalogue, référence `essai_grille` figée au pixel près) : « x fois sur 10 », famille par défaut d'un arrondi
  en fraction. Grille de 10, 20 ou 100 cases neutres (cercles ou pictogramme),
  posée en décor ; sur le mot, les cases du cas s'allument une à une en vague
  (1,5 s au plus) ; ambre pour un succès, vert d'eau si neutre ; `NEG` est
  réservé à la fréquence d'un résultat négatif pour le spectateur (« en perte
  dans 22 % des cas »), jamais à la fréquence de l'autre option d'une
  comparaison (« étaler fait mieux »), qui est neutre (précision d'Alexandre
  du 14/11/2026) ; valeur exacte en grand à côté. Un ou deux groupes
  (deux grilles côte à côte). R3 : `cases` (l'arrondi de la voix) et `valeur`
  (l'exacte) viennent du brief ; le moteur vérifie que l'un est l'arrondi de
  l'autre à la case près et arrête le build sinon. Contrôle de sens : la
  couleur seule est jugée, une fréquence ne porte pas de signe (`"signe":
  False` dans `cues.sens`). Éléments : `groupe_k` (surgissement), `valeur_k`
  (étiquette). Essais : `video/outils/essais/grille.json`, `grille_dix.json`.
- **Distribution** (14/11/2026 ; validée à l'écran le jour même sur ses deux
  plans d'essai, sortie du verrou `PILOTES`, au catalogue, références
  `essai_distribution` et `essai_distribution_ecart` figées au pixel près) : la dispersion de tous les résultats (backtests,
  risque). Des points tombent un à un et s'empilent en histogramme, un
  compteur défile jusqu'à `total` ; zone des résultats négatifs teintée `NEG`
  et points `NEG` sous le `seuil` (`zone_negative: false` quand ce n'est pas
  une perte pour le spectateur) ; médiane en trait pointillé ; cas du
  spectateur en trait plein. R3 : effectifs par tranche, `total`, médiane,
  part négative viennent du brief ; le moteur vérifie que `total` est la somme
  des effectifs et que le seuil est une borne de tranche. `par_point` : 600
  points dessinés au plus. La chute tient en 6 s au plus (`CONTINUOUS_MAX`),
  quel que soit le nombre de points, dans un ordre tiré à graine fixe (rendu
  reproductible). Éléments : `points` (tracé), `zone`, `mediane`, `cas`
  (surgissements). Compteur, son nom et légende des points dans une colonne à
  droite du graphique, hors de la zone de chute ; bande haute du graphique
  (1,1 unité) laissée libre pour la part sous le seuil. `par_point` > 1 :
  légende « 1 point = N <unite> » (`unite` obligatoire, seule exception à R7
  de la famille). Sens sous le seuil (précision d'Alexandre du 14/11/2026) :
  `zone_negative: true` pour le rendement d'une stratégie (perte du
  spectateur : teinte, points et part en `NEG`), `false` pour l'écart entre
  deux options (vert d'eau, sans teinte). Essais :
  `video/outils/essais/distribution.json` (perte),
  `distribution_ecart.json` (neutre).
- **Mention** (11/11/2026) : dérive de 2 % sur toute la durée du plan, portée par
  une seule animation (`Mention`) avec les deux fondus. *Pourquoi* : la dérive ne
  partait qu'après la seconde ligne, et seulement s'il restait plus de 4 s ; sur
  l'EP004, 4,1 s figées entre la première ligne et « ni ».
- **Règle de méthode** : tout changement de règle d'une famille → aperçu de
  **tous** ses plans dans l'épisode à publier, audio réel compris
  (`video/apercu.py`).
  *Pourquoi* : le cadre de mise en avant visible dès la première image de S17 et
  S22 n'apparaissait pas sur la référence.
  Commit : `683acf4`.
- **Piège Manim** : toute animation qui touche un objet pas encore à l'écran doit
  être introductrice (`introducer=True`, `Restyle`), sinon Manim le pose dès la
  première image. Vu deux fois sur l'EP001c (cadre des barres, bouton).
  Commits : `a8c490b`, `3e40004`.
- **Musique de fin et mastering** (règles de chaîne, 20/10/2026 ;
  `video/musique_fin.py`, `video/mastering.py`, paramètres dans
  `config/charte.json`) : la musique de la charte entre 3 s avant la fin de la
  voix du CTA, en fondu de 1,5 s, au moins 20 dB sous la voix ; à la fin de la
  voix elle remonte en 1 s jusqu'à −20 LUFS, se tient pendant la prolongation
  silencieuse, et sort en fondu de 2 s qui finit sur la dernière image. Jamais
  de boucle : un morceau trop court est signalé. Puis un gain global sur tout
  le mix amène l'épisode à −14 LUFS, avec un limiteur true-peak à −1 dBTP ;
  l'écart de 20 dB et le niveau de fin se mesurent dans la vidéo livrée. Le
  mixage se fait sur la piste finale, sans nouveau rendu de l'image
  (`-c:v copy`) ; `build.py` l'applique à chaque build.
  *Pourquoi* : la voix seule était à −16,6 LUFS et −0,4 dBTP, hors des cibles
  de diffusion.
  Contrôles : voix inchangée avant la musique (à l'échantillon près, au gain
  global près hors action du limiteur), crête, sonie, durée, chapitres et
  mid-rolls inchangés.
- **Miniatures** : **`video/miniature.py` n'est plus utilisé** (05/12/2026,
  décision d'Alexandre) ; les miniatures se font dans Claude Design. Le
  fichier reste dans le dépôt, sans entretien : ne pas y passer de temps
  (sa mise à la charte Fraunces/Inter du 05/12 n'a pas été vérifiée à
  l'image). Ce qui suit décrit l'ancien outil. Règle de chaîne du
  27/10/2026 (`make miniature EP=…`, `video/miniature.py`) : le moteur dessinait une miniature par variante de la
  section `## Miniatures` de `metadonnees.md` (familles `chiffre`,
  `contraste`, `bascule`), aux couleurs et dans la police de la charte,
  en 1280×720 et en 168×94, avec une planche. Phrase qui accroche, **6 mots au
  plus** (décision d'Alexandre), un seul chiffre géant, mot-clé dans un bloc
  incliné ; aucun terme du lexique interdit, aucune promesse de gain. Coin
  inférieur droit laissé libre pour la durée. Données recalculées
  (convention 9A), chiffre géant égal à l'écart des barres, tout nombre
  affiché présent dans `recherche.md`.
  *Pourquoi* : la v1, fidèle à la charte mais sage, n'accrochait pas ; la v3
  (textes en capitales, blocs, halos, phrases de 5 à 6 mots) a été validée
  sur l'EP001c.
- **Familles pilotes** : une famille nouvelle passe par le verrou `PILOTES`
  (components.py), un brief dans `video/pilotes/` rendu par `video/pilote.py`
  (jamais dans script.json), la validation à l'écran par Alexandre, **puis
  seulement** la sortie du verrou, l'entrée au catalogue et
  `non_regression.py --valider`. Comparaison et Flux ont suivi ce chemin
  (`799464d`, `75f232e`, `678b086`). Depuis le 13/11/2026, une famille peut
  aussi être validée sur un plan d'essai hors épisode (`video/outils/essais/`,
  `"_pilote": true` tant qu'elle est sous verrou), contrôlé par
  `video/outils/controle.py` et rendu par `video/outils/planche.py` : Erosion.
- **Références des plans d'essai, au pixel près** (règle d'Alexandre du
  13/11/2026) : tout plan d'essai validé à l'écran entre dans
  `video/non_regression.py` au moment de sa validation —
  `python video/non_regression.py --valider essai_<nom> --motif "…"` écrit
  `video/reference/essai_<nom>.json`, qui fige le plan (segment et durée), son
  calendrier, les règles du moteur et l'empreinte md5 de ses images rendues en
  960×540. La suite re-rend chaque plan d'essai et compare au pixel près
  (`--sans-rendu` : calendriers seuls, pour un contrôle rapide ; le contrôle
  complet reste obligatoire avant un commit du moteur). Rien n'est jamais
  écrasé : une modification approuvée passe par `--nouvelle-version
  essai_<nom> --motif "…"`, qui archive la version courante, comme pour les
  plans d'épisode ; un plan refusé par les contrôles bloquants ne se fige pas.
  **À faire pour chaque future famille, au moment de sa validation.** Figés le
  13/11/2026 : `essai_flux_nature`, `essai_erosion`,
  `essai_erosion_trois_pertes`, `essai_typo_six_encarts`, puis
  `essai_cascade` avec sa famille.

- **Police de la charte : Fraunces 800 et Inter** (05/12/2026, choix « E »
  d'Alexandre sur la planche de cinq propositions, après le visionnage de
  l'EP003 jugé saturé de texte et dans une police laide) :
  - **Fraunces 800** (`style.titre`) pour les titres (`titre_haut`, titre de
    l'écran de fin) et les mots-clés (textes `centre` de `typo_cinetique`,
    `fond_anime`, `broll`, et les deux membres d'une flèche) ; **Inter** pour
    tout le reste (`style.txt`) : chiffres, étiquettes, graduations, encarts,
    légendes, source. Inter (opsz 14) sous `SZ_TITLE`, **Inter Display**
    (opsz 32) à partir de `SZ_TITLE` (nombres en grand).
  - **Aucun nombre n'est composé en Fraunces, même dans un titre** :
    `style.titre` passe chaque nombre (signe, séparateurs et unité collée
    compris) en Inter Display gras, ainsi que tout caractère absent de
    Fraunces (espace fine insécable U+202F, U+2009, flèche →). `make check`
    refuse un chiffre composé en Fraunces (`glyphes_absents`, build.py).
  - **Chiffres de largeur égale** : figés dans la table cmap des fichiers
    Inter (fonction `tnum`), donc partout, Manim comme miniatures, sans option
    à activer. Vérifié à l'image sur le compteur d'Erosion et une colonne de
    montants.
  - **Fichiers** : polices variables du dépôt `google/fonts` (commit
    `4662aa0`, OFL 1.1 sans nom réservé), figées en fichiers fixes par
    `video/outils/deriver_polices.py` (Pango gère mal les polices variables
    sous Windows), **installées pour l'utilisateur Windows** par
    `video/outils/installer_polices.py` (sans droits administrateur, comme
    Segoe UI l'est pour le système ; à relancer après chaque dérivation).
    `style.py` refuse de démarrer si une police installée manque ou diffère
    de celle du dépôt (md5). **Jamais `manimpango.register_font`** :
    ManimPango rajoute alors chaque police enregistrée à la table de Pango à
    chaque texte rendu (`text2svg`), d'où une fuite d'environ 650 Mo par
    rendu d'`essai_accent`, un rendu trois fois plus lent, puis l'échec de la
    non-régression (DirectWrite `800705af`, `ArrayMemoryError`). Installées,
    elles rendent au pixel près les mêmes images. Axes : Fraunces wght 800, opsz 144, SOFT 0, **WONK 0** ;
    Inter wght 400/600/700 opsz 14 ; Inter Display wght 600/700/800 opsz 32.
    Table STAT retirée des fichiers fixes, sinon DirectWrite nomme la famille
    « Fraunces 144pt ». Dérivation reproductible : la table `head` garde la
    date de la source (`recalcTimestamp=False`), deux exécutions donnent les
    mêmes md5. Provenance, axes et empreintes :
    `assets/polices/PROVENANCE.md`.
  - **WONK 0** (05/12/2026, choix d'Alexandre sur la vignette WONK 0 /
    WONK 1) : n, h et m droits. La valeur par défaut du fichier Google Fonts
    est WONK 1 (min 0, défaut 1, max 1 dans `fvar`) : formes « penchées » de
    ces lettres aux grandes tailles optiques ; c'est elle qui avait d'abord
    été figée.
  - **Caractères vérifiés sur les fichiers définitifs** (fontTools, les 61
    caractères non ASCII des scripts et de la typographie française) : Inter
    et Inter Display les ont tous ; Fraunces n'a ni U+202F, ni U+2009, ni →
    (la mesure faite d'abord dans le navigateur s'était trompée), d'où leur
    passage en Inter dans un titre.
  - Les épisodes publiés ne sont pas re-rendus ; l'EP003 n'est pas touché.
  - **Placement à la marge du contrôle** (05/12/2026) : avec Inter, plus
    large et plus haute que Segoe UI, deux plans d'essai acceptés jusque-là
    étaient refusés par `make check` (« −150 € » contre « −450 € »,
    `essai_erosion_trois_pertes` ; « 1 $ » contre « 3,34 $ »,
    `essai_linechart_log`). Les largeurs étaient déjà mesurées sur les
    textes réels ; c'étaient les marges du placement qui différaient de
    celles du contrôle. Corrections générales, sans réglage propre à un
    plan : `LABEL_PAD` = `MARGE_ENCART` (0,15, au lieu de 0,10), le critère
    même de `_proche` ; Erosion empile ses montants à `EROSION_PAS` ou plus,
    jamais à moins de 0,15 entre leurs boîtes réelles ; une étiquette de
    LineChart essaie toutes les places qu'aucune courbe ne traverse, dernier
    repli compris, avant une place traversée (avant, une place traversée
    passait devant le repli). Un plan déjà accepté ne change pas. Calendriers
    inchangés (`--sans-rendu` : OK).
  - **Nouvelles versions des plans d'essai** : `--pas-vue` vaut aussi pour
    eux ; `--images-seules`, réservé aux cinq plans refusés par une règle
    postérieure à leur gel (`REFUS_ANCIENS`, non_regression.py), fige des
    images nouvelles quand calendrier et fichier d'essai sont inchangés, sans
    rejouer les contrôles, et le motif le dit.
- **Un processus par plan** (05/12/2026, demande d'Alexandre après deux
  non-régressions mortes faute de mémoire ; `build.render_segment`,
  `video/rendu_plan.py`) : chaque plan est rendu dans un processus Python à
  part, et Windows reprend toute sa mémoire à la fin de chacun. Tous les
  appelants en profitent (build, non-régression, aperçu, pilote, planche,
  identique). `CNE_RENDU_ICI=1` rend dans le processus courant (mesure).
  *Pourquoi* : indépendamment des polices, une scène rendue n'est jamais
  libérée dans le processus (les animations gardent `scene`, racine non
  trouvée) : environ 140 Mo et 31 handles de plus par rendu, Segoe UI
  compris. Mesure sur 10 rendus d'`essai_accent` : processus parent stable
  à 15 Mo.
- **Scene** (05/12/2026 ; validée à l'écran le 11/12/2026 sur ses MP4, sauf
  la balance ; au catalogue ; `video/famille_scene.py`) : une idée sans
  chiffre mise en image par 1 à 3 objets (pictogrammes Lucide, `piece`,
  `pieces`, `personnage`), qui changent d'état sur leurs mots et restent en
  place d'une phrase à l'autre. Treize actions (`action_k`), douze disponibles : apparaitre,
  tomber, s_empiler, se_remplir, se_vider, grandir, retrecir, fondre,
  glisser_vers, s_ecouler, s_effeuiller, s_allumer ; `pencher` et la forme
  `balance` **indisponibles** (non validées le 11/12/2026, à refaire ; le
  moteur les refuse, l'essai `scene_balance.json` est gardé, non figé).
  L'état d'un objet est explicite et redessiné à chaque image : deux actions
  successives s'enchaînent sans dérive, au rendu comme dans les contrôles.
  Code de sens : `fondre` est toujours une perte, `NEG` sans action de perte
  refusé, pas de manque à gagner. **Trois mots au plus à l'écran, titre
  compris, source non comprise, une seule étiquette** (`objet_k` ou
  `action_k`) ; **titre non obligatoire** dans une scène (décision du
  11/12/2026). Objets jugés dans tous leurs états (marge de 0,15 au bord et
  entre eux) ; une étiquette évite chaque partie d'un objet, pas sa boîte
  entière. **Caméra** : zoom de 1 à 1,12 (`camera`), décor (`briefs.DECOR`) :
  ni élément nouveau pour R6, ni borne des actions. Elle agit sur les objets
  et leur étiquette ; **le titre et la source restent fixes à l'écran**
  (décision du 11/12/2026 ; ils reçoivent la transformation inverse à chaque
  image, vérifié au pixel sur les essais), et sont posés avant qu'elle parte.
  **Personnage** récurrent gardé pour les pilotes de l'EP003, à rediscuter
  ensuite. Essais figés « pas encore vus à l'écran » (caméra corrigée après
  le visionnage) : `scene_tirelire`, `scene_sablier`, `scene_vocabulaire`,
  `scene_personnage`.
- **Image** (11/12/2026 ; au catalogue ; `video/famille_image.py`) : une
  photo fixe en Ken Burns lent, de `depart` à `arrivee` (zoom de 1 à 1,35,
  0,04/s au plus ; centre à 0,45 unité/s au plus ; jamais de bord vide,
  `cadre_utile` écarte les marges d'un scan). Désigner = assombrir doucement
  le reste (`zone_k`, 58 %, bord doux), sans bulle ni flèche. Licence :
  l'image et sa ligne dans le `credits.md` de son dossier, domaine public, CC0 ou
  fourni par l'utilisateur, sinon le build s'arrête ; crédit automatique en
  pied à droite. **R6** : le mouvement fait vivre l'écran, mais 8 s au plus
  sans zone nouvelle. **Titre facultatif** ; légende facultative de lieu et
  de date (`lieu`, en petit en pied à gauche) ; **trois mots au plus**,
  légende et titre compris. **Bandeaux** du fond de la charte à 80 %, bords
  francs, sur toute la largeur : en pied (0,20 au-dessus de la ligne
  légende / crédit) et, quand il y a un titre, en tête ; la source en
  `INK_SOFT` (MUTED n'atteint pas 4,5:1 sur le bandeau au-dessus d'une photo
  claire). **Contrôle de contraste au rendu, bloquant** : chaque texte
  contre les pixels rendus qui l'entourent (0,04 à 0,16 unité), image par
  image de sa pose à la fin du plan, 5e centile, refus sous 4,5:1
  (`build._render_un`, `famille_image.fautes_contraste`). Rendu : recadrage
  affine en flottants à la résolution de sortie (pas de saut d'un pixel),
  l'image tenue pour animée par une voie `Porte` (sinon Cairo la fige).
  Essai figé « pas encore vu à l'écran » : `image_bourse` (Bourse de New
  York, 1920, Library of Congress, domaine public).
- **Budget de texte, R11** (12/12/2026, étape 4 d'Alexandre après l'EP003
  jugé saturé de texte ; `fautes_budget_texte`, `mots_ecran`, `part_typo`,
  `TEXTE_MOTS_MAX` = 3, `TYPO_PART_MAX` = 0,25, build.py) :
  - **Trois mots au plus à l'écran au même instant, titre compris**, dans
    toutes les familles et en `typo_cinetique`. Hors compte : ce qu'écrit un
    graphique chiffré (valeurs du moteur, titres d'axes, légendes, noms
    d'éléments : `option_k`, `noeud_k`, `lien_k`, colonnes, groupes,
    pertes) et la source (`bas`, `source_g`) partout. Comptent : titre et
    encarts `centre` d'un graphique ; tout texte d'une typographie, d'un
    fond animé, d'un b-roll, d'une `Scene`, d'une `Image` (leurs règles de
    trois mots, déjà là, restent).
  - Jugé sans rendu, au calendrier du plan (`collisions`, donc aussi
    `controle.py` et chaque plan d'un segment à deux plans) : un texte
    compte de son arrivée à la fin de sa sortie en fondu, ou à la fin du
    plan ; un texte que le moteur ne marque pas (centre d'un fond animé ou
    d'un b-roll, flèche, valeurs successives) compte de son instant à la
    fin du plan. Le refus donne le pire instant, le nombre et les textes.
  - Comptage (`mots_ecran`) : un nombre groupé ou décimal est un mot
    (« 1 249 », « 0,12 »), une élision ou un trait d'union aussi ; un signe
    seul n'en est pas (€, %, +, =, →, ·).
  - Refus pour un script au catalogue actuel et un plan d'essai, remarque
    pour un script antérieur (`noter_t`) : l'EP003 passe le check (29 plans
    signalés sur 29, de 4 à 17 mots).
  - **Part de la typographie** : `make check` l'écrit toujours ; au-delà
    d'un quart de la durée de l'épisode, au montage, refus pour un script
    au catalogue actuel, remarque pour un script antérieur (décision
    d'Alexandre du 12/12/2026). EP003 : 285,4 s sur 549,0 s, 52,0 %,
    remarque ; vérifié en refus sur une copie temporaire de l'EP003 marquée
    au catalogue actuel.
  - Exemples du catalogue raccourcis. Plans d'essai figés : leurs textes ne
    changent pas (rien ne change au rendu ; calendriers identiques), mais
    `controle.py` en refuse désormais 28 sur 35 sur ce point (passent : les
    cinq `Scene`, `image_bourse`, `manque_grille_icones`). **Conséquence** :
    `--nouvelle-version` d'un de ces plans est refusée par `_essai_refus`
    tant que son texte n'est pas raccourci. **Décision d'Alexandre
    (12/12/2026)** : on raccourcit leurs textes lors de leur prochaine
    version ; aucun n'entre dans `REFUS_ANCIENS`.
  *Pourquoi* : l'EP003 montrait jusqu'à 17 mots à la fois, et sa
  typographie tenait plus de la moitié de l'épisode.
- **Compteur** (12/12/2026, étape 5 ; validé à l'écran le jour même avec
  deux ajustements ; au catalogue ; `video/famille_compteur.py`) : un seul
  montant en très grand (Inter Display, chiffres de largeur égale), la date
  ou la durée dessous (« 20 ans » : unité écrite par le moteur), une
  étiquette de trois mots au plus, titre facultatif, pas d'encart. Couleur
  de l'étape au départ de son défilement (virage 0,35 s) : `NEG` pour une
  perte, ambre pour un gain, blanc si neutre ; nature par défaut selon le
  sens, et une perte qui monte ou un gain qui descend arrête le build.
  Révélations `depart` (surgit) et `etape_k` (tracé : la valeur est atteinte
  sur son mot, départ 6 s avant au plus).
  - **Montants intermédiaires** (règle d'Alexandre) : défilement par année
    (`defilement: "par_annee"`, chaque montant est celui du modèle à la date
    affichée) **seulement avec un `modele` déclaré** (`composee` ou
    `simple`, taux par unité de temps, recalculable dans `recherche.md`),
    qui doit retrouver chaque valeur sourcée à l'écriture près ; `make
    check` refuse sinon (`fautes_modele`), quel que soit l'âge du script —
    la famille est nouvelle. Sans modèle (données observées), défilement
    continu : la date s'efface (0,2 s) avant que le montant roule, revient à
    l'arrivée avec la date de la valeur sourcée ; aucun montant
    intermédiaire n'est montré avec une date.
  - **Alignement** (demande d'Alexandre) : montant, date et étiquette
    centrés sur le même axe, celui de la valeur la plus longue ; la
    première version calait le montant par son bord droit, d'où un décalage
    visible quand il perdait un chiffre.
  - Contrôles : ancres admises, une étiquette, montant et date à 0,15 du
    bord pour la valeur la plus longue, R6 (chaque défilement est une
    animation : entre deux, rien ne bouge), sens (état de fin de chaque
    étape), R11 (l'étiquette compte).
  Essai figé **pas encore vu à l'écran** après les deux ajustements :
  `essai_compteur_frais` (10 000 € → 7 543 € en 20 ans à 1,4 % de frais,
  modèle composé).
- **Frise** (12/12/2026, étape 5 ; validée à l'écran le jour même avec deux
  réglages ; au catalogue ; `video/famille_frise.py`) : une ligne du temps
  et 2 à 5 événements (point et date sur `evt_k`, libellé de trois mots au
  plus et couleur de nature sur `libelle_k`, ou 0,5 s après). Les dates
  sont à leur distance réelle ; la ligne avance par morceaux et atteint
  chaque date sur son mot (une première version la traçait d'un coup en
  0,3 s, sa durée plafonnée par la date suivante). Ancres `titre_haut` et
  `bas` seulement.
  - **Réglages d'Alexandre** : titre facultatif ; les libellés comptent
    dans le budget R11 (`fautes_budget_texte` : ancre `libelle_k` d'une
    Frise) ; un seul libellé à la fois — le précédent s'efface en 0,4 s,
    fondu qui *finit* à l'arrivée de l'événement ou du libellé suivant (un
    fondu qui y commencerait chevaucherait le suivant de 0,4 s, et le
    budget le compterait), et laisse son point coloré.
  - Contrôles : ancres, trois mots par libellé, dates et libellés dans
    l'image et écartés de 0,15 entre voisins, R6, sens, R11.
  Essai figé **pas encore vu à l'écran** après les réglages :
  `essai_frise_crise` (sans titre ; avec « Crise de 2008 », cinq mots à
  l'arrivée de « La chute » : refusé, vérifié).
- **Scene, éclairage et contact** (12/12/2026, après les pilotes S10 et S14
  de l'EP003 ; décision d'Alexandre ; `video/famille_scene.py`) :
  - **Liseré** : le liseré gravé d'une pièce (couleur du fond) est marqué
    `lisere` et retiré de tout ce que juge le code de sens (`_sans_lisere`).
    Avant, une pile de pièces allumée était toujours refusée (« gain
    dessiné en #0F1319 »).
  - **`s_allumer`** : `"neutre"` s'éclaire en vert d'eau ; l'ambre est
    réservé à un `"gain"` déclaré (le moteur changeait un neutre en gain,
    et le catalogue disait « ambre par défaut »). L'éclairage est un halo
    et le contour (le cerne pour des pièces), jamais une recoloration : le
    remplissage et le niveau gardent leur couleur. Le sens ne juge que ce
    qui éclaire (`_eclairage`). `make check` refuse un objet allumé dont le
    niveau n'est plus lisible (remplissage à moins de 0,30 de la couleur de
    l'éclairage ou du fond, RGB).
  - **Contact** : entre objets, chaque état tenu est comparé halo compris.
    `glisser_vers` vers un objet s'arrête à 0,6 de lui et à 0,20 halos
    compris (au-delà de la marge de 0,15).
  - S14 (plan a) reste refusé après correction, à bon droit : la pile
    s'arrête à 0,20 du halo de l'immeuble, puis `action_6` (`grandir`
    1,15) élargit ce halo de 0,22 et le fait toucher la pile. À reprendre
    dans le script.
- **Compteur, mode « quantité »** (12/12/2026, demande d'Alexandre ;
  `famille_compteur.Quantite`) : un nombre sans date, un seul défilement
  rapide (1 s, de 0,5 à 1,5 s) qui atteint la valeur sourcée sur son mot
  (révélation `valeur`). Les valeurs intermédiaires défilent en gris
  (`MUTED`) avec le fondu d'entrée, sur une courbe franche jusqu'au bout
  (`ease_out_sine` : une première version en `ease_out_cubic` traînait près
  de la cible, « 146 342 € » restait lisible) ; seule la valeur atteinte
  prend sa couleur pleine, en 0,2 s. `etapes`, `temps`, `modele`,
  `defilement`, `interpolation` arrêtent le build ; une durée hors de 0,5 à
  1,5 s aussi. Cas réels : EP003 S05 (1 249 entreprises) et S13 (plafond
  de 150 000 €), essais figés **pas encore vus à l'écran** ; S05 et S13
  restent en typographie dans le script actuel.
- **Image : crédit et légende avec l'image** (12/12/2026, décision
  d'Alexandre ; `famille_image.Image`, `scenes.add_overlays`) : le crédit
  n'est plus posé dès 0 s, il entre en fondu avec l'image (sur la
  révélation `image`, `ENTREE_RT`) ; la légende `lieu` n'entre jamais avant
  l'image (`cues.meta["pas_avant"]`). `fautes_image` refuse un crédit ou une
  légende affiché avant son image. *Pourquoi* : sur EP003 S20b, le crédit
  restait seul sur fond noir pendant une seconde, de l'entrée du plan b à
  l'arrivée de l'image. Effet sur `essai_image_bourse` : le crédit arrive
  en fondu avec l'image (0 à 0,8 s) au lieu d'être là dès la première image
  - une ligne de plus au calendrier, images différentes dans la première
  seconde.
- **Plan b : élément pendant le fondu d'entrée** (12/12/2026, décision
  d'Alexandre ; `briefs.sous_plans`, `build.collisions`) : une révélation du
  plan b dont le mot tombe entre le début du fondu et sa fin (0,4 s) est
  posée à la fin du fondu (`FONDU_PLANS`), au lieu d'être refusée ; le plan
  garde la trace sous `_recales`. Refus seulement si elle n'arrive plus avant
  la révélation suivante. Les overlays (titre, noms, source) ne sont pas
  touchés : ils entrent avec le plan (`essai_deux_plans` les pose dans le
  fondu). *Pourquoi* : le décalage écrit à la main sur S20 (image à 12,9 s
  au lieu de 12,86 s, sur son mot) serait annulé par un nouveau recalage sur
  l'audio. La règle du 17/11/2026 (premier tracé après le titre et les axes)
  reste.
- **Flaques et cadres d'accent** (12/12/2026, après les rendus de S10 et
  S14 de l'EP003 ; décision d'Alexandre) :
  - **Flaques** (`famille_scene._pieces_qui_fondent`) : les pièces d'un
    `fondre` tombent à droite de l'objet si les flaques y restent dans
    l'image (0,15 du bord) et loin des autres objets entrés (halos compris,
    0,15) ; sinon à gauche ; sinon à droite, et `make check` refuse. La boîte
    d'une flaque est celle de son dessin (pièce étalée de 1,35 en largeur,
    affaissée à 0,32). `make check` refuse des flaques à moins de 0,15 du
    bord, au repos et au zoom de la caméra. Vu sur S10 (plan b) : flaques à
    0,05 du bord droit, coupées par la caméra ; elles tombent maintenant à
    gauche de la tirelire, sans réécriture.
  - **Cadre d'accent** (`components._sur_la_base`) : il ne descend jamais
    sous la ligne de base sur laquelle repose son élément (lignes marquées
    `ligne_base` : `Frame.baseline`, bases de `Comparaison`) ; il s'arrête
    sur elle. `make check` refuse le contraire
    (`components.fautes_cadres_base`). Vu sur S14 (plan b) : le cadre de
    « 100 » descendait de 0,16 sous la base.
- **Images d'un épisode** (12/12/2026, décision d'Alexandre ;
  `famille_image.dossier_images`) : pour un segment d'épisode, le moteur
  cherche l'image dans `episodes/EPxxx/images/` de cet épisode, **et
  seulement là**, avec le `credits.md` de ce dossier. Le segment porte son
  dossier d'épisode sous `_ep` (posé par `briefs.with_voice`, propagé aux
  plans a et b). `video/outils/essais/images/` reste réservé aux plans
  d'essai (`"role": "essai"`, ou un identifiant `essai_…`, comme les
  références figées). Plus de dossier `images/` à la racine, ni de variable
  `CNE_IMAGES`. Un segment sans épisode ni rôle d'essai n'a pas d'images : le
  build s'arrête.
- **Scene, scène continue d'un plan à l'autre** (12/12/2026, demande
  d'Alexandre, point 3 ; pilote, puis **validé à l'écran le 12/12/2026** sur
  `scene_suite` et sorti du verrou : `_pilote` n'est plus exigé, fiche au
  catalogue sous `Scene`) :
  - **`"present": true`** sur un objet : à l'écran dès 0 s, sans entrée
    (une action d'entrée sur lui est refusée), dans l'état que donne
    **`"etat"`** : `niveau` (0 à 1), `allume` (`true` = neutre, ou une
    nature), `facteur` (0,3 à 2,5), `sable` (part passée en bas, sablier).
    Une autre clé arrête le build ; `etat` sans `present` aussi. Allumé en
    gain ou perte, il entre dans le code de sens dès 0 s.
  - **Décor `plafond`** (`{"y": …}`, de -1,2 à 2,4) : une ligne pointillée
    horizontale, présente dès 0 s ou tracée sur la révélation `plafond`.
    Obstacle pour les étiquettes ; son libellé se pose sur l'ancre
    `plafond` (au-dessus de la ligne, à droite) et compte au budget R11.
  - **Contrôle de continuité** (`build.fautes_suite`) : un plan marqué
    `"suite": true` (plan b d'un segment, ou segment qui suit un autre)
    commence exactement où le précédent s'arrête. Chaque objet visible à la
    fin est `present` au même numéro, même forme, même place et taille (à
    0,02, halo exclu), même niveau, éclairage (et sa couleur), sable ; le
    plafond à la même hauteur ; pas de caméra dans le plan qui précède.
    Refus vérifiés : niveau différent, objet absent, déplacé, éteint,
    plafond absent, caméra, entrée d'un objet présent (et, tant qu'il
    était pilote, sans `_pilote`).
  - À la coupe, les textes du plan `suite` posés avant la fin du fondu
    enchaîné (titre, source) sont déjà là, sans fondu d'entrée.
  - Correction du rendu : les pièces remplacées d'un dessin deviennent
    invisibles (`Objet.appliquer`). Cairo garde la liste des pièces relevée
    au départ du jeu ; un objet présent dès 0 s y laissait son dessin de
    départ, fantôme sous ses gestes (vu sur la planche).
  Essai : `video/outils/essais/scene_suite.json` (tirelire, plafond,
  `grandir` puis `se_remplir` après la coupe), vu par Alexandre (« la coupe
  ne se voit pas »), non-régression complète passée
  (`build/non_regression_suite.log`, `CODE_FIN=0`) ; figé en référence
  avec la mention **pas encore vue à l'écran**, à sa demande.
- **Scene : contact au même instant, continuité révélations appliquées**
  (13/12/2026, décisions d'Alexandre après le contrôle strict de l'EP003 ;
  `famille_scene._occupations`, `_contact`, `_construit`) :
  - **Contact entre objets** : jugé seulement sur ce que deux objets occupent
    au même instant. Chaque objet a ses plages : un état tenu occupe sa
    boîte de la fin d'un geste au début du suivant, un geste occupe l'union
    de ses boîtes de départ et d'arrivée (glissement, croissance, éclairage
    qui monte, chute) ; rien avant l'entrée, rien après un `fondre` qui
    efface. Marge de 0,15, sans halo puis halos compris, comme avant. Avant,
    chaque état tenu de l'un était comparé à chaque état tenu de l'autre
    (et, sans halo, l'enveloppe de tous ses états). *Pourquoi* : EP003 S20b,
    le personnage allumé sur « est acheté » était jugé contre la main à une
    place qu'elle avait quittée sur « neuf heures » ; ces deux états ne
    coexistent jamais. Les vrais contacts restent refusés : S20 tel quel
    (main à 0,11 du personnage, sans halo) l'est dans ses deux plans ; sur
    une copie, la main arrêtée à x = −0,05 est refusée halos compris, à
    x = +0,10 acceptée (l'ancien code la refusait pour le plan b).
  - **Continuité** (`etat_fin`, `etat_debut`) : chaque plan est construit
    comme au rendu, ses révélations appliquées (`briefs.resolve`), et un
    segment ordinaire avec la voix réelle (`_bouts_du_segment`). Avant, le
    brief brut était construit : un plafond tracé sur son mot
    (`"present": false`) arrêtait le contrôle (« continuité non jugée »,
    EP003 S20). S20 est maintenant jugé : la continuité tient.
  Effet sur l'EP003 (`make check`) : S20 passe de trois refus à deux (les
  deux contacts réels) ; rien d'autre ne change.
- **Scene : gestes brefs, `barrer`, on éclaire sans repeindre** (13/12/2026,
  décisions d'Alexandre après les rendus de S10 et S20 de l'EP003, jugés
  lents ; `famille_scene.py`) :
  - **Gestes brefs** : durées par défaut de l'ordre de 0,4 s (`ACTIONS` :
    apparaître, grandir, rétrécir, glisser, s'allumer, barrer 0,4 s ; tomber
    0,5 ; empiler 0,8 ; fondre 0,9 ; actions continues 1 s), sur une courbe
    franche (`FRANCHE` = `ease_out_cubic`, au lieu de `smooth` et
    `ease_in_out_cubic`). Surtout, un geste ne s'étire plus jusqu'au mot
    suivant : avant, toute révélation calée donnait au geste l'intervalle
    entier (1,5 s au plus, 6 s pour une action continue) et sa durée par
    défaut ne servait jamais dans un script. `"duree": s` sur une action
    quand le sens l'exige (0,2 à 1,5 s, 6 s pour une continue ; refus
    sinon), bornée par la révélation suivante.
  - **`barrer`** : une croix franche, une branche puis l'autre, sur l'objet
    qui reste visible dessous, jusqu'à la fin du plan. Neutre par défaut
    (`INK_SOFT`) ; `perte` en `NEG`, jugée par le code de sens ; un gain
    arrête le build ; un objet ne se barre qu'une fois. `etat` d'un objet
    présent : `"barre"` ; la continuité compare la croix et sa couleur.
  - **On éclaire, on ne repeint pas** : le `personnage` allumé garde sa
    couleur, seul son halo s'éclaire (avant : la silhouette entière virait
    au vert d'eau). `make check` refuse tout objet allumé dont une surface
    pleine change de couleur (`_surfaces_repeintes` : dessin allumé contre
    dessin éteint ; ni halo, ni point du tracé, ni croix). Vérifié : l'ancien
    dessin est refusé sur `essai_scene_personnage` et EP003 S20b, le nouveau
    accepté.
  - **Couleurs de passage** : un objet éteint prend d'emblée la couleur de
    son éclairage (elle partait de l'ambre par défaut : le contour passait
    par un blanc crème, mesuré à (215, 220, 193) sur S10 et S20) ; les pièces
    qui fondent restent bleues en vol et passent au `NEG` en touchant le
    sol (avant, un mauve entre les deux).
  Effets : les cinq essais `Scene` figés changent de calendrier (durées des
  gestes seulement), à refiger par `--nouvelle-version` ;
  `essai_scene_tirelire` porte `"duree": 4.0` sur son remplissage
  (« lentement »), sans quoi R6 le refusait (5,6 s figées). Refigés le
  14/12/2026 (non-régression complète passée), avec le nouvel essai
  `essai_scene_barrer` (planche vue par Alexandre) : tous **pas encore vus
  à l'écran**. EP003 : S10, S14 et S20 passent en
  strict (plus long intervalle 3,09 s, S20).
- **Frise : des durées** (15/12/2026, demande d'Alexandre pour l'EP003
  S13 b, « avant 5 ans » ; `famille_frise.py`) : `"unite"` (`ans`, `mois`,
  `semaines`, `jours`) écrit les temps comme des durées, « 0 an », « 5 ans »,
  singulier sous 2 (« 1,5 an »), espace insécable avant l'unité ; une unité
  inconnue arrête le build. Sans unité, rien ne change (non-régression sans
  rendu identique). Essai `essai_frise_duree`, non figé. S13 b reste refusé
  pour deux fautes qui ne tiennent pas à l'unité : « ETF monde admis » sort
  de l'image par la gauche, et « Avant : fermeture » est encore à l'écran
  quand « ETF monde admis » arrive (libelle_1 révélé après libelle_2 :
  5 mots).
- **Frise : écart et accent** (15/12/2026, demande d'Alexandre : EP003 S23 b
  restait figé 5,9 s après son dernier libellé ; `famille_frise.py`,
  `components.py`, `build.py`) :
  - `"ecart": {"entre": [i, j], "etiquette": e, "nature": n}`, révélé par
    `gap` : une accolade sous les dates, d'un point à l'autre ; l'étiquette
    (facultative, trois mots au plus) compte dans le budget (ancre
    `ecart`) et suit la règle d'un seul libellé à la fois. Neutre par
    défaut ; perte ou gain colorent l'accolade et l'étiquette, jugées par
    le code de sens. Un `entre` invalide arrête le build.
  - L'accent commun est branché sur la `Frise` (elle était enregistrée
    après l'enrobage des familles) : `evt_k` (point, date, libellé), `axe`,
    `gap`. **Correction de l'accent** : un objet déjà effacé (`Efface`, le
    libellé d'une frise) n'est plus estompé à 45 % (l'estompe le faisait
    revenir) ni compté dans le cadre. Seule la `Frise` efface des objets
    avant l'accent : rien d'autre ne change (non-régression sans rendu
    identique).
  Essai `essai_frise_ecart`, non figé. Vérifié sur une copie d'EP003 S23 b
  avec écart « 34 ans » et accent sur `evt_1` : aucune faute ; étiquette de
  4 mots refusée ; `entre: [2, 1]` et accent inconnu arrêtent le build.
- **Après le rendu de l'EP003 v2** (16/12/2026, décisions d'Alexandre) :
  - **Cadre d'accent et nom** : le cadre d'un accent sur un nœud de `Flux`
    englobe son nom (overlay `noeud_k`) sans le couper ; il s'agrandit une
    fois les overlays posés (`components.englober_noms`, appelé par
    `scenes.add_overlays`). Vu sur S01 « Un ETF » et S09 « Dépositaire ».
  - **Défilement** : dans `Erosion`, la valeur qui monte ou descend s'écrit
    avec les décimales de la valeur où elle arrive (S22 : « 34,50 » en
    montant vers « 1 000 »). `Compteur` le faisait déjà.
  - **Dollar dans `Erosion`** : `"format": "dollar"` écrivait déjà
    « 1 000 $ » ; il est désormais au catalogue (S22 : 1 000 $ → 422 $).
  - **L'ambre est réservé au gain** : `make check` refuse une série
    (`LineChart`, `Areas`), une barre (`Bars`) ou une jauge (`Comparaison`)
    en ambre qui n'est pas déclarée `"gain"`, couleur par défaut comprise ;
    remarque seulement pour un script antérieur. `LineChart` et `Areas`
    gagnent `natures` (une par série, la nature l'emporte sur `couleurs`).
    Sur l'EP003 (f1971d6a) : S05 b, S08 b, S14 b, S21 refusés. Les essais
    `linechart_log`, `linechart_sans_etiquettes`, `linechart_y_min`
    déclarent leur série ambre en gain (rendu inchangé) ; ils restent
    refusés pour le budget de mots, comme avant.
  Non-régression sans rendu : calendriers inchangés ; seul
  `essai_linechart_log` diffère (son fichier d'essai), à refiger.
- **Bars : noms de catégories** (16/12/2026, EP003 S17 et S19 : barres
  numérotées et légende « 1 banque · 2 courtier en ligne · 3 application ») :
  `"noms"`, un par catégorie, s'écrit sous chaque barre à la place du
  numéro, centré, sur deux lignes au plus (le cadre remonte d'autant) ; un
  nom trop long ou un compte faux arrête le build. Hors budget de mots
  (noms d'éléments). Les lignes d'un même nom ne se jugent pas entre elles
  au placement (`bloc`). Sans `noms`, rien ne change. Essai
  `essai_bars_noms`, non figé ; copie d'EP003 S19 avec `noms` et sans
  `axe_x` : aucune faute.
- **Références refigées** (16/12/2026, après la non-régression complète
  `build/nr_ambre_complete2.log`) : `essai_linechart_log` v6 (natures gain ;
  titre « Essais mensuels » et encart « 1871-2003 », trois mots au plus,
  données et calendrier inchangés) ; `essai_mise_en_page_erosion_encarts`
  v3 par `--images-seules` (défilement sans décimales parasites ; plan
  refusé depuis la règle des deux encarts, fichier et calendrier
  inchangés). Toutes deux pas encore vues à l'écran.
- **Scene : noms d'objets** (16/12/2026, EP003 S11 : « CTO », « PEA ») :
  `"nom"` par objet, trois mots au plus, posé sous l'objet par la même
  mécanique que les libellés `objet_k` (placement, évitement des objets et
  des autres libellés, zoom compris). Il arrive avec l'objet, ou sur sa
  révélation `nom_k`, jamais avant l'objet ; hors du budget de trois mots.
  Le build s'arrête pour un nom trop long, un `nom` doublé d'un encart
  `objet_k`, un `nom_k` sans `nom`, un `nom_k` avant l'objet. Essai
  `essai_scene_noms` (S11, non figé). `essai_bars_noms` figé v1 (pas encore
  vu à l'écran).

**Application** : relire le catalogue avant de toucher une famille ; ne jamais
réintroduire l'anticipation des barres ni une dérogation R6 sans accord ; ne
jamais sortir une famille de `PILOTES` sans validation à l'écran.

## Carnet (à traiter plus tard)

Défauts vus à l'écran, notés pour une session à venir : ni corrigés ni
couverts par le check. Une entrée se retire quand elle est traitée.

- **Marque de coupure contre sa graduation** (17/11/2026, EP004 S10 plan a,
  `"y_min": 95`, EP004_v2 du 17/11) : les deux traits obliques de la marque
  de coupure (`COUPURE_HAUT` = 0,22, components.py) touchent le « 95 » de la
  graduation basse. À écarter (plus haut, ou plus à droite sur l'axe), et à
  faire vérifier par le check comme un texte du graphique.
- **Encarts d'une colonne non alignés** (17/11/2026, EP004 S24, Comparaison,
  rendu du 17/11) : les deux encarts `centre` sont centrés dans la colonne,
  chacun sur sa propre largeur — bords gauches à 2,65 et 3,31. Encore le cas
  après le passage de S24 en Comparaison. À aligner sur un même bord gauche
  (ou une même largeur) dans la colonne des encarts.
- **Cadre d'accent d'`Erosion` plus étroit que la valeur** (16/12/2026,
  EP003 S22, `EP003_v2.mp4` md5 5c81ac27…) : le cadre sur la colonne
  restante a la largeur de la barre ; « 422 $ », plus large, est traversé
  par ses bords verticaux (le « 4 » et le « $ »). À englober la valeur,
  comme le cadre d'un nœud de `Flux` englobe son nom.
- **Voix coupée en plein son à la fin d'un bloc** (16/12/2026, après la
  sortie de l'EP003 ; EP003 S20, sous-titre 129) : le bloc B2 d'ElevenLabs
  s'arrête 75 ms après le début d'un souffle parasite (2 à 15 kHz, environ
  −16 dB), sans fondu : « tss » puis clic, déjà dans la v1. Corrigé à la
  main pour l'EP003 (S20 coupé à 24,865 s, fondu de 10 ms, silence porté à
  1,433 s ; original `audio/S20_original_ElevenLabs.wav`). À faire dans le
  moteur : à l'assemblage de la voix, couper chaque segment peu après la fin
  de sa voix selon l'alignement, avec un court fondu, et le signaler. Le
  bloc B1 finit lui aussi au-dessus du silence (−42 dB).
  **Jamais sur la fin d'alignement d'un mot qui finit par une occlusive**
  (t, p, k, d, b, g ; 18/12/2026) : l'alignement s'arrête à la voyelle et
  ignore l'occlusion et l'explosion. Le correctif manuel de S20, coupé à
  24,865 s, tombait dans l'occlusion du « t » de « chute » (de 24,780 à
  24,873 s) et supprimait l'explosion (24,873 à 24,881 s) : on entendait
  « chu- ». La coupe automatique doit chercher dans le signal la fin réelle
  de l'explosion (bouffée d'aigus brève après le silence d'occlusion) et
  ajouter une marge (de l'ordre de 30 ms) avant le fondu.
- **Sigles dans la voix de l'EP003** (16/12/2026, relevés par Cowork, à
  traiter plus tard, sans régénérer la voix de l'EP003) : PEA dans S27,
  MSCI dans S14 (« MSCI World »), BNP dans S14 (« BNP Paribas »), EUR et
  USD dans S14 et S15 (« EUR ou USD »). La préparation TTS les épelle
  (`tts_manifest.json` : P.E.A., M.S.C.I., B.N.P., E.U.R./U.S.D.). Revoir
  la règle de normalisation des sigles pour les épisodes suivants.

## Règles git

- Un commit par changement logique, directement sur `main`.
- Titre court en français sans accents (« R6 et controle final mesures en
  pixels »), corps qui dit quoi et pourquoi, chiffres vérifiés à l'appui, ligne
  `Co-Authored-By`.
- `git add` sur chemins explicites seulement, jamais `-A`.
- On n'indexe que ses propres fichiers, jamais les modifications d'Alexandre en
  cours ni les fichiers de `episodes/` produits par Cowork, sauf autorisation
  explicite et nominative.
- Aucune commande git qui touche aux fichiers de travail (`reset --hard`,
  `checkout`/`restore` sur un chemin, `clean`, `stash`) : si l'une semble
  nécessaire, s'arrêter et demander (règle écrite par Alexandre le 18/10/2026).
- Pour séparer deux chantiers dans un même fichier : `git apply --cached` d'un
  patch filtré (n'écrit que l'index). Pour vérifier l'état committé :
  `git archive HEAD | tar -x` dans un dossier temporaire.
- Lancer `python video/non_regression.py` avant tout commit qui touche le moteur,
  et le citer dans le message.
- Les médias (wav, mp3, mp4), `build/` et `video/` des épisodes, et
  `config/secrets.env` sont ignorés par git.
- Ne jamais demander de coller un mot de passe ou un jeton dans la conversation.
- **Fin de session** (règle du 19/10/2026) : à la fin de chaque session où il y a
  eu un commit, `git push`, puis confirmer à Alexandre que `origin/main` pointe
  sur le même commit que `main`. Dépôt distant :
  `https://github.com/AlexEllia/clair-net-enrichi`. Les médias, builds et
  secrets ne sont pas sur GitHub : ils se sauvegardent autrement.
- Après chaque épisode publié : lancer outils/sauvegarde_medias.bat.
  (Copie additive de `episodes\` vers
  `%OneDrive%\Sauvegardes\clair-net-enrichi\episodes\`, journal horodaté dans
  `...\clair-net-enrichi\journaux\`. `config/secrets.env` n'y est pas : il se
  garde dans un gestionnaire de mots de passe.)
- Les outils de contrôle réutilisables vivent dans `video/outils/` (épisode en
  argument, aucun chemin en dur), jamais dans un `build/` ignoré par git.

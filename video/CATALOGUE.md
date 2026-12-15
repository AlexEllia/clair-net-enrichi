# Catalogue des composants visuels — Clair net enrichi

Ce document dit ce que tu peux écrire dans `manim_brief` pour un segment
`"type_visuel": "manim"`. Tout ce qui n'y figure pas n'existe pas : le moteur
de rendu refusera le segment. N'invente ni nom de composant, ni nom
d'élément, ni paramètre.

---

## 1. Les règles, avant tout

**R1 — Un composant du catalogue, et rien d'autre.** `manim_brief.composant`
prend l'un des noms de famille listés en section 4 comme *disponibles*.
Jamais un nom décrivant l'usage (`two_growth_curves`, `tipping_year_bars`…) :
l'usage se règle par les paramètres de la famille.

**R2 — Des éléments du catalogue, et rien d'autre.** Chaque
`revelations[].element` est un nom listé pour la famille choisie, écrit
exactement (`series_1_point_2`, `bar_3`), jamais un nom descriptif
(`curve_high_rate_y30`, `bar_lowest_rate`).

**R3 — Aucun chiffre calculé ni déduit par le moteur.** Chaque nombre écrit
à l'écran vient tel quel de `donnees` ou d'un paramètre du brief. Le moteur
ne fait aucune soustraction, aucun rapport, aucun arrondi. Si tu veux qu'un
écart, un multiplicateur ou un total s'affiche, écris sa valeur, et elle
doit figurer dans les sources du segment. Vérifie ce que la valeur mesure :
« multiplié par 4,3 » décrit un capital, pas l'écart entre deux courbes.

**R4 — Une révélation nommée par valeur énoncée.** Tout chiffre que la voix
énonce et que le visuel illustre doit être lisible à l'écran au moment où
la voix le dit. Pour chaque valeur de `donnees` que la voix énonce, écris
une révélation qui nomme cette valeur (`series_k_point_j` pour une courbe,
`bar_g` pour une barre, `band_g` pour une bande, `value_g` pour une jauge,
`link_k` pour un montant de flux, `depart`, `marche_k` et `arrivee` pour une
`Cascade`, `groupe_k` pour une `Grille`, `points` pour une `Distribution`, `capital`, `perte_k`, `cumul` et `reste`
pour une `Erosion`, `action_k` pour une `Scene`, `depart` et `etape_k` pour un `Compteur` (`valeur` en mode quantité), `axe`, `evt_k` et `libelle_k`
pour une `Frise`), calée sur le mot qui l'énonce (section 2).
Sinon le visuel n'illustre rien.

**R5 — Première donnée tôt.** La première révélation de donnée tombe dans
la première phrase du segment, avant 4,5 s, idéalement vers 3 s. Le cadre
du graphe est du décor : il se construit en 1 à 4 s et s'efface devant le
premier tracé, qui commence à bouger dès que le cadre est posé. Si la phrase
d'ouverture n'a pas de chiffre, réécris-la pour qu'elle en porte un (voir
les exemples exemplaires, section 4). Évite aussi l'excès inverse : une
valeur énoncée dans la première seconde ne laisse le temps ni au cadre ni
au tracé.

**R6 — Pas de temps mort.** Entre deux révélations consécutives, l'écran
ne doit pas rester figé plus de 4 s. Tout dépend de l'élément qui vient :

- s'il **se trace** (courbe, barre qui monte, bande qui s'étend), il commence à bouger jusqu'à
  6 s avant son mot et comble l'attente : jusqu'à ~10 s entre deux valeurs
  énoncées restent vivantes. Une courbe comble moins : seulement la part de
  sa longueur qui précède le point énoncé ;
- s'il **surgit** (repère, accolade, annotation, ligne de référence), il ne
  bouge qu'à partir de son mot : il doit arriver moins de 4 s après la fin
  de l'animation précédente, soit ~4,3 s après une valeur et ~5,5 s après un
  autre surgissement.

R6 se juge sur ce que voit le spectateur : une fois le plan rendu, `make
check` mesure ses temps morts en pixels. Un fondu ne s'y voit qu'à ~20 %
d'opacité, soit ~0,5 s après son mot : vise 3,5 s au plus entre la fin d'une
animation et le mot suivant. Une courbe qui se trace lentement compte comme du
mouvement à chaque image, même si elle ne change que quelques pixels (mesure
du trait fin, 17/11/2026) : un long tracé n'est plus signalé « figé ».

**`make check` refuse** (code de sortie non nul) tout plan, quel que soit son
`type_visuel`, où plus de 4 s s'écoulent sans que rien de nouveau n'arrive à
l'écran, de la première image à la fin de la voix. Il le juge sans rendu, au
calendrier que le moteur posera : révélations, étiquettes, overlays, mises en
avant, argent qui circule sur un lien ou une jauge. Ce qui s'anime hors de
l'image ne compte pas. Le correctif est dans le script : une révélation ou
un overlay visible dans l'intervalle. L'écran de fin, animé en continu par le
moteur, n'est jugé qu'en pixels. Le calendrier est un peu plus indulgent que
les pixels (~0,5 s) : un plan qui passe le check peut encore être signalé une
fois rendu.

**Exception : la carte de mention.** Le plan `mention` est exclu de R6, dans
`make check` comme dans la mesure en pixels du build (carte de densité) : il
n'est ni refusé, ni compté dans les plages figées, ni dans le total. C'est une
respiration voulue — deux lignes, et une dérive de 2 % trop lente pour que la
mesure la voie. Le build écrit quand même ce qu'il y mesure, sous la mention
« hors R6 ». Aucun autre plan n'a d'exception.

**`make check` refuse aussi toute faute de placement**, sans rendu, sur les
boîtes englobantes de ce que le moteur posera :

- un encart `centre` qui sort de l'image, ou qui recouvre un élément du
  graphique (barre, jauge, courbe, valeur, catégorie, axe), un libellé, ou
  un autre encart présent en même temps que lui — jugé de son arrivée à sa
  sortie. **Marge minimale : 0,15 unité** (20 px en 1080p) : un encart qui,
  sans rien recouvrir, s'approche à moins de 0,15 d'un élément, d'un libellé,
  d'un autre encart ou du bord de l'image est refusé de même, dans tous les
  plans (dans un script écrit contre une version antérieure du catalogue, il
  est seulement signalé) ;
- un libellé (titre, titre d'axe, nom d'option, de nœud, de lien, légende,
  source) qui sort de l'image, ou qui recouvre un autre libellé **ou s'en
  approche à moins de 0,15** ; pour `Flux`, un libellé qui recouvre un nœud,
  un montant ou le tracé d'un lien ;
- **un élément en mouvement qui passe sous un autre**, à n'importe quel
  instant de son animation, et pas seulement à sa place finale : un point qui
  tombe derrière un compteur, une valeur qui défile sur une colonne, une
  tranche qui glisse sous un montant, un texte qui monte sur un autre en
  apparaissant. Est en mouvement ce qui occupe une place qu'il n'aura plus à
  la fin de son animation (ce qui grandit dans sa place finale, une barre, un
  tracé, n'en est pas). Il est jugé contre tout ce qui est à l'écran au même
  instant et visible (20 % d'opacité au moins), dès que l'un des deux est un
  texte ; deux éléments graphiques peuvent se croiser (les points d'un
  histogramme entre eux). L'argent qui circule suit le tracé de son lien,
  déjà jugé ;
- une étiquette de valeur plus proche d'un autre point, d'une autre barre ou
  de la courbe d'une autre série que de ce qu'elle chiffre, ou à plus de
  0,60 unité de sa cible (voir `LineChart`).

Le moteur évite ces fautes de lui-même (section 3) ; quand il n'y arrive
pas — pas de place autour d'un nœud, libellé trop long — le refus nomme le
libellé : raccourcis-le, ou écarte les nœuds. Dans un script écrit contre une
version antérieure du catalogue, une faute venue d'une règle plus récente que
lui (marge de 0,15, mouvement) est seulement signalée.

**R7 — Pas de mots dans la scène.** Le graphe n'écrit que des chiffres et
les symboles € et %, et ne dessine que les pictogrammes du catalogue. Tout mot
passe par `overlay_texte` : titre, titres d'axes, légendes, source, noms des
options et des nœuds (section 3).

**R8 — Le cadre n'est pas une révélation.** N'écris pas de révélation pour
le cadre, la grille ou les axes : ils se construisent seuls avant la
première donnée.

**R9 — Pas de catégorie muette.** Sur une famille à catégories distinctes
— `Bars`, `Areas` en bandes, `Comparaison`, `Cascade`, `Erosion` —, chaque ligne de `donnees` est une catégorie
que la voix mentionne, et elle a sa révélation. Une catégorie que la voix ne
mentionne pas ne figure pas dans `donnees` : elle s'afficherait pendant que
la voix parle d'autre chose. Les courbes, elles, gardent leurs points
intermédiaires : ils sont sur le chemin du tracé. Le build signale toute
barre, bande ou jauge sans révélation.

**R10 — L'image dit le sens que dit la voix.** Ce qu'un élément dit au
spectateur — il gagne, il perd, il gagne moins qu'ailleurs, ou rien de tout
cela — se déclare dans le brief par sa **nature**, et c'est le moteur qui
en tire la couleur, le motif et le signe. Quatre natures :

| Nature | Ce que dit la voix | Couleur | Motif | Signe du montant | Exemple |
|---|---|---|---|---|---|
| `"gain"` | ce que l'on gagne | ambre (`INTEREST`, #F2B33D) | plein | « + », écrit par le moteur | « les intérêts vous rapportent 7 % » |
| `"perte"` | de l'argent qui **sort réellement** : frais, impôt, inflation, moins-value | `NEG` (#E2725B) | plein | « − », écrit par le moteur | « les frais vous prennent 1,2 % par an » |
| `"manque_a_gagner"` | un **écart défavorable avec une autre option**, sans perte réelle de capital | `MANQUE` (#BD6700, orange brûlé) | **pointillés** (trait) ou **hachures** (barre, case, zone), toujours | tel qu'il est dit : « −2 % » si la voix dit le moins, sans signe sinon | « étaler rapporte 2 % de moins que tout placer d'un coup » |
| `"neutre"` | ni l'un ni l'autre : un versement, un transfert, l'autre option qui l'emporte | celle de l'élément (bleu `CONTRIB` = ce que l'on verse, vert d'eau `TEAL` sinon) | plein | tel quel | « vous versez 200 € par mois » |

**L'ambre est réservé au gain** (règle du 16/12/2026). Une série
(`LineChart`, `Areas`), une barre (`Bars`) ou une jauge (`Comparaison`) qui
s'affiche en ambre doit être déclarée `"gain"` dans `natures` ; sinon `make
check` la refuse, **couleur par défaut comprise** (la deuxième série d'un
`LineChart` ou d'une `Comparaison` est ambre si rien n'est écrit). Pour un
élément neutre, écris sa couleur dans `couleurs` : `CONTRIB`, `TEAL`,
`WHITE_DIM`.

**Une perte n'apparaît jamais en ambre ni en bleu.** Ne confonds pas perte et
manque à gagner : il y a perte quand le capital du spectateur diminue ; il y a
manque à gagner quand il augmente moins qu'avec l'autre option. Dans le doute,
demande-toi si l'argent sort : s'il sort, c'est une perte ; s'il rentre, mais
moins, c'est un manque à gagner. Le manque à gagner porte **toujours son
motif**, pour se reconnaître sans la couleur (daltonisme, écran terne) : son
orange se distingue de l'ambre et du rouge d'abord par sa luminance, et sous
deutéranopie il se rapproche de `NEG` — le motif fait la différence.

Familles et nature : `Flux` (`nature` d'un lien : gain, perte ou neutre), `Bars` (`natures`),
`Comparaison` à ligne de référence (`reference` : manque à gagner ou perte),
`Comparaison` (`natures`), `Grille` (`nature` d'un groupe), `Distribution`
(`sous_seuil`), `Cascade` (`nature` d'une marche), `Compteur` (`nature`
d'une étape), `Frise` (`nature` d'un événement). `Erosion` est réservée aux
pertes réelles : un manque à gagner n'y entre pas. N'écris ni la couleur ni le
signe d'un gain ou d'une perte : la nature les impose.

**Un manque à gagner n'est jamais un lien de `Flux`.** Un lien montre de
l'argent qui va d'un nœud à un autre ; un manque à gagner n'est pas un
mouvement d'argent, c'est un **écart** entre deux options : rien ne circule.
Dessiné en flèche, il arrive sur le spectateur et se lit comme une somme
reçue — le contraire de ce que dit la voix (EP004 S07 et S22, plan du
15/11/2026). Montre-le par une famille qui compare : `Comparaison` (les deux
options côte à côte), `Bars`, `Cascade` (la marche qui manque), `Grille` ou
`Distribution`. `make check` refuse `"nature": "manque_a_gagner"` sur un
lien, quel que soit l'âge du script.

**Jamais une colonne à 0 à côté d'un manque à gagner : la référence est une
ligne.** Pour dire « étaler coûte 4 % par rapport à tout placer d'un coup »,
n'écris pas l'option de référence comme une valeur à 0 : une colonne vide à
côté d'une jauge à 4 % fait lire qu'étaler rapporte **plus**. L'option à
laquelle on se compare est un **repère** : une `Comparaison` à ligne de
référence (`"reference": {"option": k}`, voir sa fiche) la trace en pointillés
neutres et suspend l'écart dessous. `make check` refuse, dans toute famille
(`Comparaison`, `Bars`, `Grille`), une valeur à 0 placée à côté d'une valeur
en `"manque_a_gagner"`.

**`make check` refuse** un élément dont le dessin contredit sa nature : une
perte hors de `NEG` ou sans son signe moins, un gain hors de l'ambre ou sans
son signe plus, un manque à gagner hors de `MANQUE` ou **sans son motif**, et
un brief qui déclare une nature et une `couleur` contraire. `NEG` dit toujours
une perte : un lien tracé en `NEG` sans `nature` est refusé lui aussi (dans un
script écrit contre une version antérieure du catalogue, il est seulement
signalé).

**R11 — Trois mots à l'écran, pas plus** (règle du 12/12/2026). À aucun
instant l'écran ne montre plus de **trois mots** à lire, **titre compris**,
dans toutes les familles et en typographie (`typo_cinetique`).

- **Ne comptent pas** : ce qu'écrit un graphique chiffré — les valeurs que
  le moteur pose, les titres d'axes, les légendes, les noms de ses éléments
  (`option_k`, `noeud_k`, `lien_k`, colonnes, groupes, pertes) — et la source
  (`bas`, `source_g`), nulle part.
- **Comptent** : le `titre_haut` et les encarts `centre` d'un graphique,
  l'étiquette d'un `Compteur`, les libellés d'une `Frise` ;
  tout texte d'une typographie, d'un fond animé, d'un b-roll, d'une `Scene`,
  d'une `Image`.
- **Les textes se cumulent tant qu'ils sont à l'écran** : dans un plan
  `manim`, titre et encarts restent tout le plan ; en typographie, chaque
  texte reste jusqu'à ce qu'un quatrième prenne sa place. Un titre de trois
  mots ne laisse donc la place à aucun encart ; un titre d'un mot en laisse
  un de deux.
- **Comptage** : un nombre est un mot (« 1 249 », « 0,12 »), une élision ou
  un trait d'union aussi (« l'étalement », « États-Unis », « 2007-2009 ») ;
  un signe seul n'en est pas (€, %, +, =, →, ·, ?).
- Ce que la voix dit n'a pas à s'écrire : les sous-titres le font. Une idée
  sans chiffre se montre par une `Scene` ou une `Image`, pas par une phrase.

`make check` refuse au-delà, en donnant le pire instant, le nombre de mots et
les textes alors à l'écran (pour un script écrit contre une version
antérieure du catalogue, il le signale seulement : un épisode publié se
re-rend toujours).

**La typographie, un quart de l'épisode au plus.** `make check` donne la part
de `typo_cinetique` dans la durée de l'épisode et refuse au-delà d'un quart
(pour un script écrit contre une version antérieure du catalogue, il le
signale seulement ; EP003 : 52 %).

Les exemples de ce catalogue ont été raccourcis le 12/12/2026 ; leurs plans
d'essai figés gardent leurs anciens textes (figés au pixel près) et sont
refusés par `video/outils/controle.py` sur ce point : pour le texte, ce ne
sont plus des modèles.

### Tenir une fin de plan : souligner, pas meubler

Après la dernière valeur, la voix conclut souvent pendant 4 à 12 s. Ces
secondes ne se tiennent ni par des encarts (deux au plus, section 3) ni par un
mouvement sans objet : elles se tiennent par une **révélation de sens**,
calée sur la phrase de conclusion — ce que la voix souligne, l'image le
souligne au même mot. Chaque famille a les siennes :

| Famille | Élément (dans `revelations`) | Paramètre à écrire dans le brief | Ce qu'il montre |
|---|---|---|---|
| `LineChart` | `crossing` | `"croisement": true` | repère au premier croisement des séries 1 et 2 |
| | `gap` | `"ecart": {"x": 30, "valeur": 9.5, "format": "facteur"}` | accolade entre les séries à l'abscisse `x` |
| | `factor` | `"facteur": {"serie": 1, "x": 30, "valeur": 4.3}` | « ×4,3 » à côté d'un point |
| | `accent_k` | `"accents": [{"element": "series_1"}]` | une courbe et ses valeurs |
| `Bars` | `highlight` | `"mise_en_avant": {"barre": g}` ou `{"barre": g, "serie": s}` | encadre une barre, estompe les autres |
| | `reference` | `"repere": {"valeur": 50}` | ligne horizontale pointillée et sa valeur |
| | `annotation` | `"annotation": {"barre": g, "valeur": 3, "format": "facteur"}` | « ×3 » au-dessus d'une catégorie |
| | `accent_k` | `"accents": [{"element": "bar_2"}]` (`bar_g_s` en `groupees`/`empilees`) | une barre et sa valeur |
| `Areas` | `accent_k` | `"accents": [{"element": "band_2"}]` | une bande et ses bornes |
| `Comparaison` | `gap` | `"ecart": {"entre": [g1, g2], "valeur": v, "format": f}` | pointillé et accolade entre deux jauges |
| | `highlight` | `"mise_en_avant": {"option": k}` | encadre une option, estompe l'autre |
| | `suite` | `"suite": {"option": k}` | bande ouverte au-dessus de la dernière jauge |
| | `accent_k` | `"accents": [{"element": "value_2"}]` | une jauge et sa valeur |
| `Comparaison` à `reference` | `accent_k` | `"accents": [{"element": "value_1"}]` | la jauge suspendue et son montant |
| `Flux` | `highlight` | `"mise_en_avant": {"liens": [k, …]}` | ces liens s'affirment, les autres s'estompent |
| | `accent_k` | `"accents": [{"element": "node_2"}]` ou `"link_3"` | un nœud, ou un lien et son montant |
| `Erosion` | `reste` | — (élément seul) | la valeur restante s'affirme, agrandie et soulignée |
| | `cumul` | `"cumul": {"montant": v, "format": f}` | accolade et total perdu |
| | `accent_k` | `"accents": [{"element": "perte_2"}]`, `"capital"` ou `"cumul"` | une tranche perdue, la colonne, ou le total |
| `Cascade` | `accent_k` | `"accents": [{"element": "arrivee"}]`, `"depart"` ou `"marche_k"` | une colonne et sa valeur |
| `Grille` | `valeur_k` | — (élément seul) | la valeur exacte du groupe k, posée après la vague |
| | `accent_k` | `"accents": [{"element": "groupe_1"}]` | une grille entière et sa valeur |
| `Distribution` | `zone` | `"part_negative": {"valeur": v, "format": "pct"}` | limite du seuil et part sous le seuil |
| | `mediane`, `cas` | `"mediane": {"valeur": v}`, `"cas": {"valeur": v}` | trait et valeur |
| | `accent_k` | `"accents": [{"element": "zone"}]`, `"mediane"` ou `"cas"` | la zone, ou un repère et sa valeur |
| `Frise` | `gap` | `"ecart": {"entre": [1, 2], "etiquette": "34 ans", "nature": n}` | accolade sous les dates, d'un événement à l'autre |
| | `accent_k` | `"accents": [{"element": "evt_1"}]`, `"axe"` ou `"gap"` | un événement (point, date), la ligne, ou l'écart |

**L'accent, commun à toutes les familles** (`accents`, règle du 17/11/2026).

```json
"accents": [{"element": "groupe_1"}, {"element": "groupe_2"}],
"revelations": [
  …,
  {"element": "accent_1", "t_rel_s": 8.0, "declencheur": "Retenez le premier"},
  {"element": "accent_2", "t_rel_s": 11.0, "declencheur": "Le second"}
]
```

- `accents` : une liste de **un ou deux** `{"element": clé}`, la clé étant un
  élément du plan (colonne « accent_k » du tableau). `accent_1` désigne le
  premier, `accent_2` le second. Un élément inconnu arrête le build et nomme
  ceux du plan.
- Sur le mot de `accent_k`, l'élément désigné **garde toute sa présence** ; le
  **reste du graphique s'estompe à 45 %** en 0,4 s ; un **trait fin l'entoure,
  dans la couleur de sa nature** (ambre pour un gain, `NEG` pour une perte,
  `MANQUE` pour un manque à gagner, clair pour un élément neutre). Cet état
  **dure jusqu'à la fin du plan**. Au second accent, le premier élément et son
  cadre restent présents. **Le cadre ne descend jamais sous la ligne de base**
  sur laquelle repose une barre ou une jauge : il s'arrête sur elle ; `make
  check` refuse le contraire.
- `accent_k` est une **révélation** (R4, R6) : écris-lui un `declencheur`, sur
  le mot de la conclusion qui désigne l'élément. **Deux accents au plus par
  plan** ; `make check` refuse le troisième, et vérifie la couleur du cadre
  contre la nature.
- **Un accent vient après la révélation complète de son élément** (règle du
  17/11/2026) : la courbe tracée jusqu'à son dernier point, la barre ou la
  jauge à sa hauteur, la vague d'une grille finie. `make check` refuse un
  accent posé plus tôt, en donnant l'instant où l'élément est complet. Un
  accent ne montre jamais ce que la voix n'a pas encore dit : posé trop tôt
  malgré tout, il n'encadre que ce qui est déjà à l'écran, et un tracé en
  cours s'estompe là où il en est, sans se compléter.
- **La règle porte sur l'élément de l'accent seul.** Dans une `Grille`, la
  valeur exacte est un élément distinct (`valeur_k`) : un accent sur
  `groupe_k` peut venir avant `valeur_k`, quand la voix dit le chiffre exact
  plus tard. Le cadre entoure alors la grille seule ; la valeur s'écrit sur
  son propre mot, sous le cadre, en pleine présence.
- Titres, noms et encarts ne s'estompent pas. L'argent qui circule sur un
  lien de `Flux` non plus.
- Un accent ne s'invente pas : il souligne ce que la voix souligne. Si la
  conclusion ne désigne aucun élément, c'est le plan qui est trop long.

Plan d'essai figé : `video/outils/essais/accent.json` (une `Grille`, deux
accents).

### Deux plans dans un segment : `plans`

Quand la voix **change de sujet en cours de segment**, un seul graphique ne
peut pas suivre : il reste figé sur le premier sujet pendant qu'elle parle du
second. Le segment porte alors deux plans, sans que rien ne change au script
parlé : même identifiant, même audio, même `vo_fr`.

```json
"type_visuel": "manim",
"manim_brief": {
  "plans": [
    { …brief du plan a…, "overlay_texte": [ … ] },
    { …brief du plan b…, "declencheur": "Et le prix", "t_rel_s": 8.5, "overlay_texte": [ … ] }
  ]
}
```

- `plans` : **exactement deux** briefs (un seul plan s'écrit comme
  d'habitude, sans `plans`). Chacun est un `manim_brief` ordinaire — sa
  famille, ses paramètres, ses `revelations`, ses `accents` — et porte en plus
  **ses propres `overlay_texte`**. À côté de `plans`, `manim_brief` ne
  contient rien d'autre, et le segment n'a pas d'`overlay_texte` à son niveau.
- Le second brief porte un **`declencheur`** (et un `t_rel_s` estimé) : le mot
  de la voix sur lequel le sujet change. Le moteur le lit **dans l'alignement
  réel** de la voix ; `make check` signale un déclencheur qu'il n'y trouve
  pas (il doit être écrit comme la voix le dit, mot pour mot).
- Le passage se fait en **fondu enchaîné de 0,4 s**, qui se termine sur ce
  mot : le plan b est entièrement là quand la voix le nomme. Chaque plan dure
  au moins 4 s.
- **Tous les `t_rel_s` restent comptés depuis le début du segment**, dans les
  deux briefs, révélations et overlays : le recalage n'a rien de particulier
  à savoir. Un élément du plan b écrit avant son entrée est refusé.
- **Aucun tracé du plan b ne commence avant que le plan soit en place**
  (règle du 17/11/2026) : fondu enchaîné terminé (0,4 s), titre écrit, axes
  posés — soit ~1 s après le début du fondu. Un tracé part jusqu'à 6 s avant
  son mot, une vague de `Grille` sur son mot : laisse donc ce temps entre le
  `declencheur` du plan et sa première valeur. `make check` refuse sinon, en
  donnant les instants.
- **Un élément dont le mot tombe pendant le fondu d'entrée** (une révélation
  du plan b entre son début et 0,4 s) **est posé à la fin du fondu**, quand
  le plan est en place : écris son mot tel que la voix le dit, le recalage
  sur l'audio peut le garder. `make check` ne refuse que s'il n'arrive plus
  avant l'élément suivant (deux révélations dans le fondu). Les textes
  (titre, noms, source) restent à leur instant : ils entrent avec le plan.
- **Chaque plan est jugé comme un plan entier** : placement, sens, encarts
  (deux au plus par plan), **son titre** (`titre_haut`, dans la première
  seconde *du plan* : pour le plan b, dans la seconde qui suit le début du
  fondu, soit `t_rel_s` du second brief − 0,4 s à + 0,6 s), accents (deux au
  plus par plan), R6 (sur la ligne de temps du segment, le fondu comptant
  comme du nouveau). Les messages de `make check` nomment « plan a » ou
  « plan b ».
- **Pour la variété des familles, chaque plan compte pour un.**
- Ne découpe pas pour meubler : deux plans, c'est deux sujets. Si la voix ne
  change pas de sujet, la fin du plan se tient par une révélation de sens
  (ci-dessus).

**Exemple exemplaire, deux plans** — une fréquence, puis ce qu'elle coûte.
Plan d'essai figé : `video/outils/essais/deux_plans.json`.

```json
{
  "vo_fr": "Placer tout de suite a fini devant sept fois sur dix. Étaler, trois fois sur dix. Retenez le premier chiffre. Et le prix de l'attente ? En étalant, on finit en moyenne avec quatre pour cent de moins. C'est le prix de la tranquillité.",
  "type_visuel": "manim",
  "manim_brief": {
    "plans": [
      {
        "composant": "Grille", "taille": 10, "icone": "calendar",
        "groupes": [
          {"cases": 7, "valeur": 70.3, "format": "pct", "nature": "gain"},
          {"cases": 3, "valeur": 29.7, "format": "pct", "nature": "neutre"}
        ],
        "accents": [{"element": "groupe_1"}],
        "revelations": [
          {"element": "groupe_1", "t_rel_s": 2.0, "declencheur": "sept fois sur dix"},
          {"element": "groupe_2", "t_rel_s": 4.2, "declencheur": "trois fois sur dix"},
          {"element": "accent_1", "t_rel_s": 6.3, "declencheur": "le premier chiffre"}
        ],
        "overlay_texte": [
          {"ancre": "titre_haut", "t_rel_s": 0.5, "texte_fr": "Depuis 1871"},
          {"ancre": "groupe_1", "t_rel_s": 2.0, "texte_fr": "Tout de suite devant"},
          {"ancre": "groupe_2", "t_rel_s": 4.2, "texte_fr": "Étalé devant"}
        ]
      },
      {
        "composant": "Comparaison",
        "declencheur": "Et le prix", "t_rel_s": 8.5,
        "unite": "percent", "reference": {"option": 1}, "donnees": [[2, 4]],
        "natures": ["neutre", "manque_a_gagner"],
        "accents": [{"element": "value_1"}],
        "revelations": [
          {"element": "value_1", "t_rel_s": 12.2, "declencheur": "quatre pour cent"},
          {"element": "accent_1", "t_rel_s": 14.3, "declencheur": "le prix de la tranquillité"}
        ],
        "overlay_texte": [
          {"ancre": "titre_haut", "t_rel_s": 8.4, "texte_fr": "L'étalement"},
          {"ancre": "option_1", "t_rel_s": 8.4, "texte_fr": "Tout d'un coup"},
          {"ancre": "option_2", "t_rel_s": 9.0, "texte_fr": "Étalé sur 1 an"},
          {"ancre": "centre", "t_rel_s": 13.2, "texte_fr": "Capital final"}
        ]
      }
    ]
  }
}
```

Ce que ça donne : la grille s'allume sur ses deux fréquences, « le premier
chiffre » l'encadre ; de 8,1 à 8,5 s elle se fond dans le second plan, dont le
titre et la ligne de référence sont là sur « Et le prix » ; la jauge descend
vers « quatre pour cent », et la conclusion l'encadre.

---

## 2. Comment le temps est compté

### La règle de rythme de la chaîne

> **Le mouvement anticipe, l'information attend.**

Un élément qui se trace — une courbe qui progresse, une barre qui monte,
une bande qui s'étend — peut commencer à se construire pendant que la voix parle encore de
l'élément précédent. Sa valeur, elle, n'apparaît qu'à l'arrivée, sur son
mot déclencheur. Une courbe qui progresse vers une valeur ne la révèle pas
tant qu'elle n'y est pas ; une barre qui monte non plus. Ce qui ne doit
jamais précéder le mot, c'est l'information — le point et sa valeur — pas
le mouvement qui y mène.

Conséquence pour toi : tu n'as pas à « faire de la place » avant une valeur
pour qu'elle ait le temps de se construire. Cale chaque révélation sur le
mot qui énonce la valeur ; le moteur planifie le mouvement à rebours depuis
ce mot.

### Ce que tu écris, ce que le recalage réécrit

Tu écris le script **avant** que l'audio existe. Tes `t_rel_s` sont donc des
**estimations** : compte les syllabes (ou les mots) depuis le début du
segment, au débit de la chaîne.

Après la génération audio, une phase de recalage reprend chaque révélation
et chaque overlay : elle cherche son `declencheur` dans l'alignement réel de
la voix, réécrit `t_rel_s` avec l'instant mesuré, et conserve ton estimation
dans `t_rel_s_estime`. Le moteur de rendu ne consomme que des valeurs
recalées.

Le `declencheur` est donc la clé de recherche, et deux conditions sont
impératives :

- **il recopie le texte de `vo_fr` mot pour mot** — mêmes mots, même
  orthographe, mêmes traits d'union (`cent soixante-cinq`, pas `165` ni
  `cent soixante cinq`) ;
- **il est unique dans le segment** — la chaîne n'apparaît qu'une fois dans
  `vo_fr`. `trente` ne convient pas si la phrase dit aussi « trente-quatre » :
  écris `trois cent trente-deux`.

Choisis comme déclencheur le mot qui énonce la valeur elle-même, pas le mot
qui l'annonce.

### Les chapitres

Un chapitre commence à chaque changement de `role` dans le script. Les rôles de
fin - `mention`, `ouverture`, `cta` - ne forment qu'un chapitre, qui commence au
premier d'entre eux. Les titres viennent du bloc « Chapitres » de
`metadonnees.md`, dans l'ordre (leurs timecodes sont recalculés par le build,
qui signale tout écart). Le build **bloque** si le nombre de titres diffère du
nombre de chapitres calculés, ou si un chapitre dure moins de 10 s (règle
YouTube). Écris donc autant de titres que de groupes de rôles, et donne au
moins 10 s à chacun.

### Les règles de durée

- Le segment dure `duree_audio_s`. Aucune révélation après la fin de la
  voix : pendant le silence qui suit, l'image est figée.
- Deux révélations au même `t_rel_s` forment une seule apparition.
- Deux animations ne se chevauchent jamais : chacune se termine 0,2 s avant
  la suivante.
- Durée d'une apparition qui surgit :
  `clamp(intervalle jusqu'à la révélation suivante − 0,2 s ; 0,3 s ; 1,5 s)`.
  Sous 0,3 s, le build signale que le script enchaîne trop vite.

Trois types d'éléments :

| Type | Durée max | Ce que signifie son `t_rel_s` |
|---|---|---|
| **tracé** (courbe, barre qui monte, bande qui s'étend) | 6 s | l'instant où le tracé *atteint* son point, ou la barre *atteint* sa hauteur. Le mouvement commence avant (jusqu'à 6 s avant) ; la valeur apparaît à l'arrivée. |
| **étiquette** | 0,3 s | l'instant où la valeur apparaît, sur un point déjà atteint. |
| **surgissement** (repère, accolade, annotation, ligne de référence) | 1,5 s | l'instant où l'élément commence à apparaître. Rien ne bouge avant son mot. |

---

## 3. Le texte : `overlay_texte`

Chaque entrée : `{"ancre": …, "t_rel_s": …, "texte_fr": …}`. Les overlays
sont recalés comme les révélations : donne-leur aussi un `declencheur`
unique quand leur instant dépend de la voix.

| Ancre | Où | Usage |
|---|---|---|
| `titre_haut` | en haut, centré | le titre du graphe |
| `axe_x` | centré sous l'axe horizontal | titre de l'axe horizontal |
| `axe_y` | à gauche de l'axe vertical, pivoté de 90° | titre de l'axe vertical |
| `legende` | bandeau sous le titre | une entrée par série, au plus. La pastille prend **la couleur de la série que la légende nomme** : écris `"serie": k` sur la légende pour le dire. Sans `serie`, pour un `LineChart`, la première légende à paraître nomme la première série à se tracer, et ainsi de suite ; ailleurs, l'ordre d'écriture (1re légende = série 1). |
| `bas` | pied d'image | source, mention |
| `centre` | encart dans la colonne de droite, réservée | **deux au plus** dans un plan `manim`, qui ne répètent pas la voix ; 18 caractères par ligne ; voir « Les encarts » ci-dessous |
| `option_1`, `option_2` | au-dessus de chaque colonne de `Comparaison` | nom de l'option, dans sa couleur |
| `noeud_k` | sous le k-ième nœud de `Flux` ; à défaut de place, au-dessus, à droite ou à gauche | nom du nœud |
| `lien_k` | le long du k-ième lien de `Flux`, d'un côté ou de l'autre | nom du flux, dans sa couleur |
| `source_g` | sous la catégorie g de `Bars` | source de la barre g, en gris ; remplace `bas` |

- `axe_x`, `axe_y` et `titre_haut` : poser à ~0,6 s.
- **Tout plan `manim` a un titre** (`titre_haut`, un seul), posé **dans la
  première seconde** (`t_rel_s` ≤ 1,0, sans `declencheur` qui le retarde) ; il
  reste affiché tout le plan. `make check` refuse un plan `manim` sans titre
  ou dont le titre arrive plus tard. **Trois mots au plus, encarts compris**
  (R11) : « Deux rendements », « Depuis 1871 », pas « Ce que coûte
  l'étalement ».
- Une légende : poser juste après la première révélation de sa série.
  `{"ancre": "legende", "serie": 2, …}` dit quelle série elle nomme (règle du
  17/11/2026) ; `make check` refuse plus de légendes que de séries, deux
  légendes pour la même série, un `serie` hors des séries du plan, et une
  pastille d'une autre couleur que sa série.
- **Un nombre ne se coupe jamais en fin de ligne** (règle du 17/11/2026),
  dans aucun texte — encart, titre, nom, source : ni entre ses groupes de
  chiffres (« 1 590 »), ni avant son unité, signe (« 8,33 % », « 16 860 € »)
  ou nom (« 1 590 essais », « 7 fois », « 20 ans »). Un mot de liaison n'est
  pas une unité : « 1 118 contre 472 » peut passer à la ligne avant
  « contre ». Rien à écrire : le moteur lie le nombre à ce qui le suit. Une
  ligne en devient parfois plus large : compte le nombre et son unité comme
  un seul mot dans les 18 caractères d'une ligne d'encart. `make check` refuse
  un nombre coupé.
- **Chaque caractère d'un texte existe dans sa police** (règle du
  17/11/2026) : lettre accentuée, capitale accentuée (« É »), signe, espace
  fine. Depuis le 05/12/2026, le moteur écrit les titres et les mots-clés en
  Fraunces 800 et tout le reste en Inter (Inter Display en grand) ;
  `make check` refuse un caractère absent de la police et de la
  graisse du texte, quel que soit l'âge du script. Les capitales accentuées
  françaises y sont toutes : écris « État », « Étalement », jamais « Etat ».
- **Aucun nombre en Fraunces** (règle du 05/12/2026) : un nombre écrit dans
  un `titre_haut` ou dans un mot-clé de `typo_cinetique` est composé en Inter
  par le moteur, avec son signe, ses séparateurs et son unité collée
  (« 12 480 € », « −45 % »). Rien à écrire : écris le titre normalement.
  L'espace fine insécable (avant « ? », « ! », « : », dans « 12 480 »)
  passe aussi en Inter, Fraunces ne l'ayant pas. `make check` refuse un
  chiffre composé en Fraunces.
- Les titres d'axes commencent par une majuscule.
- `option_k`, `noeud_k`, `lien_k` : poser sur le mot qui nomme l'option, le
  nœud ou le flux, avec un `declencheur`. Ces ancres n'existent que sur leur
  famille.
- `source_g` : son instant est celui de la fin de croissance de la barre g,
  quel que soit le `t_rel_s` écrit. Une source identique à celle d'une barre
  précédente ne se répète pas. Elle passe à la ligne tous les 22 caractères
  environ ; le graphique remonte d'autant, et le titre de l'axe passe sous sa
  dernière ligne.

**Les encarts (`centre`).** Un encart ne recouvre jamais le graphique. Dès
qu'un plan en porte un, le moteur lui réserve la colonne de droite (un tiers
de l'image environ) et resserre le graphique à gauche, dans toutes les
familles : l'aire de tracé de `LineChart`, `Bars` et `Areas` s'arrête avant
la colonne, les deux colonnes de `Comparaison` se rapprochent, la légende
reste au-dessus du graphique, et les nœuds de `Flux` se resserrent vers la
gauche si l'un d'eux y débordait (un schéma qui tient déjà à gauche de
x = 1,7 n'est pas touché). Un plan sans encart garde toute la largeur.

**Dans un plan `manim` : deux encarts au plus, qui restent, et qui ne
répètent pas la voix** (règle du 16/11/2026).

- **Deux encarts `centre` au plus par plan**, titre et source non compris.
  `make check` refuse le troisième. Et le titre et les encarts ensemble ne
  dépassent pas trois mots (R11) : un encart se paie en mots du titre.
- **Rien ne tourne** : un encart posé reste affiché jusqu'à la fin du plan.
  Le titre (`titre_haut`, un seul par plan, obligatoire) aussi : posé dans
  la première seconde, il reste tout le plan.
- **Un encart ne reprend pas la voix.** `make check` refuse un encart qui
  contient **trois mots consécutifs** du `vo_fr` du segment (sans tenir compte
  de la casse, de la ponctuation ni des nombres) : « Une partie attend sur le
  côté » sous une voix qui dit « une partie de l'argent attend sur le côté »
  est refusé pour « attend sur le ». La colonne d'encarts n'est pas un second
  sous-titre : des fragments de phrase qui défilent à côté du graphique se
  lisent comme un doublon raté des sous-titres. Un encart dit **ce que la
  voix ne dit pas** : une hypothèse (« Dividendes réinvestis »), une unité ou
  un périmètre (« Capital final »), une réserve (« 1 590 essais »), en deux
  mots au plus puisque le titre en prend au moins un (R11). S'il n'y a rien
  de tel à dire, n'écris pas d'encart.
- **Ce n'est plus aux encarts de tenir l'écran** (R6). C'est le graphique qui
  vit : un tracé en cours (courbe, barre ou jauge qui avance jusqu'à 6 s avant
  son mot, points qui tombent, argent qui circule) compte comme du nouveau à
  chaque image, au calendrier comme en pixels. Si un plan reste figé plus de
  4 s sans encart, il lui manque une révélation, ou la famille n'est pas la
  bonne : ne comble pas avec du texte. Pour les fins de plan, voir « Tenir
  une fin de plan » (section 1) : une mise en avant, un écart, un accent,
  calés sur la phrase de conclusion.

Les noms que portent les éléments du graphique (`option_k`, `noeud_k`,
`lien_k`, `axe_x`, `source_g`…) ne sont pas des encarts : ils nomment ce que
l'image montre, et reprennent naturellement les mots de la voix.

Pour un script écrit avant cette règle, `make check` ne fait que signaler ;
le moteur rend encore ses encarts comme avant (trois emplacements, le
quatrième remplace le plus ancien), pour que les épisodes publiés se
re-rendent à l'identique. N'écris plus de plan ainsi.

**En typographie (`typo_cinetique`).** Les textes `centre` sont
écrits en grand au milieu de l'image, sur trois emplacements espacés de
2,05 unités entre le titre et la source ; le quatrième prend la place du plus
ancien, qui sort en fondu, et ainsi de suite. **Trois mots au plus à l'écran
au même instant, titre compris** (R11, 12/12/2026) : les textes restent
jusqu'à ce qu'un quatrième les chasse, donc ils se cumulent — trois
mots-clés d'un mot, ou un titre d'un mot et deux mots-clés, jamais une
phrase. Et la typographie ne dépasse pas un quart de l'épisode. Un plan à deux textes les
écarte du même pas, autour du centre ; un texte seul reste au centre. Un texte
plus haut que 1,90 unité est réduit pour tenir dans son emplacement. `make
check` y applique le contrôle de placement et sa marge minimale de 0,15 unité :
il refuse un texte qui recouvre ou serre de plus près un autre texte présent en
même temps, le titre, la source ou le bord de l'image. Les plans `fond_anime` et `broll` gardent l'empilement d'avant.

**Les textes du graphique.** Depuis le 15/11/2026, `make check` juge aussi
les textes que le moteur écrit lui-même dans le graphique — graduations,
valeurs, compteur, part d'une zone, valeur d'une médiane — dans toutes les
familles : deux d'entre eux, ou l'un d'eux et un libellé (titre d'axe, nom
de zone, source), ne se recouvrent pas et gardent 0,15 unité entre eux.
Seule exception, le bloc que forment une valeur et le nom que le moteur pose
contre elle (le compteur et « périodes testées », la part et le nom de la
zone, une graduation et la source écrite dessous) : leur écart est celui de
la famille, seul leur recouvrement est refusé. Dans une `Distribution`,
aucun texte qui n'est pas le sien ne s'approche à moins de 0,15 d'un trait
de repère (seuil, médiane, cas), ni ne se pose à cheval au-dessus de lui.
Refus pour un script écrit contre le catalogue actuel, remarque pour un
script antérieur. Ces fautes sont celles du moteur plus souvent que les
tiennes : si `make check` en nomme une, signale-la.

**Graduations exactes** (règle du 17/11/2026), dans toutes les familles :
une graduation écrit toujours **la valeur exacte de sa position**, à la
précision écrite. Le moteur choisit le pas pour cela — 1, 2 ou 5 × 10ⁿ ; un
pas de 2,5 seulement s'il s'écrit sans décimale (25, 250) — et écrit les
décimales quand le pas est sous l'unité (0,5 %). Avant, un axe de 0 à 10 %
gradué tous les 2,5 écrivait « 2 % », « 5 % », « 8 % » (EP004 S07) : trois
chiffres faux. `make check` refuse une graduation dont le nombre écrit
diffère de sa position, quel que soit l'âge du script. Rien à écrire de ton
côté.

**Le montant d'un lien de `Flux`** ne croise jamais le trajet de ce lien,
particules comprises : sur un lien vertical ou très penché, où sa largeur le
ramènerait dessus, il s'en écarte de lui-même, et le nom du lien avec lui.
`make check` refuse un montant qui toucherait les particules.

**Les libellés de `Flux`.** Le nom d'un lien qui porte un montant ne passe
pas sur ce montant en montant pour apparaître : s'il le ferait à sa place
habituelle, il s'en écarte. Le moteur cherche pour chaque nom de nœud ou de
lien une place où il ne touche ni un nœud, ni un lien, ni un montant, et où
il se tient à 0,15 au moins d'un autre libellé et des encarts,
comme `make check` l'exige. Sa place habituelle d'abord,
puis les autres côtés, puis les mêmes sur deux lignes ; et, seulement si
toutes recouvrent encore quelque chose, sur trois lignes (17/11/2026 : un
nombre insécable élargit le bloc de deux lignes — « Un coût 7 fois sur
10 ? » le long d'un lien vertical, EP004 S02). Faute d'une telle
place, il prend une place qui au moins ne recouvre rien, et `make check`
nomme alors le libellé trop serré : raccourcis-le, ou écarte les nœuds. Un
nom qui monte (0,2) en apparaissant sur un nœud ou un lien déjà là est
refusé de même (contrôle en mouvement) : même remède. La
taille des lettres ne change pas. Laisse de la place : 2 unités au moins
entre deux nœuds empilés dont celui du haut porte un nom, et des noms courts
(25 caractères).

---

## 4. Les familles

**Règle de méthode — un changement de règle se voit sur tout l'épisode.** Tout
changement de règle d'une famille donne lieu à un aperçu de **tous** les plans
de cette famille dans l'épisode à publier, avec leur audio réel - pas seulement
du plan de référence. La non-régression garantit les calendriers ; seul
l'aperçu de chaque plan montre ce que la règle fait aux autres données (un
cadre de mise en avant visible avant son heure sur S17 et S22 de l'EP001c, que
la référence S17 de l'EP001b ne montrait pas). Pour `Bars` :
`python video/apercu.py EPxxx Sxx`, plan par plan.

### Disponibles

#### `LineChart` — courbes

Une ou plusieurs séries tracées sur un axe horizontal continu (années, en
général). Pour montrer une croissance, un écart qui se creuse, un
croisement.

**`donnees`** — des tableaux de nombres, sous l'une de deux formes :

- large : `[x, y1, y2, …]`, une ligne par abscisse, une colonne par série ;
- longue : `[x, y]` répété ; à abscisse égale, la 1re ligne va à la série 1,
  la 2e à la série 2, etc.

Les nombres sont écrits en JSON (point décimal : `34.8`). Leur typographie à
l'écran (`34,8 %` ou `34.8%`) dépend de la langue du rendu, pas du script.

**Paramètres** (au même niveau que `composant` dans `manim_brief`) :

| Paramètre | Obligatoire | Valeurs admises | Effet |
|---|---|---|---|
| `interpolation` | **oui** | `"exponentielle"`, `"lineaire"`, `"escalier"` | La forme de la courbe **entre** deux points sourcés. C'est une hypothèse, pas un fait : déclare celle qui correspond à la source. `exponentielle` = taux constant entre deux points (pour un gain en %, c'est le capital 1 + y/100 qui croît à taux constant). `lineaire` = segments droits. `escalier` = la valeur tient jusqu'au point suivant. |
| `axes.unite_y` | **oui** | `"percent_growth"`, `"percent"`, `"EUR"`, `"EUR_per_year"`, ou autre | Format des chiffres de l'axe vertical et des étiquettes : `%` pour `percent*`, `€` pour `EUR*`, nombre nu sinon. `percent_growth` signale un gain en %. |
| `axes.unite_x` | non | libre (`"years"`…) | Documentaire ; l'axe horizontal porte des nombres nus. |
| `origine` | non | `[x, y]` | Point commun ajouté en tête de chaque série (ex. `[0, 0]` : gain nul au départ). Il ne porte pas d'étiquette. |
| `couleurs` | non | liste parmi `"INTEREST"` (ambre), `"CONTRIB"` (bleu), `"TEAL"`, `"NEG"`, `"WHITE_DIM"` | Une par série. Convention de la chaîne : bleu = ce que vous versez, ambre = ce que le capital verse. **L'ambre exige `"gain"` dans `natures`.** |
| `natures` | non | une par série : `"gain"`, `"perte"`, `"neutre"` (défaut) | Le sens de chaque série (R10, 16/12/2026) : ambre pour un gain, `NEG` pour une perte ; il l'emporte sur `couleurs`. Une série ambre non déclarée en gain est refusée. Vaut aussi pour `Areas`. |
| `echelle_y` | non | `"lineaire"` (défaut), `"log"` | Échelle de l'axe vertical. `"log"` : axe **logarithmique** — une même hauteur vaut un même facteur (de 1 à 10 comme de 1 000 à 10 000). Voir « Axe logarithmique » ci-dessous. |
| `etiquettes` | non | `false` | **Courbes seules** : aucun point, aucune valeur écrite sur les courbes (graduations, légendes, encarts restent). Quand la voix ne dit aucune valeur. Aucun `series_k_point_j` alors (refusé) ; le tracé se cale sur `series_k` et `series_k_fin`. `LineChart` seulement. Voir « Courbes sans étiquettes » ci-dessous. |
| `y_min` | non | un nombre, au plus la plus petite valeur | L'axe vertical **part de cette valeur** au lieu de 0, avec une **marque de coupure** en bas de l'axe. Pour lire un écart petit devant les valeurs (110 contre 106). `LineChart` seulement. Voir « Axe qui ne part pas de 0 » ci-dessous. |
| `croisement` | non | `true` | Repère au premier croisement des séries 1 et 2. |
| `ecart` | non | `{"x": 30, "valeur": 9.5, "format": "facteur"}` | Accolade verticale entre les séries à l'abscisse `x`. `valeur` est facultative ; si elle est écrite, elle vient des sources (R3). `format` : `"nombre"`, `"pct"`, `"euro"`, `"facteur"` (×). L'accolade a la hauteur réelle de l'écart, ses deux bouts exactement à la hauteur des séries en `x` (sur un escalier aussi). **Sous 0,35 unité d'écran (≈ 9 % de la hauteur de l'axe), `make check` la refuse** : elle se lit mal. Fais alors partir l'axe plus haut (`y_min`), ou montre l'écart autrement. |
| `facteur` | non | `{"serie": 1, "x": 30, "valeur": 4.3}` | Multiplicateur « ×4,3 » écrit à côté du point de la série à l'abscisse `x`. `valeur` vient des sources (R3). |

**Éléments adressables dans `revelations`** :

| Élément | Type | Remarque |
|---|---|---|
| `series_k_point_j` | tracé (≤ 6 s) + étiquette | Le j-ième point sourcé de la série k (`origine` exclue, dans l'ordre de `donnees`). À écrire pour **chaque valeur énoncée** (R4). La courbe est planifiée pour atteindre ce point à cet instant ; sa valeur apparaît alors. **Dès qu'un point est nommé dans le plan, seuls les points nommés portent un point et une valeur** : les autres lignes de `donnees` ne servent qu'à tracer la courbe. Un plan qui ne nomme aucun point (séries seules) les marque tous : il ne peut alors pas afficher plus de **6 étiquettes** de valeur, sinon `make check` le refuse en donnant leur nombre. |
| `series_k` | tracé (≤ 6 s) | À n'écrire que si aucun point de la série n'est énoncé ; son `t_rel_s` vaut alors rendez-vous de son premier point. |
| `series_k_fin` | fin du tracé | Rendez-vous du **dernier point** de la série : le tracé s'y termine, sur son mot (sinon il finit à la vitesse acquise, parfois à la coupe). Après les autres rendez-vous de la série. Voir « Courbes sans étiquettes ». |
| `crossing` | surgissement (1,5 s) | Exige `croisement: true`. |
| `gap` | surgissement (1,5 s) | Exige `ecart`. |
| `factor` | surgissement (1,5 s) | Exige `facteur`. |
| ~~`frame`~~ | décor | Ne pas écrire (R8). |

**Où s'écrit la valeur d'un point.** L'étiquette reste collée à son point, de
la couleur de sa série : le moteur n'essaie que des places tout autour de lui
(les quatre coins, les côtés, dessus, dessous), et n'en retient une que si le
point le plus proche de l'étiquette est le sien — ni un autre point marqué,
ni la courbe d'une autre série (à 0,05 unité près, pour deux points presque
confondus). Si aucune n'est libre, l'étiquette s'écarte un peu, reliée à son
point par un trait de rappel fin, de la couleur de sa série éclaircie
jusqu'à se voir nettement sur le fond (contraste 4,5 au moins, épaisseur 2,2 ;
`make check` refuse un trait plus terne) ; jamais à plus de **0,60 unité** de lui
(≈ 80 px en 1080p). `make check` refuse une étiquette qui enfreint l'une de
ces deux limites, dans toutes les familles (pour `Bars` et `Comparaison`, la
cible est la barre ou la jauge). Moins de points nommés, c'est plus de place :
ne nomme que les valeurs que la voix énonce.

Deux règles de plus depuis le 17/11/2026 :

- **Aucune courbe ne traverse un texte du graphique** — la valeur d'un point
  (par sa propre courbe non plus), celle d'une accolade (`ecart`), un
  `facteur`, une graduation. Le moteur écarte les places qu'une courbe
  croise ; faute de place contre le point, l'étiquette se lève au bout d'un
  trait de rappel. La valeur d'une accolade passe à gauche, puis en haut ou
  en bas de l'accolade ; un facteur tourne autour de son point. `make check`
  refuse un texte traversé.
- **Aucune valeur de point sous l'axe horizontal, ni à cheval sur lui** —
  quelle que soit la valeur du point (avant : seulement pour un point posé
  sur la borne basse de l'axe). Dès que sa place serait sous l'axe, parmi les
  graduations, l'étiquette se pose au-dessus et à droite de son point, sinon
  à une autre place au-dessus de l'axe. `make check` le refuse, quel que soit
  l'âge du script.

Quand aucune place ne tient toutes ces règles — un point au ras de l'axe,
juste sous la courbe d'une autre série —, l'étiquette prend la place la plus
proche de son point où aucune courbe ne la traverse, au-dessus de l'axe, à
0,60 au plus, avec un trait de rappel dès qu'elle s'en écarte de 0,20 ; elle
peut alors être plus près de l'autre courbe que de son point, et `make check`
le dit : écarte les valeurs, ou ne nomme pas ce point.

**Comment les séries se partagent le temps** :

- Tu peux alterner librement entre séries, dans l'ordre naturel d'une
  comparaison : série 1 à 20 ans, série 2 à 20 ans, puis série 1 à 30 ans,
  série 2 à 30 ans. Chaque courbe avance par morceaux vers son prochain
  point, s'arrête, et reprend quand vient son tour.
- Une seule courbe bouge à la fois. Entre deux points énoncés de séries
  différentes, laisse au moins 0,7 s (0,2 s d'écart + 0,5 s de tracé
  minimal). Deux valeurs de séries différentes ne peuvent pas tomber sur le
  même mot : donne-leur chacune le sien.
- Un point dont la voix ne dit pas la valeur peut rester dans `donnees` sans
  révélation : il est sur le chemin du tracé (R9). Quand sa série n'a plus de
  rendez-vous, le tracé continue à vitesse constante et sa valeur apparaît à
  l'arrivée.

**Exemple réel** — le plan S09 de l'EP001b, validé à l'écran, réécrit dans
ce format. Ne reprends pas ses données : « 330 » y est un arrondi, la valeur
exacte à 5 % sur trente ans est 332,2 (1,05³⁰ = 4,3219). C'est un plan réel, mais
**pas exemplaire** : la première valeur tombe à
6,94 s, contre R5, parce que la phrase d'ouverture (« Ce n'est pas une
opinion : l'AMF publie son propre calcul. ») ne porte aucun chiffre. Le
tracé occupe l'attente, mais rien de chiffré ne se montre avant 7 s.

```json
{
  "type_visuel": "manim",
  "manim_brief": {
    "composant": "LineChart",
    "donnees": [[20, 165], [20, 22], [30, 330], [30, 34.8]],
    "axes": {"unite_x": "years", "unite_y": "percent_growth"},
    "interpolation": "exponentielle",
    "origine": [0, 0],
    "couleurs": ["INTEREST", "WHITE_DIM"],
    "facteur": {"serie": 1, "x": 30, "valeur": 4.3},
    "revelations": [
      {"element": "series_1_point_1", "t_rel_s": 6.94, "declencheur": "cent soixante-cinq"},
      {"element": "series_2_point_1", "t_rel_s": 11.72, "declencheur": "vingt-deux"},
      {"element": "factor", "t_rel_s": 15.97, "declencheur": "quatre virgule trois"}
    ]
  },
  "overlay_texte": [
    {"ancre": "titre_haut", "t_rel_s": 0.6, "texte_fr": "Deux rendements"},
    {"ancre": "axe_x", "t_rel_s": 0.6, "texte_fr": "Années"},
    {"ancre": "axe_y", "t_rel_s": 0.6, "texte_fr": "Gain en pourcentage"},
    {"ancre": "legende", "t_rel_s": 7.34, "texte_fr": "Cinq pour cent par an"},
    {"ancre": "legende", "t_rel_s": 12.12, "texte_fr": "Un pour cent par an"},
    {"ancre": "bas", "t_rel_s": 15.17, "texte_fr": "Source : AMF, décembre 2021"}
  ]
}
```

**Exemple exemplaire** — le même propos, écrit pour respecter toutes les
règles. **C'est celui-ci qu'il faut imiter.** La phrase d'ouverture porte
le premier chiffre ; chaque valeur énoncée a sa révélation, y compris les
deux valeurs à 30 ans, en alternant les séries ; chaque déclencheur est
unique dans `vo_fr`. Les `t_rel_s` sont des estimations (165 mots/min) que
le recalage remplacera.

```json
{
  "vo_fr": "À cinq pour cent par an, un capital gagne cent soixante-cinq pour cent en vingt ans. À un pour cent, il gagne vingt-deux pour cent. Sur trente ans, l'écart se creuse : trois cent trente-deux pour cent contre trente-quatre virgule huit. Le premier capital est multiplié par quatre virgule trois. C'est le calcul de l'AMF.",
  "type_visuel": "manim",
  "manim_brief": {
    "composant": "LineChart",
    "donnees": [[20, 165], [20, 22], [30, 332.2], [30, 34.8]],
    "axes": {"unite_x": "years", "unite_y": "percent_growth"},
    "interpolation": "exponentielle",
    "origine": [0, 0],
    "couleurs": ["INTEREST", "WHITE_DIM"],
    "facteur": {"serie": 1, "x": 30, "valeur": 4.3},
    "revelations": [
      {"element": "series_1_point_1", "t_rel_s": 3.27, "declencheur": "cent soixante-cinq"},
      {"element": "series_2_point_1", "t_rel_s": 8.0, "declencheur": "vingt-deux"},
      {"element": "series_1_point_2", "t_rel_s": 11.64, "declencheur": "trois cent trente-deux"},
      {"element": "series_2_point_2", "t_rel_s": 13.82, "declencheur": "trente-quatre virgule huit"},
      {"element": "factor", "t_rel_s": 17.09, "declencheur": "quatre virgule trois"}
    ]
  },
  "overlay_texte": [
    {"ancre": "titre_haut", "t_rel_s": 0.6, "texte_fr": "Deux rendements"},
    {"ancre": "axe_x", "t_rel_s": 0.6, "texte_fr": "Années"},
    {"ancre": "axe_y", "t_rel_s": 0.6, "texte_fr": "Gain en pourcentage"},
    {"ancre": "legende", "t_rel_s": 3.67, "texte_fr": "Cinq pour cent par an"},
    {"ancre": "legende", "t_rel_s": 8.4, "texte_fr": "Un pour cent par an"},
    {"ancre": "bas", "t_rel_s": 18.18, "texte_fr": "Source : AMF, décembre 2021", "declencheur": "C'est le calcul"}
  ]
}
```

**Courbes sans étiquettes, fin du tracé** (`"etiquettes": false`,
`series_k_fin`, règle du 17/11/2026). Quand la voix ne dit aucune valeur —
« ensuite, les deux portefeuilles montent et baissent ensemble » —, les
nombres sur les courbes n'ont rien à suivre.

- `"etiquettes": false` : les courbes se tracent seules, sans point ni
  valeur. Graduations, titres d'axes, légendes et encarts restent. Aucun
  `series_k_point_j` dans les révélations : le build s'arrête sinon.
- `series_k` (rendez-vous du premier point) et **`series_k_fin`**
  (rendez-vous du dernier) calent le tracé. Avec `series_k_fin` seul, la
  courbe part à temps pour finir sur son mot. Deux courbes ne se tracent
  jamais en même temps : la seconde part après la fin de la première.
- **Toute courbe finit son tracé 2 s au moins avant la fin de son plan**
  (`LineChart`, `Areas`, avec ou sans étiquettes) : le spectateur la voit
  entière avant la coupe. `make check` refuse sinon, en donnant l'instant
  de fin, et propose `series_k_fin`. Refus pour un script au catalogue
  actuel et un plan d'essai, remarque pour un script antérieur.

```json
"etiquettes": false,
"revelations": [
  {"element": "series_1",     "t_rel_s": 9.52,  "declencheur": "le gagnant est connu"},
  {"element": "series_1_fin", "t_rel_s": 11.21, "declencheur": "première année"},
  {"element": "series_2_fin", "t_rel_s": 13.86, "declencheur": "portefeuilles"}
]
```

Série 1 tracée de 9,02 à 11,21 s, série 2 de 11,41 à 13,86 s, 2,5 s avant
la fin du plan. Plan d'essai (pas encore validé à l'écran) :
`video/outils/essais/linechart_sans_etiquettes.json` — le plan b de
l'EP004 S21, temps ramenés au début du plan.

**Axe qui ne part pas de 0** (`"y_min": v`, règle du 17/11/2026). Quand
l'écart à montrer est petit devant les valeurs — 110 contre 106 pour
100 $ placés —, un axe de 0 à 120 l'écrase : l'accolade fait 0,13 unité et
`make check` la refuse.

- `"y_min": 95` : l'axe vertical part de 95. Une **marque de coupure** (deux
  traits obliques) interrompt l'axe juste au-dessus de sa borne basse : le
  spectateur voit que le zéro n'est pas là. Les graduations partent de
  `y_min`, exactes (95, 100, 105…).
- `y_min` est **au plus la plus petite valeur** de `donnees` et
  d'`origine` ; au-dessus, la courbe sortirait par le bas : refusé.
- **`LineChart` seulement**, sans `echelle_y: "log"`. `Bars`, `Areas`,
  `Comparaison`, `Cascade`, `Erosion`, `Grille`, `Distribution` — toutes les
  familles à barres, bandes ou jauges — **partent toujours de 0** : une
  barre coupée ment sur sa hauteur. `make check` y refuse `y_min`, quel que
  soit l'âge du script.
- Choisis une valeur ronde, un peu sous la plus petite valeur. Dis-le si la
  voix ne le dit pas : le titre de l'axe peut le porter.

Plan d'essai (pas encore validé à l'écran) :
`video/outils/essais/linechart_y_min.json` — le plan a de l'EP004 S10 avec
`"y_min": 95`.

**Axe logarithmique** (`"echelle_y": "log"`, règle du 18/11/2026). Pour une
grandeur qui se multiplie sur une très longue durée — un indice sur 150 ans,
1 $ devenu 574 534 $ : sur un axe linéaire, les cent premières années sont
une ligne plate collée à zéro, et l'on ne voit que la fin.

- Les graduations tombent sur les **puissances de 10**, au format de l'unité :
  « 1 $, 10 $, 100 $, 1 000 $… ». Les bornes de l'axe sont la puissance de 10
  sous la plus petite valeur et celle au-dessus de la plus grande. Au-delà de
  huit graduations, une puissance sur deux.
- **`axes.unite_y`** donne ce format : `"USD"` (« 1 000 $ »), `"EUR"`
  (« 1 000 € »), `"percent"`, ou un nombre nu (`"index"`).
- **Aucune valeur nulle ou négative** : un axe logarithmique n'a pas de zéro.
  `make check` refuse le plan (et le build s'arrête) dès qu'une valeur de
  `donnees` ou d'`origine` est ≤ 0. Un gain en pourcentage qui part de 0 % ne
  se trace donc pas en log : trace l'indice (base 1 ou base 100).
- `interpolation` reste obligatoire et garde son sens ; entre deux points
  annuels, `"lineaire"` convient. Une croissance à taux constant
  (`"exponentielle"`) y devient une **droite** : c'est tout l'intérêt de l'axe.
- Le reste ne change pas : points nommés (`series_k_point_j`) et leurs
  étiquettes, `croisement`, `ecart`, `facteur`, accents, placement des
  étiquettes et contrôle des graduations (0,15 entre deux textes).
- Dis-le au spectateur si la voix ne le dit pas : un axe logarithmique se lit
  mal sans avertissement. Le titre de l'axe ou un encart (« Échelle
  logarithmique ») le signale. `LineChart` seulement.

**Exemple exemplaire, axe logarithmique** — l'indice de Robert Shiller, 1 $
placé en janvier 1871, dividendes réinvestis. Plan d'essai figé :
`video/outils/essais/linechart_log.json` (les 153 points annuels y sont).

```json
{
  "type_visuel": "manim",
  "manim_brief": {
    "composant": "LineChart",
    "echelle_y": "log",
    "axes": {"unite_x": "years", "unite_y": "USD"},
    "interpolation": "lineaire",
    "couleurs": ["INTEREST"],
    "donnees": [[1871, 1.0], [1872, 1.16], [1873, 1.29], "… un point par an …", [2023, 574534]],
    "revelations": [
      {"element": "series_1_point_1", "t_rel_s": 4.82, "declencheur": "mille huit cent soixante et onze"},
      {"element": "series_1_point_21", "t_rel_s": 6.88, "declencheur": "Chaque essai dure"},
      {"element": "series_1_point_153", "t_rel_s": 15.78, "declencheur": "dividendes réinvestis"}
    ]
  },
  "overlay_texte": [
    {"ancre": "titre_haut", "t_rel_s": 0.5, "texte_fr": "1871-2023"},
    {"ancre": "axe_x", "t_rel_s": 0.5, "texte_fr": "Années"},
    {"ancre": "axe_y", "t_rel_s": 0.5, "texte_fr": "Valeur de 1 $ placé en janvier 1871"},
    {"ancre": "centre", "t_rel_s": 3.9, "texte_fr": "Échelle logarithmique"}
  ]
}
```

Ce que ça donne : l'axe porte sept graduations, de « 1 $ » à « 1 000 000 $ » ;
la courbe part de « 1 $ », passe par « 3,34 $ » vingt ans plus tard et arrive
à « 574 534 $ » — les krachs de 1929, 2000 et 2008 s'y voient, alors qu'un axe
linéaire n'aurait montré que les trente dernières années.

#### `Bars` — barres

Des barres verticales, une catégorie par ligne de `donnees`. Pour comparer
des valeurs entre elles : un résultat par taux, par horizon, par scénario.

**`donnees`** — `[x, v1, v2, …]` : `x` est la catégorie (écrite sous le
groupe de barres), `v1…vn` les valeurs des séries. Une seule valeur par
ligne = barres simples. Les valeurs négatives descendent sous zéro.

**Paramètres** :

| Paramètre | Obligatoire | Valeurs admises | Effet |
|---|---|---|---|
| `mode` | **oui** | `"simple"`, `"groupees"`, `"empilees"` | `simple` : une valeur par ligne. `groupees` : les séries côte à côte dans chaque catégorie. `empilees` : les séries empilées ; n'empile que des parts qui s'additionnent réellement, et donne chaque part dans `donnees` (le moteur ne calcule jamais « le reste »). |
| `axes.unite_y` | **oui** | comme `LineChart` | Format des valeurs (axe vertical et étiquettes). |
| `axes.unite_x` | non | `"percent…"`, `"EUR…"`, ou autre | Format des catégories : `1,7 %` pour `percent…`, nombre nu sinon. |
| `couleurs` | non | comme `LineChart` | Une par série. |
| `natures` | non | une par catégorie en `simple`, une par série sinon : `"gain"`, `"perte"`, `"manque_a_gagner"`, `"neutre"` | Le sens de chaque barre (R10) : ambre, `NEG`, `MANQUE` **hachurée**, ou la couleur de la série. La valeur reste la donnée ; négative, elle s'écrit avec le vrai signe moins. |
| `noms` | non | `["Banque", "Courtier en ligne", "Application"]`, un par catégorie | **Un nom court sous chaque barre**, à la place de son numéro (16/12/2026) : plus de légende « 1 … · 2 … » sur `axe_x`. Centré sous la catégorie, sur une ligne, ou deux si sa largeur l'exige ; au-delà, le build s'arrête (un nom plus court). Ce sont des noms d'éléments : **hors du budget de trois mots**. Plan d'essai `video/outils/essais/bars_noms.json`. |
| `mise_en_avant` | non | `{"barre": g}` ou `{"barre": g, "serie": s}` | Encadre une barre et estompe les autres. |
| `repere` | non | `{"valeur": 50}` | Ligne horizontale pointillée à cette hauteur, avec sa valeur. La valeur vient des sources (R3). |
| `annotation` | non | `{"barre": g, "valeur": 3, "format": "facteur"}` | Un chiffre écrit au-dessus d'une catégorie (« ×3 »). La valeur vient des sources (R3). |

**Éléments adressables dans `revelations`** :

| Élément | Type | Remarque |
|---|---|---|
| `bar_g` | tracé (≤ 6 s) + étiquette | La barre de la catégorie g (1re ligne de `donnees` = `bar_1`), en mode `simple`. À écrire pour **chaque** barre, sur le mot qui énonce sa valeur (R4, R9) : la barre atteint sa hauteur à cet instant, et sa valeur apparaît. |
| `bar_g_s` | tracé (≤ 6 s) + étiquette | La barre de la série s dans la catégorie g, en modes `groupees` et `empilees`. |
| `highlight` | surgissement (1,5 s) | Exige `mise_en_avant`. |
| `reference` | surgissement (1,5 s) | Exige `repere`. |
| `annotation` | surgissement (1,5 s) | Exige `annotation`. |
| ~~`frame`~~ | décor | Ne pas écrire (R8). |

**Source par barre** — pas un élément de `revelations`, un overlay : une
entrée `{"ancre": "source_g", "texte_fr": "…"}` par barre qui a sa source.
Elle s'écrit en gris sous la catégorie g, en fondu de 0,4 s, à la fin de la
croissance de sa barre, et reste jusqu'à la fin du plan. Une même source
partagée par plusieurs barres ne s'écrit qu'une fois, sous la première. Dès
qu'une source par barre existe, elle remplace la source globale `bas`.

**Quand une barre monte (règle v3-phrase)** — la barre 1 monte dès que le
cadre est posé, 6 s au plus, et atteint sa hauteur sur son mot. Chaque barre
suivante ne commence à monter qu'**au début de la phrase qui contient son
propre déclencheur** (dans l'alignement réel de la voix : la première lettre
après le « . », « ? » ou « ! » qui précède ce déclencheur), et atteint sa
hauteur sur ce déclencheur : elle monte pendant que la voix l'annonce, jamais
pendant que la voix parle encore de la précédente. Sa croissance dure 6 s au
plus ; sous 0,6 s, la barre surgit avec sa valeur, comme une étiquette.

**Mise en avant pendant l'attente** — si, entre l'arrivée de la barre g (son
étiquette, et le fondu de sa source quand elle en a une) et le début de
croissance de la barre g+1, l'écran resterait figé plus de 4 s, la barre g
passe en mise en avant (encadrée, les barres déjà montées estompées) au milieu
de cette attente, calée sur le début du mot le plus proche ; elle revient à
l'état normal quand g+1 commence à monter. C'est le moteur qui le décide :
rien à écrire. La voix parle encore de la barre g, l'image la désigne.

Une seule barre monte à la fois. Entre deux valeurs énoncées, laisse au
moins 0,7 s. Mise en avant, repère et annotation écrits par le brief, eux,
surgissent en 1,5 s sur leur mot. Une catégorie que la voix ne mentionne pas
n'a pas sa place dans `donnees` (R9).

**Exemple réel** — le plan S17 de l'EP001b, validé à l'écran (version 3, du
18/10/2026), réécrit dans ce format. Il est vrai mais **pas exemplaire** : la
première valeur n'est lisible qu'à 9,82 s, contre R5, parce que la phrase
d'ouverture (« Une seule chose déplace la bascule : le rendement. ») ne porte
aucun chiffre.

```json
{
  "type_visuel": "manim",
  "manim_brief": {
    "composant": "Bars",
    "mode": "simple",
    "donnees": [[1.7, 42], [2.6, 28], [5.0, 15], [8.81, 9]],
    "axes": {"unite_x": "percent_per_year", "unite_y": "years"},
    "couleurs": ["INTEREST"],
    "revelations": [
      {"element": "bar_1", "t_rel_s": 9.82, "declencheur": "quarante-deuxième"},
      {"element": "bar_2", "t_rel_s": 13.16, "declencheur": "vingt-huitième"},
      {"element": "bar_3", "t_rel_s": 21.73, "declencheur": "quinzième"},
      {"element": "bar_4", "t_rel_s": 24.6, "declencheur": "neuvième"}
    ]
  }
}
```

Ce que ça donne : la barre 1 monte de 3,82 s à 9,82 s et « 42 » apparaît sur
« quarante-deuxième » ; la barre 2 monte de 11,28 s, au début de sa phrase
(« À deux virgule six »), à 13,16 s, sur « vingt-huitième ». La voix commente
alors les fonds en euros jusqu'à 20,08 s : l'attente dépasserait 4 s, la
barre 2 passe donc en mise en avant à 16,76 s, et revient à l'état normal
quand la barre 3 commence à monter, à 20,08 s, sur « À cinq pour cent ». Elle
atteint 15 sur « quinzième » à 21,73 s ; la barre 4 monte de 22,96 s à
24,60 s. Plus longue immobilité mesurée en pixels : 3,3 s.

**Exemple exemplaire** — le même propos, écrit pour respecter toutes les
règles. **C'est celui-ci qu'il faut imiter.** La première phrase porte la
première valeur ; chaque année de bascule a sa révélation sur le mot qui
l'énonce ; la définition des fonds en euros précède leur valeur, dans la
même phrase, si bien que la barre 2 monte pendant qu'on l'explique. Les
`t_rel_s` sont des estimations (3,94 syllabes/s) que le recalage remplacera.

```json
{
  "vo_fr": "Au Livret A, la bascule n'arrive que la quarante-deuxième année, à un virgule sept pour cent. Aux fonds en euros, la partie garantie de l'assurance-vie, c'est la vingt-huitième, à deux virgule six pour cent en deux mille vingt-cinq. À cinq pour cent, la quinzième. À huit virgule huit, la neuvième. Une seule chose déplace la bascule : le rendement.",
  "type_visuel": "manim",
  "manim_brief": {
    "composant": "Bars",
    "mode": "simple",
    "donnees": [[1.7, 42], [2.6, 28], [5.0, 15], [8.81, 9]],
    "axes": {"unite_x": "percent_per_year", "unite_y": "years"},
    "couleurs": ["INTEREST"],
    "revelations": [
      {"element": "bar_1", "t_rel_s": 2.79, "declencheur": "quarante-deuxième"},
      {"element": "bar_2", "t_rel_s": 10.91, "declencheur": "vingt-huitième"},
      {"element": "bar_3", "t_rel_s": 15.99, "declencheur": "quinzième"},
      {"element": "bar_4", "t_rel_s": 18.02, "declencheur": "neuvième"}
    ]
  },
  "overlay_texte": [
    {"ancre": "titre_haut", "t_rel_s": 0.6, "texte_fr": "Année de bascule"},
    {"ancre": "axe_x", "t_rel_s": 0.6, "texte_fr": "Rendement net annuel"},
    {"ancre": "axe_y", "t_rel_s": 0.6, "texte_fr": "Année de bascule"}
  ]
}
```

Ce que ça donne (estimations) : le cadre se pose en 1 s ; la barre 1 monte
de 1,2 s à 2,79 s et « 42 » apparaît sur « quarante-deuxième » ; la barre 2
monte du début de sa phrase, 6,09 s, à « vingt-huitième », 10,91 s, pendant
« Aux fonds en euros, la partie garantie de l'assurance-vie » ; la barre 3
monte de 14,72 s à 15,99 s, la barre 4 de 16,50 s à 18,02 s, chacune pendant
sa propre phrase. Aucune attente ne dépasse 4 s (3,5 s au plus, entre « 28 »
et la phrase des 5 %) : pas de mise en avant.

#### `Areas` — bandes de dispersion

Une bande verticale par catégorie — une durée de détention, un horizon —
qui montre où tombent les résultats possibles. Pour faire *voir* qu'une
dispersion se resserre, ou qu'un pire cas s'améliore avec le temps.

**`donnees`** — sous l'une de deux formes :

- `[x, bas, haut]` : la bande va d'une borne sourcée à l'autre ;
- `[x, borne]` : une seule borne est sourcée (par exemple le 1er centile) ;
  le paramètre `borne` dit alors laquelle.

**Paramètres** :

| Paramètre | Obligatoire | Valeurs admises | Effet |
|---|---|---|---|
| `mode` | **oui** | `"bandes"` | Le mode `"aires"` n'est pas encore disponible : le moteur le refuse. |
| `borne` | **oui** si une seule valeur par ligne | `"plancher"`, `"plafond"` | `plancher` : la valeur est un minimum — « un cas sur cent tombe sous… », « 99 cas sur 100 dépassent… ». La bande part de ce plancher, s'ouvre vers le haut et s'efface en dégradé : le moteur ne dessine jamais une borne que la source ne donne pas. `plafond` : l'inverse, ouverte vers le bas. |
| `axes.unite_y` | **oui** | comme `LineChart` | Format des valeurs (axe vertical et étiquettes). |
| `axes.unite_x` | non | comme `Bars` | Format des catégories. |
| `couleurs` | non | une couleur | Couleur du corps des bandes (bleu par défaut). |

**Éléments adressables dans `revelations`** :

| Élément | Type | Remarque |
|---|---|---|
| `band_g` | tracé (≤ 6 s) + étiquette | La bande de la catégorie g (1re ligne de `donnees` = `band_1`). À écrire pour **chaque** bande (R9). Sur le mot qui énonce sa borne, la bande atteint sa borne et la valeur apparaît — en rouge si elle est négative, en vert si elle est positive. Elle s'est étendue avant, depuis son côté ouvert (ou depuis son milieu pour une bande à deux bornes). |
| ~~`frame`~~ | décor | Ne pas écrire (R8). La ligne du zéro fait partie du cadre. |

Chaque bande de `donnees` a sa révélation, sur le mot qui énonce sa borne
(R4). Une catégorie que la voix ne mentionne pas ne figure pas dans
`donnees` (R9) : l'exemple réel ci-dessous montre ce qui se passe sinon.

**Exemple réel** — le plan S20 de l'EP001b, réécrit dans ce format. Il est
vrai mais **pas exemplaire** : la première valeur n'est lisible qu'à
11,92 s (R5), et deux catégories (10 et 20 ans) figurent dans `donnees` sans
que la voix les mentionne (R9).

```json
{
  "type_visuel": "manim",
  "manim_brief": {
    "composant": "Areas",
    "mode": "bandes",
    "borne": "plancher",
    "donnees": [[5, -13.0], [10, -4.8], [20, -3.0], [30, 2.4]],
    "axes": {"unite_x": "years", "unite_y": "percent_per_year"},
    "revelations": [
      {"element": "band_1", "t_rel_s": 11.92, "declencheur": "treize"},
      {"element": "band_4", "t_rel_s": 17.41, "declencheur": "deux virgule quatre"}
    ]
  }
}
```

Ce que ça donne : le cadre se construit en 4 s ; la bande des 5 ans descend
de 5,92 s à 11,92 s et « −13 % » apparaît sur « treize » ; les bandes des 10
et 20 ans suivent (−4,8 % à 13,75 s, −3 % à 15,58 s) pendant que la voix
parle déjà des trente ans ; la bande des 30 ans atteint 2,4 % sur « deux
virgule quatre ».

**Exemple exemplaire** — le même propos, écrit pour respecter toutes les
règles. **C'est celui-ci qu'il faut imiter.** La première phrase porte la
première valeur ; chaque borne est énoncée et a sa révélation sur le mot
qui l'énonce ; la source vient à la fin. Les `t_rel_s` sont des estimations
(165 mots/min) que le recalage remplacera.

```json
{
  "vo_fr": "Sur cinq ans de Bourse, un cas sur cent tombe sous moins treize pour cent par an. Sur dix ans, moins quatre virgule huit. Sur vingt ans, moins trois. Et sur trente ans, quatre-vingt-dix-neuf cas sur cent dépassent deux virgule quatre pour cent par an. C'est la mesure de l'AMF sur soixante-dix ans de Bourse de Paris.",
  "type_visuel": "manim",
  "manim_brief": {
    "composant": "Areas",
    "mode": "bandes",
    "borne": "plancher",
    "donnees": [[5, -13.0], [10, -4.8], [20, -3.0], [30, 2.4]],
    "axes": {"unite_x": "years", "unite_y": "percent_per_year"},
    "revelations": [
      {"element": "band_1", "t_rel_s": 4.0, "declencheur": "moins treize"},
      {"element": "band_2", "t_rel_s": 7.27, "declencheur": "moins quatre virgule huit"},
      {"element": "band_3", "t_rel_s": 9.82, "declencheur": "moins trois"},
      {"element": "band_4", "t_rel_s": 13.82, "declencheur": "deux virgule quatre"}
    ]
  },
  "overlay_texte": [
    {"ancre": "titre_haut", "t_rel_s": 0.6, "texte_fr": "Dispersion des performances"},
    {"ancre": "axe_x", "t_rel_s": 0.6, "texte_fr": "Durée de détention"},
    {"ancre": "axe_y", "t_rel_s": 0.6, "texte_fr": "Performance réelle annualisée"},
    {"ancre": "bas", "t_rel_s": 16.36, "texte_fr": "Source : AMF, décembre 2021", "declencheur": "C'est la mesure"}
  ]
}
```

Ce que ça donne : le cadre se pose en 1 s ; chaque bande descend pendant que
la voix introduit son horizon et atteint son plancher sur la valeur ; le
plancher des 30 ans passe au-dessus du zéro, en vert. L'écran n'est jamais
figé entre la première et la dernière valeur.

#### `Comparaison` — deux options face à face

Deux colonnes, une par option, qui se remplissent en alternance au rythme de
la voix. Pour opposer deux montants, deux pourcentages, deux durées : ce que
vous versez et ce que le capital vous verse, deux taux, deux scénarios. Les
éléments sont des jauges (une valeur écrite à leur sommet), des
pictogrammes qui se comptent, un écart, une mise en avant. Le nom de chaque
option passe en overlay, sur `option_1` et `option_2` (R7).

**`donnees`** — `[option, valeur]`, une ligne par jauge, dans l'ordre
d'entrée. `option` vaut 1 (colonne de gauche) ou 2 (colonne de droite) ; une
option peut porter plusieurs jauges. Toutes les jauges partagent la même
échelle : une jauge de 55 face à une jauge de 2 400 reste un trait, et c'est
voulu. Les valeurs sont positives ou nulles.

**Paramètres** :

| Paramètre | Obligatoire | Valeurs admises | Effet |
|---|---|---|---|
| `unite` | **oui** | `"EUR"`, `"percent"`, ou autre | Format des valeurs écrites : `€`, `%`, nombre nu. |
| `couleurs` | non | deux couleurs, comme `LineChart` | Une par option. Convention de la chaîne : bleu = ce que vous versez, ambre = ce que le capital verse. |
| `natures` | non | `[n1, n2]` parmi `"gain"`, `"perte"`, `"manque_a_gagner"`, `"neutre"` | Le sens de chaque option (R10) ; il l'emporte sur `couleurs`. Un manque à gagner a ses jauges **hachurées** et ses pictogrammes **en pointillés**, en `MANQUE`. |
| `pictogrammes` | non | `[{"option": k, "icone": nom, "nombre": n}]` | `n` pictogrammes (1 à 40) qui apparaissent un à un dans la colonne k, à côté de ses jauges. `n` est un nombre que la voix énonce et que les sources portent (R3) : « douze mois » donne 12. `icone` : un nom de la liste ci-dessous. |
| `ecart` | non | `{"entre": [g1, g2], "valeur": v, "format": f}` | Pointillé à la hauteur de la plus petite des jauges `g1` et `g2` (rangs dans `donnees`) et accolade le long de la plus grande. `valeur` est facultative ; si elle est écrite, elle vient des sources (R3). `format` : comme `LineChart`. |
| `mise_en_avant` | non | `{"option": k}` | Encadre l'option k et estompe l'autre. |
| `reference` | non | `{"option": k}` ou `{"option": k, "echelle": e}` | **Comparaison à ligne de référence** : l'option k n'est plus une colonne mais une ligne horizontale en pointillés, et l'autre option une jauge suspendue dessous. Change la forme de `donnees` et les paramètres admis : voir « Ligne de référence » ci-dessous. |
| `suite` | non | `{"option": k}` | Une bande ouverte au-dessus de la dernière jauge de k, en dégradé, sans borne ni valeur : ce qui viendra et qu'on ne chiffre pas encore. Des particules y montent jusqu'à la fin du plan. |

**Éléments adressables dans `revelations`** :

| Élément | Type | Remarque |
|---|---|---|
| `value_g` | tracé (≤ 6 s) + étiquette | La jauge de la g-ième ligne de `donnees` monte et atteint sa hauteur sur le mot qui énonce sa valeur ; la valeur s'écrit alors. À écrire pour **chaque** ligne (R4, R9). |
| `pictos_k` | tracé (≤ 6 s) | Les pictogrammes de la k-ième entrée de `pictogrammes` apparaissent un à un ; le dernier arrive sur le mot qui énonce leur nombre. |
| `suite` | tracé (≤ 6 s) | Exige `suite`. La bande atteint son sommet sur son mot ; les particules continuent ensuite jusqu'à la fin du plan. |
| `gap` | surgissement (1,5 s) | Exige `ecart`. |
| `highlight` | surgissement (1,5 s) | Exige `mise_en_avant`. |
| ~~`frame`~~ | décor | Ne pas écrire (R8). Les deux lignes de base et le séparateur se construisent seuls ; si la première donnée tarde, toute la structure (voir ci-dessous). |

**Ligne de référence : un écart avec une autre option** (`reference`, règle
du 16/11/2026). Quand la voix dit ce qu'une option **coûte par rapport à
l'autre** — un manque à gagner, ou une perte mesurée contre un repère —, la
référence n'est pas une valeur : c'est le niveau auquel on se compare.

- `"reference": {"option": k}` — l'option k devient une **ligne horizontale en
  pointillés neutres**, sur toute la largeur du graphique. Son nom s'écrit au
  bout gauche de la ligne, par l'overlay `option_k`. C'est un repère : elle se
  trace dès le début du plan (1,5 s), toujours avant la jauge, **sans
  révélation ni mot déclencheur**. Écris son nom sans `declencheur` : il
  arrive avec la ligne.
- **`donnees` ne porte qu'une ligne** : `[[autre option, écart]]`. La
  référence n'a pas de valeur ; lui en écrire une (`[k, 0]`) arrête le build.
- L'autre option est une **jauge suspendue sous la ligne**, de hauteur
  proportionnelle à l'écart, son montant écrit dessous et son nom (overlay
  `option_` de l'autre) sous le montant. Sans `declencheur`, ce nom arrive
  quand la jauge commence à descendre.
- `natures` : `"neutre"` au rang de la référence, et pour l'autre
  **`"manque_a_gagner"`** (orange `MANQUE` hachuré, montant **tel que tu
  l'écris** : `4` donne « 4 % », `-4` donne « −4 % » — n'écris le signe que si
  la voix le dit) ou **`"perte"`** (`NEG`, signe moins écrit par le moteur ;
  écris la valeur positive). Aucune autre nature : `make check` refuse une
  référence qui n'est pas neutre et une jauge en `"gain"` ou `"neutre"`.
- `echelle` (facultatif) : l'écart qui occuperait toute la hauteur libre.
  Sans elle, la jauge occupe 0,6 de cette hauteur, quelle que soit sa valeur :
  deux plans ne se comparent donc pas à l'œil. Donne la même `echelle` à deux
  plans qui portent la même grandeur, jamais à deux grandeurs différentes
  (4 % du capital final et 0,2 % de rendement par an ne se comparent pas).
- **À l'écran : ni axe gradué, ni numéro de catégorie, ni « 0 % ».**
- Un seul élément dans `revelations` : **`value_1`**, la jauge, sur le mot qui
  énonce l'écart (tracé, 6 s au plus). `pictogrammes`, `ecart`, `suite` et
  `mise_en_avant` ne se combinent pas avec `reference`.

**Exemple exemplaire, ligne de référence** — ce qu'étaler coûte par rapport à
tout placer d'un coup. **C'est celui-ci qu'il faut imiter pour un manque à
gagner.** La référence est nommée dès la première image ; l'écart descend vers
son chiffre, sans signe parce que la voix dit « quatre pour cent de moins » et
que le dessin dit déjà le sens ; un seul encart, qui dit ce que la voix ne dit
pas. Plan d'essai figé : `video/outils/essais/comparaison_reference.json`.

```json
{
  "vo_fr": "En étalant sur un an, on finit en moyenne avec quatre pour cent de moins que si l'on avait tout placé d'un coup.",
  "type_visuel": "manim",
  "manim_brief": {
    "composant": "Comparaison",
    "unite": "percent",
    "reference": {"option": 1},
    "donnees": [[2, 4]],
    "natures": ["neutre", "manque_a_gagner"],
    "revelations": [
      {"element": "value_1", "t_rel_s": 4.0, "declencheur": "quatre pour cent"}
    ]
  },
  "overlay_texte": [
    {"ancre": "titre_haut", "t_rel_s": 0.5, "texte_fr": "L'étalement"},
    {"ancre": "option_1", "t_rel_s": 1.0, "texte_fr": "Tout d'un coup"},
    {"ancre": "option_2", "t_rel_s": 2.0, "texte_fr": "Étalé sur 1 an"},
    {"ancre": "centre", "t_rel_s": 5.5, "texte_fr": "Capital final"},
    {"ancre": "bas", "t_rel_s": 0.5, "texte_fr": "Calcul Clair net enrichi, données Shiller (Yale), 1871-2023"}
  ]
}
```

Ce que ça donne : la ligne « Tout d'un coup » se trace dans la première
seconde et demie ; la jauge hachurée descend aussitôt sous la ligne, « Étalé
sur 1 an » dessous, et « 4 % » s'écrit sur « quatre pour cent » ; l'encart
précise ensuite de quel capital on parle, et reste. **Ne fais jamais** de la
référence une colonne à 0 (`"donnees": [[1, 0], [2, 4]]` sans `reference`) :
`make check` le refuse (R10). Si le chiffre arrive tard dans la phrase, la
jauge ne descend que 6 s avant lui : un plan où rien d'autre ne vit d'ici là
est refusé (R6) — c'est la voix ou la famille qu'il faut revoir, pas des
encarts qu'il faut ajouter.

**Comment les deux options se partagent le temps** : comme les barres, un
seul tracé bouge à la fois, et il commence à monter pendant que la voix parle
encore de l'élément précédent. Alterne les options dans l'ordre où la voix les
oppose. Laisse au moins 0,7 s entre deux valeurs énoncées. Un tracé qui suit un
écart ou une mise en avant attend sa fin pour partir : pour qu'une `suite`
monte sur toute sa durée, place son mot au moins 7,7 s après le surgissement
qui la précède (1,5 s + 0,2 s + 6 s), sinon elle monte plus vite.

Une jauge trop basse pour qu'on la voie monter (moins de 0,3 unité de haut,
comme 55 € face à 2 400 €) n'anticipe pas : six secondes d'un trait immobile
à l'œil ne sont pas du mouvement. Elle monte en 0,5 s, juste avant son mot.

**Quand la première donnée tarde** — si le premier mouvement de donnée
arrive plus de 4 s après le début du plan, la structure de la comparaison se
construit pendant toute l'attente, sans aucune valeur : colonne par colonne,
sa ligne de base et un socle clair sous chaque jauge, puis le contour vide de
la jauge, à la hauteur maximale du plan (le même pour toutes : il ne dit rien
des valeurs) ; le séparateur vient avec la seconde colonne. Ni chiffre, ni
jauge remplie, ni pictogramme : le nombre de pictogrammes est une
information, il attend son mot. Les étapes s'étalent à pas régulier sur
toute l'attente ; au-delà de 3 s entre deux étapes, le build avertit que la
première donnée arrive trop tard pour que la structure seule tienne l'écran.
Un nom d'option sans `declencheur` apparaît avec sa colonne ; avec un
`declencheur`, sur son mot. Rien à écrire pour cela : c'est le moteur qui
décide. Cela ne dispense pas de R5 : une première valeur tôt reste la règle.

**Pictogrammes disponibles** (Lucide, licence ISC, `video/pictos/lucide/`) :
`banknote`, `building-2`, `calendar`, `coins`, `flag`, `hand-coins`, `hotel`,
`hourglass`, `house`, `landmark`, `percent`, `piggy-bank`, `sprout`,
`trending-up`, `user`, `vault`, `wallet`. Aucun autre : un nom absent de
cette liste est refusé. `vault` (coffre-fort) figure un dépositaire, une
garde ; `landmark` (bâtiment à colonnes), une banque ou une institution,
comme la Bourse : ne pas les employer l'un pour l'autre.

**Exemple réel** — le plan pilote S02 de l'EP001c, validé à l'écran le
17/10/2026, puis dans sa version 2 le 18/10/2026 (structure construite
pendant l'attente). Il est vrai mais **pas exemplaire** : la première valeur
n'est lisible qu'à 8,14 s, contre R5, parce que les deux phrases d'ouverture
(« Sauf que tout commence mal. Les intérêts, c'est ce que votre épargne vous
rapporte. ») ne portent aucun chiffre. La structure et les overlays d'option
et de titre occupent l'attente.

```json
{
  "type_visuel": "manim",
  "manim_brief": {
    "composant": "Comparaison",
    "unite": "EUR",
    "donnees": [[1, 55], [2, 2400]],
    "couleurs": ["INTEREST", "CONTRIB"],
    "pictogrammes": [{"option": 2, "icone": "calendar", "nombre": 12}],
    "ecart": {"entre": [1, 2]},
    "mise_en_avant": {"option": 1},
    "suite": {"option": 1},
    "revelations": [
      {"element": "value_1", "t_rel_s": 8.14, "declencheur": "cinquante-cinq euros, pour deux"},
      {"element": "value_2", "t_rel_s": 9.62, "declencheur": "deux mille quatre cents"},
      {"element": "pictos_1", "t_rel_s": 13.48, "declencheur": "douze mois"},
      {"element": "gap", "t_rel_s": 16.27, "declencheur": "ça ne vaut pas la peine"},
      {"element": "highlight", "t_rel_s": 18.96, "declencheur": "l'effet paraît nul"},
      {"element": "suite", "t_rel_s": 31.4, "declencheur": "cache la suite"}
    ]
  },
  "overlay_texte": [
    {"ancre": "option_1", "t_rel_s": 2.22, "texte_fr": "Intérêts", "declencheur": "intérêts, c'est"},
    {"ancre": "titre_haut", "t_rel_s": 5.56, "texte_fr": "Année 1", "declencheur": "première année"},
    {"ancre": "option_2", "t_rel_s": 10.53, "texte_fr": "Versements", "declencheur": "versés"},
    {"ancre": "bas", "t_rel_s": 23.0, "texte_fr": "Source : AMF, décembre 2021", "declencheur": "l'a écrit"}
  ]
}
```

Ce que ça donne : la première donnée tarde, la structure se construit de 0 à
7,44 s en quatre étapes à 1,86 s d'intervalle (base et socle des intérêts,
contour vide, base et socle des versements avec le séparateur, contour vide),
entre lesquelles « Intérêts » et « Année 1 » arrivent sur leur mot ; la jauge
de 55 €, un trait, monte en 0,5 s et « 55 € » s'écrit sur « cinquante-cinq » ;
la jauge de
2 400 € monte en 1,3 s ; les douze calendriers apparaissent un à un de 9,82 s
à « douze mois » ; l'écart surgit sur « ça ne vaut pas la peine », la mise en
avant sur « l'effet paraît nul » ; la bande monte de 25,4 s à « cache la
suite », et l'argent y monte jusqu'à la fin du plan. Sur la voix par blocs de
l'EP001c, aucune immobilité de plus de 2 s avant la première donnée, 2,9 s au
plus sur le plan (27,9 s figées au diagnostic, en fond animé).

**Exemple exemplaire** — le même propos, écrit pour respecter toutes les
règles. **C'est celui-ci qu'il faut imiter.** La première phrase porte la
première valeur ; chaque valeur et le nombre de pictogrammes ont leur
révélation sur le mot qui les énonce ; la `suite` vient assez tard après la
mise en avant pour monter sur toute sa durée. Les `t_rel_s` sont des
estimations (3,94 syllabes/s) que le recalage remplacera.

```json
{
  "vo_fr": "À cinq pour cent, vos intérêts de la première année : cinquante-cinq euros. Vos versements, eux : deux mille quatre cents euros. Cinquante-cinq euros, pour douze mois d'efforts. Vu comme ça, l'écart semble sans appel, et l'effet paraît nul. Ce que le temps fabrique ne se voit pas encore : il travaille en silence.",
  "type_visuel": "manim",
  "manim_brief": {
    "composant": "Comparaison",
    "unite": "EUR",
    "donnees": [[1, 55], [2, 2400]],
    "couleurs": ["INTEREST", "CONTRIB"],
    "pictogrammes": [{"option": 2, "icone": "calendar", "nombre": 12}],
    "ecart": {"entre": [1, 2]},
    "mise_en_avant": {"option": 1},
    "suite": {"option": 1},
    "revelations": [
      {"element": "value_1", "t_rel_s": 3.3, "declencheur": "cinquante-cinq euros. Vos"},
      {"element": "value_2", "t_rel_s": 6.09, "declencheur": "deux mille quatre cents"},
      {"element": "pictos_1", "t_rel_s": 9.39, "declencheur": "douze mois"},
      {"element": "gap", "t_rel_s": 11.17, "declencheur": "l'écart semble"},
      {"element": "highlight", "t_rel_s": 12.94, "declencheur": "l'effet paraît nul"},
      {"element": "suite", "t_rel_s": 18.27, "declencheur": "en silence"}
    ]
  },
  "overlay_texte": [
    {"ancre": "option_1", "t_rel_s": 1.02, "texte_fr": "Intérêts", "declencheur": "vos intérêts"},
    {"ancre": "titre_haut", "t_rel_s": 2.54, "texte_fr": "Année 1", "declencheur": "première année"},
    {"ancre": "option_2", "t_rel_s": 4.82, "texte_fr": "Versements", "declencheur": "Vos versements"},
    {"ancre": "bas", "t_rel_s": 14.21, "texte_fr": "Hypothèse de calcul : 200 € par mois, 5 % par an", "declencheur": "Ce que le temps"}
  ]
}
```

Ce que ça donne : le cadre se pose en 1 s ; la jauge des intérêts monte et
« 55 € » s'écrit sur « cinquante-cinq » ; celle des versements monte pendant
« Vos versements, eux » et atteint 2 400 € sur son mot ; les calendriers
comblent l'attente jusqu'à « douze mois » ; écart puis mise en avant ; la
bande part à 14,64 s, à la fin de la mise en avant, et l'argent y monte
jusqu'au dernier mot. Aucune immobilité de plus de 2 s.

#### `Flux` — nœuds, liens, argent qui circule

Des nœuds reliés par des flèches, où l'argent circule en particules : du
versement vers l'enveloppe, de l'enveloppe vers les intérêts, des intérêts
vers l'enveloppe. Pour montrer un mécanisme : d'où vient l'argent, où il
s'accumule, ce qu'il produit. Un nœud est un pictogramme dans un cercle ; son
nom passe en overlay sur `noeud_k`, celui d'un flux sur `lien_k` (R7) ; le
cadre d'un accent sur `node_k` englobe son nom, sans jamais le couper
(16/12/2026). Les
montants, eux, sont écrits dans la scène, sur leur lien.

**Pas de `donnees`** : la structure est dans `noeuds` et `liens`.

**Paramètres** :

| Paramètre | Obligatoire | Valeurs admises | Effet |
|---|---|---|---|
| `noeuds` | **oui** | `[{"icone": nom, "position": [x, y], "couleur": c}]` | Un nœud par entrée ; `node_1` est le premier. `icone` : la liste des pictogrammes de `Comparaison`. `position` en unités de scène, centre (0, 0) : x de −5,5 à 5,5, y de −2,4 à 1,8 ; sans position, les nœuds s'alignent de gauche à droite. `couleur` : celle du cercle (gris clair par défaut). |
| `liens` | **oui** | `[{"de": i, "vers": j, "couleur": c, "intensite": n, "courbure": a, "montant": v, "format": f}]` | Une flèche du nœud i vers le nœud j ; `link_1` est le premier. `intensite` (1 à 3) règle le débit visible des particules : un flux plus fort se voit plus dense. `courbure` (en radians, 1,0 conseillé) courbe le lien : deux liens opposés entre les mêmes nœuds, de même courbure, forment une boucle. `montant` est facultatif ; s'il est écrit, il vient des sources (R3). `format` dit comment il s'écrit sur le lien : `"euro"` par défaut (« 200 € »), `"pct"` (« 1,7 % »), `"nombre"` (« 1,7 »), `"facteur"` (« ×3 ») — les mêmes que `LineChart`. Un flux qui porte un pourcentage **doit** écrire `"format": "pct"` : sans lui, 1,7 s'écrirait « 1,7 € », un chiffre faux. Un format inconnu arrête le build. |
| `mise_en_avant` | non | `{"liens": [k, …]}` | Ces liens s'affirment ; les autres s'estompent, avec leurs particules et leur montant. |

**Le sens d'un lien : `nature`** (R10). Chaque lien peut porter
`"nature"` : `"neutre"` (défaut), `"gain"` ou `"perte"`. **Jamais
`"manque_a_gagner"`** : voir sous le tableau.

| `nature` | Sens de la flèche | Couleur | Montant | Effet |
|---|---|---|---|---|
| `"neutre"` | de la source vers la destination | celle de `couleur` | tel quel (« 200 € ») | Un versement, un transfert : rien n'est gagné ni perdu. |
| `"gain"` | de ce qui rapporte **vers celui qui gagne** | ambre, imposée | précédé de « + » (« +7 % ») | — |
| `"perte"` | **part de celui qui perd**, vers ce qui lui prend (frais, impôt, inflation) | `NEG`, imposée | précédé du signe moins (« −1,2 % ») | Le nœud qui perd rétrécit légèrement (à 88 %) dès que le montant est écrit ; à chaque nouvelle perte encore, sans passer sous 70 %. |

**`"manque_a_gagner"` est interdit sur un lien** (règle du 15/11/2026, R10) :
un lien est un mouvement d'argent, un manque à gagner est un écart. « Étaler
rapporte 0,2 % de moins par an » ne se dessine pas par une flèche vers le
spectateur — elle se lirait « vous recevez 0,2 % » — mais par une
`Comparaison` ou des `Bars` aux `natures` `"manque_a_gagner"`, ou par la
marche d'une `Cascade`. `make check` refuse le lien. Le plan d'essai
`video/outils/essais/manque_flux.json`, qui le montrait, n'est plus un
exemple : il est refusé lui aussi, et ne reste figé que pour la
non-régression du dessin des scripts antérieurs.

Avec `gain` ou `perte`, n'écris pas `couleur` : la nature l'impose, et `make
check` refuse un brief où les deux se contredisent. Écris `montant` en valeur
positive, sans signe : c'est le moteur qui l'ajoute. Une perte que la voix ne
chiffre pas se déclare quand même (`"nature": "perte"`, sans `montant`) : le
lien est tracé en `NEG` et le nœud rétrécit quand la flèche part. **Une perte
se dessine toujours ainsi** : un lien qui arrive sur celui qui perd, ou tracé
en bleu ou en ambre, dit à l'image le contraire de la voix (EP004 S17, « 1,2 %
perdus » montrés comme un flux entrant).

**Éléments adressables dans `revelations`** :

| Élément | Type | Remarque |
|---|---|---|
| `node_k` | surgissement (1,5 s) | Le nœud apparaît sur son mot. |
| `link_k` | surgissement (1,5 s) | La flèche se trace de sa source à sa cible sur son mot ; son montant s'écrit au même instant. Puis l'argent y circule jusqu'à la fin du plan. Ses deux nœuds doivent déjà être là, ou arriver sur le même mot : le build signale un lien qui part avant eux. |
| `highlight` | surgissement (1,5 s) | Exige `mise_en_avant`. |

`Flux` n'a pas de cadre : le premier nœud est la première donnée (R5). Un nœud
et le lien qui y mène peuvent partager un mot : ils forment une seule
apparition. Tant qu'aucun lien n'est posé, l'écran ne vit que des
surgissements : moins de 4 s entre deux nœuds (R6). Dès qu'un lien est posé,
l'argent qui circule tient l'écran jusqu'à la fin.

**Exemple réel** — le plan pilote S12 de l'EP001c, validé à l'écran le
17/10/2026, qui remplace un b-roll sans overlay. L'analogie du jeu de société
en est le propos : la case départ est le versement fixe (bleu), les loyers
sont les intérêts (ambre). Aucun visuel de marque : pictogrammes génériques,
et le nom du jeu n'est écrit nulle part. Pas de montant : le script n'en
avance aucun.

```json
{
  "type_visuel": "manim",
  "manim_brief": {
    "composant": "Flux",
    "noeuds": [
      {"icone": "flag", "position": [-4.8, 0.2]},
      {"icone": "wallet", "position": [0.0, 0.2]},
      {"icone": "house", "position": [4.6, 1.35]},
      {"icone": "hotel", "position": [4.6, -1.45]}
    ],
    "liens": [
      {"de": 1, "vers": 2, "couleur": "CONTRIB", "intensite": 1},
      {"de": 3, "vers": 2, "couleur": "INTEREST", "intensite": 2},
      {"de": 4, "vers": 2, "couleur": "INTEREST", "intensite": 2}
    ],
    "mise_en_avant": {"liens": [2, 3]},
    "revelations": [
      {"element": "node_2", "t_rel_s": 1.95, "declencheur": "vous vivez"},
      {"element": "node_1", "t_rel_s": 3.97, "declencheur": "case départ. Puis"},
      {"element": "link_1", "t_rel_s": 3.97, "declencheur": "case départ. Puis"},
      {"element": "node_3", "t_rel_s": 6.11, "declencheur": "maisons"},
      {"element": "node_4", "t_rel_s": 7.08, "declencheur": "hôtels"},
      {"element": "link_2", "t_rel_s": 10.0, "declencheur": "loyers"},
      {"element": "link_3", "t_rel_s": 10.0, "declencheur": "loyers"},
      {"element": "highlight", "t_rel_s": 11.04, "declencheur": "plus que la case"}
    ]
  },
  "overlay_texte": [
    {"ancre": "noeud_2", "t_rel_s": 1.95, "texte_fr": "Vous", "declencheur": "vous vivez"},
    {"ancre": "noeud_1", "t_rel_s": 3.97, "texte_fr": "Case départ", "declencheur": "case départ. Puis"},
    {"ancre": "noeud_3", "t_rel_s": 6.11, "texte_fr": "Maisons", "declencheur": "maisons"},
    {"ancre": "noeud_4", "t_rel_s": 7.08, "texte_fr": "Hôtels", "declencheur": "hôtels"},
    {"ancre": "lien_2", "t_rel_s": 10.0, "texte_fr": "Loyers", "declencheur": "loyers"}
  ]
}
```

Ce que ça donne : « Vous » apparaît sur « vous vivez », la case départ et sa
flèche sur « case départ », et l'argent circule dès 5,47 s ; maisons et hôtels
surgissent sur leur mot ; les deux flux de loyers, plus denses, partent sur
« loyers » ; sur « plus que la case », ils s'affirment et la case départ
s'estompe. Plus longue immobilité : les 2 premières secondes (14,7 s figées
avant, en b-roll).

**Exemple exemplaire** — un mécanisme avec ses montants : versement,
enveloppe, intérêts qui y restent. **C'est celui-ci qu'il faut imiter.** Le
premier montant est dans la première phrase, sur le lien qui le porte ; chaque
nœud et chaque lien arrivent sur le mot qui les nomme ; la boucle
enveloppe ↔ intérêts est faite de deux liens opposés de même courbure. Les
`t_rel_s` sont des estimations (3,94 syllabes/s) que le recalage remplacera.

```json
{
  "vo_fr": "Chaque mois, vous versez deux cents euros sur votre livret. Ce livret, c'est l'enveloppe : il garde votre capital. Au bout d'un an, il produit cinquante-cinq euros d'intérêts. Et ces intérêts restent dans l'enveloppe : l'année suivante, ils rapportent à leur tour. C'est la capitalisation.",
  "type_visuel": "manim",
  "manim_brief": {
    "composant": "Flux",
    "noeuds": [
      {"icone": "hand-coins", "position": [-4.8, -0.2]},
      {"icone": "piggy-bank", "position": [0.0, -0.2]},
      {"icone": "sprout", "position": [4.6, -0.2]}
    ],
    "liens": [
      {"de": 1, "vers": 2, "couleur": "CONTRIB", "intensite": 1, "montant": 200},
      {"de": 2, "vers": 3, "couleur": "INTEREST", "intensite": 1, "courbure": 1.0, "montant": 55},
      {"de": 3, "vers": 2, "couleur": "INTEREST", "intensite": 2, "courbure": 1.0}
    ],
    "mise_en_avant": {"liens": [3]},
    "revelations": [
      {"element": "node_1", "t_rel_s": 0.76, "declencheur": "vous versez"},
      {"element": "node_2", "t_rel_s": 1.52, "declencheur": "deux cents euros"},
      {"element": "link_1", "t_rel_s": 1.52, "declencheur": "deux cents euros"},
      {"element": "node_3", "t_rel_s": 8.63, "declencheur": "cinquante-cinq euros"},
      {"element": "link_2", "t_rel_s": 8.63, "declencheur": "cinquante-cinq euros"},
      {"element": "link_3", "t_rel_s": 12.18, "declencheur": "restent dans l'enveloppe"},
      {"element": "highlight", "t_rel_s": 14.72, "declencheur": "rapportent à leur tour"}
    ]
  },
  "overlay_texte": [
    {"ancre": "noeud_1", "t_rel_s": 0.76, "texte_fr": "Versement mensuel", "declencheur": "vous versez"},
    {"ancre": "noeud_2", "t_rel_s": 4.31, "texte_fr": "Enveloppe", "declencheur": "c'est l'enveloppe"},
    {"ancre": "noeud_3", "t_rel_s": 8.63, "texte_fr": "Intérêts", "declencheur": "cinquante-cinq euros"}
  ]
}
```

Ce que ça donne : le versement apparaît sur « vous versez » ; l'enveloppe, la
flèche et « 200 € » sur « deux cents euros », et l'argent circule dès 3 s ;
les intérêts et « 55 € » sur « cinquante-cinq euros » ; le retour des intérêts
vers l'enveloppe ferme la boucle sur « restent dans l'enveloppe », et
s'affirme sur « rapportent à leur tour ». L'écran n'est jamais figé après la
première seconde.

**Exemple exemplaire d'une perte et d'un gain** — **à imiter dès qu'un lien
est une perte ou un gain.** Le lien de perte part de l'épargne et va vers les
frais ; le lien de gain vient du marché et arrive sur l'épargne ; ni l'un ni
l'autre n'écrit `couleur` ni signe. Les `t_rel_s` sont des estimations
(3,94 syllabes/s) que le recalage remplacera.

```json
{
  "vo_fr": "Vous placez votre épargne dans un fonds. Chaque année, il vous prélève un virgule huit pour cent de frais. Et le marché, lui, vous rapporte sept pour cent.",
  "type_visuel": "manim",
  "manim_brief": {
    "composant": "Flux",
    "noeuds": [
      {"icone": "wallet", "position": [0.0, -0.2]},
      {"icone": "percent", "position": [4.6, -0.2]},
      {"icone": "trending-up", "position": [-4.8, -0.2]}
    ],
    "liens": [
      {"de": 1, "vers": 2, "nature": "perte", "intensite": 1, "montant": 1.8, "format": "pct"},
      {"de": 3, "vers": 1, "nature": "gain", "intensite": 2, "montant": 7, "format": "pct"}
    ],
    "revelations": [
      {"element": "node_1", "t_rel_s": 0.76, "declencheur": "votre épargne"},
      {"element": "node_2", "t_rel_s": 4.31, "declencheur": "un virgule huit"},
      {"element": "link_1", "t_rel_s": 4.31, "declencheur": "un virgule huit"},
      {"element": "node_3", "t_rel_s": 6.60, "declencheur": "le marché"},
      {"element": "link_2", "t_rel_s": 8.38, "declencheur": "sept pour cent"}
    ]
  },
  "overlay_texte": [
    {"ancre": "noeud_1", "t_rel_s": 0.76, "texte_fr": "Votre épargne", "declencheur": "votre épargne"},
    {"ancre": "noeud_2", "t_rel_s": 4.31, "texte_fr": "Frais du fonds", "declencheur": "un virgule huit"},
    {"ancre": "noeud_3", "t_rel_s": 6.60, "texte_fr": "Marché", "declencheur": "le marché"}
  ]
}
```

Ce que ça donne : l'épargne apparaît sur « votre épargne » ; sur « un virgule
huit », les frais surgissent, une flèche `NEG` part de l'épargne vers eux avec
« −1,8 % », et le nœud de l'épargne rétrécit ; le marché surgit sur son mot,
puis, sur « sept pour cent », une flèche ambre arrive sur l'épargne avec
« +7 % ». Plus longue attente : 2,05 s, entre l'arrivée de l'épargne et les
frais.

#### `Erosion` — un capital qui fond

Ce que des frais, l'inflation, l'impôt ou une moins-value **retirent** à une
somme. **C'est la famille par défaut d'une perte** (R10) : dès que la voix dit
qu'une somme diminue, c'est elle qu'il faut prendre, avant `Flux` ou `Bars`.

Une colonne aux couleurs du capital, sa valeur écrite au-dessus. À chaque
perte nommée par la voix, une tranche proportionnelle se détache du haut de la
colonne, vire au `NEG`, glisse sur le côté avec son montant (« −1,2 % » ou
« −340 € »), puis s'estompe à moitié et reste visible en fantôme. La colonne
restante garde sa valeur affichée, qui défile en compteur jusqu'à ce qu'il
reste.

**Pas de `donnees`** : tout est dans `capital` et `pertes`.

**Paramètres** :

| Paramètre | Obligatoire | Valeurs admises | Effet |
|---|---|---|---|
| `capital` | **oui** | nombre positif, sourcé | La somme de départ : la hauteur entière de la colonne. |
| `pertes` | **oui** | `[{"montant": v, "format": f, "reste": r, "annees": n}]`, 1 à 6 | Une entrée par perte que la voix nomme (R9), dans l'ordre. `montant` : ce que la voix énonce, en valeur positive ; le moteur l'écrit en `NEG` avec le signe moins. `format` : `"euro"`, `"pct"`, `"nombre"` (par défaut, celui de `capital`) ; un pourcentage **doit** écrire `"format": "pct"`. `reste` : **ce qu'il reste après cette perte**, dans l'unité de `capital` — obligatoire et sourcé (R3 : le moteur ne calcule rien) ; il règle la hauteur de la tranche et la valeur où le compteur s'arrête. `annees` (défaut 1) : voir la variante temporelle. |
| `format` | non | `"euro"` (défaut), `"dollar"`, `"nombre"`, `"pct"` | Écriture de la valeur de la colonne : `"dollar"` écrit « 1 000 $ », « 422 $ » (un capital en dollars, 16/12/2026). Pendant qu'elle défile, la valeur garde les décimales de celle où elle arrive : pas de « 34,50 » en montant vers « 1 000 ». |
| `couleur` | non | `"CONTRIB"` (défaut), `"INTEREST"`, `"TEAL"` | Couleur de la colonne : bleu pour ce que l'on a versé, ambre pour des gains. Jamais `NEG`, réservé à ce qui est perdu : le moteur le refuse. |
| `cumul` | non | `{"montant": v, "format": f}` | Le total perdu, sourcé, écrit en grand à côté d'une accolade `NEG` qui embrasse toutes les tranches perdues. |

**Variante temporelle : `annees` > 1.** La perte se répète chaque année : la
tranche se détache année après année, en accéléré (une tranche par année,
de plus en plus fine puisque chacune se prend sur ce qu'il reste), et le
compteur descend avec elles. `montant` reste le taux ou la somme **d'une
année** (« −1,2 % ») ; `reste` est ce qu'il reste **au bout des n années** ;
le total se dit avec `cumul`. C'est ce qui montre un effet cumulé.

**Éléments adressables dans `revelations`** :

| Élément | Type | Remarque |
|---|---|---|
| `capital` | tracé (6 s au plus) | La colonne monte et atteint sa hauteur sur le mot qui énonce la somme ; sa valeur défile avec elle. Si ce mot tombe dans la première seconde, elle monte en 0,6 s à partir du mot. Première donnée du plan (R5). |
| `perte_k` | tracé (6 s au plus) | Sur son mot, le montant s'écrit et la tranche commence à se détacher : 1,8 s au plus pour une tranche seule ; avec `annees`, jusqu'à 6 s, ou jusqu'à la révélation suivante. Une perte ne part jamais avant la fin de la précédente. |
| `reste` | étiquette (0,3 s) | Facultatif. Sur le mot qui énonce ce qu'il reste, la valeur de la colonne s'affirme (agrandie, soulignée). À placer après la dernière perte. |
| `cumul` | surgissement (1,5 s) | Exige `cumul`. L'accolade et le total surgissent sur le mot qui énonce le total perdu. |

**Ancres d'overlay** (R7 : la scène n'écrit que des chiffres) : `capital`,
sous la colonne (« Capital placé ») ; `perte_k`, à droite du montant de la
perte k (« de frais par an », « Impôt ») — 2,4 unités de large au plus, soit
une vingtaine de caractères ; `cumul`, sous le total (« en 20 ans »).

Avec des encarts `centre`, la place se réduit. Le dessin ne déborde jamais sur
leur colonne : si la colonne, les montants, les noms, l'accolade et le total
n'y tiennent pas, les noms des pertes passent **sous** leur montant, puis se
resserrent ; un nom de perte ou du total trop long pour sa place passe sur
deux lignes plutôt que de rétrécir, et le nom du total part alors du bord
gauche du total. Garde des noms courts.

`Erosion` n'a pas de cadre. Tant qu'une tranche se détache ou que le compteur
défile, l'écran vit ; entre deux pertes d'une seule tranche, compte 1,8 s de
mouvement puis moins de 4 s d'attente (R6). Avec des encarts `centre`, la
colonne et les noms se resserrent à gauche de leur colonne.

Validée à l'écran le 13/11/2026 sur le plan d'essai
`video/outils/essais/erosion.json`.

**Exemple exemplaire** — l'effet cumulé de frais annuels. **C'est celui-ci
qu'il faut imiter.** La somme est dans la première phrase ; la perte part sur
le mot qui énonce son taux et se détache pendant que la voix déroule les
vingt ans ; le total et ce qu'il reste arrivent chacun sur leur chiffre.
Valeurs de calcul : 10 000 × 0,988^20 = 7 855 ; 10 000 − 7 855 = 2 145. Les
`t_rel_s` sont des estimations (3,94 syllabes/s) que le recalage remplacera.

```json
{
  "vo_fr": "Vous placez dix mille euros dans un fonds. Chaque année, ce fonds prélève un virgule deux pour cent de frais. Au bout de vingt ans, ces frais vous ont coûté deux mille cent quarante-cinq euros. Il vous reste sept mille huit cent cinquante-cinq euros.",
  "type_visuel": "manim",
  "manim_brief": {
    "composant": "Erosion",
    "capital": 10000,
    "pertes": [
      {"montant": 1.2, "format": "pct", "reste": 7855, "annees": 20}
    ],
    "cumul": {"montant": 2145},
    "revelations": [
      {"element": "capital", "t_rel_s": 0.76, "declencheur": "dix mille euros"},
      {"element": "perte_1", "t_rel_s": 4.31, "declencheur": "un virgule deux"},
      {"element": "cumul", "t_rel_s": 9.14, "declencheur": "deux mille cent quarante-cinq"},
      {"element": "reste", "t_rel_s": 11.93, "declencheur": "sept mille huit cent"}
    ]
  },
  "overlay_texte": [
    {"ancre": "capital", "t_rel_s": 0.76, "texte_fr": "Capital placé", "declencheur": "dix mille euros"},
    {"ancre": "perte_1", "t_rel_s": 4.31, "texte_fr": "de frais par an", "declencheur": "un virgule deux"},
    {"ancre": "bas", "t_rel_s": 5.33, "texte_fr": "Hypothèse de calcul : 1,2 % de frais par an, hors rendement", "declencheur": "pour cent de frais"},
    {"ancre": "cumul", "t_rel_s": 9.14, "texte_fr": "en 20 ans", "declencheur": "deux mille cent quarante-cinq"}
  ]
}
```

Ce que ça donne : la colonne monte dès « dix mille euros » et affiche
« 10 000 € » à 1,36 s ; sur « un virgule deux », « −1,2 % » s'écrit et vingt tranches se
détachent une à une jusqu'à 8,94 s, pendant que le compteur descend à
« 7 855 € » ; l'accolade et « −2 145 € » surgissent sur leur chiffre ; sur
« sept mille huit cent », la valeur restante s'affirme. Plus longue attente :
2,95 s, entre la colonne posée et la première tranche.

#### `Cascade` — du brut au net

Décomposer un résultat en étapes successives : rendement affiché → frais →
impôts → inflation → ce qu'il reste. À prendre quand la voix **énumère
plusieurs retraits ou ajouts** entre un chiffre de départ et un chiffre
d'arrivée ; pour une seule perte, ou une perte répétée dans le temps, c'est
`Erosion`.

Un graphique en cascade, de gauche à droite. La première barre (le brut) est
pleine. Chaque étape est une marche qui part du niveau précédent : elle
descend, en `NEG`, pour une perte ; elle monte, en ambre, pour un gain (R10).
Un fin trait pointillé relie chaque niveau à la marche suivante. La dernière
barre (le net) se pose en plein, depuis zéro, dans la couleur du départ — en
`NEG` si le résultat est négatif.

**Pas de `donnees`** : tout est dans `depart`, `marches` et `arrivee`.

**Paramètres** :

| Paramètre | Obligatoire | Valeurs admises | Effet |
|---|---|---|---|
| `format` | **oui** | `"pct"`, `"euro"`, `"nombre"` | Écriture de toutes les valeurs. |
| `depart` | **oui** | nombre, sourcé | La valeur de départ : la première barre. |
| `marches` | **oui** | `[{"montant": v, "nature": "perte" \| "gain" \| "manque_a_gagner"}]`, 1 à 6 | Une marche par étape que la voix nomme (R9), dans l'ordre. `nature` est obligatoire : c'est elle qui donne le sens, la couleur et le signe (« −1,5 % », « +0,4 % »). `montant` en valeur positive pour une perte ou un gain. Un manque à gagner descend, **hachuré**, en `MANQUE`, et son montant s'écrit tel qu'il est donné (`-2` : « −2 % »). |
| `arrivee` | **oui** | nombre, sourcé | La valeur d'arrivée : la dernière barre. Le moteur ne la calcule pas (R3) ; il vérifie qu'elle est bien celle où mènent les marches, et **arrête le build** sinon (7 − 1,5 − 1,6 − 2 doit faire 1,9, à 0,011 près). |
| `couleur` | non | `"INTEREST"` (défaut), `"CONTRIB"`, `"TEAL"` | Couleur de la barre de départ et d'arrivée : ambre pour un rendement ou un gain, bleu pour une somme versée. Jamais `NEG`. |

**Éléments adressables dans `revelations`** — ce sont des barres, montées
selon la règle « v3-phrase » de `Bars` :

| Élément | Type | Remarque |
|---|---|---|
| `depart` | tracé (6 s au plus) | Monte dès le cadre posé et atteint sa hauteur sur son mot, où sa valeur s'écrit. |
| `marche_k` | tracé (6 s au plus) | Ne part qu'au début de la phrase qui contient son propre déclencheur, atteint son niveau sur ce mot, où son montant signé s'écrit. Sous 0,6 s, elle surgit. |
| `arrivee` | tracé (6 s au plus) | Même règle ; sa valeur s'écrit en grand. |

Si plus de 4 s passeraient entre l'arrivée d'une marche et le départ de la
suivante, la marche dont la voix parle encore est encadrée au milieu de
l'attente, comme une barre de `Bars`.

**Ancres d'overlay** (R7) : `depart`, `marche_k`, `arrivee` — le nom de
chaque colonne, sous elle (« Rendement brut », « Frais ») ; tous les noms
prennent la taille du plus contraint, donc **des noms courts** : une
quinzaine de caractères à cinq colonnes, une dizaine à huit. `source_g` — la
source de la colonne g, sous son nom, en fondu à la fin de sa croissance, une
fois par source (g = 1 pour le départ, k + 1 pour la marche k, n + 2 pour
l'arrivée) ; **une source par marche**, elles remplacent la source `bas`.

Validée à l'écran le 13/11/2026 sur le plan d'essai
`video/outils/essais/cascade.json`.

**Exemple exemplaire** — du rendement affiché au rendement réel. **C'est
celui-ci qu'il faut imiter.** Le chiffre de départ est dans la première
phrase ; chaque étape a sa phrase, son nom et son chiffre ; l'arrivée est
énoncée, pas déduite. Chiffres et sources fictifs. Les `t_rel_s` sont des
estimations (3,94 syllabes/s) que le recalage remplacera.

```json
{
  "vo_fr": "Votre placement affiche sept pour cent par an. Les frais en retirent un virgule cinq. Les impôts, un virgule six. Et l'inflation, deux points de plus. Il vous reste un virgule neuf pour cent de rendement réel.",
  "type_visuel": "manim",
  "manim_brief": {
    "composant": "Cascade",
    "format": "pct",
    "depart": 7,
    "marches": [
      {"montant": 1.5, "nature": "perte"},
      {"montant": 1.6, "nature": "perte"},
      {"montant": 2, "nature": "perte"}
    ],
    "arrivee": 1.9,
    "revelations": [
      {"element": "depart", "t_rel_s": 1.78, "declencheur": "sept pour cent"},
      {"element": "marche_1", "t_rel_s": 4.31, "declencheur": "un virgule cinq"},
      {"element": "marche_2", "t_rel_s": 6.09, "declencheur": "un virgule six"},
      {"element": "marche_3", "t_rel_s": 8.12, "declencheur": "deux points"},
      {"element": "arrivee", "t_rel_s": 9.90, "declencheur": "un virgule neuf"}
    ]
  },
  "overlay_texte": [
    {"ancre": "depart", "t_rel_s": 0.0, "texte_fr": "Rendement brut", "declencheur": "Votre placement"},
    {"ancre": "marche_1", "t_rel_s": 3.05, "texte_fr": "Frais", "declencheur": "Les frais"},
    {"ancre": "marche_2", "t_rel_s": 5.33, "texte_fr": "Impôts", "declencheur": "Les impôts"},
    {"ancre": "marche_3", "t_rel_s": 7.36, "texte_fr": "Inflation", "declencheur": "l'inflation"},
    {"ancre": "arrivee", "t_rel_s": 9.14, "texte_fr": "Rendement réel", "declencheur": "Il vous reste"},
    {"ancre": "source_1", "t_rel_s": 1.78, "texte_fr": "Source A, 2025"},
    {"ancre": "source_2", "t_rel_s": 4.31, "texte_fr": "Source A, 2025"},
    {"ancre": "source_3", "t_rel_s": 6.09, "texte_fr": "Source B, 2026"},
    {"ancre": "source_4", "t_rel_s": 8.12, "texte_fr": "Source C, 2025"}
  ]
}
```

Ce que ça donne : la barre du brut monte et affiche « 7 % » sur « sept pour
cent » ; chaque marche part au début de sa phrase et descend jusqu'à son
chiffre, où « −1,5 % », « −1,6 % » puis « −2 % » s'écrivent en `NEG` ; la
barre du réel se pose sur « un virgule neuf », avec « 1,9 % » en grand. Les
sources A, B et C apparaissent chacune une fois, sous leur colonne. Plus
longue attente : 2,74 s, après le dernier chiffre.
#### `Grille` — « x fois sur 10 »

Une fréquence ou une probabilité. **C'est la famille par défaut d'un arrondi
en fraction** (« près de sept fois sur dix », « une année sur cinq ») : elle
rend visible ce que la voix arrondit, et la valeur exacte s'écrit à côté.

Une grille de 10, 20 ou 100 cases neutres (cercles, ou un pictogramme du
catalogue), posée dès l'ouverture. Sur le mot déclencheur, les cases du cas
décrit s'allument une à une, en vague rapide (1,5 s au plus), de gauche à
droite et de haut en bas. La couleur suit le sens (R10) : ambre pour un
succès, `NEG` pour une perte ou un échec du spectateur, vert d'eau pour ce qui
n'est ni l'un ni l'autre. La valeur exacte (« 68,9 % »)
s'écrit en grand, dans la même couleur : à droite d'une grille seule, sous
chaque grille quand il y en a deux.

**Pas de `donnees`** : tout est dans `taille` et `groupes`.

**Paramètres** :

| Paramètre | Obligatoire | Valeurs admises | Effet |
|---|---|---|---|
| `taille` | **oui** | `10`, `20`, `100` | Nombre de cases de chaque grille : 2 × 5, 4 × 5, 10 × 10. Prends le dénominateur que dit la voix : « sept fois sur dix » → 10 ; un pourcentage énoncé tel quel → 100. |
| `groupes` | **oui** | `[{"cases": n, "valeur": v, "format": f, "nature": s}]`, 1 ou 2 | Un groupe par fréquence que la voix énonce. `cases` : le nombre de cases allumées — **l'arrondi que dit la voix** (7 pour « sept fois sur dix »). `valeur` : **la valeur exacte**, sourcée, écrite à côté (68.9). `format` : `"pct"` par défaut. `nature`, obligatoire : `"gain"` (un succès, ambre), `"perte"` (un résultat négatif pour le spectateur, `NEG`), `"manque_a_gagner"` (le spectateur y gagne moins qu'avec l'autre option : `MANQUE`, cases **hachurées**, pictogrammes **en pointillés**), `"neutre"` (ni l'un ni l'autre, vert d'eau) — voir « Quelle `nature` » ci-dessous. |
| `icone` | non | un pictogramme du catalogue (`calendar`, `user`, `coins`…) | Remplace les cercles. À réserver aux grilles de 10 et de 20 : à 100, il ne se lit plus. Un pictogramme plus large que haut (`banknote`) est réduit pour tenir dans le pas de la grille, sans toucher son voisin ; `make check` refuse deux cases voisines qui se chevauchent. |

Le moteur n'arrondit rien (R3) : il vérifie que `cases` est bien l'arrondi de
`valeur` à la case près (68,9 % sur 10 cases : 6,89, donc 7 ; 6 ou 8
**arrêtent le build**). Une fréquence n'est pas un montant : sa valeur
s'écrit sans signe, c'est la couleur qui dit le sens.

**Deux groupes** : deux grilles côte à côte, pour comparer deux fréquences
(« tout d'un coup » contre « étalé »). Chacune a son mot, sa couleur et sa
valeur ; la seconde reste éteinte jusqu'à son mot.

**Quelle `nature`.** `NEG` est réservé à la fréquence d'un **résultat négatif
pour le spectateur** : une perte, un échec. La fréquence de l'**autre option**
d'une comparaison n'est pas une perte : elle est `"neutre"`.

- `"perte"` — « Sur un an, un placement en actions finit **en perte dans
  22 % des cas**. » Le spectateur y perd de l'argent :
  `{"cases": 22, "valeur": 22, "nature": "perte"}`, sur une grille de 100.
- `"neutre"` — « Investir d'un coup fait mieux 68,9 % du temps ; **étaler fait
  mieux dans 31,1 % des cas**. » Personne ne perd, c'est l'autre option qui
  l'emporte : `{"cases": 69, "valeur": 68.9, "nature": "gain"}` puis
  `{"cases": 31, "valeur": 31.1, "nature": "neutre"}`.
- `"manque_a_gagner"` — « Dans 68,9 % des périodes, **étaler vous a fait
  gagner moins** que tout placer d'un coup. » Le spectateur qui étale ne perd
  rien, il gagne moins : `{"cases": 69, "valeur": 68.9, "nature":
  "manque_a_gagner"}`.
- `"gain"` — la fréquence d'un succès, d'un résultat favorable : « le
  placement est gagnant sept fois sur dix ».

Dans le doute entre `"perte"` et `"neutre"` : si la phrase ne dit pas que le
spectateur perd ou échoue, c'est `"neutre"`. Entre `"neutre"` et
`"manque_a_gagner"` : si la phrase dit que le spectateur gagne **moins**
qu'avec l'autre option, c'est un manque à gagner ; si elle dit seulement que
l'autre option l'emporte, c'est `"neutre"`.

**Éléments adressables dans `revelations`** :

| Élément | Type | Remarque |
|---|---|---|
| `groupe_k` | surgissement (1,5 s) | Sur son mot, les cases du groupe k s'allument en vague. Première donnée du plan (R5). |
| `valeur_k` | étiquette (0,3 s) | Facultatif. La valeur exacte du groupe k. Sans révélation, elle s'écrit sur le mot du groupe, avec la vague ; nomme-la si la voix énonce le chiffre exact plus tard. |

**Ancre d'overlay** (R7) : `groupe_k`, le nom du groupe, au-dessus de sa
grille, dans sa couleur (« Investir d'un coup fait mieux ») — 30 caractères
au plus. Avec des encarts, les grilles se réduisent pour tenir à gauche de
leur colonne (l'écart entre deux grilles et la valeur d'une grille seule
gardent leur taille), et le nom ne déborde pas de la place de sa grille : un
nom long y est réduit.

Les grilles éteintes sont du décor. Une fois la vague passée, rien ne bouge :
moins de 4 s jusqu'à la révélation ou l'overlay suivant (R6).

Validée à l'écran le 13/11/2026 sur le plan d'essai
`video/outils/essais/grille.json`.

**Exemple exemplaire** — l'arrondi de la voix, puis le chiffre exact. **C'est
celui-ci qu'il faut imiter.** La voix dit « près de sept fois sur dix » : la
grille a 10 cases et en allume 7 ; elle donne ensuite le chiffre exact, qui
s'écrit sur son mot. Chiffres d'exemple. Les `t_rel_s` sont des estimations
(3,94 syllabes/s) que le recalage remplacera.

```json
{
  "vo_fr": "Investir d'un coup a fait mieux qu'étaler près de sept fois sur dix. Très exactement, dans soixante-huit virgule neuf pour cent des périodes.",
  "type_visuel": "manim",
  "manim_brief": {
    "composant": "Grille",
    "taille": 10,
    "icone": "calendar",
    "groupes": [
      {"cases": 7, "valeur": 68.9, "format": "pct", "nature": "gain"}
    ],
    "revelations": [
      {"element": "groupe_1", "t_rel_s": 2.79, "declencheur": "près de sept fois"},
      {"element": "valeur_1", "t_rel_s": 5.84, "declencheur": "soixante-huit virgule neuf"}
    ]
  },
  "overlay_texte": [
    {"ancre": "groupe_1", "t_rel_s": 0.0, "texte_fr": "Investir d'un coup fait mieux", "declencheur": "Investir d'un coup"}
  ]
}
```

Ce que ça donne : les dix calendriers éteints se posent pendant « Investir
d'un coup a fait mieux » ; sur « près de sept fois », sept s'allument en ambre,
un à un, jusqu'à 4,29 s ; « 68,9 % » s'écrit à droite sur « soixante-huit
virgule neuf ». Plus longue attente : 2,49 s, après le chiffre exact.
#### `Distribution` — la dispersion des résultats

« Sur 1 600 périodes, voici tous les résultats possibles. » Pour un backtest,
pour la notion de risque : montrer **tous** les résultats, pas seulement leur
moyenne. Pour une seule fréquence tirée de ces résultats (« en perte dans
22 % des cas »), c'est `Grille`.

Des points tombent un à un, en accéléré, et s'empilent en histogramme
au-dessus d'un axe gradué, pendant qu'un compteur défile jusqu'au nombre de
résultats. Le compteur, son nom et la légende des points ont leur colonne, à
droite du graphique : rien ne tombe derrière eux. Sous le `seuil`, la zone dit
le sens (voir « Quel sens sous le seuil » ci-dessous) ; au-dessus, les points
sont en ambre. La médiane est marquée d'un trait pointillé, et le cas du
spectateur peut être mis en avant d'un trait plein.

**Pas de `donnees`** : les résultats arrivent déjà rangés, dans `classes`.

**Paramètres** :

| Paramètre | Obligatoire | Valeurs admises | Effet |
|---|---|---|---|
| `classes` | **oui** | `{"debut": x0, "pas": p, "effectifs": [n1, n2, …]}`, 2 à 24 tranches | Les résultats rangés par tranches de largeur `pas` à partir de `debut` : `effectifs[0]` compte les résultats de `debut` à `debut + pas`, et ainsi de suite. Des comptes sourcés (R3), jamais une silhouette dessinée à l'œil. |
| `format` | **oui** | `"pct"`, `"euro"`, `"nombre"` | Écriture des graduations, de la médiane et du cas. |
| `total` | **oui** | entier, sourcé | Le nombre de résultats, écrit en compteur. Il doit être la somme des effectifs : sinon le build s'arrête. |
| `par_point` | non | entier (défaut 1) | Combien de résultats vaut un point. 600 points dessinés au plus : pour 1 600 résultats, `4` (400 points). Le compteur, lui, va toujours jusqu'à `total`. Au-delà de 1, une légende discrète s'écrit sous le compteur : « 1 point = 4 périodes ». |
| `unite` | avec `par_point` > 1 | le nom des résultats, au pluriel (`"périodes"`, `"années"`) | Le mot de la légende des points. Sans lui, `par_point` > 1 arrête le build. |
| `seuil` | non | nombre (défaut 0), une borne de tranche | La limite de la zone : les résultats au-dessous. |
| `sous_seuil` | non | `"perte"` (défaut), `"manque_a_gagner"`, `"neutre"` | Le sens de ce qui est sous le seuil (R10) : une perte pour le spectateur (zone teintée, points et part en `NEG`) ; un manque à gagner (zone **hachurée**, limite en pointillés, points et part en `MANQUE`) ; l'autre option qui l'emporte (points et part en vert d'eau, sans teinte). Voir ci-dessous. |
| `zone_negative` | non | `true`, `false` | Ancienne écriture de `sous_seuil` : `true` = `"perte"`, `false` = `"neutre"`. Les deux ensemble arrêtent le build. |
| `part_negative` | non | `{"valeur": v, "format": "pct"}` | La part des résultats sous le seuil, sourcée, écrite en grand dans la zone, dans sa couleur, sans signe (c'est une fréquence). |
| `couleur` | non | `"INTEREST"` (défaut), `"CONTRIB"`, `"TEAL"` | Couleur des résultats au-dessus du seuil. Jamais `NEG`. |
| `mediane` | non | `{"valeur": v}` | Trait pointillé à cette valeur, et la valeur écrite au-dessus. Sourcée : le moteur ne la calcule pas. |
| `cas` | non | `{"valeur": v}` | Le cas du spectateur : trait plein à cette valeur, et la valeur écrite au-dessus. |

**Éléments adressables dans `revelations`** :

| Élément | Type | Remarque |
|---|---|---|
| `points` | tracé (6 s au plus) | À partir de son mot, les points tombent et s'empilent, dans un ordre fixé une fois pour toutes ; le compteur défile jusqu'à `total`. La chute dure 6 s au plus, moins si une autre révélation vient avant : quel que soit le nombre de points, elle s'accélère pour tenir. Première donnée du plan (R5). |
| `zone` | surgissement (1,5 s) | La limite du seuil, la teinte (pour une perte) et `part_negative` surgissent sur le mot qui parle des résultats sous le seuil. Sans révélation : 0,3 s après la fin de la chute. |
| `mediane` | surgissement (1,5 s) | Exige `mediane`. |
| `cas` | surgissement (1,5 s) | Exige `cas`. |

**Ancres d'overlay** (R7) : `total`, sous le compteur (« périodes testées ») ;
`zone`, sous la part, dans sa couleur (« en perte », « étaler fait mieux ») ;
`mediane` et `cas`, à côté de leur valeur (« médiane », « votre cas ») ;
`axe_x`, le titre de l'axe.

**La légende des points** est le seul mot que le moteur écrit lui-même dans
cette famille (exception à R7) : « 1 point = » est fixe, le nombre vient de
`par_point` et le mot de `unite`. Elle s'écrit en petit, en gris, sous le nom
du compteur, au départ de la chute.

**Quel sens sous le seuil** (R10, même règle que `Grille`). `NEG` est réservé
à un résultat **négatif pour le spectateur**.

- `"zone_negative": true` (par défaut) — le **rendement d'une stratégie** :
  sous zéro, le spectateur perd de l'argent. « Sur un an, ce placement a fini
  en perte dans 31,1 % des périodes. » Zone teintée, points et « 31,1 % » en
  `NEG`, nom de zone « en perte ».
- `"zone_negative": false` (ou `"sous_seuil": "neutre"`) — l'**écart entre
  deux options** : sous zéro, personne ne perd, c'est l'autre option qui
  l'emporte. « Tout d'un coup contre étalé : dans 31,1 % des périodes, étaler
  a fait mieux. » Points et « 31,1 % » en vert d'eau, limite en gris, sans
  teinte, nom de zone « étaler fait mieux ».
- `"sous_seuil": "manque_a_gagner"` — le même écart, quand la voix le dit
  comme un manque pour le spectateur : « dans 31,1 % des périodes, tout placer
  d'un coup vous a fait gagner moins qu'étaler ». Zone hachurée, limite en
  pointillés, points et « 31,1 % » en `MANQUE`.

Dans le doute : si la phrase ne dit pas que le spectateur perd, ce n'est pas
une perte ; si elle dit qu'il gagne moins, c'est un manque à gagner ; sinon,
neutre.

Les graduations gardent 0,15 unité entre elles : quand le graphique est
étroit (colonne des encarts réservée, beaucoup de tranches), l'axe en porte
moins, à pas régulier de part et d'autre du seuil — « −25 %, 0 %, 25 %,
50 % » plutôt que sept valeurs qui se chevauchent. La part et le nom de la
zone s'arrêtent à 0,20 du trait du seuil (un nom trop long est réduit : garde-le
court). La valeur de la médiane ou du cas ne se pose jamais à cheval sur un
autre trait : elle glisse le long du sien, et son nom part du côté libre. Si
médiane et cas sont proches, celui de gauche s'écrit au rang du haut, son
nom vers la gauche ; celui de droite au rang du bas, son nom vers la droite.

L'axe et ses graduations sont du décor. Pendant la chute, l'écran vit ;
ensuite, moins de 4 s entre deux révélations (R6).

Validée à l'écran le 14/11/2026 sur les plans d'essai
`video/outils/essais/distribution.json` (une perte) et
`distribution_ecart.json` (deux options).

**Exemple exemplaire** — toutes les périodes d'un backtest, deux options
comparées. **C'est celui-ci qu'il faut imiter.** Le nombre de périodes est
dans la première phrase et lance la chute ; la zone, la médiane et le cas
arrivent chacun sur leur chiffre. L'écart est entre deux options : sous zéro,
c'est l'autre qui l'emporte, donc `"zone_negative": false`. Chiffres
d'exemple. Les `t_rel_s` sont des estimations
(3,94 syllabes/s) que le recalage remplacera.

```json
{
  "vo_fr": "Voici les mille six cents périodes testées, une par une. Chaque point est un écart entre les deux méthodes. Dans trente et un virgule un pour cent des cas, étaler a fait mieux. La médiane se situe à quatre virgule six points. Et si vous aviez commencé en deux mille dix, votre écart serait de douze points.",
  "type_visuel": "manim",
  "manim_brief": {
    "composant": "Distribution",
    "format": "pct",
    "classes": {"debut": -20, "pas": 5,
                "effectifs": [18, 60, 150, 270, 330, 290, 210, 130, 78, 40, 18, 6]},
    "total": 1600,
    "par_point": 4,
    "unite": "périodes",
    "zone_negative": false,
    "part_negative": {"valeur": 31.1, "format": "pct"},
    "mediane": {"valeur": 4.6},
    "cas": {"valeur": 12},
    "revelations": [
      {"element": "points", "t_rel_s": 0.76, "declencheur": "mille six cents"},
      {"element": "zone", "t_rel_s": 6.85, "declencheur": "trente et un virgule un"},
      {"element": "mediane", "t_rel_s": 12.69, "declencheur": "quatre virgule six"},
      {"element": "cas", "t_rel_s": 19.04, "declencheur": "douze points"}
    ]
  },
  "overlay_texte": [
    {"ancre": "total", "t_rel_s": 0.76, "texte_fr": "périodes testées", "declencheur": "mille six cents"},
    {"ancre": "axe_x", "t_rel_s": 4.31, "texte_fr": "Écart entre les deux méthodes", "declencheur": "un écart"},
    {"ancre": "zone", "t_rel_s": 9.39, "texte_fr": "étaler fait mieux", "declencheur": "étaler a fait mieux"},
    {"ancre": "mediane", "t_rel_s": 10.91, "texte_fr": "médiane", "declencheur": "La médiane"},
    {"ancre": "cas", "t_rel_s": 15.48, "texte_fr": "départ en 2010", "declencheur": "commencé en deux mille dix"}
  ]
}
```

Ce que ça donne : sur « mille six cents », les points se mettent à tomber et
le compteur défile, avec « 1 point = 4 périodes » dessous ; l'histogramme est
fini à 6,65 s, compteur à « 1 600 » ; la limite de zéro et « 31,1 % », en vert
d'eau, surgissent sur leur chiffre, puis la médiane « 4,6 % », puis le trait
du cas à « 12 % ». Plus longue attente : 3,06 s, entre le nom du cas et son
chiffre.

**Le même graphique pour une perte** — le rendement sur un an d'une
stratégie. Seuls changent le sens de la zone et son nom :

```json
"manim_brief": {
  "composant": "Distribution", "format": "pct",
  "classes": {"debut": -20, "pas": 5, "effectifs": [18, 60, 150, 270, 330, 290, 210, 130, 78, 40, 18, 6]},
  "total": 1600, "par_point": 4, "unite": "périodes",
  "part_negative": {"valeur": 31.1, "format": "pct"},
  "revelations": [ … ]
},
"overlay_texte": [ {"ancre": "zone", "texte_fr": "en perte", … } ]
```

`zone_negative` est absent : il vaut `true`. La zone est teintée, ses points
et « 31,1 % » sont en `NEG`.

#### `Scene` — une idée mise en image

Une idée **sans chiffre** : une habitude, un effet du temps, un choix, une
perte que la voix ne chiffre pas. **C'est la famille par défaut d'un passage
narratif**, à la place d'un texte à l'écran ou d'une bulle fléchée. Dès que
la voix énonce un nombre, c'est une famille chiffrée qu'il faut prendre
(`Erosion`, `Grille`, `Comparaison`…), pas `Scene`.

Une scène de 1 à 3 objets posés sur un sol invisible. Chaque objet entre sur
son mot, puis **change d'état** au fil des phrases : il reste en place d'une
phrase à l'autre, se remplit, fond, s'allume. Une scène peut ainsi tenir
plusieurs phrases. Aucun mot dans la scène (R7) : une seule étiquette, en
overlay.

**Pas de `donnees`** : tout est dans `objets`, `actions` et `camera`.

**Paramètres** :

| Paramètre | Obligatoire | Valeurs admises | Effet |
|---|---|---|---|
| `objets` | **oui** | `[{"forme": f, "position": [x, y], "taille": h, "couleur": c, "remplissage": c, "niveau": n, "nombre": k, "pose": p}]`, 1 à 3 | `forme` : un pictogramme du catalogue (`piggy-bank`, `hourglass`, `calendar`, `coins`, `wallet`, `house`…), ou une forme dessinée : `piece`, `pieces` (une pile de `nombre` pièces, 4 par défaut), `personnage` (`pose` : `"neutre"`, `"montre"`, `"pense"`). `position` : le milieu de la **base** de l'objet (x de −5,5 à 5,5 ; sol par défaut à −1,55) ; sans elle, les objets se répartissent sur le sol. `taille` : la hauteur (2,2 par défaut). `couleur` : le trait (blanc par défaut) ; `remplissage` : ce qui remplit une tirelire (`CONTRIB` par défaut : ce que vous versez) ou le sable d'un sablier (vert d'eau). `niveau` : remplissage de départ, de 0 à 1. |
| `actions` | **oui** | `[{"action": a, "objet": k, …}]` | Une action par mot déclencheur, dans l'ordre de la voix (tableau ci-dessous). `nature` : `"neutre"` (défaut), `"gain"` (ambre) ou `"perte"` (`NEG`). |
| `plafond` | non | `{"y": h, "present": true, "couleur": c}` | Une ligne horizontale en tirets d'un bord à l'autre, à la hauteur `y` (de −1,2 à 2,4). `present` : à l'écran dès 0 s (défaut), ou `false` : tracée de gauche à droite sur la révélation `plafond`. `couleur` : blanc adouci par défaut. Voir « Une scène qui continue ». |
| `suite` | non | `true` | Ce plan continue la scène du plan précédent : voir « Une scène qui continue ». |
| `nom` (par objet) | non | `"CTO"`, `"PEA"` : trois mots au plus | **Le nom de l'objet, posé sous lui** (16/12/2026). Il arrive avec l'objet, ou sur sa propre révélation `nom_k`, jamais avant l'objet. C'est un nom d'élément : **hors du budget de trois mots**, comme le nom d'une barre. Il ne recouvre ni un objet ni un autre libellé (`make check`). Un objet nommé n'a pas d'encart `objet_k` (le build s'arrête). Plan d'essai `video/outils/essais/scene_noms.json`. |
| `camera` | non | `{"zoom": z, "vers": k ou [x, y], "duree": s}` | Un zoom léger, de 1 à **1,12** au plus, vers l'objet k ou un point, en `duree` secondes (3 par défaut). Il agit sur les objets et leur étiquette ; **le titre et la source restent fixes à l'écran**. |

**Les actions** :

| Action | Type | Pour | Paramètres | Effet |
|---|---|---|---|---|
| `apparaitre` | entrée (0,4 s) | tout objet | — | L'objet surgit à sa place. |
| `tomber` | entrée (0,5 s) | tout objet | — | L'objet tombe d'en haut et rebondit légèrement sur sa place. |
| `s_empiler` | entrée (0,8 s) | `pieces` | — | Les pièces arrivent une à une et forment la pile. |
| `se_remplir` | continue (1 s) | `piggy-bank`, `wallet`, `house` | `niveau` (0,85), `pieces` | Le niveau monte jusqu'à `niveau` ; avec `pieces`, autant de pièces tombent dans la fente pendant ce temps. |
| `se_vider` | continue (1 s) | `piggy-bank`, `wallet`, `house` | `niveau` (0) | Le niveau descend. |
| `grandir`, `retrecir` | ponctuelle (0,4 s) | tout objet | `facteur` (1,25 ; 0,75) | L'objet change de taille, posé sur sa base. |
| `fondre` | ponctuelle (0,9 s) | tout objet | `pieces`, `niveau` | **Toujours une perte.** Sans `pieces`, l'objet vire au `NEG`, s'affaisse et s'efface. Avec `pieces` (une tirelire) : autant de pièces sortent par la fente, retombent à côté, virent au `NEG` en touchant le sol (sans couleur de passage) et fondent en flaques qui **restent visibles** ; le niveau baisse jusqu'à `niveau`. Les pièces tombent à droite, ou **à gauche si la place manque à droite** (flaques dans l'image à 0,15 du bord, loin des autres objets, halos compris). `make check` refuse des flaques à moins de 0,15 du bord, comme un objet, et au zoom de la caméra. |
| `glisser_vers` | ponctuelle (0,4 s) | tout objet | `vers` : un objet ou [x, y] | L'objet glisse jusqu'à côté de l'autre, ou jusqu'au point. Vers un objet, il s'arrête à 0,6 de lui et **à plus de 0,15 halos compris** ; une action écrite après (l'un grandit) peut encore les rapprocher : `make check` le refuse. |
| `s_ecouler` | continue (1 s) | `hourglass` | `jusqu_a` : part du sable passée en bas, de 0 à 1 | Le sable coule, avec son filet, jusqu'à `jusqu_a`. Sur trois phrases : trois actions, 0,33, 0,7, 1. |
| `s_effeuiller` | continue (1 s) | `calendar` | `pages` (3) | Les feuilles se détachent une à une et s'envolent. |
| `s_allumer` | ponctuelle (0,4 s) | tout objet | — | Un halo doux, et le contour (le cerne, pour des pièces) dans la couleur de sa `nature` : **vert d'eau** pour `"neutre"` (défaut), **ambre seulement pour un `"gain"` déclaré**, `NEG` pour une perte. **On éclaire, on ne repeint pas** : le remplissage, le niveau et toute surface pleine gardent leur couleur ; le `personnage`, silhouette pleine, ne s'éclaire que par son halo. `make check` refuse un objet allumé dont une surface prend la couleur de l'éclairage, et un objet allumé dont le niveau n'est plus lisible (remplissage trop proche de la couleur de l'éclairage ou du fond). |
| `barrer` | ponctuelle (0,4 s) | tout objet | — | Une croix franche se trace sur l'objet, une branche puis l'autre, sur son mot : faire faillite, fermer, supprimer. L'objet reste visible dessous, et la croix reste jusqu'à la fin du plan. **Neutre par défaut** (blanc adouci) : une faillite n'est pas forcément une perte pour le spectateur ; `"nature": "perte"` la trace en `NEG`. Pas de gain : une croix ne dit pas un gain, le build s'arrête. Un objet ne se barre qu'une fois. |
| `pencher` | — | `balance` | — | **Indisponible** (voir plus bas). |

**Des gestes brefs.** Chaque action prend sa durée propre (ci-dessus), sur
une courbe franche (départ vif, arrêt net) ; elle ne s'étire jamais jusqu'au
mot suivant. Quand le sens demande un geste plus long (le sable qui
s'écoule, une tirelire qui se remplit « lentement »), écris `"duree": s`
sur l'action : de 0,2 à 1,5 s pour une action ponctuelle ou une entrée,
jusqu'à 6 s pour une action continue ; hors de ces bornes, le build
s'arrête. La durée reste bornée par la révélation suivante. Des gestes
brefs laissent l'écran immobile plus longtemps entre deux mots : R6 (4 s au
plus sans élément nouveau) se tient par le nombre d'actions, ou par une
`duree` quand le sens la justifie. Un objet entre par
`apparaitre`, `tomber` ou `s_empiler` : toute autre action avant son entrée
**arrête le build**.

**Quelle `nature`** (R10). `NEG` dit une perte : un objet tracé ou rempli en
`NEG` sans action de perte sur lui est refusé, et `fondre` est toujours une
perte. Une action de gain (un objet qui grandit, qui s'allume parce qu'il
l'emporte) se dessine en ambre — seulement si elle déclare `"nature":
"gain"` ; une action neutre reste neutre (un objet allumé sans nature
s'éclaire en vert d'eau). Le liseré gravé d'une pièce est un trait du
dessin, de la couleur du fond : il n'entre pas dans ce que juge le code de
sens. Pas de manque à gagner dans une scène : c'est
un écart entre deux options, il se montre par une `Comparaison`, des `Bars`,
une `Grille`.

**Éléments adressables dans `revelations`** :

| Élément | Type | Remarque |
|---|---|---|
| `action_k` | selon l'action | La k-ième action de `actions`, sur son mot. Première donnée du plan (R5) : `action_1`. |
| `nom_k` | libellé | Le nom de l'objet k (`nom`), sur son mot ; sans elle, il arrive avec l'objet. |
| `plafond` | décor | Le tracé du plafond, s'il n'est pas `present` (1 s). |
| `camera` | décor | Le départ du zoom. Ce n'est pas un élément nouveau (R6) et il ne borne aucune action : une action ne s'arrête pas sur elle. Il part après le titre et la source. |

**Ancres d'overlay** (R7) : `objet_k`, sous l'objet k (d'abord dessous, puis
au-dessus, à droite, à gauche, à la première place libre) ; `action_k`, là
où l'action k a lieu (pour `fondre` avec des pièces, sous les flaques), dans
la couleur de sa nature ; `plafond`, au-dessus du bout droit du plafond.

**Trois mots au plus.** Une seule étiquette, et **trois mots au plus à
l'écran, titre compris**, source et noms d'objets (`nom`) non compris ;
`make check` refuse au-delà. Le titre n'est **pas obligatoire** dans une scène : il prendrait
la place de l'étiquette. Pas d'encart `centre`, pas de légende, pas de bulle.

**Ce que vérifie `make check`** : 1 à 3 objets ; chaque objet dans l'image
et à 0,15 au moins du bord, dans **tous** les états qu'il prend (une
tirelire qui grandit compte à sa plus grande taille) ; les flaques d'un
`fondre`, à 0,15 du bord au moins ; entre deux objets, 0,15 au moins,
**halos compris** (un objet allumé compte avec son halo), jugé sur ce que
les deux occupent **au même instant** : chaque état tenu, et pendant un
geste toute la place qu'il balaie (départ et arrivée d'un glissement, d'une
croissance). Deux états qui ne sont jamais à l'écran ensemble ne se jugent
pas l'un contre l'autre (un personnage qui s'allume après le départ de la
main ne touche pas la place qu'elle a quittée) ; un objet allumé garde un
niveau lisible et la couleur de ses surfaces ; la `duree` de chaque action
dans ses bornes ;
l'étiquette ne recouvre aucune partie d'un objet, ni rien de ce qui bouge
pendant qu'elle est là ; avec la caméra, au zoom atteint, objets et
étiquette restent dans l'image et à 0,15 du titre et de la source ; le code
couleur de sens ; R6 ; trois mots.

**Indisponible : la balance.** La forme `balance` et l'action `pencher` ne
sont pas validées (11/12/2026) : le moteur les refuse jusqu'à ce qu'elles
soient refaites. Pour deux options face à face, prends une `Comparaison`.

**Personnage récurrent** (`"forme": "personnage"`) : une silhouette pleine,
tête ronde sans visage, sans marque de genre ; trois poses. Gardé pour les
pilotes de l'EP003, à rediscuter ensuite : ne l'écris pas ailleurs.

**Une scène qui continue : `present`, `etat`, `plafond`, `suite`.** Quand
la voix poursuit la même image sur un nouveau sujet (deux plans dans un
segment, ou le segment suivant), la scène continue : le plan b reprend les
mêmes objets **là où le plan a les a laissés**, et la coupe ne se voit pas.

- **`"present": true`** sur un objet : il est à l'écran dès 0 s, sans
  animation d'entrée. Une action d'entrée sur lui (`apparaitre`, `tomber`,
  `s_empiler`) **arrête le build**.
- **`"etat"`** (seulement avec `present`) : l'état où il commence.

  | Clé | Valeurs | Pour |
  |---|---|---|
  | `niveau` | de 0 à 1 | `piggy-bank`, `wallet`, `house` |
  | `allume` | `true` (neutre), `"neutre"`, `"gain"`, `"perte"` | tout objet |
  | `facteur` | de 0,3 à 2,5 (la taille, relative à `taille`) | tout objet |
  | `sable` | de 0 à 1 (part passée en bas) | `hourglass` |
  | `barre` | `true` (neutre), `"neutre"`, `"perte"` | tout objet (barré à la fin du plan précédent) |

  Une autre clé arrête le build. Allumé en gain ou en perte, l'objet entre
  dans le code de sens dès 0 s.
- **`plafond`** (paramètre du brief, ci-dessus) : une limite à atteindre
  ou à ne pas dépasser. Rien ne s'écrit dessus ; son libellé se pose sur
  l'ancre `plafond` et compte dans les trois mots.
- **`"suite": true`** sur le plan qui continue (le second de `plans`, ou le
  premier plan du segment qui suit) : `make check` vérifie que ce plan
  **commence exactement où le précédent s'arrête**. Chaque objet visible à
  la fin du précédent est `present`, sous le **même numéro**, de même
  forme, à la même place et à la même taille (à 0,02 près, halo exclu),
  avec le même niveau, le même éclairage et sa couleur, le même sable, la
  même croix (`barrer`) et sa couleur ; le
  plafond est à la même hauteur ; le plan précédent n'a pas de `camera`
  (la coupe sauterait). Tout écart est un refus. `suite` ne vaut que d'une
  `Scene` vers une `Scene`. Les deux plans sont jugés tels qu'ils seront
  rendus, révélations appliquées : un plafond tracé sur son mot dans le
  plan précédent (`"present": false`) se continue par un plafond
  `"present": true` à la même hauteur.
- À la coupe, les textes du plan `suite` posés avant la fin du fondu
  enchaîné (titre, source, libellé du plafond) **sont déjà là**, sans fondu
  d'entrée : récris-les à l'identique, au `t_rel_s` du déclencheur.

Exemple (`video/outils/essais/scene_suite.json`) : un segment en deux plans,
la tirelire se remplit sous un plafond, puis, sur « Elle grossit », grandit
et monte vers lui.

```json
"manim_brief": {
  "plans": [
    {
      "composant": "Scene",
      "objets": [{"forme": "piggy-bank", "position": [0.0, -1.55], "taille": 2.0,
                  "remplissage": "CONTRIB", "niveau": 0.15}],
      "plafond": {"y": 1.9},
      "actions": [
        {"action": "apparaitre", "objet": 1},
        {"action": "se_remplir", "objet": 1, "niveau": 0.6},
        {"action": "s_allumer", "objet": 1, "nature": "neutre"}
      ],
      "revelations": [
        {"element": "action_1", "t_rel_s": 0.4},
        {"element": "action_2", "t_rel_s": 1.4},
        {"element": "action_3", "t_rel_s": 3.6}
      ],
      "overlay_texte": [
        {"ancre": "plafond", "t_rel_s": 0.6, "texte_fr": "Plafond"}
      ]
    },
    {
      "composant": "Scene",
      "declencheur": "Elle grossit",
      "t_rel_s": 5.0,
      "suite": true,
      "objets": [{"forme": "piggy-bank", "position": [0.0, -1.55], "taille": 2.0,
                  "remplissage": "CONTRIB", "present": true,
                  "etat": {"niveau": 0.6, "allume": "neutre"}}],
      "plafond": {"y": 1.9},
      "actions": [
        {"action": "grandir", "objet": 1, "facteur": 1.35, "nature": "neutre"},
        {"action": "se_remplir", "objet": 1, "niveau": 0.95}
      ],
      "revelations": [
        {"element": "action_1", "t_rel_s": 5.6},
        {"element": "action_2", "t_rel_s": 7.0}
      ],
      "overlay_texte": [
        {"ancre": "plafond", "t_rel_s": 5.0, "texte_fr": "Plafond"}
      ]
    }
  ]
}
```

Le plan b reprend la tirelire au niveau 0,6 et allumée, comme le plan a la
laisse (son `se_remplir` monte à 0,6, son `s_allumer` est neutre) ; même
`position`, même `taille`, même plafond. Une action dont le mot tombe
pendant le fondu enchaîné est posée à sa fin (0,4 s).
Validé à l'écran le 12/12/2026 sur cet essai.

Validée à l'écran le 11/12/2026 sur ses plans d'essai
`video/outils/essais/scene_tirelire.json`, `scene_sablier.json`,
`scene_vocabulaire.json` et `scene_personnage.json` ; la caméra a été
corrigée ensuite (titre et source fixes) et n'est pas encore revue à
l'écran.

**Exemple exemplaire** — des frais qui rongent une épargne, sans chiffre.
**C'est celui-ci qu'il faut imiter.** Un seul objet qui évolue sur trois
phrases : il entre sur la première, se remplit pendant que la voix parle du
temps, et perd ses pièces sur le mot « frais », qui est aussi le seul mot à
l'écran. La caméra se rapproche pendant la phrase sans action. Les `t_rel_s`
sont des estimations que le recalage remplacera.

```json
{
  "vo_fr": "Chaque mois, vous glissez quelques pièces dans votre tirelire. Elle se remplit, lentement. Mais chaque année, les frais en font fondre une partie.",
  "type_visuel": "manim",
  "manim_brief": {
    "composant": "Scene",
    "objets": [{"forme": "piggy-bank", "position": [-1.4, -1.55], "taille": 2.6}],
    "actions": [
      {"action": "apparaitre", "objet": 1},
      {"action": "se_remplir", "objet": 1, "niveau": 0.8, "pieces": 4},
      {"action": "fondre", "objet": 1, "pieces": 3, "niveau": 0.55}
    ],
    "camera": {"zoom": 1.06, "vers": 1, "duree": 3.0},
    "revelations": [
      {"element": "action_1", "t_rel_s": 0.4, "declencheur": "Chaque mois"},
      {"element": "action_2", "t_rel_s": 1.6, "declencheur": "glissez"},
      {"element": "camera", "t_rel_s": 5.0, "declencheur": "lentement"},
      {"element": "action_3", "t_rel_s": 8.2, "declencheur": "frais"}
    ]
  },
  "overlay_texte": [
    {"ancre": "action_3", "t_rel_s": 8.4, "texte_fr": "Frais", "declencheur": "frais"}
  ]
}
```

Ce que ça donne : la tirelire surgit sur « Chaque mois » ; dès « glissez »,
quatre pièces tombent dans la fente une à une pendant que le niveau monte,
jusqu'à 7,6 s ; sur « lentement », la caméra se rapproche ; sur « frais »,
trois pièces sautent de la fente, retombent à côté, virent au `NEG` et
fondent en flaques, le niveau baisse, et « Frais » s'écrit sous les flaques.
Plus longue attente : 1,4 s, à la fin.

#### `Image` — une photo fixe en Ken Burns

Une **image d'archive ou d'illustration**, quand la voix parle d'un lieu,
d'une époque, d'une scène réelle, sans chiffre à montrer. Dès que la voix
énonce un nombre, c'est une famille chiffrée qu'il faut prendre. Pour une
idée sans chiffre qu'on peut dessiner, c'est `Scene`.

L'image couvre tout l'écran et se déplace **lentement**, d'un cadrage de
départ à un cadrage d'arrivée (zoom et centre), du début à la fin du plan.
Pour désigner une zone, le reste de l'image **s'assombrit doucement**, sans
bulle ni flèche. Le crédit s'écrit en petit en pied d'image.

**L'image et sa licence.** Pour un segment d'épisode, le fichier est dans
`episodes/EPxxx/images/` **de son épisode, et seulement là**, avec sa ligne
dans le `credits.md` **de ce dossier**. `video/outils/essais/images/` est
réservé aux plans d'essai du moteur. Il n'y a pas de dossier `images/` à la
racine :

| Fichier | Titre | Auteur | Source | Licence | (liens…) |
|---|---|---|---|---|---|
| `nom.jpg` | titre d'origine | auteur, ou « anonyme » | institution ou site | domaine public | lien de la notice |

Licences admises : **domaine public**, **CC0**, **fourni par
l'utilisateur**. Une image absente du `credits.md`, sans auteur, source ou
licence, ou sous une autre licence (CC BY, CC BY-SA…) **arrête le build**.
Les colonnes de liens sont libres (Library of Congress, Wikimedia Commons…).

**Pas de `donnees`** : tout est dans les paramètres.

**Paramètres** :

| Paramètre | Obligatoire | Valeurs admises | Effet |
|---|---|---|---|
| `image` | **oui** | nom d'un fichier | L'image, cherchée dans `episodes/EPxxx/images/` de l'épisode, et seulement là. |
| `ken_burns` | **oui** | `{"depart": {"zoom": z, "centre": [u, v]}, "arrivee": {…}}` | Les deux cadrages. `centre` : le point de l'image mis au centre de l'écran, en part de la largeur et de la hauteur du fichier, depuis le coin haut gauche (`[0.5, 0.5]` : le milieu). `zoom` : de **1** (la partie utile couvre juste l'écran) à **1,35**. Le mouvement suit une courbe douce de l'entrée de l'image à la fin du plan. |
| `cadre_utile` | non | `[u0, v0, u1, v1]` | La part du fichier qui est la photo, sans les marges d'un tirage ou d'un scan (tout le fichier par défaut). Le cadrage n'en sort jamais. |
| `zones` | non | `[{"rect": [u0, v0, u1, v1]}]` | Les zones à désigner, dans l'ordre, mesurées sur le fichier entier. Sur `zone_k`, le reste de l'image s'assombrit (58 %, bord doux) en 0,9 s ; la zone suivante prend la place de la précédente en glissant. |

**Le mouvement est lent.** Le zoom change de 0,04 par seconde au plus, le
centre se déplace de 0,45 unité d'écran par seconde au plus, et le
cadrage ne montre jamais un bord vide (hors de `cadre_utile`) : `make check`
refuse sinon. Départ et arrivée identiques : refusé, l'image doit bouger.

**R6 pour une image** (décision du 11/12/2026). Le mouvement lent fait
vivre l'écran, mais **pas plus de 8 s sans zone nouvelle** : de l'entrée de
l'image à la première zone, entre deux zones, et de la dernière zone à la
fin de la voix. Au-delà, `make check` refuse : désigne une zone de plus, ou
coupe le plan.

**Éléments adressables dans `revelations`** :

| Élément | Type | Remarque |
|---|---|---|
| `image` | entrée (0,8 s) | L'image arrive en fondu depuis le fond de la charte. 0 par défaut. |
| `zone_k` | assombrissement (0,9 s) | La k-ième zone de `zones`, sur le mot qui la nomme. Elle reste désignée jusqu'à la suivante. Une zone qui sort de l'écran à son heure, ou qui en couvre plus de 60 %, est refusée. |

**Le texte.** Trois ancres, aucune autre (pas de bulle, pas d'étiquette sur
une zone) :

- `lieu` : une **légende facultative de lieu et de date** (« New York,
  1920 »), en petit, en pied à gauche, sur la ligne du crédit ;
- `titre_haut` : un titre, **facultatif** (décision du 11/12/2026, comme
  pour `Scene`) ;
- `bas` : la source, écrite en `INK_SOFT` sur une image (`MUTED` n'y
  atteint pas le contraste demandé).

**Trois mots au plus à l'écran, légende et titre compris**, source et
crédit non compris ; `make check` refuse au-delà. « New York, 1920 » en
compte trois.

**Le crédit est obligatoire et automatique** : « Auteur, Source, licence »,
lu dans le `credits.md`, en petit en pied à droite (« Anonyme, Library of
Congress, domaine public »). Ne l'écris pas dans `overlay_texte`.

**Le crédit et la légende entrent avec l'image**, jamais avec le fondu du
plan : le crédit arrive en fondu en même temps que l'image (révélation
`image`, 0,8 s), la légende `lieu` jamais avant elle (écrite plus tôt, elle
attend l'image). `make check` refuse un crédit ou une légende affiché sans
son image.

**Les bandeaux.** En pied, un bandeau du fond de la charte à 80 %, sur
toute la largeur, bords francs, monte 0,20 unité au-dessus de la ligne
légende / crédit, avec la source dessous. Quand il y a un titre, un
bandeau identique descend en tête jusqu'à 0,20 unité sous le titre. Sans
titre, pas de bandeau en tête : l'image respire.

**Contrôle de contraste, au rendu** (décision du 11/12/2026). Une fois le
plan rendu, chaque texte (titre, légende, source, crédit) est comparé,
**image par image**, de l'instant où il est posé à la fin du plan, aux
pixels réels qui l'entourent (de 0,04 à 0,16 unité de sa boîte), sur les
5 % de pixels les moins contrastés. **Sous 4,5:1, le rendu est refusé.**
Le rapport donne le contraste le plus bas de chaque texte et son instant.

Essai le 11/12/2026 sur le plan d'essai `video/outils/essais/image_bourse.json` ;
figé, **pas encore vu à l'écran**.

**Exemple exemplaire** — la Bourse de New York en 1920. **C'est celui-ci
qu'il faut imiter.** L'image entre sur la première phrase ; la caméra
glisse lentement vers le sol ; la zone est désignée sur le mot qui la
nomme, à mi-plan, ce qui laisse 6 s de chaque côté (8 s au plus). La
légende dit le lieu et la date en trois mots. Le scan a des marges :
`cadre_utile` les écarte. Les `t_rel_s` sont des estimations que le
recalage remplacera.

```json
{
  "vo_fr": "En mille neuf cent vingt, à la Bourse de New York, les ordres s'écrivent encore sur papier. À la fin de chaque séance, des milliers de fiches jonchent le sol de la salle.",
  "type_visuel": "manim",
  "manim_brief": {
    "composant": "Image",
    "image": "nyse_salle_1920.jpg",
    "cadre_utile": [0.06, 0.07, 0.94, 0.92],
    "ken_burns": {
      "depart": {"zoom": 1.0, "centre": [0.5, 0.55]},
      "arrivee": {"zoom": 1.18, "centre": [0.45, 0.65]}
    },
    "zones": [{"rect": [0.3, 0.66, 0.54, 0.82]}],
    "revelations": [
      {"element": "image", "t_rel_s": 0.0, "declencheur": "En mille neuf cent vingt"},
      {"element": "zone_1", "t_rel_s": 6.0, "declencheur": "des milliers de fiches"}
    ]
  },
  "overlay_texte": [
    {"ancre": "lieu", "t_rel_s": 0.6, "texte_fr": "New York, 1920", "declencheur": "En mille neuf cent vingt"},
    {"ancre": "bas", "t_rel_s": 0.8, "texte_fr": "Photo : Library of Congress", "declencheur": "à la Bourse"}
  ]
}
```

Ce que ça donne : l'image arrive en fondu, puis zoome de 1 à 1,18 en
glissant vers le sol pendant les 12 s ; sur « des milliers de fiches », le
reste de l'image s'assombrit autour du sol jonché de papiers. Contraste le
plus bas mesuré sur le plan d'essai : légende 10,75:1, source 7,14:1,
crédit 5,54:1 ; sur une variante avec le titre « La Bourse », 10,26:1.

#### `Compteur` — un montant qui défile

**Un seul montant**, en très grand au centre, qui défile en montant ou en
descendant, avec l'année (ou la durée) qui défile au-dessous. Pour faire
sentir ce qu'un montant devient avec le temps : des frais qui rongent une
épargne, un capital qui grandit. Quand il faut comparer deux montants, c'est
`Comparaison` ou `Bars` ; pour montrer ce qui part, tranche par tranche,
c'est `Erosion`.

Le montant est en Inter Display, **chiffres de largeur égale** ; montant,
durée et étiquette sont **centrés sur un même axe**, celui de la valeur la
plus longue du brief : ils restent alignés quand le montant perd un chiffre.
Il prend **la couleur du sens de l'étape** au départ de son défilement :
`NEG` quand il descend (une perte), ambre quand il monte (un gain), blanc
pour une étape neutre.

**Paramètres** :

| Paramètre | Obligatoire | Valeurs admises | Effet |
|---|---|---|---|
| `depart` | **oui** | `{"valeur": v, "temps": t}` | Le montant de départ et sa date (année, ou durée 0), sourcés (R3). |
| `etapes` | **oui** | `[{"valeur": v, "temps": t, "nature": n}]`, 1 à 4 | Chaque montant atteint, et quand ; le temps avance toujours. `nature` : `"perte"` (défaut si le montant descend), `"gain"` (défaut s'il monte), `"neutre"`. Une perte qui monte, un gain qui descend : refusés. Pas de manque à gagner (c'est un écart : `Comparaison`). |
| `format` | non | `"euro"` (défaut), `"dollar"`, `"nombre"`, `"pct"` | L'écriture du montant ; décimales : celles des valeurs du brief, ou `decimales`. |
| `temps` | non | `{"mode": "annee"}` (défaut, « 2046 ») ou `{"mode": "duree"}` (« 20 ans ») | Ce qui s'écrit sous le montant. La durée porte son unité, écrite par le moteur. |
| `modele` | non | `{"formule": "composee" ou "simple", "taux": r}` | Le calcul qui donne chaque montant intermédiaire : v₀ (1 + r)ⁿ ou v₀ (1 + r n), n compté depuis `depart`, r par unité de temps (−0,014 : 1,4 % de frais par an). **Il doit être recalculable dans `recherche.md`** et retrouver chaque valeur sourcée à l'écriture près : `make check` refuse sinon. |
| `defilement` | non | `"par_annee"` (défaut avec un `modele`) ou `"continu"` (défaut sans) | Voir ci-dessous. |
| `interpolation` | non | `"exponentielle"` (défaut) ou `"lineaire"` | Le roulement du défilement continu, entre deux valeurs sourcées. |

**Deux défilements** (règle du 12/12/2026) :

- **par année, avec un modèle déclaré** : le temps avance d'une unité à la
  fois et le montant affiché est **celui du modèle à cette date** (« 3 ans »,
  9 586 € ; « 10 ans », 8 685 €). Chaque couple date-montant est exact et
  recalculable. `make check` **refuse le défilement par année sans modèle**.
- **continu, pour des données observées** (sans modèle) : le montant roule
  d'une valeur sourcée à la suivante **sans date intermédiaire** ; la date
  s'efface au départ du roulement, avant que le montant bouge, et revient à
  l'arrivée avec la date de la valeur sourcée. Seules les valeurs sourcées
  s'affichent avec leur date.

**Éléments adressables dans `revelations`** :

| Élément | Type | Remarque |
|---|---|---|
| `depart` | surgissement (0,6 s) | Le montant et sa date entrent, à l'état de départ. Première donnée (R5). |
| `etape_k` | tracé | Le montant défile et **atteint sa valeur sur son mot** ; il part au plus tôt à la fin de l'étape précédente, 6 s avant son mot au plus. |

**Le texte.** Trois ancres, aucune autre (pas d'encart) :
`etiquette` (sous la date, **trois mots au plus**), `titre_haut`
(**facultatif** : il prend des mots à l'étiquette, R11), `bas` (la source).
`make check` refuse une autre ancre, une seconde étiquette, un montant ou une
date qui sortirait de l'image (à 0,15 du bord, pour la valeur la plus
longue).

**Ce que vérifie `make check`** : R6 (chaque défilement compte ; entre deux,
rien ne bouge), le code de sens (le montant de chaque étape dans la couleur
de sa nature), R11, les ancres, le modèle.

Validée à l'écran le 12/12/2026 sur le plan d'essai
`video/outils/essais/compteur_frais.json`, puis corrigée (modèle déclaré,
date effacée pendant un défilement continu, alignement centré) ; figé
**pas encore vu à l'écran** après correction.

**Exemple exemplaire** — des frais qui rongent une épargne. **C'est celui-ci
qu'il faut imiter.** Le taux est un modèle (1,4 % par an, composé) : le
compteur défile année par année ; 10 000 × 0,986²⁰ = 7 543. Les `t_rel_s`
sont des estimations que le recalage remplacera.

```json
{
  "vo_fr": "Dix mille euros qui deviennent sept mille cinq cent quarante-trois euros en vingt ans de frais.",
  "type_visuel": "manim",
  "manim_brief": {
    "composant": "Compteur",
    "format": "euro",
    "depart": {"valeur": 10000, "temps": 0},
    "etapes": [{"valeur": 7543, "temps": 20, "nature": "perte"}],
    "temps": {"mode": "duree"},
    "modele": {"formule": "composee", "taux": -0.014},
    "revelations": [
      {"element": "depart", "t_rel_s": 0.4, "declencheur": "Dix mille euros"},
      {"element": "etape_1", "t_rel_s": 3.6, "declencheur": "sept mille cinq cent quarante-trois"}
    ]
  },
  "overlay_texte": [
    {"ancre": "etiquette", "t_rel_s": 1.2, "texte_fr": "1,4 % de frais"},
    {"ancre": "bas", "t_rel_s": 0.6, "texte_fr": "Calcul : 10 000 € à 1,4 % de frais par an, hors gains de la Bourse"}
  ]
}
```

Ce que ça donne : « 10 000 € » et « 0 an » entrent sur « Dix mille euros » ;
le montant vire au `NEG` et défile année par année, « 1 an », « 2 ans »…,
jusqu'à « 7 543 € » et « 20 ans » sur son mot ; l'étiquette reste dessous.
Sans `modele` (des cours observés, par exemple), la date s'effacerait pendant
le roulement et reviendrait à l'arrivée.

**Mode « quantité »** (`"mode": "quantite"`, 12/12/2026) — un nombre
**sans date** : un effectif, un plafond, un nombre d'entreprises. Le nombre
surgit à `depart` (0 par défaut) et fait **un seul défilement rapide**
(1 s ; de 0,5 à 1,5 s avec `duree_defilement`) qui **atteint la valeur
sourcée sur son mot**. Pendant le défilement, il est **gris** et fond
d'entrée : les valeurs intermédiaires passent trop vite pour être lues, et
aucune n'est présentée comme un fait ni ne porte de date. Seule la valeur
sourcée prend la couleur pleine (0,2 s), celle de sa `nature` (`"neutre"`
par défaut, blanc ; `"gain"`, `"perte"`).

| Paramètre | Obligatoire | Valeurs admises | Effet |
|---|---|---|---|
| `mode` | **oui** | `"quantite"` | (Sans `mode` : l'évolution ci-dessus.) |
| `valeur` | **oui** | un nombre | La valeur sourcée (R3), atteinte sur son mot. |
| `format` | non | `"nombre"` (défaut), `"euro"`, `"dollar"`, `"pct"` | L'écriture. |
| `depart` | non | un nombre (0) | D'où part le défilement. |
| `nature` | non | `"neutre"` (défaut), `"gain"`, `"perte"` | La couleur de la valeur atteinte. |
| `duree_defilement` | non | de 0,5 à 1,5 s (1) | Rapide : au-delà, refusé. |

`etapes`, `temps`, `modele`, `defilement`, `interpolation` **arrêtent le
build** en mode quantité : une quantité n'a ni date ni valeur intermédiaire.
Révélation : **`valeur`** (le défilement part 1 s avant). Ancres :
`etiquette` (sous le nombre, trois mots au plus), `titre_haut`
(facultatif), `bas`.

```json
{
  "vo_fr": "On y trouve mille deux cent quarante-neuf grandes entreprises de vingt-trois pays riches.",
  "type_visuel": "manim",
  "manim_brief": {
    "composant": "Compteur",
    "mode": "quantite",
    "format": "nombre",
    "valeur": 1249,
    "revelations": [
      {"element": "valeur", "t_rel_s": 1.82, "declencheur": "mille deux cent quarante-neuf"}
    ]
  },
  "overlay_texte": [
    {"ancre": "etiquette", "t_rel_s": 2.27, "texte_fr": "grandes entreprises"},
    {"ancre": "bas", "t_rel_s": 0.4, "texte_fr": "Source : MSCI, fiche du MSCI World, 30/09/2026"}
  ]
}
```

Essais : `compteur_entreprises.json` (EP003 S05, 1 249 entreprises) et
`compteur_plafond.json` (EP003 S13, plafond de 150 000 €), figés **pas
encore vus à l'écran**.

#### `Frise` — des dates sur une ligne du temps

**Une ligne du temps** qui se trace de gauche à droite, et **2 à 5
événements** qui y apparaissent chacun sur son mot : un point, sa date
dessous, un libellé dessus. Pour situer des moments les uns par rapport aux
autres (une crise, une loi, un rebond). Quand ce qui compte est une valeur
dans le temps, c'est `LineChart` ou `Compteur`.

Les dates sont placées **à leur distance réelle** sur la ligne, qui avance
avec la voix : elle **atteint chaque date sur son mot** et finit son tracé
0,8 s après la dernière. Le libellé prend **la couleur de sa nature**
(`NEG` pour une perte, ambre pour un gain, blanc si neutre) et le point
vire à la même couleur. **Un seul libellé à la fois** : quand un événement
ou un libellé suivant arrive, le précédent s'est effacé (fondu de 0,4 s qui
finit à cette arrivée) et ne laisse que son point coloré.

**Paramètres** :

| Paramètre | Obligatoire | Valeurs admises | Effet |
|---|---|---|---|
| `evenements` | **oui** | `[{"temps": 2008, "etiquette": "La chute", "nature": n}]`, 2 à 5 | Dans l'ordre du temps (sourcés, R3). `etiquette` : **trois mots au plus**, facultative (une date seule). `nature` : `"perte"`, `"gain"`, `"neutre"` (défaut). Pas de manque à gagner (c'est un écart : `Comparaison`). |
| `ecart` | non | `{"entre": [i, j], "etiquette": "34 ans", "nature": n}` | Une **accolade** sous les dates, de l'événement i à l'événement j (i avant j), révélée par `gap`. `etiquette` : facultative, **trois mots au plus, comptée dans le budget**, et soumise à la règle d'un seul libellé à la fois (elle efface le libellé précédent ; le libellé suivant l'efface). `nature` : `"neutre"` (défaut, trait clair, étiquette blanche), `"perte"` ou `"gain"` (accolade et étiquette dans sa couleur, jugées par le code de sens). |
| `accents` | non | `[{"element": "evt_k"}]`, `"axe"`, `"gap"` | L'accent commun (section 1) : l'élément garde sa présence, le reste s'estompe, un cadre dans la couleur de sa nature l'entoure. Un libellé déjà effacé ne revient pas : l'accent sur `evt_k` encadre alors le point et la date. |
| `unite` | non | `"ans"`, `"mois"`, `"semaines"`, `"jours"` | Les temps sont **des durées**, pas des années : `"unite": "ans"` écrit « 0 an », « 1,5 an », « 5 ans » au lieu de « 0 », « 5 » (singulier sous 2). Sans unité, des années (« 2008 »). |
| `bornes` | non | `[debut, fin]` | Les dates aux deux bouts de la ligne. Sans elles, le premier et le dernier événement sont à 2,2 du bord. |

**Éléments adressables dans `revelations`** :

| Élément | Type | Remarque |
|---|---|---|
| `axe` | tracé | La ligne part du bord gauche ; elle atteint chaque date sur son mot. Première donnée (R5). |
| `evt_k` | surgissement (0,5 s) | Le point et la date. |
| `libelle_k` | surgissement (0,5 s) | Facultatif : le libellé et la couleur arrivent sur leur propre mot ; sans lui, 0,5 s après `evt_k`. |
| `gap` | surgissement (0,5 s) | Avec `ecart` : l'accolade et son étiquette, sur leur mot ; sans lui, 0,8 s après le dernier des deux événements. |
| `accent_k` | accent (0,4 s) | Avec `accents` : sur le mot de la conclusion. Ce qui tient une fin de plan. |

**Le texte.** Deux ancres, aucune autre (pas d'encart) : `titre_haut`
(**facultatif**) et `bas` (la source). **Les libellés comptent dans les
trois mots** (R11) : un titre de trois mots ne laisse aucune place à un
libellé, et le plus souvent la frise n'a pas de titre. `make check` refuse
une autre ancre, un libellé de plus de trois mots, une date ou un libellé
hors de l'image, deux dates ou deux libellés voisins à moins de 0,15 (des
dates trop proches à l'échelle de la ligne).

**La fin de plan** (15/12/2026). Après le dernier libellé, une frise n'a
plus rien à révéler : la phrase de conclusion se tient par un `ecart` (la
durée entre deux événements, « 34 ans ») ou par un accent sur l'événement
qu'elle désigne (« un bébé né au sommet » : `evt_1`). Un accent ne
s'invente pas : il souligne ce que la voix souligne.

**Ce que vérifie `make check`** : R6 (chaque morceau de ligne, chaque
événement, l'écart et chaque accent comptent), le code de sens (point et
libellé de chaque événement non neutre, écart non neutre, cadre d'accent),
R11 (libellés et étiquette d'écart compris), les ancres, la place.

Validée à l'écran le 12/12/2026 sur le plan d'essai
`video/outils/essais/frise_crise.json`, puis réglée (titre facultatif,
libellés dans le budget, un seul libellé à la fois) ; figée **pas encore vue
à l'écran** après réglage. Durées (`unite`, 15/12/2026) : plan d'essai
`video/outils/essais/frise_duree.json` (« 0 an », « 5 ans »). Au bout
gauche, un libellé se centre sur son point à 2,2 du bord : au-delà d'une
dizaine de signes, il sort de l'image (`make check` le refuse). Écart et
accent (15/12/2026) : plan d'essai `video/outils/essais/frise_ecart.json`
(1989, 2024, « 34 ans », accent sur 1989).

**Exemple exemplaire** — une crise et son rebond. **C'est celui-ci qu'il
faut imiter.** Les dates d'abord, sur leurs mots, puis chaque libellé sur
le sien. Les `t_rel_s` sont des estimations que le recalage remplacera.

```json
{
  "vo_fr": "Deux mille sept, deux mille huit, deux mille neuf : la chute, puis le rebond.",
  "type_visuel": "manim",
  "manim_brief": {
    "composant": "Frise",
    "evenements": [
      {"temps": 2007, "nature": "neutre"},
      {"temps": 2008, "etiquette": "La chute", "nature": "perte"},
      {"temps": 2009, "etiquette": "Le rebond", "nature": "gain"}
    ],
    "revelations": [
      {"element": "axe", "t_rel_s": 0.2},
      {"element": "evt_1", "t_rel_s": 0.5, "declencheur": "Deux mille sept"},
      {"element": "evt_2", "t_rel_s": 1.5, "declencheur": "deux mille huit"},
      {"element": "evt_3", "t_rel_s": 2.5, "declencheur": "deux mille neuf"},
      {"element": "libelle_2", "t_rel_s": 3.7, "declencheur": "la chute"},
      {"element": "libelle_3", "t_rel_s": 4.6, "declencheur": "le rebond"}
    ]
  },
  "overlay_texte": [
    {"ancre": "bas", "t_rel_s": 0.6, "texte_fr": "Source : MSCI World, cours annuels 2007-2009"}
  ]
}
```

Ce que ça donne : la ligne avance et pose 2007, 2008, 2009 sur leurs mots ;
« La chute » s'écrit en `NEG` au-dessus de 2008, dont le point rougit ;
elle s'efface pour laisser venir « Le rebond », en ambre, au-dessus de 2009.
Le point de 2008 reste rouge.

### Pas encore disponible — ne pas utiliser

Tant qu'une famille ne figure pas dans la section *Disponibles*, un segment
qui la demande sera refusé.

- **Aires** (`Areas`, mode `aires`) — aires superposées depuis zéro
  (versements et capital, par exemple). En attente : le moteur le refuse.
- **Balance** (`Scene`, forme `balance`, action `pencher`) — une balance
  entre deux options, qui penche. Non validée le 11/12/2026, à refaire : le
  moteur la refuse.
### Héritage EP001 — ne pas utiliser

`BarRace`, `StackedBars`, `BarChart`, `StackedAreaChart`, `FunnelScatter`,
`BarStrip`, `Timeline`, et `LineChart` écrit avec des objets
(`{"cagr": …}`, `{"final": …}`) au lieu de tableaux de nombres. Ils
servent à reconstruire l'EP001 : ils écrivent des mots dans la scène et
dessinent un modèle d'épargne fixe (200 €/mois, 5 %/an). Ne les écris pas
dans un nouvel épisode. Attention à la confusion : la famille des barres
s'appelle `Bars`, pas `BarChart`.

---

## 5. Les plans de chaîne : `mention` et `ecran_fin`

Deux valeurs de `type_visuel` qui ne sont pas des familles : le moteur les
compose seul, à l'identique d'un épisode à l'autre. Seule la durée du segment
change, et la voix les cale. Un segment de ce type **ne porte ni
`manim_brief` ni `overlay_texte`** : `make check` et le build refusent
l'épisode sinon.

| `type_visuel` | Ce que le moteur pose |
|---|---|
| `mention` | La mention légale, centrée, en blanc cassé : « Contenu informatif et pédagogique. » puis « Ni conseil en investissement, ni recommandation personnalisée. ». La première ligne apparaît sur le premier mot de la voix, la seconde sur le mot « ni ». Rien d'autre : c'est une respiration. Le texte dérive très lentement (2 % d'échelle, linéaire) pendant tout le plan, de la première à la dernière image, y compris entre la première ligne et le mot « ni ». **Exclue de R6** (section 1) : ni `make check` ni la mesure en pixels ne la comptent. |
| `ecran_fin` | L'écran de fin de la chaîne. « Clair net enrichi » s'écrit en haut à gauche sur ces mots de la voix ; sur « abonnez-vous », un bouton d'abonnement dessiné (ni logo ni couleur de YouTube) s'enfonce, puis passe à « Abonné » avec une cloche. En fond, une courbe qui monte sous les zones, parcourue par un point, et des pictogrammes de `Flux` (pièces, pousse, hausse) qui dérivent loin des zones. |

**Durée de l'écran de fin** : celle de la voix, prolongée en silence jusqu'à
**20 s** au moins - la durée maximale des éléments de fin de YouTube. Le plan
s'anime pendant toute la prolongation : rien n'y est tenu figé.

**Zones réservées** (pixels 1920×1080, comme dans YouTube Studio), vides de tout
texte et de toute animation, sauf un contour pointillé pendant les 2 premières
secondes :

| Zone | Centre | Taille |
|---|---|---|
| Vidéo suggérée | (1340, 540) | 830 × 467 px |
| Abonnement | (480, 600) | cercle de 300 px |

À chaque build complet, `build/ecran_fin_zones.png` montre l'écran de fin dans
son état final, zones visibles et cotées : c'est le gabarit pour placer les
éléments dans YouTube Studio.

**Ce que la rédaction écrit** : le texte prononcé seulement. La mention doit
contenir le mot « ni » ; le texte du CTA, « Clair net enrichi » et
« abonnez-vous ». Sans ces mots, le moteur pose la ligne, le nom ou le bouton à
un instant par défaut.

**Musique de fin** (règle de chaîne, `video/musique_fin.py`, paramètres dans
`config/charte.json`, clé `musique_fin`) : le morceau de la charte
(`assets/musique/`) entre sous la voix du CTA, **3 s avant la fin de la voix**,
en fondu de 1,5 s, **au moins 20 dB sous la voix** de l'écran de fin, pour ne
jamais couvrir « Clair net enrichi » ni « abonnez-vous ». À la fin de la voix,
il remonte en 1 s jusqu'à **−20 LUFS** et s'y tient pendant la prolongation
silencieuse ; il sort en fondu de 2 s, nul sur la dernière image. Le silence
qui ouvre le morceau est sauté ; chaque niveau est calé sur la sonie du
passage du morceau qui tombe dans sa phase. Le morceau ne boucle jamais :
s'il est trop court, le build le signale. Le mixage se fait sur la piste
finale : l'image n'est pas rendue à nouveau.

**Mastering** (règle de chaîne, `video/mastering.py`, clé `mastering`) : un
gain global sur tout le mix amène l'épisode à **−14 LUFS** ; un limiteur
true-peak le tient sous **−1 dBTP**. Même gain pour la voix et la musique :
l'équilibre ne change pas. Les deux niveaux de la musique s'entendent dans la
vidéo livrée : celui de fin est corrigé du gain global, et l'écart sous la
voix est mesuré après le limiteur (qui rabote les crêtes de la voix) ; sous
20 dB, rien n'est produit. Sur l'EP001c : +3,10 dB de gain, limiteur sur
9,6 % des échantillons (plus de 1 dB sur 3,9 % du temps, 3,9 dB au plus).

### Les miniatures : `make miniature EP=…`

**Abandonné le 05/12/2026** : les miniatures se font dans Claude Design.
`video/miniature.py` n'est plus utilisé ni entretenu ; la section
`## Miniatures` de `metadonnees.md` n'est plus lue par le moteur. Ce qui suit
décrit l'ancien outil, pour mémoire.

Règle de chaîne (`video/miniature.py`). Le moteur dessine les miniatures YouTube
aux couleurs et dans la police de la charte, une par variante de la section
**`## Miniatures`** de `metadonnees.md` (pour « Tester et comparer » de YouTube
Studio). Sorties dans `build/miniatures/` : 1280×720, version 168×94 (mobile),
planche côte à côte.

**Ce que la rédaction écrit** (exemple réel : EP001c) :

```
### A — chiffre
- Chiffre : 27
- Texte : ans / ==plus tôt==
- Barres : Livret A = bascule 1,70 % ; 5 % = bascule 5 %

### B — contraste
- Texte : En quelle année / ==tout bascule ?==
- Courbes : versé et capital, 200 €/mois, 5 %, 40 ans

### C — bascule
- Texte : Quand tes {intérêts} / ==dépassent== / tes [versements]
- Courbes : intérêts et versements de l'année, 200 €/mois, 5 %, 28 ans
```

` / ` change de ligne ; `==…==` met la ligne dans un bloc incliné (ambre, ou
blanc si un mot est déjà en ambre) ; `{…}` écrit en ambre (ce que le capital
verse), `[…]` en bleu (ce que vous versez). Le texte s'affiche en capitales.

| Famille | Ce que le moteur pose |
|---|---|
| `chiffre` | Un chiffre géant ambre, son texte à droite ; deux barres (années de bascule calculées) et l'écart entre elles, fléché. Le chiffre **doit** être cet écart. |
| `contraste` | Cumul versé (bleu) et capital (ambre) qui divergent, l'aire entre les deux remplie, la courbe haute fléchée vers le haut du cadre. |
| `bascule` | Versements de l'année (ligne bleue) croisés par les intérêts de l'année (ambre) ; impact lumineux au croisement réel. |

**Le texte** : une phrase qui accroche, **6 mots au plus**, un seul chiffre
géant ; racoleur permis, mensonge interdit. Ni lexique interdit, ni promesse de
gain : un fait du calcul (« quand tes intérêts dépassent tes versements »),
pas une promesse (« tu gagnes plus que… »). Cohérent avec le titre retenu, sans
le recopier mot pour mot.

**Contrôles** (le moteur refuse sinon) : 1280×720, PNG sous 2 Mo ; coin
inférieur droit (200×76 px, où YouTube affiche la durée) laissé au fond ;
mots, chiffre géant et lexique comptés ; hauteur de capitale d'au moins 7 px en
168×94 ; contraste WCAG d'au moins 4,5:1 ; données recalculées avec la
convention 9A de `recherche.md`, et tout nombre affiché présent dans
`recherche.md`.

---

## 6. Avant de rendre un `manim_brief`, vérifie

1. `composant` est une famille *disponible*.
2. Les paramètres obligatoires sont présents : `interpolation` pour
   `LineChart`, `mode` pour `Bars` et `Areas`, `borne` pour une bande à une
   seule valeur, `axes.unite_y` pour ces trois familles, `unite` pour
   `Comparaison`, `noeuds` et `liens` pour `Flux`.
3. Chaque valeur que la voix énonce a sa révélation (`series_k_point_j`,
   `bar_g`, `band_g`, `value_g`, `link_k`…) sur le mot qui l'énonce ; un
   nombre de pictogrammes, sur le mot qui énonce ce nombre (`pictos_k`).
4. Barres, bandes et jauges : chaque catégorie de `donnees` est mentionnée
   par la voix et a sa révélation ; aucune catégorie muette. Un lien de
   `Flux` ne part pas avant ses deux nœuds.
5. Chaque `declencheur` recopie `vo_fr` mot pour mot et n'y apparaît qu'une
   fois.
6. Aucun nombre à l'écran n'est calculé : chaque valeur écrite est dans
   `donnees` ou dans un paramètre, et dans les sources.
7. La première révélation de donnée tombe avant ~4,5 s.
8. Aucun intervalle entre deux révélations ne laisse l'écran figé plus de
   4 s, du début à la fin de la voix (`make check` le refuse).
9. Aucune révélation pour le cadre, et aucun mot dans la scène : les noms
   des options et des nœuds passent par `option_k`, `noeud_k`, `lien_k`.
10. Chaque pictogramme est dans la liste du catalogue.
11. Chaque accent vient après la révélation complète de son élément ; dans
    un segment à deux plans, la première valeur du plan b laisse au plan le
    temps de se poser (~1 s après le début du fondu).
12. Une légende par série au plus, avec `"serie": k` dès que l'ordre des
    légendes n'est pas celui des séries.
13. Une accolade d'écart (`ecart`) fait au moins 0,35 unité à l'écran ;
    sinon, `"y_min"` sur un `LineChart`. Jamais de `y_min` hors `LineChart`.
14. Chaque courbe finit son tracé 2 s au moins avant la fin de son plan
    (`series_k_fin` sur un déclencheur) ; `"etiquettes": false` quand la
    voix ne dit aucune valeur.
15. Une `Scene` : aucun nombre dans la voix du segment, 1 à 3 objets, une
    action par mot déclencheur, chaque objet entré avant d'agir, une seule
    étiquette et trois mots au plus à l'écran (titre compris). Pas de
    balance. Un plan `suite` reprend chaque objet visible `present`, au
    même numéro, même place, même taille, même état, même plafond.
16. Une `Image` : le fichier et sa ligne dans le `credits.md` de son dossier
    (domaine public, CC0 ou fourni par l'utilisateur), un Ken Burns lent
    qui ne montre aucun bord vide, une zone au moins toutes les 8 s, trois
    mots au plus (légende et titre compris), pas de crédit dans
    `overlay_texte`.
17. Trois mots au plus à l'écran à chaque instant, titre et encarts
    compris, dans tout plan et en typographie (R11) ; la typographie tient
    un quart de l'épisode au plus.
18. Un `Compteur` : un seul montant, 1 à 4 étapes dont le temps avance, une
    étiquette de trois mots au plus ; un défilement par année seulement avec
    un `modele` qui retrouve chaque valeur sourcée et figure dans
    `recherche.md`. Un nombre sans date (effectif, plafond) : mode
    `"quantite"`, une `valeur` sourcée, sans `etapes` ni `temps`.
19. Une `Frise` : 2 à 5 événements dans l'ordre du temps, des libellés de
    trois mots au plus, comptés avec le titre (le plus souvent : pas de
    titre), un seul libellé à l'écran à la fois.

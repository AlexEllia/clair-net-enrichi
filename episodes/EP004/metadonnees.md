# EP004 — Métadonnées YouTube

## Titre

- **Retenu** : DCA ou tout d'un coup ? Sur 20 ans, tout se joue la première année
- Alternatives :
  - 10 000 € à placer : tout d'un coup ou un peu chaque mois ?
  - Étaler son placement : ce que ça coûte vraiment
  - DCA vs lump sum : ce que disent vraiment les chiffres sur 20 ans

## Texte de miniature

Tout se joue la 1re année

## Miniatures

Variantes pour « Tester et comparer » de YouTube Studio. Syntaxe du texte : ` / ` change de ligne, `==…==` met la ligne dans un bloc, `{…}` écrit en ambre, `[…]` en bleu. Convention de couleur reprise des plans de l'épisode : ambre = tout d'un coup, bleu = étalé.

⚠️ **Aucune des trois familles du moteur (`chiffre`, `contraste`, `bascule`) ne convient à cet épisode** : elles calculent des versements mensuels à taux fixe (modèle des intérêts composés). Les variantes ci-dessous nomment trois familles à créer dans `video/miniature.py` (`duel`, `courbes`, `escalier`) ; tant qu'elles n'existent pas, `make miniature EP=EP004` refusera la section (« famille inconnue »). Aucune donnée calculée par le moteur : toutes les valeurs sont écrites ici et figurent dans `recherche.md` (§9).

### A — duel

- Chiffre : 7
- Texte : sur 10 / =={d'un coup} gagne==
- Barres : tout d'un coup = 70 % ; étalé = 30 % (B1, 1 590 essais de 20 ans)

### B — courbes

- Texte : Tout se joue / ==la 1re année==
- Courbes : 100 $ placés en septembre 1964 ; tout d'un coup 110 à 1 an, 441 à 20 ans ; étalé 106 à 1 an, 423 à 20 ans (B5)

### C — escalier

- Texte : 10 000 € / =={d'un coup} ou [étalé] ?==
- Courbes : part investie ; tout d'un coup 100 % dès le mois 1 ; étalé 1/12 par mois, 100 % au mois 12 (protocole §9)

## Description

Vous avez 10 000 € à placer en Bourse : tout d'un coup, ou un peu chaque mois pendant un an ? Sur plus de 150 ans de Bourse américaine, placer tout d'un coup gagne sept fois sur dix. Et même sur vingt ans, on sait qui gagne dès la fin de la première année.

Au programme : près de 1 600 périodes de vingt ans rejouées sur les données de Robert Shiller (S&P 500, dividendes réinvestis, depuis 1871), deux études qui recoupent le résultat (dont une en euros), pourquoi étaler coûte environ 4 % du capital final, pourquoi cet écart ne bouge plus après un an, et ce que l'étalement achète vraiment : une assurance contre le regret, avec son prix. Contre-arguments traités : argent en attente rémunéré, Bourse chère, comportement des investisseurs.

Pour investisseurs initiés. Calculs recalculables, hypothèses affichées à l'écran.

Sources :
- Robert J. Shiller, données mensuelles du marché américain (Yale) : http://www.econ.yale.edu/~shiller/data.htm
- Vanguard, « Cost averaging: Invest now or temporarily hold your cash? », Finlay et Zorn, 2023 (PDF) : https://corporate.vanguard.com/content/dam/corp/research/pdf/cost_averaging_invest_now_or_temporarily_hold_your_cash.pdf
- Vanguard, « Dollar-cost averaging just means taking risk later », Shtekhman, Tasopoulos et Wimmer, 2012
- G. S. Fisher, « Dollar-Cost Averaging Versus Lump-Sum Investing », AAII Journal, mars 2026 : https://www.aaii.com/journal/article/439013-dollar-cost-averaging-versus-lump-sum-investing-which-builds-more-wealth
- Morningstar, Mind the Gap 2026 (PDF) : https://www.morningstar.com/content/cs-assets/v3/assets/blt9415ea4cc4157833/blt852a4301adc2f5db/6a7373d51f7b5ae2da78e1e8/US_Mind_the_Gap_2026.pdf
- AMF, Lettre de l'Observatoire de l'épargne n° 65, avril 2026 (PDF) : https://www.amf-france.org/sites/institutionnel/files/private/2026-04/loe-65_1.pdf
- BOFiP, BOI-RPPM-RCM-40-50-10, § 100 (date d'ouverture du PEA) : https://bofip.impots.gouv.fr/doctrine/pgp/1415-PGP
- impots.gouv.fr, imposition des valeurs mobilières (PFU 31,4 % en 2026) : https://www.impots.gouv.fr/particulier/questions/jai-des-valeurs-mobilieres-comment-sont-elles-imposees

00:00 10 000 € à placer : d'un coup ou chaque mois ?
00:18 Le conseil habituel
00:46 Sept fois sur dix, et pourquoi
03:00 Tout se joue la première année
05:09 Une assurance, et son prix
07:05 Le verdict
07:35 Et maintenant, quelle enveloppe ?

Ce contenu est informatif et pédagogique. Il ne constitue ni un conseil en investissement ni une recommandation personnalisée. Les performances passées ne sont pas un indicateur fiable des résultats futurs. Les simulations sont des hypothèses de calcul.

Clair net enrichi — la finance personnelle, chiffres à l'appui. Abonnez-vous pour la suite.

#DCA #investissement #financespersonnelles

## Chapitres (timecodes réels, respirations comprises)

00:00 10 000 € à placer : d'un coup ou chaque mois ?
00:18 Le conseil habituel
00:46 Sept fois sur dix, et pourquoi
03:00 Tout se joue la première année
05:09 Une assurance, et son prix
07:05 Le verdict
07:35 Et maintenant, quelle enveloppe ?

## Mid-rolls

| Après | Timecode |
|---|---|
| S09 (fin de l'acte 1) | 03:00 |
| S15 (fin de l'acte 2) | 05:09 |
| S20 (fin de l'acte 3) | 07:05 |

Calculés sur `audio/durations.json` (somme des `duree_totale_s`). Le rendu de Claude Code (`build/chapitres.txt`, `build/timeline.json`) fera foi.

## Mention légale

Ce contenu est informatif et pédagogique. Il ne constitue ni un conseil en investissement ni une recommandation personnalisée. Les performances passées ne sont pas un indicateur fiable des résultats futurs. Les simulations sont des hypothèses de calcul.

## Tags

DCA, lump sum, investir d'un coup, investissement progressif, étaler un placement, placer une somme, héritage, Vanguard, Shiller, ETF, PEA, finances personnelles, Clair net enrichi

## Durée et calibrage

Voix générée le 08/11/2026 en trois blocs (B1 S01–S09, B2 S10–S15, B3 S16–S25), découpée au milieu des pauses naturelles. Le 11/11/2026, B2 a été régénéré (prise 2), S10 à S15 passés en `[thoughtful]` : la prise 1 coupait la fin de S15 (« combien coûte-t-é- », voix encore à −20 dB sur les 100 dernières ms) et marquait une rupture de voix à la jonction S09/S10 (intonation plus plate : étendue de F0 70 Hz contre 86 Hz pour S09 ; prise 2 : 84 Hz). Prise 1 archivée dans `audio/blocs/B2_prise1/` et `audio/B2_prise1_segments/`.

| | Valeur |
|---|---|
| Durée estimée (`outils/duree.py` sur `tts_manifest.json`, 3,610 syll/s) | 521,9 s (8 min 42 s) |
| Durée réelle de la voix, pauses naturelles comprises (somme des `duree_audio_s`) | **492,16 s (8 min 12 s)** |
| Écart | **−5,7 %** |
| Silences ajoutés aux jonctions (pause effective portée à 1,4 s) | 1,339 s après S09, 1,286 s après S15 |
| Durée totale de la bande son (somme des `duree_totale_s`) | **494.79 s (8 min 15 s)**, au-dessus du plancher de 8 min 05 s ; l'écran de fin (S25, 11,7 s de voix) est prolongé à 20 s par le moteur |
| Nouveau `syllabes_par_seconde` (méthode A sur EP004, `mode_calibrage` bloc) | **3,828** (précédent 3,610, écart +6,0 %) |

Point de contrôle après le premier bloc : B1 à −4,7 % (179,6 s pour 188,4 s estimés), projection à 497,6 s ; génération poursuivie après écoute de B1 par l'utilisateur. La prise 2 de B2 est plus rapide que la prise 1 (127,4 s contre 137,0 s). Volume indicatif pour 8 min 30 s au nouveau débit : environ 1 340 mots.

## Recalage des révélations

Recalage du 08/11/2026 sur l'alignement réel (`audio/alignments/`, re-basé sur le début de chaque segment). Tous les déclencheurs ont été retrouvés (recherche après la même normalisation que `texte_tts` : PEA → P.E.A., ETF → E.T.F.). Plus grand écart entre estimation et réel : 2,95 s (S20, `node_5`, voix plus rapide que l'estimation, dérive cumulée en fin de segment) ; 36 révélations sur 64 dérivent de plus de 0,5 s, pour la même raison. Sur les temps réels, aucune première valeur de plan après 4,5 s, et aucun intervalle de plus de 4 s entre deux éléments, hors montée de barre en cours (S13) ; S16 laisse 4,5 s entre le dernier encart et la fin de la voix. `script_avant_recalage.json` garde la version estimée. Le 11/11/2026, S10 à S15 recalés sur la prise 2 de B2 (`recalage_segments.py`) : tous les déclencheurs retrouvés, plus grand écart estimé/réel 1,91 s (S13, `bar_2`).

## Crédits ElevenLabs consommés pour l'EP004

| Date | Lot | Requêtes | Caractères envoyés | Statut |
|---|---|---|---|---|
| 08/11/2026 | B1, S01–S09 | 1 | 2 860 | **Dans l'épisode final** |
| 08/11/2026 | B2, S10–S15 | 1 | 2 117 | **Dans l'épisode final** |
| 08/11/2026 | B3, S16–S25 | 1 | 2 937 | **Dans l'épisode final** |

| 11/11/2026 | B2 prise 2, S10–S15 en `[thoughtful]` | 1 | 2 135 | **Dans l'épisode final** ; la prise 1 (2 117 caractères) est archivée |

Total : 10 049 caractères, dont 7 932 dans l'épisode final et 2 117 dans la prise 1 de B2, remplacée.

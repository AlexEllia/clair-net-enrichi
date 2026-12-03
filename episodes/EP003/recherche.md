# EP003 — C'est quoi un ETF, expliqué à quelqu'un qui n'a jamais investi · Recherche sourcée

Date de recherche : 3 novembre 2026 ; complétée le 3 décembre 2026 pour la v2 du script (§13). Chaîne : Clair net enrichi. Niveau : **débutant**.
Règle appliquée : tout chiffre porte sa source et son millésime. Un chiffre non sourçable est supprimé, jamais approximé. Les calculs maison sont en §11, avec leur code ; à l'antenne, ils sont étiquetés « hypothèse de calcul ».
Méthode : quatre recherches parallèles (données chiffrées, cadre réglementaire et fiscal 2026, contre-arguments, traitement concurrent), puis vérification directe par Claude des deux chiffres du hook (SPIVA et Morningstar, PDF lus le 03/11/2026). Les fiches MSCI, DIC et AMF ont été lues par l'outil de lecture web : citations à revérifier sur le PDF avant toute mise à l'écran mot pour mot.
Données déjà vérifiées pour l'EP001c et reprises ici : AMF, Lettre de l'Observatoire de l'épargne n° 65 (avril 2026) ; Service Public F2329 et F2385 ; impots.gouv.fr (08/04/2026) — voir `episodes/EP001c/recherche.md`, §4 et §5.

---

## 1. Définitions

**D1 — ETF, définition AMF**
« Un ETF (Exchange Traded Fund), également appelé tracker, est un fonds indiciel qui cherche à suivre le plus fidèlement possible l'évolution d'un indice boursier. »
→ AMF, fiche « Ce qu'il faut savoir sur les ETF avant d'investir » (non datée, imprimée le 11/06/2026) — https://www.amf-france.org/sites/institutionnel/files/pdf/59268/fr/Ce_qu%27il_faut_savoir_sur_les_ETF_avant_d%27investir.pdf
Même fiche : frais « souvent inférieurs à 0,5 % par an » ; « Vous pouvez donc perdre tout ou partie du capital investi ».
À l'antenne (S07) : « tracker, ou fonds indiciel coté ».

**D2 — Négociable comme une action**
« L'ETF est négociable en bourse comme une simple action. »
→ AMF, communiqué du 14/02/2017 — https://www.amf-france.org/sites/institutionnel/files/pdf/56796/fr/ETF_et_risques_associes__l%27AMF_apporte_un_eclairage_sur_le_marche_francais_des_fonds_indiciels_cotes.pdf
À l'antenne (S07) : « il s'achète et se vend toute la journée, comme une action ».

**D3 — Fonds, action, indice (vocabulaire)**
Définitions de langage courant reformulées pour un public néophyte (S04, S06) : action = part du capital d'une entreprise ; indice = liste de valeurs construite selon une règle ; fonds = épargne mise en commun et gérée par une société de gestion agréée. Cadre : AMF, page « Trackers / ETF », 11/06/2026 — https://www.amf-france.org/fr/espace-epargnants/comprendre-les-produits-financiers/placements-collectifs/trackers-etf

**D4 — Capitalisation et distribution**
« Un ETF de distribution verse les dividendes ; un ETF de capitalisation les réinvestit automatiquement. » → AMF, fiche D1. Non utilisé à l'antenne (densité).

---

## 2. Fonctionnement : du clic à la part

**F1 — Réplication physique et synthétique**
Physique : l'ETF détient les titres de l'indice. Synthétique : il conclut « un contrat financier d'échange de performance (un swap) » avec une banque. → AMF, page du 11/06/2026 et fiche D1.
À l'antenne (S18) : « un échange de performance avec une banque ».

**F2 — Éligibilité d'un ETF « monde » au PEA**
CMF art. L221-31, I, 2° : le fonds doit employer « plus de 75 % de leurs actifs » en titres de sociétés de l'UE/EEE. Un ETF monde éligible détient un panier européen et échange sa performance contre celle de l'indice monde (réplication synthétique). Exemple de documentation : Amundi PEA Monde (MSCI World) UCITS ETF, fiche mensuelle du 31/07/2026, « Eligible au PEA », réplication synthétique.
Actualité : le 26/08/2026, le ministre des Comptes publics déclare que le gouvernement « ne proposera pas de mesure visant à exclure les ETF swappés » du PEA (source secondaire, legifiscal, 31/08/2026). PLF 2027 : aucune mesure sur ce point au 03/11/2026.

**F3 — Plafond de contrepartie des dérivés de gré à gré (UCITS)**
Directive 2009/65/CE, art. 52 : exposition à une contrepartie ≤ 10 % des actifs si établissement de crédit, 5 % sinon. → https://legislation.gov.uk/eudr/2009/65/article/52/adopted
Non cité à l'antenne (débat d'expert, voir §8).

**F4 — Apporteurs de liquidité**
Euronext, page ETF : les ordres de particuliers sur actions et ETF peuvent être servis « thanks to dedicated liquidity providers » (service Best of Book). → https://live.euronext.com/en/products/etfs (consultée le 03/11/2026, non datée)
À l'antenne (S08) : « des professionnels, les apporteurs de liquidité, dont le métier est de proposer en permanence un prix d'achat et un prix de vente ». Formulation générale, sans affirmer qu'ils sont la contrepartie de chaque ordre.

**F5 — L'écart achat-vente est un coût**
ESMA : l'écart achat-vente (spread) est « a key component of the total costs » des ETF, non inclus dans ses chiffres de frais. → ESMA, *Costs and Performance of EU Retail Investment Products*, 03/03/2026, ESMA50-1949966494-4065 — https://www.esma.europa.eu/sites/default/files/2026-03/ESMA50-1949966494-4065_Market_Report_-_Costs_and_Performance_of_EU_Retail_Investment_Products.pdf
Aucune source primaire ne chiffre le spread pour les particuliers : **non chiffré à l'antenne** (S09).

**F6 — Dépositaire et faillite de la société de gestion**
AMF (page du 11/06/2026) : un dépositaire distinct du gérant conserve les actifs.
AFG, FAQ « Les mécanismes de garanties », 14/09/2011 : « La cessation d'activité d'une société de gestion n'a pas d'impact sur les actifs qu'elle gère. » En cas de défaillance, l'OPCVM change de société de gestion « sous le contrôle de l'AMF », ou à défaut il est liquidé. → https://afg.asso.fr/app/uploads/2011/09/2011_09_14_-FOIRE-AUX-QUESTIONS_les-mecanismes-de-garanties_-1.pdf
⚠️ Association professionnelle, pas une source primaire ; l'article exact du CMF n'a pas été retrouvé en version consolidée. Le principe (séparation des actifs) est confirmé par l'AMF. À l'antenne (S11) : séparation des actifs, changement de gestionnaire ou fermeture du fonds ; **pas de garantie du capital**, dit explicitement.

**F7 — DIC obligatoire**
Depuis le 01/01/2023, les OPCVM établissent un document d'informations clés (DIC PRIIPs). → AMF, actualité du 16/02/2023 — https://www.amf-france.org/fr/actualites-publications/actualites/generalisation-de-letablissement-dun-document-dinformations-cles-tous-les-placements-collectifs-lamf
Indicateur de risque de 1 à 7 ; un ETF actions monde est noté 4/7 dans les deux DIC lus (iShares Core MSCI World, 03/09/2026 ; Amundi MSCI World ESG Broad Transition, 10/06/2026).

---

## 3. L'indice MSCI World (fiche officielle au 30/09/2026)

→ MSCI, *MSCI World Index (USD)*, factsheet SEP 30, 2026 — https://www.msci.com/documents/10199/4db922ce-68d2-446d-2f9e-4ed408a9db29

**M1** — « With 1,249 constituents » ; « large and mid cap representation across 23 Developed Markets (DM) countries » ; environ 85 % de la capitalisation flottante de chaque pays. Indice pondéré par la capitalisation boursière flottante.
**M2** — Poids des pays : États-Unis **72,94 %**, Japon 5,91 %, Royaume-Uni 3,41 %, Canada 3,29 %, France 2,24 %.
**M3** — Dix premières lignes : **27,85 %** (NVIDIA 5,81 %, Apple 5,41 %, Microsoft 4,00 %…). Technologies de l'information : 31,78 %.
**M4** — Plus forte baisse (maximum drawdown), USD net : **−57,82 %, du 31/10/2007 au 09/03/2009**. Version gross (fiche USD gross) : −57,46 %, mêmes dates.
**M5** — Performances annualisées, net USD : 10 ans 12,81 % ; depuis le 29/12/2000 7,46 %. **Non utilisé à l'antenne** (performance en vitrine : écartée, voir §9).
**M6** — MSCI World EUR (indice prix) : plus forte baisse −65,24 % du 07/09/2000 au 09/03/2009 (fiche EUR, 30/09/2026). Non utilisé (indice prix, sans dividendes).

---

## 4. Les particuliers français et les ETF

**P1 — Nombre d'investisseurs en ETF**
AMF, communiqué du 25/03/2026 : « plus d'1,1 million d'investisseurs (607 000 en 2024) » ; « près de 5 fois plus d'investisseurs en ETF (223 000 en 2020) » ; âge moyen « a reculé de 41 à 38 ans » (T4 2024 → T4 2025). Tableau de bord n° 21 (mars 2026) : 1 109 000 investisseurs en ETF en 2025.
→ https://www.amf-france.org/fr/actualites-publications/communiques/communiques-de-lamf/la-bourse-seduit-un-nombre-record-dinvestisseurs-particuliers-en-2025
→ AMF, Tableau de bord des investisseurs particuliers actifs n° 21, mars 2026 — https://www.amf-france.org/sites/institutionnel/files/private/2026-03/tb-investisseurs_n21-vdef__0.pdf
À l'antenne (S02) : « deux cent vingt-trois mille » (2020), « plus d'un million cent mille » (2025), « près de cinq fois plus », « trente-huit ans ».
Contexte : 1er semestre 2026, environ 900 000 particuliers par trimestre ont acheté ou vendu des ETF (AMF, 23/09/2026). Non utilisé.

---

## 5. Gestion active contre indice

**S1 — SPIVA Europe Mid-Year 2026 (vérifié par lecture directe du PDF le 03/11/2026)**
Données au 30/06/2026. Report 1a (rendements absolus, équipondérés), fonds en euros, part sous-performant leur indice :
| Catégorie | Indice | 1 an | 3 ans | 5 ans | 10 ans |
|---|---|---|---|---|---|
| Global Equity | S&P World | 72,21 % | 89,29 % | 94,53 % | **97,65 %** |
| Europe Equity | S&P Europe 350 | 87,36 % | 89,23 % | 94,22 % | 96,55 % |
| France Equity | S&P France BMI | 80,57 % | 83,77 % | 95,07 % | 99,52 % |
(colonnes relues ligne à ligne ; la première valeur de chaque ligne du PDF est la performance sur 6 mois)
Report 2 : 1 108 fonds Global Equity en euros au départ de la période de 10 ans, **63,45 % survivants**. Les fonds fermés ou fusionnés comptent comme sous-performants. Rendements nets de frais, hors droits d'entrée.
→ S&P Dow Jones Indices, *SPIVA Europe Mid-Year 2026* — https://www.spglobal.com/spdji/en/documents/spiva/spiva-europe-mid-year-2026.pdf
À l'antenne : hook et payoff « près de quatre-vingt-dix-huit pour cent » (97,65 % arrondi, §11 C3) ; « les deux pour cent restants » (2,35 % arrondi) ; S14 : « soixante-douze », « quatre-vingt-quatorze virgule cinq », « près de quatre-vingt-dix-huit ».
Formulation : « des gérants qui investissent dans le monde entier » = fonds actions monde en euros gérés activement. Le libellé exact de la catégorie figure en overlay.

**S2 — Morningstar, European Active/Passive Barometer H1 2026 (vérifié par lecture directe le 03/11/2026)**
Données au 30/06/2026. Comparaison des fonds actifs « against a composite of actual passive funds — not versus a costless index ». Taux de succès à 10 ans, catégorie Global Large-Cap Blend Equity : **4,0 %**. Toutes catégories actions (39) : 11,9 % sur 10 ans, 6 409 fonds au départ.
→ https://www.morningstar.com/content/cs-assets/v3/assets/blt9415ea4cc4157833/blt93c2c26ba30fb525/6a735b0dbe3378457edabea2/APB_Europe_H1_2026.pdf
À l'antenne (S15) : « quatre pour cent font mieux », « les quatre-vingt-seize autres font moins bien, ou ont fermé » (le baromètre classe à part les fonds fermés ou fusionnés, qui ne sont pas des succès).

**S3 — Limites de SPIVA (honnêteté)**
- L'indice ne paie aucun frais, un ETF si : d'où le recours à Morningstar (S2), qui compare à de vrais fonds passifs. Dit à l'antenne (S15).
- Critique méthodologique : Cremers, Fulkerson, Riley (06/05/2026), étude financée par l'Active Managers Council de l'IAA (partie intéressée) : SPIVA serait « too negative ». → https://www.investmentnews.com/practice-management/active-managers-outperform-spiva-when-methodology-changes-says-iaa-backed-study/266459 . Non citée à l'antenne ; la mesure Morningstar, indépendante de ce débat, confirme l'ordre de grandeur.

---

## 6. Frais

**C1 — AMF, Lettre de l'Observatoire de l'épargne n° 65, avril 2026 (données 2025)**
Fonds actions gérés activement : frais totaux **1,37 %** (frais courants 1,32 % + commissions de surperformance) ; **ETF actions : 0,33 %** (0,36 % en 2024). Moyennes simples, fonds français ouverts aux particuliers.
→ https://www.amf-france.org/sites/institutionnel/files/private/2026-04/loe-65_1.pdf
À l'antenne (S12, S26) : « un virgule trente-sept », « zéro virgule trente-trois », « plus de quatre fois moins » (rapport 4,15, §11 C2).

**C2 — ESMA (contrôle de cohérence, non cité)** : frais courants 2024 des OPCVM actions, 1,28 % (actifs) contre 0,21 % (ETF) ; « Passive funds are on average about 60–80% cheaper than active funds ». Même ordre de grandeur que l'AMF.

**C3 — Frais d'ETF MSCI World (documents émetteurs)** : de 0,12 % (Amundi Core MSCI World, fiche du 31/05/2026) à 0,20 % (iShares Core MSCI World, DIC du 03/09/2026 ; Amundi PEA Monde, fiche du 31/07/2026). Non cité à l'antenne (aucun produit nommé).

**C4 — Mode de prélèvement** : les frais courants sont prélevés sur l'actif du fonds et intégrés à sa valeur ; l'épargnant ne reçoit pas de facture (AMF, fiche D1 ; DIC, rubrique « coûts récurrents »). À l'antenne (S12).

**C5 — Plafonds de frais du PEA (en vigueur depuis le 01/07/2020)** : ouverture 10 € ; droits de garde 0,4 %/an + 5 € par ligne cotée ; ordre en ligne 0,5 % ; transfert/clôture 15 € par ligne, 150 € max. → AMF, 10/07/2020 — https://www.amf-france.org/fr/actualites-publications/actualites/plafonnement-des-frais-pour-le-pea-que-faut-il-retenir . Non cité.

---

## 7. Fiscalité, millésime 2026

**T1 — Prélèvements sociaux 2026 : 18,6 % (cas général)** ; PFU **31,4 %** (12,8 % + 18,6 %). → Service Public F2329 (vérifiée le 30/06/2026) ; impots.gouv.fr, plus-values mobilières (modifiée le 17/07/2026) — https://www.impots.gouv.fr/particulier/questions/jai-realise-une-plus-value-mobiliere-comment-est-elle-imposee ; LFSS 2026 (loi n° 2025-1403 du 30/12/2025, art. 12).
À l'antenne (S17) : « trente et un virgule quatre pour cent, en deux mille vingt-six » pour le compte-titres ordinaire.

**T2 — PEA** : plafond **150 000 €** ; un seul PEA par personne ; « Il faut être majeur » (exception jeune majeur rattaché, plafond 20 000 €) ; après 5 ans, gains exonérés d'impôt sur le revenu, soumis aux prélèvements sociaux. → Service Public F2385 (vérifiée le 22/05/2026). Taux : « au taux en vigueur à la date du retrait (18,6 %) » → impots.gouv.fr, 08/04/2026 — https://www.impots.gouv.fr/particulier/lassurance-vie-et-le-pea-0
⚠️ Gains acquis avant le 01/01/2026 : maintien possible de 17,2 % (LFSS 2026, art. 12, II, 2° ; La finance pour tous, 19/01/2026), aucun BOFiP. À l'antenne : « dix-huit virgule six » pour un gain d'aujourd'hui, sans trancher l'historique (sans objet pour quelqu'un qui n'a jamais investi).
À l'antenne (S17, S18) : « dix-huit virgule six », « cent cinquante mille euros », « un seul par personne », « majeur ».

**T3 — Assurance-vie** : des ETF peuvent y être logés en unités de compte, « Tous les ETF ne sont pas éligibles » (economie.gouv.fr) ; prélèvements sociaux maintenus à 17,2 % en 2026 (F2329). À l'antenne (S18) : « selon les contrats », sans taux.

**T4 — Projets 2027 non adoptés** : PLFSS 2027 rejeté par l'Assemblée le 23/10/2026, Sénat à partir du 09/11/2026 ; PLF 2027 en première lecture. Aucun changement des taux à retenir au 03/11/2026. À l'antenne : millésime 2026 annoncé.

---

## 8. Contre-arguments retenus et traitement à l'antenne

**K1 — La perte peut être profonde** : MSCI World −57,82 % (USD net, 31/10/2007 → 09/03/2009), M4. À l'antenne (S19) : « cinquante-sept virgule huit pour cent », « en dollars, dividendes réinvestis ». Durée de reprise (environ 6 ans et demi, Business Insider, 07/03/2014) : **source secondaire, non citée**.

**K2 — Scénario de tensions d'un DIC** : « 10 000 USD » → **3 850 USD au bout de 5 ans** (scénario de tensions) ; « vous pourriez perdre tout ou partie de votre investissement » ; période de détention recommandée 5 ans ; SRI 4. → DIC iShares Core MSCI World UCITS ETF (IE00B4L5Y983), 03/09/2026 — https://blackrock.com/fr/intermediaries/literature/kiid/eu-priips-ishares-core-msci-world-ucits-etf-ie00b4l5y983-fr.pdf
À l'antenne (S20) : produit non nommé (« un grand ETF sur cette liste »). ⚠️ À relire sur le PDF avant rendu : montant et libellé du scénario.

**K3 — Nikkei 225** : clôture record 38 915,87 le 29/12/1989 ; point bas 7 054,98 en mars 2009 ; record battu le 22/02/2024 à 39 098,68 ; « The 34 years it has taken to regain its footing is a record, too, for a major market ». Dividendes réinvestis : record retrouvé dès février 2021 (Nikkei Inc., 22/10/2021).
→ Reuters, 22/02/2024 (via Yahoo) — https://ca.news.yahoo.com/nikkei-parties-1989-scales-record-033844735.html ; nippon.com, 06/03/2024 — https://www.nippon.com/en/japan-data/h01927/nikkei-index-sets-first-record-high-since-1989.html ; Nikkei Inc. — https://www.nikkei.co.jp/nikkeiinfo/en/global_services/nikkei-inc/nikkei-225-total-return-hitting-a-record-high.html
À l'antenne (S21) : « quatre-vingt-deux pour cent » (−81,87 %, §11 C4), « trente-quatre ans », « trente et un, en comptant les dividendes ».

**K4 — Horizon** : « Pour un placement en actions, cette durée recommandée est d'au moins 10 ans » (AMF, 19/10/2018) ; « même sur une durée de 10 ans, les placements en actions comportent un risque de perte » (AMF, 12/05/2023) ; épargne de précaution « disponible en cas de difficultés imprévues » avant d'investir (AMF, « Les règles d'or de l'investisseur »).
→ https://www.amf-france.org/fr/espace-epargnants/savoir-bien-investir/cadrer-son-projet/fixer-son-horizon-de-placement ; https://www.amf-france.org/fr/espace-epargnants/savoir-bien-investir/cadrer-son-projet/rendement-et-risque-des-placements-en-actions-0
À l'antenne (S22). Tension signalée et dite à l'antenne : le DIC (K2) recommande 5 ans, l'AMF au moins 10 ans pour les actions.

**K5 — Concentration** : États-Unis 72,94 %, dix premières lignes 27,85 % (M2, M3). À l'antenne (S23) : « soixante-douze virgule neuf », « vingt-sept virgule neuf ».

**K6 — Change** : DIC iShares Core MSCI World : « Attention au risque de change… votre gain final dépendra du taux de change entre les deux monnaies » ; Test-Achats, 14/10/2026 : ce sont les devises des actifs sous-jacents qui comptent, pas la devise de cotation — https://www.test-achats.be/invest/investir/etf/articles/etf-devise-cotation-risque-change . À l'antenne (S24).

**K7 — Levier et thèmes** : ETF à effet de levier et inverses : « des placements très spéculatifs », inadaptés au moyen ou long terme (AMF, page du 11/06/2026 et fiche D1). ESMA/2012/44 (30/01/2012) : « their performance over longer periods of time can differ significantly from the multiple » — https://www.esma.europa.eu/sites/default/files/library/2015/11/2012-44_0.pdf Thématiques : 55 % des fonds thématiques n'ont pas survécu sur 15 ans (Morningstar, données mi-2024) — non cité, chiffre ancien. À l'antenne (S24) : « l'AMF les juge très spéculatifs » ; « sur plusieurs mois, leur résultat peut s'éloigner beaucoup du multiple annoncé ».

**K8 — Écart de comportement (non retenu)** : Morningstar *Mind the Gap 2026* : −1,6 point/an pour les ETF ; contesté par Fulkerson et al., *FAJ* 82(3), 2026 (≈ 0,10 point). Ampleur débattue : non chiffré à l'antenne.

**K9 — Critiques macro de la gestion passive (non retenu)** : BRI (2018), Fed (2020), Haddad et al. *AER* (2025), Jiang et al. *RFS* (2025). Effets mesurés, consensus absent : hors périmètre débutant.

---

## 9. Traitement concurrent (veille du 03/11/2026)

15 contenus écrits lus (S'investir, Avenue des Investisseurs, Finary, Café de la Bourse, Nalo, MoneyVox, AMF, Crédit Mutuel, BforBank…) et 4 vidéos YouTube (titres, descriptions, chapitres).
- Clichés : le « panier » (et les œufs dans le même panier), la boule de neige, le duel passif contre gérants en ouverture de tutoriel, les frais comparés sur un an, les performances passées en vitrine, le « top 5 ETF ».
- Promesses limites : « revenus passifs », « facilement », « même débutant ». Affiliation courtier quasi systématique chez les indépendants.
- Peu ou pas traité : le trajet de l'ordre (apporteur de liquidité, écart achat-vente) ; ce que l'on possède vraiment (une part du fonds) ; la faillite de la société de gestion dans le fil principal ; une vraie baisse avec sa durée ; un modèle mental unique ETF / indice / enveloppe.
- Coût des frais sur 20-30 ans : déjà traité (JeChange, S'investir, Finary) → gardé comme segment, chiffré sans hypothèse de rendement (§11 C1), pas comme angle.
- Aucun lien d'affiliation dans cet épisode : différenciation assumée.

---

## 10. Règles de communication

- Performances passées : règlement délégué (UE) 2017/565, art. 44 §4 d) — avertissement visible que les chiffres se réfèrent au passé et ne sont pas un indicateur fiable des résultats futurs. Libellé écran abrégé : « Performances passées : pas un indicateur fiable des résultats futurs », en overlay `bas` sur S01, S14, S15, S19, S21, S25 ; repris dans la description.
- ESMA / AMF, fiche finfluenceurs (janvier 2026) : recommander d'acheter, vendre ou conserver un actif = conseil en investissement ; équilibre avantages / risques ; pas d'urgence. → https://www.amf-france.org/fr/actualites-publications/actualites/lesma-et-lamf-publient-lattention-des-finfluenceurs-des-conseils-pour-une-promotion-responsable-sur
- Aucun ETF nommé à l'antenne ; le DIC cité en S20 est désigné sans nom de produit.
- Loi n° 2023-451 : sans contrepartie ni lien d'affiliation, pas de mention « Publicité » requise.

---

## 11. Calculs maison (tous recalculables)

**C1 — Part du capital final retirée par les frais**
Paramètres : frais annuels constants de 1,37 % (C1, fonds actions actifs) et 0,33 % (C1, ETF actions), prélevés chaque année sur l'actif ; horizon 5 à 20 ans. Le capital final avec frais vaut le capital sans frais × (1 − f)ⁿ, **quel que soit le rendement** : la part retirée vaut 1 − (1 − f)ⁿ. Hypothèse de calcul, étiquetée à l'écran.
Résultats à 20 ans : **24,1 %** (1,37 %) et **6,4 %** (0,33 %). Points de tracé : 5, 10, 15 ans.

```python
# C1 — parametres : frais 1,37 %/an et 0,33 %/an, preleves chaque annee ; 5, 10, 15, 20 ans
F_ACTIF, F_ETF = 0.0137, 0.0033
RESULTATS = {}
for n in (5, 10, 15, 20):
    RESULTATS[f"C1_actif_{n}ans_pct"] = round(100 * (1 - (1 - F_ACTIF) ** n), 1)
    RESULTATS[f"C1_etf_{n}ans_pct"] = round(100 * (1 - (1 - F_ETF) ** n), 1)
print(RESULTATS)
# attendu : 6.7 / 12.9 / 18.7 / 24.1 (actif) ; 1.6 / 3.3 / 4.8 / 6.4 (ETF)
```

**C2 — Rapport des frais** : 1,37 / 0,33 = 4,15 → « plus de quatre fois moins ».

```python
# C2 — parametres : frais totaux 1,37 % (actifs) et 0,33 % (ETF actions), AMF LOE 65
RESULTATS = {"C2_rapport": round(1.37 / 0.33, 2)}
print(RESULTATS)  # attendu : 4.15
```

**C3 — Arrondis SPIVA prononcés**

```python
# C3 — parametres : SPIVA Europe mi-2026, Global Equity EUR, sous-performance 72,21 / 94,53 / 97,65 %
SOUS_PERF = {"1an": 72.21, "5ans": 94.53, "10ans": 97.65}
RESULTATS = {
    "C3_10ans_arrondi": round(SOUS_PERF["10ans"]),            # 98 -> « près de quatre-vingt-dix-huit »
    "C3_complement_10ans": round(100 - SOUS_PERF["10ans"], 2), # 2.35 -> « les deux pour cent restants » (2)
    "C3_1an_arrondi": round(SOUS_PERF["1an"]),                 # 72
    "C3_5ans_arrondi": round(SOUS_PERF["5ans"], 1),            # 94.5
}
print(RESULTATS)
```

**C4 — Nikkei 225, baisse 1989-2009 et record de 2024**

```python
# C4 — parametres : cloture 29/12/1989 38 915,87 ; point bas mars 2009 7 054,98 ; cloture 22/02/2024 39 098,68
PIC, BAS, RECORD = 38915.87, 7054.98, 39098.68
RESULTATS = {"C4_baisse_pct": round(100 * (BAS / PIC - 1), 2),       # -81.87 -> « quatre-vingt-deux pour cent » (-82)
             "C4_record_2024_vs_1989_pct": round(100 * (RECORD / PIC - 1), 2),  # 0.47 -> point affiché 0,5
             "C4_annees": 2024 - 1990}                                # 34 ans (fin 1989 -> début 2024)
print(RESULTATS)
```

**C5 — Abscisses des tracés (années décimales)**

```python
# C5 — parametres : dates des fiches MSCI et des sources Nikkei
from datetime import date
def an(d):
    debut = date(d.year, 1, 1)
    return round(d.year + (d - debut).days / (date(d.year + 1, 1, 1) - debut).days, 2)
RESULTATS = {"msci_pic": an(date(2007, 10, 31)), "msci_bas": an(date(2009, 3, 9)),
             "nikkei_pic": an(date(1989, 12, 29)), "nikkei_bas": an(date(2009, 3, 10)),
             "nikkei_record": an(date(2024, 2, 22))}
print(RESULTATS)  # 2007.83 / 2009.18 / 1989.99 / 2009.19 / 2024.14 (abscisses de S19 et S21)
```

**C6 — Investisseurs en ETF : rapport 2025 / 2020**

```python
# C6 — parametres : AMF, 223 000 (2020) et 1 109 000 (2025)
RESULTATS = {"C6_rapport": round(1109000 / 223000, 2)}  # 4.97 -> « près de cinq fois plus »
print(RESULTATS)
```

**C7 — Arrondis prononcés**

| Valeur source | Prononcé | Affiché |
|---|---|---|
| 97,65 % (S1) | « près de quatre-vingt-dix-huit » | 98 |
| 2,35 % (S1, complément) | « les deux pour cent restants » | 2 |
| 72,21 % (S1) | « soixante-douze » | 72 |
| 94,53 % (S1) | « quatre-vingt-quatorze virgule cinq » | 94,5 |
| 1 109 000 (P1) | « plus d'un million cent mille » | 1 100 (milliers) |
| −57,82 % (M4) | « cinquante-sept virgule huit » | −57,8 |
| −81,87 % (C4) | « quatre-vingt-deux » | −82 |
| 72,94 % (M2) | « soixante-douze virgule neuf » | 72,9 |
| 27,85 % (M3) | « vingt-sept virgule neuf » | 27,9 |
| 4,0 % (S2) | « quatre pour cent » | 4 |

---

## 12. Thèse et angle retenus

**Thèse** : un ETF n'est ni une action ni un placement magique ; c'est une part d'un fonds qui copie une liste d'entreprises. Il bat presque tous les gérants professionnels non parce qu'il est plus malin, mais parce qu'il coûte plus de quatre fois moins cher et ne parie jamais — et pour la même raison, il copie fidèlement les pires années.

**Angle** : « la recette, l'emballage, la boîte » (indice, fonds, enveloppe), raconté par le trajet de cent euros, du clic à la part (apporteur de liquidité, écart achat-vente, dépositaire) — la partie la moins traitée en français. Boucle principale : « une simple liste bat presque tous les professionnels », ouverte au hook, refermée au payoff par les frais et l'absence de pari. Acte 3 d'honnêteté : chutes (2007-2009, Nikkei), scénario de tensions du DIC, horizon AMF, concentration, change, levier.


---

## 13. Version 2 du script (03/12/2026) — données ajoutées et calculs

Réécriture selon la skill mise à jour (« Écrire pour l'oreille ») : hook en situation concrète, un chiffre fort par segment, vocabulaire accessible. Les sources des §1 à §12 restent valables ; ce paragraphe ajoute ce que la v2 emploie en plus, et les calculs qu'elle introduit. Dates de référence inchangées (fiches au 30/09/2026, fiscalité 2026).

### 13.1 Données ajoutées

**S2 bis — Morningstar, taux de succès par durée (lecture directe du PDF le 03/11/2026)**
European Active/Passive Barometer H1 2026, Exhibit 10, ligne « Global Large-Cap Blend Equity 25.5 12.2 9.5 4.0 » (colonnes 1, 3, 5 et 10 ans), au 30/06/2026. Succès = fonds actif qui a survécu et battu la moyenne des fonds passifs réels de sa catégorie (« not versus a costless index »). Un fonds fermé ou fusionné n'est pas un succès.
→ https://www.morningstar.com/content/cs-assets/v3/assets/blt9415ea4cc4157833/blt93c2c26ba30fb525/6a735b0dbe3378457edabea2/APB_Europe_H1_2026.pdf
À l'antenne : hook et payoff (« quatre-vingt-seize ont fait moins bien que les ETF, ou ont fermé »), S13 (26, 10, 4).
⚠️ Simplification : « les ETF » désigne à l'antenne la moyenne des fonds passifs (ETF et fonds indiciels non cotés). Signalé au point d'arrêt.

**C5 bis — Frais d'un ordre de 100 € (AMF, lecture directe le 03/12/2026)**
AMF, Lettre de l'Observatoire de l'épargne n° 65, avril 2026, tableau des banques de réseau (9 enseignes, tarifs au 15/01/2026, moyennes simples) : « Ordre de 100 € 0,49 % (0,5 €) 5,58 % (5,6 €) » (PEA, puis compte-titres). Courtiers en ligne et néo-courtiers, ordre de 100 € : 2,59 % et 1,27 %. Frais d'un ordre en PEA plafonnés à 0,5 %.
→ https://www.amf-france.org/sites/institutionnel/files/private/2026-04/loe-65_1.pdf
À l'antenne (S17) : « une banque traditionnelle prend en moyenne cinq euros soixante » ; « Sur un PEA, dans les mêmes banques, cinquante centimes ».

**M5 bis — MSCI World, performance sur 10 ans** (fiche USD au 30/09/2026, §3 M5) : 12,81 %/an, net, en dollars. Utilisée à l'antenne en v2 (S22), en valeur de 100 $ au bout de dix ans, avec l'avertissement « Performances passées » à l'écran. L'écart à la v1 (« non utilisé ») est voulu : la v2 montre que la copie copie aussi les bonnes années, en contrepoint des chutes.

**T2 bis — PEA, retrait avant 5 ans** (Service Public F2385, vérifiée le 22/05/2026) : en principe, un retrait avant 5 ans clôture le plan, sauf exceptions (licenciement, invalidité, retraite anticipée, création ou reprise d'entreprise). À l'antenne (S18) : « Un retrait avant cinq ans ferme en général le plan. »

**K6 bis — change** (DIC iShares Core MSCI World, 03/09/2026, §8 K6) : employé en S24.

**ETFGI — nombre d'ETF en Europe** : 4 126 ETF fin septembre 2026 (communiqué ETFGI repris par Mondo Visione, 15/10/2026 — https://mondovisione.com/news/etfgi-reports-etfs-industry-in-europe-set-new-record-for-ytd-net-inflows-of-us4-20261015/). À l'antenne (S28) : « plus de quatre mille », valeur exacte à l'écran.

### 13.2 Calculs (tous recalculables)

```python
# V1 — parametres : Morningstar H1 2026, Global Large-Cap Blend, succes a 10 ans 4,0 %
SUCCES_10 = 4.0
RESULTATS = {"V1_pas_succes_10ans": round(100 - SUCCES_10, 1)}   # 96.0 -> « quatre-vingt-seize », grille 96/100
print(RESULTATS)
```

```python
# V2 — parametres : 10 000 EUR, frais 1,4 %/an et 0,3 %/an (arrondis de 1,37 et 0,33, AMF LOE 65), 20 ans, frais seuls (hors gains)
CAPITAL, ANS = 10000, 20
RESULTATS = {}
for nom, f in (("fonds", 0.014), ("etf", 0.003)):
    reste = CAPITAL * (1 - f) ** ANS
    RESULTATS[f"V2_{nom}_reste"] = round(reste)          # fonds 7 543 ; etf 9 417
    RESULTATS[f"V2_{nom}_frais"] = round(CAPITAL - reste) # fonds 2 457 ; etf 583
    RESULTATS[f"V2_{nom}_part_pct"] = round(100 * (1 - (1 - f) ** ANS), 1)  # 24,6 % ; 5,8 % — independante du rendement
print(RESULTATS)
```

```python
# V3 — parametres : frais AMF 1,37 % et 0,33 % ; arrondis prononces 1,4 et 0,3
RESULTATS = {"V3_arrondi_fonds": round(1.37, 1), "V3_arrondi_etf": round(0.33, 1),
             "V3_rapport_exact": round(1.37 / 0.33, 2),     # 4,15 -> « plus de quatre fois »
             "V3_rapport_arrondis": round(1.4 / 0.3, 2)}    # 4,67 -> « plus de quatre fois » reste vrai
print(RESULTATS)
```

```python
# V4 — parametres : Morningstar H1 2026, Global Large-Cap Blend, succes 25,5 % (1 an), 9,5 % (5 ans), 4,0 % (10 ans)
import decimal
def arrondi(x):  # arrondi commercial a l'unite (25,5 -> 26 ; 9,5 -> 10)
    return int(decimal.Decimal(str(x)).quantize(decimal.Decimal("1"), rounding=decimal.ROUND_HALF_UP))
RESULTATS = {"V4_1an": arrondi(25.5), "V4_5ans": arrondi(9.5), "V4_10ans": arrondi(4.0)}  # 26, 10, 4
print(RESULTATS)
```

```python
# V5 — parametres : MSCI World net USD, plus forte baisse -57,82 % (31/10/2007 -> 09/03/2009) ; 1 000 USD places
RESULTATS = {"V5_reste_exact": round(1000 * (1 - 0.5782), 1),   # 421,8
             "V5_reste_dit": round(1000 * (1 - 0.578)),        # 422 avec le taux prononce (57,8)
             "V5_taux_dit": round(57.82, 1)}                   # 57,8
print(RESULTATS)
```

```python
# V6 — parametres : MSCI World, poids des Etats-Unis 72,94 % au 30/09/2026
US = 72.94
RESULTATS = {"V6_us_dit": round(US), "V6_autres_exact": round(100 - US, 2), "V6_autres_dit": round(100 - US)}  # 73 ; 27,06 ; 27
print(RESULTATS)
```

```python
# V7 — parametres : ordre de 100 EUR en banque de reseau, 5,58 % (CTO) et 0,49 % (PEA), AMF LOE 65 ; frais ETF 0,3 %/an sur 10 ans
RESULTATS = {"V7_cto_eur": round(100 * 0.0558, 2),     # 5,58 -> « cinq euros soixante » (5,60 € a l'arrondi de 0,10 €)
             "V7_pea_eur": round(100 * 0.0049, 2),     # 0,49 -> « cinquante centimes »
             "V7_dix_ans_frais_etf": round(100 * (1 - 0.997 ** 10), 2)}  # 2,96 € < 5,60 € : « pese plus que dix ans de frais »
print(RESULTATS)
```

```python
# V8 — parametres : 1 000 EUR repartis comme le MSCI World au 30/09/2026 (NVIDIA 5,81 %, Apple 5,41 %, Microsoft 4,00 %, 1 249 constituants)
POIDS = {"nvidia": 5.81, "apple": 5.41, "microsoft": 4.00}
RESULTATS = {f"V8_{k}": round(1000 * v / 100) for k, v in POIDS.items()}   # 58, 54, 40
RESULTATS["V8_autres_entreprises"] = 1249 - 3                              # 1 246
print(RESULTATS)
```

```python
# V9 — parametres : MSCI World net USD, 12,81 %/an sur 10 ans au 30/09/2026 (taux annualise geometrique)
RESULTATS = {"V9_valeur_100": round(100 * 1.1281 ** 10, 1),   # 333,8 -> « trois cent trente-quatre », affiche 334
             "V9_facteur": round(1.1281 ** 10, 2)}            # 3,34
print(RESULTATS)
```

```python
# V10 — parametres : AMF, 223 000 (2020) et 1 109 000 (2025) investisseurs en ETF
RESULTATS = {"V10_rapport": round(1109000 / 223000, 2)}   # 4,97 -> « pres de cinq fois » (approximateur sous l'arrondi), ecran ×4,97
print(RESULTATS)
```

### 13.3 Arrondis prononcés (règle de la skill du 03/12/2026)

| Valeur exacte | Dit | Cas | Écran |
|---|---|---|---|
| 96,0 % (V1) | « quatre-vingt-seize » | exact | 96 % |
| 1 109 000 (P1) | « plus d'un million cent mille » | grossier, « plus de » | 1 109 (milliers) |
| 4,97 (V10) | « près de cinq fois » | grossier, « près de » | ×4,97 |
| 5,81 % × 1 000 € = 58,1 € (V8) | « cinquante-huit » | usuel (euro) | 58 € |
| 1,37 % / 0,33 % (C1) | « un virgule quatre » / « zéro virgule trois » | usuel (dixième, petit taux) | 1,4 % / 0,3 % |
| 25,5 / 9,5 / 4,0 % (V4) | « vingt-six », « dix », « quatre » | usuel (unité) | 26 / 10 / 4 % |
| 5,58 € / 0,49 € (V7) | « cinq euros soixante » / « cinquante centimes » | usuel | 5,6 € / 0,5 € |
| −57,82 % (M4) | « cinquante-sept virgule huit » | usuel (dixième) | −57,8 % |
| −81,87 % (C4) | « quatre-vingt-deux » | usuel (unité) | −82 % |
| 333,8 $ (V9) | « trois cent trente-quatre » | usuel (unité) | 334 $ |
| 72,94 % / 27,06 % (V6) | « soixante-treize » / « vingt-sept » | usuel (unité) | 73 % / 27 % |
| 4 126 (ETFGI) | « plus de quatre mille » | grossier, « plus de » | 4 126 |

### 13.4 Thèse et angle (v2)

**Thèse** inchangée : un ETF est une part d'un fonds qui copie une liste d'entreprises ; il bat presque tous les pros parce qu'il coûte plus de quatre fois moins cher et ne parie jamais — et il copie aussi bien les bonnes années que les pires.

**Angle v2** : partir de la décision du spectateur (1 000 € à placer : un pro ou un ETF ?) et y revenir au payoff. Profondeur débutant : un mécanisme, une idée centrale ; les nuances d'expert (écart achat-vente, réplication synthétique, critiques de la gestion passive, biais de SPIVA) sont retirées de la voix. SPIVA n'est plus cité : Morningstar, qui compare à de vrais fonds passifs, porte seul le chiffre du hook, ce qui évite d'avoir deux pourcentages différents pour la même idée.

### 13.5 Version 3 (03/12/2026, soir) — vulgarisation renforcée

Demande de l'utilisateur : « fonds de pros » sonne mal (remplacé par « fonds gérés par des professionnels ») ; simplifier encore, avec comparaisons et métaphores, pour qu'un néophyte comprenne dès la première phrase.
- **Aucun chiffre nouveau.** Les images (hit-parade pour l'indice, cagnotte pour le fonds, photocopie pour l'ETF, coffre pour le dépositaire, robinet qui goutte pour les frais, marathon pour la durée, pronostiqueur pour la gestion active, armoire pour l'enveloppe, loupe pour l'effet de levier) sont des illustrations, sans valeur statistique.
- « Plus de la moitié s'est envolée » (S19) : vrai pour −57,8 % (approximateur « plus de », valeur exacte à l'écran).
- « Si la plus grosse s’écroulait toute seule, vous perdriez cinquante-huit euros sur mille » (S07) : poids de NVIDIA 5,81 % (M3) sur 1 000 € = 58,1 € (V8), les autres entreprises supposées inchangées (« toute seule »). Repère à 58 sur le graphique.
- « Trente-quatre ans plus tard : un bébé né au sommet était devenu adulte » (S20) : 34 ans (K3, C4).
- Le multiple des ETF à effet de levier (×2, ×3) n'est pas dit : aucune source primaire lue ne le fixe ; la voix dit « comme une loupe ».



---

## 14. Version 4 du script (03/12/2026) — thèse « définition et application »

Nouvelle thèse demandée par l'utilisateur : *qu'est-ce qu'un ETF ? Définition, puis application (mode d'emploi pas à pas).* Les sources des §1 à §13 restent valables. Ce paragraphe ajoute ce que la v4 emploie en plus. Numérotation des segments : celle du `script.json` v4 corrigé (31 segments).

### 14.1 Thèse et angle (v4)

**Thèse.** Un ETF est une part d'une cagnotte (un fonds) qui recopie un classement d'entreprises, coté en Bourse. On s'en sert en quatre étapes : choisir l'enveloppe (compte-titres ou PEA), choisir l'ETF en lisant son nom, regarder les frais, passer l'ordre. Ensuite, il monte et chute avec la Bourse.

**Angle.** Partir des 100 € du spectateur (hook) et y revenir au payoff, sous forme de récapitulatif des quatre étapes. Images filées : part de pizza (action), hit-parade (indice), cagnotte et photocopie (fonds indiciel), coffre (dépositaire), armoire (enveloppe), étiquette (nom de l'ETF), robinet qui goutte (frais), loupe (levier).

**Ordre des actes.** Acte 1 : définition (S04–S10). Acte 2 : mode d'emploi (S11–S20). Acte 3 : après l'achat (S21–S26).

**Correction utilisateur (03/12/2026, 22 h) — lecture du nom d'un ETF.** Cinq morceaux, chacun avec exemples : émetteur (Amundi, BNP Paribas, iShares), indice (MSCI World, S&P 500, Nasdaq-100), cadre réglementaire (UCITS), devise (EUR, USD), capitalisant (Acc) ou distribuant (Dist). Traité en deux segments typographiques (S14, S15). Pour tenir la durée : coupes en S03 (« Alors on reprend tout depuis le début »), S10 (« Voilà pour la définition »), S11 (« Le même ETF peut aller dans l'un ou l'autre. Ce qui change, c'est l'impôt »), S12 (phrase finale raccourcie, détail passé à l'écran), S13 (« Bonne nouvelle »), S26 (exemple des ETF thématiques).

### 14.2 Données ajoutées

**E1 — Structure du nom d'un ETF (justETF)**
justETF Academy, « Comment déchiffrer facilement les noms d'ETF » (non daté ; consulté le 03/12/2026). Composants : émetteur (« iShares », « Xtrackers »), éventuelle sous-marque (« Core », « Prime »), indice, label réglementaire UCITS, classe de parts et distribution (« Dist/D/Dis » ; « C/Cap » ou « Acc »), devise, parfois domicile ou levier. Sur la devise : sans mention de couverture, elle « est généralement une référence à la devise de négociation de l'ETF » ; seule une mention « couvert » (hedged) protège du change.
→ https://www.justetf.com/fr/academy/comment-dechiffrer-facilement-les-noms-etf.html
À l'antenne (S14, S15) : les cinq morceaux ; « en général, la monnaie dans laquelle la part s'échange. Elle ne vous protège pas du dollar ». L'ordre des morceaux varie selon l'émetteur (encart S14).
⚠️ Simplification : les sous-marques, le domicile et les codes de classe de parts ne sont pas dits.

**I1 — S&P 500**
S&P Dow Jones Indices, brochure S&P 500 : « The index includes 500 leading companies spanning all sectors of the U.S. stock market », environ 80 % de la capitalisation boursière américaine.
→ https://www.spglobal.com/spdji/en/documents/additional-material/sp-500-brochure.pdf
À l'antenne (S14) : « cinq cents grandes entreprises américaines » (et non « les cinq cents plus grandes » : la sélection est faite par un comité).

**I2 — Nasdaq-100**
Nasdaq, page Nasdaq-100 : « 100 of the most innovative large cap companies listed on the Nasdaq Stock Market » ; secteurs non financiers ; technologie, santé, consommation, industrie.
→ https://www.nasdaq.com/solutions/global-indexes/nasdaq-100
À l'antenne (S14) : « cent grandes entreprises cotées au Nasdaq, surtout dans la technologie » ; encart « Hors banques ».

**O1 — Ordre à cours limité (AMF)**
AMF, « Choisir et passer un ordre de bourse : ce qu'il faut savoir », 22/12/2021. L'ordre à cours limité « permet d'acheter à un prix maximal » ; c'est « le type d'ordre le plus sécurisé ».
→ https://www.amf-france.org/fr/espace-epargnants/comprendre-les-marches-financiers/les-ordres-de-bourse/choisir-et-passer-un-ordre-de-bourse-ce-quil-faut-savoir
À l'antenne (S20) : « Le plus sûr, selon le gendarme de la Bourse : l'ordre à cours limité. Vous fixez le prix maximum que vous acceptez de payer. »

**O2 — Horaires d'Euronext Paris**
Séance continue du lundi au vendredi, de 9 h à 17 h 30 (horaires repris par Fortuneo, consulté le 03/12/2026).
→ https://www.fortuneo.fr/bourse/horaire-fermeture-marches
À l'antenne (S20).

**F1 bis — UCITS (OPCVM)**
Directive 2009/65/CE, dite OPCVM (« UCITS » en anglais) : cadre européen des fonds ouverts au public, avec règles de diversification (art. 52, voir F3) et garde des actifs par un dépositaire distinct (art. 22).
À l'antenne (S15) : « un label européen, avec des règles qui protègent l'épargnant ».

**D4 — Capitalisation et distribution** (§1, non utilisé en v1)
« Un ETF de distribution verse les dividendes ; un ETF de capitalisation les réinvestit automatiquement. » (AMF, fiche D1). À l'antenne (S15) : « Acc : […] réinvestis tout seuls. Dist : ils vous sont versés. »

**F2 — PEA** (§1) : S13 : « Et beaucoup d'ETF sur le monde y sont acceptés. »

**K7 — Levier** (§8) : S26 : « Le gendarme de la Bourse les juge très spéculatifs », reprise littérale.

**Données reprises sans changement** : M1 (S01, S05), M3 (S07), P1 et V10 (S02), T1 et T2 (S11–S13), C1 et V3 (S16), V2 (S17), S2 et V1 (S18), C5 bis (S19), M5 et V9 (S21), M4 et V5 (S22), K3 et C4 (S23), K4 (S24), M2 et V6 (S25), K6 (S26), ETFGI (S30).

### 14.3 Calculs ajoutés

```python
# V11 — parametres : 100 EUR repartis comme le MSCI World au 30/09/2026 (NVIDIA 5,81 %, Apple 5,41 %, Microsoft 4,00 %)
POIDS = {"nvidia": 5.81, "apple": 5.41, "microsoft": 4.00}
RESULTATS = {f"V11_{k}_exact": round(100 * v / 100, 2) for k, v in POIDS.items()}   # 5,81 ; 5,41 ; 4,00
RESULTATS.update({f"V11_{k}_dit": round(100 * v / 100) for k, v in POIDS.items()})  # 6 ; 5 ; 4 (arrondi usuel a l'euro)
print(RESULTATS)
```

```python
# V12 — parametres : AMF LOE 65, ordre de 100 EUR, tarifs au 15/01/2026 : banques de reseau (CTO) 5,58 %, courtiers en ligne 2,59 %, neo-courtiers 1,27 %
TAUX = {"banque": 5.58, "courtier_en_ligne": 2.59, "application": 1.27}
RESULTATS = {f"V12_{k}_eur": round(100 * t / 100, 1) for k, t in TAUX.items()}   # 5,6 ; 2,6 ; 1,3 (au dixieme d'euro)
print(RESULTATS)
```

### 14.4 Arrondis prononcés ajoutés

| Valeur exacte | Dit | Cas | Écran |
|---|---|---|---|
| 5,81 / 5,41 / 4,00 € (V11) | « six », « cinq », « quatre » | usuel (euro) | 6 / 5 / 4 € |
| 5,58 / 2,59 / 1,27 € (V12) | « cinq euros soixante », « deux euros soixante », « un euro trente » | usuel (dix centimes) | 5,6 / 2,6 / 1,3 € |
| 1 249 (M1) | « plus de mille » (hook, payoff) ; « mille deux cent quarante-neuf » (S05) | grossier, « plus de » / exact | 1 249 |
| 333,8 $ (V9) | « trois cent trente-quatre » | usuel | 334 $ (le départ 100 $ est un point nommé) |

### 14.5 Abscisse de S23 en années depuis le record (correction `make check`, 03/12/2026)

```python
# V13 - parametres : Nikkei 225, record le 29/12/1989 (1989,99 en annee decimale), plus bas en mars 2009 (2009,19),
# record retrouve le 22/02/2024 (2024,14) ; K3 et bloc des dates du §11
REC, BAS, RETOUR = 1989.99, 2009.19, 2024.14
RESULTATS = {"V13_bas_annees": round(BAS - REC, 2),        # 19,2 -> point -82 % de S23
             "V13_retour_annees": round(RETOUR - REC, 2)}  # 34,15 -> « trente-quatre ans plus tard »
print(RESULTATS)
```

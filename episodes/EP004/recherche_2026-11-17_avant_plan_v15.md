# EP004 — DCA vs lump sum : ce que disent vraiment les chiffres sur 20 ans · Recherche sourcée

Date de recherche : 3 novembre 2026. Chaîne : Clair net enrichi. Niveau : **expert**.
Règle appliquée : tout chiffre porte sa source et son millésime. Un chiffre non sourçable est supprimé, jamais approximé. Les calculs maison sont en §9, avec leur code autonome ; à l'antenne, ils sont attribués à « notre calcul » et étiquetés à l'écran (« Calcul Clair net enrichi, données Shiller »).
Méthode : quatre recherches parallèles (données chiffrées, cadre réglementaire et fiscal 2026, contre-arguments, traitement concurrent), plus un backtest maison sur les données de Shiller, recoupé par l'étude Fisher (AAII Journal, 2026) à moins de 3 points.
Vocabulaire : « placement d'un coup » = lump sum (LS) ; « étalement » = DCA d'une somme déjà disponible, en versements mensuels égaux.

---

## 1. Données de base du backtest

**D1 — Robert J. Shiller, données mensuelles du marché américain (S&P Composite), « Irrational Exuberance » / Online Data, Yale.**
Fichier utilisé : miroir `datasets/s-and-p-500` (data/data.csv), récupéré le 03/11/2026 — https://raw.githubusercontent.com/datasets/s-and-p-500/main/data/data.csv — md5 `47e8d3cc6ef0b3e22cbc3d55799514a7`. Copie conservée dans `episodes/EP004/donnees/shiller_sp500_mensuel.csv` (mêmes octets). Source originale : http://www.econ.yale.edu/~shiller/data.htm
Colonnes utilisées : prix (moyenne mensuelle des clôtures quotidiennes), dividende annualisé, CAPE (PE10).
**Limites, dites à l'antenne ou à l'écran** : données américaines en dollars (S05) ; prix moyens mensuels, qui lissent les points hauts et bas (non dit, sans effet sur l'ordre de grandeur, que les études publiées confirment §2) ; dividendes publiés jusqu'en juin 2023, d'où la dernière fenêtre de 20 ans démarrant en juin 2003 ; fenêtres glissantes mensuelles, donc fortement chevauchantes (dit pour le CAPE en S18).

---

## 2. Études publiées : placement d'un coup contre étalement

**F1 — Vanguard, « Dollar-cost averaging just means taking risk later », Shtekhman, Tasopoulos, Wimmer, juillet 2012.** Copie lue : https://militarymoneymanual.com/wp-content/uploads/2021/08/Dollar-Cost-Averaging-Just-Means-Taking-Risk-Later-Vanguard.pdf
Protocole : 1 M en devise locale ; étalement en 12 mensualités ; cash en attente au taux monétaire ; fenêtres glissantes de 10 ans ; rééquilibrage mensuel. États-Unis 1926-2011, Royaume-Uni 1976-2011, Australie 1984-2011.
- Portefeuille 60/40 : LS gagne **67 %** (États-Unis), 67 % (R.-U.), 66 % (Australie) ; « approximately two-thirds ». Écart moyen +2,3 % (États-Unis).
- 100 % actions : 66 / 68 / 62 %. 36 mois d'étalement (États-Unis) : environ 90 %.
- **F6 — Risque à court terme (États-Unis, 60/40, 1 021 périodes de 12 mois)** : LS en perte dans 229 périodes (**22,4 %**), perte moyenne 84 001 $ ; étalement en perte dans 180 périodes (**17,6 %**), perte moyenne 56 947 $. **Page 6 de l'étude** (section « Risk of loss and emotional considerations »), pour 1 000 000 $ placés ; relu le 16/11/2026 sur une seconde copie : https://static.twentyoverten.com/5980d16bbfb1c93238ad9c24/rJpQmY8o7/Dollar-Cost-Averaging-Just-Means-Taking-Risk-Later-Vanguard.pdf. La perte moyenne est celle des seules périodes en perte ; l'étude ne la donne pas en pourcentage et ne publie pas la distribution des résultats à un an.
À l'antenne (v2) : S16 (« vingt-deux », « dix-huit » ; « portefeuille mixte, actions et obligations, aux États-Unis » ; « moins profondément »). Le 67 % n'est plus cité.
⚠️ URL hébergée par un tiers ; contenu concordant avec toutes les citations de seconde main. À confirmer sur une URL Vanguard si elle redevient accessible.

**F7, F8 — Vanguard, « Cost averaging: Invest now or temporarily hold your cash? », Finlay & Zorn, février 2023.** https://corporate.vanguard.com/content/dam/corp/research/pdf/cost_averaging_invest_now_or_temporarily_hold_your_cash.pdf
Protocole : étalement sur 3 mois (cas de base), horizon 1 an glissant, cash à 0 % (cas de base).
- MSCI World, 100 % actions, 1976-2022 : LS gagne **68 %** ; 65 % si le cash rapporte le taux des T-bills.
- Annexe 1, **MSCI World en EUR, 1998-2022 : 66,4 %** (3 mois), 66,8 / 67,2 / 67,9 % (4, 5, 6 mois).
- 5e percentile, 100 % actions, 100 000 $ : étalement 85 906 $ contre 82 947 $ (LS). Écart médian +2,2 % pour LS.
À l'antenne (v2) : S06 (« soixante-six pour cent chez Vanguard, sur les actions mondiales, calculé en euros »). Les 68 → 65 % (cash rémunéré) sont cohérents avec notre B8 (non cités).

**F14 — Gregg S. Fisher, « Dollar-Cost Averaging Versus Lump-Sum Investing: Which Builds More Wealth? », AAII Journal, mars 2026.** https://www.aaii.com/journal/article/439013-dollar-cost-averaging-versus-lump-sum-investing-which-builds-more-wealth
Protocole : S&P 500 rendement total, 01/1926 – 09/2025, 1 M$, étalement en 12 mensualités, cash non rémunéré.
- Fenêtres de 20 ans : LS gagne 696 sur 958, soit **73 %** ; écart moyen +398 770 $ par million ; environ **0,22 % par an**.
À l'antenne (v2) : S06 (« soixante-treize pour cent de victoires sur vingt ans, dans une étude américaine de deux mille vingt-six »). Le 0,22 %/an n'est plus prononcé.

**F15 — Benjamin Felix, PWL Capital, « Dollar Cost Averaging vs. Lump Sum Investing », juin 2020.** https://pwlcapital.com/wp-content/uploads/2024/08/Dollar-Cost-Averaging-vs-Lump-Sum-Investing.pdf
Six marchés en USD, étalement 12 mois, cash au taux des T-bills 1 mois, fenêtres de 10 ans : LS gagne **64,89 %** en moyenne équipondérée (États-Unis 70,59 %, Allemagne 64,95 %, Japon 57,53 %) ; +0,38 %/an. Au 95e percentile du CAPE : 63,70 %. Après une baisse de 20 % ou plus : 53,66 %.
Non cité dans le script v2.

Autres sources concordantes, non citées : Northwestern Mutual (2025, ≈ 75 %), Williams & Bacon (1993, « nearly two-thirds »), Of Dollars And Data (2019, 2023), Morningstar (Kowara & Kaplan, résumé 2019), Lombard Odier (2025, 61 % sur 3 mois, MSCI ACWI).

**Littérature théorique** (non chiffrée à l'antenne) : Constantinides (1979, *JFQA* 14(2), 443-450) — le DCA est dominé ; Knight & Mandell (1992/93, *Financial Services Review* 2(1)) ; Milevsky & Posner (2003) ; Hayley (2010, City University) — l'argument du « prix moyen » repose sur une comparaison trompeuse ; Brennan, Li & Torous (2005, *Review of Finance* 9(4)) — contre-point sur titres individuels ; Cho & Kuvvet (2015, *JFP* 28(10)) — arbitrage rendement / risque.

---

## 3. Comportement

**C8 — Kahneman & Tversky, « Prospect Theory », *Econometrica* 47(2), 1979.** Aversion aux pertes. Non cité nommément.
**C9 — Statman, « A Behavioral Framework for Dollar-Cost Averaging », *Journal of Portfolio Management* 22, 1995** (vérifié par bibliographie secondaire) : le DCA réduit le regret en réduisant le sentiment de responsabilité. À l'antenne : idée d'« assurance contre le regret » (S22), sans nommer l'auteur.
**C10 — Morningstar, *Mind the Gap 2026*, J. Ptak, août 2026.** https://www.morningstar.com/content/cs-assets/v3/assets/blt9415ea4cc4157833/blt852a4301adc2f5db/6a7373d51f7b5ae2da78e1e8/US_Mind_the_Gap_2026.pdf
Dix ans au 31/12/2025, fonds et ETF américains : rendement pondéré par les flux **8,7 %/an** contre 9,9 % pour les fonds, écart **1,2 point/an** ; fonds indiciels actions US : **0,1 point**. Morningstar précise que l'écart ne traduit pas forcément de mauvaises décisions.
À l'antenne (v2) : S17, nuance comprise (« pas toujours d'erreurs »). Hayley (*JFQA* 49(1), 2014) attribue l'écart surtout à un effet rétrospectif : non cité, mais cohérent avec la nuance.

---

## 4. Cadre français, millésime 2026

**R2 — PEA : la date d'ouverture est celle du premier versement.** BOFiP BOI-RPPM-RCM-40-50-10 (30/07/2024), § 100 — https://bofip.impots.gouv.fr/doctrine/pgp/1415-PGP ; service-public F2385 (vérifiée le 22/05/2026). Conséquence (raisonnement, non citation) : dans un PEA ouvert, étaler les versements suivants ne retarde pas l'antériorité fiscale. À l'antenne : S20 (« le compteur des cinq ans démarre au premier versement »).
**R1 — PEA : plafond 150 000 € de versements** (F2385). Non cité.
**R3, R4 — Prélèvements sociaux 2026 : 18,6 %** (CSG 10,6 %, LFSS 2026, loi n° 2025-1403, art. 12) ; impots.gouv.fr, « Les revenus mobiliers » (modifiée le 08/04/2026). PEA après 5 ans : gains exonérés d'IR, soumis aux prélèvements sociaux (F2385). Assurance-vie : 17,2 % maintenu.
**R5 — PFU 2026 : 31,4 %** (12,8 % + 18,6 %), impots.gouv.fr, « J'ai des valeurs mobilières, comment sont-elles imposées ? » (modifiée le 20/03/2026).
À l'antenne (v2) : S24 (« dix-huit virgule six pour cent sur un PEA de plus de cinq ans. Trente et un virgule quatre sur un compte-titres »). ⚠️ PLFSS 2027 en discussion (amendements à 32,8 %, rien d'adopté au 03/11/2026) : millésime 2026 implicite, à revérifier si la publication glisse après le vote.
**R7, R8 — Assurance-vie, option « investissement progressif »** : arbitrages programmés du fonds euros vers des unités de compte. Exemples de documentation contractuelle : formulaire Suravenir / Fortuneo Vie réf. 3438-14 (06/2024), option gratuite — https://www.fortuneo.fr/files/option-dynamisation-progressive.pdf ; page SG (10/09/2021). À l'antenne : S20, « certains contrats », **aucun assureur nommé**.
**R12 — BCE, taux de la facilité de dépôt 2,50 % depuis le 16/09/2026** (Banque de France, « Policy rates » ; statu quo du 29/10/2026 confirmé par la presse seulement). À l'antenne (v2) : S18, comme ordre de grandeur de l'hypothèse d'attente rémunérée à 2,5 %.
**R10 — Livret A 1,7 % depuis le 01/08/2026** (service-public A15818). **R13 — €STR 2,441 % au 26/10/2026** (BCE). Non cités.
**R17 — AMF, guide « Pourquoi et comment investir en direct en actions cotées ? »**, p. 5 : investir régulièrement permet de « lisser l'impact des variations de cours ». https://www.amf-france.org/sites/institutionnel/files/contenu_simple/guide/guide_pedagogique/Pourquoi%20et%20comment%20investir%20en%20direct%20en%20actions%20cotees%20.pdf
Non cité dans le script v2 (retiré : le guide parle d'épargne régulière, pas d'une somme disponible). ⚠️ Aucune page AMF ne compare placement d'un coup et étalement (NV1).
**E1 — AMF, Lettre de l'Observatoire de l'épargne n° 65, avril 2026 (données 2025) : frais totaux moyens des ETF actions 0,33 %.** https://www.amf-france.org/sites/institutionnel/files/private/2026-04/loe-65_1.pdf (déjà vérifié pour l'EP003, §6 C1). À l'antenne (v2) : S12 (« zéro virgule trois »).
**R20 — Inflation : IPC +3,4 % sur un an en octobre 2026 (provisoire)**, INSEE IR n° 266. Non cité.

---

## 5. Contre-arguments retenus et traitement à l'antenne

1. **L'étalement gagne trois fois sur dix, parfois gros** (B7, B3) → S13, S14 : 1929, 2000, du pire au meilleur cas.
2. **Il réduit les pertes à court terme** (F6) → S16.
3. **Le coût comportemental** (C10, C9) → S17, avec la nuance de Morningstar et l'écart quasi nul des fonds indiciels.
4. **Une attente rémunérée réduit la prime** (B8 ; F7 : 68 → 65 %) → S18.
5. **Bourse chère** (B9 ; Luskin, *JFP* janv. 2017 : le DCA gagne nettement quand le CAPE est extrême, mais sur un étalement de 15 ans et un échantillon minuscule ; PWL 63,70 %) → S19, avec la limite statistique.
6. **La durée d'étalement change tout** (B10 ; F1 : ≈ 90 % sur 36 mois) → S08.
7. **Somme disponible ou épargne courante** (Vanguard 2023 ; Dunham & Friesen 2011) → S03.
Écartés : value averaging (Edleson ; critique de Hayley 2014) — hors périmètre, matière d'un éventuel épisode ; Japon (prix seul, déjà traité en EP003) ; MSCI World EUR depuis 2000 (pas de série officielle accessible).

---

## 6. Traitement concurrent (veille du 03/11/2026)

Angles saturés en français : « le lump sum gagne 2 fois sur 3 (Vanguard) », souvent sans protocole ; « le DCA lisse le prix » ; polémique « arnaque du DCA sur ETF » (ETF contre stock picking, hors sujet). Plus de la moitié des contenus confondent somme disponible et épargne mensuelle. Concurrent le plus solide : Épargnant 3.0 (« DCA ou lump sum : ce que disent vraiment les données », mis à jour le 10/09/2026) — assurance contre le regret, cash rémunéré, sans backtest à 20 ans.
**Angles libres retenus** : (a) l'écart relatif se fige à la fin de l'étalement et se recopie ensuite à l'identique ; (c) coût ≈ temps moyen hors du marché × rendement ; (d) l'assurance chiffrée (prime, sinistre, distribution).
⚠️ Le titre de l'épisode reprend la formule « ce que disent vraiment » d'Épargnant 3.0 : le titre principal retenu est différent (voir `script.json`).

---

## 7. Règles de communication appliquées

- Aucune recommandation : le script ne dit jamais quoi faire ; il chiffre un arbitrage (« reste à savoir ce que vaut, pour vous, le regret évité »).
- Performances passées : bandeau « Performances passées : pas un indicateur fiable des résultats futurs » (overlay `bas`) sur chaque segment qui chiffre l'historique ; phrase complète dans la description.
- Mention légale en S23 seulement.
- Aucun produit, assureur ni courtier nommé. Les études sont nommées (Vanguard, PWL Capital, Morningstar, AAII Journal) comme sources, sans recommandation.

---

## 8. Non vérifié — rien de ce qui suit n'entre dans le script

NV1 Aucune page AMF comparant les deux approches. NV2 Taux de 18,6 % sur l'ensemble du gain d'un PEA ancien (règle transitoire non tranchée). NV3 Fonds euros 2025 à 2,63 % (PDF ACPR non lu). NV4 Statu quo BCE du 29/10/2026 (presse seulement). NV5 Article L136-8 CSS non lu sur Légifrance. NV6 Grille Trade Republic. NV7 Rozeff 1994, Statman 1995 (texte original non lu). NV8 Northwestern Mutual « 2016 » introuvable ; « Vanguard 2016 » probablement une confusion. NV9 MSCI World net EUR sur 20 ans : aucune fiche officielle ne le publie.

---

## 9. Calculs maison (tous recalculables)

**Convention.** S&P Composite de Shiller ; rendement total du mois i → i+1 = (P[i+1] + D[i]/12) / P[i] ; placement d'un coup = 100 % investi au début du mois de départ ; étalement = 1/N investi au début de chacun des N premiers mois, le reste en cash au taux annuel `cash` (0 % par défaut) composé mensuellement ; horizon 240 mois ; une fenêtre par mois de départ, de janvier 1871 à juin 2003 (1 590 fenêtres). Écart = valeur finale du placement d'un coup / valeur finale de l'étalement − 1 (positif = avance du placement d'un coup). Percentiles : rang ⌊q·n⌋ de la liste triée (base 0).

**Propriété exploitée (B4).** Après le N-ième mois, les deux portefeuilles sont investis à 100 % dans le même actif : ils sont multipliés par les mêmes rendements, donc leur rapport ne change plus. L'écart relatif à 20 ans est identique, au calcul près, à celui de la fin du 12e mois (écart maximal mesuré : 2 × 10⁻¹⁵).

### Bloc B — backtest (à exécuter depuis la racine du projet)

```python
# B — Backtest placement d'un coup (LS) contre etalement (DCA), donnees Shiller.
# Parametres : S&P Composite (Shiller), prix moyens mensuels, dividendes reinvestis chaque mois ;
# LS = 100 % investi au debut du mois t ; DCA = 1/N investi au debut des mois t .. t+N-1 ;
# argent en attente remunere au taux annuel CASH (0 % par defaut), compose mensuellement ;
# horizon H = 240 mois (20 ans) ; fenetres glissantes mensuelles, toutes celles qui tiennent
# dans les donnees de dividendes (dernier dividende publie : juin 2023).
# Ecart = valeur LS / valeur DCA - 1 a l'horizon (positif = avance du placement d'un coup).
import csv, hashlib, io, math, statistics as st, os, urllib.request
URL = "https://raw.githubusercontent.com/datasets/s-and-p-500/main/data/data.csv"
MD5 = "47e8d3cc6ef0b3e22cbc3d55799514a7"
CANDIDATS = ["episodes/EP004/donnees/shiller_sp500_mensuel.csv", "donnees/shiller_sp500_mensuel.csv"]
LOCAL = next((c for c in CANDIDATS if os.path.exists(c)), None)
raw = open(LOCAL, "rb").read() if LOCAL else urllib.request.urlopen(URL).read()
assert hashlib.md5(raw).hexdigest() == MD5, "fichier de donnees different de celui du calcul"
rows = list(csv.DictReader(io.StringIO(raw.decode("utf-8"))))
P = [float(r["SP500"]) for r in rows]; D = [float(r["Dividend"]) for r in rows]
CAPE = [float(r["PE10"]) for r in rows]; DATES = [r["Date"][:7] for r in rows]
DERNIER = max(i for i, d in enumerate(D) if d > 0)            # index de juin 2023
R = [(P[i + 1] + D[i] / 12) / P[i] for i in range(DERNIER)]  # rendement total du mois i -> i+1

def chemins(t, N=12, H=240, cash=0.0):
    rc = (1 + cash) ** (1 / 12); ls = 1.0; inv = 0.0; c = 1.0; out = []
    for k in range(H):
        if k < N: inv += 1 / N; c -= 1 / N
        ls *= R[t + k]; inv *= R[t + k]; c *= rc
        out.append((ls, inv + c))
    return out

def ecarts(N=12, H=240, cash=0.0):
    res = []
    for t in range(len(R) - H + 1):
        ls, dca = chemins(t, N, H, cash)[-1]
        res.append((DATES[t], ls / dca - 1))
    return res

def pct(x): return round(100 * x, 2)
RES = {}
E = ecarts(); G = [x for _, x in E]; n = len(G); Q = sorted(G)
RES["B1_fenetres"] = n; RES["B1_premiere"] = E[0][0]; RES["B1_derniere"] = E[-1][0]
RES["B1_victoires_LS"] = sum(1 for x in G if x > 0)
RES["B1_victoires_DCA"] = n - RES["B1_victoires_LS"]
RES["B1_taux_LS_pct"] = pct(RES["B1_victoires_LS"] / n)
RES["B1_ecart_moyen_pct"] = pct(st.mean(G)); RES["B1_ecart_median_pct"] = pct(st.median(G))
RES["B1_ecart_annualise_pt"] = round(100 * ((1 + st.mean(G)) ** (1 / 20) - 1), 3)
RES["B2_gain_moyen_quand_LS_gagne_pct"] = pct(st.mean([x for x in G if x > 0]))
RES["B2_gain_moyen_quand_DCA_gagne_pct"] = pct(-st.mean([x for x in G if x <= 0]))
RES["B3_p5_pct"] = pct(Q[int(0.05 * n)]); RES["B3_p95_pct"] = pct(Q[int(0.95 * n)])  # rang floor(q*n), base 0
# B4 — invariance de l'horizon : meme ecart moyen a 12, 120 et 240 mois sur les memes fenetres
for H in (12, 120):
    g = [chemins(t, 12, H)[-1] for t in range(n)]
    RES[f"B4_ecart_moyen_{H}mois_pct"] = pct(st.mean(a / b - 1 for a, b in g))
RES["B4_ecart_moyen_240mois_pct"] = RES["B1_ecart_moyen_pct"]
RES["B4_ecart_max_entre_12_et_240_mois"] = max(abs(chemins(t,12,12)[-1][0]/chemins(t,12,12)[-1][1] - chemins(t,12,240)[-1][0]/chemins(t,12,240)[-1][1]) for t in range(0, n, 37))
# B5 — fenetre mediane : septembre 1964, base 100, points annuels
t = DATES.index("1964-09"); ch = chemins(t)
RES["B5_ecart_fenetre_pct"] = pct(dict(E)["1964-09"])
RES["B5_LS_annuel"] = [round(100 * ch[12 * a - 1][0], 2) for a in range(1, 21)]
RES["B5_DCA_annuel"] = [round(100 * ch[12 * a - 1][1], 2) for a in range(1, 21)]
RES["B5_ecart_dollars_1an"] = round(RES["B5_LS_annuel"][0] - RES["B5_DCA_annuel"][0], 2)
RES["B5_ecart_dollars_20ans"] = round(RES["B5_LS_annuel"][19] - RES["B5_DCA_annuel"][19], 2)
# B6 — rendement annuel geometrique du marche sur toute la serie, et estimation du cout
geo = math.prod(R) ** (12 / len(R)) - 1
RES["B6_rendement_geo_pct"] = pct(geo)
RES["B6_attente_moyenne_mois"] = sum(range(12)) / 12                   # 5,5 mois
RES["B6_cout_estime_pct"] = pct((1 + geo) ** (RES["B6_attente_moyenne_mois"] / 12) - 1)
# B7 — fenetres remarquables (avance de l'etalement = -ecart)
for d in ("1929-09", "1987-08", "2000-03"):
    RES[f"B7_avance_DCA_{d}_pct"] = pct(-dict(E)[d])
t0 = DATES.index("2000-03")
RES["B7_2000_prix_depart"] = round(P[t0], 2); RES["B7_2000_prix_mois12"] = round(P[t0 + 12], 2)
RES["B7_2000_prix_min_2000_2003"] = round(min(P[t0:t0 + 37]), 2)
RES["B7_2000_part_baisse_apres_mois12_pct"] = pct((P[t0 + 12] - min(P[t0:t0 + 37])) / (P[t0] - min(P[t0:t0 + 37])))
# B8 — cash remunere a 2,5 %/an
E25 = [x for _, x in ecarts(cash=0.025)]
RES["B8_taux_LS_cash25_pct"] = pct(sum(1 for x in E25 if x > 0) / len(E25))
RES["B8_ecart_moyen_cash25_pct"] = pct(st.mean(E25))
# B9 — CAPE de depart (fenetres ou le CAPE est publie)
for nom, lo, hi in (("sous15", 0, 15), ("au_dessus_25", 25, 1e9)):
    s = [x for (d, x) in E if lo <= CAPE[DATES.index(d)] < hi and CAPE[DATES.index(d)] > 0]
    RES[f"B9_CAPE_{nom}_n"] = len(s); RES[f"B9_CAPE_{nom}_taux_LS_pct"] = pct(sum(1 for x in s if x > 0) / len(s))
# B10 — duree d'etalement
for N in (6, 12, 24, 36):
    g = [x for _, x in ecarts(N=N)]
    RES[f"B10_{N}mois_ecart_moyen_pct"] = pct(st.mean(g)); RES[f"B10_{N}mois_taux_LS_pct"] = pct(sum(1 for x in g if x > 0) / len(g))
# B6b — attente moyenne pour un etalement sur 36 mois
RES["B6b_attente_moyenne_36mois_mois"] = sum(range(36)) / 36                 # 17,5 mois
# B11 — frais d'entree equivalents : frais f preleves une fois au depart sur LS qui egalisent l'ecart moyen
RES["B11_frais_entree_equivalents_pct"] = pct(1 - 1 / (1 + st.mean(G)))
# B12 — profondeur de l'historique (annees de donnees de dividendes)
RES["B12_annees_historique"] = int(DATES[DERNIER][:4]) - int(DATES[0][:4])
for k, v in RES.items(): print(k, v)
```

### Résultats (exécution du 03/11/2026, complétée le 08/11/2026 pour le script v2)

| Clé | Valeur | Prononcé / affiché (script v3) |
|---|---|---|
| B1 fenêtres / victoires LS / victoires étalement | 1 590 / 1 118 / 472 | « près de mille six cents périodes » (S05) ; 1 590 à l'écran |
| B1 taux de victoire LS | 70,31 % | « sept fois sur dix » (S01, S05, S21), 70 à l'écran ; étalement « trois fois sur dix », 30 |
| B1 écart moyen / médian | 4,24 % / 4,35 % | « quatre virgule deux » (S11, S18) ; « environ quatre » (S07, S16) ; « quatre points » (S14, médiane) |
| B1 écart annualisé sur 20 ans | 0,208 point/an | « environ zéro virgule deux pour cent de rendement » par an (S12, S22) |
| B3 5e / 95e centile | −11,36 % / +18,79 % | S14 : « plus de onze pour cent », « près de dix-neuf pour cent » ; écran −11 / 19 |
| B4 écart moyen à 12 / 120 / 240 mois | 4,24 / 4,24 / 4,24 % | S11 |
| B5 période médiane 09/1964, base 100 | 1 an : 110,35 / 105,76 ; 20 ans : 441,04 / 422,66 ; écart 4,35 % ; écart en dollars à 20 ans 18,38 $ | S10 : 110 / 106 / 441 / 423 ; « environ quatre pour cent » ; encart « Écart à 20 ans : 18 $ » (12/11/2026), sur « L'écart en dollars » |
| B6 attente moyenne (12 mois) ; coût estimé | 5,5 mois ; 4,10 % | S07 : « cinq mois et demi », « environ quatre » |
| B6b attente moyenne (36 mois) | 17,5 mois | non prononcé en v3 |
| B7 avance de l'étalement | 1929-09 : 24,40 % ; 2000-03 : 1,71 % ; 57,6 % de la baisse 2000-2002 après le 12e mois | S13 : « vingt-quatre », « un virgule sept », « plus de la moitié » |
| B8 attente rémunérée à 2,5 % | 68,93 % de victoires ; écart moyen 3,84 % | S18 : « trois virgule huit », « sept fois sur dix » |
| B9 CAPE ≥ 25 / < 15 | 61,54 % (91 fenêtres) / 74,96 % (687) | S19 (v3) : « plus de six fois sur dix », « trois fois sur quatre », « rares » ; écran 62 / 75 |
| B10 écart moyen selon la durée | 6 mois 1,88 % ; 12 : 4,24 % ; 24 : 9,06 % ; 36 : 13,91 % | S08 : « environ deux », quatre, neuf, quatorze |
| B11 frais d'entrée équivalents | 4,07 % | S12 : « frais d'entrée d'environ quatre pour cent, une seule fois » |
| B12 profondeur de l'historique | 152 ans (1871-2023) | S01 : « plus de cent cinquante ans » |

Valeurs portées à l'écran par S04 (protocole) : 1/12 = 8,33 % ; 50 % au 6e mois ; 100 % au 12e. Montant de 10 000 € (S01, S21) : exemple, sans incidence sur des résultats exprimés en pourcentage.
Non prononcés dans le script v2 (retirés pour alléger) : B2 (gain moyen du gagnant), 1987-08, rendement géométrique 9,16 %.

**Recoupement externe.** Fisher (AAII, 2026) : 73 % et ≈ 0,22 %/an sur 958 fenêtres de 20 ans (1926-2025) ; notre calcul : 70,3 % et 0,21 point/an sur 1 590 fenêtres (1871-2003). Écart de 2,7 points sur le taux de victoire, cohérent avec des périodes et des données (prix moyens mensuels) différentes.

### Bloc V — contrôle 6b (recalcul de chaque valeur annoncée)

```python
# V — Controle 6b : chaque valeur calculee prononcee ou affichee, recalculee et comparee a l'arrondi annonce.
# A executer a la suite du bloc B (utilise RES). Script v3 (08/11/2026).
ANNONCES = [  # (cle, valeur prononcee/affichee, decimales de l'arrondi, segment)
 ("B1_taux_LS_pct", 70, -1, "S01 S05 S21 « sept fois sur dix » ; 70 a l'ecran"),
 ("B1_fenetres", 1600, -2, "S05 « pres de mille six cents »"),
 ("B1_ecart_moyen_pct", 4.2, 1, "S11 S18"), ("B1_ecart_moyen_pct", 4, 0, "S07 S12 S16 « environ quatre »"),
 ("B1_ecart_annualise_pt", 0.2, 1, "S12 S22"),
 ("B3_p5_pct", -11, 0, "S14 « plus de onze points »"), ("B1_ecart_median_pct", 4, 0, "S14 « quatre points »"),
 ("B3_p95_pct", 19, 0, "S14 « pres de dix-neuf »"),
 ("B4_ecart_moyen_12mois_pct", 4.2, 1, "S11"), ("B4_ecart_moyen_120mois_pct", 4.2, 1, "S11"),
 ("B5_ecart_fenetre_pct", 4, 0, "S10 « environ quatre pour cent »"),
 ("B6_attente_moyenne_mois", 5.5, 1, "S07"), ("B6_cout_estime_pct", 4, 0, "S07 « environ quatre »"),
 ("B7_avance_DCA_1929-09_pct", 24, 0, "S13"), ("B7_avance_DCA_2000-03_pct", 1.7, 1, "S13"),
 ("B8_ecart_moyen_cash25_pct", 3.8, 1, "S18"), ("B8_taux_LS_cash25_pct", 70, -1, "S18 « sept fois sur dix »"),
 ("B9_CAPE_au_dessus_25_taux_LS_pct", 62, 0, "S19 ecran ; voix « plus de six fois sur dix »"), ("B9_CAPE_sous15_taux_LS_pct", 75, 0, "S19 « trois fois sur quatre »"),
 ("B10_6mois_ecart_moyen_pct", 2, 0, "S08"), ("B10_12mois_ecart_moyen_pct", 4, 0, "S08"),
 ("B10_24mois_ecart_moyen_pct", 9, 0, "S08"), ("B10_36mois_ecart_moyen_pct", 14, 0, "S08"),
 ("B11_frais_entree_equivalents_pct", 4, 0, "S12 « environ quatre pour cent »"),
]
ECARTS = [(c, RES[c], a, s) for c, a, p, s in ANNONCES if round(RES[c], p) != a]
for a, (ls, dca) in {1: (110, 106), 20: (441, 423)}.items():          # S10, arrondis a l'unite
    if round(RES["B5_LS_annuel"][a - 1]) != ls or round(RES["B5_DCA_annuel"][a - 1]) != dca:
        ECARTS.append((f"B5_annee_{a}", RES["B5_LS_annuel"][a - 1], ls, "S10"))
if round(RES["B5_ecart_dollars_20ans"]) != 18 or 441 - 423 != 18: ECARTS.append(("B5_ecart_dollars_20ans", RES["B5_ecart_dollars_20ans"], 18, "S10 encart"))
if not RES["B3_p5_pct"] < -11: ECARTS.append(("B3_p5_plus_de_onze", RES["B3_p5_pct"], "< -11", "S14"))
if not RES["B7_2000_part_baisse_apres_mois12_pct"] > 50: ECARTS.append(("B7_moitie", RES["B7_2000_part_baisse_apres_mois12_pct"], "> 50", "S13"))
if not RES["B9_CAPE_au_dessus_25_taux_LS_pct"] > 60: ECARTS.append(("B9_plus_de_six", RES["B9_CAPE_au_dessus_25_taux_LS_pct"], "> 60", "S19"))
if not RES["B12_annees_historique"] > 150: ECARTS.append(("B12", RES["B12_annees_historique"], "> 150", "S01"))
if not RES["B9_CAPE_au_dessus_25_n"] < 0.1 * RES["B1_fenetres"]: ECARTS.append(("B9_rares", RES["B9_CAPE_au_dessus_25_n"], "rares", "S19"))
print("ECARTS :", ECARTS or "aucun")
```

Résultat de l'exécution du 08/11/2026 (script v3) : « ECARTS : aucun ».

### Bloc P — plan visuel v4 (14/11/2026) : chiffres portés à l'écran

Les familles Grille, Distribution et Comparaison du catalogue (md5 367d600b, puis 57631cec le 15/11/2026) affichent des chiffres que la voix ne dit pas tous. Le moteur ne calcule rien : chaque valeur ci-dessous est recalculée ici à partir du bloc B, puis comparée à la valeur écrite dans `script.json`.

```python
# P — Plan visuel v4 (14/11/2026). A executer a la suite des blocs B et V (utilise RES, G, n, st).
P4 = {}
# S05, S21 : Grille de 10 ; S14 : part sous zero. Valeurs exactes au dixieme (la voix dit une fraction).
P4["part_LS_pct"] = round(100 * RES["B1_victoires_LS"] / n, 1)            # 70,3 -> 7 cases sur 10
P4["part_etalement_pct"] = round(100 * RES["B1_victoires_DCA"] / n, 1)     # 29,7 (472/1590) -> 3 cases
# S14 : Distribution des 1 590 ecarts (en %), classes de 5 points a partir de -45
DEBUT, PAS, NB = -45, 5, 20
eff = [0] * NB
for x in G: eff[int((100 * x - DEBUT) // PAS)] += 1
P4["S14_effectifs"] = eff; P4["S14_total"] = sum(eff)
P4["S14_sous_zero"] = sum(1 for x in G if x < 0)
P4["S14_mediane"] = round(RES["B1_ecart_median_pct"])                      # 4,35 -> 4, dit « quatre pour cent »
P4["S14_p5_pct"] = round(RES["B3_p5_pct"], 1)                              # -11,4 (voix « plus de onze »)
P4["S14_p95_pct"] = round(RES["B3_p95_pct"])                               # 19 (voix « pres de dix-neuf »)
# S12 (v4b, 15/11/2026) : Comparaison 0,2 (B1 annualise, manque a gagner) contre 0,3 (AMF E1, 0,33 %) ; plus de base 100.
P4["S12_cout_annuel_pt"] = round(RES["B1_ecart_annualise_pt"], 1)          # 0,208 -> 0,2
# S07, S22 (v4c, 16/11/2026) : Comparaison ; « tout d'un coup » est la reference de l'ecart, donc 0 par definition (non dit a la voix).
P4["S07_jauges"] = [0, round(RES["B1_ecart_moyen_pct"])]                  # [0, 4] : « ça coûte environ quatre pour cent »
P4["S22_jauges"] = [0, round(RES["B1_ecart_annualise_pt"], 1)]           # [0, 0,2] : « environ zéro virgule deux »
# S18 : part du cout remboursee par une attente remuneree a 2,5 %
P4["S18_rembourse_pt"] = round(RES["B1_ecart_moyen_pct"] - RES["B8_ecart_moyen_cash25_pct"], 1)   # 0,4
P4["S18_victoires_pct"] = round(RES["B8_taux_LS_cash25_pct"], 1)          # 68,9
# S19 : Grille de 20
P4["S19_cher_pct"] = round(RES["B9_CAPE_au_dessus_25_taux_LS_pct"], 1)    # 61,5
P4["S19_bon_marche_pct"] = round(RES["B9_CAPE_sous15_taux_LS_pct"], 1)    # 75,0
P4["S19_cases"] = [round(P4["S19_cher_pct"] * 20 / 100), round(P4["S19_bon_marche_pct"] * 20 / 100)]
ECRIT = {  # valeurs ecrites dans script.json (plan v4)
 "part_LS_pct": 70.3, "part_etalement_pct": 29.7,
 "S14_effectifs": [1, 1, 3, 7, 8, 23, 62, 142, 225, 377, 322, 221, 145, 39, 6, 3, 0, 1, 3, 1],
 "S14_total": 1590, "S14_sous_zero": 472, "S14_mediane": 4, "S14_p5_pct": -11.4, "S14_p95_pct": 19,
 "S12_cout_annuel_pt": 0.2,
 "S07_jauges": [0, 4], "S22_jauges": [0, 0.2],
 "S18_rembourse_pt": 0.4, "S18_victoires_pct": 68.9,
 "S19_cher_pct": 61.5, "S19_bon_marche_pct": 75.0, "S19_cases": [12, 15],
}
ECARTS_P = [(k, P4[k], v) for k, v in ECRIT.items() if P4[k] != v]
print("ECARTS P :", ECARTS_P or "aucun")
```

Chiffres publiés repris tels quels (sources au § des études externes) : S06, 73 % (Fisher, AAII Journal, 2026) et 66 % (Vanguard, 2023, actions mondiales en euros) ; S16, 22 % et 18 % de pertes à un an (Vanguard, 2012) ; S17, 1,2 % et 0,1 % par an (Morningstar, Mind the Gap 2026).

---

### Bloc Q — plans visuels v6 et v7 (16/11/2026) : données des plans à deux temps et des encarts ajoutés

Données nouvelles des plans S05 b, S07 a et des encarts de S18, S19 et S24. Calculées à partir du bloc B (mêmes données Shiller, même fichier, même empreinte), puis comparées à ce qu'écrit `script.json`.

```python
# Q — Plan visuel v6 (16/11/2026). A executer a la suite des blocs B, V et P (utilise R, DATES, CAPE, RES, geo).
import json as _json, os as _os
Q4 = {}
# S05 b : indice de la Bourse americaine, dividendes reinvestis (S&P Composite, Shiller), 1 $ en janvier 1871 ;
# une valeur par an (janvier). Le dernier mois calculable est juin 2023 (dernier dividende publie).
idx = [1.0]
for r in R: idx.append(idx[-1] * r)
Q4["S05b_indice_janvier"] = [[int(DATES[i][:4]), round(idx[i], 2) if idx[i] < 100 else round(idx[i])]
                             for i in range(len(idx)) if DATES[i].endswith("-01")]   # 1871 : 1 ; 1891 : 3,34 ; 2023 : 574 534
Q4["S05b_fin"] = [DATES[len(idx) - 1], round(idx[-1])]                     # ['2023-06', 634681]
# S07 a : modele, la Bourse monte au rendement geometrique moyen de toute la serie (B6, 9,16 % par an), mois par mois ;
# tout d'un coup : 100 investis au mois 0 ; etale : 100/12 investis au debut de chaque mois, le reste attend a 0 %.
gm = (1 + geo) ** (1 / 12)
ls = [100 * gm ** m for m in range(1, 13)]
dca = [sum(100 / 12 * gm ** (m - i) for i in range(m)) + 100 / 12 * (12 - m) for m in range(1, 13)]
Q4["S07a_mois"] = [[m, round(ls[m - 1], 2), round(dca[m - 1], 2)] for m in range(1, 13)]
Q4["S07a_cout_modele_pct"] = round(100 * (ls[-1] / dca[-1] - 1), 2)        # coherence avec « environ quatre »
# Plan v9 (17/11/2026) : S07 a affiche le gain en % depuis le depart (valeur - 100, pour 100 places), origine [0, 0] :
# tout investi, 0,73 % apres 1 mois et 9,16 % apres 12 ; etale, 0,06 % et 4,90 %.
Q4["S07a_gain_pct"] = [[m, round(ls[m - 1] - 100, 2), round(dca[m - 1] - 100, 2)] for m in range(1, 13)]
Q4["S07a_gain_12mois_pct"] = Q4["S07a_gain_pct"][-1][1:]                    # [9.16, 4.9] ; 9,16 = rendement annuel du modele (B6)
# Plan v10 (17/11/2026) : S10 a, la premiere annee mois par mois du cas reel de septembre 1964 (fenetre mediane, B5).
# Source : memes donnees Shiller que le bloc B (meme fichier, meme empreinte), fonction chemins() du bloc B, base 100 :
# valeur a la fin de chaque mois de 100 $ places d'un coup, et de 100 $ etales en 12 versements egaux de debut de mois (attente a 0 %).
# Le mois 12 est ecrit comme la voix le dit, a l'unite : 110 (110,35) et 106 (105,76), comme dans les points annuels de B5.
_ch64 = chemins(DATES.index("1964-09"))
Q4["S10a_mois_exact"] = [[m, round(100 * _ch64[m - 1][0], 2), round(100 * _ch64[m - 1][1], 2)] for m in range(1, 13)]
Q4["S10a_mois"] = [l if l[0] < 12 else [12, round(l[1]), round(l[2])] for l in Q4["S10a_mois_exact"]]
Q4["S10a_ecart_1an_dits"] = Q4["S10a_mois"][-1][1] - Q4["S10a_mois"][-1][2]   # 110 - 106 = 4 (exact : 4,59), meme convention que les 18 $ a 20 ans
# S18 : frequence exacte de victoire de « tout d'un coup » quand l'attente rapporte 2,5 % (B8)
Q4["S18_victoires_txt"] = f"{RES['B8_taux_LS_cash25_pct']:.1f}".replace(".", ",") + " %"
# S19 : nombre d'essais a CAPE >= 25, et nombre d'essais ou le CAPE est publie (B9 ne compte que ceux-la)
Q4["S19_n_cher"] = RES["B9_CAPE_au_dessus_25_n"]
Q4["S19_n_cape"] = sum(1 for d, _ in E if CAPE[DATES.index(d)] > 0)       # 1 470 (CAPE publie a partir de 1881)
# S24 : capital final par enveloppe, exemple a hypothese explicite (10 000 EUR devenus 20 000 EUR, soit 10 000 EUR de gains),
# prelevements de 2026 sur les gains (sources R3, R4, R5 : 18,6 % sur un PEA de plus de 5 ans, 31,4 % sur un compte-titres)
ini, fin = 10000, 20000
pea, cto = ini + (fin - ini) * (1 - 0.186), ini + (fin - ini) * (1 - 0.314)
f = lambda x: f"{round(x):,}".replace(",", " ")
Q4["S24_capitaux"] = [round(pea), round(cto)]                                # [18140, 16860]
Q4["S24_hypothese"] = f"{f(ini)} € devenus {f(fin)} €"                      # plan v14 : encart 1, l'hypothese
Q4["S24_encart"] = f"PEA {f(pea)} €, compte-titres {f(cto)} €"                # plan v14 : encart 2, capital final par enveloppe
# S16 b (plan v7) : perte moyenne des periodes de 12 mois en perte. Valeurs PUBLIEES, reprises telles quelles, non calculees :
# Vanguard 2012 (F6), page 6 ; 1 000 000 $ places, portefeuille 60/40, Etats-Unis, 1926-2011, 1 021 periodes de 12 mois ;
# tout d'un coup : 229 periodes en perte, perte moyenne 84 001 $ ; etale sur 12 mois : 180 periodes, perte moyenne 56 947 $.
Q4["S16b_pertes_moyennes_usd"] = [84001, 56947]
# Plan v8 : les memes pertes en pourcentage de la somme placee (1 000 000 $, meme page 6), arrondies au dixieme : c'est ce qu'affiche S16 b.
S16B_SOMME_PLACEE_USD = 1_000_000
Q4["S16b_pertes_pct"] = [round(100 * x / S16B_SOMME_PLACEE_USD, 1) for x in Q4["S16b_pertes_moyennes_usd"]]   # [8.4, 5.7] (8,4001 et 5,6947)
Q4["S16b_frequences_pct"] = [round(100 * 229 / 1021, 1), round(100 * 180 / 1021, 1)]   # [22.4, 17.6] : « vingt-deux », « dix-huit »
# S07 a (plan v7) : encart de modele, rendement geometrique moyen de la serie (B6)
Q4["S07a_encart"] = "Modèle : Bourse à +" + f"{100 * geo:.2f}".replace(".", ",") + " % par an"
for k in ("S05b_fin", "S07a_cout_modele_pct", "S07a_gain_12mois_pct", "S07a_encart", "S10a_mois_exact", "S10a_ecart_1an_dits", "S16b_pertes_moyennes_usd", "S16b_pertes_pct", "S16b_frequences_pct", "S18_victoires_txt", "S19_n_cher", "S19_n_cape", "S24_capitaux"): print(k, Q4[k])
# Comparaison avec script.json (a lancer depuis la racine du projet)
if globals().get("COMPARER", True):
    SC = {s["id"]: s for s in _json.load(open("episodes/EP004/script.json", encoding="utf-8"))["segments"]}
    pl = lambda sid, k: SC[sid]["manim_brief"]["plans"][k]
    txt = lambda sid: " | ".join(o["texte_fr"] for o in SC[sid].get("overlay_texte", []))
    ECARTS_Q = []
    if pl("S05", 1)["donnees"] != Q4["S05b_indice_janvier"]: ECARTS_Q.append("S05 b donnees")
    if pl("S07", 0)["donnees"] != Q4["S07a_gain_pct"] or pl("S07", 0).get("origine") != [0, 0] or "percent" not in pl("S07", 0)["axes"]["unite_y"]: ECARTS_Q.append("S07 a donnees")
    if pl("S10", 0)["donnees"] != Q4["S10a_mois"] or pl("S10", 0)["ecart"] != {"x": 12, "valeur": Q4["S10a_ecart_1an_dits"], "format": "nombre"}: ECARTS_Q.append("S10 a donnees")
    if Q4["S10a_mois_exact"][-1][1:] != [RES["B5_LS_annuel"][0], RES["B5_DCA_annuel"][0]] or Q4["S10a_mois"][-1][1:] != [110, 106]: ECARTS_Q.append("S10 a : mois 12 different de B5")
    if pl("S10", 1)["donnees"][:2] != [[1, 110], [1, 106]] or pl("S10", 1)["donnees"][-2:] != [[20, 441], [20, 423]]: ECARTS_Q.append("S10 b donnees")
    if Q4["S07a_gain_12mois_pct"][0] != RES["B6_rendement_geo_pct"]: ECARTS_Q.append("S07 a : gain a 12 mois different du rendement du modele")
    if Q4["S07a_encart"] not in [o["texte_fr"] for o in pl("S07", 0)["overlay_texte"]]: ECARTS_Q.append("S07 a encart")
    if [l[1] for l in pl("S16", 1)["donnees"]] != Q4["S16b_pertes_pct"] or "percent" not in pl("S16", 1)["unite"]: ECARTS_Q.append("S16 b donnees")
    if [g["valeur"] for g in pl("S16", 0)["groupes"]] != [round(x) for x in Q4["S16b_frequences_pct"]]: ECARTS_Q.append("S16 a frequences")
    if min(l[1] for l in pl("S05", 1)["donnees"]) <= 0: ECARTS_Q.append("S05 b axe log : valeur nulle ou negative")
    if Q4["S18_victoires_txt"] not in txt("S18"): ECARTS_Q.append("S18 encart")
    if f"{Q4['S19_n_cher']} essais sur {f(Q4['S19_n_cape'])}" not in txt("S19"): ECARTS_Q.append("S19 encart")
    if [o["texte_fr"] for o in SC["S24"]["overlay_texte"] if o["ancre"] == "centre"] != [Q4["S24_hypothese"], Q4["S24_encart"]]: ECARTS_Q.append("S24 encarts")
    print("ECARTS Q :", ECARTS_Q or "aucun")
```

Résultat attendu : S05 b nomme trois points de la courbe, 1 $ en janvier 1871, 3,34 $ en janvier 1891 (fin du premier essai de 20 ans) et 574 534 $ en janvier 2023 ; `S05b_fin ['2023-06', 634681]` (dernier mois calculable, non affiché), `S19_n_cher 91`, `S19_n_cape 1470`, `S24_capitaux [18140, 16860]`, « ECARTS Q : aucun ». S24 (plan v14, 17/11/2026) : deux encarts, l'hypothèse « 10 000 € devenus 20 000 € » (`S24_hypothese`) puis « PEA 18 140 €, compte-titres 16 860 € » (`S24_encart`) ; l'encart sur la décomposition du PFU est retiré. S07 a est un **modèle** (rendement moyen constant), pas une moyenne des 1 590 essais : il illustre le mécanisme, et son coût à 12 mois (`S07a_cout_modele_pct`, 4,07 %) reste de l'ordre de « environ quatre pour cent ». S16 b (plan v7, 16/11/2026) : la distribution des résultats à un an reste **introuvable** sous forme d'effectifs (l'étude ne publie que des fréquences et des moyennes) ; le plan montre donc la **perte moyenne des périodes en perte**, ce que dit la voix (« quand on perd, on perd moins ») : 84 001 $ (tout d'un coup) contre 56 947 $ (étalé sur 12 mois), pour 1 000 000 $ placés — Vanguard 2012, **p. 6** (F6), valeurs publiées (`S16b_pertes_moyennes_usd [84001, 56947]`, `S16b_frequences_pct [22.4, 17.6]`). Plan v8 (16/11/2026) : l'écran les affiche en pourcentage de la somme placée, 84 001 / 1 000 000 = 8,4 % et 56 947 / 1 000 000 = 5,7 % (`S16b_pertes_pct [8.4, 5.7]`, calculé ci-dessus ; l'étude ne publie pas ces pourcentages). S05 b (plan v7) : axe vertical logarithmique, en dollars ; aucune valeur nulle ou négative (minimum 1 $). S07 a (plan v7) : encart « Modèle : Bourse à +9,16 % par an » (`S07a_encart`). S07 a (plan v9, 17/11/2026) : les deux courbes sont tracées en **gain depuis le départ**, en % (`S07a_gain_pct`, soit `S07a_mois` − 100) : 9,16 % après 12 mois pour « tout investi » (`S07a_gain_12mois_pct [9.16, 4.9]`), 4,90 % pour l'étalement ; l'axe va de 0 à environ 10 %. S10 a (plan v10, 17/11/2026) : la première année du cas de septembre 1964, mois par mois (`S10a_mois_exact`, recalculé avec `chemins()` du bloc B sur les données Shiller) ; le mois 12 vaut 110,35 et 105,76, écrits 110 et 106 comme la voix les dit ; l'accolade d'écart à 12 mois porte 4 (110 − 106, `S10a_ecart_1an_dits` ; écart exact 4,59 $).


## 10. Thèse et angle retenus

**Thèse.** Investir d'un coup une somme disponible bat l'étalement environ sept fois sur dix, parce que l'étalement laisse en moyenne cinq mois et demi l'argent hors du marché ; cet écart se fige à la fin de l'étalement et les années suivantes ne font que le recopier. L'étalement n'est donc pas une stratégie de rendement mais une assurance contre le regret, dont la prime se chiffre (≈ 4,2 % du capital final sur 12 mois, ≈ 0,2 point par an sur 20 ans).

**Angle.** « Sur 20 ans, tout se joue en 12 mois » : démonstration de l'invariance (fenêtre médiane puis 1 590 fenêtres), explication du coût par le temps hors du marché, puis lecture « assurance » : prime, sinistre, distribution, et contre-arguments (cash rémunéré, Bourse chère, durée, comportement). Niveau expert : percentiles, CAPE, rendement géométrique sans définition.

---

## 11. Script v2 (08/11/2026) — consignes de réécriture

Retour de l'utilisateur au point d'arrêt de la phase 4 : le spectateur arrive par l'algorithme, il doit comprendre de quoi on parle dès les premières secondes ; moins de chiffres prononcés, vocabulaire accessible pour un public initié (« pas un cours magistral »). Fond et données inchangés.
Changements : ouverture sur une situation concrète (10 000 € à placer, exemple) ; « étalement » et « tout d'un coup » au lieu de « lump sum » / « DCA » ; « centile », « backtest », « fenêtre » retirés de la voix ; chiffres prononcés réduits ; la durée d'étalement (ex-S19) rejoint l'acte 1, avec le mécanisme du coût. Tous les chiffres prononcés recalculés (bloc V, « ECARTS : aucun »).

## 12. Script v3 (08/11/2026, second retour)

Retour de l'utilisateur sur la v2 : enchaînement d'idées difficile à suivre ; formulations « dix-neuf années », « lisser son prix d'entrée », « bilan de mille six cents périodes », « garde son avance », S16 (Vanguard), BCE, CAPE et lien de S20 jugés peu clairs.
Changements : promesse reformulée (« on sait qui gagne dès la fin de la première année ») ; méthode du test dite en clair (« un départ chaque mois depuis 1871, chaque essai dure vingt ans ») ; mécanisme expliqué par l'exemple (« après un an, les deux portefeuilles détiennent les mêmes actions : quand l'un prend 10 %, l'autre aussi ») ; S16 réécrit (« un an après, en perte dans 22 % des cas ») ; BCE retirée de la voix (repère €STR à l'écran) ; CAPE remplacé à la voix par « prix élevé par rapport aux bénéfices des entreprises » (définition chiffrée à l'écran) ; S20 relié par « si vous étalez malgré tout ». Données inchangées.

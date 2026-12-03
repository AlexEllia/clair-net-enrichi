# EP003 — Validation de la phase 4

## Validation en vigueur : script v4 (03/12/2026)

- **Date et heure** : 3 décembre 2026, 22 h 16 (heure de Paris)
- **Mots exacts de l'utilisateur** : « Je valide le script. »
- **Objet validé** : script v4 « définition et application » (S01 à S31), avec la correction de S14 demandée le 03/12/2026 à 22 h 11 (lecture du nom en cinq morceaux, S14 et S15), présenté au point d'arrêt de la phase 4 ; `script.json` md5 `b98346cd257adbc5f0042f9751a5bd08`.
- **Empreinte des `vo_fr`, S01 à S31** : `2981ab7fd50569b5e34fefe5149f7384` (md5 de `json.dumps([(id, vo_fr), …], ensure_ascii=False)`, dans l'ordre des segments).
- **Empreinte des `texte_tts`, S01 à S31** : `a47bf91681a331473fc5a79a4c9f99e2` (même méthode, sur `tts_manifest.json`). Transformations par rapport à `vo_fr` : balise d'intention en ouverture de segment (sauf S29 mention et S31 CTA) ; « ETF » → « E.T.F. », « PEA » → « P.E.A. », « MSCI » → « M.S.C.I. », « UCITS » → « U.C.I.T.S. », « EUR ou USD » → « E.U.R. ou U.S.D. », « BNP » → « B.N.P. », « S&P cinq cents » → « S and P cinq cents ». Aucun mot ajouté ni retiré.

Les scripts de génération vérifient, avant chaque appel à l'API, que ce fichier existe, que `STOP` est absent et que les textes prononcés ont exactement ces deux empreintes. Toute modification d'un `vo_fr` ou d'un `texte_tts` annule cette validation.

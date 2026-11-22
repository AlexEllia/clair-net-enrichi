# EP004 — Validation de la phase 4

## Validation en vigueur : balises de S10 à S15 (11/11/2026)

- **Date et heure** : 11 novembre 2026, 20 h 35 (heure de Paris)
- **Mots exacts de l'utilisateur** : « Je valide le passage de S10 à S15 en `[thoughtful]` et la régénération du bloc 2. »
- **Objet** : balise d'intention de S10 à S15 passée de `[curious]` à `[thoughtful]` ; aucun mot modifié. Régénération du bloc B2 (S10 à S15) : la prise 1 coupait la fin de S15 et marquait une rupture de voix à la jonction S09/S10.
- **Empreinte des `vo_fr`, S01 à S25** : `ed845a26d742a41b5bcc9629a7ab43e3` (inchangée).
- **Empreinte des `texte_tts`, S01 à S25** : `3e1bfdaf07d4e458812aaa8dedcc8145` (même méthode). Remplace `0fe3324f8c467afa20ae9dc887490d82`.

## Historique — validation du 08/11/2026

- **Date et heure** : 8 novembre 2026, 19 h 12 (heure de Paris)
- **Mots exacts de l'utilisateur** : « Je valide ce script. »
- **Objet validé** : script v3 (S01 à S25), présenté au point d'arrêt de la phase 4 le 8 novembre 2026 ; `script.json` md5 `3c57b5d51c46facbf2107d5320e3124f`.
- **Empreinte des `vo_fr`, S01 à S25** : `ed845a26d742a41b5bcc9629a7ab43e3` (md5 de `json.dumps([(id, vo_fr), …], ensure_ascii=False)`, dans l'ordre des segments).
- **Empreinte des `texte_tts`, S01 à S25** : `0fe3324f8c467afa20ae9dc887490d82` (même méthode, sur `tts_manifest.json`). Transformations par rapport à `vo_fr` : balise d'intention en ouverture de segment (sauf S23 mention et S25 CTA) ; « PEA » → « P.E.A. », « ETF » → « E.T.F. ». Aucun mot ajouté ni retiré.

Les scripts de génération vérifient, avant chaque appel à l'API, que ce fichier existe, que `STOP` est absent et que les textes prononcés ont exactement ces deux empreintes. Toute modification d'un `vo_fr` ou d'un `texte_tts` annule cette validation.

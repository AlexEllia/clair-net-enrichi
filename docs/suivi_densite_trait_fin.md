# Suivi : seuil du trait fin dans `video/densite.py`

Ouvert le 04/12/2026, pendant le rendu de l'EP003. **Rien n'est modifié** dans
`densite.py` pour l'instant.

## Le constat

EP003 S23 (`LineChart`, une série `NEG`, `#E2725B`) : `densite` signale un écran
figé de 5,0 s, de 6,0 à 11,0 s du plan. C'est faux : la courbe remonte de −82 %
vers le record pendant toute la plage (trace de 3,35 s à 10,88 s).

Mesure image par image (10 images/s, 480 × 270, luminance), plan
`episodes/EP003/video/plans/S23.mp4` :

| Paires d'images, 6 à 11 s | Valeur |
|---|---|
| pixels qui changent de plus de 24 niveaux (`SEUIL`) | 4 à 7, sous `MIN_PX` = 20 |
| pixels qui changent de plus de 60 niveaux (`SEUIL_TRAIT`) | **3 ou 4**, `MIN_TRAIT` = 4 |
| écart maximal | 111 à 126 niveaux |

La règle du trait fin (17/11/2026) demande `MIN_TRAIT` pixels pendant
`SUITE_TRAIT` = 5 paires de suite. Une paire sur deux environ n'en a que 3 : la
suite se casse et le trace n'est pas compté. Le catalogue promet pourtant qu'un
tracé en cours compte comme du nouveau « au calendrier comme en pixels ».

Probable cause : le corail `NEG` est moins lumineux sur le fond que les traits
clairs sur lesquels la règle a été calibrée (« 150 niveaux et plus »), et une
remontée lente sur 7,5 s n'allume que 3 à 4 pixels nets par paire à 480 × 270.

## Pistes

1. `MIN_TRAIT` de 4 à 3.
2. Ou compter autrement les traits fins colorés : seuil sur la chrominance, ou
   fenêtre glissante (par exemple 4 paires actives sur 5) au lieu d'une suite
   stricte.

## À valider avant tout changement

- Aucune plage nouvelle ne doit **disparaître** à tort : re-mesurer EP004 (v1 et
  v2) et EP001c, comme lors de l'ajout de la règle (seules doivent disparaître
  les plages où une courbe se trace).
- Vérifier que la dérive du décor (fonds animés, bandes du b-roll) ne franchit
  pas le nouveau seuil 5 paires de suite.
- EP003 S23 : la plage de 6,0 à 11,0 s doit disparaître.

## Enregistrement

Commit à part, seul, comme le correctif de `video/musique_fin.py`
(`mesurer_fin` : voix prolongée de silence quand elle finit avant la dernière
image, 04/12/2026), qui attend lui aussi son propre commit.

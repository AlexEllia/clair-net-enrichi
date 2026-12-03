# -*- coding: utf-8 -*-
"""EP003 - corrections visuelles apres le deuxieme `make check` (03/12/2026, 23 h 53). Visuel seul.
S07 : encart « Et 1 246 autres » retire (trop pres d'un texte du graphique, au meme endroit que l'encart precedent).
S23 : abscisse en annees depuis le record (29/12/1989) au lieu d'annees civiles : la premiere graduation
(« 1 990 », a 0,01 du coin) serrait la graduation basse de l'axe vertical ; la voix dit d'ailleurs
« Trente-quatre ans plus tard ». Calcul V13 (recherche.md, section 14.5). Sauvegarde : script_avant_check2.json."""
import json, os
EP = os.path.dirname(os.path.abspath(__file__)); P = os.path.join(EP, "script.json")
d = json.load(open(P, encoding="utf-8")); S = {s["id"]: s for s in d["segments"]}
mb = S["S23"]["manim_brief"]
if mb["origine"] == [0, 0]: raise SystemExit("deja applique")
S["S07"]["overlay_texte"] = [o for o in S["S07"]["overlay_texte"] if o["texte_fr"] != "Et 1 246 autres"]
REC = 1989.99
mb["donnees"] = [[round(x - REC, 2), y] for x, y in mb["donnees"]]   # 19.2 ; 34.15
mb["origine"] = [0, 0]
for o in S["S23"]["overlay_texte"]:
    if o["ancre"] == "axe_x": o["texte_fr"] = "Années depuis le record (29/12/1989)"
json.dump(d, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(mb["donnees"], mb["origine"], mb.get("y_min"))

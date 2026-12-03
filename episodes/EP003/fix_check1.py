# -*- coding: utf-8 -*-
"""EP003 - corrections visuelles apres le premier `make check` (03/12/2026, 23 h 36). Visuel seul : aucun vo_fr
ne change (VALIDATION_PHASE4 inchangee). Instants pris sur l'alignement reel (meme normalisation que recalage.py).
Sauvegarde : script_avant_check1.json. Ne pas relancer (refuse si deja applique)."""
import json, os, re
EP = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(EP, "script.json")
d = json.load(open(P, encoding="utf-8")); S = {s["id"]: s for s in d["segments"]}
if S["S17"]["manim_brief"].get("composant") == "Bars": raise SystemExit("deja applique")
NORM = [("S&P cinq cents", "S and P cinq cents"), (r"\bETF\b", "E.T.F."), (r"\bPEA\b", "P.E.A."), ("MSCI World", "M.S.C.I. World"),
        ("« UCITS »", "« U.C.I.T.S. »"), ("EUR ou USD", "E.U.R. ou U.S.D."), ("BNP Paribas", "B.N.P. Paribas")]
def norm(t):
    for a, b in NORM: t = re.sub(a, b, t)
    return re.sub(r"((?:[A-Z]\.){2,})\.", r"\1", t)
def t_de(sid, dec):
    al = json.load(open(os.path.join(EP, "audio", "alignments", f"{sid}.json"), encoding="utf-8"))
    txt = "".join(al["characters"]).lower(); k = norm(dec).lower()
    assert txt.count(k) == 1, (sid, dec, txt.count(k))
    return round(al["character_start_times_seconds"][txt.index(k)], 2)
def ov(sid, ancre, texte, dec=None, t=None):
    return {"ancre": ancre, "t_rel_s": t if dec is None else t_de(sid, dec), "texte_fr": texte, **({"declencheur": dec} if dec else {})}

# S17 : deux plans Erosion -> un plan Bars (le plan b Erosion ne peut pas tenir la regle du 17/11 : la colonne
# part 0,3 s apres le debut du plan, avant que le fondu et le titre soient en place ; declencheur du plan b
# « Avec un ETF » introuvable dans l'alignement, qui porte « E.T.F. »).
s = S["S17"]
s["manim_brief"] = {"composant": "Bars", "mode": "simple", "donnees": [[1, 2457], [2, 583]],
    "axes": {"unite_x": "rank", "unite_y": "EUR"}, "natures": ["perte", "perte"],
    "revelations": [{"element": "bar_1", "t_rel_s": t_de("S17", "deux mille quatre cent cinquante-sept"), "declencheur": "deux mille quatre cent cinquante-sept"},
                    {"element": "bar_2", "t_rel_s": t_de("S17", "cinq cent quatre-vingt-trois"), "declencheur": "cinq cent quatre-vingt-trois"}]}
s["overlay_texte"] = [ov("S17", "titre_haut", "20 ans de frais sur 10 000 €", t=0.5),
    ov("S17", "axe_x", "1 fonds géré (1,4 %/an) · 2 ETF (0,3 %/an)", t=0.5), ov("S17", "axe_y", "Euros perdus en frais", t=0.5),
    ov("S17", "bas", "Simulation : frais seuls, hors gains de la Bourse", t=0.5),
    ov("S17", "centre", "Reste : 7 543 €", "deux mille quatre cent cinquante-sept"),
    ov("S17", "centre", "Reste : 9 417 €", "cinq cent quatre-vingt-trois")]
s["intention_visuelle"] = ("ACTE 2, les frais comme un robinet qui goutte. Bars, deux frais cumules sur 20 ans (pertes reelles, NEG) : "
    "2 457 EUR (fonds gere, 1,4 %/an) et 583 EUR (ETF, 0,3 %/an) sur 10 000 EUR ; encarts : ce qui reste (7 543 et 9 417 EUR, V2). "
    "Remplace le 03/12/2026 les deux plans Erosion refuses par make check.")

# S01, S06 : nom du noeud des entreprises retire (recouvrait un lien) ; le titre et la voix les nomment.
S["S01"]["overlay_texte"] = [o for o in S["S01"]["overlay_texte"] if o["ancre"] != "noeud_4"]
S["S06"]["overlay_texte"] = [o for o in S["S06"]["overlay_texte"] if o["ancre"] != "noeud_5"]
# S07 : encart des poids retire (trop pres d'un texte du graphique) ; reste « Et 1 246 autres ».
S["S07"]["overlay_texte"] = [o for o in S["S07"]["overlay_texte"] if not o["texte_fr"].startswith("Poids")]
# S11 : texte plus long (>22 caracteres -> taille BIG), moins haut sous le titre.
for o in S["S11"]["overlay_texte"]:
    if o["texte_fr"] == "Compte-titres": o["texte_fr"] = "Compte-titres ordinaire"
# S13 : texte sans jambage ni accent (ne passe plus sur « … plan ferme » en montant).
for o in S["S13"]["overlay_texte"]:
    if o["texte_fr"] == "Éligibles": o["texte_fr"] = "Admis au PEA"
# S16 : titre plus court (trop pres du nom d'option « Fonds gere »).
for o in S["S16"]["overlay_texte"]:
    if o["texte_fr"] == "Étape 3 : les frais annuels": o["texte_fr"] = "Étape 3 : les frais"
# S20 : « ✓ » absent de la police.
for o in S["S20"]["overlay_texte"]:
    if o["texte_fr"] == "Acheté ✓": o["texte_fr"] = "Acheté"
# S22 : accent sur la perte retire (le « 422 » passait sur la colonne pendant l'accent) ; reste l'accent sur la colonne.
mb = S["S22"]["manim_brief"]
mb["accents"] = [{"element": "capital"}]
mb["revelations"] = [r for r in mb["revelations"] if r["element"] != "accent_1"]
for r in mb["revelations"]:
    if r["element"] == "accent_2": r["element"] = "accent_1"
# S23 : y_min -100 (place sous le point -82 %, loin des graduations) ; accent avance sur « un bebe » (R6 : 4,17 s fige).
mb = S["S23"]["manim_brief"]
mb["y_min"] = -100
for r in mb["revelations"]:
    if r["element"] == "accent_1":
        r["declencheur"] = "un bébé"; r["t_rel_s"] = t_de("S23", "un bébé")
for x in (S["S17"], ):
    x["overlay_texte"].sort(key=lambda o: o["t_rel_s"])
json.dump(d, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("ok", S["S17"]["manim_brief"]["revelations"], [r for r in S["S23"]["manim_brief"]["revelations"]])

# -*- coding: utf-8 -*-
"""EP003 - phase 5 bis : recalage des revelations, overlays et entrees de plan sur l'alignement reel.
Declencheur cherche (casse ignoree, balise exclue) dans le texte aligne du segment, apres la meme normalisation
que texte_tts. t_rel_s = debut du premier caractere trouve ; estimation conservee dans t_rel_s_estime.
Sans declencheur : au debut du plan pour un plan b (estimation = entree du plan), sinon prorata de la duree reelle.
Gere manim_brief.plans (deux plans dans un segment)."""
import json, os, re
EP = os.path.dirname(os.path.abspath(__file__))
S = json.load(open(os.path.join(EP, "script.json"), encoding="utf-8"))
D = json.load(open(os.path.join(EP, "audio", "durations.json"), encoding="utf-8"))
NORM = [("S&P cinq cents", "S and P cinq cents"), (r"\bETF\b", "E.T.F."), (r"\bPEA\b", "P.E.A."), ("MSCI World", "M.S.C.I. World"),
        ("« UCITS »", "« U.C.I.T.S. »"), ("EUR ou USD", "E.U.R. ou U.S.D."), ("BNP Paribas", "B.N.P. Paribas")]
def norm(t):
    for a, b in NORM: t = re.sub(a, b, t)
    return re.sub(r"((?:[A-Z]\.){2,})\.", r"\1", t)
introuvables, ecarts = [], []
for s in S["segments"]:
    sid = s["id"]; al = json.load(open(os.path.join(EP, "audio", "alignments", f"{sid}.json"), encoding="utf-8"))
    txt = "".join(al["characters"]); st = al["character_start_times_seconds"]
    m = re.match(r"\[[^\]]+\]\s*", txt); off = m.end() if m else 0; low = txt.lower()
    ratio = D[sid]["duree_audio_s"] / s["duree_estimee_s"]
    def cale(it, plan_entree=None):
        if "t_rel_s_estime" in it: raise SystemExit("deja recale")
        est = it["t_rel_s"]; it["t_rel_s_estime"] = est
        if it.get("declencheur"):
            d = norm(it["declencheur"]).lower(); n = low.count(d, off)
            if n != 1: introuvables.append((sid, it.get("element") or it.get("ancre") or "plan", it["declencheur"], n)); return
            it["t_rel_s"] = round(max(st[low.index(d, off)], 0.0), 2)
            if "element" in it: ecarts.append((round(abs(it["t_rel_s"] - est), 2), sid, it["element"], est, it["t_rel_s"]))
        elif plan_entree is not None and abs(est - plan_entree[0]) < 0.01:
            it["t_rel_s"] = plan_entree[1]
        else:
            it["t_rel_s"] = round(est * ratio, 2)
    mb = s.get("manim_brief") or {}
    plans = mb.get("plans") or ([mb] if mb else [])
    for k, p in enumerate(plans):
        entree = None
        if k and p.get("declencheur"):
            e0 = p["t_rel_s"]; cale(p); entree = (e0, p["t_rel_s"])
        for it in p.get("revelations") or []: cale(it, entree)
        if "plans" in mb:
            for it in p.get("overlay_texte") or []: cale(it, entree)
            p.get("overlay_texte", []).sort(key=lambda o: o["t_rel_s"])
    for it in s.get("overlay_texte") or []: cale(it)
    if s.get("overlay_texte"): s["overlay_texte"].sort(key=lambda o: o["t_rel_s"])
    s["duree_audio_s"] = D[sid]["duree_audio_s"]
if introuvables:
    print("INTROUVABLES (rien ecrit) :", introuvables); raise SystemExit(1)
json.dump(S, open(os.path.join(EP, "script.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
ecarts.sort(reverse=True)
print("revelations recalees :", len(ecarts), "; plus grands ecarts :", [(sid, el, e, r) for _, sid, el, e, r in ecarts[:6]])
print("ecarts > 0,5 s :", sum(1 for x in ecarts if x[0] > 0.5), "sur", len(ecarts))

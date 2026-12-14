"""Famille Frise : une ligne du temps qui se trace, et des evenements qui
apparaissent chacun sur son mot (validee
le 12/12/2026).

Une ligne horizontale se trace de gauche a droite et atteint chaque date
sur son mot. Chaque evenement y pose,
sur son mot, un point et sa date (au-dessous) ; son libelle (au-dessus, trois
mots au plus) arrive avec lui, ou sur son propre mot (`libelle_k`), et prend
la couleur de sa nature : NEG pour une perte, ambre pour un gain, blanc si
neutre ; le point vire a la meme couleur. Un seul libelle a la fois : quand un
evenement suivant arrive, le precedent s'efface et laisse son point colore.
Les libelles comptent dans le budget de trois mots (R11), titre facultatif
compris. Les dates sont placees a leur distance reelle sur la ligne.
"""
from manim import Create, Dot, FadeIn, Line, VGroup, SEMIBOLD, rate_functions

from style import INK, INK_SOFT, NEG, INTEREST, WHITE_DIM, SZ_BODY, FW, FH, txt, fade_up

EVTS_MAX = 5
NATURES = ("perte", "gain", "neutre")
COULEURS = {"perte": NEG, "gain": INTEREST, "neutre": INK}
MOTS_LIBELLE = 3
X_LIGNE = FW / 2 - 1.0     # la ligne va de -X_LIGNE a X_LIGNE
X_EVTS = FW / 2 - 2.2      # le premier et le dernier evenement, sans `bornes`
Y_LIGNE = -0.35
ECART_DATE = 0.50          # entre la ligne et le centre de la date
ECART_LIBELLE = 0.62       # entre la ligne et le centre du libelle
R_POINT = 0.10
TRACE_FIN = 0.8            # la ligne finit son trace apres la derniere date
EVT_RT = 0.5
EFFACE_RT = 0.4           # le libelle precedent s'efface
LIBELLE_APRES = 0.5        # sans `libelle_k` dans les revelations
MARGE = 0.15
ANCRES = ("titre_haut", "bas")
# Ecart entre deux evenements (15/12/2026, EP003 S23 b) : une accolade sous
# les dates, d'un point a l'autre, et son etiquette facultative dessous.
ECART_Y = Y_LIGNE - ECART_DATE - 0.58     # le trait de l'accolade
ECART_PATTE = 0.14
ECART_ETIQ = 0.42                         # entre le trait et le centre de l'etiquette
GAP_APRES = 0.8                           # sans `gap` dans les revelations


def _faute(sid, msg):
    raise SystemExit(f"[Frise] {sid} : {msg}")


def lire(seg):
    """(evenements, bornes) du brief, verifies. Arrete le build sur toute
    incoherence."""
    sid = seg.get("id", "?")
    mb = seg["manim_brief"]
    evts = mb.get("evenements") or []
    if not 2 <= len(evts) <= EVTS_MAX:
        _faute(sid, f"{len(evts)} evenement(s) ; une frise en porte de 2 a {EVTS_MAX}")
    sortie, prec = [], None
    for k, e in enumerate(evts, 1):
        t = e.get("temps")
        if not isinstance(t, (int, float)) or isinstance(t, bool):
            _faute(sid, f"evenements[{k - 1}] attend `temps` (une annee, ou une duree "
                        f"avec `unite` ; sourcee : R3)")
        if prec is not None and t <= prec:
            _faute(sid, f"evt_{k} : {t:g} pas apres {prec:g} - le temps avance")
        nature = e.get("nature", "neutre")
        if nature not in NATURES:
            _faute(sid, f"evt_{k} : nature {nature!r} ({', '.join(NATURES)} ; un manque a "
                        f"gagner est un ecart entre deux options : Comparaison)")
        lib = e.get("etiquette")
        if lib is not None and not str(lib).strip():
            lib = None
        sortie.append({"temps": float(t), "etiquette": lib, "nature": nature})
        prec = t
    b = mb.get("bornes")
    if b is not None:
        if not (isinstance(b, list) and len(b) == 2 and b[0] <= sortie[0]["temps"]
                and b[1] >= sortie[-1]["temps"] and b[0] < b[1]):
            _faute(sid, "`bornes` attend [debut, fin] qui encadrent les evenements")
        b = (float(b[0]), float(b[1]))
    unite = mb.get("unite")
    if unite is not None and unite not in UNITES:
        _faute(sid, f"unite {unite!r} : {', '.join(UNITES)}, ou rien pour des annees")
    ecart = mb.get("ecart")
    if ecart is not None:
        entre = ecart.get("entre") if isinstance(ecart, dict) else None
        if not (isinstance(entre, list) and len(entre) == 2
                and all(isinstance(i, int) and not isinstance(i, bool) for i in entre)
                and 1 <= entre[0] < entre[1] <= len(sortie)):
            _faute(sid, "`ecart` attend {\"entre\": [i, j]} : deux evenements, i avant j "
                        f"(de 1 a {len(sortie)})")
        nat = ecart.get("nature", "neutre")
        if nat not in NATURES:
            _faute(sid, f"ecart : nature {nat!r} ({', '.join(NATURES)})")
        etiq = ecart.get("etiquette")
        if etiq is not None and not str(etiq).strip():
            etiq = None
        ecart = {"entre": entre, "nature": nat, "etiquette": etiq}
    return sortie, b, unite, ecart


# Durees (demande d'Alexandre du 15/12/2026, EP003 S13) : "unite" ecrit
# « 0 an », « 5 ans » au lieu de « 0 », « 5 ». Singulier sous 2 (regle
# francaise : 1,5 an), espace insecable entre le nombre et l'unite.
UNITES = {"ans": "an", "mois": "mois", "semaines": "semaine", "jours": "jour"}


def ecrire_date(t, unite=None):
    import nombres
    if unite is None:
        return nombres.num(int(round(t)), 0, group=False)
    mot = UNITES[unite] if abs(t) < 2 else unite
    return nombres.num(t) + "\u00a0" + mot


def Frise(seg, cues):
    """Parametres du brief :
      evenements  [{"temps": 2008, "etiquette": "La chute", "nature": n}], 2 a 5,
                  dans l'ordre du temps. `etiquette` : trois mots au plus,
                  facultative (une date seule). `nature` : "perte" (NEG),
                  "gain" (ambre), "neutre" (defaut, blanc).
      unite       (facultatif) "ans", "mois", "semaines" ou "jours" : les
                  temps sont des durees, ecrites « 0 an », « 5 ans » ;
                  sans unite, des annees (« 2008 »).
      ecart       (facultatif) {"entre": [i, j], "etiquette": "34 ans",
                  "nature": n} : une accolade sous les dates, de l'evenement
                  i a l'evenement j, revelee par `gap` ; son etiquette
                  (trois mots au plus, facultative) compte dans le budget et
                  suit la regle d'un seul libelle a la fois. Neutre par defaut.
      accents     l'accent commun : `evt_k` (le point, sa date, son libelle),
                  `axe` (la ligne), `gap` (l'accolade et son etiquette).
      bornes      (facultatif) [debut, fin] : les dates aux bouts de la
                  ligne ; sans elles, le premier et le dernier evenement
                  sont a 2,2 du bord, les autres a leur distance reelle.
    Revelations : axe (la ligne part du bord gauche ; elle atteint chaque
    date sur son mot et finit 0,8 s apres la derniere), evt_k (le point et la date
    surgissent sur leur mot), libelle_k (facultatif : le libelle et la
    couleur arrivent sur leur propre mot ; sans lui, 0,5 s apres evt_k).
    Ancres d'overlay : titre_haut (facultatif), bas (la source). Pas d'encart.
    Un libelle s'efface (0,4 s) et a disparu a l'arrivee de l'evenement ou
    du libelle suivant.
    """
    from components import Reveal
    sid = seg.get("id", "?")
    evts, bornes, unite, ecart = lire(seg)
    n = len(evts)
    t_a, t_b = bornes or (evts[0]["temps"], evts[-1]["temps"])
    xa, xb = (-X_LIGNE, X_LIGNE) if bornes else (-X_EVTS, X_EVTS)

    def x_de(t):
        return xa + (xb - xa) * (t - t_a) / (t_b - t_a)


    keys = ["axe"] + [f"evt_{k}" for k in range(1, n + 1)]
    extras = [f"libelle_{k}" for k in range(1, n + 1) if evts[k - 1]["etiquette"]]
    if ecart:
        extras.append("gap")
    rev = Reveal(seg, cues, keys, extras=extras, t0=0.4, rt=EVT_RT, margin=0.8)
    cues.meta["frame_end"] = 0.0
    cues.meta["first_data"] = rev.t("axe")
    # La ligne avance avec le temps : elle atteint chaque date a l'instant ou
    # celle-ci surgit, puis finit son trace apres la derniere.
    from components import MIN_RT
    xs = [x_de(e["temps"]) for e in evts]
    ts = [rev.t(f"evt_{k}") for k in range(1, n + 1)]
    bouts = [-X_LIGNE] + xs + [X_LIGNE]
    instants = [rev.t("axe")] + ts + [ts[-1] + TRACE_FIN]
    out = VGroup()
    for j in range(len(bouts) - 1):
        if bouts[j + 1] - bouts[j] < 1e-6:
            continue
        morceau = Line([bouts[j], Y_LIGNE, 0], [bouts[j + 1], Y_LIGNE, 0],
                       stroke_color=WHITE_DIM, stroke_width=4)
        rt = max(instants[j + 1] - instants[j], MIN_RT)
        f = rate_functions.ease_in_sine if j == 0 else (
            rate_functions.ease_out_sine if j == len(bouts) - 2 else rate_functions.linear)
        cues.at(instants[j], Create(morceau, rate_func=f), rt=rt)
        out.add(morceau)
    cues.partie("axe", *[m for m in out])
    boites = {"date": [], "libelle": []}
    libelles = []
    for k, e in enumerate(evts, 1):
        x = x_de(e["temps"])
        c = COULEURS[e["nature"]]
        point = Dot([x, Y_LIGNE, 0], radius=R_POINT, color=INK_SOFT)
        date = txt(ecrire_date(e["temps"], unite), SZ_BODY, INK_SOFT).move_to(
            [x, Y_LIGNE - ECART_DATE, 0])
        out.add(point, date)
        boites["date"].append((f"evt_{k}", date))
        rev.at(f"evt_{k}", FadeIn(point, scale=0.4), fade_up(date, 0.18), rt=EVT_RT)
        cues.partie(f"evt_{k}", point, date)
        if not e["etiquette"]:
            continue
        lib = txt(str(e["etiquette"]), SZ_BODY, c, weight=SEMIBOLD).move_to(
            [x, Y_LIGNE + ECART_LIBELLE, 0])
        point_c = Dot([x, Y_LIGNE, 0], radius=R_POINT * 1.25, color=c)
        out.add(point_c, lib)
        boites["libelle"].append((f"libelle_{k}", lib))
        rev.default(f"libelle_{k}", rev.t(f"evt_{k}") + LIBELLE_APRES)
        lib.nom = f"libelle_{k} « {e['etiquette']} »"   # compte dans le budget R11
        rev.at(f"libelle_{k}", FadeIn(point_c, scale=1.8), fade_up(lib, 0.18), rt=EVT_RT)
        libelles.append((k, lib))
        cues.partie(f"evt_{k}", point, date, point_c, lib)
        if e["nature"] != "neutre":
            cues.sens.append({"nom": f"evt_{k}", "nature": e["nature"],
                              "objets": [point_c, lib], "montant": None})
    # Un seul libelle a la fois (reglage d'Alexandre du 12/12/2026) : quand un
    # evenement ou un libelle suivant arrive, le libelle precedent s'est
    # efface et ne laisse que son point colore.
    from scenes import Efface
    arrivees = [(k, rev.t(f"evt_{k}")) for k in range(1, n + 1)] + \
               [(k, rev.t(f"libelle_{k}")) for k, _ in libelles]
    etiq_gap, t_gap = None, None
    if ecart:
        i, j_ = ecart["entre"]
        xi, xj = x_de(evts[i - 1]["temps"]), x_de(evts[j_ - 1]["temps"])
        cg = COULEURS[ecart["nature"]]
        kw = dict(stroke_color=INK_SOFT if ecart["nature"] == "neutre" else cg,
                  stroke_width=2.4)
        accolade = VGroup(Line([xi, ECART_Y, 0], [xj, ECART_Y, 0], **kw),
                          Line([xi, ECART_Y, 0], [xi, ECART_Y + ECART_PATTE, 0], **kw),
                          Line([xj, ECART_Y, 0], [xj, ECART_Y + ECART_PATTE, 0], **kw),
                          Line([(xi + xj) / 2, ECART_Y, 0],
                               [(xi + xj) / 2, ECART_Y - ECART_PATTE, 0], **kw))
        rev.default("gap", max(rev.t(f"evt_{i}"), rev.t(f"evt_{j_}")) + GAP_APRES)
        t_gap = rev.t("gap")
        anims = [Create(accolade)]
        membres = [accolade]
        if ecart["etiquette"]:
            etiq_gap = txt(str(ecart["etiquette"]), SZ_BODY, cg, weight=SEMIBOLD).move_to(
                [(xi + xj) / 2, ECART_Y - ECART_ETIQ, 0])
            etiq_gap.nom = f"ecart « {ecart['etiquette']} »"   # compte dans le budget R11
            anims.append(fade_up(etiq_gap, 0.18))
            membres.append(etiq_gap)
            boites["ecart"] = [("gap", etiq_gap)]
        rev.at("gap", *anims, rt=EVT_RT)
        out.add(*membres)
        cues.partie("gap", *membres)
        if ecart["nature"] != "neutre":
            cues.sens.append({"nom": "gap", "nature": ecart["nature"],
                              "objets": membres, "montant": None})
    for j, lib in libelles:
        tj = rev.t(f"libelle_{j}")
        apres = [t for k, t in arrivees if k > j and t > tj + 1e-6]
        if etiq_gap is not None and t_gap > tj + 1e-6:
            apres.append(t_gap)
        if apres:
            # Le fondu finit a l'arrivee du suivant : deux libelles ne sont
            # jamais a l'ecran ensemble (s'il arrive trop tot, le budget le dit).
            t_eff = max(min(apres) - EFFACE_RT, tj + EVT_RT)
            cues.at(t_eff, Efface(lib), rt=EFFACE_RT)
    if etiq_gap is not None:
        # L'etiquette de l'ecart est un libelle comme les autres : elle
        # s'efface quand un libelle ou un evenement arrive apres elle.
        apres = [t for _, t in arrivees if t > t_gap + 1e-6]
        if apres:
            cues.at(max(min(apres) - EFFACE_RT, t_gap + EVT_RT), Efface(etiq_gap),
                    rt=EFFACE_RT)
    cues.meta["frise"] = {
        "boites": {g: [(nom, (m.get_left()[0], m.get_right()[0], m.get_bottom()[1],
                              m.get_top()[1])) for nom, m in v] for g, v in boites.items()},
        "libelles": [(f"libelle_{k}", e["etiquette"]) for k, e in enumerate(evts, 1)
                     if e["etiquette"]] + ([("ecart", ecart["etiquette"])]
                                           if ecart and ecart["etiquette"] else []),
    }
    return out


def fautes_frise(seg, cues):
    """Controles propres a la famille (appeles par build.collisions) : les
    ancres admises, trois mots au plus par libelle, dates et libelles dans
    l'image a 0,15 du bord et ecartes d'au moins 0,15 entre voisins."""
    from build import mots_ecran
    fautes = []
    for o in seg.get("overlay_texte") or []:
        if o.get("ancre") not in ANCRES:
            fautes.append(f"overlay sur l'ancre {o.get('ancre')!r} : une frise ne porte qu'un "
                          f"titre et une source - les libelles sont ceux des evenements")
    info = cues.meta.get("frise")
    if not info:
        return fautes
    for nom, texte in info["libelles"]:
        m = len(mots_ecran(texte))
        if m > MOTS_LIBELLE:
            fautes.append(f"{nom} « {texte} » : {m} mots ; un libelle d'evenement en a "
                          f"{MOTS_LIBELLE} au plus")
    for groupe, bs in info["boites"].items():
        for nom, (x0, x1, b, h) in bs:
            if x0 < -FW / 2 + MARGE or x1 > FW / 2 - MARGE or b < -FH / 2 + MARGE \
                    or h > FH / 2 - MARGE:
                fautes.append(f"{nom} sort de l'image ou en serre le bord de moins de 0,15")
        for (n1, a), (n2, b_) in zip(bs, bs[1:]):
            if b_[0] - a[1] < MARGE:
                fautes.append(f"{n1} et {n2} se touchent ou s'ecartent de moins de 0,15 : "
                              f"des dates trop proches a l'echelle de la ligne (une frise "
                              f"plus courte en annees, des `bornes` plus serrees, ou un "
                              f"libelle plus court)")
    return fautes

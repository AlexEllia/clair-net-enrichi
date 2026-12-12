"""Famille Compteur : un seul montant en tres grand qui defile (validee
le 12/12/2026).

Un montant au centre de l'image, en Inter Display, chiffres de largeur egale ;
sous lui, l'annee (ou la duree) qui defile en meme temps. Le montant part de
sa valeur de depart et rejoint, etape par etape, les valeurs que donne le
brief (R3). Avec un modele declare (formule et taux, recalculables dans
recherche.md), il defile annee par annee, chaque montant affiche etant celui
du modele a l'annee affichee ; sans modele (donnees observees), il roule
d'une valeur sourcee a la suivante, et seules celles-ci portent une date. Il
prend la couleur du sens de l'etape en cours : NEG quand il descend (une
perte), ambre quand il monte (un gain), blanc pour une etape neutre. Une
seule etiquette, trois mots au plus ; titre facultatif ; pas d'encart.
"""
import numpy as np
from manim import (DOWN, ORIGIN, SEMIBOLD, Animation, ManimColor, interpolate_color,
                   rate_functions, linear)

from style import INK, INK_SOFT, MUTED, NEG, INTEREST, SZ_TITLE, SZ_BODY, FW, FH, txt

SZ_COMPTEUR = 168          # le montant, en tres grand (Inter Display)
SZ_TEMPS = SZ_TITLE        # l'annee ou la duree, dessous
ETAPES_MAX = 4
FORMATS = ("euro", "dollar", "nombre", "pct")
TEMPS_MODES = ("annee", "duree")
INTERPOLATIONS = ("exponentielle", "lineaire")
FORMULES = ("composee", "simple")          # modele : v0 (1 + r)^n, ou v0 (1 + r n)
DEFILEMENTS = ("continu", "par_annee")
NATURES = ("perte", "gain", "neutre")
COULEURS = {"perte": NEG, "gain": INTEREST, "neutre": INK}
ENTREE_RT = 0.6            # le montant de depart surgit
VIRAGE = 0.35              # passage a la couleur de l'etape, au depart du defilement
DATE_FONDU = 0.2           # sans modele : la date s'efface et revient (GAP)
DEFILE_MIN = 0.6           # plus court, le defilement ne se lit pas
Y_MONTANT = 0.55           # centre du montant
ECART_TEMPS = 0.40         # entre le bas du montant et le haut de l'annee
ECART_ETIQUETTE = 0.55     # entre le bas de l'annee et le centre de l'etiquette
MARGE = 0.15               # MARGE_ENCART : au bord de l'image
ANCRES = ("titre_haut", "etiquette", "bas")
# Mode quantite (12/12/2026) : un nombre sans date, un seul defilement rapide
# jusqu'a la valeur sourcee, sur son mot.
MODES = ("evolution", "quantite")
ROULE_RT = 1.0             # le defilement, rapide
ROULE_MAX = 1.5            # ponctuel : au-dela, il n'est plus rapide
ROULE_MIN = 0.5
FIGE_RT = 0.2              # la valeur atteinte prend sa couleur pleine
Y_QUANTITE = 0.35          # centre du nombre, sans ligne de date dessous
ECART_ETIQ_Q = 0.75        # entre le bas du nombre et le centre de l'etiquette
INTERDITS_QUANTITE = ("etapes", "temps", "modele", "defilement", "interpolation")


def _faute(sid, msg):
    raise SystemExit(f"{sid} : Compteur, {msg}")


def _decimales(v):
    s = repr(float(v))
    return 0 if s.endswith(".0") else len(s.split(".")[1])


def lire(seg):
    """(depart, etapes, format, decimales, mode du temps, interpolation) du
    brief, verifies. Arrete le build sur toute incoherence."""
    sid = seg.get("id", "?")
    mb = seg["manim_brief"]
    fmt = mb.get("format", "euro")
    if fmt not in FORMATS:
        _faute(sid, f"format {fmt!r} inconnu ({', '.join(FORMATS)})")
    mode = (mb.get("temps") or {}).get("mode", "annee")
    if mode not in TEMPS_MODES:
        _faute(sid, f"temps.mode {mode!r} inconnu ({', '.join(TEMPS_MODES)})")
    interp = mb.get("interpolation", "exponentielle")
    if interp not in INTERPOLATIONS:
        _faute(sid, f"interpolation {interp!r} inconnue ({', '.join(INTERPOLATIONS)})")
    dep = mb.get("depart") or {}
    etapes = mb.get("etapes") or []
    if dep.get("valeur") is None or dep.get("temps") is None:
        _faute(sid, "`depart` attend {\"valeur\": v, \"temps\": t} (valeur sourcee, R3)")
    if not 1 <= len(etapes) <= ETAPES_MAX:
        _faute(sid, f"{len(etapes)} etapes (1 a {ETAPES_MAX})")
    prec_v, prec_t = float(dep["valeur"]), float(dep["temps"])
    sortie = []
    for k, e in enumerate(etapes, 1):
        if e.get("valeur") is None or e.get("temps") is None:
            _faute(sid, f"etapes[{k - 1}] attend `valeur` et `temps` (sourcees, R3)")
        v, t = float(e["valeur"]), float(e["temps"])
        if t <= prec_t:
            _faute(sid, f"etape_{k} : temps {t:g} pas apres {prec_t:g} - le temps avance")
        if v == prec_v:
            _faute(sid, f"etape_{k} : valeur {v:g} egale a la precedente, rien ne defile")
        nature = e.get("nature", "perte" if v < prec_v else "gain")
        if nature not in NATURES:
            _faute(sid, f"etape_{k} : nature {nature!r} ({', '.join(NATURES)} ; un manque a "
                        f"gagner est un ecart entre deux options : Comparaison)")
        if nature == "perte" and v > prec_v:
            _faute(sid, f"etape_{k} : une perte qui monte ({prec_v:g} -> {v:g})")
        if nature == "gain" and v < prec_v:
            _faute(sid, f"etape_{k} : un gain qui descend ({prec_v:g} -> {v:g})")
        if interp == "exponentielle" and (v <= 0 or prec_v <= 0):
            _faute(sid, f"etape_{k} : taux constant impossible avec une valeur nulle ou "
                        f"negative - \"interpolation\": \"lineaire\"")
        sortie.append({"valeur": v, "temps": t, "nature": nature})
        prec_v, prec_t = v, t
    valeurs = [float(dep["valeur"])] + [e["valeur"] for e in sortie]
    dec = mb.get("decimales")
    if dec is None:
        dec = max(_decimales(v) for v in valeurs)
    return (float(dep["valeur"]), float(dep["temps"])), sortie, fmt, int(dec), mode, interp


def modele_de(seg):
    """La fonction du modele declare, valeur(temps), ou None. Un modele
    (`modele`: {"formule": "composee" ou "simple", "taux": r}, r par unite
    de temps, a partir du depart) rend recalculable chaque montant
    intermediaire : seul il permet le defilement par annee."""
    mb = seg["manim_brief"]
    m = mb.get("modele")
    if not isinstance(m, dict) or m.get("formule") not in FORMULES \
            or not isinstance(m.get("taux"), (int, float)) or isinstance(m.get("taux"), bool):
        return None
    dep = mb.get("depart") or {}
    v0, t0, r = float(dep.get("valeur", 0)), float(dep.get("temps", 0)), float(m["taux"])
    if m["formule"] == "composee":
        return lambda t: v0 * (1 + r) ** (t - t0)
    return lambda t: v0 * (1 + r * (t - t0))


def defilement_de(seg):
    """Le mode de defilement demande : par annee par defaut avec un modele,
    continu sans."""
    mb = seg["manim_brief"]
    return mb.get("defilement", "par_annee" if mb.get("modele") is not None else "continu")


def fautes_modele(seg):
    """Regle d'Alexandre du 12/12/2026 : le defilement par annee affiche des
    montants intermediaires ; il n'est permis qu'avec un modele declare, qui
    retrouve chaque valeur sourcee a l'ecriture pres. Renvoie [message]."""
    mb = seg["manim_brief"]
    out = []
    mode = defilement_de(seg)
    if mode not in DEFILEMENTS:
        return [f"defilement {mode!r} inconnu ({', '.join(DEFILEMENTS)})"]
    m = mb.get("modele")
    if m is not None and modele_de(seg) is None:
        out.append(f"modele {m!r} : il attend {{\"formule\": \"composee\" ou \"simple\", "
                   f"\"taux\": r}} (taux par unite de temps, recalculable dans recherche.md)")
    if mode == "par_annee" and modele_de(seg) is None:
        out.append("defilement par annee sans modele declare : les montants intermediaires ne "
                   "seraient pas recalculables ; ecris `modele` (formule et taux de "
                   "recherche.md), ou laisse le defilement continu (donnees observees : seules "
                   "les valeurs sourcees s'affichent avec leur date)")
    f = modele_de(seg)
    if f is not None:
        fmt, dec = mb.get("format", "euro"), mb.get("decimales")
        for k, e in enumerate(mb.get("etapes") or [], 1):
            if e.get("valeur") is None or e.get("temps") is None:
                continue
            d = dec if dec is not None else _decimales(e["valeur"])
            a, b = ecrire_montant(f(float(e["temps"])), fmt, d), ecrire_montant(e["valeur"], fmt, d)
            if a != b:
                out.append(f"etape_{k} : le modele donne {a} a {float(e['temps']):g}, la source "
                           f"{b} - le modele doit retrouver chaque valeur sourcee")
    return out


def lire_quantite(seg):
    """(depart, valeur, format, decimales, nature, duree du defilement) d'un
    Compteur en mode quantite, verifies. Arrete le build sur toute
    incoherence."""
    sid = seg.get("id", "?")
    mb = seg["manim_brief"]
    for cle in INTERDITS_QUANTITE:
        if cle in mb:
            _faute(sid, f"mode quantite : pas de `{cle}` - une quantite n'a pas de date ni "
                        f"de valeur intermediaire (mode \"evolution\" pour un montant qui "
                        f"change avec le temps)")
    fmt = mb.get("format", "nombre")
    if fmt not in FORMATS:
        _faute(sid, f"format {fmt!r} inconnu ({', '.join(FORMATS)})")
    v = mb.get("valeur")
    if not isinstance(v, (int, float)) or isinstance(v, bool):
        _faute(sid, "mode quantite : `valeur` attend la valeur sourcee (R3)")
    v = float(v)
    dep = float(mb.get("depart", 0))
    if dep == v:
        _faute(sid, f"mode quantite : depart {dep:g} egal a la valeur, rien ne defile")
    nature = mb.get("nature", "neutre")
    if nature not in NATURES:
        _faute(sid, f"nature {nature!r} ({', '.join(NATURES)})")
    rt = float(mb.get("duree_defilement", ROULE_RT))
    if not ROULE_MIN <= rt <= ROULE_MAX:
        _faute(sid, f"mode quantite : duree_defilement {rt:g} s ; un defilement rapide dure "
                    f"de {ROULE_MIN:g} a {ROULE_MAX:g} s".replace(".", ","))
    dec = mb.get("decimales")
    if dec is None:
        dec = _decimales(v)
    return dep, v, fmt, int(dec), nature, rt


def Quantite(seg, cues):
    """Mode quantite : un nombre sans date. Il surgit a sa valeur de depart
    (0 par defaut), defile d'un trait rapide, en gris, et atteint la valeur
    sourcee sur son mot ; elle seule prend la couleur pleine. Aucune valeur
    intermediaire n'est presentee comme un fait : elles defilent en gris,
    trop vite pour etre lues, et aucune ne porte de date."""
    from components import Reveal
    dep, v, fmt, dec, nature, rt = lire_quantite(seg)
    c_fin = COULEURS[nature]

    def dessiner(s, couleur=INK):
        return txt(s, SZ_COMPTEUR, couleur, weight=SEMIBOLD)

    larg = max(dessiner(ecrire_montant(x, fmt, dec)).width for x in (dep, v))
    haut = dessiner(ecrire_montant(v, fmt, dec)).height
    titre = any(o.get("ancre") == "titre_haut" for o in seg.get("overlay_texte") or [])
    y = Y_QUANTITE - (0.15 if titre else 0.0)

    def caler(m):
        return m.move_to([0.0, y, 0])

    rev = Reveal(seg, cues, ["valeur"], t0=1.0 + rt, rt=rt, margin=0.6)
    t_fin = rev.t("valeur")
    t_dep = max(0.0, t_fin - rt)
    duree = t_fin - t_dep

    def u(t):
        return float(np.clip((t - t_dep) / duree, 0, 1)) if duree > 0 else 1.0

    def valeur(t):
        # Franc jusqu'au bout : rien ne traine pres de la valeur sourcee.
        x = rate_functions.ease_out_sine(u(t))
        return v if x >= 1.0 else dep + (v - dep) * x

    def couleur(t):
        if t < t_fin - 1e-9:
            return MUTED
        w = float(np.clip((t - t_fin) / FIGE_RT, 0, 1))
        return interpolate_color(ManimColor(MUTED), ManimColor(c_fin), w)

    montant = caler(dessiner(ecrire_montant(v, fmt, dec), c_fin))
    cues.partie("valeur", montant)
    cues.meta["compteur"] = {"mode": "quantite", "larges": (larg, 0.0), "y": (y, None),
                             "hauts": (haut, 0.0), "plages": [(t_dep, t_fin)],
                             "valeurs": [dep, v]}
    if nature != "neutre":
        cues.sens.append({"nom": "valeur", "nature": nature, "objets": [montant],
                          "montant": None})
    y_e = y - haut / 2 - ECART_ETIQ_Q
    cues.point("etiquette", (0.0, y_e))
    cues.anchor_align["etiquette"] = ORIGIN
    cues.anchor_widths["etiquette"] = FW - 2.0
    cues.anchor_colors["etiquette"] = INK_SOFT
    cues.meta.setdefault("tailles", {})["etiquette"] = SZ_BODY

    cues.meta["frame_end"] = 0.0
    cues.meta["first_data"] = t_dep
    tm = lambda t: ecrire_montant(valeur(t), fmt, dec)
    cues.at(t_dep, Defile(montant, tm, couleur, dessiner, caler, t_dep, entree=True), rt=duree)
    cues.at(t_fin, Defile(montant, tm, couleur, dessiner, caler, t_fin), rt=FIGE_RT)
    return montant


def ecrire_montant(v, fmt, dec):
    import nombres
    return nombres.fmt(v, fmt, dec)


def ecrire_temps(t, mode):
    import nombres
    n = int(round(t))
    if mode == "annee":
        return nombres.num(n, 0, group=False)
    return f"{nombres.num(n, 0)} {'an' if n <= 1 else 'ans'}"


class Defile(Animation):
    """Un texte qui change a chaque image : `texte(t)`, `couleur(t)`, pose
    par `caler`. L'objet construit porte l'etat final ; c'est lui que juge
    make check."""

    def __init__(self, m, texte, couleur, dessiner, caler, t0, entree=False, opacite=None, **kw):
        self.texte, self.couleur, self.dessiner, self.caler = texte, couleur, dessiner, caler
        self.t0, self.entree, self.opacite = float(t0), entree, opacite
        self._vus = {}
        super().__init__(m, rate_func=linear, introducer=True, **kw)

    def interpolate_mobject(self, alpha):
        t = self.t0 + alpha * self.run_time
        cle = (self.texte(t), ManimColor(self.couleur(t)).to_hex())
        if cle not in self._vus:
            self._vus[cle] = self.caler(self.dessiner(*cle))
        self.mobject.become(self._vus[cle])
        if self.opacite is not None:
            self.mobject.set_opacity(self.opacite(t))
        if self.entree and alpha < 1:
            # Arrivee : fondu et legere montee, a l'etat de depart.
            u = rate_functions.smooth(alpha)
            self.mobject.set_opacity(u).shift(DOWN * 0.18 * (1 - u))


def Compteur(seg, cues):
    """Parametres du brief :
      depart        {"valeur": v, "temps": t} : le montant et l'annee (ou la
                    duree) de depart, sources (R3).
      etapes        [{"valeur": v, "temps": t, "nature": n}], 1 a 4 : chaque
                    montant atteint, et quand. `nature` : "perte" (defaut si
                    le montant descend : NEG), "gain" (defaut s'il monte :
                    ambre), "neutre" (blanc).
      format        "euro" (defaut), "dollar", "nombre", "pct".
      decimales     (facultatif) : celles des valeurs du brief par defaut.
      temps         {"mode": "annee"} (defaut : « 2046 ») ou {"mode": "duree"}
                    (« 20 ans »).
      modele        {"formule": "composee" ou "simple", "taux": r} : le calcul
                    qui donne chaque montant intermediaire (r par unite de
                    temps, depuis le depart ; recalculable dans recherche.md).
      defilement    "par_annee" (defaut avec un modele : le temps avance d'une
                    unite a la fois, le montant est celui du modele) ou
                    "continu" (defaut sans modele, donnees observees : le
                    montant roule sans date intermediaire, la date passe a la
                    valeur sourcee suivante a son arrivee). "par_annee" sans
                    modele est refuse au check.
      interpolation "exponentielle" (defaut) ou "lineaire" : le roulement du
                    defilement continu, entre deux valeurs sourcees.
    Revelations : depart (le montant surgit), etape_k (le montant defile et
    atteint sa valeur sur son mot ; il part jusqu'a 6 s avant).
    Ancres d'overlay : etiquette (sous l'annee, trois mots au plus),
    titre_haut (facultatif), bas (la source).
    """
    from components import Reveal, CONTINUOUS_MAX, GAP
    sid = seg.get("id", "?")
    m_ = seg["manim_brief"].get("mode", "evolution")
    if m_ not in MODES:
        _faute(sid, f"mode {m_!r} inconnu ({', '.join(MODES)})")
    if m_ == "quantite":
        return Quantite(seg, cues)
    (v0, t0), etapes, fmt, dec, mode, interp = lire(seg)
    valeurs = [v0] + [e["valeur"] for e in etapes]
    temps = [t0] + [e["temps"] for e in etapes]

    def dessiner_m(s, couleur=INK):
        return txt(s, SZ_COMPTEUR, couleur, weight=SEMIBOLD)

    def dessiner_t(s, couleur=INK_SOFT):
        return txt(s, SZ_TEMPS, couleur)

    # Tout est centre sur le meme axe, celui de la valeur la plus longue :
    # montant, duree et etiquette restent alignes quand le montant perd un
    # chiffre (demande d'Alexandre du 12/12/2026). Chiffres de largeur egale.
    larg = max(dessiner_m(ecrire_montant(v, fmt, dec)).width for v in valeurs)
    haut_m = dessiner_m(ecrire_montant(valeurs[0], fmt, dec)).height
    titre = any(o.get("ancre") == "titre_haut" for o in seg.get("overlay_texte") or [])
    y_m = Y_MONTANT - (0.15 if titre else 0.0)
    X = 0.0

    def caler_m(m):
        return m.move_to([X, y_m, 0])

    larg_t = max(dessiner_t(ecrire_temps(t, mode)).width for t in temps)
    y_t = y_m - haut_m / 2 - ECART_TEMPS - dessiner_t("2046").height / 2

    def caler_t(m):
        return m.move_to([X, y_t, 0])

    keys = ["depart"] + [f"etape_{k}" for k in range(1, len(etapes) + 1)]
    rev = Reveal(seg, cues, keys, t0=1.0, rt=ENTREE_RT, margin=0.6)
    t_dep = rev.t("depart")

    # Calendrier des etapes : chaque defilement atteint sa valeur sur son mot
    # et part au plus tot a la fin du precedent, 6 s avant au plus.
    plages, libre = [], t_dep + ENTREE_RT + GAP
    for k in range(1, len(etapes) + 1):
        fin = rev.t(f"etape_{k}")
        debut = max(libre, fin - CONTINUOUS_MAX)
        if fin - debut < DEFILE_MIN:
            fin = debut + DEFILE_MIN
        plages.append((debut, fin))
        libre = fin + GAP

    def phase(t):
        """(k, u) : l'etape en cours (0 avant la premiere) et sa part faite."""
        for k, (a, b) in enumerate(plages, 1):
            if t < a:
                return k - 1, 1.0
            if t <= b:
                return k, rate_functions.smooth(float((t - a) / (b - a)))
        return len(plages), 1.0

    # Deux defilements (regle d'Alexandre du 12/12/2026) :
    # - par annee, avec un modele declare : le temps avance d'une unite a la
    #   fois et le montant est celui du modele a cet instant, recalculable ;
    # - continu, sans modele (donnees observees) : le montant roule d'une
    #   valeur sourcee a la suivante sans date intermediaire ; la date reste
    #   celle de la valeur de depart et passe a la suivante a son arrivee.
    modele = modele_de(seg)
    synchro = defilement_de(seg) == "par_annee" and modele is not None and not fautes_modele(seg)

    def instant(t):
        k, u = phase(t)
        if k == 0:
            return temps[0]
        if not synchro:
            return temps[k] if t >= plages[k - 1][1] - 1e-9 else temps[k - 1]
        x = temps[k - 1] + (temps[k] - temps[k - 1]) * u
        return min(temps[k - 1] + np.floor(x - temps[k - 1] + 1e-9), temps[k])

    def opacite_date(t):
        """Sans modele, aucune date a cote d'un montant intermediaire : elle
        s'efface au depart du roulement et revient a l'arrivee, avec la date
        de la valeur sourcee."""
        if synchro:
            return 1.0
        for a, b in plages:
            if a <= t < b:
                return float(max(0.0, 1.0 - (t - a) / DATE_FONDU))
            if b <= t < b + DATE_FONDU:
                return float((t - b) / DATE_FONDU)
        return 1.0

    def valeur(t):
        k, u = phase(t)
        if k == 0:
            return valeurs[0]
        if u >= 1.0:
            return valeurs[k]
        if synchro:
            return modele(instant(t))
        # Sans modele, le montant attend que la date se soit effacee.
        p0, p1 = plages[k - 1]
        u = rate_functions.smooth(float(np.clip((t - p0 - DATE_FONDU) / (p1 - p0 - DATE_FONDU),
                                                0, 1)))
        a, b = valeurs[k - 1], valeurs[k]
        return a * (b / a) ** u if interp == "exponentielle" else a + (b - a) * u

    def couleur(t):
        k = 0
        for j, (a, _) in enumerate(plages, 1):
            if t >= a:
                k = j
        if k == 0:
            return INK
        avant = INK if k == 1 else COULEURS[etapes[k - 2]["nature"]]
        v = float(np.clip((t - plages[k - 1][0]) / VIRAGE, 0, 1))
        return interpolate_color(ManimColor(avant), ManimColor(COULEURS[etapes[k - 1]["nature"]]),
                                 v)

    # Etat final, tel que le plan le laisse : c'est lui que les controles
    # jugent. Les etats de fin d'etape sont dessines par la meme fonction.
    fin_plan = cues.dur
    montant = caler_m(dessiner_m(ecrire_montant(valeur(fin_plan), fmt, dec), couleur(fin_plan)))
    annee = caler_t(dessiner_t(ecrire_temps(instant(fin_plan), mode)))
    cues.partie("montant", montant, annee)
    cues.meta["compteur"] = {"plages": plages, "valeurs": valeurs, "temps": temps,
                             "larges": (larg, larg_t), "y": (y_m, y_t),
                             "hauts": (haut_m, annee.height), "synchro": synchro}
    for k, e in enumerate(etapes, 1):
        if e["nature"] == "neutre":
            continue
        etat = caler_m(dessiner_m(ecrire_montant(valeurs[k], fmt, dec), COULEURS[e["nature"]]))
        cues.sens.append({"nom": f"etape_{k}", "nature": e["nature"], "objets": [etat],
                          "montant": None})

    # Etiquette : sous l'annee, centree.
    y_e = y_t - annee.height / 2 - ECART_ETIQUETTE
    cues.point("etiquette", (0.0, y_e))
    cues.anchor_align["etiquette"] = ORIGIN
    cues.anchor_widths["etiquette"] = FW - 2.0
    cues.anchor_colors["etiquette"] = INK_SOFT
    cues.meta.setdefault("tailles", {})["etiquette"] = SZ_BODY

    # --- calendrier ----------------------------------------------------------
    cues.meta["frame_end"] = 0.0
    cues.meta["first_data"] = t_dep
    # Le montant et l'annee surgissent a l'etat de depart, puis chaque
    # defilement est une animation : entre deux, rien ne bouge (R6 le voit).
    # L'objet construit est l'etat final.
    tm = lambda t: ecrire_montant(valeur(t), fmt, dec)
    tt = lambda t: ecrire_temps(instant(t), mode)
    gris = lambda t: INK_SOFT
    cues.at(t_dep, Defile(montant, tm, couleur, dessiner_m, caler_m, t_dep, entree=True),
            Defile(annee, tt, gris, dessiner_t, caler_t, t_dep, entree=True), rt=ENTREE_RT)
    for a, b in plages:
        cues.at(a, Defile(montant, tm, couleur, dessiner_m, caler_m, a),
                Defile(annee, tt, gris, dessiner_t, caler_t, a, opacite=opacite_date), rt=b - a)
        if not synchro:
            cues.at(b, Defile(annee, tt, gris, dessiner_t, caler_t, b, opacite=opacite_date),
                    rt=DATE_FONDU)
    return montant


def fautes_compteur(seg, cues):
    """Controles propres a la famille (appeles par build.collisions) : les
    ancres admises, une seule etiquette, le montant et l'annee dans l'image a
    0,15 du bord, et a 0,15 du titre et de l'etiquette, quelle que soit la
    valeur affichee (le plus large des montants du brief)."""
    fautes = []
    ov = seg.get("overlay_texte") or []
    for o in ov:
        if o.get("ancre") not in ANCRES:
            fautes.append(f"overlay sur l'ancre {o.get('ancre')!r} : un compteur ne porte qu'une "
                          f"etiquette, un titre facultatif et une source - pas d'encart")
    n = sum(1 for o in ov if o.get("ancre") == "etiquette")
    if n > 1:
        fautes.append(f"{n} etiquettes : un compteur en porte une seule")
    if seg["manim_brief"].get("mode", "evolution") != "quantite":
        fautes += fautes_modele(seg)
    info = cues.meta.get("compteur")
    if not info:
        return fautes
    (larg, larg_t), (y_m, y_t) = info["larges"], info["y"]
    h_m, h_t = info["hauts"]
    boites = {"montant": (-larg / 2, larg / 2, y_m - h_m / 2, y_m + h_m / 2)}
    if y_t is not None:
        boites["annee"] = (-larg_t / 2, larg_t / 2, y_t - h_t / 2, y_t + h_t / 2)
    for nom, (x0, x1, b, h) in boites.items():
        if x0 < -FW / 2 + MARGE or x1 > FW / 2 - MARGE or b < -FH / 2 + MARGE \
                or h > FH / 2 - MARGE:
            fautes.append(f"{nom} sort de l'image ou en serre le bord de moins de "
                          f"{MARGE:.2f}".replace(".", ","))
    if "annee" in boites and boites["montant"][2] - boites["annee"][3] < MARGE:
        fautes.append("le montant et l'annee se serrent de moins de 0,15")
    return fautes

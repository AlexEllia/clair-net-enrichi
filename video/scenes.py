# -*- coding: utf-8 -*-
"""Scene d'un segment : fond, visuel, overlays, et l'ordonnanceur qui les joue.

Un segment = un plan. Sa duree est celle du fichier audio correspondant ;
le montage final se contente de coller les plans bout a bout.
"""

import json
import re
import sys

from manim import *
import numpy as np

from style import (BG, BG_LIFT, INK, INK_SOFT, MUTED, RULE_SOFT, CONTRIB,
                   INTEREST, NEG, TEAL, FW, FH, Y_TOP, Y_BOTTOM, X_LEFT,
                   SZ_TITLE, SZ_BIG, SZ_HUGE, SZ_BODY, SZ_LABEL, SZ_SOURCE,
                   txt, titre, fade_up)
from components import (COMPONENTS, Cues, ENCART_RULE, ENCART_X, ENCART_W, ENCART_H,
                        ENCART_Y, ENCART_GAUCHE, GRAPHE_DROITE, ENCART_SORTIE, TYPO_PAS, TYPO_Y, TYPO_H,
                        MARGE_ENCART, reserve_encarts)

Z_BACK, Z_AMB, Z_PLOT, Z_OVER = -100, -50, 0, 50


# =============================================================================
# Fond et ambiances
# =============================================================================

def backdrop():
    base = Rectangle(width=FW + 0.4, height=FH + 0.4, fill_opacity=1, stroke_width=0)
    base.set_color(BG)
    halo = Rectangle(width=FW + 0.4, height=FH + 0.4, stroke_width=0, fill_opacity=0.55)
    halo.set_color_by_gradient(BG_LIFT, BG)
    g = VGroup(base, halo)
    g.set_z_index(Z_BACK)
    return g


def _drifter(mob, home, amp, speed, phase):
    """Derive lente et bouclee autour d'un point d'ancrage."""
    def upd(m, dt):
        m.clock = getattr(m, "clock", phase) + dt * speed
        m.move_to(home + np.array([np.cos(m.clock) * amp[0],
                                   np.sin(m.clock * 0.73) * amp[1], 0.0]))
    mob.add_updater(upd)
    return mob


def ambience_field(seg):
    """`fond_anime` : champ de points en derive lente. Calme, tres peu contraste."""
    rng = np.random.default_rng(abs(hash(seg["id"])) % 10_000)
    g = VGroup()
    for _ in range(64):
        x = rng.uniform(-FW / 2 + 0.3, FW / 2 - 0.3)
        y = rng.uniform(-FH / 2 + 0.3, FH / 2 - 0.3)
        r = rng.uniform(0.018, 0.055)
        col = INTEREST if rng.random() < 0.22 else CONTRIB
        d = Dot([x, y, 0], radius=r, color=col, fill_opacity=rng.uniform(0.10, 0.34))
        _drifter(d, np.array([x, y, 0.0]),
                 (rng.uniform(0.10, 0.34), rng.uniform(0.08, 0.26)),
                 rng.uniform(0.10, 0.28), rng.uniform(0, 6.28))
        g.add(d)
    for _ in range(3):
        y = rng.uniform(-2.6, 2.6)
        ln = Line([-FW / 2 - 1, y, 0], [FW / 2 + 1, y, 0],
                  stroke_color=RULE_SOFT, stroke_width=1.4)
        _drifter(ln, np.array([0.0, y, 0.0]), (0.0, 0.22), rng.uniform(0.06, 0.14),
                 rng.uniform(0, 6.28))
        g.add(ln)
    g.set_z_index(Z_AMB)
    return g


def ambience_horizon(seg):
    """`broll` : bandes d'horizon en parallaxe.

    Pas de rushes : la chaine est faceless et le dossier ne contient aucune
    banque d'images. On tient le plan avec une texture generee, plus sobre
    qu'un fond anime, pour laisser la voix porter.
    """
    rng = np.random.default_rng(abs(hash(seg["id"])) % 10_000 + 5)
    g = VGroup()
    for k in range(6):
        y0 = -2.9 + k * 0.95
        amp = 0.16 + 0.10 * k
        freq = 0.42 + 0.16 * rng.random()
        ph = rng.uniform(0, 6.28)
        xs = np.linspace(-FW / 2 - 2.2, FW / 2 + 2.2, 90)
        pts = [np.array([x, y0 + amp * np.sin(freq * x + ph), 0.0]) for x in xs]
        curve = VMobject(stroke_color=CONTRIB if k % 2 else INTEREST,
                         stroke_width=1.8 + 0.35 * k,
                         stroke_opacity=0.10 + 0.035 * k)
        curve.set_points_smoothly(pts)
        speed = 0.055 + 0.030 * k          # parallaxe : le proche va plus vite
        home = curve.get_center().copy()

        def upd(m, dt, s=speed, h=home):
            m.clock = getattr(m, "clock", 0.0) + dt * s
            m.move_to(h + np.array([np.sin(m.clock) * 1.5, np.cos(m.clock * 0.6) * 0.10, 0.0]))
        curve.add_updater(upd)
        g.add(curve)
    g.set_z_index(Z_AMB)
    return g


def ambience_type(seg):
    """`typo_cinetique` : un filet horizontal qui se trace sous le texte."""
    rule = Line([-3.4, -1.55, 0], [3.4, -1.55, 0], stroke_color=RULE_SOFT, stroke_width=2)
    rule.set_z_index(Z_AMB)
    return VGroup(rule)


# =============================================================================
# Overlays  -  le texte a l'ecran, tel qu'ecrit dans script.json
# =============================================================================

SPLIT_DOT = "·"      # separateur de valeurs successives
ARROW = "→"          # consequence : deux temps


def _fit(m, max_w):
    if m.width > max_w:
        m.scale_to_fit_width(max_w)
    return m


PLOT_H_MAX = 5.2     # hauteur maximale d'un titre d'axe vertical


def _fit_h(m, max_h):
    if m.height > max_h:
        m.scale_to_fit_height(max_h)
    return m


def _opacity(m, value):
    """Transition d'opacite sur un objet deja pose dans la scene.

    Volontairement pas `m.animate.set_opacity(...)` : deux `.animate` sur le
    meme objet se partagent l'unique attribut `target` et le second ecrase la
    cible du premier. Ici chaque animation porte sa propre copie.
    """
    return Transform(m, m.copy().set_opacity(value))


def _mots(s):
    """Les mots d'un texte, coupe aux seules espaces ordinaires : un nombre
    reste entier, avec son unite (nombres.insecables, regle du 17/11/2026),
    et une espace insecable ecrite par le script n'est pas une coupure."""
    import nombres
    return [w for w in re.split(r"[ \t\r\n]+", nombres.insecables(s)) if w]


def _wrap(s, width):
    """Retour a la ligne sur mots, pour les encarts etroits."""
    words, lines, cur = _mots(s), [], ""
    for w in words:
        cand = (cur + " " + w).strip()
        if len(cand) > width and cur:
            lines.append(cur)
            cur = w
        else:
            cur = cand
    if cur:
        lines.append(cur)
    return "\n".join(lines)


PONCTUATION = ("?", "!", ":", ";", "%", "»", "€", "$")


def _wrap_equilibre(s, width):
    """Retour a la ligne des encarts : autant de lignes que `_wrap`, mais de
    longueurs voisines, et jamais un signe de ponctuation ni un mot d'un ou
    deux caracteres seul en derniere ligne (« Et si on le place / ? »,
    « Encore 7 fois sur / 10 »)."""
    mots = []
    for w in _mots(s):
        if mots and (w in PONCTUATION or mots[-1] in ("«", "≈")):
            mots[-1] += "\ue000" + w        # liaison : le signe suit son mot (split()
                                            # couperait sur une espace insecable)
        else:
            mots.append(w)
    colle = " ".join(mots)
    lignes = _wrap(colle, width).splitlines()
    n = len(lignes)
    if n > 1:
        for l in range(max(len(m) for m in mots), width + 1):
            essai = _wrap(colle, l).splitlines()
            if len(essai) == n:
                lignes = essai
                break
    return "\n".join(lignes).replace("\ue000", " ")


def _scrim(m, pad=0.34):
    s = RoundedRectangle(width=m.width + 2 * pad, height=m.height + 1.3 * pad,
                         corner_radius=0.16, fill_color=BG, fill_opacity=0.62,
                         stroke_width=0)
    s.move_to(m).set_z_index(Z_OVER - 1)
    return s


class Efface(Animation):
    """Sortie en fondu d'un objet deja a l'ecran, qui y reste, invisible.

    Introductrice, comme tout ce qui touche un objet pose plus tard dans le
    plan : un FadeOut ordinaire le montrerait des la premiere image."""

    def __init__(self, m, **kw):
        self.base = m.copy()
        super().__init__(m, introducer=True, **kw)

    def interpolate_mobject(self, alpha):
        self.mobject.become(self.base)
        self.mobject.fade(self.rate_func(alpha))


def _marque(m, role, o):
    """Dit a make check ce qu'est cet objet : un encart ou un libelle."""
    m.role, m.nom = role, f"{o['ancre']} « {o['texte_fr']} »"
    return m


def _boite(m):
    return (m.get_left()[0], m.get_right()[0], m.get_bottom()[1], m.get_top()[1])


def _recouvre(a, b):
    """Aire commune de deux boites (x0, x1, y0, y1)."""
    w = min(a[1], b[1]) - max(a[0], b[0])
    h = min(a[3], b[3]) - max(a[2], b[2])
    return w * h if w > 0 and h > 0 else 0.0


def _places(cues, anchor, t):
    """Centres possibles du libelle `t`, par ordre de preference. Le premier
    est sa place habituelle ; les suivants dependent de sa taille : le libelle
    se tient a 0,25 de ce qu'il nomme, sans jamais le toucher."""
    x, y, _ = cues.points[anchor]
    out = [np.array([x, y, 0.0])]
    geo = cues.anchor_geo.get(anchor)
    if ENCART_RULE == "v1" or geo is None:
        return out
    w, h = t.width, t.height
    if geo[0] == "noeud":
        _, c, r = geo[:3]
        if h > 0.4:
            out[0] = c + DOWN * (r + 0.21 + h / 2)        # deux lignes : vers le bas
        out += [c + UP * (r + 0.21 + h / 2),
                c + RIGHT * (r + 0.25 + w / 2), c + LEFT * (r + 0.25 + w / 2)]
        if len(geo) > 3:
            # Ordre prefere par le composant (Scene : un objet pose sur un
            # plateau se nomme d'abord du cote exterieur).
            places = dict(zip(("bas", "haut", "droite", "gauche"), out))
            out = [places[k] for k in geo[3]]
    else:
        _, mid, n, montant = geo
        ext = abs(n[0]) * w / 2 + abs(n[1]) * h / 2
        out += [mid + n * ((0.62 if montant else 0.25) + ext),
                mid + n * ((0.82 if montant else 0.25) + ext),
                mid - n * (0.25 + ext),
                mid + n * ((1.0 if montant else 0.6) + ext)]
    return out


MONTEE_LIBELLE = 0.2   # un nom de noeud ou de lien monte de 0,2 en apparaissant


def _recouvre_net(a, b, tol=0.03):
    """Aire commune de deux boites qui se recouvrent de plus de `tol` dans
    les deux sens (meme seuil que make check)."""
    w = min(a[1], b[1]) - max(a[0], b[0])
    h = min(a[3], b[3]) - max(a[2], b[2])
    return w * h if w > tol and h > tol else 0.0


def _poser_libelle(cues, anchor, texte, taille, couleur, graisse, poses, limites):
    """Le libelle d'un noeud ou d'un lien, la ou il ne recouvre rien.

    Essais, dans l'ordre : sa place habituelle sur une ligne, puis les autres
    places autour de ce qu'il nomme (au-dessus, a droite, a gauche du noeud ;
    de l'autre cote du lien), puis les memes sur deux lignes, puis, si tout
    recouvre encore quelque chose, sur trois lignes. Le premier essai
    qui ne touche ni un noeud, ni un lien, ni un montant, ni un libelle deja
    pose, ni la colonne des encarts, ni le bord de l'image est retenu ; a
    defaut, celui qui recouvre le moins. La taille des lettres ne change pas.

    Un libelle deja pose et la colonne des encarts se tiennent a MARGE_ENCART
    (0,15) au moins, comme make check l'exige : il ne suffit pas de ne pas
    les toucher.

    Deux paliers : d'abord une place qui respecte aussi la marge ; a defaut,
    une place qui au moins ne recouvre rien ; jamais un recouvrement echange
    contre une marge. La montee du nom quand il apparait n'est pas jugee ici :
    le placement ignore l'ordre d'arrivee des elements, et un critere sans lui
    deplacerait des noms que make check accepte (EP001c S12, « Loyers »). Le
    controle en mouvement de make check, lui, la juge et nomme le libelle."""
    v1 = ENCART_RULE == "v1"
    large = cues.anchor_widths.get(anchor, 4.0)
    textes = [texte]
    if " " in texte.strip() and not v1:
        # Deux lignes ; un nombre insecable (« 7 fois ») peut en demander une
        # troisieme a cette largeur : on l'elargit alors jusqu'a tenir en deux.
        largeur = max(len(texte) // 2 + 2, 8)
        deux = _wrap(texte, largeur)
        while len(deux.splitlines()) > 2 and largeur < len(texte):
            largeur += 1
            deux = _wrap(texte, largeur)
        textes.append(deux)
    obstacles = [b for _, b in cues.obstacles]
    montants = [b for nom, b in cues.obstacles if nom.startswith("montant du lien")]
    m = MARGE_ENCART - 1e-6
    xg, xd, yb, yh, encarts = limites
    best = None
    for s_ in textes + [None]:
        if s_ is None:
            # Dernier recours (17/11/2026) : trois lignes, et seulement si une
            # et deux lignes recouvrent encore quelque chose. Un nombre
            # insecable (« 7 fois ») elargit le bloc de deux lignes ; plus
            # etroit sur trois, il tient entre le lien et le noeud voisin
            # (EP004 S02). Un nom qui ne fait que serrer un autre de trop pres
            # reste sur deux lignes : aucun plan valide ne change.
            if v1 or best is None or best[0][0] == 0.0 or len(_mots(texte)) < 3:
                break
            largeur = max(len(texte) // 3 + 1, 6)
            s_ = _wrap(texte, largeur)
            while len(s_.splitlines()) > 3 and largeur < len(texte):
                largeur += 1
                s_ = _wrap(texte, largeur)
            if len(s_.splitlines()) != 3:
                break
        lignes = s_.splitlines()
        if len(lignes) > 1:
            t = VGroup(*[txt(l, taille, couleur, weight=graisse) for l in lignes])
            t.arrange(DOWN, buff=0.08)
        else:
            t = txt(s_, taille, couleur, weight=graisse)
        _fit(t, large)
        for c in _places(cues, anchor, t):
            t.move_to(c)
            if v1:
                return t
            b = _boite(t)
            # Palier 1 : ce que make check refuse quel que soit le script -
            # un recouvrement, une sortie du cadre.
            dur = sum(_recouvre(b, o) for o in obstacles + poses)
            dur += 10 * (max(xg - b[0], 0) + max(b[1] - xd, 0)
                         + max(yb - b[2], 0) + max(b[3] - yh, 0))
            # Palier 2 : la marge de 0,15, comme make check la juge ; et le
            # montant d'un lien, deja ecrit quand le nom apparait, que le nom
            # ne doit pas croiser en montant (0,2 ; visible sur 80 % du chemin).
            large_b = (b[0] - m, b[1] + m, b[2] - m, b[3] + m)
            doux = sum(_recouvre(large_b, o) for o in poses)
            monte = (b[0], b[1], b[2] - 0.8 * MONTEE_LIBELLE, b[3])
            doux += sum(_recouvre_net(monte, o) for o in montants)
            doux += sum(_recouvre(large_b, o) for o in encarts)
            cout = (round(dur, 9), round(doux, 9))
            if cout == (0.0, 0.0):
                return t
            if best is None or cout < best[0]:
                best = (cout, t.copy())
    return best[1]


def _boites_encarts(ctr):
    """Boites des encarts lateraux (regle v2-zone), calculees comme la section
    « centre » les posera : les noms de Flux s'en tiennent a la marge."""
    if ENCART_RULE == "v1":
        return []
    out = []
    for i, o in enumerate(ctr):
        t = _fit(txt(_wrap_equilibre(o["texte_fr"], 18), SZ_BODY, INK, weight=SEMIBOLD),
                 ENCART_W - 0.7)
        w, h = t.width + 0.7, t.height + 0.6
        if h > ENCART_H:
            w, h = w * ENCART_H / h, ENCART_H
        x, y = ENCART_X, ENCART_Y[i % 3]
        out.append((x - w / 2, x + w / 2, y - h / 2, y + h / 2))
    return out


def series_des_legendes(legs, ordre, n):
    """Indice de la serie que nomme chaque legende (regle du 17/11/2026 : la
    pastille prend la couleur de SA serie, quel que soit l'ordre des
    legendes). `"serie": k` sur la legende le dit expressement ; sinon,
    quand le composant donne l'ordre d'arrivee de ses series (`ordre`,
    LineChart), la premiere legende a paraitre nomme la premiere serie a se
    tracer, et ainsi de suite ; a defaut, l'ordre d'ecriture, comme avant."""
    out = [None] * len(legs)
    for i, o in enumerate(legs):
        k = o.get("serie")
        if isinstance(k, int) and not isinstance(k, bool) and 1 <= k <= max(n, 1):
            out[i] = k - 1
    libres = [k for k in (ordre if ordre is not None else range(max(n, len(legs))))
              if k not in out]
    libres += [k for k in range(len(legs)) if k not in libres and k not in out]
    reste = [i for i in range(len(legs)) if out[i] is None]
    if ordre is not None:
        reste.sort(key=lambda i: (float(legs[i].get("t_rel_s", 0.0)), i))
    for i, k in zip(reste, libres):
        out[i] = k
    return [k if k is not None else i for i, k in enumerate(out)]


def add_overlays(seg, cues, visual):
    """Depose les `overlay_texte` selon leur ancre et le type visuel du plan.

    Une Scene qui continue la precedente (`suite`, 12/12/2026) :
    les textes poses avant la fin du fondu enchaine (titre, source, deja a
    l'ecran dans le plan qui precede) y sont deja, sans fondu d'entree - la
    coupe ne se voit pas."""
    from briefs import FONDU_PLANS
    # Noms des objets d'une Scene (16/12/2026) : des libelles sur objet_k,
    # poses comme ceux que le script ecrit.
    noms = cues.meta.get("noms_objets") if hasattr(cues, "meta") else None
    if noms:
        seg = dict(seg, overlay_texte=list(seg.get("overlay_texte") or []) + list(noms))
    out = _add_overlays(seg, cues, visual)
    # Un cadre d'accent englobe le nom de son element (16/12/2026).
    from components import englober_noms
    englober_noms(cues)
    if (seg.get("manim_brief") or {}).get("suite"):
        garder = []
        for t, anims, rt in cues.items:
            if t <= FONDU_PLANS + 1e-3:
                restent = []
                for a in anims:
                    m = getattr(a, "mobject", None)
                    if m is not None and getattr(m, "role", None) == "libelle":
                        cues.static.append(m)
                    else:
                        restent.append(a)
                anims = restent
            if anims:
                garder.append((t, anims, rt))
        cues.items[:] = garder
    return out


def _add_overlays(seg, cues, visual):
    """Depose les `overlay_texte` selon leur ancre et le type visuel du plan."""
    items = seg.get("overlay_texte") or []
    if not items:
        return VGroup()

    big = visual in ("typo_cinetique", "fond_anime", "broll")
    out = VGroup()

    by = {}
    for o in items:
        by.setdefault(o["ancre"], []).append(o)

    # --- titre_haut ----------------------------------------------------------
    for o in by.get("titre_haut", []):
        t = _fit(titre(o["texte_fr"], SZ_TITLE, INK), FW - 2.4)
        t.move_to([0, Y_TOP, 0]).set_z_index(Z_OVER)
        _marque(t, "libelle", o)
        cues.at(cues.late(o["t_rel_s"], 1.0), fade_up(t), rt=0.6)
        out.add(t)

    # --- axe_x / axe_y : titres d'axes, poses sur les ancres du composant ----
    for anchor in ("axe_x", "axe_y"):
        for o in by.get(anchor, []):
            s = o["texte_fr"]
            first = next((c for c in s if c.isalpha()), "")
            if first and not first.isupper():
                print(f"[ATTENTION] {seg.get('id')} : libelle {anchor} sans majuscule "
                      f"initiale : {s!r} (laisse tel quel)", file=sys.stderr, flush=True)
            if anchor not in cues.points:
                print(f"[ATTENTION] {seg.get('id')} : le composant n'exporte pas l'ancre "
                      f"{anchor!r}, libelle {s!r} non pose", file=sys.stderr, flush=True)
                continue
            x, y, rot = cues.points[anchor]
            t = txt(s, SZ_LABEL, INK_SOFT)
            if rot:
                t.rotate(rot * DEGREES)
                _fit_h(t, PLOT_H_MAX)
            else:
                _fit(t, FW - 2.4)
            t.move_to([x, y, 0]).set_z_index(Z_OVER)
            _marque(t, "libelle", o)
            cues.at(cues.late(o["t_rel_s"], 0.8), FadeIn(t), rt=0.5)
            out.add(t)

    # --- ancres nommees des familles pilotes ---------------------------------
    # Comparaison exporte option_k (le nom de l'option, au-dessus de sa
    # colonne), Flux exporte noeud_k (sous le noeud) et lien_k (le long du
    # lien). Le composant n'ecrit aucun mot (R7) : ces noms passent ici.
    reserve = visual == "manim" and reserve_encarts(cues)
    poses = []
    # A droite, la colonne des encarts : ne jamais y entrer ; et se tenir a la
    # marge de 0,15 des encarts eux-memes quand c'est possible (dernier terme).
    limites = (-FW / 2 + 0.25, (ENCART_GAUCHE - 0.05) if reserve else FW / 2 - 0.25,
               Y_BOTTOM + (0.05 if by.get("bas") else -0.25),
               Y_TOP - (0.42 if by.get("titre_haut") else -0.3),
               _boites_encarts(by.get("centre", [])) if reserve else [])
    # Les noms des noeuds d'abord : ils ont moins de places possibles que
    # ceux des liens, qui les contournent ensuite.
    ordre = sorted((a for a in by if re.fullmatch(r"(option|noeud|lien|objet|action)_\d+", a)
                    or a in cues.anchor_align),
                   key=lambda a: (a.startswith("lien"), a))
    # Noms d'une meme rangee (colonnes d'une Cascade) : une seule taille, celle
    # du plus contraint, comme pour les sources.
    k_noms = 1.0
    if cues.meta.get("noms_meme_taille"):
        k_noms = min([1.0] + [cues.anchor_widths.get(a, 4.0) / txt(o["texte_fr"], SZ_LABEL).width
                              for a in ordre if a in cues.anchor_align for o in by[a]])
    for anchor in ordre:
        for o in by[anchor]:
            if anchor not in cues.points:
                print(f"[ATTENTION] {seg.get('id')} : le composant n'exporte pas l'ancre "
                      f"{anchor!r}, libelle {o['texte_fr']!r} non pose", file=sys.stderr,
                      flush=True)
                continue
            x, y, _ = cues.points[anchor]
            option = anchor.startswith("option")
            if option:
                t = txt(o["texte_fr"], SZ_BODY, cues.anchor_colors.get(anchor, INK),
                        weight=SEMIBOLD)
                _fit(t, cues.anchor_widths.get(anchor, 4.0))
                # Centre sur son ancre ; cale sur un bord quand le composant le
                # dit (nom d'une ligne de reference, au bout gauche de la ligne).
                t.move_to([x, y, 0], aligned_edge=cues.anchor_align.get(anchor, ORIGIN))
            elif anchor in cues.anchor_align:
                # Ancre posee telle quelle par le composant (Erosion : capital,
                # perte_k, cumul ; Cascade : depart, marche_k, arrivee), calee
                # sur le bord qu'il indique.
                coul = cues.anchor_colors.get(anchor, INK_SOFT)
                t = txt(o["texte_fr"], cues.meta.get("tailles", {}).get(anchor, SZ_LABEL), coul)
                large = cues.anchor_widths.get(anchor, 4.0)
                cale = cues.anchor_align[anchor]
                if cues.meta.get("noms_meme_taille"):
                    t.scale(k_noms)
                    t.move_to([x, y, 0], aligned_edge=cale)
                elif (anchor in cues.meta.get("noms_sur_deux_lignes", ()) and t.width > large
                      and " " in o["texte_fr"].strip()):
                    # Trop long pour sa place : sur deux lignes plutot qu'en
                    # petit. Le bloc pend sous la ligne qu'il aurait occupee.
                    haut_ligne = y + t.height / 2
                    texte = o["texte_fr"].strip()
                    for largeur in range(max(len(texte) // 2, 8), len(texte) + 1):
                        lignes = _wrap_equilibre(texte, largeur)
                        if len(lignes.splitlines()) <= 2:
                            break
                    t = VGroup(*[txt(l, SZ_LABEL, coul) for l in lignes.splitlines()])
                    t.arrange(DOWN, buff=0.06, aligned_edge=LEFT if cale is LEFT else ORIGIN)
                    _fit(t, large)
                    bord = UL if cale is LEFT else (UR if cale is RIGHT else UP)
                    t.move_to([x, haut_ligne, 0], aligned_edge=bord)
                else:
                    _fit(t, large)
                    t.move_to([x, y, 0], aligned_edge=cale)
            else:
                t = _poser_libelle(cues, anchor, o["texte_fr"], SZ_LABEL,
                                   cues.anchor_colors.get(anchor, INK_SOFT), NORMAL,
                                   poses, limites)
                poses.append(_boite(t))
            t.set_z_index(Z_OVER)
            _marque(t, "libelle", o)
            # Un nom sans declencheur arrive avec ce qu'il nomme, quand le
            # composant le dit (colonne d'une Comparaison construite d'avance).
            at = o["t_rel_s"]
            if not o.get("declencheur") and anchor in cues.anchor_times:
                at = cues.anchor_times[anchor]
            # Jamais avant ce qu'il legende (Image : la legende `lieu` entre
            # avec l'image, 12/12/2026).
            at = max(at, cues.meta.get("pas_avant", {}).get(anchor, 0.0))
            cues.at(cues.late(at, 0.8), fade_up(t, MONTEE_LIBELLE), rt=0.5)
            out.add(t)

    # --- source_g : la source de chaque barre, sous sa categorie (Bars) ------
    # Elle apparait a la fin de la croissance de la barre (cues.anchor_times),
    # en fondu de 0,4 s, et reste jusqu'a la fin du plan. Une source deja
    # posee sous une barre precedente ne se repete pas. Ces sources remplacent
    # la source globale (« bas »).
    seen, posees = set(), []
    src = sorted((a for a in by if re.fullmatch(r"source_\d+", a)), key=lambda a: int(a[7:]))
    for anchor in src:
        for o in by[anchor]:
            s = o["texte_fr"].strip()
            if s in seen:
                continue
            if anchor not in cues.points:
                print(f"[ATTENTION] {seg.get('id')} : le composant n'exporte pas l'ancre "
                      f"{anchor!r}, source {s!r} non posee", file=sys.stderr, flush=True)
                continue
            seen.add(s)
            t = VGroup(*[txt(l, SZ_SOURCE, MUTED) for l in _wrap(s, 22).splitlines()])
            t.arrange(DOWN, buff=0.07)          # lignes centrees l'une sous l'autre
            posees.append((anchor, o, t))
    # Une seule taille pour toutes les sources du plan : la plus contrainte.
    k = min([1.0] + [cues.anchor_widths.get(a, 2.4) / t.width for a, _, t in posees])
    for anchor, o, t in posees:
        t.scale(k)
        x, y, _ = cues.points[anchor]
        t.move_to([x, y, 0], aligned_edge=UP).set_z_index(Z_OVER)
        _marque(t, "libelle", o)
        at = cues.anchor_times.get(anchor, o["t_rel_s"])
        cues.at(cues.late(at, 0.5), FadeIn(t), rt=0.4)
        out.add(t)

    # --- bas : sources et mentions ------------------------------------------
    for o in ([] if seen else by.get("bas", [])):
        t = _fit(txt(o["texte_fr"], SZ_SOURCE, cues.meta.get("couleur_source", MUTED)),
                 FW - 1.8)
        t.move_to([0, Y_BOTTOM - 0.44, 0]).set_z_index(Z_OVER)
        _marque(t, "libelle", o)
        cues.at(cues.late(o["t_rel_s"], 0.8), FadeIn(t), rt=0.5)
        out.add(t)

    # --- legende -------------------------------------------------------------
    # Sur un graphe, la legende passe en bandeau au-dessus de l'aire de trace :
    # empilee a gauche, elle heurtait les libelles de l'axe des ordonnees.
    legs = by.get("legende", [])
    cols = list(cues.legend_colors) or (
        [CONTRIB, NEG, TEAL] if big else [CONTRIB, INTEREST, NEG])
    rows = []
    series = series_des_legendes(legs, getattr(cues, "legend_order", None), len(cols))
    for i, o in enumerate(legs):
        chip = RoundedRectangle(width=0.26, height=0.26, corner_radius=0.06,
                                fill_color=cols[series[i] % len(cols)], fill_opacity=1,
                                stroke_width=0)
        lab = txt(o["texte_fr"], SZ_BODY if big else SZ_LABEL, INK if big else INK_SOFT)
        rows.append(VGroup(chip, lab).arrange(RIGHT, buff=0.24))
        rows[-1].serie = series[i]

    if rows and big:
        for i, row in enumerate(rows):
            _fit(row, FW - 3.0)
            row.move_to([0, 0.55 - 1.35 * i, 0])
    elif rows:
        band = VGroup(*rows).arrange(RIGHT, buff=0.9)
        # Avec des encarts, la legende reste au-dessus du graphique, a gauche
        # de leur colonne.
        _fit(band, (GRAPHE_DROITE - X_LEFT) if reserve else FW - 1.8)
        # Sous le titre quand il y en a un : au meme niveau, ils se chevauchent.
        band.move_to([(X_LEFT + GRAPHE_DROITE) / 2 if reserve else 0,
                      Y_TOP - (0.80 if by.get("titre_haut") else 0.05), 0])

    for row, o in zip(rows, legs):
        row.set_z_index(Z_OVER)
        _marque(row, "libelle", o)
        cues.at(cues.late(o["t_rel_s"], 0.9), fade_up(row, 0.2), rt=0.55)
        out.add(row)

    # --- centre --------------------------------------------------------------
    ctr = by.get("centre", [])
    if not ctr:
        return out

    if not big:
        # Un graphe occupe deja le centre : le propos passe en encart lateral.
        # Regle « v2-zone » : la colonne de droite leur est reservee (le
        # graphique s'arrete avant, components.reserve_encarts) ; trois
        # emplacements, et le quatrieme encart prend celui du plus ancien, qui
        # sort en fondu juste avant. « v1 » : par-dessus le graphique, empiles
        # sans limite.
        v1 = ENCART_RULE == "v1"
        cartes = []
        for i, o in enumerate(ctr):
            t = _fit(txt((_wrap if v1 else _wrap_equilibre)(o["texte_fr"], 18), SZ_BODY,
                         INK, weight=SEMIBOLD), 3.7 if v1 else ENCART_W - 0.7)
            card = RoundedRectangle(width=t.width + 0.7, height=t.height + 0.6,
                                    corner_radius=0.14, fill_color=BG_LIFT,
                                    fill_opacity=0.92, stroke_color=INTEREST,
                                    stroke_width=2)
            grp = VGroup(card, t)
            t.move_to(card)
            if v1:
                grp.move_to([4.15, 1.4 - 1.9 * i, 0])
            else:
                if grp.height > ENCART_H:
                    grp.scale_to_fit_height(ENCART_H)
                grp.move_to([ENCART_X, ENCART_Y[i % 3], 0])
            grp.set_z_index(Z_OVER)
            _marque(grp, "encart", o)
            at = cues.late(o["t_rel_s"], 1.2)
            if not v1 and i >= 3:
                ancien, depuis = cartes[i - 3]
                sortie = max(at - ENCART_SORTIE, depuis + 0.6)
                at = max(at, sortie + ENCART_SORTIE)
                cues.at(sortie, Efface(ancien), rt=ENCART_SORTIE)
            cartes.append((grp, at))
            cues.at(at, fade_up(grp, 0.24), rt=0.6)
            out.add(grp)
        return out

    if len(ctr) == 1 and SPLIT_DOT in ctr[0]["texte_fr"]:
        # Une meme grandeur qui change de valeur : fondu sur place, sans
        # deplacement, parce que c'est le chiffre qui bouge et rien d'autre.
        #
        # Les valeurs sont posees des le depart a opacite nulle, puis allumees
        # et eteintes tour a tour. Un FadeOut sur un objet pas encore introduit
        # le ferait apparaitre a la premiere image du plan.
        parts = [p.strip() for p in ctr[0]["texte_fr"].split(SPLIT_DOT)]
        t0 = ctr[0]["t_rel_s"]
        span = max(cues.dur - t0 - 1.6, 1.5)
        step = span / max(len(parts) - 1, 1)
        mobs = []
        for p in parts:
            m = _fit(txt(p, SZ_HUGE, INK, weight=SEMIBOLD), FW - 3.0)
            m.move_to(ORIGIN).set_z_index(Z_OVER).set_opacity(0)
            cues.static.append(m)
            mobs.append(m)
            out.add(m)
        for i, m in enumerate(mobs):
            cues.at(cues.late(t0 + i * step, 0.8), _opacity(m, 1), rt=0.6)
            if i + 1 < len(mobs):
                cues.at(cues.late(t0 + (i + 1) * step, 0.8), _opacity(m, 0), rt=0.5)
        return out

    # Typographie, regle « v2-zone » : comme pour les encarts lateraux, trois
    # textes au plus a l'ecran, sur trois emplacements (TYPO_Y) ; le
    # quatrieme prend la place du plus ancien, qui sort en fondu juste avant.
    # Un plan peut ainsi faire apparaitre autant d'elements que le propos en
    # demande. « v1 » et les fonds animes : empiles sans limite.
    tourne = visual == "typo_cinetique" and ENCART_RULE != "v1"
    poses = []

    def entree(i, m, at):
        """Instant d'arrivee du i-ieme texte, apres la sortie de celui dont
        il prend la place."""
        if visual == "typo_cinetique":
            _marque(m, "encart", ctr[i])        # juge par make check, quelle que soit la regle
        if tourne and i >= 3:
            ancien, depuis = poses[i - 3]
            sortie = max(at - ENCART_SORTIE, depuis + 0.6)
            at = max(at, sortie + ENCART_SORTIE)
            cues.at(sortie, Efface(ancien), rt=ENCART_SORTIE)
        poses.append((m, at))
        return at

    def hauteur(i):
        if len(ctr) == 1:
            return 0.0
        if not tourne:
            return 0.95 - 1.9 * i
        return TYPO_PAS / 2 - TYPO_PAS * i if len(ctr) == 2 else TYPO_Y[i % 3]

    for i, o in enumerate(ctr):
        s = o["texte_fr"]
        y = hauteur(i)
        if ARROW in s and len(ctr) == 1:
            # Consequence : la cause, puis la fleche et le resultat.
            left, right = [p.strip() for p in s.split(ARROW, 1)]
            a = titre(left, SZ_BIG, INK_SOFT)
            arr = txt(ARROW, SZ_BIG, MUTED)
            b = titre(right, SZ_BIG, INTEREST)
            row = VGroup(a, arr, b).arrange(RIGHT, buff=0.42)
            _fit(row, FW - 2.2)
            if tourne:
                _fit_h(row, TYPO_H)
            row.move_to([0, y, 0]).set_z_index(Z_OVER)
            entree(i, row, cues.late(o["t_rel_s"], 1.6))
            cues.at(cues.late(o["t_rel_s"], 1.6), fade_up(a, 0.3), rt=0.55)
            cues.at(cues.late(o["t_rel_s"] + 0.9, 1.0),
                    FadeIn(arr), fade_up(b, 0.3), rt=0.6)
            out.add(row)
        else:
            size = SZ_BIG if len(s) > 22 else SZ_HUGE
            m = _fit(titre(s, size, INK), FW - 2.6)
            if tourne and len(ctr) > 1:
                _fit_h(m, TYPO_H)
            m.move_to([0, y, 0]).set_z_index(Z_OVER)
            if visual in ("fond_anime", "broll"):
                sc = _scrim(m)
                out.add(sc)
                cues.at(cues.late(o["t_rel_s"], 0.9), FadeIn(sc), fade_up(m, 0.34), rt=0.6)
            else:
                cues.at(entree(i, m, cues.late(o["t_rel_s"], 0.9)), fade_up(m, 0.34), rt=0.6)
            out.add(m)
    return out


# =============================================================================
# Ancres exportees
# =============================================================================

def write_anchors(path, sid, component, points):
    """Sxx.anchors.json : les points d'ancrage nommes du plan, en unites Manim
    (origine au centre, y vers le haut) et en pixels du rendu (origine en haut
    a gauche). `rotation` est en degres, sens trigonometrique."""
    w, h = config.pixel_width, config.pixel_height
    out = {}
    for name, (x, y, rot) in points.items():
        out[name] = {"x": round(x, 4), "y": round(y, 4),
                     "px": round((x + FW / 2) / FW * w, 1),
                     "py": round((FH / 2 - y) / FH * h, 1),
                     "rotation": rot}
    doc = {"segment": sid, "composant": component,
           "cadre": {"largeur": FW, "hauteur": FH, "pixels": [w, h]},
           "ancres": out}
    with open(path, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=2)
        f.write("\n")


# =============================================================================
# Scene
# =============================================================================

class SegmentScene(Scene):
    """Un plan. `seg` vient de script.json, `dur` du fichier audio rendu."""

    def __init__(self, seg=None, dur=10.0, anchors_path=None, **kw):
        self.seg = seg
        self.dur = float(dur)
        self.anchors_path = anchors_path
        super().__init__(**kw)

    def construct(self):
        seg, dur = self.seg, self.dur
        self.camera.background_color = BG
        self.add(backdrop())

        cues = Cues(dur)
        cues.anchors = {o["ancre"] for o in (seg.get("overlay_texte") or [])}
        visual = seg["type_visuel"]

        if visual in ("mention", "ecran_fin"):
            # Plans de chaine : ni brief ni overlay, le moteur les compose seul.
            import plans_chaine
            self.chaine = getattr(plans_chaine, visual)(self, seg, dur, cues)
            self.add(*cues.static)
            self.run_cues(cues)
            return

        family = None
        if visual == "manim":
            from briefs import resolve
            brief_seg, family = resolve(seg, dur)
            art = COMPONENTS[family](brief_seg, cues)
            art.set_z_index(Z_PLOT)
        elif visual == "typo_cinetique":
            self.add(ambience_type(seg))
        elif visual == "broll":
            self.add(ambience_horizon(seg))
        else:
            self.add(ambience_field(seg))

        add_overlays(seg, cues, visual)
        if family and (seg.get("manim_brief") or {}).get("revelations"):
            from briefs import warn_still
            warn_still(brief_seg, [(t, t + rt) for t, _, rt in cues.items], dur)
        if self.anchors_path:
            write_anchors(self.anchors_path, seg["id"], family or visual, cues.points)

        self.add(*cues.static)

        self.run_cues(cues)

    def run_cues(self, cues):
        """Joue tous les reperes sur une seule ligne de temps.

        Chaque repere devient une voie `Succession(Wait(depart), animation)` ;
        toutes les voies partent ensemble dans un `AnimationGroup` sans decalage.
        Un texte pose a 3 s apparait donc bien a 3 s, meme si un balayage de
        barres court encore : c'est ce que le script decrit, et c'est ce qu'un
        enchainement sequentiel ne sait pas rendre.

        Une derniere voie d'attente fixe la duree du plan sur celle de la voix.
        """
        lanes = []
        # Plan Image : l'image, sous tout le reste (famille_image.KenBurns).
        # Elle est portee par une voie qui couvre le plan : sans elle, Cairo
        # la tiendrait pour fixe et ne la redessinerait pas.
        if cues.meta.get("fond"):
            from famille_image import Porte
            self.add(*cues.meta["fond"])
            for m in cues.meta["fond"]:
                lanes.append(Porte(m, run_time=cues.dur))
        for start, anims, rt in sorted(cues.items, key=lambda c: c[0]):
            if start >= cues.dur:
                continue
            rt = max(min(rt, cues.dur - start), 0.05)
            for a in anims:
                a.run_time = rt          # a fixer avant d'emballer la voie
                lanes.append(Succession(Wait(start), a) if start > 1e-3 else a)
        cam = cues.meta.get("camera")
        if cam and cam["t"] < cues.dur:
            # Plan Scene : mouvement de camera leger, hors calendrier (il ne
            # montre rien de nouveau) - voir famille_scene.Camera. Le titre et
            # la source restent fixes a l'ecran (11/12/2026).
            from famille_scene import Camera, _fixe
            from famille_image import Porte
            fixes = [x.mobject for _, anims, _ in cues.items for x in anims
                     if _fixe(getattr(x, "mobject", None))]
            # Ce qui est pose des 0 s sans etre anime (objet `present`, textes
            # d'un plan `suite`, 12/12/2026) : Cairo le figerait dans l'image
            # de fond, hors de portee de la camera. Une voie le tient parmi
            # les objets redessines ; le titre et la source restent fixes.
            fixes += [m for m in cues.static if _fixe(m)]
            for m in cues.static:
                lanes.append(Porte(m, run_time=cues.dur))
            a = Camera(self, cam["zoom"], cam["centre"], fixes)
            a.run_time = max(min(cam["rt"], cues.dur - cam["t"]), 0.05)
            lanes.append(Succession(Wait(cam["t"]), a) if cam["t"] > 1e-3 else a)
        lanes.append(Wait(cues.dur))
        self.play(AnimationGroup(*lanes, lag_ratio=0))

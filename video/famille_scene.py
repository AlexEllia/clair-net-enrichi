# -*- coding: utf-8 -*-
"""Famille `Scene` : une idee mise en image par 1 a 3 objets (05/12/2026).

Plan d'essai, pas encore au catalogue : la famille attend sa validation a
l'ecran (video/outils/essais/scene_*.json).

Un objet est un pictogramme Lucide du dossier video/pictos/lucide, ou une
forme simple dessinee ici : `piece`, `pieces` (une pile), `balance`,
`personnage` (proposition de personnage recurrent). Chaque action est une
revelation, calee sur son mot (`action_k`), et change l'etat d'un objet ; les
objets restent en place d'une phrase a l'autre.

L'etat d'un objet est explicite (position, echelle, couleur, niveau de
remplissage, sable, angle du fleau, halo, opacite) : chaque image le
redessine depuis sa forme de repos. Deux actions successives sur un meme objet
s'enchainent donc sans derive, au rendu comme dans les controles qui rejouent
le plan sans rendu.

Le composant n'ecrit aucun mot (R7) : l'etiquette passe en overlay, sur
`objet_k` ou `action_k`. La camera (zoom leger vers un point ou un objet) est
celle du rendu : le titre, la source et l'etiquette la suivent comme le reste,
et elle n'est pas un element nouveau (R6).
"""

import re
import sys
from pathlib import Path

import numpy as np
from functools import lru_cache

from manim import (VGroup, VMobject, Circle, Dot, Line, Polygon, Rectangle, RoundedRectangle,
                   ArcBetweenPoints, Animation, SVGMobject, Intersection, linear,
                   interpolate_color, ManimColor, CapStyleType, ORIGIN, UP, LEFT, PI,
                   rate_functions)

from style import (BG, BG_LIFT, INK, INK_SOFT, MUTED, RULE, CONTRIB, INTEREST, TEAL, NEG,
                   MANQUE, WHITE_DIM, FW, FH, SZ_LABEL)

PICTOS = Path(__file__).resolve().parent / "pictos" / "lucide"

OBJETS_MAX = 3
NOM_MOTS_MAX = 3          # un nom d'objet court (16/12/2026)
MOTS_MAX = 3            # mots a l'ecran dans un plan Scene, titre compris, source non comprise
ZOOM_MAX = 1.12         # mouvement de camera leger
HAUTEUR = 2.2           # hauteur par defaut d'un objet
SOL_Y = -1.55           # le sol des objets, par defaut
FORMES_DESSINEES = ("piece", "pieces", "balance", "personnage")
NATURES_SCENE = ("neutre", "gain", "perte")
COULEUR_NATURE = {"gain": INTEREST, "perte": NEG, "neutre": TEAL}
PALETTE = {"CONTRIB": CONTRIB, "INTEREST": INTEREST, "TEAL": TEAL, "NEG": NEG, "MANQUE": MANQUE,
           "INK": INK, "INK_SOFT": INK_SOFT, "MUTED": MUTED, "WHITE_DIM": WHITE_DIM}

# Les actions, leur duree par defaut et leur nature : "entree" (l'objet
# arrive), "ponctuelle" (1,5 s au plus), "continue" (6 s au plus).
# Gestes brefs (decision d'Alexandre du 13/12/2026, apres S10 et S20 de
# l'EP003 juges lents) : de l'ordre de 0,4 s, sur une courbe franche
# (`FRANCHE`). Un geste ne s'etire plus jusqu'au mot suivant : sa duree est
# son defaut, ou la `duree` que le brief lui donne quand le sens l'exige (le
# sable qui s'ecoule), bornee par la revelation suivante.
ACTIONS = {
    "apparaitre": ("entree", 0.4),
    "tomber": ("entree", 0.5),
    "s_empiler": ("entree", 0.8),
    "se_remplir": ("continue", 1.0),
    "se_vider": ("continue", 1.0),
    "grandir": ("ponctuelle", 0.4),
    "retrecir": ("ponctuelle", 0.4),
    "fondre": ("ponctuelle", 0.9),
    "glisser_vers": ("ponctuelle", 0.4),
    "pencher": ("ponctuelle", 0.6),
    "s_ecouler": ("continue", 1.0),
    "s_effeuiller": ("continue", 1.0),
    "s_allumer": ("ponctuelle", 0.4),
    "barrer": ("ponctuelle", 0.4),
}
CONTINUOUS_MAX = 6.0
PUNCTUAL_MAX = 1.5
DUREE_MIN = 0.2         # `duree` d'une action, au plus PUNCTUAL_MAX ou CONTINUOUS_MAX
FRANCHE = rate_functions.ease_out_cubic   # depart vif, arret net (avant : smooth)
BARRE_LARG = 7.0        # trait de la croix de `barrer`, en pixels par unite de hauteur
BARRE_MARGE = 0.08      # la croix rentre de 8 % dans la boite de l'objet
COULEUR_BARRE = {"neutre": INK_SOFT, "perte": NEG}   # une croix ne dit pas un gain
# Scene continue (pilote du 12/12/2026, valide a l'ecran le 12/12/2026) :
# objets presents des 0 s dans un etat donne, suite d'une scene d'un plan a
# l'autre, decor `plafond`.
CLES_ETAT = ("niveau", "allume", "facteur", "sable", "barre")
PLAFOND_RT = 1.0        # le plafond se trace, s'il n'est pas present des 0 s
PLAFOND_X = FW / 2 - 0.8
PLAFOND_Y = (-1.2, 2.4)  # au-dessus du sol, sous le titre
SUITE_TOL = 0.02        # continuite : ecart admis entre fin et debut, en unites
ECART_HALO = 0.2        # glisser_vers : halos a plus de la marge de 0,15
NIVEAU_LISIBLE = 0.30   # ecart de couleur minimal entre le niveau et l'eclairage
# Ce que chaque action demande de son objet.
POUR = {
    "pencher": ("balance",),
    "s_ecouler": ("hourglass",),
    "s_effeuiller": ("calendar",),
    "s_empiler": ("pieces",),
    "se_remplir": ("piggy-bank", "wallet", "house"),
    "se_vider": ("piggy-bank", "wallet", "house"),
}


# Indisponibles (decision d'Alexandre du 11/12/2026) : la balance n'est pas
# validee, elle sera refaite. Le moteur refuse la forme et son action ; l'essai
# video/outils/essais/scene_balance.json est garde, non fige, pour la reprise.
INDISPONIBLES = {"balance": "la forme `balance`", "pencher": "l'action `pencher`"}


def _faute(sid, msg):
    raise SystemExit(f"{sid} : Scene - {msg}")


def _couleur(c, defaut):
    if c is None:
        return ManimColor(defaut)
    return ManimColor(PALETTE.get(c, c))


def _alpha(m, op):
    """Multiplie l'opacite d'un dessin neuf (trait et fond)."""
    for sm in m.family_members_with_points():
        sm.set_stroke(opacity=sm.get_stroke_opacity() * op)
        sm.set_fill(opacity=sm.get_fill_opacity() * op)
    return m


def _melange(a, b, u):
    out = {}
    for k in a:
        va, vb = a[k], b.get(k, a[k])
        if isinstance(va, ManimColor) or isinstance(vb, ManimColor):
            out[k] = interpolate_color(ManimColor(va), ManimColor(vb), u)
        elif isinstance(va, (int, float)) and isinstance(vb, (int, float)):
            out[k] = va + (vb - va) * u
        else:
            out[k] = vb if u >= 1 else va
    return out


# --- Les formes ----------------------------------------------------------------

@lru_cache(maxsize=None)
def _lucide_grille(nom):
    """Le pictogramme lu une fois, dans sa grille de 24 (y vers le haut)."""
    src = PICTOS / f"{nom}.svg"
    if not src.exists():
        dispo = sorted(p.stem for p in PICTOS.glob("*.svg"))
        raise SystemExit(f"pictogramme inconnu : {nom!r} (disponibles : {', '.join(dispo)})")
    return SVGMobject(str(src), height=None, should_center=False, fill_opacity=0)


@lru_cache(maxsize=None)
def _bbox_grille(nom):
    import svgelements as se
    x0, y0, x1, y1 = [float(v) for v in se.SVG.parse(str(PICTOS / f"{nom}.svg")).bbox()]
    return (x1 - x0) / (y1 - y0), y1


def _lucide(nom, couleur, k):
    """Le pictogramme `nom` en coordonnees locales : la grille Lucide de 24
    centree a l'origine, `k` unites par case. Les points Lucide (traits de
    longueur nulle) deviennent de vrais points, comme dans pictos.py."""
    m = _lucide_grille(nom).copy()
    m.shift([-12.0, -12.0, 0.0]).scale(k, about_point=ORIGIN)
    out = VGroup()
    larg = max(4.5 * 20 * k, 1.6)
    for sm in m.family_members_with_points():
        if max(sm.width, sm.height) < 2 * k * 0.6:
            d = Dot(sm.get_center(), radius=k, color=couleur, fill_opacity=1, stroke_width=0)
            d.trait = True           # un point du trace, pas une surface
            out.add(d)
        else:
            sm.set_fill(opacity=0).set_stroke(couleur, width=larg, opacity=1)
            out.add(sm)
    return out


def _g(k, gx, gy):
    """Un point de la grille Lucide (y vers le bas) en coordonnees locales."""
    return np.array([(gx - 12.0) * k, (12.0 - gy) * k, 0.0])


def piece(r, couleur, plein=0.9, eclat=None, lum=0.0):
    """Une piece : un disque et son liseré grave (couleur du fond : un
    trait du dessin, jamais une couleur de sens). Allumee, un cerne de la
    couleur de l'eclairage l'entoure ; le disque garde sa couleur."""
    d = Circle(radius=r, stroke_width=0, fill_color=couleur, fill_opacity=plein)
    bord = Circle(radius=r * 0.72, stroke_color=BG, stroke_width=max(2.0, 6 * r),
                  stroke_opacity=0.55, fill_opacity=0)
    bord.lisere = True
    g = VGroup(d, bord)
    if eclat is not None and lum > 1e-3:
        g.add(Circle(radius=r, stroke_color=eclat, stroke_width=max(2.5, 7 * r),
                     stroke_opacity=lum, fill_opacity=0))
    return g


def personnage(pose, couleur, h):
    """Proposition de personnage recurrent : une silhouette pleine, tete
    ronde sans visage, corps en cloche, bras et jambes en traits arrondis.
    `pose` : "neutre", "montre" (bras leve vers la droite), "pense" (main au
    menton). Base au sol a l'origine, hauteur `h`."""
    u = h / 2.2
    w = max(13.0 * u, 2.0)
    col = ManimColor(couleur)
    tete = Circle(radius=0.30 * u, stroke_width=0, fill_color=col, fill_opacity=1)
    tete.move_to([0, 1.93 * u, 0])
    corps = RoundedRectangle(width=0.66 * u, height=0.98 * u, corner_radius=0.26 * u,
                             stroke_width=0, fill_color=col, fill_opacity=1)
    corps.move_to([0, 1.10 * u, 0])
    jambes = VGroup(Line([-0.16 * u, 0.70 * u, 0], [-0.17 * u, 0.06 * u, 0]),
                    Line([0.16 * u, 0.70 * u, 0], [0.17 * u, 0.06 * u, 0]))
    epaule_g, epaule_d = np.array([-0.30 * u, 1.36 * u, 0]), np.array([0.30 * u, 1.36 * u, 0])
    if pose == "montre":
        bras = VGroup(Line(epaule_g, [-0.56 * u, 0.80 * u, 0]),
                      Line(epaule_d, [0.92 * u, 1.86 * u, 0]))
    elif pose == "pense":
        bras = VGroup(Line(epaule_g, [-0.56 * u, 0.80 * u, 0]),
                      VMobject().set_points_as_corners([epaule_d, [0.50 * u, 1.02 * u, 0],
                                                        [0.16 * u, 1.62 * u, 0]]))
    else:
        bras = VGroup(Line(epaule_g, [-0.58 * u, 0.80 * u, 0]),
                      Line(epaule_d, [0.58 * u, 0.80 * u, 0]))
    for t in [*jambes, *bras]:
        t.set_stroke(col, width=w, opacity=1)
        t.cap_style = CapStyleType.ROUND
    return VGroup(jambes, corps, bras, tete)


class Objet:
    """Un objet de la scene : sa forme de repos, son etat, son dessin."""

    def __init__(self, sid, k, spec):
        self.sid, self.k, self.spec = sid, k, spec
        self.forme = spec.get("forme") or spec.get("icone")
        if not self.forme:
            _faute(sid, f"objets[{k - 1}] sans `forme`")
        self.h = float(spec.get("taille", HAUTEUR))
        self.couleur = _couleur(spec.get("couleur"), INK_SOFT if self.forme in
                                ("balance", "hourglass") else INK)
        self.remplissage = _couleur(spec.get("remplissage"),
                                    TEAL if self.forme == "hourglass" else CONTRIB)
        self.n = int(spec.get("nombre", 4)) if self.forme == "pieces" else 1
        self.etat = {"x": 0.0, "y": 0.0, "s": 1.0, "sy": 1.0, "op": 0.0,
                     "col": self.couleur, "fond": self.remplissage, "lum": 0.0,
                     "lumc": ManimColor(INTEREST), "niv": float(spec.get("niveau", 0.0)),
                     "sab": 1.0, "ang": 0.0, "pile": float(self.n),
                     "barre": 0.0, "barc": ManimColor(INK_SOFT)}
        self.mob = VGroup()
        self.supports = []           # objets poses sur un plateau de cette balance

    # -- geometrie de repos, en coordonnees locales (base au sol a l'origine) --

    @property
    def kg(self):
        return self.h / 20.0         # unites par case Lucide (dessin de ~20 cases)

    def largeur(self):
        if self.forme == "balance":
            return 1.75 * self.h
        if self.forme == "pieces":
            return 2 * self.r_piece()
        if self.forme == "piece":
            return self.h
        if self.forme == "personnage":
            return 0.9 * self.h
        return self.h * self._bbox()[0]

    def hauteur(self):
        if self.forme == "pieces":
            return self.n * self.r_piece() * 0.62 + self.r_piece()
        return self.h

    def r_piece(self):
        return self.h / 2 if self.forme == "piece" else self.h * 0.32

    def _bbox(self):
        """(largeur relative, bas du dessin dans la grille) d'un pictogramme."""
        return _bbox_grille(self.forme)

    def plateaux(self, ang=None):
        """Points d'appui des deux plateaux d'une balance (coordonnees locales,
        base au sol), pour l'angle `ang` du fleau (degres, positif : le
        plateau 1, a gauche, descend)."""
        a = np.radians(self.etat["ang"] if ang is None else ang)
        H = self.h
        pivot = np.array([0.0, 0.92 * H, 0.0])
        demi = 0.80 * H
        out = []
        for sgn in (-1, 1):
            bout = pivot + demi * np.array([sgn * np.cos(a), sgn * np.sin(a), 0.0])
            out.append(bout + np.array([0.0, -0.46 * H, 0.0]))
        return pivot, out

    def dessiner(self, e):
        """Le dessin de l'etat `e`, en coordonnees locales."""
        # Eclairage (reglage d'Alexandre du 12/12/2026) : le contour prend la
        # couleur de l'eclairage, un halo l'entoure ; le remplissage et le
        # niveau gardent la leur (jamais une recoloration qui les efface).
        col = interpolate_color(ManimColor(e["col"]), ManimColor(e["lumc"]), e["lum"])
        fond = ManimColor(e["fond"])
        f = self.forme
        g = VGroup()
        if f == "balance":
            H = self.h
            larg = max(4.5 * H, 2.0)
            pivot, plats = self.plateaux(e["ang"])
            pied = VGroup(Line([0, 0, 0], pivot), Line([-0.32 * H, 0, 0], [0.32 * H, 0, 0]))
            a = np.radians(e["ang"])
            demi = 0.80 * H
            fleau = Line(pivot - demi * np.array([np.cos(a), np.sin(a), 0]),
                         pivot + demi * np.array([np.cos(a), np.sin(a), 0]))
            pv = Dot(pivot, radius=0.07 * H, color=col)
            pv.trait = True
            g.add(pied, fleau, pv)
            for p in plats:
                haut = p + np.array([0, 0.46 * H, 0])
                fils = VGroup(Line(haut, p + np.array([-0.30 * H, 0, 0])),
                              Line(haut, p + np.array([0.30 * H, 0, 0])))
                coupe = ArcBetweenPoints(p + np.array([-0.34 * H, 0, 0]),
                                         p + np.array([0.34 * H, 0, 0]), angle=PI * 0.55)
                g.add(fils, coupe)
            for sm in g.family_members_with_points():
                if not isinstance(sm, Dot):
                    sm.set_stroke(col, width=larg, opacity=1).set_fill(opacity=0)
        elif f == "pieces":
            r = self.r_piece()
            n_vis = e["pile"]
            for i in range(self.n):
                u = float(np.clip(n_vis - i, 0.0, 1.0))
                if u <= 0:
                    continue
                p = piece(r, e["col"], eclat=e["lumc"], lum=e["lum"]).move_to(
                    [0, r + i * r * 0.62, 0])
                p.shift(UP * (1 - rate_functions.smooth(u)) * 0.9)
                g.add(_alpha(p, u))
        elif f == "piece":
            g.add(piece(self.h / 2, e["col"], eclat=e["lumc"], lum=e["lum"]).move_to(
                [0, self.h / 2, 0]))
        elif f == "personnage":
            # Une silhouette pleine : l'eclairage ne la repeint pas, seul le
            # halo l'eclaire (decision d'Alexandre du 13/12/2026).
            g.add(personnage(self.spec.get("pose", "neutre"), e["col"], self.h))
        else:
            k = self.kg
            ic = _lucide(f, col, k)
            base = self._bbox()[1]
            decal = np.array([0.0, (base - 12.0) * k, 0.0])
            ic.shift(decal)
            if f == "hourglass":
                g.add(*self._sable(e, k, decal, fond))
            elif e["niv"] > 1e-3:
                corps = self._corps(ic)
                if corps is not None:
                    g.add(self._niveau(corps, e["niv"], fond))
            if f == "calendar":
                g.add(self._jours(k, decal, col))
            g.add(ic)
        if e["lum"] > 1e-3:
            c = g.get_center() if len(g.submobjects) else ORIGIN
            r = 0.5 * max(g.width, g.height) + 0.25
            halo = VGroup(*[Circle(radius=r * q, stroke_width=0, fill_color=e["lumc"],
                                   fill_opacity=0.10 * e["lum"]).move_to(c)
                            for q in (1.0, 0.82)])
            for h_ in halo:
                h_.halo = True
            g.add_to_back(halo)
        if e.get("barre", 0.0) > 1e-3:
            g.add(self._croix(g, e))
        return g

    def _croix(self, g, e):
        """La croix de `barrer`, tracee sur le dessin (halo exclu) : la
        premiere branche sur la premiere moitie du geste, la seconde ensuite.
        L'objet reste visible dessous."""
        pts = [sm for sm in g.family_members_with_points() if not getattr(sm, "halo", False)]
        x0 = min(sm.get_left()[0] for sm in pts)
        x1 = max(sm.get_right()[0] for sm in pts)
        y0 = min(sm.get_bottom()[1] for sm in pts)
        y1 = max(sm.get_top()[1] for sm in pts)
        dx, dy = (x1 - x0) * BARRE_MARGE, (y1 - y0) * BARRE_MARGE
        x0, x1, y0, y1 = x0 + dx, x1 - dx, y0 + dy, y1 - dy
        u = float(np.clip(e["barre"], 0.0, 1.0))
        out = VGroup()
        for (a, b), (w0, w1) in ((([x0, y1, 0], [x1, y0, 0]), (0.0, 0.5)),
                                 (([x1, y1, 0], [x0, y0, 0]), (0.5, 1.0))):
            w = float(np.clip((u - w0) / (w1 - w0), 0.0, 1.0))
            if w <= 1e-3:
                continue
            a, b = np.array(a, float), np.array(b, float)
            trait = Line(a, a + (b - a) * w, stroke_color=e["barc"],
                         stroke_width=max(BARRE_LARG * self.h, 2.0), stroke_opacity=1)
            trait.set_cap_style(CapStyleType.ROUND)
            trait.croix = True
            out.add(trait)
        return out

    def _corps(self, ic):
        """Le contour ferme le plus grand du pictogramme (le corps de la tirelire)."""
        ferm = [sm for sm in ic.family_members_with_points()
                if not isinstance(sm, Dot) and np.linalg.norm(sm.get_start() - sm.get_end()) < 1e-3]
        return max(ferm, key=lambda m: m.width * m.height) if ferm else None

    def _niveau(self, corps, niv, fond):
        b, t = corps.get_bottom()[1], corps.get_top()[1]
        y = b + (t - b) * float(np.clip(niv, 0.0, 1.0))
        plein = corps.copy().set_stroke(width=0).set_fill(fond, opacity=1)
        bac = Rectangle(width=corps.width + 1, height=max(y - b, 1e-3) + 0.5)
        bac.move_to([corps.get_center()[0], (y + b - 0.5) / 2, 0])
        out = Intersection(plein, bac, stroke_width=0, fill_color=fond, fill_opacity=0.9)
        return out

    def _sable(self, e, k, decal, fond):
        """Le sable du sablier : ce qui reste en haut (`sab`, de 1 a 0), le
        reste en bas, et le filet qui coule tant qu'il coule (`coule`)."""
        out = []
        haut = [(8.2, 3.2), (15.8, 3.2), (15.8, 6.1), (12.0, 10.6), (8.2, 6.1)]
        bas = [(8.2, 20.8), (8.2, 18.0), (12.0, 13.4), (15.8, 18.0), (15.8, 20.8)]
        P = lambda pts: Polygon(*[_g(k, x, y) + decal for x, y in pts])
        r = float(np.clip(e["sab"], 0.0, 1.0))
        if r > 1e-3:
            # Surface du sable du haut : descend du haut de la chambre au col.
            ys = 3.2 + (1 - r ** 0.6) * (10.6 - 3.2)
            bac = Rectangle(width=20 * k, height=(10.8 - ys) * k)
            bac.move_to(_g(k, 12, (ys + 10.8) / 2) + decal)
            out.append(Intersection(P(haut), bac, stroke_width=0, fill_color=fond,
                                    fill_opacity=0.9))
        if r < 1 - 1e-3:
            yb = 20.8 - (1 - r) ** 0.8 * (20.8 - 13.6)
            bac = Rectangle(width=20 * k, height=(21.0 - yb) * k)
            bac.move_to(_g(k, 12, (yb + 21.0) / 2) + decal)
            out.append(Intersection(P(bas), bac, stroke_width=0, fill_color=fond,
                                    fill_opacity=0.9))
            if e.get("coule", 0.0) > 1e-3 and r > 1e-3:
                out.append(Line(_g(k, 12, 10.8) + decal, _g(k, 12, yb) + decal,
                                stroke_color=fond, stroke_width=max(2.2 * 20 * k, 1.2),
                                stroke_opacity=0.9 * e["coule"]))
        return out

    def _jours(self, k, decal, col):
        """Les jours de la page du calendrier : 3 rangees de 4 points."""
        g = VGroup()
        for i in range(3):
            for j in range(4):
                d = Dot(_g(k, 6.6 + j * 3.6, 12.6 + i * 3.0) + decal, radius=0.55 * k,
                        color=col, fill_opacity=0.75)
                d.trait = True
                g.add(d)
        return g

    def page(self, e):
        """Une feuille du calendrier, a son repos (coordonnees de la scene)."""
        k = self.kg
        decal = np.array([0.0, (self._bbox()[1] - 12.0) * k, 0.0])
        col = ManimColor(e["col"])
        f = Rectangle(width=17.0 * k, height=11.0 * k, stroke_width=0, fill_color=BG_LIFT,
                      fill_opacity=1).move_to(_g(k, 12, 15.3) + decal)
        bord = f.copy().set_fill(opacity=0).set_stroke(col, width=max(3.0 * 20 * k, 1.2),
                                                          opacity=0.9)
        g = VGroup(f, bord, self._jours(k, decal, col))
        return self._placer(g, e)

    def _placer(self, g, e):
        g.scale(e["s"], about_point=ORIGIN)
        g.stretch(e["sy"], 1, about_point=ORIGIN)
        g.shift([e["x"], e["y"], 0.0])
        return _alpha(g, e["op"])

    def rendu(self, e):
        return self._placer(self.dessiner(e), e)

    def appliquer(self, e):
        # Les pieces du dessin remplacent celles de l'image precedente (pas de
        # `become`, qui aligne les familles et y laisse des points vides).
        # Les pieces remplacees deviennent invisibles : Cairo garde la liste
        # des pieces relevee au depart du jeu, et y redessinerait a chaque
        # image le dessin de depart d'un objet present des 0 s (un fantome
        # sous ses gestes ; pilote du 12/12/2026). Chaque dessin est neuf
        # (pictogrammes copies), rien n'est partage entre deux images.
        for sm in self.mob.family_members_with_points():
            sm.set_stroke(opacity=0).set_fill(opacity=0)
        self.mob.submobjects = list(self.rendu(e).submobjects)

    def boite(self, e=None, halo=False):
        """Boite de l'objet dans l'etat `e` (opacite ignoree), halo exclu ou,
        avec `halo`, compris s'il est allume."""
        e = dict(e or self.etat)
        e["op"] = 1.0
        if not halo:
            e["lum"] = 0.0
        if self.forme == "pieces":
            e["pile"] = float(self.n)
        m = self.rendu(e)
        return (float(m.get_left()[0]), float(m.get_right()[0]),
                float(m.get_bottom()[1]), float(m.get_top()[1]))


class Geste(Animation):
    """Une action : l'etat de l'objet est une fonction du temps, redessinee a
    chaque image. `etat(u)` pour u de 0 a 1."""

    def __init__(self, objet, etat, **kw):
        self.objet, self.etat = objet, etat
        # Un objet present des 0 s (pilote du 12/12/2026) est deja dans la
        # scene : un geste introducteur l'y rajouterait a son depart, et Cairo
        # laisserait a l'ecran le dessin d'avant le geste (un fantome).
        intro = not getattr(objet, "present", False)
        super().__init__(objet.mob, rate_func=linear, introducer=intro, **kw)

    def interpolate_mobject(self, alpha):
        self.objet.appliquer(self.etat(float(alpha)))


class Ephemere:
    """Un objet sans etat durable (piece qui tombe dans la fente, feuille
    qui s'envole) : `dessin(u)` le dessine a l'instant u."""

    def __init__(self, dessin):
        self.dessin = dessin
        self.mob = VGroup()
        self.appliquer(0.0)

    def appliquer(self, u):
        self.mob.submobjects = list(self.dessin(u).submobjects)


class GesteEphemere(Animation):
    def __init__(self, eph, **kw):
        self.eph = eph
        super().__init__(eph.mob, rate_func=linear, introducer=True, **kw)

    def interpolate_mobject(self, alpha):
        self.eph.appliquer(float(alpha))


# --- Le composant ----------------------------------------------------------------

def Scene(seg, cues):
    """Parametres du brief :
      objets   [{"forme": nom, "position": [x, y_sol], "taille": 2.2,
                 "couleur": c, "remplissage": c, "niveau": 0, "nombre": 4,
                 "sur": [k, plateau], "pose": "neutre"}], 1 a 3 ;
               `forme` : un pictogramme de video/pictos/lucide, ou `piece`,
               `pieces` (une pile de `nombre` pieces), `balance`,
               `personnage`. `position` : le milieu de la base de l'objet
               (x de -5,5 a 5,5) ; sans elle, les objets se repartissent sur
               le sol. `sur` : pose sur le plateau 1 ou 2 de la balance k.
      actions  [{"action": nom, "objet": k, ...}], une par mot declencheur :
               apparaitre, tomber, s_empiler, se_remplir (`niveau`,
               `pieces`), se_vider (`niveau`), grandir / retrecir
               (`facteur`), fondre (`pieces`, `niveau`), glisser_vers
               (`vers` : un objet ou [x, y]), pencher (`vers` : plateau 1
               ou 2, `angle`), s_ecouler (`jusqu_a` : part du sable passee),
               s_effeuiller (`pages`), s_allumer, barrer (une croix sur
               l'objet ; neutre ou perte). `nature` : "neutre", "gain"
               (ambre) ou "perte" (NEG) ; fondre est une perte. `duree` :
               la duree du geste quand le sens l'exige (defaut : ACTIONS,
               de l'ordre de 0,4 s).
      camera   {"zoom": 1.06, "vers": k ou [x, y]} : zoom leger (1,12 au
               plus), sur la revelation `camera`.
      nom      (par objet) "CTO", "PEA" : un nom court (3 mots au plus), pose
               sous l'objet (16/12/2026). Il arrive avec l'objet, ou sur sa
               propre revelation `nom_k` ; c'est un nom d'element, hors du
               budget de trois mots ; il ne recouvre ni un objet ni un autre
               libelle. Un objet nomme n'a pas d'encart `objet_k`.
    Revelations : action_k (dans l'ordre de `actions`), camera, nom_k.
    Ancres d'overlay : objet_k (sous l'objet), action_k (la ou l'action a
    lieu ; pour fondre avec des pieces, la ou elles fondent).
    """
    from components import Reveal, LABEL_RT, MIN_RT
    sid = seg.get("id", "?")
    mb = seg["manim_brief"]
    specs = mb.get("objets") or []
    if not 1 <= len(specs) <= OBJETS_MAX:
        _faute(sid, f"{len(specs)} objet(s) ; une scene en compte de 1 a {OBJETS_MAX}")
    for i, s_ in enumerate(specs, 1):
        f_ = s_.get("forme") or s_.get("icone")
        if f_ in INDISPONIBLES:
            _faute(sid, f"objets[{i - 1}] : {INDISPONIBLES[f_]} est indisponible (non validee "
                        f"le 11/12/2026, a refaire) - video/CATALOGUE.md")
    for i, a_ in enumerate(mb.get("actions") or [], 1):
        if a_.get("action") in INDISPONIBLES:
            _faute(sid, f"action_{i} : {INDISPONIBLES[a_['action']]} est indisponible (non "
                        f"validee le 11/12/2026, a refaire) - video/CATALOGUE.md")
    objets = [Objet(sid, i + 1, s) for i, s in enumerate(specs)]
    # Places : la position dite, sinon reparties sur le sol.
    n = len(objets)
    xs = {1: [0.0], 2: [-2.7, 2.7], 3: [-4.2, 0.0, 4.2]}[n]
    for o, x in zip(objets, xs):
        p = o.spec.get("position") or [x, SOL_Y]
        o.etat["x"], o.etat["y"] = float(p[0]), float(p[1])
    for o in objets:
        sur = o.spec.get("sur")
        if sur:
            b = int(sur[0])
            if not 1 <= b <= n or objets[b - 1].forme != "balance" or int(sur[1]) not in (1, 2):
                _faute(sid, f"objet_{o.k} : `sur` attend [k d'une balance, plateau 1 ou 2]")
            bal = objets[b - 1]
            bal.supports.append((o, int(sur[1])))
            o.sur = (bal, int(sur[1]))
            _, plats = bal.plateaux(0.0)
            p = plats[int(sur[1]) - 1]
            o.etat["x"] = bal.etat["x"] + p[0]
            o.etat["y"] = bal.etat["y"] + p[1] + 0.02 * bal.h
        else:
            o.sur = None
    # Un objet present des 0 s, sans animation d'entree, dans l'etat que
    # donne `etat` (une scene qui continue d'un plan a l'autre).
    presents = set()
    sens_etat = []
    for o in objets:
        o.repos = dict(o.etat)
        if o.spec.get("etat") is not None and not o.spec.get("present"):
            _faute(sid, f"objet_{o.k} : `etat` ne vaut que pour un objet `present` des 0 s")
        if o.spec.get("present"):
            nat = _etat_depart(sid, o, o.spec.get("etat") or {})
            presents.add(o.k)
            if nat in ("gain", "perte"):
                sens_etat.append((f"objet_{o.k}", nat, [_eclairage(o, o.etat)]))
        o.etats = [dict(o.etat)]       # chaque etat tenu, pour les enveloppes
        o.plages = []                  # (debut, duree, etat de depart, etat d'arrivee) de chaque geste
        o.appliquer(o.etat)
        cues.add(o.mob)
    plafond = _plafond(sid, mb)
    # Un objet present des 0 s est deja dans la scene : ses gestes ne l'y reintroduisent pas (voir Geste).
    for o in objets:
        o.present = o.k in presents

    acts = mb.get("actions") or []
    if not acts:
        _faute(sid, "aucune action : une scene evolue sur ses mots")
    for i, a in enumerate(acts, 1):
        nom = a.get("action")
        if nom not in ACTIONS:
            _faute(sid, f"action_{i} : {nom!r} inconnue ({', '.join(ACTIONS)})")
        k = a.get("objet")
        if not isinstance(k, int) or not 1 <= k <= n:
            _faute(sid, f"action_{i} : `objet` attend un numero d'objet (1 a {n})")
        if nom in POUR and objets[k - 1].forme not in POUR[nom]:
            _faute(sid, f"action_{i} : {nom} ne vaut que pour {', '.join(POUR[nom])} "
                        f"(objet_{k} est {objets[k - 1].forme})")
        nat = a.get("nature", "perte" if nom == "fondre" else "neutre")
        if nat not in NATURES_SCENE:
            _faute(sid, f"action_{i} : nature {nat!r} - une scene dit un gain, une perte ou "
                        f"rien ({', '.join(NATURES_SCENE)}) ; un manque a gagner est un ecart, "
                        f"il se montre par une Comparaison, des Bars, une Grille")
        if nom == "fondre" and nat != "perte":
            _faute(sid, f"action_{i} : fondre est une perte (nature \"perte\", en NEG)")
        if nom == "barrer" and nat not in COULEUR_BARRE:
            _faute(sid, f"action_{i} : barrer est neutre (defaut, blanc adouci) ou une perte "
                        f"(NEG) ; une croix ne dit pas un gain")
        if a.get("duree") is not None:
            genre_ = ACTIONS[nom][0]
            haut_ = CONTINUOUS_MAX if genre_ == "continue" else PUNCTUAL_MAX
            try:
                du_ = float(a["duree"])
            except (TypeError, ValueError):
                du_ = -1.0
            if not DUREE_MIN <= du_ <= haut_:
                _faute(sid, f"action_{i} : duree {a['duree']!r} - de {DUREE_MIN:g} a "
                            f"{haut_:g} s pour {nom} ({genre_})".replace(".", ","))

    keys = [f"action_{i}" for i in range(1, len(acts) + 1)]
    cam = mb.get("camera")
    extras = ["plafond"] if plafond and not plafond["present"] else []
    # Noms des objets (16/12/2026).
    noms = {}
    ancres_ecrites = {o.get("ancre") for o in seg.get("overlay_texte") or []}
    for o in objets:
        nom_o = o.spec.get("nom")
        if nom_o is None:
            continue
        if not isinstance(nom_o, str) or not nom_o.strip():
            _faute(sid, f"objet_{o.k} : `nom` attend un texte court (\"CTO\", \"PEA\")")
        if len(nom_o.split()) > NOM_MOTS_MAX:
            _faute(sid, f"objet_{o.k} : nom « {nom_o} » de {len(nom_o.split())} mots ; "
                        f"un nom court, {NOM_MOTS_MAX} mots au plus")
        if f"objet_{o.k}" in ancres_ecrites:
            _faute(sid, f"objet_{o.k} a un `nom` et un encart `objet_{o.k}` : garde l'un "
                        f"des deux (le `nom`, hors du budget de mots)")
        noms[o.k] = nom_o.strip()
        extras.append(f"nom_{o.k}")
    for r in mb.get("revelations") or []:
        m_ = re.fullmatch(r"nom_(\d+)", str(r.get("element", "")))
        if m_ and int(m_.group(1)) not in noms:
            _faute(sid, f"{r['element']} : objet_{m_.group(1)} n'a pas de `nom`")
    rev = Reveal(seg, cues, keys, extras=extras, t0=0.6, rt=PUNCTUAL_MAX, margin=0.6)
    cues.meta["frame_end"] = 0.0
    cues.meta["first_data"] = rev.t(keys[0])
    entres = set(presents)
    infos = {"objets": objets, "actions": [], "sens": list(sens_etat), "presents": presents,
             "plafond": plafond}
    if plafond:
        _poser_plafond(seg, cues, rev, plafond)

    def boite_etat(o, e):
        return o.boite(e)

    for i, a in enumerate(acts, 1):
        key = f"action_{i}"
        nom, o = a["action"], objets[a["objet"] - 1]
        genre, rt_def = ACTIONS[nom]
        nat = a.get("nature", "perte" if nom == "fondre" else "neutre")
        t = rev.t(key)
        plafond = CONTINUOUS_MAX if genre == "continue" else max(PUNCTUAL_MAX, rt_def)
        # Sa duree, jamais etiree jusqu'au mot suivant (13/12/2026 ; avant,
        # une revelation calee donnait au geste tout l'intervalle, 1,5 s au
        # plus) : son defaut ou la `duree` du brief, bornee par la suite.
        voulu = float(a["duree"]) if a.get("duree") is not None else rt_def
        rt = min(voulu, plafond)
        if key in rev.caps:
            rt = max(min(rt, rev.caps[key]), MIN_RT)
        rt = min(rt, max(cues.dur - t, MIN_RT))
        if genre == "entree":
            if o.k in presents:
                _faute(sid, f"{key} : objet_{o.k} est present des 0 s, il n'entre pas ({nom})")
            if o.k in entres:
                _faute(sid, f"{key} : objet_{o.k} est deja entre en scene")
            entres.add(o.k)
        elif o.k not in entres:
            _faute(sid, f"{key} : objet_{o.k} agit ({nom}) avant d'etre entre en scene "
                        f"(apparaitre, tomber ou s_empiler d'abord)")
        a0 = dict(o.etat)
        b = dict(a0)
        lieu = None                       # ou l'action a lieu (ancre action_k)
        anims = []
        coul_nat = COULEUR_NATURE.get(nat) if nat != "neutre" else None
        if nom == "apparaitre":
            a0.update(op=0.0, s=o.repos["s"] * 0.7)
            b.update(op=1.0, s=o.repos["s"])
            ease = FRANCHE
            anims.append(Geste(o, lambda u, a0=a0, b=b, f=ease: _melange(a0, b, f(u))))
        elif nom == "tomber":
            haut = min(3.6 - o.hauteur(), o.etat["y"] + 3.2)
            a0.update(op=1.0, y=max(haut, o.etat["y"] + 1.0))
            b.update(op=1.0)

            def chute(u, a0=a0, b=b):
                # Chute acceleree, puis un petit rebond sur la fin.
                if u < 0.78:
                    v = (u / 0.78) ** 2
                else:
                    w = (u - 0.78) / 0.22
                    v = 1.0 - 0.06 * np.sin(np.pi * w)
                e = _melange(a0, b, 1.0)
                e["y"] = a0["y"] + (b["y"] - a0["y"]) * v
                e["op"] = min(1.0, u / 0.15)
                return e
            anims.append(Geste(o, chute))
        elif nom == "s_empiler":
            a0.update(op=1.0, pile=0.0)
            b.update(op=1.0, pile=float(o.n))
            anims.append(Geste(o, lambda u, a0=a0, b=b: _melange(a0, b, u)))
        elif nom in ("se_remplir", "se_vider"):
            cible = float(a.get("niveau", 0.85 if nom == "se_remplir" else 0.0))
            if (nom == "se_remplir") != (cible > a0["niv"]):
                _faute(sid, f"{key} : {nom} jusqu'a {cible:g} depuis {a0['niv']:g}")
            if o.forme == "hourglass":
                b["sab"] = cible
            else:
                b["niv"] = cible
            if coul_nat:
                b["fond"] = ManimColor(coul_nat)
            anims.append(Geste(o, lambda u, a0=a0, b=b: _melange(
                a0, b, rate_functions.smooth(u))))
            npc = int(a.get("pieces", 0))
            if npc and nom == "se_remplir":
                anims += _pieces_dans(o, a0, npc, rt, ManimColor(b["fond"]))
        elif nom in ("grandir", "retrecir"):
            fac = float(a.get("facteur", 1.25 if nom == "grandir" else 0.75))
            if (nom == "grandir") != (fac > 1):
                _faute(sid, f"{key} : {nom} avec un facteur de {fac:g}")
            b["s"] = a0["s"] * fac
            if coul_nat:
                b["col"] = ManimColor(coul_nat)
            anims.append(Geste(o, lambda u, a0=a0, b=b: _melange(a0, b, FRANCHE(u))))
        elif nom == "fondre":
            npc = int(a.get("pieces", 0))
            if npc:
                cible = float(a.get("niveau", max(a0["niv"] - 0.25, 0.0)))
                b["niv"] = min(cible, a0["niv"])
                anims.append(Geste(o, lambda u, a0=a0, b=b: _melange(
                    a0, b, rate_functions.smooth(min(u / 0.45, 1.0)))))
                autres = [x.boite(dict(x.etat, op=1.0), halo=True) for x in objets
                          if x is not o and x.k in entres]
                eph, lieu, flaques = _pieces_qui_fondent(o, a0, npc, autres)
                anims += [GesteEphemere(x) for x in eph]
                infos["sens"].append((key, "perte", flaques))
                infos.setdefault("flaques", []).append((f"{key} (pieces qui fondent)",
                                                        _b(VGroup(*flaques))))
            else:
                b.update(col=ManimColor(NEG), fond=ManimColor(NEG), sy=0.12 * a0["sy"],
                         s=a0["s"] * 1.15, op=0.0)

                def fonte(u, a0=a0, b=b):
                    e = _melange(a0, b, min(u / 0.25, 1.0))
                    w = max(0.0, (u - 0.25) / 0.75)
                    e2 = _melange(dict(e, col=b["col"], fond=b["fond"]), b,
                                  rate_functions.smooth(w))
                    e2["op"] = 1.0 - 0.85 * rate_functions.smooth(w) if u < 1 else 0.0
                    return e2 if u > 0.25 else dict(e, op=1.0, sy=a0["sy"], s=a0["s"])
                anims.append(Geste(o, fonte))
                rouge = dict(a0, col=ManimColor(NEG), fond=ManimColor(NEG), op=1.0)
                infos["sens"].append((key, "perte", [o.rendu(rouge)]))
        elif nom == "glisser_vers":
            v = a.get("vers")
            if isinstance(v, int):
                if not 1 <= v <= n or v == o.k:
                    _faute(sid, f"{key} : `vers` attend un autre objet")
                cible = objets[v - 1]
                cote = -1 if cible.etat["x"] > a0["x"] else 1
                # S'arrete a 0,6 de l'objet vise, et a plus de la marge de
                # 0,15 halos compris (reglage d'Alexandre du 12/12/2026).
                b["y"] = cible.etat["y"]
                dx = []
                for halo, ecart in ((False, 0.6), (True, ECART_HALO)):
                    bc = cible.boite(cible.etat, halo=halo)
                    bo = o.boite(dict(a0, y=b["y"]), halo=halo)
                    dx.append(bc[0] - ecart - bo[1] if cote < 0 else bc[1] + ecart - bo[0])
                b["x"] = a0["x"] + (min(dx) if cote < 0 else max(dx))
            elif isinstance(v, (list, tuple)) and len(v) == 2:
                b["x"], b["y"] = float(v[0]), float(v[1])
            else:
                _faute(sid, f"{key} : glisser_vers attend `vers` (un objet ou [x, y])")
            anims.append(Geste(o, lambda u, a0=a0, b=b: _melange(a0, b, FRANCHE(u))))
        elif nom == "pencher":
            cote = int(a.get("vers", 1))
            if cote not in (1, 2):
                _faute(sid, f"{key} : pencher vers le plateau 1 ou 2")
            ang = float(a.get("angle", 12.0))
            if not 0 < ang <= 20:
                _faute(sid, f"{key} : angle de 0 a 20 degres")
            b["ang"] = ang if cote == 1 else -ang
            ease = rate_functions.ease_out_back
            anims.append(Geste(o, lambda u, a0=a0, b=b, f=ease: _melange(a0, b, f(u))))
            for s, plat in o.supports:
                s0 = dict(s.etat)

                def suit(u, s0=s0, plat=plat, a0=a0, b=b, f=ease, bal=o, s=s):
                    ang = a0["ang"] + (b["ang"] - a0["ang"]) * f(u)
                    _, p0 = bal.plateaux(a0["ang"])
                    _, p1 = bal.plateaux(ang)
                    d = p1[plat - 1] - p0[plat - 1]
                    return dict(s0, x=s0["x"] + d[0], y=s0["y"] + d[1])
                anims.append(Geste(s, suit))
                s.plages.append((t, rt, dict(s0), suit(1.0)))
                s.etat = suit(1.0)
        elif nom == "s_ecouler":
            r = float(a.get("jusqu_a", 1.0))
            if not 0 < r <= 1:
                _faute(sid, f"{key} : `jusqu_a` de 0 a 1 (part du sable passee en bas)")
            b["sab"] = 1.0 - r
            if b["sab"] >= a0["sab"]:
                _faute(sid, f"{key} : le sable est deja passe a {1 - a0['sab']:g}")

            def coule(u, a0=a0, b=b):
                e = _melange(a0, b, u)
                e["coule"] = min(1.0, u / 0.08, (1 - u) / 0.08) if u < 1 else 0.0
                return e
            anims.append(Geste(o, coule))
        elif nom == "s_effeuiller":
            npg = int(a.get("pages", 3))
            anims += _feuilles(o, a0, npg, rt)
        elif nom == "s_allumer":
            # Neutre : vert d'eau ; l'ambre n'eclaire qu'un gain declare
            # (reglage d'Alexandre du 12/12/2026).
            b["lum"] = 1.0
            b["lumc"] = ManimColor(COULEUR_NATURE[nat])
            # Un objet eteint prend tout de suite la couleur de son
            # eclairage : seule sa force monte. Avant, la couleur partait de
            # l'ambre par defaut et le contour passait par un blanc creme
            # (vu sur EP003 S10 et S20, 13/12/2026).
            if a0["lum"] <= 1e-3:
                a0["lumc"] = b["lumc"]
            anims.append(Geste(o, lambda u, a0=a0, b=b: _melange(a0, b, FRANCHE(u))))
            if nat in ("gain", "perte"):
                infos["sens"].append((key, nat, [_eclairage(o, b)]))
        elif nom == "barrer":
            # Une croix franche se trace sur l'objet, qui reste visible
            # dessous (demande d'Alexandre du 13/12/2026) : faire faillite,
            # fermer, supprimer. Neutre par defaut (blanc adouci) : une
            # faillite n'est pas forcement une perte pour le spectateur.
            if a0.get("barre", 0.0) > 1e-3:
                _faute(sid, f"{key} : objet_{o.k} est deja barre")
            b["barre"] = 1.0
            b["barc"] = ManimColor(COULEUR_BARRE[nat])
            a0["barc"] = b["barc"]
            anims.append(Geste(o, lambda u, a0=a0, b=b: _melange(a0, b, FRANCHE(u))))
            if nat == "perte":
                croix = o._croix(o.dessiner(dict(b, op=1.0)), b)
                infos["sens"].append((key, nat, [o._placer(croix, dict(b, op=1.0))]))
        if nat in ("gain", "perte") and nom in ("grandir", "retrecir", "se_remplir", "se_vider"):
            infos["sens"].append((key, nat, [o.rendu(dict(b, op=1.0, niv=0.0)
                                                      if nom in ("grandir", "retrecir")
                                                      else _seul_fond(o, b))]))
        o.etat = dict(b)
        o.etat.pop("coule", None)
        if nom == "fondre" and not int(a.get("pieces", 0)):
            o.etat["op"] = 0.0
        o.etats.append(dict(o.etat))
        for s_, _ in o.supports:
            s_.etats.append(dict(s_.etat))
        cues.at(t, *anims, rt=rt)
        o.plages.append((t, rt, dict(a0), dict(o.etat)))
        bx = boite_etat(o, o.etat) if o.etat["op"] > 0 else boite_etat(o, a0)
        if lieu is None:
            lieu = ((bx[0] + bx[1]) / 2, bx[2], (bx[1] - bx[0]) / 2, (bx[3] - bx[2]) / 2)
        infos["actions"].append({"cle": key, "nom": nom, "objet": o.k, "t": t, "rt": rt,
                                 "nature": nat})
        _ancre(cues, key, lieu, t,
               COULEUR_NATURE.get(nat) if nat != "neutre" else INK_SOFT)

    # Ancres des objets, enveloppes (toutes les places tenues) et obstacles.
    cues.obstacles = []
    env = {}
    for o in objets:
        bs = [o.boite(dict(e, op=1.0)) for e in o.etats]
        env[o.k] = (min(b[0] for b in bs), max(b[1] for b in bs),
                    min(b[2] for b in bs), max(b[3] for b in bs))
        x0, x1, y0, y1 = env[o.k]
        # Ce qu'une etiquette ne recouvre pas : chaque partie de l'objet, dans
        # chaque etat tenu (une balance n'est pas sa boite entiere).
        for e in o.etats:
            for part in o.rendu(dict(e, op=1.0, lum=0.0)).submobjects:
                if part.width > 1e-6 or part.height > 1e-6:
                    cues.obstacles.append((f"objet_{o.k}", _b(part)))
        c = ((x0 + x1) / 2, y0, (x1 - x0) / 2, (y1 - y0) / 2)
        t_entree = 0.0 if o.k in presents else \
            next((x["t"] for x in infos["actions"] if x["objet"] == o.k), 0.0)
        # Pose sur un plateau : l'etiquette d'abord du cote exterieur, loin du
        # fleau et des fils.
        ordre = {1: ("gauche", "bas", "haut", "droite"),
                 2: ("droite", "bas", "haut", "gauche")}.get(o.sur[1] if o.sur else 0,
                                                             ("bas", "haut", "droite", "gauche"))
        _ancre(cues, f"objet_{o.k}", c, t_entree, INK_SOFT, ordre)
        if o.k in noms:
            cle = f"nom_{o.k}"
            if cle in rev.fixed:
                t_nom = rev.times[cle]
                if t_nom < t_entree - 1e-6:
                    _faute(sid, f"{cle} a {t_nom:.2f} s, avant l'entree de objet_{o.k} "
                                f"({t_entree:.2f} s) : un nom ne precede pas ce qu'il nomme")
                cues.meta.setdefault("noms_objets", []).append(
                    {"ancre": f"objet_{o.k}", "texte_fr": noms[o.k], "t_rel_s": t_nom,
                     "declencheur": cle, "_nom_objet": True})
            else:
                # Sans revelation, il arrive avec l'objet (cues.anchor_times).
                cues.meta.setdefault("noms_objets", []).append(
                    {"ancre": f"objet_{o.k}", "texte_fr": noms[o.k], "t_rel_s": t_entree,
                     "_nom_objet": True})
    for x in infos.get("flaques", []):
        cues.obstacles.append(x)
    infos["enveloppes"] = env
    # Contact entre objets : ce que chacun occupe, et quand.
    infos["occupations"] = {o.k: _occupations(o, cues.dur, o.k in presents) for o in objets}

    if cam:
        z = float(cam.get("zoom", 1.06))
        v = cam.get("vers", [0.0, 0.0])
        if isinstance(v, int):
            if not 1 <= v <= n:
                _faute(sid, "camera : `vers` attend un objet de la scene")
            x0, x1, y0, y1 = env[v]
            v = [(x0 + x1) / 2, (y0 + y1) / 2]
        cx, cy = float(v[0]), float(v[1])
        if not 1.0 < z <= ZOOM_MAX + 1e-9:
            _faute(sid, f"camera : zoom {z:g} ; un mouvement leger va de 1 a {ZOOM_MAX:g}")
        lx, ly = FW / 2 * (1 - 1 / z), FH / 2 * (1 - 1 / z)
        cx, cy = float(np.clip(cx, -lx, lx)), float(np.clip(cy, -ly, ly))
        # La camera est du decor (briefs.DECOR) : son instant est lu tel quel
        # dans les revelations, et elle ne borne aucune action.
        t_cam = next((float(r["t_rel_s"]) for r in mb.get("revelations") or []
                      if r.get("element") == "camera"), rev.t(keys[0]) + 0.5)
        rt_cam = max(min(float(cam.get("duree", 3.0)), cues.dur - t_cam), MIN_RT)
        cues.meta["camera"] = {"t": t_cam, "rt": rt_cam, "zoom": z, "centre": (cx, cy)}
    for cle, nat, objs in infos["sens"]:
        cues.sens.append({"nom": cle, "nature": nat, "objets": [_sans_lisere(x) for x in objs],
                          "montant": None, "motif": []})
    cues.meta["scene"] = infos
    return VGroup(*[o.mob for o in objets])


def _etat_depart(sid, o, etat):
    """Applique a `o.etat` l'etat de depart d'un objet present des 0 s.
    Renvoie la nature de son eclairage (None s'il n'est pas allume)."""
    inconnues = sorted(set(etat) - set(CLES_ETAT))
    if inconnues:
        _faute(sid, f"objet_{o.k} : `etat` ne connait que {', '.join(CLES_ETAT)} "
                    f"(pas {', '.join(inconnues)})")
    e = o.etat
    e["op"] = 1.0
    if "niveau" in etat:
        if o.forme not in POUR["se_remplir"]:
            _faute(sid, f"objet_{o.k} : `niveau` ne vaut que pour {', '.join(POUR['se_remplir'])}")
        niv = float(etat["niveau"])
        if not 0 <= niv <= 1:
            _faute(sid, f"objet_{o.k} : niveau {niv:g}, de 0 a 1")
        e["niv"] = niv
    if "facteur" in etat:
        f = float(etat["facteur"])
        if not 0.3 <= f <= 2.5:
            _faute(sid, f"objet_{o.k} : facteur {f:g}, de 0,3 a 2,5")
        e["s"] = e["s"] * f
    if "sable" in etat:
        if o.forme != "hourglass":
            _faute(sid, f"objet_{o.k} : `sable` ne vaut que pour hourglass")
        r = float(etat["sable"])
        if not 0 <= r <= 1:
            _faute(sid, f"objet_{o.k} : sable {r:g} (part passee en bas), de 0 a 1")
        e["sab"] = 1.0 - r
    bar = etat.get("barre")
    if bar not in (None, False):
        bar = "neutre" if bar is True else bar
        if bar not in COULEUR_BARRE:
            _faute(sid, f"objet_{o.k} : barre {bar!r} (true : neutre, \"neutre\" ou \"perte\")")
        e["barre"] = 1.0
        e["barc"] = ManimColor(COULEUR_BARRE[bar])
    nat = etat.get("allume")
    if nat in (None, False):
        return None
    if nat is True:
        nat = "neutre"
    if nat not in NATURES_SCENE:
        _faute(sid, f"objet_{o.k} : allume {nat!r} ({', '.join(NATURES_SCENE)}, ou true : "
                    f"neutre)")
    e["lum"] = 1.0
    e["lumc"] = ManimColor(COULEUR_NATURE[nat])
    return nat


def _plafond(sid, mb):
    """Le decor `plafond` du brief, verifie : {"y", "present", "couleur"}, ou
    None."""
    p = mb.get("plafond")
    if p is None:
        return None
    if not isinstance(p, dict) or not isinstance(p.get("y"), (int, float)):
        _faute(sid, "`plafond` attend {\"y\": hauteur} (et `present`, `couleur`)")
    y = float(p["y"])
    if not PLAFOND_Y[0] <= y <= PLAFOND_Y[1]:
        _faute(sid, f"plafond a y = {y:g} : de {PLAFOND_Y[0]:g} a {PLAFOND_Y[1]:g} (au-dessus "
                    f"du sol, sous le titre)".replace(".", ","))
    return {"y": y, "present": bool(p.get("present", True)),
            "couleur": _couleur(p.get("couleur"), INK_SOFT)}


def _poser_plafond(seg, cues, rev, p):
    """Une ligne horizontale en tirets, d'un bord a l'autre : presente des
    0 s, ou tracee de gauche a droite sur la revelation `plafond`. Son
    libelle (ancre `plafond`) se pose au-dessus de son bout droit. Rien ne
    l'ecrit dessus (obstacle des libelles)."""
    from manim import DashedLine, Create, RIGHT
    y = p["y"]
    ligne = DashedLine([-PLAFOND_X, y, 0], [PLAFOND_X, y, 0], dash_length=0.18,
                       dashed_ratio=0.55, stroke_color=p["couleur"], stroke_width=3)
    if p["present"]:
        cues.add(ligne)
    else:
        if "plafond" not in rev.fixed:
            _faute(seg.get("id", "?"), "plafond trace (`present`: false) : il attend sa "
                                       "revelation `plafond`, sur son mot")
        cues.at(rev.t("plafond"), Create(ligne), rt=PLAFOND_RT)
    cues.obstacles.append(("plafond", (-PLAFOND_X, PLAFOND_X, y - 0.02, y + 0.02)))
    cues.point("plafond", (PLAFOND_X, y + 0.40))
    cues.anchor_align["plafond"] = RIGHT
    cues.anchor_widths["plafond"] = 4.0
    cues.anchor_colors["plafond"] = p["couleur"]
    cues.anchor_times["plafond"] = 0.0 if p["present"] else rev.t("plafond")
    cues.meta.setdefault("tailles", {})["plafond"] = SZ_LABEL
    p["ligne"] = ligne


def _construit(seg, dur):
    """Le plan construit sans rendu, ses revelations appliquees
    (`briefs.resolve`, comme au rendu et dans `build.collisions`) : un
    plafond trace sur son mot y trouve sa revelation (13/12/2026 ; avant,
    la continuite construisait le brief brut et s'arretait sur EP003 S20)."""
    import contextlib
    import io
    from briefs import resolve
    from components import Cues
    with contextlib.redirect_stderr(io.StringIO()):
        cible, _ = resolve(seg, dur, log=False)
        cues = Cues(dur)
        Scene(cible, cues)
    return cues


def etat_fin(seg, dur):
    """Ce qu'une scene laisse a l'ecran a la fin du plan, pour la continuite :
    {"objets": {k: (forme, etat, boite halo compris)}, "plafond": y ou None,
    "zoom": zoom de la camera}. Construit le plan sans rendu, comme le
    rendu le construit (`_construit`)."""
    cues = _construit(seg, dur)
    infos = cues.meta.get("scene") or {}
    out = {}
    for o in infos.get("objets", []):
        e = o.etats[-1]
        if e.get("op", 0) > 1e-3:
            out[o.k] = (o.forme, dict(e), o.boite(dict(e, op=1.0)))   # halo exclu : l'eclairage se juge a part
    pl = infos.get("plafond")
    cam = cues.meta.get("camera")
    return {"objets": out, "plafond": pl["y"] if pl else None,
            "zoom": cam["zoom"] if cam else 1.0}


def etat_debut(seg, dur):
    """Ce qu'une scene montre a 0 s : ses objets presents, son plafond present."""
    cues = _construit(seg, dur)
    infos = cues.meta.get("scene") or {}
    out = {}
    for o in infos.get("objets", []):
        if o.k in infos.get("presents", set()):
            e = o.etats[0]
            out[o.k] = (o.forme, dict(e), o.boite(dict(e, op=1.0)))   # halo exclu : l'eclairage se juge a part
    pl = infos.get("plafond")
    return {"objets": out, "plafond": pl["y"] if pl and pl["present"] else None, "zoom": 1.0}


def fautes_continuite(avant, apres, nom_avant, nom_apres):
    """Regle du 12/12/2026 : un plan qui continue une scene
    (`"suite": true`) commence exactement ou la precedente s'arrete - chaque
    objet visible a la fin est present des 0 s au meme endroit, a la meme
    taille, dans le meme etat ; le plafond aussi ; la camera revient a 1
    avant la coupe. Les objets se correspondent par leur numero."""
    f = []
    for k, (forme, e, b) in avant["objets"].items():
        if k not in apres["objets"]:
            f.append(f"objet_{k} ({forme}) visible a la fin de {nom_avant} n'est pas `present` "
                     f"au debut de {nom_apres} : il disparaitrait a la coupe")
            continue
        forme2, e2, b2 = apres["objets"][k]
        if forme2 != forme:
            f.append(f"objet_{k} : {forme} a la fin de {nom_avant}, {forme2} au debut de "
                     f"{nom_apres}")
            continue
        ecart = max(abs(x - y) for x, y in zip(b, b2))
        if ecart > SUITE_TOL:
            f.append(f"objet_{k} ({forme}) : place ou taille differente a la coupe (ecart "
                     f"{ecart:.2f})".replace(".", ","))
        for cle, quoi in (("niv", "niveau"), ("lum", "eclairage"), ("sab", "sable"),
                          ("barre", "croix (barrer)")):
            if abs(float(e.get(cle, 0)) - float(e2.get(cle, 0))) > 0.01:
                f.append(f"objet_{k} ({forme}) : {quoi} {float(e.get(cle, 0)):g} a la fin de "
                         f"{nom_avant}, {float(e2.get(cle, 0)):g} au debut de "
                         f"{nom_apres}".replace(".", ","))
        if e.get("barre", 0) > 1e-3 and _ecart_couleurs(e["barc"], e2.get("barc", e["barc"])) > 0.02:
            f.append(f"objet_{k} ({forme}) : couleur de la croix differente a la coupe")
        for cle, quoi in (("lumc", "couleur d'eclairage"), ("col", "couleur"),
                          ("fond", "remplissage")):
            if e.get("lum", 1) <= 1e-3 and cle == "lumc":
                continue
            if _ecart_couleurs(e[cle], e2[cle]) > 0.02:
                f.append(f"objet_{k} ({forme}) : {quoi} differente a la coupe")
    for k in apres["objets"]:
        if k not in avant["objets"]:
            f.append(f"objet_{k} `present` au debut de {nom_apres} n'etait pas visible a la fin "
                     f"de {nom_avant} : il surgirait a la coupe (apparaitre, sur son mot)")
    if avant["plafond"] != apres["plafond"]:
        ecrit = lambda y: "absent" if y is None else f"a y = {y:g}".replace(".", ",")
        f.append(f"plafond {ecrit(avant['plafond'])} a la fin de {nom_avant}, "
                 f"{ecrit(apres['plafond'])} au debut de {nom_apres}")
    if abs(avant["zoom"] - 1.0) > 1e-6:
        f.append(f"camera : {nom_avant} finit au zoom {avant['zoom']:g} : la coupe "
                 f"sauterait (pas de camera dans un plan que la scene continue)")
    return f


def _sans_lisere(m):
    """Le dessin sans ses liserés graves (couleur du fond) : un trait du
    dessin, pas une couleur de sens (reglage d'Alexandre du 12/12/2026)."""
    out = VGroup()
    for sm in m.family_members_with_points():
        if getattr(sm, "lisere", False):
            continue
        if sm.get_fill_opacity() <= 1e-3 and sm.get_stroke_width() > 1e-3 \
                and ManimColor(sm.get_stroke_color()).to_hex().upper() == ManimColor(BG).to_hex().upper():
            continue
        out.add(sm.copy())
    return out


def _eclairage(o, e):
    """Ce qui eclaire un objet allume : son halo et ce qui a pris la couleur
    de l'eclairage (contour, cerne des pieces). Le remplissage et le niveau
    gardent leur couleur et ne sont pas juges comme sens."""
    c = ManimColor(e["lumc"]).to_hex().upper()
    out = VGroup()
    for sm in o.rendu(dict(e, op=1.0)).family_members_with_points():
        trait = sm.get_stroke_width() > 1e-3 and sm.get_stroke_opacity() > 1e-3 and \
            ManimColor(sm.get_stroke_color()).to_hex().upper() == c
        plein = sm.get_fill_opacity() > 1e-3 and \
            ManimColor(sm.get_fill_color()).to_hex().upper() == c
        if trait or plein:
            out.add(sm.copy())
    return out


def _surfaces(m):
    """Les surfaces pleines d'un dessin : ni halo, ni point du trace, ni
    croix de `barrer`."""
    return [sm for sm in m.family_members_with_points()
            if sm.get_fill_opacity() > 0.05 and not getattr(sm, "halo", False)
            and not getattr(sm, "trait", False) and not getattr(sm, "croix", False)]


def _surfaces_repeintes(o, e):
    """Combien de surfaces pleines de l'objet changent de couleur quand il
    s'allume (dessin allume contre le meme dessin eteint)."""
    allume = _surfaces(o.dessiner(dict(e, op=1.0)))
    eteint = _surfaces(o.dessiner(dict(e, op=1.0, lum=0.0)))
    if len(allume) != len(eteint):
        return abs(len(allume) - len(eteint)) or 1
    return sum(1 for a, b in zip(allume, eteint)
               if _ecart_couleurs(a.get_fill_color(), b.get_fill_color()) > 0.02)


def _ecart_couleurs(a, b):
    """Distance entre deux couleurs (RGB de 0 a 1)."""
    return float(np.linalg.norm(np.array(ManimColor(a).to_rgb()) - np.array(ManimColor(b).to_rgb())))


def _seul_fond(o, e):
    """Le remplissage seul d'un objet, pour juger sa couleur de sens."""
    full = o.rendu(dict(e, op=1.0))
    fonds = [sm for sm in full.family_members_with_points()
             if sm.get_fill_opacity() > 1e-3 and sm.get_stroke_width() <= 1e-3
             and not isinstance(sm, Dot)]
    return VGroup(*fonds) if fonds else full


def _ancre(cues, nom, lieu, t, couleur, ordre=("bas", "haut", "droite", "gauche")):
    """Ancre d'etiquette : sous ce qu'elle nomme, sinon autour, dans `ordre`."""
    x, y0, demi_w, demi_h = lieu
    cues.point(nom, (x, y0 - 0.42))
    cues.anchor_widths[nom] = 3.4
    cues.anchor_colors[nom] = couleur
    cues.anchor_times[nom] = t
    cues.anchor_geo[nom] = ("noeud", np.array([x, y0 + demi_h, 0.0]), max(demi_w, demi_h),
                            tuple(ordre))


def _fente(o, e):
    """La fente de la tirelire (grille Lucide ~ (13, 5)), en coordonnees de la scene."""
    k = o.kg
    decal = np.array([0.0, (o._bbox()[1] - 12.0) * k, 0.0])
    p = _g(k, 12.6, 5.2) + decal
    return np.array([e["x"], e["y"], 0.0]) + p * e["s"]


def _pieces_dans(o, e, npc, rt, couleur):
    """Des pieces tombent dans la fente une a une pendant le remplissage."""
    out = []
    fente = _fente(o, e)
    r = 0.16 * o.h / HAUTEUR * 1.4
    for j in range(npc):
        d0, d1 = j / npc * 0.85, j / npc * 0.85 + 0.35

        def dessin(u, d0=d0, d1=d1):
            w = (u - d0) / (d1 - d0)
            p = piece(r, couleur)
            if w <= 0 or w >= 1:
                return _alpha(p.move_to(fente + UP * 2.0), 0.0)
            y = fente[1] + 2.0 * (1 - w ** 2) + r * 0.2
            p.move_to([fente[0], y, 0])
            op = min(1.0, w / 0.15) * (1.0 if w < 0.85 else (1 - w) / 0.15)
            return _alpha(p, op)
        out.append(GesteEphemere(Ephemere(dessin)))
    return out


FLAQUE_LARG = 1.35      # une piece fondue s'etale (largeur) ...
FLAQUE_HAUT = 0.32      # ... et s'affaisse (hauteur)


def _flaque(r, x, sol):
    """La flaque d'une piece fondue, telle que le dessin la laisse."""
    return Circle(radius=r, stroke_width=0, fill_color=NEG, fill_opacity=1) \
        .move_to([x, sol + r, 0]) \
        .stretch(FLAQUE_HAUT, 1, about_point=[x, sol, 0]) \
        .stretch(FLAQUE_LARG, 0, about_point=[x, sol, 0])


def _places_flaques(o, e, npc, r, cote):
    """Les x des flaques d'un cote de l'objet (1 a droite, -1 a gauche) et
    leur boite (x0, x1, y0, y1)."""
    x_bord = e["x"] + cote * (o.largeur() * e["s"] / 2 + 0.5)
    xs = [x_bord + cote * j * (2.6 * r) for j in range(npc)]
    sol = e["y"]
    demi = FLAQUE_LARG * r
    return xs, (min(xs) - demi, max(xs) + demi, sol, sol + 2 * r * FLAQUE_HAUT)


def _pieces_qui_fondent(o, e, npc, autres=()):
    """Des pieces sortent de la tirelire, tombent a cote et fondent (NEG).

    Elles tombent du cote ou il y a la place (decision d'Alexandre du
    12/12/2026) : a droite si les flaques y restent dans l'image, a la marge
    pres, et loin des autres objets (halos compris) ; sinon a gauche. Si
    aucun cote ne convient, a droite, et `make check` refuse."""
    from components import MARGE_ENCART as m
    fente = _fente(o, e)
    r = 0.24 * o.h / HAUTEUR
    sol = e["y"]

    def libre(b):
        if b[0] < -FW / 2 + m or b[1] > FW / 2 - m:
            return False
        return not any(max(b[0], a[0]) - min(b[1], a[1]) < m and
                       max(b[2], a[2]) - min(b[3], a[3]) < m for a in autres)
    xs = next((xs for xs, b in (_places_flaques(o, e, npc, r, c) for c in (1, -1))
               if libre(b)), _places_flaques(o, e, npc, r, 1)[0])
    eph, flaques, boites = [], [], []
    for j in range(npc):
        x_fin = xs[j]
        d0 = j * 0.10

        def dessin(u, j=j, x_fin=x_fin, d0=d0):
            # Bleue en vol, NEG des qu'elle touche le sol : jamais de melange
            # des deux (un mauve passait, vu sur EP003 S10, 13/12/2026).
            p = piece(r, ManimColor(NEG) if u - d0 >= 0.38 else ManimColor(CONTRIB))
            w = float(np.clip((u - d0) / 0.38, 0.0, 1.0))
            if u <= d0:
                return _alpha(p.move_to(fente), 0.0)
            if w < 1:
                # Elle saute de la fente et retombe a cote, en arc.
                x = fente[0] + (x_fin - fente[0]) * w
                y = fente[1] + (sol + r - fente[1]) * w + 1.4 * np.sin(np.pi * w)
                return _alpha(p.move_to([x, y, 0]), min(1.0, w / 0.12))
            m = float(np.clip((u - 0.52) / 0.48, 0.0, 1.0))
            p.move_to([x_fin, sol + r, 0])
            if m > 0:
                s = rate_functions.smooth(m)
                p.stretch(1 - 0.68 * s, 1, about_point=[x_fin, sol, 0])
                p.stretch(1 + 0.35 * s, 0, about_point=[x_fin, sol, 0])
            # La flaque reste visible : la perte ne disparait pas de l'image.
            return _alpha(p, 1.0 - 0.4 * rate_functions.smooth(max(0.0, (m - 0.5) / 0.5)))
        eph.append(Ephemere(dessin))
        rouge = _flaque(r, x_fin, sol)
        flaques.append(rouge)
        boites.append(rouge)
    g = VGroup(*boites)
    lieu = (float(g.get_center()[0]), float(g.get_bottom()[1]), g.width / 2, g.height / 2)
    return eph, lieu, flaques


def _feuilles(o, e, npg, rt):
    """Le calendrier s'effeuille : `npg` feuilles se detachent et s'envolent."""
    out = []
    for j in range(npg):
        d0 = j / npg * 0.8
        d1 = min(d0 + 0.45, 1.0)

        def dessin(u, d0=d0, d1=d1):
            f = o.page(dict(e, op=1.0))
            w = (u - d0) / (d1 - d0)
            if w <= 0 or w >= 1:
                return _alpha(f, 0.0)
            coin = f.get_corner(UP + LEFT)
            s = rate_functions.ease_in_quad(w)
            f.rotate(-0.55 * s, about_point=coin)
            f.shift(np.array([1.1, 0.9, 0.0]) * s * e["s"])
            return _alpha(f, 1.0 - s)
        out.append(GesteEphemere(Ephemere(dessin)))
    return out


def _union(a, b):
    return (min(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), max(a[3], b[3]))


def _occupations(o, dur, present):
    """Ou l'objet est, et quand : [(debut, fin, boite, boite halo compris)].
    Un etat tenu occupe sa boite de la fin d'un geste au debut du suivant ;
    pendant un geste, l'objet occupe l'union de ses boites de depart et
    d'arrivee (glissement, croissance, eclairage qui monte). Rien avant son
    entree, rien apres un `fondre` qui l'efface. Sert au contact entre
    objets (13/12/2026) : deux objets ne se jugent que sur ce qu'ils
    occupent au meme instant."""
    out = []
    cur, visible, t_prec = dict(o.etats[0]), present, 0.0
    for t, rt, a0, b in sorted(o.plages, key=lambda x: x[0]):
        if visible and t > t_prec:
            out.append((t_prec, t, o.boite(dict(cur, op=1.0)),
                        o.boite(dict(cur, op=1.0), halo=True)))
        out.append((t, t + rt,
                    _union(o.boite(dict(a0, op=1.0)), o.boite(dict(b, op=1.0))),
                    _union(o.boite(dict(a0, op=1.0), halo=True),
                           o.boite(dict(b, op=1.0), halo=True))))
        cur, visible, t_prec = dict(b), b.get("op", 1.0) > 1e-3, max(t_prec, t + rt)
    if visible and dur > t_prec:
        out.append((t_prec, dur, o.boite(dict(cur, op=1.0)),
                    o.boite(dict(cur, op=1.0), halo=True)))
    return out


def _contact(occ_a, occ_b, m, halo):
    """Plus petit ecart entre deux objets a un meme instant (boites, halos
    compris ou non), ou None s'ils ne coexistent jamais. Un ecart negatif
    est un recouvrement."""
    i = 3 if halo else 2
    pire = None
    for x in occ_a:
        for y in occ_b:
            if max(x[0], y[0]) > min(x[1], y[1]):
                continue                      # jamais au meme instant
            A, B = x[i], y[i]
            e = max(max(A[0], B[0]) - min(A[1], B[1]), max(A[2], B[2]) - min(A[3], B[3]))
            pire = e if pire is None else min(pire, e)
    return pire


# --- Controles propres a la famille (appeles par build.collisions) ----------------

def mots(texte):
    import re
    return re.findall(r"[^\W_]+(?:['’-][^\W_]+)*", str(texte))


def fautes_scene(seg, cues):
    """Placement et texte d'un plan Scene : objets dans l'image et ecartes,
    camera legere qui garde tout dans l'image, trois mots au plus."""
    from components import MARGE_ENCART
    fautes = []
    mb = seg.get("manim_brief") or {}
    infos = cues.meta.get("scene") or {}
    ancres_ok = ("titre_haut", "bas")
    n_mots, etiquettes = 0, 0
    for ov in seg.get("overlay_texte") or []:
        a = ov.get("ancre", "")
        if a == "bas":
            continue
        import re
        if a == "plafond":
            if not (mb.get("plafond")):
                fautes.append("overlay sur l'ancre 'plafond' sans decor `plafond`")
            n_mots += len(mots(ov.get("texte_fr", "")))
            continue
        if a not in ancres_ok and not re.fullmatch(r"(objet|action)_\d+", a):
            fautes.append(f"overlay sur l'ancre {a!r} : une scene ne porte qu'une etiquette "
                          f"(objet_k ou action_k), et au plus un titre")
            continue
        if a != "titre_haut":
            etiquettes += 1
        n_mots += len(mots(ov.get("texte_fr", "")))
    if etiquettes > 1:
        fautes.append(f"{etiquettes} etiquettes : une scene en porte une seule")
    if n_mots > MOTS_MAX:
        fautes.append(f"{n_mots} mots a l'ecran (titre compris, source non comprise) : une "
                      f"scene en montre {MOTS_MAX} au plus")
    m = MARGE_ENCART
    env = infos.get("enveloppes", {})
    objets = {o.k: o for o in infos.get("objets", [])}
    lim = (-FW / 2 + m, FW / 2 - m, -FH / 2 + m, FH / 2 - m)
    for k, b in env.items():
        if b[0] < lim[0] or b[1] > lim[1] or b[2] < lim[2] or b[3] > lim[3]:
            fautes.append(f"objet_{k} sort de l'image ou en serre le bord de moins de "
                          f"{m:.2f}".replace(".", ","))
    # Les flaques d'un `fondre` restent visibles jusqu'a la fin : comme un
    # objet, a la marge du bord au moins (decision du 12/12/2026).
    for nom, b in infos.get("flaques", []):
        if b[0] < lim[0] or b[1] > lim[1] or b[2] < lim[2] or b[3] > lim[3]:
            fautes.append(f"{nom} : les flaques sortent de l'image ou en serrent le bord de "
                          f"moins de {m:.2f}".replace(".", ","))
    ks = sorted(env)
    for i, a in enumerate(ks):
        for b in ks[i + 1:]:
            oa, ob = objets[a], objets[b]
            lies = (oa.sur and oa.sur[0] is ob) or (ob.sur and ob.sur[0] is oa)
            if lies:
                continue
            # Seulement ce qui coexiste a l'ecran au meme instant, gestes
            # compris (decision d'Alexandre du 13/12/2026) : avant, chaque
            # etat tenu de l'un etait compare a chaque etat tenu de l'autre,
            # et EP003 S20b etait refuse pour le personnage allume contre la
            # main a une place qu'elle avait deja quittee.
            occ = infos.get("occupations", {})
            e = _contact(occ.get(a, []), occ.get(b, []), m, halo=False)
            if e is not None and e < m:
                fautes.append(f"objet_{a} et objet_{b} se touchent ou s'approchent a moins de "
                              f"{m:.2f}".replace(".", ","))
                continue
            # Halos compris (reglage d'Alexandre du 12/12/2026).
            e = _contact(occ.get(a, []), occ.get(b, []), m, halo=True)
            if e is not None and e < m:
                fautes.append(f"objet_{a} et objet_{b} : leurs halos se touchent ou "
                              f"s'approchent a moins de {m:.2f}".replace(".", ","))
    # Un objet allume garde un niveau lisible (reglage du 12/12/2026) : son
    # remplissage ne prend pas la couleur de l'eclairage ni celle du fond.
    for o in infos.get("objets", []):
        for e in o.etats:
            if e.get("lum", 0) > 1e-3 and e.get("niv", 0) > 1e-3 and o.forme not in (
                    "pieces", "piece", "balance", "personnage"):
                if min(_ecart_couleurs(e["fond"], e["lumc"]),
                       _ecart_couleurs(e["fond"], BG)) < NIVEAU_LISIBLE:
                    fautes.append(f"objet_{o.k} allume : son niveau ({e['niv']:g}) n'est plus "
                                  f"lisible, remplissage trop proche de l'eclairage ou du fond "
                                  f"- un autre `remplissage`")
                    break
    # On eclaire, on ne repeint pas (decision d'Alexandre du 13/12/2026) :
    # allume, un objet garde la couleur de chacune de ses surfaces ; seuls le
    # halo, le contour et le cerne prennent la couleur de l'eclairage.
    for o in infos.get("objets", []):
        for e in o.etats:
            if e.get("lum", 0) > 1e-3 and _surfaces_repeintes(o, e):
                fautes.append(f"objet_{o.k} allume : {_surfaces_repeintes(o, e)} surface(s) "
                              f"repeinte(s) de la couleur de l'eclairage - un objet allume "
                              f"garde ses couleurs, seuls le halo et le contour s'eclairent")
                break
    cam = cues.meta.get("camera")
    if cam:
        # Decision du 11/12/2026 : la camera agit sur les objets et leur
        # etiquette ; le titre et la source restent fixes a l'ecran. Juge a
        # l'ecran, zoom atteint : objets dans l'image (marge), etiquette
        # dedans, ni l'un ni l'autre a moins de la marge du titre ou de la
        # source ; titre et source poses avant que la camera parte.
        z, (cx, cy) = cam["zoom"], cam["centre"]

        def ecran(b):
            return ((b[0] - cx) * z, (b[1] - cx) * z, (b[2] - cy) * z, (b[3] - cy) * z)
        fixes = [(l, t) for l, t in _libelles_t(cues) if _fixe(l)]
        mobiles = [(f"objet_{k}", ecran(v), m) for k, v in env.items()] + \
            [(f"{nom} (flaques)", ecran(v), m) for nom, v in infos.get("flaques", [])] + \
            [(getattr(l, "nom", "libelle"), ecran(_b(l)), 0.0)
             for l, _ in _libelles_t(cues) if not _fixe(l)]
        for nom, b, mm in mobiles:
            if b[0] < -FW / 2 + mm or b[1] > FW / 2 - mm or b[2] < -FH / 2 + mm \
                    or b[3] > FH / 2 - mm:
                fautes.append(f"camera (zoom {z:g}) : {nom} sort de l'image"
                              + (" ou en serre le bord" if mm else ""))
            for l, _ in fixes:
                f = _b(l)
                if max(b[0], f[0]) - min(b[1], f[1]) < m and \
                        max(b[2], f[2]) - min(b[3], f[3]) < m:
                    fautes.append(f"camera (zoom {z:g}) : {nom} vient a moins de "
                                  f"{m:.2f} du libelle fixe {l.nom}".replace(".", ","))
        for l, fin in fixes:
            if fin > cam["t"] + 1e-6:
                fautes.append(f"camera partie a {cam['t']:.2f} s, avant que {l.nom} soit "
                              f"pose ({fin:.2f} s)")
    return fautes


def _fixe(l):
    """Le titre et la source : fixes a l'ecran pendant le mouvement de camera."""
    return str(getattr(l, "nom", "")).startswith(("titre_haut ", "bas "))


def _libelles_t(cues):
    """[(libelle, fin de son arrivee)]."""
    out = []
    for t, anims, rt in cues.items:
        for a in anims:
            m = getattr(a, "mobject", None)
            if m is not None and getattr(m, "role", None) == "libelle":
                out.append((m, t + rt))
    return out


def _b(m):
    return (float(m.get_left()[0]), float(m.get_right()[0]), float(m.get_bottom()[1]),
            float(m.get_top()[1]))


class Camera(Animation):
    """Le mouvement de camera d'un plan Scene : le cadre du rendu se resserre
    de 1 a `zoom` autour de `centre`. N'anime aucun objet : il change ce que
    la camera cadre. Les objets et leur etiquette suivent ; les `fixes` (titre
    et source) recoivent la transformation inverse a chaque image et restent
    a leur place a l'ecran (decision du 11/12/2026)."""

    def __init__(self, scene, zoom, centre, fixes=(), **kw):
        from manim import Mobject
        self.fixes = list(fixes)
        self.prec = None
        cam = scene.camera
        self.cam, self.zoom = cam, float(zoom)
        self.w0, self.h0 = float(cam.frame_width), float(cam.frame_height)
        self.c0 = np.array(cam.frame_center, dtype=float)
        self.c1 = np.array([*centre, 0.0])
        super().__init__(Mobject(), rate_func=rate_functions.ease_in_out_sine, **kw)

    def interpolate_mobject(self, alpha):
        z = 1.0 + (self.zoom - 1.0) * alpha
        self.cam.frame_width = self.w0 / z
        self.cam.frame_height = self.h0 / z
        fc = self.c0 + (self.c1 - self.c0) * alpha
        self.cam.frame_center = fc
        self.cam.pixel_array_to_cairo_context = {}
        z0, fc0 = self.prec or (1.0, self.c0)
        for m in self.fixes:
            # Meme place a l'ecran : p' = fc + (p - fc0) * z0 / z.
            m.shift(-fc0).scale(z0 / z, about_point=ORIGIN).shift(fc)
        self.prec = (z, fc)

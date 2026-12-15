# -*- coding: utf-8 -*-
"""Composants graphiques - un par valeur de `manim_brief.composant`.

Chaque fonction recoit le segment et un objet `Cues`, y depose ses mobjects
statiques et ses animations horodatees. Elle ne joue rien elle-meme : la scene
fusionne ensuite ces reperes avec ceux des overlays.

Un composant ne se pose pas d'un bloc. Il declare ses parties dans l'ordre ou
elles entrent - une annee, une courbe, une aire, un jalon - et les confie a un
`Reveal`, qui donne a chacune son top de depart. La cadence par defaut est
celle du composant ; le script la remplace plan par plan avec
`manim_brief.reveals`. Les noms de parties sont listes dans LISEZ-MOI.md.

Regle de fond : les valeurs ecrites a l'ecran sont celles du `manim_brief`,
qui sont sourcees. Le modele d'epargne ne sert qu'a dessiner la silhouette
entre ces points.
"""

import re
import sys

from manim import *
import numpy as np

from style import (BG, BG_LIFT, INK, INK_SOFT, MUTED, RULE, RULE_SOFT, CONTRIB, INTEREST,
                   TEAL, NEG, MANQUE, WHITE_DIM, PLOT_W, PLOT_H, Y_TOP, X_LEFT, X_RIGHT,
                   SZ_TITLE, SZ_BODY, SZ_LABEL, SZ_SOURCE,
                   txt, fade_up, euro, pct)
from plotting import (Frame, FrameLog, epargne_mensuelle, calibrate, compound_index,
                      monotone_curve, nice_ceiling)


class Cues:
    """Liste d'animations horodatees, en secondes depuis le debut du segment."""

    def __init__(self, dur):
        self.dur = dur
        self.static = []
        self.items = []
        self.legend_colors = []   # couleurs reprises par les overlays 'legende'
        self.anchors = set()      # ancres d'overlay presentes, pour laisser la place
        # Points d'ancrage nommes exportes par le composant, en unites Manim :
        # {nom: (x, y, rotation_deg)}. Ecrits dans Sxx.anchors.json au rendu,
        # et lus par les overlays 'axe_x' / 'axe_y'.
        self.points = {"titre_haut": (0.0, Y_TOP, 0)}
        # Mesures pour make check : fin de construction du cadre, debut de la
        # premiere animation de donnee.
        self.meta = {}
        # Ancres nommees des familles pilotes (option_k, noeud_k, lien_k) :
        # couleur et largeur maximale du libelle que l'overlay y pose.
        self.anchor_colors = {}
        self.anchor_widths = {}
        # ... et l'instant ou l'ancre apparait, pour un nom sans declencheur.
        self.anchor_times = {}
        # Ancres posees telles quelles, sans recherche de place : le bord du
        # libelle qui se cale sur le point (ORIGIN : centre ; LEFT : il part
        # du point vers la droite).
        self.anchor_align = {}
        # Geometrie de ce que nomme un libelle (noeud, lien), pour lui chercher
        # une autre place, et ce qu'un libelle ne doit pas recouvrir,
        # [(nom, (x0, x1, y0, y1))] : exportes par le composant, lus par les
        # overlays et par make check.
        self.anchor_geo = {}
        # Etiquettes de valeur et ce qu'elles chiffrent, pour make check :
        # [(etiquette, boite de sa cible (x0, x1, y0, y1), serie, nom)] ; et
        # les courbes echantillonnees de chaque serie, {serie: points}.
        self.etiquettes = []
        self.courbes = {}
        self.obstacles = []
        # Accolades d'ecart d'un LineChart, pour make check : [{"nom", "haut",
        # "trait", "attendu" (y ecran des deux points), "x"}] ; et la marque
        # de coupure d'un axe qui ne part pas de 0 (`y_min`).
        self.accolades = []
        self.coupure = None
        # Fin de chaque trace de courbe {"series_k": instant} : make check
        # refuse un trace qui finit moins de TRACE_FIN_MARGE avant la fin du
        # plan (regle du 17/11/2026).
        self.fins_trace = {}
        # Code couleur de sens, pour make check : ce que le plan presente comme
        # un gain ou une perte, [{"nom", "nature", "objets", "montant"}] -
        # les objets traces et l'etiquette du montant (ou None).
        self.sens = []
        # Traits de repere (seuil, mediane, cas) qu'aucun texte ne doit toucher,
        # pour make check : [(nom, boite (x0, x1, y0, y1) - le trait prolonge
        # jusqu'au rang ou s'ecrit sa valeur -, ids des textes du graphique
        # qui sont les siens, ancres des libelles qui sont les siens)].
        self.traits = []
        # Montants des liens de Flux, pour make check : [(nom, etiquette,
        # points du trajet du lien, rayon des particules)].
        self.montants = []
        # Cases d'une Grille, pour make check : [(nom du groupe, [boites des
        # cases, rangee par rangee], colonnes)].
        self.cases = []
        # Elements que le brief peut accentuer (`accents`), {cle: [objets]},
        # et les accents poses, pour make check : [(nom, cle, cadre, nature)].
        self.parties = {}
        self.accents = []
        # Le nom (overlay) d'un element accentuable, {cle: ancre} : le cadre
        # d'accent l'englobe une fois les overlays poses (Flux : node_k ->
        # noeud_k, 16/12/2026).
        self.noms = {}
        # Objets d'une partie qui sont a eux seuls un autre element du
        # catalogue, avec sa propre revelation (Grille : la valeur exacte,
        # `valeur_k`, dans `groupe_k`), {cle: [objets]}.
        self.distincts = {}

    def partie(self, cle, *objets):
        """Declare un element du graphique que le brief peut accentuer."""
        self.parties[str(cle)] = [o for o in objets if o is not None]

    def distinct(self, cle, *objets):
        """Dit que ces objets de la partie `cle` sont un element distinct, que
        le script revele par son propre mot : un accent sur `cle` peut venir
        avant eux (il ne les montre pas : ils arrivent sur leur mot)."""
        self.distincts.setdefault(str(cle), []).extend(o for o in objets if o is not None)

    def add(self, *m):
        self.static.extend(m)
        return m[0] if len(m) == 1 else m

    def at(self, t, *anims, rt=0.8):
        if anims:
            self.items.append((float(t), list(anims), float(rt)))

    def late(self, t, margin=1.2):
        """Borne un top de depart pour qu'il tienne dans la duree du segment."""
        return min(float(t), max(0.0, self.dur - margin))

    def etiquette(self, lab, cible, serie, nom):
        """Declare une etiquette de valeur et sa cible : un point (x, y, ...)
        ou une boite (x0, x1, y0, y1)."""
        c = tuple(float(v) for v in cible)
        if len(c) != 4:
            c = (c[0], c[0], c[1], c[1])
        self.etiquettes.append((lab, c, serie, nom))

    def point(self, name, xy, rot=0):
        self.points[name] = (float(xy[0]), float(xy[1]), rot)

    def frame_anchors(self, fr, below=0.75, left=0.55):
        """Ancres d'axes d'un cadre de trace.

        `axe_x` : centre sous l'axe horizontal. `axe_y` : a gauche de l'axe
        vertical, texte pivote de 90 degres. `below` laisse la place des
        graduations quand le composant en ecrit."""
        self.point("axe_x", (fr.c[0], fr.py(fr.y0) - below))
        self.point("axe_y", (fr.px(fr.x0) - left, fr.c[1]), rot=90)


# --- Apparitions echelonnees -------------------------------------------------
# Un plan entre par etapes, et c'est le script qui en decide. Quatre ecritures,
# toutes facultatives, dans `manim_brief.reveals` :
#
#   "reveals": [1.6, 8.0, 13.0]                          des tops, dans l'ordre
#   "reveals": [{"target": "gross_return", "at": 8.0}]   une partie nommee
#   "reveals": {"start": 1.4, "step": 2.2}               une cadence reglee
#   "reveals": "together"                                tout au meme top
#
# Sans cette cle, chaque composant garde sa cadence propre : les briefs deja
# ecrits se rendent a l'identique.

_TOGETHER = ("together", "ensemble")
MIN_RT = 0.3            # plancher d'une apparition calee par le script
CONTINUOUS_MAX = 6.0    # plafond de ce qui se trace : courbe, aire, bande, barre qui monte
PUNCTUAL_MAX = 1.5      # plafond de ce qui surgit : repere, accolade, annotation, ligne de reference
LABEL_RT = 0.3          # une etiquette chiffree : apparition ponctuelle
TRACE_FIN_MARGE = 2.0   # une courbe finit son trace 2 s au moins avant la fin de son plan
FRAME_MAX = 4.0         # le cadre se construit en 4 s au plus
FRAME_MIN = 1.0         # ... et cede jusqu'a 1 s devant le premier trace (regle v2)
FRAME_RULE = "v2"       # "v1" : le cadre d'abord (23/09/2026), archivee ; voir _frame_end
BARS_RULE = "v3-phrase" # barre suivante : "v2-anticipation" monte jusqu'a 6 s avant son mot,
                        # meme pendant que la voix parle encore de la precedente (25/09/2026),
                        # archivee ; "v3-phrase" attend le debut de la phrase qui porte son
                        # propre mot ; si l'ecran resterait fige plus de 4 s d'ici la, la
                        # barre precedente est mise en avant au milieu de l'attente
                        # (retenue le 18/10/2026) ; "v3", la fin de la phrase qui porte le
                        # mot de la precedente (essayee, non retenue). Voir Bars.
BAR_MIN_GROW = 0.6      # croissance plus courte : la barre surgit, comme une etiquette

# --- Encarts « centre » -------------------------------------------------------
# Un encart ne recouvre jamais le graphique : des qu'un plan en porte un, une
# colonne lui est reservee a droite et le graphique se resserre a gauche de
# GRAPHE_DROITE. Trois encarts au plus a l'ecran : le quatrieme prend la place
# du plus ancien, qui sort en fondu (scenes.add_overlays).
ENCART_RULE = "v2-zone" # "v1" : encarts poses a x = 4,15 par-dessus le graphique, empiles
                        # sans limite (le quatrieme sortait de l'image), archivee le
                        # 12/11/2026 ; "v2-zone" : colonne reservee, rotation a trois.
ENCART_X = 4.75         # centre de la colonne des encarts
ENCART_W = 4.2          # largeur maximale d'un encart
ENCART_H = 1.55         # hauteur maximale d'un encart
ENCART_Y = (1.35, -0.40, -2.15)             # centre des trois emplacements
ENCART_GAUCHE = ENCART_X - ENCART_W / 2     # bord gauche de la colonne
GRAPHE_DROITE = ENCART_GAUCHE - 0.30        # limite droite du graphique, encarts presents
ENCART_SORTIE = 0.35    # fondu de sortie du plus ancien, juste avant l'arrivee du nouveau
MARGE_ENCART = 0.15     # vide minimal autour d'un encart, dans tous les plans : autre encart,
                        # libelle, element du graphique, bord de l'image (make check,
                        # 20 px en 1080p)
# Typographie : les trois emplacements des textes « centre », centres entre le
# titre et la source et espaces de 2,05 (avant le 13/11/2026 : 0,95 / -0,95 /
# -2,85, espaces de 1,9 - deux grands textes voisins se touchaient presque et
# le troisieme arrivait au ras de la source). Deux textes : memes ecarts,
# centres sur l'image.
TYPO_PAS = 2.05
TYPO_Y = (1.66, -0.39, -2.44)
TYPO_H = TYPO_PAS - MARGE_ENCART    # hauteur maximale d'un texte : la marge reste libre


def reserve_encarts(cues):
    """Le plan porte-t-il des encarts « centre » ? Le graphique leur cede alors
    la colonne de droite."""
    return ENCART_RULE != "v1" and "centre" in cues.anchors
COMPARAISON_RULE = "v2" # "v1" : cadre habituel meme si la premiere donnee tarde, et toute
                        # jauge anticipe (17/10/2026), archivee ; voir Comparaison
MIN_LEAD = 0.5          # temps minimal d'un trace pour rejoindre son premier point
GAP = 0.2               # respiration entre deux animations successives


def _reveal_spec(seg):
    return ((seg or {}).get("manim_brief") or {}).get("reveals")


def reveal_count(seg, default):
    """Combien d'apparitions le script demande, sinon `default`.

    Pour les composants qui posent une masse d'objets d'un seul geste : le
    script dit en combien de fois elle se pose, le composant la decoupe.
    """
    spec = _reveal_spec(seg)
    return len(spec) if isinstance(spec, list) and spec else int(default)


class Reveal:
    """Calendrier d'apparitions : une partie, un top de depart.

    `keys` porte la cadence, dans l'ordre d'entree a l'ecran. `extras` liste
    les parties derivees - un repere qui suit sa courbe, une accolade qui suit
    ses barres : le composant leur donne leur top avec `default()`, calcule sur
    les tops reellement retenus, de sorte qu'un decalage demande par le script
    les emmene avec lui. Le script peut fixer les unes comme les autres en les
    nommant.
    """

    def __init__(self, seg, cues, keys, extras=(), t0=1.6, step=None,
                 span=None, rt=0.6, margin=1.2):
        self.cues = cues
        self.seg_id = (seg or {}).get("id", "?")
        self.caps = {}            # plafond de run_time par partie (revelations)
        self._warned = set()
        self.order = [str(k) for k in keys] + [str(k) for k in extras]
        self.rt = float(rt)
        self.margin = float(margin)
        self.times = {}
        self.rts = {}
        self.fixed = set()

        spec = _reveal_spec(seg)
        self.together = (spec in _TOGETHER or
                         (isinstance(spec, dict) and spec.get("mode") in _TOGETHER))
        if isinstance(spec, dict):
            t0 = float(spec.get("start", t0))
            step = spec.get("step", step)
            span = spec.get("span", span)

        keys = [str(k) for k in keys]
        if step is None:
            budget = span if span is not None else max(cues.dur - t0 - self.margin, 0.6)
            step = float(budget) / max(len(keys) - 1, 1)
        self.t0, self.step = float(t0), float(step)
        for i, k in enumerate(keys):
            self.times[k] = self.t0 + (0.0 if self.together else i * self.step)

        if isinstance(spec, list):
            self._apply(spec)

    # -- ce que le script demande ---------------------------------------------

    def _apply(self, spec):
        """Applique la liste du script : entrees nommees, sinon positionnelles."""
        pos = 0
        for entry in spec:
            key, t, rt, cap = None, None, None, None
            if isinstance(entry, dict):
                key = entry.get("target")
                t = entry.get("at", entry.get("start"))
                rt = entry.get("run_time")
                if entry.get("max_rt") is not None:
                    cap = float(entry["max_rt"])
            elif isinstance(entry, (int, float)):
                t = entry
            else:
                continue
            if key is None:
                while pos < len(self.order) and self.order[pos] in self.fixed:
                    pos += 1
                if pos >= len(self.order):
                    break
                key = self.order[pos]
            elif key not in self.order:
                # accent_k est pose apres le composant (_accents).
                if not str(key).startswith("accent_"):
                    print(f"[REVEALS] partie inconnue : {key!r}", file=sys.stderr)
                continue
            pos = self.order.index(key) + 1
            if t is not None:
                self.times[key] = float(t)
                self.fixed.add(key)
            if rt is not None:
                self.rts[key] = float(rt)
            if cap is not None:
                self.caps[key] = cap
        if self.fixed and not self.together:
            self._reflow(max(self.fixed, key=self.order.index))

    def _reflow(self, key):
        """Les parties suivantes reprennent la cadence a partir de `key` : un
        top repousse ne laisse pas les autres derriere lui."""
        base = self.times[key]
        for i, k in enumerate(self.order[self.order.index(key) + 1:], start=1):
            if k not in self.fixed and k in self.times:
                self.times[k] = base + i * self.step

    # -- ce que le composant pose ---------------------------------------------

    def default(self, key, t, reflow=False):
        """Top d'une partie derivee. Sans effet si le script l'a fixee."""
        if key not in self.fixed:
            self.times[key] = float(t)
            if reflow:
                self._reflow(key)
        return self.times[key]

    def run_time(self, key, default):
        """Duree effective d'une partie : son defaut, borne par la revelation
        suivante si le script l'a calee."""
        rt = self.rts.get(key, float(default))
        if key in self.caps:
            rt = max(min(rt, self.caps[key]), MIN_RT)
        return rt

    def t(self, key, delay=0.0):
        return self.times[key] + float(delay)

    def at(self, key, *anims, rt=None, delay=0.0, margin=None, drop=False):
        """Depose une apparition au top prevu pour `key`.

        `drop` abandonne la partie qui ne tient plus dans le plan au lieu de la
        tasser contre la fin : un jalon de frise n'a pas de sens s'il arrive
        apres la voix. Renvoie alors False, pour que ce qui en depend - un
        libelle, par exemple - soit abandonne avec elle.
        """
        if key not in self.times:
            raise KeyError(f"partie sans top : {key!r}")
        m = self.margin if margin is None else float(margin)
        t = self.times[key] + float(delay)
        rt = self.rts.get(key, self.rt if rt is None else float(rt))

        if key in self.caps:
            # Top impose par une revelation du script : il part a l'heure dite,
            # jamais avance, et finit avant la revelation suivante.
            rt = min(rt, self.caps[key] - float(delay))
            if rt < MIN_RT:
                if key not in self._warned:
                    self._warned.add(key)
                    print(f"[ATTENTION] {self.seg_id} : '{key}' n'a que "
                          f"{self.caps[key] - float(delay):.2f} s avant la revelation "
                          f"suivante ; run_time porte a {MIN_RT} s. Le script enchaine "
                          f"trop vite : c'est lui qu'il faut corriger.",
                          file=sys.stderr, flush=True)
                rt = MIN_RT
            if drop and t >= self.cues.dur:
                return False
            self.cues.at(t, *anims, rt=rt)
            return True

        if drop and t > self.cues.dur - m:
            return False
        self.cues.at(self.cues.late(t, m), *anims, rt=rt)
        return True

    @property
    def last(self):
        """Top de la derniere partie posee."""
        return max(self.times.values()) if self.times else self.t0


# --- Modele commun -----------------------------------------------------------
# Hypothese affichee a l'ecran comme telle : 200 EUR/mois, 5 %/an.

def _model(years=45):
    # Toujours calculer et caler sur 45 ans, puis tronquer : les points de
    # calage du script portent sur l'annee 1 et l'annee 40.
    s = epargne_mensuelle(200.0, 0.05, 45)
    calibrate(s, "interest_year", {1: 55.0, 40: 14057.0})
    return s[:years]


def _flat(rows):
    return {k: v for row in rows for k, v in row.items()}


def _series_names(rows, marker, n):
    """Noms de parties pour des series : ceux du script quand il les donne.

    Le brief nomme deja ses series (`price_only`, `gross_return`) ; les
    reprendre evite d'inventer un second vocabulaire pour designer la meme
    chose dans `reveals`.
    """
    named = [r.get("series") for r in rows if marker in r and r.get("series")]
    if len(named) != n:
        return [f"series_{i + 1}" for i in range(n)]
    return [str(s) for s in named]


def _series_key(cues, labels, colors, y=2.52):
    """Cle de lecture bleu/ambre.

    Le script n'ecrit de legende que pour certains plans ; sans cle, deux
    series de barres ne se distinguent pas. Ce n'est pas du contenu editorial,
    c'est l'etiquetage du graphe, au meme titre que les libelles d'axe. Le
    vocabulaire est celui des legendes ecrites ailleurs dans l'episode.
    """
    rows = []
    for lab, col in zip(labels, colors):
        chip = RoundedRectangle(width=0.24, height=0.24, corner_radius=0.06,
                                fill_color=col, fill_opacity=1, stroke_width=0)
        rows.append(VGroup(chip, txt(lab, SZ_LABEL, INK_SOFT)).arrange(RIGHT, buff=0.20))
    band = VGroup(*rows).arrange(RIGHT, buff=0.80)
    band.move_to([0, y, 0])
    cues.add(band)
    return band


# =============================================================================
# BarRace  -  S01 (bascule cachee), S26 (bascule montree)
# Parties : year_1..year_n, puis crossover (ou cut + note)
# =============================================================================

def BarRace(seg, cues):
    d = _flat(seg["manim_brief"]["donnees"])
    hidden = bool(d.get("crossover_hidden"))
    cross = d.get("crossover_year")

    n = 10 if hidden else 18
    s = _model(n)
    contrib = [r["contrib_year"] for r in s]
    interest = [r["interest_year"] for r in s]

    ymax = nice_ceiling(max(max(contrib), max(interest)) * 1.18)
    fr = Frame(0.4, n + 0.6, 0, ymax)

    cues.add(fr.gridlines(np.linspace(0, ymax, 5)[1:]))
    cues.add(fr.baseline())
    cues.add(fr.xticks(range(1, n + 1, 1 if n <= 10 else 2), fmt=str))
    cues.frame_anchors(fr)
    cues.add(fr.xlabel("années de versement"))
    cues.legend_colors = [CONTRIB, INTEREST]
    _series_key(cues, ["Vos versements", "Les intérêts"], [CONTRIB, INTEREST])

    bw = fr.wx(0.34)
    groups = []
    for i in range(n):
        y = i + 1
        b1 = Rectangle(width=bw, height=max(fr.wy(contrib[i]), 0.01),
                       fill_color=CONTRIB, fill_opacity=0.92, stroke_width=0)
        b1.move_to(fr.pt(y - 0.19, 0), aligned_edge=DOWN)
        b2 = Rectangle(width=bw, height=max(fr.wy(interest[i]), 0.008),
                       fill_color=INTEREST, fill_opacity=0.95, stroke_width=0)
        b2.move_to(fr.pt(y + 0.19, 0), aligned_edge=DOWN)
        groups.append(VGroup(b1, b2))

    # Une annee, une apparition. Le balayage ne mange jamais plus de la moitie
    # du plan : la bascule (ou son absence) doit rester a l'ecran pendant
    # qu'on l'entend.
    sweep = min(0.62 * n, cues.dur * 0.48)
    years = [f"year_{i + 1}" for i in range(n)]
    rev = Reveal(seg, cues, years, extras=["crossover", "cut", "note"],
                 t0=1.6, span=sweep, rt=min(1.0, sweep / n * 1.6), margin=0.6)
    for key, g in zip(years, groups):
        rev.at(key, GrowFromEdge(g, DOWN))

    extra = VGroup()
    if hidden:
        # La bascule est volontairement coupee : le cadre s'arrete avant elle.
        edge = DashedLine(fr.pt(n + 0.55, 0), fr.pt(n + 0.55, ymax * 0.92),
                          dash_length=0.13, stroke_color=RULE, stroke_width=2.4)
        note = txt("la suite, plus tard", SZ_SOURCE, MUTED)
        note.next_to(edge, RIGHT, buff=0.16).shift(UP * 0.2)
        if note.get_right()[0] > 6.6:
            note.next_to(edge, UP, buff=0.14)
        rev.default("cut", rev.t(years[-1]) + 0.6)
        rev.default("note", rev.t("cut") + 0.6)
        rev.at("cut", Create(edge), rt=0.7, margin=2.2)
        rev.at("note", FadeIn(note), rt=0.5, margin=1.6)
        extra.add(edge, note)
    else:
        i = int(cross) - 1
        line = DashedLine(fr.pt(cross, 0), fr.pt(cross, ymax * 0.95),
                          dash_length=0.13, stroke_color=INTEREST, stroke_width=2.6)
        dot = Dot(fr.pt(cross + 0.19, interest[i]), radius=0.085, color=INTEREST)
        lab = txt(f"année {cross}", SZ_LABEL, INTEREST, weight=SEMIBOLD)
        lab.next_to(line, UP, buff=0.16)
        # Le repere tombe sur la barre qui bascule, quelle que soit la cadence
        # retenue : il lit le top de cette annee-la au lieu de le recalculer.
        rev.default("crossover", rev.t(years[min(i, n - 1)]) + 0.2)
        rev.at("crossover", Create(line), FadeIn(dot, scale=0.4), rt=0.6, margin=2.6)
        rev.at("crossover", fade_up(lab), delay=0.6, rt=0.5, margin=2.0)
        extra.add(line, dot, lab)

    return VGroup(*groups, extra)


# =============================================================================
# StackedBars  -  S04 : chaque couche annuelle plus epaisse que la precedente
# Parties : year_1..year_n
# =============================================================================

def StackedBars(seg, cues):
    n = len(seg["manim_brief"]["donnees"]) or 6
    s = _model(n)
    tops = [r["balance"] for r in s]
    ymax = nice_ceiling(tops[-1] * 1.12)
    fr = Frame(0.4, n + 0.6, 0, ymax)

    cues.add(fr.gridlines(np.linspace(0, ymax, 5)[1:]))
    cues.add(fr.baseline())
    cues.add(fr.xticks(range(1, n + 1), fmt=lambda v: f"an {v}"))
    cues.frame_anchors(fr)
    cues.legend_colors = [CONTRIB, INTEREST]
    _series_key(cues, ["Vos versements", "Les intérêts"], [CONTRIB, INTEREST])

    bw = fr.wx(0.52)
    bars, anims = [], []
    for i in range(n):
        base = 0.0 if i == 0 else tops[i - 1]
        c, it = s[i]["contrib_year"], s[i]["interest_year"]

        # Les couches deja acquises, redessinees en retrait sous la nouvelle.
        stack = VGroup()
        for j in range(i):
            b0 = 0.0 if j == 0 else tops[j - 1]
            cj, ij = s[j]["contrib_year"], s[j]["interest_year"]
            r1 = Rectangle(width=bw, height=fr.wy(cj), fill_color=CONTRIB,
                           fill_opacity=0.30, stroke_width=0)
            r1.move_to(fr.pt(i + 1, b0), aligned_edge=DOWN)
            r2 = Rectangle(width=bw, height=max(fr.wy(ij), 0.012),
                           fill_color=INTEREST, fill_opacity=0.45, stroke_width=0)
            r2.move_to(fr.pt(i + 1, b0 + cj), aligned_edge=DOWN)
            stack.add(r1, r2)

        blue = Rectangle(width=bw, height=fr.wy(c), fill_color=CONTRIB,
                         fill_opacity=0.55 + 0.05 * i, stroke_width=0)
        blue.move_to(fr.pt(i + 1, base), aligned_edge=DOWN)
        amber = Rectangle(width=bw, height=max(fr.wy(it), 0.012),
                          fill_color=INTEREST, fill_opacity=0.95, stroke_width=0)
        amber.move_to(fr.pt(i + 1, base + c), aligned_edge=DOWN)

        bars.append(VGroup(stack, blue, amber))
        anims.append(AnimationGroup(FadeIn(stack, run_time=0.25),
                                    GrowFromEdge(VGroup(blue, amber), DOWN, run_time=0.55),
                                    lag_ratio=0.35))

    span = min(cues.dur * 0.62, 1.6 * n)
    years = [f"year_{i + 1}" for i in range(n)]
    rev = Reveal(seg, cues, years, t0=2.0, span=span,
                 rt=min(1.4, span / max(n - 1, 1) * 0.8), margin=0.8)
    for key, a in zip(years, anims):
        rev.at(key, a)
    return VGroup(*bars)


# =============================================================================
# LineChart  -  S07 (indice, deux series), S25 (capital final, trois series)
# Parties : le nom de serie du brief (price_only, gross_return...), puis values
# =============================================================================

_PALETTE = {"CONTRIB": CONTRIB, "INTEREST": INTEREST, "TEAL": TEAL, "NEG": NEG, "MANQUE": MANQUE,
            "WHITE_DIM": WHITE_DIM, "INK_SOFT": INK_SOFT}
_LINE_COLORS = [INTEREST, CONTRIB, TEAL, NEG, WHITE_DIM]


def _point_series(rows):
    """Series de points depuis `donnees` ecrit en tableaux.

    Deux ecritures :
      large  [x, y1, y2, ...]      une ligne par abscisse, une colonne par serie
      longue [x, y] repete         a abscisse egale, la k-ieme ligne va a la
                                   serie k (dans l'ordre du script)
    """
    rows = [[float(v) for v in r] for r in rows]
    if all(len(r) >= 3 for r in rows):
        n = len(rows[0]) - 1
        return [[(r[0], r[k + 1]) for r in rows] for k in range(n)]
    series, seen = [], {}
    for x, y in rows:
        k = seen.get(x, 0)
        seen[x] = k + 1
        while len(series) <= k:
            series.append([])
        series[k].append((x, y))
    return series


INTERPOLATIONS = ("exponentielle", "lineaire", "escalier")


def _interp(pts, xs, mode, growth):
    """Trace entre deux points sources, selon ce que le brief affirme.

    Le moteur ne choisit pas la forme : entre deux valeurs sourcees, la courbe
    est une hypothese, et c'est au script de la declarer.
      exponentielle  taux constant entre deux points. Pour un gain en %
                     (`growth`), c'est le capital 1 + y/100 qui croit a taux
                     constant ; sinon y lui-meme, qui doit rester > 0.
      lineaire       segments droits.
      escalier       la valeur tient jusqu'au point suivant.
    """
    kx = np.array([p[0] for p in pts])
    ky = np.array([p[1] for p in pts])
    if len(pts) == 1:
        return np.full_like(xs, ky[0])
    if mode == "lineaire":
        return np.interp(xs, kx, ky)
    if mode == "escalier":
        idx = np.clip(np.searchsorted(kx, xs, side="right") - 1, 0, len(kx) - 1)
        return ky[idx]
    if growth:
        return (np.exp(np.interp(xs, kx, np.log1p(ky / 100.0))) - 1) * 100.0
    if (ky <= 0).any():
        raise SystemExit("interpolation exponentielle impossible : valeur <= 0 "
                         "(ecrire 'lineaire', ou une unite de gain en %)")
    return np.exp(np.interp(xs, kx, np.log(ky)))


def _warn_unnamed(sid, keys, rev):
    """Barres et bandes : une categorie que la voix ne mentionne pas ne figure
    pas dans `donnees` (CATALOGUE, R9). Une categorie sans revelation, dans un
    plan cale par le script, est donc une erreur du script : signalee, puis
    placee entre ses voisines (voir _named_times)."""
    if not rev.fixed:
        return
    for k in keys:
        if k not in rev.fixed:
            print(f"[ATTENTION] {sid} : {k} sans revelation - une categorie que la voix ne "
                  f"mentionne pas ne doit pas figurer dans donnees (CATALOGUE, R9)",
                  file=sys.stderr, flush=True)


def _named_times(keys, rev):
    """Rendez-vous de parties successives (barres, bandes).

    Une partie nommee par le script garde son top. Une partie non nommee se
    place entre ses voisines nommees, a intervalles reguliers ; avant la
    premiere ou apres la derniere, elle s'en ecarte de GAP + MIN_LEAD par
    rang, le plus court ecart jouable entre deux rendez-vous. Sans aucune
    partie nommee, la cadence par defaut du composant s'applique.
    """
    fixed = [(i, rev.t(k)) for i, k in enumerate(keys) if k in rev.fixed]
    if not fixed:
        return {k: rev.t(k) for k in keys}
    step = GAP + MIN_LEAD
    out = {}
    for i, k in enumerate(keys):
        if k in rev.fixed:
            out[k] = rev.t(k)
            continue
        prev = [f for f in fixed if f[0] < i]
        nxt = [f for f in fixed if f[0] > i]
        if prev and nxt:
            (j0, t0), (j1, t1) = prev[-1], nxt[0]
            out[k] = t0 + (t1 - t0) * (i - j0) / (j1 - j0)
        elif prev:
            j0, t0 = prev[-1]
            out[k] = t0 + step * (i - j0)
        else:
            j1, t1 = nxt[0]
            out[k] = max(0.0, t1 - step * (j1 - i))
    return out


def _frame_end(tracks):
    """Fin de la construction du cadre, depuis les pistes de donnees.

    Regle v2, « le cadre cede » (validee le 25/09/2026) : le cadre est du
    decor, il cede d'abord. Le premier trace recoit sa duree de reference -
    CONTINUOUS_MAX fois la part de sa longueur a parcourir avant son premier
    rendez-vous - et le cadre prend le reste, entre FRAME_MIN et FRAME_MAX.
    Si l'attente est si courte que meme FRAME_MIN priverait le trace de
    MIN_LEAD, le cadre descend sous FRAME_MIN (jusqu'a etre pose d'un bloc).

    Regle v1, « le cadre d'abord » (validee le 23/09/2026, archivee) : le
    cadre prend jusqu'a FRAME_MAX, le trace le reste. Pour y revenir :
    FRAME_RULE = "v1", et les references v1 de video/reference/.
    """
    firsts = [(rdv[0][1], rdv[0][0]) for rdv in tracks.values() if rdv]
    if not firsts:
        return 0.0
    t1, f1 = min(firsts)
    wait = t1 - GAP
    if FRAME_RULE == "v1":
        return min(FRAME_MAX, max(0.0, wait - MIN_LEAD))
    end = min(FRAME_MAX, max(FRAME_MIN, wait - CONTINUOUS_MAX * f1))
    return min(end, max(0.0, wait - MIN_LEAD))


def _build_frame(cues, axes, grid_pairs, xlabels, dur):
    """Le cadre s'installe : axes, puis lignes de grille avec leur valeur, puis
    graduations horizontales, une a une sur `dur` secondes. Sous 0,3 s, il est
    pose d'un bloc des la premiere image."""
    if dur < MIN_RT:
        cues.add(axes, *grid_pairs, *xlabels)
        return
    items = [Create(axes)]
    items += [AnimationGroup(Create(g[0]), FadeIn(g[1])) for g in grid_pairs]
    items += [FadeIn(m) for m in xlabels]
    step = dur / len(items)
    for k, a in enumerate(items):
        t = k * step
        cues.at(t, a, rt=min(step * 1.6, dur - t))


def _plan_runs(sid, tracks, start_after, later, full_max, dur):
    """Planifie des traces qui avancent par morceaux vers leurs rendez-vous.

    `tracks` : {nom: [(fraction, instant), ...]} - la fraction du trace qui
    doit etre atteinte a cet instant. `later` : [(instant, est_un_trace)] des
    autres parties calees, qui bornent la fin du dernier morceau.
    `full_max` : duree d'un trace complet a vitesse de reference (6 s pour une
    courbe) ; un morceau de fraction df dispose au plus de full_max * df.

    Renvoie ({nom: [keyframes, ...]}, debut du premier mouvement). Chaque
    keyframes est une liste [(instant, fraction)] : un morceau continu. Les
    morceaux ne se chevauchent jamais et se suivent a GAP d'ecart ; deux
    rendez-vous consecutifs de la meme piste sont relies sans coupure. Une
    piste qui n'a plus de rendez-vous finit son trace aussitot, a vitesse
    constante ; une piste qui en a encore s'arrete et attend.
    """
    events = sorted((t, order, name, f) for order, (name, rdv) in enumerate(tracks.items())
                    for f, t in rdv)
    remaining = {name: len(rdv) for name, rdv in tracks.items()}
    cur = {name: 0.0 for name in tracks}
    runs = {name: [] for name in tracks}
    busy, first_motion, open_ = start_after, None, None

    def close(next_t, next_is_track):
        nonlocal busy
        name, kf = open_
        if remaining[name] == 0 and kf[-1][1] < 1.0:
            tl, fl = kf[-1]
            if len(kf) >= 2:
                tp, fp = kf[-2]
                end = tl + (1.0 - fl) * (tl - tp) / max(fl - fp, 1e-6)
            else:
                # Piste ouverte sur son tout premier point : pas de vitesse
                # acquise, elle prend la vitesse de reference.
                end = tl + (1.0 - fl) * full_max
            bounds = [dur]
            if next_t is not None:
                bounds.append(next_t - GAP - (MIN_LEAD if next_is_track else 0.0))
            bounds += [t - GAP - (MIN_LEAD if tr else 0.0) for t, tr in later if t > tl + 1e-6]
            end = min(end, max(tl + MIN_RT, min(bounds)))
            kf.append((end, 1.0))
            cur[name] = 1.0
        runs[name].append(kf)
        busy = kf[-1][0]

    for t, _, name, f in events:
        if f <= 1e-9 and cur[name] <= 1e-9 and not runs[name] and not (open_ and open_[0] == name):
            # Rendez-vous au tout debut du trace (premier point sur le bord de
            # l'axe) : rien a anticiper, le trace part sur le mot.
            remaining[name] -= 1
            if open_:
                close(t, True)
            open_ = (name, [(t, 0.0)])
            first_motion = t if first_motion is None else min(first_motion, t)
            busy = t
            continue
        if f <= cur[name] + 1e-9:
            print(f"[ATTENTION] {sid} : rendez-vous de {name} a {t:.2f} s en arriere "
                  f"du trace, ignore", file=sys.stderr)
            remaining[name] -= 1
            continue
        remaining[name] -= 1
        if open_ and open_[0] == name:
            if t <= open_[1][-1][0] + 1e-6:
                print(f"[ATTENTION] {sid} : rendez-vous de {name} non croissants, "
                      f"point a {t:.2f} s ignore", file=sys.stderr)
                continue
            open_[1].append((t, f))
        else:
            if open_:
                close(t, True)
            start = max(busy + GAP, t - full_max * (f - cur[name]))
            if t - start < MIN_LEAD:
                print(f"[ATTENTION] {sid} : {name} n'a que {t - start:.2f} s pour atteindre "
                      f"son rendez-vous de {t:.2f} s ; le script enchaine trop vite",
                      file=sys.stderr)
                start = max(0.0, t - MIN_LEAD)
            open_ = (name, [(start, cur[name]), (t, f)])
            first_motion = start if first_motion is None else min(first_motion, start)
        cur[name] = f
        busy = t
    if open_:
        close(None, False)
    for name, rdv in tracks.items():
        if not rdv:
            print(f"[ATTENTION] {sid} : {name} n'a aucun rendez-vous, jamais trace",
                  file=sys.stderr)
    return runs, first_motion


class TracePiece(Animation):
    """Un morceau de trace : de la fraction atteinte jusqu'a la suivante, selon
    ses keyframes [(instant, fraction)]. Le meme objet recoit plusieurs
    morceaux ; entre deux, il reste a l'arret, trace jusqu'ou il en est."""

    def __init__(self, mob, full, keyframes, **kw):
        self.full = full
        self.frac = _keyframe_rate(keyframes)
        super().__init__(mob, rate_func=linear, introducer=True, **kw)

    def interpolate_mobject(self, alpha):
        self.mobject.pointwise_become_partial(self.full, 0, self.frac(alpha))


class AreaSweep(Animation):
    """Une aire se revele de gauche a droite, jusqu'a la fraction de sa
    longueur que donnent ses keyframes - la meme que son trace."""

    def __init__(self, area, top, base, keyframes, **kw):
        self.top = top
        self.base = base
        self.frac = _keyframe_rate(keyframes)
        super().__init__(area, rate_func=linear, introducer=True, **kw)

    def interpolate_mobject(self, alpha):
        f = self.frac(alpha)
        n = len(self.top)
        pos = min(max(f, 0.0), 1.0) * (n - 1)
        k = int(np.floor(pos))
        pts = [p for p in self.top[:k + 1]]
        if k < n - 1 and pos > k:
            pts.append(self.top[k] + (self.top[k + 1] - self.top[k]) * (pos - k))
        if len(pts) < 2:
            pts = [self.top[0], self.top[0] + np.array([1e-4, 0.0, 0.0])]
        bottom = [np.array([q[0], self.base, 0.0]) for q in reversed(pts)]
        self.mobject.set_points_as_corners(pts + bottom + [pts[0]])


def _keyframe_rate(keyframes):
    """Rate function lineaire par morceaux : a l'instant keyframes[k][0], le
    trace a parcouru la fraction keyframes[k][1] de sa longueur."""
    t0, t1 = keyframes[0][0], keyframes[-1][0]
    ts = np.array([(t - t0) / (t1 - t0) for t, _ in keyframes])
    fs = np.array([f for _, f in keyframes])
    return lambda u: float(np.interp(u, ts, fs))


def _arrival(keyframes, f):
    """Instant ou le trace atteint la fraction f."""
    ts = np.array([t for t, _ in keyframes])
    fs = np.array([x for _, x in keyframes])
    return float(np.interp(f, fs, ts))


def _nice_step(raw):
    """Pas de graduation rond (1, 2, 2.5, 5 x 10^n) juste au-dessus de `raw`."""
    mag = 10 ** np.floor(np.log10(raw)) if raw > 0 else 1.0
    return next(m * mag for m in (1, 2, 2.5, 5, 10) if m * mag >= raw - 1e-9)


# Graduations exactes (regle du 17/11/2026) : une graduation ecrit toujours
# sa valeur exacte, a la precision ecrite. Un pas de 2,5 qui s'ecrirait a
# l'unite (« 2 % », « 8 % » pour 2,5 et 7,5 : EP004 S07 plan a) cede la place
# a 5 ; un pas sous l'unite ecrit ses decimales. make check refuse une
# graduation dont le texte n'est pas la valeur de sa position.
DECIMALES_MAX = 4


def _pas_exact(raw, decimales=0):
    """Comme _nice_step, mais un pas de 2,5 x 10^n n'est retenu que s'il
    s'ecrit exactement a `decimales` decimales (25, 250 : oui ; 2,5 a l'unite :
    non, 5 a sa place)."""
    mag = 10 ** np.floor(np.log10(raw)) if raw > 0 else 1.0
    for m in (1, 2, 2.5, 5, 10):
        pas = m * mag
        if m == 2.5 and abs(round(pas, decimales) - pas) > 1e-9 * max(1.0, pas):
            continue
        if pas >= raw - 1e-9:
            return float(pas)
    return float(10 * mag)


def exactes(vals, decimales):
    """Toutes les valeurs s'ecrivent-elles exactement a `decimales` decimales ?"""
    return all(abs(round(float(v), decimales) - float(v)) <= 1e-9 * max(1.0, abs(float(v)))
               for v in vals)


def decimales_exactes(vals, minimum=0):
    """Le plus petit nombre de decimales (au moins `minimum`) qui ecrit
    chaque valeur exactement."""
    for d in range(minimum, DECIMALES_MAX + 1):
        if exactes(vals, d):
            return d
    return DECIMALES_MAX


def contraste(c1, c2):
    """Rapport de contraste WCAG entre deux couleurs (1 a 21)."""
    def lum(c):
        r, g, b = [float(x) for x in ManimColor(c).to_rgb()]
        f = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in (r, g, b)]
        return 0.2126 * f[0] + 0.7152 * f[1] + 0.0722 * f[2]
    a, b = sorted((lum(c1), lum(c2)), reverse=True)
    return (a + 0.05) / (b + 0.05)


# Trait de rappel (regle du 17/11/2026) : clair et visible sur le fond. Il
# prenait la couleur de trait du texte (`get_color`), presque noire : le
# rappel de « 8,3 % » (EP004 S04) ne se voyait pas.
RAPPEL_CONTRASTE = 4.5     # contraste minimal du trait sur le fond
RAPPEL_EPAISSEUR = 2.2
RAPPEL_OPACITE = 1.0


def couleur_rappel(serie):
    """La couleur de la serie, eclaircie vers INK jusqu'a RAPPEL_CONTRASTE
    sur le fond."""
    c = ManimColor(serie)
    for k in range(11):
        m = interpolate_color(c, ManimColor(INK), k / 10)
        if contraste(m, BG) >= RAPPEL_CONTRASTE:
            return m
    return ManimColor(INK)


def _boxes_overlap(a, b, pad=0.05):
    return not (a.get_right()[0] + pad < b.get_left()[0] or b.get_right()[0] + pad < a.get_left()[0]
                or a.get_top()[1] + pad < b.get_bottom()[1] or b.get_top()[1] + pad < a.get_bottom()[1])


# Centre le plus a gauche du titre d'axe vertical : bord de l'image (-FW/2),
# plus la demi-epaisseur du texte pivote et une marge. Le plan valide S09 de
# l'EP001b pose le sien a -6,68 : il reste en place.
AXE_Y_MIN = -14.222 / 2 + 0.35


def _densify(pts, k=5):
    """k points par segment d'une polyligne : une courbe raide ne passe pas
    entre deux echantillons sans etre vue."""
    out = [pts[0]]
    for a, b in zip(pts, pts[1:]):
        out += [a + (b - a) * (j / k) for j in range(1, k + 1)]
    return np.array(out)


def _place_label(lab, dot, placed, xmin, xmax, zone=None, traces=None, own=None,
                 sources=None, floor=None, ticks=(), base=False):
    """Pose l'etiquette d'un point source.

    Par defaut en haut a gauche du point - la place validee a l'ecran sur S09.
    Si elle y franchirait l'axe vertical (premier point en debut d'axe), sortirait
    du cadre, ou couvrirait une etiquette deja posee (deux series proches a la
    meme abscisse), elle prend la premiere place libre : en haut a droite, en
    bas a gauche, en bas a droite. Sans place libre, elle garde le defaut.

    Avec `traces` (les courbes de toutes les series, `own` etant la sienne) et
    `sources` (tous les points sources), l'etiquette evite aussi les courbes et
    les points : chaque place candidate - les quatre coins, puis a cote du
    point, puis les coins plus eloignes du point - est notee sur ce qu'elle
    recouvre (une autre courbe compte double de la sienne) et sur son
    eloignement. Elle ne sort ni du cadre ni de `zone` (xmin, xmax, ymin,
    ymax), ne couvre ni etiquette ni point, ne chevauche pas l'axe horizontal
    (`floor`) ; sous l'axe, elle paie une legere penalite : c'est le dernier
    recours. La moins mauvaise l'emporte ; a egalite, l'ordre ci-dessus, qui
    commence par la place validee.

    Regles du 17/11/2026 (voir _place_label_scored) : aucune courbe ne
    traverse l'etiquette ; et des que sa place serait sous l'axe, parmi les
    graduations, elle se pose au-dessus et a droite de son point (`base`
    l'impose d'emblee).
    """
    if traces is not None:
        return _place_label_scored(lab, dot, placed, zone, traces, own, sources or [], floor,
                                   ticks, base)
    for vdir, hdir in ((UP, LEFT), (UP, RIGHT), (DOWN, LEFT), (DOWN, RIGHT)):
        lab.next_to(dot, vdir, buff=0.14).shift(hdir * (lab.width / 2 + 0.06))
        if lab.get_left()[0] < xmin or lab.get_right()[0] > xmax:
            continue
        if any(_boxes_overlap(lab, o) for o in placed):
            continue
        return lab
    lab.next_to(dot, UP, buff=0.14).shift(LEFT * (lab.width / 2 + 0.06))
    return lab


# Regle d'ancrage des etiquettes de valeur (12/11/2026). Une etiquette reste
# collee a son point : elle n'a de places que tout autour de lui, et le point
# le plus proche d'elle est toujours le sien - ni un autre point, ni la
# courbe d'une autre serie. Sans place libre contre le point, elle s'en ecarte
# un peu, reliee a lui par un trait de rappel, jamais au-dela d'ANCRE_MAX.
# « v1 » (archivee) : jusqu'a trois crans d'eloignement sans trait, et aucune
# garantie de proximite - sur l'EP004 S04, « 91,7 % » se lisait sur l'autre
# courbe.
LABEL_RULE = "v2-ancre"
ECART_MIN = 0.35      # hauteur sous laquelle une accolade d'ecart se lit mal
COUPURE_HAUT = 0.22  # marque de coupure : au-dessus de la borne basse de l'axe
ANCRE_MAX = 0.60      # distance maximale du bord de l'etiquette a son point
ETIQUETTES_MAX = 6    # LineChart sans aucun point nomme : etiquettes au plus (make check)
ANCRE_TOL = 0.05      # deux points presque confondus : a 0,05 pres, la couleur les departage
ANCRE_RAPPEL = (0.26, 0.40)   # ecarts essayes quand rien n'est libre contre le point
FIN_SERREE = 0.60          # deux derniers points nommes plus proches que cela a l'ecran...
FIN_SERREE_DROITE = 0.80   # ... : place laissee a droite de la derniere abscisse


def dist_boite(boite, p):
    """Distance d'un point a une boite (x0, x1, y0, y1) ; 0 s'il est dedans."""
    dx = max(boite[0] - p[0], 0.0, p[0] - boite[1])
    dy = max(boite[2] - p[1], 0.0, p[1] - boite[3])
    return float(np.hypot(dx, dy))


def dist_boites(a, b):
    """Distance entre deux boites (x0, x1, y0, y1) ; 0 si elles se touchent."""
    dx = max(a[0] - b[1], 0.0, b[0] - a[1])
    dy = max(a[2] - b[3], 0.0, b[2] - a[3])
    return float(np.hypot(dx, dy))


# Ecart minimal entre deux etiquettes de valeur : la marge meme que make check
# exige (`_proche`, build.py), mesuree sur les boites reelles des textes, dans
# leur police. 0,10 jusqu'au 05/12/2026 : avec Inter, plus large que Segoe UI,
# « 1 $ » se posait a moins de 0,15 de « 3,34 $ » (essai_linechart_log), que le
# controle refusait. Un plan deja accepte ne change pas : ses etiquettes
# tenaient deja la marge, sa place reste permise et la moins couteuse.
LABEL_PAD = MARGE_ENCART
TICK_PAD = 0.15   # ... entre une etiquette et une graduation de l'axe x


RAPPEL_MIN = 0.20     # sous cet ecart, un trait de rappel ne se voit pas
COURBE_JEU = 0.04     # vide minimal entre une etiquette et une courbe (demi-trait compris)


def croise(boite, pts, jeu=0.0):
    """Une ligne brisee `pts` traverse-t-elle la boite (x0, x1, y0, y1),
    elargie de `jeu` ? Juge segment par segment : un escalier, une courbe
    raide ne passent pas entre deux echantillons."""
    x0, x1, y0, y1 = boite[0] - jeu, boite[1] + jeu, boite[2] - jeu, boite[3] + jeu
    P = np.asarray(pts, float)[:, :2]
    if len(P) < 2:
        return bool(len(P) and x0 <= P[0, 0] <= x1 and y0 <= P[0, 1] <= y1)
    A, D = P[:-1], P[1:] - P[:-1]
    t0, t1 = np.zeros(len(A)), np.ones(len(A))
    ok = np.ones(len(A), bool)
    for k, (lo, hi) in enumerate(((x0, x1), (y0, y1))):
        d, a = D[:, k], A[:, k]
        plat = np.abs(d) < 1e-12
        ok &= ~plat | ((a >= lo) & (a <= hi))
        with np.errstate(divide="ignore", invalid="ignore"):
            u, v = (lo - a) / d, (hi - a) / d
        u, v = np.where(plat, 0.0, np.minimum(u, v)), np.where(plat, 1.0, np.maximum(u, v))
        t0, t1 = np.maximum(t0, u), np.minimum(t1, v)
    return bool(np.any(ok & (t0 <= t1)))


def _place_label_scored(lab, dot, placed, zone, traces, own, sources, floor=None, ticks=(),
                        base=False):
    """Voir _place_label. Regles du 17/11/2026 :
    - une etiquette n'est jamais traversee par une courbe du graphique, la
      sienne comprise : les places que croise une courbe sont ecartees, et le
      trait de rappel sert des que rien n'est libre contre le point ;
    - elle ne descend pas sous l'axe, parmi les graduations : des que sa
      place y serait, elle se pose au-dessus et a droite de son point, sinon
      a une autre place au-dessus de l'axe.
    Si aucune place ne tient ces regles, la moins mauvaise d'avant, et make
    check la refuse."""
    def trouver(placed, libres=(True, False)):
        best, dessous = None, False
        for libre in libres:
            best = _chercher_place(lab, dot, placed, zone, traces, own, sources, floor, ticks,
                                   base, libre)
            if best is not None and floor is not None and best[5] < floor:
                # Sa place serait sous l'axe : au-dessus a droite, ou ailleurs
                # au-dessus de l'axe.
                dessous = True
                best = _chercher_place(lab, dot, placed, zone, traces, own, sources, floor, ticks,
                                       True, libre)
            if best is not None:
                break
        if best is None and LABEL_RULE != "v1":
            # Dernier repli (17/11/2026, EP001c S27 « 55 EUR ») : aucune place ne
            # tient toutes les regles - un point au ras de l'axe, sous la courbe
            # d'une autre serie. L'etiquette s'ecarte au bout d'un trait de rappel,
            # comme « 8,3 % » (EP004 S04), la ou aucune courbe ne la traverse et
            # au-dessus de l'axe, a ANCRE_MAX au plus ; elle peut alors etre plus
            # pres d'une autre courbe que de son point : le trait dit a qui elle
            # est, et make check le signale.
            # D'abord du cote oppose a la courbe voisine (17/11/2026, EP004 S10
            # plan b : « 423 », 0,14 sous « 441 », se posait en haut a gauche,
            # contre la serie 1) : l'etiquette reste plus pres de son point que de
            # toute autre courbe. Faute de place de ce cote, le repli d'avant.
            cote = _cote_oppose(dot, traces, own)
            if cote:
                best = _chercher_place(lab, dot, placed, zone, traces, own, sources, floor, ticks,
                                       True, True, repli=True, cote=cote)
            if best is None:
                best = _chercher_place(lab, dot, placed, zone, traces, own, sources, floor, ticks,
                                       True, True, repli=True)
        return best, dessous

    c = dot.get_center()
    if LABEL_RULE == "v1":
        best, dessous = trouver(placed)
    else:
        # 05/12/2026 : d'abord une place qu'aucune courbe ne traverse, dernier
        # repli compris ; sinon seulement, la place traversee d'avant (que
        # make check refuse). Avant, une place traversee passait avant le
        # dernier repli : avec Inter et LABEL_PAD = 0,15, « 3,34 $ »
        # (essai_linechart_log) prenait une place sur la courbe alors que le
        # repli en avait une libre, a droite de son point. Un plan que make
        # check accepte a toujours une place sans courbe : il ne change pas.
        best, dessous = trouver(placed, (True,))
        if best is None:
            best, dessous = trouver(placed)
    if best is None:
        # Rien ne tient : au-dessus a droite si elle allait sous l'axe (jamais
        # parmi les graduations), sinon la place d'origine, en haut a gauche.
        lab.next_to(dot, UP, buff=0.14).shift(
            (RIGHT if (base or dessous) else LEFT) * (lab.width / 2 + 0.06))
        return lab
    _, kind, vdir, hdir, lift, _ = best
    _pose(lab, dot, kind, vdir, hdir, lift)
    if kind in ("rappel", "leve", "ecart"):
        # Trait fin, de la couleur de la serie, du point au bord de l'etiquette.
        boite = (lab.get_left()[0], lab.get_right()[0], lab.get_bottom()[1], lab.get_top()[1])
        if kind == "ecart" and dist_boite(boite, c) < RAPPEL_MIN:
            return lab                  # collee au point : pas de trait a tracer
        lab.rappel = _trait_rappel(lab, c)
    return lab


def _trait_rappel(lab, c):
    """Trait fin, de la couleur de la serie, du point `c` au bord de l'etiquette."""
    boite = (lab.get_left()[0], lab.get_right()[0], lab.get_bottom()[1], lab.get_top()[1])
    q = np.array([np.clip(c[0], boite[0], boite[1]), np.clip(c[1], boite[2], boite[3]), 0.0])
    u = (q - c) / max(np.linalg.norm(q - c), 1e-6)
    return Line(c + u * 0.11, q - u * 0.04, stroke_color=couleur_rappel(lab.get_fill_color()),
                stroke_width=RAPPEL_EPAISSEUR, stroke_opacity=RAPPEL_OPACITE)


def _cote_oppose(dot, traces, own):
    """+1 (au-dessus) ou -1 (au-dessous) : le cote de son point oppose a la
    courbe d'une autre serie la plus proche a cette abscisse ; 0 sans autre
    courbe a cette abscisse."""
    c = dot.get_center()
    best = None
    for k, tr in enumerate(traces):
        if k == own:
            continue
        P = np.asarray(tr, float)
        if len(P) < 2 or not (P[:, 0].min() - 1e-6 <= c[0] <= P[:, 0].max() + 1e-6):
            continue
        o = np.argsort(P[:, 0])
        y = float(np.interp(c[0], P[o, 0], P[o, 1]))
        if best is None or abs(y - c[1]) < abs(best - c[1]):
            best = y
    if best is None or abs(best - c[1]) < 1e-9:
        return 0
    return -1 if best > c[1] else 1


def _chercher_place(lab, dot, placed, zone, traces, own, sources, floor, ticks, base, libre,
                    repli=False, cote=0):
    """La meilleure place (cout, genre, vdir, hdir, ecart, haut de la boite),
    ou None. `libre` : aucune courbe ne traverse l'etiquette ; `base` : jamais
    sous l'axe, et au-dessus a droite des que cette place tient ; `repli` :
    dernier recours, toute place a ANCRE_MAX au plus, au bout d'un trait de
    rappel, sans exiger que le point le plus proche soit le sien ; `cote`
    (+1 / -1) : en repli, l'etiquette entiere au-dessus (au-dessous) de son
    point, et plus pres de lui que de toute autre courbe."""
    xmin, xmax, ymin, ymax = zone
    corners = ((UP, LEFT), (UP, RIGHT), (DOWN, LEFT), (DOWN, RIGHT))
    half = lab.width / 2 + 0.06
    cands = [("coin", v, h, 0.0) for v, h in corners]
    cands += [("cote", None, h, 0.0) for h in (RIGHT, LEFT)]
    # Glissements : au-dessus ou au-dessous du point, decale de -half a +half.
    cands += [("glisse", v, dx, 0.0) for v in (UP, DOWN)
              for dx in np.linspace(-half, half, 9)[1:-1]]
    v1 = LABEL_RULE == "v1"
    if v1:
        cands += [("coin", v, h, lift) for lift in (0.22, 0.44, 0.66) for v, h in corners]
    else:
        # Trait de rappel : huit directions, a peine plus loin. Leur cout les
        # place apres toute position collee au point.
        huit = (UP, DOWN, RIGHT, LEFT, UP + RIGHT, UP + LEFT, DOWN + RIGHT, DOWN + LEFT)
        cands += [("rappel", None, u, d) for d in ANCRE_RAPPEL for u in huit]
        if libre:
            # Aucune courbe ne doit traverser l'etiquette : elle peut aussi se
            # lever (ou descendre) au bout d'un trait de rappel, decalee comme
            # un glissement ou un coin.
            cands += [("leve", v, dx, d) for d in ANCRE_RAPPEL for v in (UP, DOWN)
                      for dx in np.linspace(-half, half, 9)]
        if repli:
            # Toute place autour du point, a ANCRE_MAX au plus : le centre de
            # l'etiquette parcourt une grille fine, la plus proche l'emporte.
            pas = 0.02
            nx = int((half + ANCRE_MAX) / pas) + 1
            ny = int((lab.height / 2 + ANCRE_MAX) / pas) + 1
            cands = [("ecart", None, (i * pas, j * pas), 0.0)
                     for j in range(-ny, ny + 1) for i in range(-nx, nx + 1)]
    dense = [_densify(t) for t in traces]
    c = dot.get_center()
    autres = [p for p in sources if np.hypot(p[0] - c[0], p[1] - c[1]) > 1e-6]
    best = None
    for order, (kind, vdir, hdir, lift) in enumerate(cands):
        _pose(lab, dot, kind, vdir, hdir, lift)
        l, r = lab.get_left()[0], lab.get_right()[0]
        b, t = lab.get_bottom()[1], lab.get_top()[1]
        if l < xmin or r > xmax or b < ymin or t > ymax:
            continue
        boite = (l, r, b, t)
        if not v1:
            # Le point le plus proche de l'etiquette est le sien.
            d_own = dist_boite(boite, c)
            if d_own > ANCRE_MAX:
                continue
            if not repli and any(dist_boite(boite, p) < d_own - ANCRE_TOL for p in autres):
                continue
            if not repli and any(min(dist_boite(boite, p) for p in pts) < d_own - ANCRE_TOL
                                 for k, pts in enumerate(dense) if k != own):
                continue
            if libre and any(croise(boite, pts, COURBE_JEU) for pts in dense):
                continue
            if cote:
                if (b if cote > 0 else -t) < (c[1] if cote > 0 else -c[1]) - 1e-9:
                    continue
                if any(min(dist_boite(boite, p) for p in pts) <= d_own
                       for k, pts in enumerate(dense) if k != own):
                    continue
        if any(_boxes_overlap(lab, o, pad=LABEL_PAD) for o in placed):
            continue
        if any(_boxes_overlap(lab, o, pad=TICK_PAD) for o in ticks):
            continue
        if floor is not None and b - 0.03 < floor < t + 0.03:
            continue
        if base and floor is not None and t < floor:
            continue
        pad = 0.06
        if any(l - pad <= p[0] <= r + pad and b - pad <= p[1] <= t + pad for p in sources):
            continue
        cost = 0.0
        for k, pts in enumerate(dense):
            inside = ((pts[:, 0] >= l - pad) & (pts[:, 0] <= r + pad) &
                      (pts[:, 1] >= b - pad) & (pts[:, 1] <= t + pad)).sum()
            cost += inside * (0.5 if k == own else 1.0)
        cost += lift * 6 + {"coin": 0.0, "glisse": 0.5, "cote": 1.0, "rappel": 20.0,
                            "leve": 21.0, "ecart": 22.0}[kind]
        if kind == "ecart":
            # Au plus pres du point ; de preference assez loin pour que le
            # trait de rappel se voie (RAPPEL_MIN).
            cost += d_own * 6 + (5.0 if d_own < RAPPEL_MIN else 0.0)
        if kind == "leve":
            cost += abs(float(hdir)) * 0.5 + (0.0 if float(hdir) >= 0 else 0.2)
        if floor is not None and t < floor:
            cost += 2.0
        if base and kind == "coin" and vdir is UP and hdir is RIGHT and lift == 0.0:
            # Sa place : au-dessus et a droite, des qu'elle est libre.
            return (cost, kind, vdir, hdir, lift, t)
        if best is None or cost < best[0] - 1e-9:
            best = (cost, kind, vdir, hdir, lift, t)
    return best


def poser_hors_courbes(tag, places, traces, placed=()):
    """Pose `tag` a la premiere des `places` (fonctions qui le posent) ou
    aucune courbe ne le traverse et ou il ne couvre aucune etiquette ; a
    defaut, a la premiere : make check le refusera."""
    dense = [_densify(t) for t in traces]
    for pose in places:
        pose(tag)
        boite = (tag.get_left()[0], tag.get_right()[0], tag.get_bottom()[1], tag.get_top()[1])
        if any(croise(boite, pts, COURBE_JEU) for pts in dense):
            continue
        if any(_boxes_overlap(tag, o, pad=LABEL_PAD) for o in placed):
            continue
        return tag
    places[0](tag)
    return tag


def _pose(lab, dot, kind, vdir, hdir, lift):
    """coin : au-dessus ou au-dessous, decale d'une demi-largeur ; glisse :
    decale de `hdir` unites ; cote : a droite ou a gauche du point ; rappel :
    dans la direction `hdir`, a `lift` du point."""
    if kind == "rappel":
        lab.next_to(dot, hdir, buff=lift)
    elif kind == "leve":
        lab.next_to(dot, vdir, buff=lift).shift(RIGHT * float(hdir))
    elif kind == "ecart":
        lab.move_to(dot.get_center() + np.array([hdir[0], hdir[1], 0.0]))
    elif kind == "coin":
        lab.next_to(dot, vdir, buff=0.14 + lift).shift(hdir * (lab.width / 2 + 0.06))
    elif kind == "glisse":
        lab.next_to(dot, vdir, buff=0.14).shift(RIGHT * float(hdir))
    else:
        lab.next_to(dot, hdir, buff=0.18)


def _ease_inverse(f):
    """Instant (0..1) ou ease_in_out_sine atteint la fraction f du trace."""
    return float(np.arccos(1 - 2 * np.clip(f, 0, 1)) / np.pi)


def _y_format(mb):
    """Format des nombres de l'axe vertical, depuis `axes.unite_y`.
    Renvoie (format, gain) : `gain` vaut True pour un gain en %."""
    u = str((mb.get("axes") or {}).get("unite_y", "")).lower()
    if "percent" in u or "pct" in u or "%" in u:
        return "pct", ("growth" in u or "gain" in u)
    if "eur" in u:
        return "euro", False
    if "usd" in u or "dollar" in u or "$" in u:
        return "dollar", False
    return "nombre", False


ECHELLES_Y = ("lineaire", "log")
LOG_GRADUATIONS_MAX = 8      # au-dela, une puissance de 10 sur deux


def _line_points(seg, cues, prefix="series", fill=False, family="LineChart"):
    """LineChart a N series, depuis des points sources.

    Aucun mot a l'ecran - titres d'axes et legendes arrivent par la couche
    overlay - mais les chiffres, oui : graduations des deux axes, valeur de
    chaque point source, valeur d'une annotation. Leur typographie suit la
    langue du rendu (nombres.py). Une valeur identique a celle du point
    precedent de la meme serie ne se reecrit pas, sauf si le script la nomme.

    Parametres du brief :
      interpolation  "exponentielle" | "lineaire" | "escalier"   OBLIGATOIRE
      couleurs       ["INTEREST", "WHITE_DIM", ...]  une par serie
      origine        [x, y]   point commun ajoute en tete de chaque serie
      croisement     true     repere au premier croisement des series 1 et 2
      ecart          {"x": 30, "valeur": 9.5, "format": "facteur"}
                     accolade entre les series ; `valeur` est facultative et
                     vient du script, jamais d'un calcul
      facteur        {"serie": 1, "x": 30, "valeur": 4.3}
                     multiplicateur ecrit a cote d'un point de la serie
      etiquettes     false    (LineChart) courbes seules : aucun point, aucune
                     valeur ecrite (regle du 17/11/2026)
    Parties : series_1..series_n (top = rendez-vous du premier point source,
    le trace est planifie a rebours) ; series_k_point_j (point source et sa
    valeur, apparait quand le trace l'atteint) ; series_k_fin (rendez-vous du
    dernier point : le trace s'y termine) ; crossing, gap, factor.
    Le cadre (`frame`) est du decor : il se construit jusqu'a la premiere
    donnee, 4 s au plus.
    """
    import nombres
    sid = seg.get("id", "?")
    mb = seg["manim_brief"]
    mode = mb.get("interpolation")
    if mode not in INTERPOLATIONS:
        raise SystemExit(f"{sid} : manim_brief.interpolation obligatoire pour {family}, "
                         f"parmi {', '.join(INTERPOLATIONS)} (recu {mode!r})")
    if not (mb.get("axes") or {}).get("unite_y"):
        raise SystemExit(f"{sid} : manim_brief.axes.unite_y obligatoire pour {family} "
                         f"(percent_growth, percent, EUR, EUR_per_year...)")
    series = _point_series(mb["donnees"])
    origin =tuple(float(v) for v in mb["origine"]) if mb.get("origine") is not None else None
    if origin:
        series = [[origin] + s if s[0][0] > origin[0] else s for s in series]
    yfmt, growth = _y_format(mb)
    cols = [_PALETTE.get(c, c) for c in mb.get("couleurs", [])]
    cols += _LINE_COLORS[len(cols):]
    n = len(series)
    keys = [f"{prefix}_{i + 1}" for i in range(n)]
    # Le sens de chaque serie (16/12/2026) : l'ambre est reserve a une serie
    # declaree en gain ; la nature l'emporte sur `couleurs`.
    natures = mb.get("natures")
    if natures is not None:
        if (not isinstance(natures, list) or len(natures) != n
                or any(x not in ("gain", "perte", "neutre") for x in natures)):
            raise SystemExit(f"{sid} : {family}, `natures` : {n} valeur(s) parmi gain, "
                             f"perte, neutre (une par serie)")
        cols = [COULEUR_SENS[x] if x != "neutre" else c for x, c in zip(natures, cols)]
    else:
        natures = ["neutre"] * n

    x0 = min(p[0] for s in series for p in s)
    x1 = max(p[0] for s in series for p in s)
    ylo = min(0.0, min(p[1] for s in series for p in s))
    yhi = nice_ceiling(max(p[1] for s in series for p in s) * 1.08)
    # Axe logarithmique (`echelle_y: "log"`) : une meme hauteur vaut un meme
    # facteur ; bornes et graduations sur les puissances de 10. Il n'a pas de
    # zero : toute valeur y est strictement positive.
    echelle = mb.get("echelle_y", "lineaire")
    if echelle not in ECHELLES_Y:
        raise SystemExit(f"{sid} : manim_brief.echelle_y parmi {', '.join(ECHELLES_Y)} "
                         f"(recu {echelle!r})")
    log = echelle == "log"
    if log:
        if fill:
            raise SystemExit(f"{sid} : echelle_y \"log\" ne vaut que pour LineChart")
        valeurs = [p[1] for s in series for p in s]
        if min(valeurs) <= 0:
            raise SystemExit(f"{sid} : echelle_y \"log\" : valeur nulle ou negative "
                             f"({min(valeurs):g}) - un axe logarithmique n'a pas de zero")
        ylo = 10.0 ** np.floor(np.log10(min(valeurs)) + 1e-9)
        yhi = 10.0 ** np.ceil(np.log10(max(valeurs)) - 1e-9)
        if yhi <= ylo:
            yhi = ylo * 10.0
    # Axe qui ne part pas de 0 (`"y_min": v`, regle du 17/11/2026) : LineChart
    # seulement, une marque de coupure en bas de l'axe vertical le dit. Les
    # familles a barres ou jauges partent toujours de 0.
    y_min = mb.get("y_min")
    if y_min is not None:
        if fill or family != "LineChart":
            raise SystemExit(f"{sid} : y_min ne vaut que pour LineChart - barres, bandes et "
                             f"jauges partent toujours de 0")
        if log:
            raise SystemExit(f"{sid} : y_min ne se combine pas avec echelle_y \"log\"")
        if isinstance(y_min, bool) or not isinstance(y_min, (int, float)):
            raise SystemExit(f"{sid} : y_min doit etre un nombre (recu {y_min!r})")
        vmin = min(p[1] for s in series for p in s)
        if float(y_min) > vmin + 1e-9:
            raise SystemExit(f"{sid} : y_min {y_min:g} au-dessus de la plus petite valeur "
                             f"({vmin:g}) : la courbe sortirait par le bas")
        ylo = float(y_min)
        if yhi <= ylo:
            yhi = nice_ceiling(max(p[1] for s in series for p in s) * 1.08)
    # Aire de trace ajustee a ce qui l'entoure : bandeau de legende en haut,
    # titre d'axe et source en bas, annotation a droite de la derniere abscisse.
    top = 1.70 if "legende" in cues.anchors else 1.90
    bottom = -2.20 if {"axe_x", "bas"} <= cues.anchors else -2.60
    right = 1.30 if (mb.get("facteur") or mb.get("ecart")) else 0.0
    # Deux series finissent sur la derniere abscisse a moins d'une etiquette
    # l'une de l'autre, et le script nomme leurs deux derniers points (regle
    # du 17/11/2026, EP004 S10 plan b : « 441 » et « 423 », 0,14 d'ecart) :
    # l'aire laisse FIN_SERREE_DROITE a droite, pour que l'etiquette du bas
    # se pose du cote oppose a l'autre courbe, au-dessous et a droite.
    if family == "LineChart" and not log and mb.get("etiquettes", True) is not False:
        cib = {r.get("target") for r in (mb.get("reveals") or []) if isinstance(r, dict)}
        fins_n = []
        for i, s_ in enumerate(series):
            pts_ = [p_ for p_ in s_ if not (origin and tuple(p_) == origin)]
            if pts_ and abs(pts_[-1][0] - x1) < 1e-9 and \
                    f"{prefix}_{i + 1}_point_{len(pts_)}" in cib:
                fins_n.append(float(pts_[-1][1]))
        haut_px = (top - bottom) / max(yhi - ylo, 1e-9)
        if any(abs(a_ - b_) * haut_px < FIN_SERREE for k_, a_ in enumerate(fins_n)
               for b_ in fins_n[k_ + 1:]):
            right = max(right, FIN_SERREE_DROITE)
    # Colonne des encarts : l'aire de trace s'arrete avant elle.
    enc = (PLOT_W / 2 - GRAPHE_DROITE) if reserve_encarts(cues) else 0.0
    yvals = np.linspace(ylo, yhi, 5)
    ydec = None
    if log:
        decades = int(round(np.log10(yhi / ylo)))
        pas_log = 1 if decades + 1 <= LOG_GRADUATIONS_MAX else 2
        yvals = np.array([ylo * 10.0 ** k for k in range(0, decades + 1, pas_log)])
    elif exactes(yvals, 0):
        ydec = 0                       # cinq graduations exactes a l'unite : inchange
    else:
        # Graduations exactes : un pas de 1, 2 ou 5 (2,5 seulement s'il
        # s'ecrit a l'unite), l'axe monte jusqu'au pas suivant, et les
        # decimales qu'il faut (EP004 S07 plan a : 0, 2, 4... 10 %).
        ystep = _pas_exact((yhi - ylo) / 5)
        k_max = int(np.ceil((yhi - ylo) / ystep - 1e-9))
        yhi = ylo + k_max * ystep
        yvals = np.array([ylo + k * ystep for k in range(k_max + 1)])
        ydec = decimales_exactes(yvals)
    step = _pas_exact((x1 - x0) / 4)
    xvals = list(np.arange(np.ceil(x0 / step) * step, x1 + 1e-9, step))
    xdec = decimales_exactes(xvals)

    def frame(cut):
        """Cadre, graduations et ancres, l'aire de trace amputee de `cut` a gauche."""
        f = (FrameLog if log else Frame)(
            x0, x1, ylo, yhi, w=PLOT_W - right - cut - enc, h=top - bottom,
            center=[(cut - right - enc) / 2, (top + bottom) / 2, 0])
        # Sur un axe logarithmique, une graduation sous l'unite garde ses
        # decimales (0,1 ; 0,01).
        g = f.gridlines(yvals, fmt=lambda v: nombres.fmt(v, yfmt, ydec))
        t = f.xticks(xvals, fmt=lambda v: nombres.num(v, xdec))
        w = max((m.width for m in g if isinstance(m, Text)), default=0.0)
        return f, g, t, f.px(x0) - (0.22 + w + 0.45)

    # Graduations chiffrees : 5 valeurs sur y, des abscisses rondes sur x.
    # Le titre d'axe vertical se pose a gauche des graduations : si elles sont
    # larges (« 20 000 € ») et l'aire deja reduite a droite (ecart, facteur), il
    # sortirait du cadre. L'aire cede alors a gauche juste ce qu'il faut pour
    # qu'il reste dans l'image (AXE_Y_MIN). Sans titre d'axe, rien ne change.
    fr, ygrid, xticks, axe_y_x = frame(0.0)
    if "axe_y" in cues.anchors and axe_y_x < AXE_Y_MIN:
        fr, ygrid, xticks, axe_y_x = frame(AXE_Y_MIN - axe_y_x)
    widest = max((m.width for m in ygrid if isinstance(m, Text)), default=0.0)
    cues.legend_colors = cols[:n]
    cues.frame_anchors(fr, below=0.24 + xticks.height + 0.40, left=0.22 + widest + 0.45)

    # Le cadre est du decor : il n'est pas une revelation et ne borne rien,
    # mais il se construit pendant l'attente de la premiere donnee.
    axes = VGroup(fr.baseline(),
                  Line(fr.pt(x0, ylo), fr.pt(x0, yhi), stroke_color=RULE, stroke_width=2.4))
    if y_min is not None and ylo > 0:
        # Marque de coupure : l'axe vertical s'interrompt juste au-dessus de sa
        # borne basse, barre par deux traits obliques clairs.
        c0 = fr.pt(x0, ylo) + UP * COUPURE_HAUT
        trou = Rectangle(width=0.34, height=0.13, fill_color=BG, fill_opacity=1,
                         stroke_width=0).move_to(c0)
        traits = VGroup(*[Line(c0 + np.array([-0.15, -0.07 + d, 0]),
                               c0 + np.array([0.15, 0.03 + d, 0]),
                               stroke_color=INK_SOFT, stroke_width=2.4) for d in (-0.05, 0.05)])
        coupure = VGroup(trou, traits)
        coupure.nom = "coupure de l'axe vertical"
        axes.add(coupure)
        cues.coupure = coupure
    grid_pairs = [VGroup(ygrid[k], ygrid[k + 1]) for k in range(0, len(ygrid) - 1, 2)]

    xs = np.linspace(x0, x1, 120)
    curves = []
    areas = {}
    placed = []          # etiquettes deja posees, que les suivantes evitent
    repeats = set()      # points qui repetent la valeur du precedent de leur serie
    # Ce que les etiquettes evitent aussi : les courbes (echantillonnees) et
    # les points sources de toutes les series.
    traces = [np.array([fr.pt(x, y) for x, y in zip(xs, _interp(s, xs, mode, growth))])
              for s in series]
    # Des que le script nomme un point (`series_k_point_j`, une valeur que la
    # voix enonce), seuls les points nommes portent un point et sa valeur :
    # les autres ne servent qu'a tracer la courbe. Un plan qui n'en nomme
    # aucun (series seules, comme le plan valide S09) les marque tous.
    cibles = {r.get("target") for r in (mb.get("reveals") or []) if isinstance(r, dict)}
    nommes = {t for t in cibles if re.fullmatch(prefix + r"_\d+_point_\d+", str(t))}
    if LABEL_RULE == "v1":
        nommes = set()
    # Courbes sans etiquettes (`"etiquettes": false`, regle du 17/11/2026) :
    # quand la voix ne dit aucune valeur, ni point ni nombre sur les courbes.
    etiquettes = mb.get("etiquettes", True)
    if not isinstance(etiquettes, bool):
        raise SystemExit(f"{sid} : etiquettes vaut true ou false (recu {etiquettes!r})")
    if not etiquettes:
        if family != "LineChart":
            raise SystemExit(f"{sid} : etiquettes false ne vaut que pour LineChart")
        if nommes:
            raise SystemExit(f"{sid} : etiquettes false, mais le script nomme "
                             f"{', '.join(sorted(nommes))} : un point nomme porte sa valeur")
    # Fin d'un trace fixee par le script : `series_k_fin`, sur son declencheur.
    fins = [f"{prefix}_{i + 1}_fin" for i in range(n) if f"{prefix}_{i + 1}_fin" in cibles]

    def marque(i, j):
        if not etiquettes:
            return False
        return not nommes or f"{prefix}_{i + 1}_point_{j}" in nommes

    sources = []
    for i, s in enumerate(series):
        j = 0
        for x, y in s:
            if origin and (x, y) == origin:
                continue
            j += 1
            if marque(i, j):
                sources.append(fr.pt(x, y))
    for i, tr in enumerate(traces):
        cues.courbes[i] = _densify(tr)
    cues.ligne_de_base = float(fr.py(ylo))
    # Une etiquette peut descendre sous l'axe horizontal, dans la rangee des
    # graduations, sans en couvrir aucune : c'est la seule place des valeurs
    # coincees entre l'axe et une autre courbe (55 EUR sous les 2 400 EUR).
    zone = (fr.px(x0) + 0.05, GRAPHE_DROITE if enc else X_RIGHT,
            fr.py(ylo) - 0.34 - xticks.height, top + 0.20)

    for i, s in enumerate(series):
        ys = _interp(s, xs, mode, growth)
        ln = VMobject(stroke_color=cols[i], stroke_width=5.6 if i == 0 else 4.4)
        ln.set_points_smoothly([fr.pt(x, y) for x, y in zip(xs, ys)])
        # Chaque point source porte sa valeur ; l'origine est une convention,
        # elle n'en porte pas. Point et valeur forment une partie a part,
        # `series_k_point_j`, independante du trace.
        marks = []
        prev_y = None
        for x, y in s:
            if origin and (x, y) == origin:
                continue
            mk = f"{prefix}_{i + 1}_point_{len(marks) + 1}"
            if not marque(i, len(marks) + 1):
                # Point de trace seulement : ni point ni valeur a l'ecran.
                marks.append((mk, x, None))
                prev_y = y
                continue
            dot = Dot(fr.pt(x, y), radius=0.08, color=cols[i])
            lab = txt(nombres.fmt(y, yfmt), SZ_LABEL, cols[i], weight=SEMIBOLD)
            _place_label(lab, dot, placed, zone[0], zone[1], zone=zone,
                         traces=traces, own=i, sources=sources, floor=fr.py(ylo),
                         ticks=list(xticks))
            # Une valeur identique a celle du point precedent de la meme serie
            # ne se reecrit pas - le point seul apparait -, sauf si la voix
            # l'enonce (partie nommee par le script). Une ligne plate de
            # versements ne porte ainsi sa valeur qu'une fois.
            if prev_y is not None and y == prev_y and mk not in nommes:
                repeats.add(mk)
            else:
                placed.append(lab)
                cues.etiquette(lab, fr.pt(x, y), i, mk)
            prev_y = y
            grp = VGroup(dot, lab)
            if getattr(lab, "rappel", None) is not None:
                grp.add(lab.rappel)
            marks.append((mk, x, grp))
        curves.append((ys, ln, marks))
        cues.partie(f"{prefix}_{i + 1}", ln, *[g for _, _, g in marks])
        if natures[i] != "neutre":
            cues.sens.append({"nom": f"{prefix}_{i + 1}", "nature": natures[i],
                              "objets": [ln], "montant": None})
        cues.point(f"{prefix}_{i + 1}_fin", fr.pt(*s[-1]))
        if fill:
            # L'aire va de zero a la courbe ; elle se balaie de gauche a droite
            # au meme rythme que son trace.
            top = [fr.pt(x, y) for x, y in zip(xs, ys)]
            base = fr.py(0.0) if ylo <= 0.0 <= yhi else fr.py(ylo)
            area = VMobject(fill_color=cols[i], fill_opacity=0.30, stroke_width=0)
            areas[i] = (area, np.array(top), base)

    # Sans point nomme, tous les points sont marques : make check plafonne
    # alors le nombre d'etiquettes d'un LineChart (ETIQUETTES_MAX).
    if family == "LineChart" and not nommes:
        cues.meta["etiquettes_sans_point_nomme"] = len(placed)
    extras = [k for c in curves for k, _, m in c[2] if m is not None]
    cross, gap, factor = None, None, None
    if mb.get("croisement") and n >= 2:
        diff = curves[0][0] - curves[1][0]
        idx = np.where(np.diff(np.sign(diff)) != 0)[0]
        if len(idx):
            j = int(idx[0])
            f = diff[j] / (diff[j] - diff[j + 1])
            cx = xs[j] + f * (xs[j + 1] - xs[j])
            cy = float(np.interp(cx, xs, curves[0][0]))
            cross = VGroup(DashedLine(fr.pt(cx, ylo), fr.pt(cx, cy), dash_length=0.12,
                                      stroke_color=INK_SOFT, stroke_width=2.2),
                           Dot(fr.pt(cx, cy), radius=0.11, color=INK))
            cues.point("croisement", fr.pt(cx, cy))
            extras.append("crossing")
        else:
            print(f"[ATTENTION] {sid} : les series 1 et 2 ne se croisent pas", file=sys.stderr)

    if mb.get("ecart") and n >= 2:
        e = mb["ecart"]
        gx = float(e["x"])
        # Ses deux bouts sont exactement a la hauteur des series a cette
        # abscisse (regle du 17/11/2026) - calculee sur les points sources,
        # pas sur la courbe echantillonnee : un escalier y sautait d'une marche
        # a l'autre, et l'accolade de « 50 % » (EP004 S04) descendait a 45 %.
        ys = [float(_interp(s_, np.array([gx]), mode, growth)[0]) for s_ in series]
        lo, hi = min(ys), max(ys)
        bx = fr.px(gx) + 0.32
        kw = dict(stroke_color=INK_SOFT, stroke_width=2.4)
        haut = fr.py(hi) - fr.py(lo)
        patte = 0.14
        if haut < ECART_MIN and LABEL_RULE != "v1":
            # Ecart trop petit pour se lire : l'accolade garde sa vraie hauteur
            # (elle mesure), mais ses pattes s'allongent et son trait s'affirme.
            kw = dict(stroke_color=INK, stroke_width=3.4)
            patte = 0.30
            print(f"[ATTENTION] {sid} : ecart de {haut:.2f} unite a l'ecran ({hi - lo:.4g} sur "
                  f"un axe de {yhi - ylo:.4g}) : l'accolade reste petite - fais partir "
                  f"l'axe plus haut (`y_min`), make check la refuse", file=sys.stderr,
                  flush=True)
        gap = VGroup(Line([bx, fr.py(lo), 0], [bx, fr.py(hi), 0], **kw),
                     Line([bx - patte, fr.py(lo), 0], [bx, fr.py(lo), 0], **kw),
                     Line([bx - patte, fr.py(hi), 0], [bx, fr.py(hi), 0], **kw))
        if e.get("valeur") is not None:
            tag = txt(nombres.fmt(float(e["valeur"]), e.get("format", "nombre")),
                      SZ_TITLE, INK, weight=SEMIBOLD)
            # La valeur de l'accolade : a sa droite, a mi-hauteur ; si une
            # courbe l'y traverse, a gauche, puis en haut ou en bas de
            # l'accolade, d'un cote ou de l'autre.
            trait = gap.copy()
            dy = max(haut / 2 - tag.height / 2 - 0.08, 0.0)
            lieux = [(RIGHT, 0.0), (LEFT, 0.0)] + ([(RIGHT, dy), (RIGHT, -dy), (LEFT, dy),
                                                    (LEFT, -dy)] if dy > 0.05 else [])
            poser_hors_courbes(
                tag, [(lambda m, c=cote, d=d_y: m.next_to(trait, c, buff=0.18).shift(UP * d))
                      for cote, d_y in lieux], traces, placed)
            gap.add(tag)
        cues.point("ecart", (bx + 0.25, fr.py((lo + hi) / 2)))
        cues.accolades.append({"nom": f"accolade de l'ecart (x = {gx:g})", "haut": haut,
                               "trait": gap[0], "attendu": (fr.py(lo), fr.py(hi)),
                               "ecart": hi - lo, "axe": yhi - ylo})
        extras.append("gap")

    if mb.get("facteur"):
        fa = mb["facteur"]
        k = int(fa.get("serie", 1)) - 1
        fx = float(fa["x"])
        fy = float(np.interp(fx, xs, curves[k][0]))
        tag = txt(nombres.facteur(float(fa["valeur"])), SZ_TITLE, cols[k], weight=SEMIBOLD)
        pf = fr.pt(fx, fy)
        poser_hors_courbes(
            tag, [(lambda m, u=u: m.next_to(pf, u, buff=0.34))
                  for u in (RIGHT, UP + RIGHT, DOWN + RIGHT, UP, DOWN, LEFT)], traces, placed)
        ring = Circle(radius=0.2, stroke_color=cols[k], stroke_width=2.4).move_to(fr.pt(fx, fy))
        factor = VGroup(ring, tag)
        cues.point("facteur", tag.get_center())
        extras.append("factor")

    rev = Reveal(seg, cues, keys, extras=extras + fins, t0=0.6, rt=0.6, margin=0.6)

    # --- traces planifies a rebours, par morceaux ----------------------------
    # Le top d'une serie est le rendez-vous de son premier point source : la
    # courbe l'atteint a l'instant ou la voix enonce la valeur, et c'est la
    # que la valeur apparait. Un point nomme par le script (`series_k_point_j`)
    # a son propre rendez-vous. Les series peuvent alterner - serie 1 a 20 ans,
    # serie 2 a 20 ans, puis les deux a 30 ans : chacune avance par morceaux,
    # jamais en meme temps qu'une autre (voir _plan_runs).
    span = (x1 - x0) or 1.0
    tracks = {}
    for i in range(n):
        key, (_, _, marks) = keys[i], curves[i]
        rdv = [((x - x0) / span, rev.t(mk)) for mk, x, m in marks
               if mk in rev.fixed and m is not None]
        # Le top de la serie vaut rendez-vous de son premier point quand le
        # script ecrit `series_k`, ou quand il ne nomme aucun point (cadence par
        # defaut). Un premier point non nomme, alors que d'autres le sont, est
        # atteint en chemin, sans rendez-vous.
        first_named = bool(marks) and marks[0][0] in rev.fixed
        # Avec `series_k_fin` seul, le trace part a temps pour finir sur son mot.
        if marks and not first_named and (key in rev.fixed or
                                          (not rdv and f"{key}_fin" not in rev.fixed)):
            rdv.append(((marks[0][1] - x0) / span, rev.t(key)))
        if f"{key}_fin" in rev.fixed:
            # Le dernier point de la serie, atteint sur ce mot : le trace s'y
            # termine, au lieu de finir a la vitesse acquise.
            t_fin = rev.t(f"{key}_fin")
            if rdv and t_fin <= max(t for _, t in rdv) + 1e-6:
                raise SystemExit(f"{sid} : {key}_fin a {t_fin:.2f} s ne vient pas apres "
                                 f"les autres rendez-vous de {key}")
            rdv = [r for r in rdv if r[0] < 1.0 - 1e-9] + [(1.0, t_fin)]
        tracks[key] = sorted(rdv)

    # --- cadre : construit jusqu'au premier mouvement de donnee --------------
    frame_end = _frame_end(tracks)
    _build_frame(cues, axes, grid_pairs, list(xticks), frame_end)
    cues.meta["frame_end"] = frame_end

    own = set(keys) | {mk for c in curves for mk, _, _ in c[2]}
    marks_vus = [m for c in curves for _, _, m in c[2] if m is not None]
    later = [(t, False) for k, t in rev.times.items() if k in rev.fixed and k not in own]
    runs, first_motion = _plan_runs(sid, tracks, frame_end, later, CONTINUOUS_MAX, cues.dur)
    # Legendes : la k-ieme a paraitre nomme la k-ieme serie a se tracer, et en
    # prend la couleur, quel que soit l'ordre ou le script les ecrit
    # (scenes.add_overlays ; `"serie": k` sur la legende le dit expressement).
    debuts = [(runs[k][0][0][0] if runs.get(k) else float("inf")) for k in keys]
    cues.legend_order = sorted(range(n), key=lambda i: (debuts[i], i))

    for key, (_, ln, marks) in zip(keys, curves):
        rs = runs.get(key) or []
        i = keys.index(key)
        sweep = (lambda kf: [AreaSweep(*areas[i], kf)]) if i in areas else (lambda kf: [])
        if len(rs) == 1 and rs[0][0][1] == 0.0 and rs[0][-1][1] == 1.0:
            # Trace d'un seul tenant : un Create, comme le plan valide S09.
            kf = rs[0]
            cues.at(kf[0][0], *sweep(kf), Create(ln, rate_func=_keyframe_rate(kf)),
                    rt=kf[-1][0] - kf[0][0])
        else:
            full = ln.copy()
            for kf in rs:
                cues.at(kf[0][0], *sweep(kf), TracePiece(ln, full, kf),
                        rt=kf[-1][0] - kf[0][0])
        if rs:
            cues.fins_trace[key] = float(rs[-1][-1][0])
        for mk, x, m in marks:
            if m is None:
                continue
            f = (x - x0) / span
            kf = next((r for r in rs if r[0][1] - 1e-9 <= f <= r[-1][1] + 1e-9), None)
            if kf is None:
                print(f"[ATTENTION] {sid} : {mk} jamais atteint par le trace", file=sys.stderr)
                continue
            t_arr = _arrival(kf, f)
            rev.times[mk] = t_arr
            shown = m[0] if (mk in repeats and mk not in rev.fixed) else m
            cues.at(t_arr, FadeIn(shown, scale=0.6), rt=LABEL_RT)
    cues.meta["first_data"] = first_motion

    if cross is not None:
        rev.default("crossing", rev.last + 0.4)
        rev.at("crossing", Create(cross[0]), FadeIn(cross[1], scale=0.4), rt=PUNCTUAL_MAX)
    if gap is not None:
        rev.default("gap", rev.last + 0.4)
        rev.at("gap", Create(gap), rt=PUNCTUAL_MAX)
    if factor is not None:
        rev.default("factor", rev.last + 0.4)
        rev.at("factor", Create(factor[0]), fade_up(factor[1], 0.2), rt=PUNCTUAL_MAX)

    return VGroup(*[a[0] for a in areas.values()],
                  *[VGroup(c[1], *[m for _, _, m in c[2] if m is not None]) for c in curves],
                  *[m for m in (cross, gap, factor) if m is not None])


def LineChart(seg, cues):
    rows = seg["manim_brief"]["donnees"]
    if rows and all(isinstance(r, (list, tuple)) for r in rows):
        return _line_points(seg, cues)
    d = _flat(rows)
    is_index = any("cagr" in r for r in rows)

    if is_index:                                     # S07 - indice base 100
        cagrs = [r["cagr"] for r in rows if "cagr" in r]
        y0, y1 = int(d.get("start_year", 1987)), int(d.get("end_year", 2026))
        n = y1 - y0
        series = [compound_index(c, n) for c in cagrs]
        keys = _series_names(rows, "cagr", len(series))
        cols = [WHITE_DIM, INTEREST]
        widths = [4.0, 5.6]
        ends = None
        ymax = nice_ceiling(max(series[-1]) * 1.06)
        fr = Frame(0, n, 0, ymax)
        cues.frame_anchors(fr)
        cues.add(fr.gridlines(np.linspace(0, ymax, 5)[1:], fmt=lambda v: f"{v:.0f}"))
        cues.add(fr.xticks([0, n // 4, n // 2, 3 * n // 4, n], fmt=lambda v: str(y0 + v)))
        cues.add(fr.xlabel("indice base 100 au départ"))
        cues.legend_colors = cols
    else:                                            # S25 - trois trajectoires
        finals = [r["final"] for r in rows if "final" in r]
        n = 30
        base = _model(n)
        ref = base[-1]["balance"]
        shape = [base[i]["balance"] / ref * 100.0 for i in range(n)]
        series = []
        for f in finals:
            q = f / shape[-1]
            # Depart commun, ecart qui se creuse a partir du tiers de la periode.
            adj = [c * (1 + (q - 1) * min(1.0, max(0.0, (i / n - 0.30) / 0.70)))
                   for i, c in enumerate(shape)]
            series.append([0.0] + adj)
        keys = _series_names(rows, "final", len(series))
        cols = [INTEREST, CONTRIB, NEG]
        widths = [5.6, 4.4, 4.4]
        # Echelle serree : c'est l'ecart d'arrivee qui est le sujet, un axe
        # qui monte a 150 l'ecraserait au tiers bas du cadre.
        ymax = 120
        ends = finals
        fr = Frame(0, n, 0, ymax)
        cues.frame_anchors(fr)
        cues.add(fr.gridlines([25, 50, 75, 100], fmt=lambda v: f"{v:.0f}"))
        cues.add(fr.xticks([0, 10, 20, 30], fmt=lambda v: f"an {v}"))
        cues.add(fr.xlabel("capital atteint, base 100 sans interruption"))
        cues.legend_colors = cols[1:]    # les deux overlays portent sur les ecarts

    cues.add(fr.baseline())

    # Une courbe, un top. Les traces se chevauchent largement par defaut :
    # c'est l'ecart entre les courbes qui est le sujet, il faut le voir se
    # creuser. Un script qui veut les separer franchement - ou les remettre
    # ensemble, comme avant - l'ecrit dans `reveals`.
    draw = min(cues.dur * 0.52, 9.0)
    step = 0.45 * draw
    budget = max(cues.dur - 1.7 - 1.0, 1.2)
    need = step * (len(series) - 1) + draw
    if need > budget:
        draw, step = draw * budget / need, step * budget / need

    rev = Reveal(seg, cues, keys, extras=["values"], t0=1.7, step=step,
                 rt=draw, margin=0.6)

    out = VGroup()
    tips = []
    for i, ser in enumerate(series):
        pts = [fr.pt(j, v) for j, v in enumerate(ser)]
        ln = VMobject(stroke_color=cols[i], stroke_width=widths[i])
        ln.set_points_smoothly(pts)
        end = Dot(pts[-1], radius=0.075, color=cols[i])
        out.add(ln, end)
        tips.append(FadeIn(end, scale=0.5))
        rev.at(keys[i], Create(ln, rate_func=rate_functions.ease_in_out_sine))
        if ends:
            v = ends[i]
            lab = txt(f"{v:.0f}".replace(".", ",") if v == int(v) else f"{v:.1f}".replace(".", ","),
                      SZ_LABEL, cols[i], weight=SEMIBOLD)
            lab.next_to(end, RIGHT, buff=0.18)
            tips.append(FadeIn(lab))
            out.add(lab)

    # Les valeurs d'arrivee attendent que la derniere courbe soit tracee.
    rev.default("values", rev.last + draw)
    rev.at("values", *tips, rt=0.4, margin=0.5)
    return out


# =============================================================================
# BarChart  -  S08 (A/B), S12 (versements vs interets an 1), S15 (an 1 vs an 40)
# Parties : bar_1, bar_2, puis gap (S08), ring (S12) ou reference (S15)
# =============================================================================

def BarChart(seg, cues):
    rows = seg["manim_brief"]["donnees"]
    d = _flat(rows)

    kind = "ab" if "label" in d else ("year1" if "contributions" in d else "span")

    if kind == "ab":                                   # S08
        vals = [r["value"] for r in rows]
        names = ["Cours seul", "Dividendes réinvestis"]
        cols = [WHITE_DIM, INTEREST]
        ratio = vals[1] / vals[0]
        annot = "x" + f"{ratio:.1f}".replace(".", ",")
    elif kind == "year1":                              # S12
        vals = [d["contributions"], d["interest"]]
        names = ["Ce que vous versez", "Ce que ça rapporte"]
        cols = [CONTRIB, INTEREST]
        annot = None
    else:                                              # S15
        yr = [r for r in rows if "interest" in r]
        vals = [r["interest"] for r in yr]
        names = [f"Année {r['year']}" for r in yr]
        cols = [INTEREST, INTEREST]
        annot = None

    ymax = nice_ceiling(max(vals) * 1.22)
    # Si le script pose un texte au centre, le graphe se decale a gauche pour
    # lui laisser la colonne de droite.
    cx, pw = (-1.9, 6.6) if "centre" in cues.anchors else (0.0, 7.2)
    fr = Frame(0.35, len(vals) + 0.65, 0, ymax, w=pw, center=[cx, -0.35, 0])
    cues.frame_anchors(fr)
    cues.add(fr.gridlines(np.linspace(0, ymax, 5)[1:], fmt=euro))
    cues.add(fr.baseline())

    bw = fr.wx(0.42)
    keys = [f"bar_{i + 1}" for i in range(len(vals))]
    extras = {"ab": ["gap"], "year1": ["ring"], "span": ["reference"]}[kind]
    rev = Reveal(seg, cues, keys, extras=extras, t0=1.7, step=1.5, rt=0.9, margin=1.0)

    out = VGroup()
    for i, (v, name, col) in enumerate(zip(vals, names, cols)):
        bar = Rectangle(width=bw, height=max(fr.wy(v), 0.006), fill_color=col,
                        fill_opacity=0.93, stroke_width=0)
        bar.move_to(fr.pt(i + 1, 0), aligned_edge=DOWN)
        cap = txt(euro(round(v)), SZ_BODY, INK, weight=SEMIBOLD)
        cap.next_to(bar, UP, buff=0.20)
        lab = txt(name, SZ_LABEL, INK_SOFT)
        lab.move_to(fr.pt(i + 1, 0)).shift(DOWN * 0.42)
        if lab.width > fr.wx(0.95):
            lab.scale_to_fit_width(fr.wx(0.95))
        out.add(bar, cap, lab)
        rev.at(keys[i], GrowFromEdge(bar, DOWN), rt=0.9)
        rev.at(keys[i], fade_up(cap), fade_up(lab), delay=0.55, rt=0.5)

    if annot:
        x = (fr.px(1) + fr.px(2)) / 2
        t1, t2 = fr.py(vals[0]), fr.py(vals[1])
        brace = VGroup(
            Line([x, t1, 0], [x, t2, 0], stroke_color=INK_SOFT, stroke_width=2.2),
            Line([x - 0.16, t1, 0], [x + 0.16, t1, 0], stroke_color=INK_SOFT, stroke_width=2.2),
            Line([x - 0.16, t2, 0], [x + 0.16, t2, 0], stroke_color=INK_SOFT, stroke_width=2.2))
        tag = txt(annot, SZ_TITLE, INK, weight=SEMIBOLD)
        tag.next_to(brace, RIGHT, buff=0.22)
        rev.default("gap", rev.t(keys[-1]) + 3.2)      # le temps de lire les deux barres
        rev.at("gap", Create(brace), rt=0.6, margin=3.2)
        rev.at("gap", fade_up(tag), delay=0.6, rt=0.5, margin=2.6)
        out.add(brace, tag)

    if kind == "year1":       # la barre presque invisible, montree du doigt
        ring = Circle(radius=0.42, stroke_color=INTEREST, stroke_width=2.4)
        ring.move_to([fr.px(2), fr.py(vals[1]) + 0.04, 0])
        rev.default("ring", rev.t(keys[-1]) + 4.0)
        rev.at("ring", Create(ring), rt=0.6, margin=3.0)
        out.add(ring)

    if kind == "span":        # reference : les versements d'une annee
        ref_v = d.get("yearly_contribution", 2400)
        ref = DashedLine(fr.pt(fr.x0, ref_v), fr.pt(fr.x1, ref_v),
                         dash_length=0.12, stroke_color=CONTRIB, stroke_width=2.4)
        rl = txt("versements : " + euro(ref_v) + "/an", SZ_SOURCE, CONTRIB)
        rl.next_to(ref, UP, buff=0.10).align_to(ref, LEFT)
        rev.default("reference", 1.1)                  # pose avant les barres
        rev.at("reference", Create(ref), rt=0.7, margin=0.8)
        rev.at("reference", FadeIn(rl), delay=0.7, rt=0.4, margin=0.6)
        out.add(ref, rl)

    return out


# =============================================================================
# StackedAreaChart  -  S14 : la part des interets passe devant les versements
# Parties : contributions, interest, boundary, puis half
# =============================================================================

def StackedAreaChart(seg, cues):
    rows = seg["manim_brief"]["donnees"]
    anchors = {0: 0.0}
    anchors.update({r["year"]: r["interest_share"] for r in rows})
    n = max(anchors)
    xs = np.arange(0, n + 1)
    share = monotone_curve(anchors, xs)

    fr = Frame(0, n, 0, 100)
    cues.frame_anchors(fr)
    cues.add(fr.gridlines([25, 50, 75, 100], fmt=lambda v: f"{v:.0f} %"))
    cues.add(fr.baseline())
    cues.add(fr.xticks([0, 10, 20, 30, 40], fmt=lambda v: f"an {v}"))
    cues.legend_colors = [CONTRIB, INTEREST]

    lower = [fr.pt(x, 100 - s) for x, s in zip(xs, share)]
    top = [fr.pt(x, 100) for x in xs]

    contrib_area = Polygon(*([fr.pt(0, 0)] + lower + [fr.pt(n, 0)]),
                           fill_color=CONTRIB, fill_opacity=0.42, stroke_width=0)
    interest_area = Polygon(*(lower + list(reversed(top))),
                            fill_color=INTEREST, fill_opacity=0.62, stroke_width=0)
    border = VMobject(stroke_color=INK, stroke_width=3.4)
    border.set_points_smoothly(lower)

    # Trois temps au lieu d'un : ce que vous versez, ce que le capital verse,
    # puis la frontiere qui se trace sous nos yeux. Les deux legendes du script
    # arrivent dans le meme ordre, chacune sur son aire.
    draw = min(cues.dur * 0.50, 7.5)
    rev = Reveal(seg, cues, ["contributions", "interest", "boundary"],
                 extras=["half"], t0=1.4, step=1.6, rt=0.8, margin=0.8)
    rev.at("contributions", FadeIn(contrib_area))
    rev.at("interest", FadeIn(interest_area))
    rev.at("boundary", Create(border), rt=draw)

    out = VGroup(contrib_area, interest_area, border)

    over = np.where(share >= 50.0)[0]
    if len(over):
        k = int(over[0])
        mark = DashedLine(fr.pt(k, 0), fr.pt(k, 100), dash_length=0.12,
                          stroke_color=INK_SOFT, stroke_width=2)
        lab = txt(f"an {k} : moitié-moitié", SZ_LABEL, INK, weight=SEMIBOLD)
        lab.next_to(mark, UP, buff=0.12)
        # Le jalon suit le trace : il tombe quand la frontiere atteint l'annee.
        rev.default("half", rev.t("boundary") + draw * (k / n) + 0.4)
        rev.at("half", Create(mark), rt=0.5, margin=3.4)
        rev.at("half", fade_up(lab), delay=0.5, rt=0.45, margin=2.8)
        out.add(mark, lab)
    return out


# =============================================================================
# FunnelScatter  -  S20 : la dispersion se resserre quand la duree s'allonge
# Parties : envelope, cloud, point_1..point_n
# =============================================================================

def FunnelScatter(seg, cues):
    rows = seg["manim_brief"]["donnees"]
    xs = [r["holding_years"] for r in rows]
    p1 = [r["p1"] for r in rows]

    # Enveloppe haute : silhouette illustrative, jamais chiffree a l'ecran.
    # Seuls les points sources (1er percentile) portent une valeur ecrite.
    hi = [26.0, 17.0, 11.5, 8.5][:len(xs)]

    fr = Frame(3.0, 32.0, -18.0, 30.0)
    cues.frame_anchors(fr)
    cues.add(fr.gridlines([-10, 10, 20], fmt=lambda v: pct(v, 0)))
    cues.add(fr.xticks(xs, fmt=lambda v: f"{v} ans"))
    cues.add(fr.xlabel("durée de détention"))
    cues.legend_colors = [NEG, TEAL]     # 5 ans -> rouge, 30 ans -> vert
    zero = Line(fr.pt(fr.x0, 0), fr.pt(fr.x1, 0), stroke_color=INK_SOFT, stroke_width=2.6)
    zl = txt("0 %", SZ_SOURCE, INK_SOFT)
    zl.next_to(zero, LEFT, buff=0.20)
    cues.add(zero, zl)

    xd = np.linspace(xs[0], xs[-1], 90)
    hd = monotone_curve(dict(zip(xs, hi)), xd)
    ld = monotone_curve(dict(zip(xs, p1)), xd)
    band = Polygon(*([fr.pt(x, y) for x, y in zip(xd, hd)] +
                     [fr.pt(x, y) for x, y in zip(xd[::-1], ld[::-1])]),
                   fill_color=CONTRIB, fill_opacity=0.20, stroke_width=0)

    rng = np.random.default_rng(20)
    dots = VGroup()
    for _ in range(140):
        x = rng.uniform(xs[0], xs[-1])
        h, l = np.interp(x, xd, hd), np.interp(x, xd, ld)
        mid, half = (h + l) / 2, (h - l) / 2
        y = mid + half * np.clip(rng.normal(0, 0.42), -1, 1)
        dots.add(Dot(fr.pt(x, y), radius=0.035,
                     color=INTEREST if y >= 0 else NEG, fill_opacity=0.75))

    pts = [f"point_{i + 1}" for i in range(len(xs))]
    rev = Reveal(seg, cues, ["envelope", "cloud"] + pts,
                 t0=1.4, step=0.9, rt=0.5, margin=1.4)
    rev.at("envelope", FadeIn(band, shift=RIGHT * 0.3), rt=0.9)
    cloud = rev.default("cloud", rev.t("envelope") + 0.7)
    rev.at("cloud", LaggedStart(*[FadeIn(m, scale=0.3) for m in dots],
                                lag_ratio=0.012, run_time=3.4), rt=3.4)
    # Les points sources ne se posent qu'une fois le nuage retombe : ce sont
    # eux qui portent les chiffres, ils ne doivent pas se perdre dedans.
    rev.default(pts[0], cloud + 4.1, reflow=True)

    marks = VGroup()
    for i, (x, v) in enumerate(zip(xs, p1)):
        col = NEG if v < 0 else TEAL
        dot = Dot(fr.pt(x, v), radius=0.09, color=col)
        lab = txt(pct(v), SZ_LABEL, col, weight=SEMIBOLD)
        lab.next_to(dot, DOWN, buff=0.16)
        marks.add(dot, lab)
        rev.at(pts[i], FadeIn(dot, scale=0.4), fade_up(lab, 0.18), rt=0.5, drop=True)
    return VGroup(band, dots, marks)


# =============================================================================
# BarStrip  -  S21 : 168 placements de 20 ans, tous au-dessus de zero
# Parties : strip_1..strip_k (une passe par defaut), puis tag
# =============================================================================

def BarStrip(seg, cues):
    d = _flat(seg["manim_brief"]["donnees"])
    n = int(d.get("count", 168))
    k_hi = int(d.get("highlighted", 6))

    # Silhouette seule : aucune de ces hauteurs n'est ecrite a l'ecran.
    # Le message porte sur le signe, pas sur les valeurs.
    rng = np.random.default_rng(7)
    vals = np.clip(rng.normal(5.6, 2.2, n), 0.6, 12.5)
    vals = np.convolve(vals, np.ones(9) / 9, mode="same")
    vals = np.clip(vals, 0.9, 11.0)

    fr = Frame(-0.5, n - 0.5, 0, nice_ceiling(vals.max() * 1.2))
    cues.frame_anchors(fr)
    cues.add(fr.gridlines([3, 6, 9], fmt=lambda v: pct(v, 0)))
    zero = Line(fr.pt(fr.x0, 0), fr.pt(fr.x1, 0), stroke_color=INK_SOFT, stroke_width=3)
    zl = txt("0 %", SZ_SOURCE, INK_SOFT)
    zl.next_to(zero, LEFT, buff=0.20)
    cues.add(zero, zl)
    cues.add(fr.xlabel("chaque barre : un placement de 20 ans"))

    bw = fr.wx(0.72)
    hi_idx = set(np.linspace(6, n - 8, k_hi).astype(int).tolist())
    bars = VGroup()
    for i, v in enumerate(vals):
        on = i in hi_idx
        b = Rectangle(width=bw, height=fr.wy(v),
                      fill_color=INTEREST if on else CONTRIB,
                      fill_opacity=0.95 if on else 0.55, stroke_width=0)
        b.move_to(fr.pt(i, 0), aligned_edge=DOWN)
        bars.add(b)

    # Un balayage continu par defaut - c'est la masse qui fait le propos. Un
    # script qui liste plusieurs apparitions le coupe en autant de tranches,
    # chacune posee a son top.
    sweep = min(cues.dur * 0.42, 9.0)
    k = max(1, reveal_count(seg, 1))
    keys = [f"strip_{i + 1}" for i in range(k)]
    rev = Reveal(seg, cues, keys, extras=["tag"], t0=1.5,
                 step=sweep / k, rt=sweep / k, margin=0.6)
    cuts = np.linspace(0, len(bars), k + 1).astype(int)
    for i, key in enumerate(keys):
        part = bars[int(cuts[i]):int(cuts[i + 1])]
        rev.at(key, LaggedStart(*[GrowFromEdge(b, DOWN) for b in part],
                                lag_ratio=0.008, run_time=sweep / k))

    tag = txt(f"{k_hi} sur {n}", SZ_TITLE, INTEREST, weight=SEMIBOLD)
    tag.move_to([fr.px(n * 0.5), fr.py(fr.y1) + 0.28, 0])
    rev.default("tag", rev.t(keys[-1]) + sweep / k + 0.5)
    rev.at("tag", fade_up(tag), rt=0.5, margin=2.2)
    return VGroup(bars, tag)


# =============================================================================
# Timeline  -  S27 : la meme bascule, a quatre rendements differents
# Parties : mark_1..mark_n
# =============================================================================

def Timeline(seg, cues):
    rows = seg["manim_brief"]["donnees"]
    ymax = max(r["year"] for r in rows)
    fr = Frame(0, ymax + 3, 0, 1, h=0.1, center=[0, -0.4, 0])
    cues.frame_anchors(fr)

    cues.add(Line(fr.pt(0, 0), fr.pt(ymax + 3, 0), stroke_color=RULE, stroke_width=3))
    for y in range(0, ymax + 4, 5):
        cues.add(Line(fr.pt(y, 0) + DOWN * 0.10, fr.pt(y, 0) + UP * 0.10,
                      stroke_color=RULE, stroke_width=2))
    cues.add(fr.xticks([0, 10, 20, 30, 40], fmt=lambda v: f"an {v}", buff=0.42))

    out = VGroup()
    cols = [TEAL, INTEREST, CONTRIB, NEG]
    keys = [f"mark_{i + 1}" for i in range(len(rows))]
    rev = Reveal(seg, cues, keys, t0=1.8, step=3.4, rt=0.5, margin=1.2)
    for i, r in enumerate(rows):
        x, rate = r["year"], r["rate"]
        up = (i % 2 == 0)
        stem = Line(fr.pt(x, 0),
                    fr.pt(x, 0) + (UP if up else DOWN) * (1.15 + 0.42 * (i % 2)),
                    stroke_color=cols[i % 4], stroke_width=3)
        dot = Dot(fr.pt(x, 0), radius=0.085, color=cols[i % 4])
        rl = txt(pct(rate, 2 if rate % 1 else 0) + " par an", SZ_BODY,
                 cols[i % 4], weight=SEMIBOLD)
        yl = txt(f"bascule an {x}", SZ_LABEL, INK_SOFT)
        blk = VGroup(rl, yl).arrange(DOWN, buff=0.12)
        blk.next_to(stem, UP if up else DOWN, buff=0.14)
        blk.shift(RIGHT * (min(6.0 - blk.get_right()[0], 0.0)
                           + max(-6.0 - blk.get_left()[0], 0.0)))
        out.add(stem, dot, blk)
        # Un jalon qui n'a plus la place d'etre lu est abandonne, pas tasse.
        if rev.at(keys[i], Create(stem), FadeIn(dot, scale=0.4), rt=0.5, drop=True):
            rev.at(keys[i], fade_up(blk, 0.22 * (1 if up else -1)), delay=0.45, rt=0.5)
    return out


# =============================================================================
# Bars  -  barres simples, groupees, empilees ; mise en avant, repere, annotation
# Parties : bar_g (ou bar_g_s), highlight, reference, annotation
# =============================================================================

def _x_format(mb):
    """Format des etiquettes de categorie, depuis `axes.unite_x`."""
    u = str((mb.get("axes") or {}).get("unite_x", "")).lower()
    if "percent" in u or "pct" in u or "%" in u:
        return "pct"
    if "eur" in u:
        return "euro"
    return "nombre"


BAR_MODES = ("simple", "groupees", "empilees")


def _nom_categorie(nom, largeur, sid, g):
    """Le nom d'une categorie de Bars, sous sa barre (16/12/2026) : une ligne,
    ou deux equilibrees si la largeur de la categorie l'exige ; au-dela, le
    build s'arrete (un nom court)."""
    from scenes import _wrap_equilibre
    lab = txt(nom, SZ_LABEL, INK_SOFT)
    if lab.width <= largeur:
        return lab
    for n in range(len(nom), 0, -1):
        lignes = _wrap_equilibre(nom, n).splitlines()
        if len(lignes) > 2:
            break
        # Chaque ligne centree sous la barre.
        lab = VGroup(*[txt(l, SZ_LABEL, INK_SOFT) for l in lignes]).arrange(DOWN, buff=0.08)
        if lab.width <= largeur:
            for ligne in lab:
                ligne.bloc = f"nom de la categorie {g}"   # un seul texte pour make check
            return lab
    raise SystemExit(f"{sid} : Bars, noms[{g - 1}] « {nom} » ne tient pas sous sa barre en "
                     f"deux lignes ({largeur:.2f} de large) : un nom plus court")


def Bars(seg, cues):
    """Barres verticales, une categorie par ligne de `donnees`.

    `donnees` : [x, v1, v2, ...] - x est la categorie (ecrite sous le groupe),
    v1..vn les valeurs des series. Une seule serie : barres simples.

    Parametres du brief :
      mode           "simple" | "groupees" | "empilees"     OBLIGATOIRE
      axes.unite_y   format des valeurs                      OBLIGATOIRE
      axes.unite_x   format des categories (facultatif)
      couleurs       une par serie
      mise_en_avant  {"barre": g} ou {"barre": g, "serie": s}
      repere         {"valeur": v}  ligne horizontale a cette hauteur
      annotation     {"barre": g, "valeur": v, "format": "facteur"}
      natures        le sens de chaque barre (R10) : une par categorie en mode
                     simple, une par serie sinon - "gain", "perte",
                     "manque_a_gagner", "neutre" (la couleur de la serie). Un
                     manque a gagner est hachure.
      noms           ["Banque", "Courtier en ligne", ...] : un nom court sous
                     chaque categorie, a la place de son numero (16/12/2026) ;
                     deux lignes au plus dans la largeur de la categorie.
                     Noms d'elements : hors du budget de trois mots.
    Parties : bar_g (serie 1) et bar_g_s ; highlight, reference, annotation.

    Une barre qui monte vers sa hauteur ne revele pas sa valeur tant qu'elle
    n'y est pas : sa croissance est un trace (jusqu'a 6 s), planifie a rebours,
    et sa valeur apparait a l'instant ou la barre l'atteint, sur le mot qui
    l'enonce. Mise en avant, repere et annotation surgissent (1,5 s).
    """
    import nombres
    sid = seg.get("id", "?")
    mb = seg["manim_brief"]
    mode = mb.get("mode")
    if mode not in BAR_MODES:
        raise SystemExit(f"{sid} : manim_brief.mode obligatoire pour Bars, parmi "
                         f"{', '.join(BAR_MODES)} (recu {mode!r})")
    if not (mb.get("axes") or {}).get("unite_y"):
        raise SystemExit(f"{sid} : manim_brief.axes.unite_y obligatoire pour Bars")
    rows = [[float(v) for v in r] for r in mb["donnees"]]
    n_s = len(rows[0]) - 1
    if mode == "simple" and n_s != 1:
        raise SystemExit(f"{sid} : mode 'simple' mais {n_s} valeurs par ligne")
    yfmt, _ = _y_format(mb)
    xfmt = _x_format(mb)
    cols = [_PALETTE.get(c, c) for c in mb.get("couleurs", [])]
    cols += [CONTRIB, INTEREST, TEAL, NEG, WHITE_DIM][len(cols):]
    n_g = len(rows)
    natures = mb.get("natures")
    if natures is not None:
        attendu = n_g if mode == "simple" else n_s
        if len(natures) != attendu or any(n not in NATURES for n in natures):
            raise SystemExit(f"{sid} : Bars, `natures` : {attendu} valeurs parmi "
                             f"{', '.join(NATURES)} (une par "
                             f"{'categorie' if mode == 'simple' else 'serie'})")

    if mode == "empilees":
        tops = [sum(max(v, 0) for v in r[1:]) for r in rows]
        lows = [sum(min(v, 0) for v in r[1:]) for r in rows]
    else:
        tops = [max(r[1:]) for r in rows]
        lows = [min(r[1:]) for r in rows]
    repere = mb.get("repere")
    extra = [float(repere["valeur"])] if repere else []
    # Graduations a pas rond (1, 2, 2,5, 5 x 10^n), cinq intervalles environ.
    # L'axe part toujours de zero : des barres toutes negatives partent de
    # zero elles aussi, et sortaient du cadre par le haut (EP004 S24).
    raw_hi = max([max(tops), 0.0] + extra) * 1.12
    raw_lo = min([0.0] + lows + extra) * 1.12
    ystep = _pas_exact((raw_hi - raw_lo) / 5)
    yhi = float(np.ceil(raw_hi / ystep) * ystep)
    ylo = float(np.floor(raw_lo / ystep) * ystep)

    top = 1.70 if "legende" in cues.anchors else 1.90
    bottom = -2.20 if {"axe_x", "bas"} <= cues.anchors else -2.60
    # Sources par barre (ancres source_g) : une ligne sous chaque categorie,
    # entre son libelle et le titre d'axe. La source globale (« bas ») cede
    # sa place : l'aire remonte d'autant.
    sources = sorted(a for a in cues.anchors if re.fullmatch(r"source_\d+", a))
    # Une source longue passe sur deux lignes ou plus (scenes, 22 caracteres
    # par ligne) : l'aire remonte d'autant, et le titre de l'axe descend sous
    # la derniere ligne.
    from scenes import _wrap
    lignes_src = max([len(_wrap(o["texte_fr"].strip(), 22).splitlines())
                      for o in seg.get("overlay_texte") or []
                      if re.fullmatch(r"source_\d+", o["ancre"])] or [1])
    sup_src = SOURCE_LIGNE * (lignes_src - 1)
    if sources:
        bottom = -1.95 + sup_src
    right = 1.30 if mb.get("annotation") else 0.0
    enc = (PLOT_W / 2 - GRAPHE_DROITE) if reserve_encarts(cues) else 0.0
    # Noms des categories (16/12/2026) : poses avant le cadre, qui remonte de
    # ce qu'un nom sur deux lignes prend en plus d'un numero.
    noms_cat = None
    if mb.get("noms") is not None:
        noms = mb["noms"]
        if (not isinstance(noms, list) or len(noms) != n_g
                or any(not str(x).strip() for x in noms)):
            raise SystemExit(f"{sid} : Bars, `noms` : {n_g} noms courts, un par categorie")
        largeur = 0.95 * (PLOT_W - right - enc) / (n_g + 0.2)
        noms_cat = [_nom_categorie(str(x).strip(), largeur, sid, g + 1)
                    for g, x in enumerate(noms)]
        un = txt("1", SZ_SOURCE, MUTED).height
        bottom += max(m.height for m in noms_cat) - un
    fr = Frame(0.4, n_g + 0.6, ylo, yhi, w=PLOT_W - right - enc, h=top - bottom,
               center=[-(right + enc) / 2, (top + bottom) / 2, 0])
    cues.legend_colors = cols[:n_s]

    yvals = list(np.arange(ylo, yhi + ystep / 2, ystep))
    ydec = decimales_exactes(yvals)
    ygrid = fr.gridlines(yvals, fmt=lambda v: nombres.fmt(v, yfmt, ydec))
    if noms_cat is not None:
        xlabels = noms_cat
    else:
        xlabels = [txt(nombres.fmt(r[0], xfmt), SZ_SOURCE, MUTED) for r in rows]
    for g, lab in enumerate(xlabels):
        lab.move_to(fr.pt(g + 1, ylo)).shift(DOWN * (0.24 + lab.height / 2))
    widest = max((m.width for m in ygrid if isinstance(m, Text)), default=0.0)
    xh = max(m.height for m in xlabels)
    cues.frame_anchors(fr, below=0.24 + xh + 0.40 + (0.62 + sup_src if sources else 0.0),
                       left=0.22 + widest + 0.45)
    for g, lab in enumerate(xlabels):
        # Ancre par le haut : une source sur deux lignes descend, sans remonter
        # sur le libelle de la categorie.
        cues.point(f"source_{g + 1}", (fr.px(g + 1), lab.get_bottom()[1] - 0.10))
        cues.anchor_widths[f"source_{g + 1}"] = fr.wx(0.95)
    axes = VGroup(Line(fr.pt(fr.x0, 0), fr.pt(fr.x1, 0), stroke_color=RULE, stroke_width=2.4),
                  Line(fr.pt(fr.x0, ylo), fr.pt(fr.x0, yhi), stroke_color=RULE, stroke_width=2.4))
    grid_pairs = [VGroup(ygrid[k], ygrid[k + 1]) for k in range(0, len(ygrid) - 1, 2)]

    # --- barres ----------------------------------------------------------
    gw = 0.62                                   # largeur d'un groupe, en unites x
    bw = fr.wx(gw / (n_s if mode == "groupees" else 1))
    bars = {}                                   # nom de partie -> (rect, etiquette)
    order = []
    for g, r in enumerate(rows):
        base_pos, base_neg = 0.0, 0.0
        for s_i, v in enumerate(r[1:]):
            key = f"bar_{g + 1}" if n_s == 1 else f"bar_{g + 1}_{s_i + 1}"
            if mode == "groupees":
                cx = g + 1 - gw / 2 + gw / n_s * (s_i + 0.5)
                y0 = 0.0
            else:
                cx = g + 1
                y0 = (base_pos if v >= 0 else base_neg) if mode == "empilees" else 0.0
            h = max(abs(fr.wy(v)), 0.006)
            nat = (natures[g if mode == "simple" else s_i] if natures else "neutre")
            rect = Rectangle(width=bw, height=h, fill_color=COULEUR_SENS.get(nat, cols[s_i]),
                             fill_opacity=0.92, stroke_width=0)
            edge = DOWN if v >= 0 else UP
            rect.move_to(fr.pt(cx, y0), aligned_edge=edge)
            if nat == "manque_a_gagner":
                rect = Hachure.sur(rect, MANQUE)
            ecrit = nombres.fmt(v, yfmt)
            lab = txt(moins(ecrit) if nat != "neutre" else ecrit, SZ_LABEL, INK, weight=SEMIBOLD)
            if mode == "empilees":
                lab.move_to(rect)
                if lab.height > h * 0.8 or lab.width > bw * 1.4:
                    lab.next_to(rect, RIGHT, buff=0.12)
            else:
                lab.next_to(rect, UP if v >= 0 else DOWN, buff=0.14)
            bars[key] = (rect, lab, edge)
            cues.partie(key, rect, lab)
            cues.etiquette(lab, (rect.get_left()[0], rect.get_right()[0],
                                 rect.get_bottom()[1], rect.get_top()[1]), key, key)
            order.append(key)
            if nat != "neutre":
                # La valeur d'une barre est une donnee : sa couleur dit le sens.
                cues.sens.append({"nom": key, "nature": nat, "objets": [rect], "montant": None,
                                  "motif": [rect] if nat == "manque_a_gagner" else []})
            if mode == "empilees":
                if v >= 0:
                    base_pos += v
                else:
                    base_neg += v
            cues.point(key, rect.get_edge_center(UP if v >= 0 else DOWN))

    extras, hl, ref, ann = [], None, None, None
    if mb.get("mise_en_avant"):
        m = mb["mise_en_avant"]
        g = int(m["barre"])
        key = f"bar_{g}" if n_s == 1 else f"bar_{g}_{int(m.get('serie', 1))}"
        if key not in bars:
            raise SystemExit(f"{sid} : mise_en_avant vise {key!r}, absente")
        target = bars[key][0]
        box = SurroundingRectangle(target, color=INK, buff=0.08, stroke_width=2.6,
                                   corner_radius=0.05)
        others = [bars[k][0] for k in order if k != key]
        hl = (box, others)
        extras.append("highlight")
    if repere:
        rv = float(repere["valeur"])
        line = DashedLine(fr.pt(fr.x0, rv), fr.pt(fr.x1, rv), dash_length=0.12,
                          stroke_color=INK_SOFT, stroke_width=2.4)
        tag = txt(nombres.fmt(rv, yfmt), SZ_LABEL, INK_SOFT, weight=SEMIBOLD)
        tag.next_to(line, RIGHT, buff=0.12)
        ref = VGroup(line, tag)
        cues.point("reference", line.get_right())
        extras.append("reference")
    if mb.get("annotation"):
        a = mb["annotation"]
        g = int(a["barre"])
        tag = txt(nombres.fmt(float(a["valeur"]), a.get("format", "nombre")),
                  SZ_TITLE, INK, weight=SEMIBOLD)
        grp_top = max(bars[k][1].get_top()[1] for k in order
                      if k == f"bar_{g}" or k.startswith(f"bar_{g}_"))
        tag.move_to([fr.px(g), grp_top + 0.45, 0])
        ann = tag
        cues.point("annotation", tag.get_center())
        extras.append("annotation")

    rev = Reveal(seg, cues, order, extras=extras, t0=1.6, rt=PUNCTUAL_MAX, margin=0.6)

    # --- croissance -----------------------------------------------------------
    # Une barre atteint toute sa hauteur a l'instant de son mot, et sa valeur
    # s'ecrit alors. La premiere monte des que le cadre est pose (6 s au plus).
    # Les suivantes, selon BARS_RULE : en v2-anticipation, jusqu'a 6 s avant
    # leur mot, meme si la voix parle encore de la precedente ; en v3, pas
    # avant la fin de la phrase qui porte le mot de la precedente (voir
    # _bar_release). Sous BAR_MIN_GROW de croissance, la barre surgit.
    _warn_unnamed(sid, order, rev)
    times = _named_times(order, rev)
    tracks = {k: [(1.0, times[k])] for k in order}
    frame_end = _frame_end(tracks)
    _build_frame(cues, axes, grid_pairs, xlabels, frame_end)
    cues.meta["frame_end"] = frame_end

    later = [(t, False) for k, t in rev.times.items() if k in rev.fixed and k not in bars]
    surges = set()
    if BARS_RULE == "v2-anticipation":
        runs, first_motion = _plan_runs(sid, tracks, frame_end, later, CONTINUOUS_MAX, cues.dur)
    else:
        elements = seg.get("_elements") or {}
        decl = {elements.get(r["element"], r["element"]): r.get("declencheur")
                for r in mb.get("revelations") or []}
        runs, first_motion, surges = _bars_after_voice(sid, seg.get("_voix"), order, times,
                                                       frame_end, decl)
    cues.meta["first_data"] = first_motion
    grown = {}
    for k in order:
        rect, lab, edge = bars[k]
        for kf in runs.get(k) or []:
            t0, t1 = kf[0][0], kf[-1][0]
            cues.at(t0, GrowBar(rect, edge), rt=t1 - t0)
            arrive = t0 if k in surges else t1
            rev.times[k] = arrive
            cues.at(arrive, FadeIn(lab, scale=0.6), rt=LABEL_RT)
            grown[k] = t1
    # La source d'une categorie apparait a la fin de la croissance de sa
    # premiere barre (scenes.add_overlays, ancres source_g).
    for k, t1 in grown.items():
        g = int(k.split("_")[1])
        cues.anchor_times[f"source_{g}"] = min(t1, cues.anchor_times.get(f"source_{g}", t1))

    # Attente entre deux barres : de la fin de la barre g - son etiquette, et
    # le fondu de sa source quand elle en a une - au debut de croissance de
    # g+1. Au-dela de MAX_STILL, la voix parle encore de la barre g : elle
    # passe en mise en avant (encadree, les barres deja montees estompees) au
    # milieu de l'attente, calee sur le debut du mot le plus proche, et revient
    # a l'etat normal quand g+1 commence a monter. En deca, rien.
    #
    # Ce qui est encadre suit le mode : en simple et en groupees, la barre g
    # elle-meme ; en empilees, toute la colonne de sa categorie deja montee.
    # Jamais une barre qui n'a pas atteint sa hauteur : l'encadre part apres
    # l'arrivee de g, et ne compte que des barres arrivees.
    #
    # Le cadre n'existe a l'ecran qu'entre son trace et son retrait : son
    # FadeOut est declare introducteur. Sans cela, Manim le pose des la
    # premiere image du plan (LISEZ-MOI, pieges) - un cadre vide autour d'une
    # barre pas encore montee, defaut vu a l'ecran sur S17 et S22 de l'EP001c.
    mises = []
    if BARS_RULE != "v2-anticipation":
        for prev, k in zip(order, order[1:]):
            s_k = runs[k][0][0][0]
            g = int(prev.split("_")[1])
            fin = rev.times[prev] + max(LABEL_RT, SOURCE_RT if f"source_{g}" in cues.anchors
                                        else 0.0)
            if s_k - fin <= MAX_STILL_BARS:
                continue
            c = _mot_proche(seg.get("_voix"), (fin + s_k) / 2, fin + GAP, s_k - MIN_RT - GAP)
            arrivees = [o for o in order if grown.get(o, 1e9) <= c]
            if prev not in arrivees or order[0] not in arrivees:
                continue
            if mode == "empilees":
                cible = [o for o in arrivees if int(o.split("_")[1]) == g]
            else:
                cible = [prev]
            box = SurroundingRectangle(VGroup(*[m for o in cible for m in bars[o][:2]]),
                                       color=INK, buff=0.08, stroke_width=2.6,
                                       corner_radius=0.05)
            autres = [m for o in arrivees if o not in cible for m in bars[o][:2]]
            retour = [Restyle(m, m.copy()) for m in autres]     # etat plein, d'avance
            cues.at(c, Create(box), *[_dim_to(m, 0.32) for m in autres],
                    rt=min(PUNCTUAL_MAX, s_k - c - GAP))
            cues.at(s_k, FadeOut(box, introducer=True), *retour, rt=0.4)
            mises.append(("+".join(cible), round(c, 2), round(s_k, 2)))
    cues.meta["mises_en_avant"] = mises

    if hl is not None:
        box, others = hl
        rev.default("highlight", rev.last + 0.4)
        rev.at("highlight", Create(box), *[_opacity_to(o, 0.32) for o in others],
               rt=PUNCTUAL_MAX)
    if ref is not None:
        rev.default("reference", rev.last + 0.4)
        rev.at("reference", Create(ref[0]), FadeIn(ref[1]), rt=PUNCTUAL_MAX)
    if ann is not None:
        rev.default("annotation", rev.last + 0.4)
        rev.at("annotation", fade_up(ann, 0.2), rt=PUNCTUAL_MAX)

    out = VGroup(*[VGroup(bars[k][0], bars[k][1]) for k in order])
    for m in (hl[0] if hl else None, ref, ann):
        if m is not None:
            out.add(m)
    return out


# =============================================================================
# Areas  -  aires superposees depuis zero, bandes de dispersion
# Parties : mode aires  : area_k, area_k_point_j (+ crossing, gap, factor)
#           mode bandes : band_k
# =============================================================================

AREA_MODES = ("aires", "bandes")
AIRES_DISPONIBLE = False   # mode "aires" en attente de son plan pilote, hors catalogue
BAND_BOUNDS = ("plancher", "plafond")


def Areas(seg, cues):
    """Aires et bandes.

    mode "aires"  : chaque serie est une aire de zero a sa courbe ; les aires
                    se superposent. Memes donnees et memes parametres que
                    LineChart (interpolation obligatoire) ; parties area_k et
                    area_k_point_j. L'aire se balaie au rythme de son trace.
    mode "bandes" : une bande verticale par ligne de `donnees`, voir _bands.
    """
    mb = seg["manim_brief"]
    mode = mb.get("mode")
    if mode not in AREA_MODES:
        raise SystemExit(f"{seg.get('id', '?')} : manim_brief.mode obligatoire pour Areas, "
                         f"parmi {', '.join(AREA_MODES)} (recu {mode!r})")
    if mode == "aires":
        if not AIRES_DISPONIBLE:
            raise SystemExit(f"{seg.get('id', '?')} : Areas mode 'aires' en attente de "
                             f"validation, hors catalogue ; seul le mode 'bandes' est disponible")
        return _line_points(seg, cues, prefix="area", fill=True, family="Areas")
    return _bands(seg, cues)


def _bands(seg, cues):
    """Bandes de dispersion, une par categorie.

    `donnees` : [x, bas, haut] - bande entre deux bornes sourcees ; ou
    [x, borne] avec `borne` = "plancher" (bande ouverte vers le haut : les
    cas au-dessus de la valeur) ou "plafond" (ouverte vers le bas). Le cote
    ouvert s'efface en degrade : le moteur n'invente jamais la borne que la
    source ne donne pas.

    Une bande est un trace (jusqu'a CONTINUOUS_MAX) planifie a rebours : elle
    s'etend depuis son cote ouvert - ou depuis son milieu - et atteint sa
    borne sur le mot qui l'enonce ; la borne et sa valeur apparaissent alors.
    """
    import nombres
    sid = seg.get("id", "?")
    mb = seg["manim_brief"]
    if not (mb.get("axes") or {}).get("unite_y"):
        raise SystemExit(f"{sid} : manim_brief.axes.unite_y obligatoire pour Areas")
    rows = [[float(v) for v in r] for r in mb["donnees"]]
    width = {len(r) for r in rows}
    if width == {3}:
        borne = "deux"
    elif width == {2}:
        borne = mb.get("borne")
        if borne not in BAND_BOUNDS:
            raise SystemExit(f"{sid} : une seule valeur par ligne ; manim_brief.borne "
                             f"obligatoire, parmi {', '.join(BAND_BOUNDS)} (recu {borne!r})")
    else:
        raise SystemExit(f"{sid} : Areas bandes attend [x, bas, haut] ou [x, borne]")
    yfmt, _ = _y_format(mb)
    xfmt = _x_format(mb)
    body = (_PALETTE.get(c, c) for c in mb.get("couleurs", []))
    body = next(body, CONTRIB)
    n_g = len(rows)

    vals = [v for r in rows for v in r[1:]]
    lo, hi = min(vals), max(vals)
    span = (hi - lo) or abs(hi) or 1.0
    # Le cote ouvert a besoin de place pour s'effacer ; l'autre juste d'une marge.
    raw_hi = hi + (0.35 if borne == "plancher" else 0.10) * span
    raw_lo = lo - (0.35 if borne == "plafond" else 0.10) * span
    raw_hi, raw_lo = max(raw_hi, 0.0), min(raw_lo, 0.0)
    ystep = _pas_exact((raw_hi - raw_lo) / 5)
    yhi = float(np.ceil(raw_hi / ystep) * ystep)
    ylo = float(np.floor(raw_lo / ystep) * ystep)

    top = 1.70 if "legende" in cues.anchors else 1.90
    bottom = -2.20 if {"axe_x", "bas"} <= cues.anchors else -2.60
    enc = (PLOT_W / 2 - GRAPHE_DROITE) if reserve_encarts(cues) else 0.0
    fr = Frame(0.4, n_g + 0.6, ylo, yhi, w=PLOT_W - enc, h=top - bottom,
               center=[-enc / 2, (top + bottom) / 2, 0])
    cues.legend_colors = [body]

    yvals = list(np.arange(ylo, yhi + ystep / 2, ystep))
    ydec = decimales_exactes(yvals)
    ygrid = fr.gridlines(yvals, fmt=lambda v: nombres.fmt(v, yfmt, ydec))
    xlabels = [txt(nombres.fmt(r[0], xfmt), SZ_SOURCE, MUTED) for r in rows]
    for g, lab in enumerate(xlabels):
        lab.move_to(fr.pt(g + 1, ylo)).shift(DOWN * (0.24 + lab.height / 2))
    widest = max((m.width for m in ygrid if isinstance(m, Text)), default=0.0)
    xh = max(m.height for m in xlabels)
    cues.frame_anchors(fr, below=0.24 + xh + 0.40, left=0.22 + widest + 0.45)
    axes = VGroup(fr.baseline(),
                  Line(fr.pt(fr.x0, ylo), fr.pt(fr.x0, yhi), stroke_color=RULE, stroke_width=2.4))
    if ylo < 0.0 < yhi:
        # Zero : la ligne qui separe gain et perte. Decor, mais appuye.
        axes.add(Line(fr.pt(fr.x0, 0.0), fr.pt(fr.x1, 0.0), stroke_color=INK_SOFT,
                      stroke_width=2.6))
    grid_pairs = [VGroup(ygrid[k], ygrid[k + 1]) for k in range(0, len(ygrid) - 1, 2)]

    bw = fr.wx(0.50)
    order, bands = [], {}
    for g, r in enumerate(rows):
        key = f"band_{g + 1}"
        if borne == "deux":
            b_lo, b_hi, edge = r[1], r[2], ORIGIN
        elif borne == "plancher":
            b_lo, b_hi, edge = r[1], yhi, UP
        else:
            b_lo, b_hi, edge = ylo, r[1], DOWN
        rect = Rectangle(width=bw, height=max(fr.wy(b_hi - b_lo), 0.006), stroke_width=0)
        rect.move_to(fr.pt(g + 1, (b_lo + b_hi) / 2))
        if borne == "deux":
            rect.set_fill(body, opacity=0.55)
        else:
            # Degrade vers le cote ouvert : aucune borne n'y est affirmee.
            rect.set_fill([body, BG] if borne == "plancher" else [BG, body], opacity=0.85)
            rect.set_sheen_direction(UP)
        marks = VGroup()
        stated = [r[1], r[2]] if borne == "deux" else [r[1]]
        for v in stated:
            col = NEG if v < 0 else TEAL
            edge_line = Line(fr.pt(g + 1 - 0.25, v), fr.pt(g + 1 + 0.25, v),
                             stroke_color=col, stroke_width=4.2)
            lab = txt(nombres.fmt(v, yfmt), SZ_LABEL, col, weight=SEMIBOLD)
            below = (borne == "plancher") or (borne == "deux" and v == r[1])
            lab.next_to(edge_line, DOWN if below else UP, buff=0.12)
            marks.add(edge_line, lab)
            cues.point(f"{key}_{'bas' if below else 'haut'}", edge_line.get_center())
        bands[key] = (rect, marks, edge)
        cues.partie(key, rect, marks)
        order.append(key)

    rev = Reveal(seg, cues, order, t0=1.6, rt=PUNCTUAL_MAX, margin=0.6)
    _warn_unnamed(sid, order, rev)
    times = _named_times(order, rev)
    tracks = {k: [(1.0, times[k])] for k in order}
    frame_end = _frame_end(tracks)
    _build_frame(cues, axes, grid_pairs, xlabels, frame_end)
    cues.meta["frame_end"] = frame_end

    later = [(t, False) for k, t in rev.times.items() if k in rev.fixed and k not in bands]
    runs, first_motion = _plan_runs(sid, tracks, frame_end, later, CONTINUOUS_MAX, cues.dur)
    cues.meta["first_data"] = first_motion
    for k in order:
        rect, marks, edge = bands[k]
        for kf in runs.get(k) or []:
            t0, t1 = kf[0][0], kf[-1][0]
            cues.at(t0, GrowBar(rect, edge), rt=t1 - t0)
            rev.times[k] = t1
            cues.at(t1, FadeIn(marks, scale=0.8), rt=LABEL_RT)

    return VGroup(*[VGroup(bands[k][0], bands[k][1]) for k in order])


def _bar_release(align, prev_decl, decl, rule):
    """Instant a partir duquel la barre suivante peut monter, ou None.

    v3 : fin de la phrase qui porte le declencheur de la barre precedente -
    le dernier caractere avant le premier « . », « ? » ou « ! » qui le suit
    dans l'alignement reel, s'il en vient un avant le declencheur suivant ;
    sinon 0,2 s apres la fin du mot declencheur precedent.
    v3-phrase : debut de la phrase qui porte le declencheur de la barre
    elle-meme (premiere lettre apres la derniere ponctuation qui le precede),
    avec le meme repli.
    None sans alignement, ou si un declencheur n'y figure pas exactement une
    fois."""
    if not align or not prev_decl:
        return None
    T = "".join(align["characters"])
    st, en = align["character_start_times_seconds"], align["character_end_times_seconds"]
    if T.count(prev_decl) != 1:
        return None
    i = T.index(prev_decl)
    j = i + len(prev_decl) - 1
    nxt = T.index(decl) if decl and T.count(decl) == 1 and T.index(decl) > j else len(T)
    if rule == "v3-phrase":
        k = max(T.rfind(c, j + 1, nxt) for c in ".?!")
        if k >= 0:
            m = next((m for m in range(k + 1, nxt) if T[m].isalpha()), None)
            if m is not None:
                return st[m]
        return en[j] + GAP
    p = next((k for k in range(j + 1, nxt) if T[k] in ".?!"), None)
    return en[p - 1] if p is not None else en[j] + GAP


MAX_STILL_BARS = 4.0    # attente au-dela de laquelle la barre commentee est mise en avant
SOURCE_LIGNE = 0.30     # hauteur d'une ligne de source sous une barre (SZ_SOURCE)
SOURCE_RT = 0.4         # fondu de la source d'une barre (scenes.add_overlays)


def _mot_proche(align, t, lo, hi):
    """Debut du mot le plus proche de `t` dans la voix, borne a [lo, hi] ;
    `t` lui-meme sans alignement ou sans mot dans l'intervalle."""
    if not align:
        return min(max(t, lo), hi)
    T = "".join(align["characters"])
    st = align["character_start_times_seconds"]
    debuts, dans = [], False
    for i, ch in enumerate(T):
        if ch == "[":
            dans = True
        elif ch == "]":
            dans = False
        elif not dans and ch.isalnum() and (i == 0 or not (T[i - 1].isalnum()
                                                           or T[i - 1] in "'-")):
            debuts.append(st[i])
    debuts = [d for d in debuts if lo <= d <= hi]
    if not debuts:
        return min(max(t, lo), hi)
    return min(debuts, key=lambda d: abs(d - t))


def _bars_after_voice(sid, align, order, times, frame_end, decl):
    """Calendrier des barres selon BARS_RULE v3 : ({barre: [keyframes]},
    premier mouvement, barres qui surgissent)."""
    runs, surges, first, prev = {}, set(), None, None
    if align is None and len(order) > 1:
        print(f"[ATTENTION] {sid} : pas d'alignement de la voix ; chaque barre attend "
              f"l'etiquette de la precedente (BARS_RULE {BARS_RULE}, depart estime)",
              file=sys.stderr, flush=True)
    for k in order:
        t = times[k]
        if prev is None:
            start = max(frame_end + GAP, t - CONTINUOUS_MAX)
            if t - start < MIN_LEAD:
                start = max(0.0, t - MIN_LEAD)
        else:
            rel = _bar_release(align, decl.get(prev), decl.get(k), BARS_RULE)
            if rel is None:
                rel = times[prev] + LABEL_RT + GAP
            start = max(rel, times[prev] + LABEL_RT, t - CONTINUOUS_MAX)
            if t - start < BAR_MIN_GROW:
                surges.add(k)
                start = t
        end = t + LABEL_RT if k in surges else t
        runs[k] = [[(start, 0.0), (end, 1.0)]]
        first = start if first is None else min(first, start)
        prev = k
    return runs, first, surges


class GrowBar(Animation):
    """Une barre monte depuis sa base : la hauteur croit, la largeur ne bouge
    pas (GrowFromEdge grandit aussi en largeur, ce qui se voit sur une
    croissance lente). `edge` : le bord qui reste fixe - DOWN pour une barre,
    UP pour une bande qui descend vers son plancher, ORIGIN pour une bande qui
    s'ouvre depuis son milieu."""

    def __init__(self, rect, edge=DOWN, **kw):
        self.edge = edge
        self.anchor = rect.get_edge_center(edge).copy()
        self.full_h = rect.height
        if isinstance(rect, Hachure):
            self.full_h = rect.boite[3] - rect.boite[2]
            self.anchor = np.array([0.0, {1: rect.boite[3], -1: rect.boite[2]}.get(
                int(np.sign(edge[1])), (rect.boite[2] + rect.boite[3]) / 2), 0.0])
        super().__init__(rect, rate_func=rate_functions.smooth, introducer=True, **kw)

    def interpolate_mobject(self, alpha):
        m = self.mobject
        if isinstance(m, Hachure):
            # Les rayures ne s'etirent pas : la barre se redessine a sa hauteur
            # du moment, sur une trame fixe.
            h = max(self.full_h * alpha, 1e-4)
            ay, sens = self.anchor[1], int(np.sign(self.edge[1]))
            y0, y1 = (ay, ay + h) if sens < 0 else (ay - h, ay) if sens > 0 else (ay - h / 2,
                                                                                   ay + h / 2)
            x0, x1 = m.cadre[0], m.cadre[1]
            m.cadrer(x0, x1, y0, y1, garder=True)
            return
        m.become(self.starting_mobject)
        m.stretch_to_fit_height(max(self.full_h * alpha, 1e-4))
        m.move_to(self.anchor, aligned_edge=self.edge)


def _opacity_to(m, value):
    """Voir scenes._opacity : une copie par animation, jamais `.animate`."""
    return Transform(m, m.copy().set_opacity(value))


# =============================================================================
# Familles pilotes - hors catalogue tant que leur plan pilote n'est pas valide
# a l'ecran. Le script ne peut pas les demander (briefs.resolve les refuse) ;
# seul video/pilote.py les rend, depuis un brief de video/pilotes/.
# Comparaison et Flux : pilotes EP001c S02 et S12, valides le 17/10/2026,
# entrees au catalogue. Erosion : plan d'essai video/outils/essais/erosion.json,
# valide le 13/11/2026, entree au catalogue. Cascade, Grille et Distribution de
# meme, sur leurs plans d'essai (13 et 14/11/2026).
# =============================================================================

PILOTES = set()


def _schedule(points, default=1.0):
    """Fonction du temps, lineaire par morceaux, depuis [(instant, valeur)]."""
    pts = sorted(points)
    if not pts:
        return lambda t: default
    ts = np.array([p[0] for p in pts])
    vs = np.array([p[1] for p in pts])
    return lambda t: float(np.interp(t, ts, vs))


class Courant(Animation):
    """Des particules circulent le long d'un chemin, de `t0` a la fin du plan.

    C'est l'argent qui circule : le mouvement porte l'information (le sens du
    flux, son intensite), ce n'est pas un decor. La particule i part du debut
    du chemin a t0 + i / (n * cadence) : rien ne surgit d'un bloc au milieu
    du trajet. `extent(t)` borne la part du chemin deja ouverte (une bande qui
    grandit) ; `level(t)` module l'opacite (mise en avant, estompage).
    """

    def __init__(self, group, path_fn, t0, cadence, extent=None, level=None, **kw):
        self.path_fn = path_fn
        self.t0 = float(t0)
        self.cadence = float(cadence)            # tours par seconde
        self.extent = extent or (lambda t: 1.0)
        self.level = level or (lambda t: 1.0)
        super().__init__(group, rate_func=linear, introducer=True, **kw)

    def interpolate_mobject(self, alpha):
        t = self.t0 + alpha * self.run_time
        e, lv = self.extent(t), self.level(t)
        n = len(self.mobject.submobjects)
        for i, d in enumerate(self.mobject.submobjects):
            run = (t - self.t0) * self.cadence - i / n
            if run < 0 or e <= 1e-3:
                d.set_fill(opacity=0)
                continue
            p = run % 1.0
            d.move_to(self.path_fn(p * e))
            fade = min(1.0, p / 0.12, (1.0 - p) / 0.12)
            d.set_fill(opacity=max(fade, 0.0) * lv)


def _particles(n, radius, color):
    g = VGroup(*[Dot(radius=radius, color=color, fill_opacity=0, stroke_width=0)
                 for _ in range(n)])
    return g


def _set_alpha(m, u):
    """Opacite d'un pictogramme : trait pour les traces, remplissage pour les points."""
    for sm in m.family_members_with_points():
        if isinstance(sm, Dot):
            sm.set_fill(opacity=u)
        else:
            sm.set_stroke(opacity=u)


class FillPictos(Animation):
    """Des pictogrammes surgissent un a un, dans l'ordre du groupe. C'est un
    trace : le dernier arrive a l'instant du mot qui enonce leur nombre."""

    def __init__(self, group, keyframes, **kw):
        self.frac = _keyframe_rate(keyframes)
        super().__init__(group, rate_func=linear, introducer=True, **kw)

    def interpolate_mobject(self, alpha):
        subs = self.mobject.submobjects
        n = len(subs)
        f = self.frac(alpha) * n
        for i, (m, m0) in enumerate(zip(subs, self.starting_mobject.submobjects)):
            u = float(np.clip(f - i, 0.0, 1.0))
            m.become(m0)
            m.scale(0.55 + 0.45 * rate_functions.smooth(u))
            _set_alpha(m, u)


def _dim_to(m, value):
    """Estompe un objet sans remplir ce qui n'est qu'un trait (pictogramme,
    arc, ligne). Decide par la nature de chaque piece, pas par son opacite du
    moment : un pictogramme encore invisible a la construction (il surgit
    plus tard) doit s'estomper, pas disparaitre. Une copie par animation."""
    c = m.copy()
    for sm in c.family_members_with_points():
        if isinstance(sm, Dot):
            sm.set_fill(opacity=value)
        elif sm.get_stroke_width() > 1e-3:
            sm.set_stroke(opacity=value)
        else:
            sm.set_fill(opacity=value)
    return Restyle(m, c)


class Restyle(Transform):
    """Transform d'un objet deja introduit par sa propre animation.

    Manim pose a la premiere image les objets des animations qui ne sont pas
    des « introducers » (voir LISEZ-MOI, pieges) : une mise en avant jouee a
    12 s ferait apparaitre ses cibles des 0 s. Declaree introductrice, elle
    n'ajoute son objet qu'a son depart, quand il est deja a l'ecran."""

    def __init__(self, m, target, **kw):
        super().__init__(m, target, introducer=True, **kw)


VISIBLE_H = 0.3          # sous cette hauteur, une jauge qui monte ne se voit pas monter
STRUCTURE_STEP_MAX = 3.0  # ecart maximal entre deux etapes de la structure (3,5 s en pixels)


def _comparison_structure(sid, cues, gauges, pic_groups, base, divider, X, y0, y_top, bw,
                          wait):
    """La structure d'une Comparaison se construit pendant l'attente de la
    premiere donnee, sans aucune valeur.

    Colonne par colonne : sa ligne de base et, sous chaque jauge, un socle
    clair ; puis le contour vide de la jauge, a la hauteur maximale du plan -
    le meme pour toutes, il ne dit rien des valeurs. Le separateur vient avec
    la seconde colonne. Pas de pictogramme : leur nombre est l'information.
    Les etapes s'etalent sur toute l'attente, a pas regulier ; le nom d'une
    option sans declencheur arrive avec sa colonne (cues.anchor_times).
    Renvoie la fin de la construction.
    """
    steps, col_start = [], {}
    for k in (1, 2):
        mine = [key for key, (_r, _l, o) in gauges.items() if o == k]
        first = True
        for key in mine:
            r = gauges[key][0]
            x = r.get_center()[0]
            socle = Line([x - bw / 2 - 0.2, y0, 0], [x + bw / 2 + 0.2, y0, 0],
                         stroke_color=INK_SOFT, stroke_width=4)
            contour = DashedVMobject(
                Rectangle(width=bw + 0.16, height=y_top - y0, stroke_color=INK_SOFT,
                          stroke_width=2.2, stroke_opacity=0.5)
                .move_to([x, y0, 0], aligned_edge=DOWN), num_dashes=44)
            head = [FadeIn(socle)]
            if first:
                col_start[k] = len(steps)
                head.insert(0, Create(base[k - 1]))
                if k == 2:
                    head.append(Create(divider))
                first = False
            steps.append(head)
            steps.append([Create(contour)])
        if first:
            # Colonne sans jauge (pictogrammes seuls) : sa base et un socle sous
            # l'emplacement de la grille, vide.
            grids = [g for g, o in pic_groups.values() if o == k]
            half = abs(X[2] - X[1]) / 2 / 3.3 * 1.3
            x0 = grids[0].get_left()[0] if grids else X[k] - half
            x1 = grids[0].get_right()[0] if grids else X[k] + half
            head = [Create(base[k - 1]),
                    FadeIn(Line([x0, y0, 0], [x1, y0, 0], stroke_color=INK_SOFT, stroke_width=4))]
            if k == 2:
                head.append(Create(divider))
            col_start[k] = len(steps)
            steps.append(head)
    step = wait / len(steps)
    if step > STRUCTURE_STEP_MAX:
        print(f"[ATTENTION] {sid} : attente de {wait:.1f} s pour {len(steps)} etapes de structure "
              f"({step:.1f} s entre deux) : la premiere donnee arrive trop tard pour que la "
              f"structure seule tienne l'ecran", file=sys.stderr, flush=True)
    rt = min(max(step - GAP, MIN_RT), 1.0)
    for i, anims in enumerate(steps):
        cues.at(i * step, *anims, rt=rt)
    for k, i in col_start.items():
        cues.anchor_times[f"option_{k}"] = i * step
    return wait


def _picto_grid(n, width, height, size_max=0.5, gap=0.44):
    """(colonnes, taille) de la plus grande grille de n pictos qui tienne dans
    width x height, l'ecart valant `gap` fois la taille. A taille egale, la
    grille la plus large (moins haute) l'emporte : 12 pictos -> 4 x 3 a 0,5,
    40 pictos -> 6 x 7 a ~0,35."""
    best = (0.0, 1)
    for ncol in range(1, n + 1):
        rows = -(-n // ncol)
        s = min(width / (ncol + (ncol - 1) * gap), height / (rows + (rows - 1) * gap),
                size_max)
        if s >= best[0] - 1e-9:
            best = (s, ncol)
    return best[1], best[0]


def _unit_format(unite):
    u = str(unite or "").lower()
    if "percent" in u or "pct" in u or "%" in u:
        return "pct"
    if "eur" in u:
        return "euro"
    return "nombre"


# =============================================================================
# Comparaison  -  deux options face a face (pilote : EP001c S02)
# Parties : value_g, pictos_k, suite (traces) ; highlight, gap (surgissements)
# =============================================================================

def Comparaison(seg, cues):
    """Deux options face a face, qui se remplissent en alternance.

    Parametres du brief :
      unite          format des valeurs ("EUR", "percent", autre)   OBLIGATOIRE
      donnees        [[option, valeur], ...] dans l'ordre d'entree ; option 1 a
                     gauche, 2 a droite. Chaque ligne est une jauge, sur une
                     echelle commune aux deux options.
      couleurs       une par option (bleu = ce que vous versez, ambre = ce que
                     le capital verse)
      pictogrammes   [{"option": k, "icone": nom, "nombre": n}] : n pictos qui
                     se remplissent un a un dans la colonne k (n vient du brief)
      mise_en_avant  {"option": k} : encadre l'option k, estompe l'autre
      ecart          {"entre": [g1, g2], "valeur": v, "format": f} : repere
                     entre deux jauges ; `valeur` facultative, sourcee (R3)
      suite          {"option": k} : bande ouverte au-dessus de la derniere
                     jauge de k, sans borne ni valeur, ou l'argent monte
      natures        [n1, n2] : le sens de chaque option (R10) - "gain",
                     "perte", "manque_a_gagner", "neutre" (sa couleur) ; la
                     nature l'emporte sur `couleurs`. Un manque a gagner a
                     ses jauges hachurees et ses pictogrammes en pointilles.
      reference      {"option": k, "echelle": e} : l'option k n'est pas une
                     jauge mais une ligne de reference, et l'autre option une
                     jauge suspendue dessous (voir _comparaison_reference)
    Parties : value_g, pictos_k, suite (traces), highlight, gap (surgissements).
    Ancres d'overlay : option_1, option_2 (nom de chaque option).
    """
    import nombres
    from pictos import picto
    sid = seg.get("id", "?")
    mb = seg["manim_brief"]
    if not mb.get("unite"):
        raise SystemExit(f"{sid} : manim_brief.unite obligatoire pour Comparaison")
    fmt = _unit_format(mb["unite"])
    rows = [(int(r[0]), float(r[1])) for r in mb.get("donnees") or []]
    if not rows or any(o not in (1, 2) for o, _ in rows):
        raise SystemExit(f"{sid} : Comparaison attend donnees [[option, valeur]], option 1 ou 2")
    if mb.get("reference"):
        return _comparaison_reference(seg, cues, fmt, rows)
    if any(v < 0 for _, v in rows):
        raise SystemExit(f"{sid} : Comparaison ne trace pas encore de valeur negative")
    cols = [_PALETTE.get(c, c) for c in mb.get("couleurs", [])]
    cols += [CONTRIB, INTEREST][len(cols):]
    natures = mb.get("natures") or ["neutre", "neutre"]
    if len(natures) != 2 or any(n not in NATURES for n in natures):
        raise SystemExit(f"{sid} : Comparaison, `natures` : deux valeurs parmi {', '.join(NATURES)}")
    cols = [COULEUR_SENS.get(n, c) for n, c in zip(natures, cols)]
    pics = mb.get("pictogrammes") or []

    # --- geometrie : deux colonnes, une ligne de base commune ----------------
    # Avec des encarts, les deux colonnes se resserrent a gauche de leur
    # colonne reservee : memes proportions, a l'echelle `kx`.
    X, half = {1: -3.3, 2: 3.3}, 2.6
    if reserve_encarts(cues):
        gauche = -6.60
        half = (GRAPHE_DROITE - gauche) / 4 - 0.04
        X = {1: gauche + half, 2: GRAPHE_DROITE - half}
    kx = half / 2.6
    x_mid = (X[1] + X[2]) / 2
    y0 = -2.45 if "bas" in cues.anchors else -2.70
    y_top = 1.25                    # sommet de la plus haute jauge
    y_name = 2.30                   # ancre du nom de l'option
    vmax = max(v for _, v in rows) or 1.0
    h_max = y_top - y0
    for k in (1, 2):
        cues.point(f"option_{k}", (X[k], y_name))
        cues.anchor_colors[f"option_{k}"] = cols[k - 1]
        # Resserrees, les colonnes se touchent presque : leurs noms gardent
        # un blanc entre eux.
        cues.anchor_widths[f"option_{k}"] = 5.2 if kx == 1.0 else 2 * half - 0.35

    base = VGroup(*[Line([X[k] - half, y0, 0], [X[k] + half, y0, 0], stroke_color=RULE,
                         stroke_width=2.4) for k in (1, 2)])
    for ligne in base:
        ligne.ligne_base = True     # un cadre d'accent ne passe pas dessous
    divider = DashedLine([x_mid, y0 - 0.1, 0], [x_mid, y_name + 0.2, 0], dash_length=0.10,
                         stroke_color=RULE, stroke_width=1.6)

    # Jauges a gauche de leur colonne quand des pictos l'occupent aussi.
    has_pics = {int(p["option"]) for p in pics}
    per_opt = {1: [g for g, (o, _) in enumerate(rows) if o == 1],
               2: [g for g, (o, _) in enumerate(rows) if o == 2]}
    gauges, order, by_opt = {}, [], {1: VGroup(), 2: VGroup()}
    bw = 1.0
    for k in (1, 2):
        idx = per_opt[k]
        cx = X[k] - (1.2 * kx if k in has_pics else 0.0)
        span = 1.4 * (len(idx) - 1)
        for j, g in enumerate(idx):
            v = rows[g][1]
            x = cx - span / 2 + 1.4 * j
            h = max(h_max * v / vmax, 0.03)
            rect = Rectangle(width=bw, height=h, fill_color=cols[k - 1], fill_opacity=0.92,
                             stroke_width=0)
            rect.move_to([x, y0, 0], aligned_edge=DOWN)
            if natures[k - 1] == "manque_a_gagner":
                rect = Hachure.sur(rect, MANQUE)
            if natures[k - 1] != "neutre":
                cues.sens.append({"nom": f"value_{g + 1}", "nature": natures[k - 1],
                                  "objets": [rect], "montant": None,
                                  "motif": [rect] if natures[k - 1] == "manque_a_gagner" else []})
            lab = txt(nombres.fmt(v, fmt), SZ_BODY, INK, weight=SEMIBOLD)
            lab.next_to(rect, UP, buff=0.14)
            key = f"value_{g + 1}"
            cues.etiquette(lab, (rect.get_left()[0], rect.get_right()[0],
                                 rect.get_bottom()[1], rect.get_top()[1]), key, key)
            gauges[key] = (rect, lab, k)
            cues.partie(key, rect, lab)
            order.append(key)
            by_opt[k].add(rect, lab)
            cues.point(key, rect.get_edge_center(UP))

    pic_groups = {}
    for i, p in enumerate(pics):
        k, n = int(p["option"]), int(p["nombre"])
        if k not in (1, 2) or not 1 <= n <= 40:
            raise SystemExit(f"{sid} : pictogrammes[{i}] : option 1 ou 2, nombre de 1 a 40")
        ncol, size = _picto_grid(n, 2.7 * kx, y_top + 0.2 - (y0 + 0.15))
        gap = 0.44 * size
        icons = VGroup()
        for j in range(n):
            ic = picto(p["icone"], cols[k - 1], hauteur=size)
            if natures[k - 1] == "manque_a_gagner":
                ic = pointille(ic, MANQUE, pas=0.06)
            r, c = divmod(j, ncol)
            # Grille alignee a gauche, a 0,5 de la jauge : l'accolade d'un ecart y passe.
            ic.move_to([X[k] - 0.2 * kx + size / 2 + c * (size + gap),
                        y0 + 0.15 + size / 2 + r * (size + gap), 0])
            _set_alpha(ic, 0.0)
            icons.add(ic)
        key = f"pictos_{i + 1}"
        pic_groups[key] = (icons, k)
        if natures[k - 1] != "neutre":
            cues.sens.append({"nom": key, "nature": natures[k - 1], "objets": [icons],
                              "montant": None,
                              "motif": [icons] if natures[k - 1] == "manque_a_gagner" else []})
        order.append(key)
        by_opt[k].add(icons)
        cues.point(key, icons.get_top())

    extras, hl, gap_m, suite = [], None, None, None
    if mb.get("mise_en_avant"):
        k = int(mb["mise_en_avant"]["option"])
        hl = k
        extras.append("highlight")
    if mb.get("ecart"):
        e = mb["ecart"]
        g1, g2 = (int(x) for x in e["entre"])
        (r1, _, _), (r2, _, _) = gauges[f"value_{g1}"], gauges[f"value_{g2}"]
        lo, hi = (r1, r2) if r1.height <= r2.height else (r2, r1)
        y_lo = lo.get_top()[1]
        side = LEFT if hi.get_center()[0] > lo.get_center()[0] else RIGHT
        x_br = hi.get_edge_center(side)[0] + (-0.22 if side is LEFT else 0.22)
        x_from = lo.get_edge_center(-side)[0]
        dash = DashedLine([x_from, y_lo, 0], [x_br, y_lo, 0], dash_length=0.10,
                          stroke_color=INK_SOFT, stroke_width=2.2)
        tick = 0.14 * (1 if side is LEFT else -1)
        bracket = VGroup(Line([x_br, y_lo, 0], [x_br, hi.get_top()[1], 0], stroke_color=INK,
                              stroke_width=3),
                         Line([x_br, hi.get_top()[1], 0], [x_br + tick, hi.get_top()[1], 0],
                              stroke_color=INK, stroke_width=3),
                         Line([x_br, y_lo, 0], [x_br + tick, y_lo, 0], stroke_color=INK,
                              stroke_width=3))
        gap_m = VGroup(dash, bracket)
        if e.get("valeur") is not None:
            tag = txt(nombres.fmt(float(e["valeur"]), e.get("format", "nombre")), SZ_BODY,
                      INK, weight=SEMIBOLD)
            tag.next_to(bracket, side, buff=0.16)
            gap_m.add(tag)
        cues.point("gap", bracket.get_center())
        extras.append("gap")
    if mb.get("suite"):
        k = int(mb["suite"]["option"])
        last = [gauges[key] for key in order if key in gauges and gauges[key][2] == k][-1]
        r, lab = last[0], last[1]
        top = y_top + 0.35
        y_from = lab.get_top()[1] + 0.10       # au-dessus de la valeur, sans la couvrir
        band = Rectangle(width=bw, height=max(top - y_from, 0.1), stroke_width=0)
        band.move_to([r.get_center()[0], y_from, 0], aligned_edge=DOWN)
        band.set_fill([cols[k - 1], BG], opacity=0.55)
        band.set_sheen_direction(UP)
        suite = (band, k, r.get_center()[0], y_from, top)
        order.append("suite")
        cues.point("suite", band.get_top())

    rev = Reveal(seg, cues, order, extras=extras, t0=1.6, rt=PUNCTUAL_MAX, margin=0.6)
    tracked = [k for k in order]
    _warn_unnamed(sid, tracked, rev)
    times = _named_times(tracked, rev)
    tracks = {k: [(1.0, times[k])] for k in tracked}
    frame_end = _frame_end(tracks)

    later = [(t, False) for k, t in rev.times.items() if k in rev.fixed and k not in tracks]
    runs, first_motion = _plan_runs(sid, tracks, frame_end, later, CONTINUOUS_MAX, cues.dur)
    # Un surgissement cale par le script (ecart, mise en avant) ne partage pas
    # l'ecran avec un trace : le trace qui le suit attend sa fin (+ GAP), quitte
    # a monter plus vite, jamais en moins de MIN_LEAD.
    surg = [(t, t + rev.run_time(k, PUNCTUAL_MAX)) for k, t in rev.times.items()
            if k in rev.fixed and k not in tracks]
    for k in tracked:
        for kf in runs.get(k) or []:
            t0, t1 = kf[0][0], kf[-1][0]
            for a, b in surg:
                if a < t1 and b + GAP > t0:
                    t0 = max(t0, min(b + GAP, t1 - MIN_LEAD))
            if t0 > kf[0][0]:
                kf[0] = (t0, kf[0][1])
    # Une jauge trop basse pour qu'on la voie monter (55 EUR face a 2 400 EUR)
    # n'anticipe pas : six secondes d'un trait qui ne bouge pas a l'oeil ne
    # sont pas du mouvement. Elle monte en MIN_LEAD, juste avant son mot.
    for k in tracked:
        if COMPARAISON_RULE == "v1":
            break
        if k in gauges and gauges[k][0].height < VISIBLE_H:
            for kf in runs.get(k) or []:
                if len(kf) == 2 and kf[0][0] < kf[1][0] - MIN_LEAD:
                    kf[0] = (kf[1][0] - MIN_LEAD, kf[0][1])
    starts = [kf[0][0] for k in tracked for kf in runs.get(k) or []] + [a for a, _ in surg]
    first_motion = min(starts) if starts else None

    # Premiere donnee tardive : au-dela de ce que le cadre occupe (FRAME_MAX),
    # la structure de la comparaison se construit pendant toute l'attente,
    # sans aucune valeur. Sinon, le cadre habituel.
    wait = (first_motion - GAP) if first_motion is not None else 0.0
    if wait > FRAME_MAX and COMPARAISON_RULE != "v1":
        frame_end = _comparison_structure(sid, cues, gauges, pic_groups, base, divider,
                                          X, y0, y_top, bw, wait)
    else:
        _build_frame(cues, VGroup(base, divider), [], [], frame_end)
    cues.meta["frame_end"] = frame_end
    cues.meta["first_data"] = first_motion
    arrive = {}
    for k in tracked:
        for kf in runs.get(k) or []:
            t0, t1 = kf[0][0], kf[-1][0]
            arrive[k] = (t0, t1)
            rev.times[k] = t1
            if k in gauges:
                rect, lab, _ = gauges[k]
                cues.at(t0, GrowBar(rect, DOWN), rt=t1 - t0)
                cues.at(t1, FadeIn(lab, scale=0.6), rt=LABEL_RT)
            elif k in pic_groups:
                cues.at(t0, FillPictos(pic_groups[k][0], kf), rt=t1 - t0)
            elif k == "suite":
                band, opt, x, y_from, y_to = suite
                cues.at(t0, GrowBar(band, DOWN), rt=t1 - t0)
                # L'argent monte dans la bande, en silence, jusqu'a la fin du plan.
                grow = _schedule([(t0, 0.0), (t1, 1.0)])
                dots = _particles(7, 0.06, cols[opt - 1])
                path = lambda p, x=x, a=y_from, b=y_to: np.array([x, a + (b - a) * p, 0.0])
                cues.at(t0, Courant(dots, path, t0, 0.32, extent=grow),
                        rt=max(cues.dur - t0, MIN_RT))

    if hl is not None:
        rev.default("highlight", rev.last + 0.4)
        t_h = rev.t("highlight")
        other = 3 - hl
        shown = [m for key, (m, _l, o) in gauges.items() if o == other
                 and arrive.get(key, (0, 0))[0] < t_h]
        shown += [gauges[key][1] for key in gauges if gauges[key][2] == other
                  and arrive.get(key, (0, 0))[1] < t_h]
        shown += [g for key, (g, o) in pic_groups.items() if o == other
                  and arrive.get(key, (0, 0))[1] < t_h]
        box = SurroundingRectangle(by_opt[hl], color=INK, buff=0.22, stroke_width=2.6,
                                   corner_radius=0.08)
        rev.at("highlight", Create(box), *[_dim_to(m, 0.32) for m in shown],
               rt=PUNCTUAL_MAX)
    if gap_m is not None:
        rev.default("gap", rev.last + 0.4)
        rev.at("gap", Create(gap_m[0]), Create(gap_m[1]),
               *[FadeIn(m) for m in gap_m[2:]], rt=PUNCTUAL_MAX)
    return VGroup(*[VGroup(r, l) for r, l, _ in gauges.values()],
                  *[g for g, _ in pic_groups.values()])


REFERENCE_PART = 0.6     # sans `echelle`, la jauge suspendue occupe 0,6 de la hauteur libre
REFERENCE_NATURES = ("manque_a_gagner", "perte")


def _comparaison_reference(seg, cues, fmt, rows):
    """Comparaison a ligne de reference : un ecart avec une autre option.

    `reference: {"option": k}` - l'option k est le repere : une ligne
    horizontale en pointilles neutres sur toute la largeur du graphique, son
    nom au bout gauche (overlay option_k). Ce n'est pas une valeur : elle n'a
    pas de ligne dans `donnees`, ne demande pas de mot, et se trace des le
    debut du plan, toujours avant la jauge.
    L'autre option est une jauge suspendue sous la ligne, de hauteur
    proportionnelle a l'ecart (`donnees` : sa seule ligne). Nature
    "manque_a_gagner" : MANQUE hachure, montant tel que le brief l'ecrit
    (4 : « 4 % » ; -4 : « −4 % ») ; "perte" : NEG, signe moins ecrit par le
    moteur. Aucune autre nature (make check). Ni axe, ni graduation, ni zero.
    `echelle` (facultatif) : l'ecart qui occuperait toute la hauteur libre,
    pour que deux plans se comparent ; sans elle, la jauge en occupe 0,6.
    Parties : value_1 (trace, 6 s au plus, montant sur son mot).
    Ancres d'overlay : option_k (nom de la reference, au bout gauche de la
    ligne), option de l'autre (son nom, sous le montant).
    """
    import nombres
    sid = seg.get("id", "?")
    mb = seg["manim_brief"]
    ref = mb["reference"]
    k = int(ref.get("option", 0)) if isinstance(ref, dict) else 0
    if k not in (1, 2):
        raise SystemExit(f"{sid} : Comparaison, `reference` attend {{\"option\": 1}} ou 2")
    for cle in ("pictogrammes", "ecart", "suite", "mise_en_avant"):
        if mb.get(cle):
            raise SystemExit(f"{sid} : Comparaison, `reference` ne se combine pas avec `{cle}`")
    autre = 3 - k
    if len(rows) != 1 or rows[0][0] != autre or abs(rows[0][1]) < 1e-12:
        raise SystemExit(f"{sid} : Comparaison a `reference` : `donnees` porte une seule ligne, "
                         f"l'ecart de l'option {autre} ([[{autre}, valeur]], valeur non nulle) ; "
                         f"la reference est un repere, pas une valeur")
    v = rows[0][1]
    natures = mb.get("natures") or ["neutre", "neutre"]
    if len(natures) != 2 or any(n not in NATURES for n in natures):
        raise SystemExit(f"{sid} : Comparaison, `natures` : deux valeurs parmi {', '.join(NATURES)}")
    nat = natures[autre - 1]
    cols = [_PALETTE.get(c, c) for c in mb.get("couleurs", [])]
    cols += [CONTRIB, INTEREST][len(cols):]
    col = COULEUR_SENS.get(nat, cols[autre - 1])

    # --- geometrie : la ligne en haut, la jauge qui en descend ---------------
    encarts = reserve_encarts(cues)
    gauche, droite = (-6.60, GRAPHE_DROITE) if encarts else (X_LEFT + 0.4, X_RIGHT - 0.4)
    y_ref = 1.25
    y0 = -2.45 if "bas" in cues.anchors else -2.70
    ligne = DashedLine([gauche, y_ref, 0], [droite, y_ref, 0], dash_length=0.14,
                       stroke_color=INK_SOFT, stroke_width=2.6)
    cues.point(f"option_{k}", (gauche, y_ref + 0.40))
    cues.anchor_align[f"option_{k}"] = LEFT
    cues.anchor_colors[f"option_{k}"] = INK_SOFT
    cues.anchor_widths[f"option_{k}"] = min(5.2, droite - gauche)
    cues.anchor_times[f"option_{k}"] = 0.0

    libre = (y_ref - y0) - 1.05          # sous la jauge : son montant, puis son nom
    echelle = float(ref.get("echelle") or abs(v) / REFERENCE_PART)
    if abs(v) > echelle + 1e-9:
        raise SystemExit(f"{sid} : Comparaison, reference.echelle ({echelle:g}) plus petite que "
                         f"l'ecart ({abs(v):g})")
    h = max(libre * abs(v) / echelle, 0.03)
    x = (gauche + droite) / 2
    rect = Rectangle(width=1.5, height=h, fill_color=col, fill_opacity=0.92, stroke_width=0)
    rect.move_to([x, y_ref, 0], aligned_edge=UP)
    if nat == "manque_a_gagner":
        rect = Hachure.sur(rect, MANQUE)
    # Un manque a gagner s'ecrit tel que le brief le donne ; une perte porte
    # toujours son signe moins.
    ecrit = (SIGNE_SENS["perte"] + nombres.fmt(abs(v), fmt)) if nat == "perte" \
        else moins(nombres.fmt(v, fmt))
    lab = txt(ecrit, SZ_BODY, INK, weight=SEMIBOLD)
    lab.next_to(rect, DOWN, buff=0.14)
    lab.nom = f"montant de l'ecart « {lab.text} »"
    key = "value_1"
    cues.etiquette(lab, (rect.get_left()[0], rect.get_right()[0],
                         rect.get_bottom()[1], rect.get_top()[1]), key, key)
    cues.point(key, rect.get_edge_center(DOWN))
    cues.partie(key, rect, lab)
    cues.point(f"option_{autre}", (x, lab.get_bottom()[1] - 0.42))
    cues.anchor_colors[f"option_{autre}"] = col
    cues.anchor_widths[f"option_{autre}"] = min(5.2, droite - gauche - 0.4)
    if nat != "neutre":
        cues.sens.append({"nom": key, "nature": nat, "objets": [rect], "montant": None,
                          "motif": [rect] if nat == "manque_a_gagner" else []})

    # --- calendrier : la ligne d'abord, puis la jauge vers son mot -----------
    rev = Reveal(seg, cues, [key], extras=[], t0=1.6, rt=PUNCTUAL_MAX, margin=0.6)
    _warn_unnamed(sid, [key], rev)
    times = _named_times([key], rev)
    tracks = {key: [(1.0, times[key])]}
    frame_end = min(_frame_end(tracks), PUNCTUAL_MAX)
    runs, first_motion = _plan_runs(sid, tracks, frame_end, [], CONTINUOUS_MAX, cues.dur)
    _build_frame(cues, ligne, [], [], frame_end)
    for kf in runs.get(key) or []:
        t0, t1 = kf[0][0], kf[-1][0]
        if h < VISIBLE_H:
            t0 = max(t0, t1 - MIN_LEAD)
        first_motion = t0
        rev.times[key] = t1
        # Sans declencheur, le nom de l'option arrive avec sa jauge.
        cues.anchor_times[f"option_{autre}"] = t0
        cues.at(t0, GrowBar(rect, UP), rt=t1 - t0)
        cues.at(t1, FadeIn(lab, scale=0.6), rt=LABEL_RT)
    cues.meta["frame_end"] = frame_end
    cues.meta["first_data"] = first_motion
    return VGroup(rect, lab)


# =============================================================================
# Flux  -  noeuds, liens, argent qui circule (pilote : EP001c S12)
# Parties : node_k, link_k, highlight (surgissements)
# =============================================================================

# --- Le sens d'un lien, d'une tranche, d'une marche ---------------------------
# Code couleur obligatoire : CONTRIB = ce que l'on verse, INTEREST = ce que
# l'on gagne, NEG = ce que l'on perd. Une perte n'apparait jamais en ambre ni
# en bleu ; son montant porte un signe moins, celui d'un gain un signe plus.
NATURES = ("neutre", "gain", "perte", "manque_a_gagner")
COULEUR_SENS = {"gain": INTEREST, "perte": NEG, "manque_a_gagner": MANQUE}
SIGNE_SENS = {"gain": "+", "perte": "−"}   # le vrai signe moins, pas le trait d'union
PERTE_RETRECIT = 0.88   # le noeud qui perd retrecit a l'arrivee du montant
PERTE_PLANCHER = 0.70   # ... sans jamais passer sous 70 % de sa taille
PERTE_RT = 0.6
FLUX_MONTANT_JEU = 0.06  # vide entre le montant d'un lien et les particules qui y circulent


def montant_signe(v, kind, nature):
    """Le montant tel qu'il s'ecrit : signe du sens, puis la valeur absolue.
    Un manque a gagner s'ecrit tel qu'il est donne : avec le signe moins s'il
    est dit (valeur negative), sans signe sinon."""
    import nombres
    if nature == "manque_a_gagner":
        return moins(nombres.fmt(float(v), kind))
    if nature not in SIGNE_SENS:
        return nombres.fmt(float(v), kind)
    return SIGNE_SENS[nature] + nombres.fmt(abs(float(v)), kind)


def moins(s):
    """Le vrai signe moins devant une valeur negative, pas le trait d'union."""
    return SIGNE_SENS["perte"] + s[1:] if s.startswith("-") else s


# --- Le motif d'un manque a gagner ---------------------------------------------
# Un manque a gagner est toujours reconnaissable sans sa couleur : en
# pointilles pour un trait (lien, ligne), hachure pour une surface (barre,
# case, zone). L'objet porte `motif`, que make check verifie.

HACHURE_PAS = 0.16       # ecart entre deux rayures, perpendiculairement


class Hachure(VGroup):
    """Une surface hachuree : fond leger, contour et rayures a 45 degres, le
    tout dans sa couleur. La trame est fixe dans l'image : une barre qui
    grandit (GrowBar) se redessine sans que ses rayures glissent."""

    def __init__(self, x0, x1, y0, y1, couleur, fond=0.28, rayures=1.0, contour=True, **kw):
        super().__init__(**kw)
        self.couleur, self.fond, self.rayures, self.trait = couleur, fond, rayures, contour
        self.motif = "hachures"
        self.boite = (x0, x1, y0, y1)
        self.cadrer(x0, x1, y0, y1)

    @classmethod
    def sur(cls, m, couleur, **kw):
        """La hachure qui occupe la place de `m` (un rectangle deja pose)."""
        return cls(m.get_left()[0], m.get_right()[0], m.get_bottom()[1], m.get_top()[1],
                   couleur, **kw)

    def cadrer(self, x0, x1, y0, y1, garder=False):
        """Redessine la surface sur la boite (x0, x1, y0, y1)."""
        self.cadre = (x0, x1, y0, y1)
        if not garder:
            self.boite = (x0, x1, y0, y1)
        w, h = max(x1 - x0, 1e-4), max(y1 - y0, 1e-4)
        fond = Rectangle(width=w, height=h, fill_color=self.couleur, fill_opacity=self.fond,
                         stroke_color=self.couleur, stroke_width=2.0 if self.trait else 0,
                         stroke_opacity=self.rayures)
        fond.move_to([(x0 + x1) / 2, (y0 + y1) / 2, 0])
        parts = [fond]
        pas = HACHURE_PAS * np.sqrt(2)          # le long de la verticale
        for k in range(int(np.ceil((y0 - x1) / pas)), int(np.floor((y1 - x0) / pas)) + 1):
            c = k * pas                           # rayure y = x + c
            xa, xb = max(x0, y0 - c), min(x1, y1 - c)
            if xb - xa > 0.01:
                parts.append(Line([xa, xa + c, 0], [xb, xb + c, 0], stroke_color=self.couleur,
                                  stroke_width=2.2, stroke_opacity=self.rayures))
        self.remove(*self.submobjects)
        self.add(*parts)
        return self


def disque_hachure(x, y, r, couleur):
    """Une case ronde hachuree : contour et rayures, sans fond (FillPictos
    l'allume par l'opacite du trait)."""
    parts = [Circle(radius=r, stroke_color=couleur, stroke_width=2.4).move_to([x, y, 0])]
    pas = HACHURE_PAS * 0.8
    for k in range(-int(r / pas), int(r / pas) + 1):
        d = k * pas
        demi = np.sqrt(max(r * r - d * d, 0.0))
        if demi < 0.02:
            continue
        # Perpendiculaire a la rayure (direction (1, 1)) : (-1, 1) / racine 2.
        cx, cy = x - d / np.sqrt(2), y + d / np.sqrt(2)
        e = demi / np.sqrt(2)
        parts.append(Line([cx - e, cy - e, 0], [cx + e, cy + e, 0], stroke_color=couleur,
                          stroke_width=2.0))
    g = VGroup(*parts)
    g.motif = "hachures"
    return g


def pointille(m, couleur=None, pas=0.16):
    """Le meme trait, en pointilles. Un pictogramme : chacun de ses traits
    (ses points restent des points)."""
    if m.has_points() and not isinstance(m, Dot):
        try:
            longueur = m.get_arc_length()
        except Exception:
            longueur = 2.0
        d = DashedVMobject(m, num_dashes=max(4, int(longueur / pas)), dashed_ratio=0.55)
        if couleur is not None:
            d.set_stroke(couleur)
        d.motif = "pointilles"
        return d
    g = VGroup(*[sm if isinstance(sm, Dot) else pointille(sm, couleur, pas)
                 for sm in m.submobjects])
    g.motif = "pointilles"
    return g


def a_motif(m):
    """L'objet porte-t-il le motif d'un manque a gagner ? Un groupe le porte
    quand tous ses elements le portent (les points d'un pictogramme exceptes)."""
    if getattr(m, "motif", None) in ("hachures", "pointilles"):
        return True
    if isinstance(m, DashedLine):
        return True
    enfants = [c for c in m.submobjects if not isinstance(c, Dot)]
    return bool(enfants) and all(a_motif(c) for c in enfants)


def Flux(seg, cues):
    """Des noeuds relies par des fleches, ou l'argent circule.

    Parametres du brief :
      noeuds         [{"icone": nom, "position": [x, y]}] ; position en unites
                     de scene, centre (0, 0), x de -5,5 a 5,5, y de -2,4 a 1,8.
                     Sans position : alignes de gauche a droite.
      liens          [{"de": i, "vers": j, "couleur": "CONTRIB", "intensite": 1,
                       "courbure": 0, "montant": v, "format": "euro",
                       "nature": "neutre"}] ;
                     `intensite` (1 a 3) regle le debit visible des particules,
                     `montant` (facultatif, source, R3) s'ecrit sur le lien.
                     `nature` dit le sens du lien : "neutre" (defaut), "gain"
                     (ambre, montant precede de +) ou "perte" (NEG, montant
                     precede du signe moins ; le lien part de celui qui perd,
                     et ce noeud retrecit a l'arrivee du montant). La nature
                     l'emporte sur `couleur` ; make check refuse un brief qui
                     les contredit.
                     "manque_a_gagner" est interdit sur un lien (regle du
                     15/11/2026) : ce n'est pas un mouvement d'argent. Le
                     dessin reste, pour les scripts anterieurs ; make check
                     le refuse.
      mise_en_avant  {"liens": [k, ...]} : ces liens s'affirment, les autres
                     s'estompent.
    Parties : node_k, link_k, highlight - toutes surgissent (1,5 s) sur leur
    mot. Un lien se trace de sa source a sa cible, puis l'argent y circule
    jusqu'a la fin du plan ; son montant s'ecrit des le depart du trace. Un
    lien relie deux noeuds deja poses : sinon, avertissement.
    Ancres d'overlay : noeud_k (sous le noeud), lien_k (le long du lien).
    """
    import nombres
    from pictos import picto
    sid = seg.get("id", "?")
    mb = seg["manim_brief"]
    nodes_spec = mb.get("noeuds") or []
    links_spec = mb.get("liens") or []
    if not nodes_spec:
        raise SystemExit(f"{sid} : Flux attend au moins un noeud")
    R = 0.62
    nodes, order = {}, []
    n = len(nodes_spec)
    places = [nd.get("position") or [-5.0 + 10.0 * i / max(n - 1, 1), 0.0]
              for i, nd in enumerate(nodes_spec)]
    xs_n = [float(p[0]) for p in places]
    # Colonne des encarts : si un noeud y deborde, tous se resserrent vers la
    # gauche, en proportion, le plus a gauche restant ou il est. Un schema qui
    # tient deja a gauche de la colonne n'est pas touche.
    x_max = GRAPHE_DROITE - R - 0.05
    serre = None
    if reserve_encarts(cues) and max(xs_n) > x_max and max(xs_n) > min(xs_n):
        serre = (min(xs_n), (x_max - min(xs_n)) / (max(xs_n) - min(xs_n)))
    cues.obstacles = []
    for i, nd in enumerate(nodes_spec):
        pos = places[i]
        x, y = float(pos[0]), float(pos[1])
        if serre:
            x = serre[0] + (x - serre[0]) * serre[1]
        col = _PALETTE.get(nd.get("couleur"), nd.get("couleur")) or INK_SOFT
        ring = Circle(radius=R, stroke_color=col, stroke_width=3,
                      fill_color=BG_LIFT, fill_opacity=1).move_to([x, y, 0])
        icon = picto(nd["icone"], INK, hauteur=0.58).move_to([x, y, 0])
        key = f"node_{i + 1}"
        nodes[key] = (VGroup(ring, icon), np.array([x, y, 0.0]))
        cues.partie(key, nodes[key][0])
        cues.noms[key] = f"noeud_{i + 1}"
        order.append(key)
        cues.point(f"noeud_{i + 1}", (x, y - R - 0.36))
        cues.anchor_widths[f"noeud_{i + 1}"] = 3.2
        # Ou poser le nom si la place du dessous est prise : autour du noeud.
        cues.anchor_geo[f"noeud_{i + 1}"] = ("noeud", np.array([x, y, 0.0]), R)
        cues.obstacles.append((f"node_{i + 1}", (x - R, x + R, y - R, y + R)))

    links, guides = {}, {}
    for i, ln in enumerate(links_spec):
        a, b = nodes[f"node_{int(ln['de'])}"][1], nodes[f"node_{int(ln['vers'])}"][1]
        col = _PALETTE.get(ln.get("couleur", "CONTRIB"), ln.get("couleur", CONTRIB))
        nature = ln.get("nature", "neutre")
        if nature not in NATURES:
            raise SystemExit(f"{sid} : liens[{i}].nature {nature!r} inconnue "
                             f"({', '.join(NATURES)})")
        col = COULEUR_SENS.get(nature, col)
        u = (b - a) / np.linalg.norm(b - a)
        p0, p1 = a + u * (R + 0.14), b - u * (R + 0.20)
        bend = float(ln.get("courbure", 0.0))
        path = ArcBetweenPoints(p0, p1, angle=bend) if abs(bend) > 1e-3 else Line(p0, p1)
        path.set_stroke(col, width=3.2, opacity=0.6)
        guide = path                       # le chemin de l'argent et des libelles
        if nature == "manque_a_gagner":
            path = pointille(path, col)
        guides[f"link_{i + 1}"] = guide
        tip = ArrowTriangleFilledTip(color=col, fill_opacity=0.9, length=0.24, width=0.24)
        end_dir = guide.point_from_proportion(1.0) - guide.point_from_proportion(0.97)
        tip.rotate(np.arctan2(end_dir[1], end_dir[0]) - tip.tip_angle)
        tip.move_to(guide.point_from_proportion(1.0) - tip.get_tip_point() + tip.get_center())
        k = int(ln.get("intensite", 1))
        if not 1 <= k <= 3:
            raise SystemExit(f"{sid} : liens[{i}].intensite de 1 a 3")
        dots = _particles(3 + 3 * k, 0.05 + 0.02 * k, col)
        mid = guide.point_from_proportion(0.5)
        bulge = mid - (p0 + p1) / 2
        if np.linalg.norm(bulge) > 0.05:
            # Lien courbe : montant et nom du cote exterieur de la courbure.
            normal = bulge / np.linalg.norm(bulge)
        else:
            normal = np.array([-u[1], u[0], 0.0])
            if normal[1] < 0:
                normal = -normal
        label = None
        recul = 0.0
        if ln.get("montant") is not None:
            label = txt(montant_signe(ln["montant"], ln.get("format", "euro"), nature), SZ_LABEL,
                        col, weight=SEMIBOLD).move_to(mid + normal * 0.34)
            # Le montant ne croise jamais le trajet de son lien, particules
            # comprises : sur un lien vertical ou tres penche, sa largeur le
            # ramenerait dessus. Il recule le long de la normale jusqu'a
            # laisser FLUX_MONTANT_JEU entre sa boite et les particules.
            trajet = [guide.point_from_proportion(f) for f in np.linspace(0.0, 1.0, 61)]
            rayon = 0.05 + 0.02 * k

            def libre(m):
                b = (m.get_left()[0], m.get_right()[0], m.get_bottom()[1], m.get_top()[1])
                return min(dist_boite(b, q) for q in trajet) >= rayon + FLUX_MONTANT_JEU - 1e-6

            while not libre(label) and recul < 1.2:
                recul += 0.02
                label.move_to(mid + normal * (0.34 + recul))
            cues.montants.append((f"montant du lien {i + 1} « {label.text} »", label, trajet,
                                  rayon))
        key = f"link_{i + 1}"
        links[key] = (path, tip, dots, label, k, (int(ln["de"]), int(ln["vers"])))
        cues.partie(key, path, tip, label)
        order.append(key)
        if nature != "neutre":
            cues.sens.append({"nom": key, "nature": nature, "objets": [path, tip, dots],
                              "montant": label,
                              "motif": [path] if nature == "manque_a_gagner" else []})
        cues.point(f"lien_{i + 1}", mid + normal * ((0.80 + recul) if label is not None else 0.42))
        cues.anchor_colors[f"lien_{i + 1}"] = col
        cues.anchor_widths[f"lien_{i + 1}"] = 3.0
        # ... ou de l'autre cote du lien, a distance de son trace.
        cues.anchor_geo[f"lien_{i + 1}"] = ("lien", mid, normal, label is not None)
        if label is not None:
            cues.obstacles.append((f"montant du lien {i + 1}",
                                   (label.get_left()[0], label.get_right()[0],
                                    label.get_bottom()[1], label.get_top()[1])))
        for f in np.linspace(0.1, 0.9, 9):
            q = guide.point_from_proportion(float(f))
            cues.obstacles.append((f"link_{i + 1}", (q[0] - 0.06, q[0] + 0.06,
                                                     q[1] - 0.06, q[1] + 0.06)))

    extras = ["highlight"] if mb.get("mise_en_avant") else []
    rev = Reveal(seg, cues, order, extras=extras, t0=1.6, rt=PUNCTUAL_MAX, margin=0.6)
    _warn_unnamed(sid, order, rev)
    times = _named_times(order, rev)
    for k in order:
        rev.default(k, times[k])
    cues.meta["frame_end"] = 0.0
    cues.meta["first_data"] = min(times.values()) if times else None

    t_hl, focus = None, set()
    if extras:
        rev.default("highlight", rev.last + 0.4)
        t_hl = rev.t("highlight")
        focus = {f"link_{int(k)}" for k in mb["mise_en_avant"]["liens"]}

    pertes = {}        # noeud -> (taille atteinte, fin de son dernier retrecissement)
    for k in order:
        if k in nodes:
            rev.at(k, FadeIn(nodes[k][0], scale=0.7), rt=PUNCTUAL_MAX)
            continue
        path, tip, dots, label, inten, ends = links[k]
        rt = rev.run_time(k, PUNCTUAL_MAX)
        t0 = rev.t(k)
        late = [f"node_{e}" for e in ends if rev.t(f"node_{e}") > t0 + 1e-6]
        if late:
            print(f"[ATTENTION] {sid} : {k} part a {t0:.2f} s, avant {', '.join(late)} : "
                  f"un lien relie deux noeuds deja a l'ecran", file=sys.stderr, flush=True)
        rev.at(k, Create(path), FadeIn(tip), rt=PUNCTUAL_MAX)
        if label is not None:
            # L'information au mot : le montant s'ecrit quand la fleche part,
            # pas quand elle arrive.
            cues.at(t0, FadeIn(label, scale=0.6), rt=LABEL_RT)
        if links_spec[int(k.split("_")[1]) - 1].get("nature") == "perte":
            # Celui qui perd retrecit quand le montant est ecrit - et jamais
            # pendant qu'il surgit lui-meme, ni pendant un autre retrecissement.
            nk = f"node_{ends[0]}"
            taille, libre = pertes.get(nk, (1.0, rev.t(nk) + rev.run_time(nk, PUNCTUAL_MAX)))
            cible = max(taille * PERTE_RETRECIT, PERTE_PLANCHER)
            quand = max(t0 + (LABEL_RT if label is not None else 0.0), libre)
            if cible < taille - 1e-6 and quand < cues.dur:
                node = nodes[nk][0]
                cues.at(quand, Restyle(node, node.copy().scale(cible)), rt=PERTE_RT)
                pertes[nk] = (cible, quand + PERTE_RT)
        level = None
        if t_hl is not None and k not in focus:
            level = _schedule([(t_hl, 1.0), (t_hl + PUNCTUAL_MAX, 0.25)])
        start = t0 + rt
        if start < cues.dur:
            guide = guides[k]
            fn = lambda p, guide=guide: guide.point_from_proportion(p)
            length = guide.get_arc_length() if hasattr(guide, "get_arc_length") else 4.0
            cues.at(start, Courant(dots, fn, start, 1.5 / max(length, 1.0), level=level),
                    rt=max(cues.dur - start, MIN_RT))

    if t_hl is not None:
        anims = []
        for k, (path, tip, dots, label, inten, _) in links.items():
            if rev.t(k) >= t_hl:
                continue
            if k in focus:
                anims.append(Restyle(path, path.copy().set_stroke(width=5.2, opacity=0.95)))
            else:
                anims += [_dim_to(path, 0.18), _dim_to(tip, 0.25)]
                if label is not None:
                    # Un lien estompe estompe aussi son montant, comme sa
                    # pointe et son argent : un chiffre reste a pleine
                    # lumiere se lirait comme celui du lien mis en avant.
                    anims.append(_dim_to(label, 0.25))
        rev.at("highlight", *anims, rt=PUNCTUAL_MAX)
    return VGroup(*[v[0] for v in nodes.values()], *[VGroup(p, t) for p, t, *_ in links.values()])


# =============================================================================
# Erosion  -  un capital qui fond (essai : video/outils/essais/erosion.json)
# Parties : capital (trace), perte_k (trace), reste (etiquette), cumul (surgit)
# =============================================================================

EROSION_H = 4.0          # hauteur de la colonne du capital entier
EROSION_Y0 = -2.45       # sa base
EROSION_RT = 1.8         # une tranche seule se detache en 1,8 s au plus
EROSION_TRANCHE = 0.7    # annee par annee : duree du geste de chaque tranche
EROSION_FANTOME = 0.5    # opacite de la tranche perdue, une fois posee
EROSION_PERTES_MAX = 6
EROSION_PAS = 0.5        # ecart vertical minimal entre deux montants de perte


class Niveau(Animation):
    """La colonne suit sa hauteur `h(t)`, base fixe ; t en secondes du plan."""

    def __init__(self, rect, h, t0, **kw):
        self.h, self.t0 = h, float(t0)
        self.base = rect.get_edge_center(DOWN).copy()
        super().__init__(rect, rate_func=linear, introducer=True, **kw)

    def interpolate_mobject(self, alpha):
        m = self.mobject
        m.become(self.starting_mobject)
        m.stretch_to_fit_height(max(self.h(self.t0 + alpha * self.run_time), 1e-4))
        m.move_to(self.base, aligned_edge=DOWN)


class Compteur(Animation):
    """Un nombre qui defile : `valeur(t)` s'ecrit a chaque image a la place
    `centre(t)`. L'objet tel qu'il est construit porte la valeur finale, a sa
    place finale : c'est lui que juge make check."""

    def __init__(self, label, valeur, centre, ecrire, dessiner, t0, **kw):
        self.valeur, self.centre, self.t0 = valeur, centre, float(t0)
        # `ecrire(v)` rend le texte de la valeur v, `dessiner(texte)` son objet.
        # L'objet final est garde tel quel : la derniere image, c'est lui.
        self.ecrire, self.dessiner = ecrire, dessiner
        self._vus = {label.text: label.copy()}
        super().__init__(label, rate_func=linear, introducer=True, **kw)

    def interpolate_mobject(self, alpha):
        t = self.t0 + alpha * self.run_time
        s = self.ecrire(self.valeur(t))
        if s not in self._vus:
            self._vus[s] = self.dessiner(s)
        self.mobject.become(self._vus[s])
        self.mobject.move_to(self.centre(t))


class Detache(Animation):
    """Une tranche quitte le haut de la colonne : elle vire a la couleur de la
    perte, glisse sur le cote, puis s'estompe a moitie et reste en fantome.
    L'objet tel qu'il est construit est le fantome, a sa place finale."""

    def __init__(self, tranche, x_depart, couleur_depart, **kw):
        self.x0, self.c0 = float(x_depart), couleur_depart
        self.x1 = float(tranche.get_center()[0])
        super().__init__(tranche, rate_func=linear, introducer=True, **kw)

    def interpolate_mobject(self, alpha):
        m = self.mobject
        m.become(self.starting_mobject)
        vire = rate_functions.smooth(float(np.clip(alpha / 0.30, 0, 1)))
        glisse = rate_functions.smooth(float(np.clip((alpha - 0.30) / 0.50, 0, 1)))
        fond = float(np.clip((alpha - 0.80) / 0.20, 0, 1))
        m.set_fill(interpolate_color(ManimColor(self.c0), ManimColor(NEG), vire),
                   opacity=1.0 - (1.0 - EROSION_FANTOME) * fond)
        m.set_x(self.x0 + (self.x1 - self.x0) * glisse)


def Erosion(seg, cues):
    """Un capital qui fond : ce que des frais, l'inflation, l'impot ou une
    moins-value retirent a une somme.

    Parametres du brief :
      capital   la somme de depart (sourcee, R3)
      format    son ecriture : "euro" (defaut), "nombre", "pct"
      couleur   celle de la colonne : "CONTRIB" (defaut), "INTEREST", "TEAL" ;
                jamais NEG, reserve a ce qui est perdu
      pertes    [{"montant": v, "format": "pct", "reste": r, "annees": n}],
                6 au plus. `montant` s'ecrit precede du signe moins ; `reste`
                est ce qu'il reste apres cette perte (source, R3 : le moteur
                ne calcule rien) et regle la hauteur de la tranche ; `annees`
                (defaut 1) detache la tranche annee apres annee.
      cumul     {"montant": v, "format": "euro"} : le total perdu, ecrit a
                cote d'une accolade qui embrasse les tranches perdues.
    Parties : capital (la colonne monte et atteint sa hauteur sur son mot),
    perte_k (la tranche se detache a partir de son mot, 6 s au plus ; son
    montant s'ecrit sur le mot), reste (etiquette : la valeur restante
    s'affirme), cumul (surgit).
    Ancres d'overlay : capital (sous la colonne), perte_k (a droite du
    montant), cumul (sous le total).
    """
    import nombres
    sid = seg.get("id", "?")
    mb = seg["manim_brief"]
    if mb.get("capital") is None or not mb.get("pertes"):
        raise SystemExit(f"{sid} : Erosion attend `capital` et au moins une entree de `pertes`")
    capital = float(mb["capital"])
    kind = mb.get("format", "euro")
    pertes = mb["pertes"]
    if capital <= 0:
        raise SystemExit(f"{sid} : Erosion, `capital` doit etre positif")
    if len(pertes) > EROSION_PERTES_MAX:
        raise SystemExit(f"{sid} : Erosion, {len(pertes)} pertes ({EROSION_PERTES_MAX} au plus)")
    col = _PALETTE.get(mb.get("couleur", "CONTRIB"), mb.get("couleur", CONTRIB))
    if ManimColor(col) == ManimColor(NEG):
        raise SystemExit(f"{sid} : Erosion, la colonne du capital ne se trace pas en NEG, "
                         f"reserve a ce qui est perdu")
    restes, prev = [], capital
    for i, p in enumerate(pertes):
        if p.get("reste") is None or p.get("montant") is None:
            raise SystemExit(f"{sid} : pertes[{i}] attend `montant` et `reste` (ce qu'il reste "
                             f"apres cette perte, source : le moteur ne calcule rien)")
        r = float(p["reste"])
        if not 0 <= r < prev:
            raise SystemExit(f"{sid} : pertes[{i}].reste = {r:g} doit etre inferieur a ce qui "
                             f"precede ({prev:g}) et positif")
        if int(p.get("annees", 1)) < 1:
            raise SystemExit(f"{sid} : pertes[{i}].annees d'au moins 1")
        restes.append(r)
        prev = r

    # --- geometrie, de gauche a droite : colonne, fantomes, montants, noms,
    # accolade et total. Le tout est centre dans la place libre.
    reserve = reserve_encarts(cues)
    noms = any(re.fullmatch(r"perte_\d+", a) for a in cues.anchors)
    W = 1.5 if reserve else 2.0
    large_nom = 1.6 if reserve else 2.4
    labels = [txt(montant_signe(p["montant"], p.get("format", kind), "perte"), SZ_BODY, NEG,
                  weight=SEMIBOLD) for p in pertes]
    total = None
    if mb.get("cumul"):
        cu = mb["cumul"]
        if cu.get("montant") is None:
            raise SystemExit(f"{sid} : Erosion, `cumul` attend `montant` (source, R3)")
        total = txt(montant_signe(cu["montant"], cu.get("format", kind), "perte"), SZ_TITLE,
                    NEG, weight=SEMIBOLD)
    w_lab = max(l.width for l in labels)
    ecrire = lambda v: nombres.fmt(v, kind, 0 if kind == "euro" else None)

    def ecrire_vers(fin):
        """Une valeur qui defile s'ecrit avec les decimales de la valeur ou
        elle arrive (decision d'Alexandre du 16/12/2026, EP003 S22 : pas de
        « 34,50 » en montant vers « 1 000 »)."""
        d = 0 if kind == "euro" else nombres._auto(float(fin))
        return lambda v: nombres.fmt(round(float(v), d), kind, d)
    dessiner = lambda s: txt(s, SZ_TITLE, INK, weight=SEMIBOLD)
    # La valeur restante s'ecrit au-dessus de la colonne, a hauteur des
    # tranches perdues : celles-ci se posent assez loin pour ne pas la toucher,
    # meme affirmee (x 1,3).
    w_val = max(dessiner(ecrire(capital)).width, dessiner(ecrire(restes[-1])).width) * 1.3
    x_fant = W + max(0.45, (w_val - W) / 2 + 0.25)     # centres, colonne en x = 0
    x_lab = x_fant + W / 2 + 0.30           # bord gauche des montants
    xg, xd = X_LEFT + 0.3, (GRAPHE_DROITE if reserve else X_RIGHT - 0.3)
    nom_cumul = total is not None and "cumul" in cues.anchors

    def disposition(dessous, ln):
        """(x de l'accolade, bord droit du dessin, bord droit avec le nom du
        total), colonne en x = 0. `dessous` : les noms des pertes sous leur
        montant plutot qu'a sa droite."""
        if dessous:
            xa = x_lab + max(w_lab, ln) + 0.25 + 0.14
        else:
            xa = x_lab + w_lab + 0.25 + (ln + 0.25 if noms else 0.0) + 0.14
        dr = xa + 0.2 + total.width if total is not None else xa - 0.14 - 0.25
        dm = dr
        if nom_cumul:
            nom = max(total.width + 0.6, 2.0)
            # Centre sous le total, ou, a l'etroit, depuis son bord gauche.
            dm = max(dr, xa + 0.2 + (nom if dessous else total.width / 2 + nom / 2))
        return xa, dr, dm

    # Faute de place (encarts presents), les noms des pertes passent sous leur
    # montant, puis se resserrent : le dessin ne deborde jamais sur la colonne
    # des encarts. Un plan qui tient deja n'est pas touche.
    noms_dessous = False
    x_acc, droite, droite_max = disposition(False, large_nom)
    if reserve and noms and droite_max + W / 2 > xd - xg:
        noms_dessous = True
        x_acc, droite, droite_max = disposition(True, large_nom)
        if droite_max + W / 2 > xd - xg:
            large_nom = max(1.0, large_nom - (droite_max + W / 2 - (xd - xg)))
            x_acc, droite, droite_max = disposition(True, large_nom)
    dx = max((xg + xd) / 2 - (droite - W / 2) / 2, xg + W / 2)
    if reserve:
        # La colonne des encarts : le dessin, nom du total compris, s'arrete
        # avant elle. Sans encart, rien a proteger, la mise en page d'avant.
        dx = max(min(dx, xd - droite_max), xg + W / 2)
    pas_lab = 1.25 if noms_dessous else EROSION_PAS     # nom sur deux lignes sous le montant
    # A l'etroit, les noms des pertes et du total passent sur deux lignes
    # plutot que de retrecir ; celui du capital, sous la colonne, reste sur
    # une ligne (la source est juste dessous). Avec de la place, rien ne change.
    if noms_dessous:
        cues.meta["noms_sur_deux_lignes"] = ({f"perte_{k + 1}" for k in range(len(pertes))}
                                             | {"cumul"})
    y0, H = EROSION_Y0, EROSION_H

    def haut(v):
        return H * v / capital

    colonne = Rectangle(width=W, height=H, fill_color=col, fill_opacity=1, stroke_width=0)
    colonne.move_to([dx, y0, 0], aligned_edge=DOWN)
    valeur = dessiner(ecrire(restes[-1]))
    valeur.move_to([dx, y0 + haut(restes[-1]) + 0.36, 0])
    centre_valeur = lambda v: np.array([dx, y0 + haut(v) + 0.36, 0.0])
    cues.point("capital", (dx, y0 - 0.40))
    cues.partie("capital", colonne, valeur)
    cues.anchor_align["capital"] = ORIGIN
    cues.anchor_widths["capital"] = W + 1.4

    # Tranches : celles de la perte k vont de restes[k] a ce qui precedait.
    groupes, y_lab = [], None
    for k, p in enumerate(pertes):
        avant, apres = (capital if k == 0 else restes[k - 1]), restes[k]
        n = int(p.get("annees", 1))
        if n > 1 and apres > 0:
            bornes = [avant * (apres / avant) ** (j / n) for j in range(n + 1)]
        else:
            bornes = [avant + (apres - avant) * j / n for j in range(n + 1)]
        tranches = VGroup()
        for j in range(n):
            r = Rectangle(width=W, height=max(haut(bornes[j] - bornes[j + 1]), 1e-4),
                          fill_color=NEG, fill_opacity=EROSION_FANTOME, stroke_width=0)
            r.move_to([dx + x_fant, y0 + haut(bornes[j + 1]), 0], aligned_edge=DOWN)
            tranches.add(r)
        milieu = y0 + haut((avant + apres) / 2)
        # Les montants ne se chevauchent pas : chacun a hauteur de sa tranche,
        # ou juste sous le precedent, relie alors a sa tranche par un trait.
        lab = labels[k]
        if y_lab is None:
            y = milieu
        else:
            # Pas minimal, et jamais moins que la marge de make check
            # (MARGE_ENCART) entre les boites reelles des deux montants, dans
            # leur police (05/12/2026 : avec Inter, plus haute que Segoe UI,
            # « −150 € » serrait « −450 € », essai_erosion_trois_pertes). Un
            # plan qui tenait deja la marge ne bouge pas.
            prec = labels[k - 1]
            ecart = max(pas_lab, prec.height / 2 + lab.height / 2 + MARGE_ENCART + 0.01)
            y = min(milieu, y_lab - ecart)
        y_lab = y
        lab.move_to([dx + x_lab, y, 0], aligned_edge=LEFT)
        rappel = None
        if abs(y - milieu) > 0.12:
            rappel = Line([dx + x_fant + W / 2 + 0.04, milieu, 0], [dx + x_lab - 0.06, y, 0],
                          stroke_color=NEG, stroke_width=1.6)
        groupes.append((tranches, bornes, lab, rappel, n))
        cues.partie(f"perte_{k + 1}", tranches, lab, rappel)
        cues.point(f"perte_{k + 1}", (dx + x_lab, y - 0.45) if noms_dessous
                   else (dx + x_lab + lab.width + 0.25, y))
        cues.anchor_align[f"perte_{k + 1}"] = LEFT
        cues.anchor_widths[f"perte_{k + 1}"] = large_nom
        cues.sens.append({"nom": f"perte_{k + 1}", "nature": "perte", "montant": lab,
                          "objets": [tranches] + ([rappel] if rappel is not None else [])})

    accolade = None
    if total is not None:
        bas = min(y0 + haut(restes[-1]), labels[-1].get_bottom()[1] - 0.05)
        sommet = max(y0 + H, labels[0].get_top()[1] + 0.05)
        bx = dx + x_acc
        kw = dict(stroke_color=NEG, stroke_width=2.6)
        accolade = VGroup(Line([bx, bas, 0], [bx, sommet, 0], **kw),
                          Line([bx - 0.14, bas, 0], [bx, bas, 0], **kw),
                          Line([bx - 0.14, sommet, 0], [bx, sommet, 0], **kw))
        total.move_to([bx + 0.2, (bas + sommet) / 2, 0], aligned_edge=LEFT)
        cues.partie("cumul", accolade, total)
        cues.point("cumul", (total.get_center()[0], total.get_bottom()[1] - 0.32))
        cues.anchor_align["cumul"] = ORIGIN
        if noms_dessous:
            # A l'etroit : le nom part du bord gauche du total, sans deborder
            # sur l'accolade.
            cues.point("cumul", (total.get_left()[0], total.get_bottom()[1] - 0.32))
            cues.anchor_align["cumul"] = LEFT
        cues.anchor_widths["cumul"] = max(total.width + 0.6, 2.0)
        cues.sens.append({"nom": "cumul", "nature": "perte", "objets": [accolade],
                          "montant": total})

    # --- calendrier ----------------------------------------------------------
    order = ["capital"] + [f"perte_{k + 1}" for k in range(len(pertes))]
    extras = ["reste"] + (["cumul"] if total is not None else [])
    rev = Reveal(seg, cues, order, extras=extras, t0=1.6, rt=EROSION_RT, margin=0.6)
    _warn_unnamed(sid, order, rev)
    times = _named_times(order, rev)
    for k in order:
        rev.default(k, times[k])

    # Le capital : la colonne monte et atteint sa hauteur sur son mot ; sa
    # valeur defile avec elle.
    t_cap = rev.t("capital")
    debut = max(t_cap - CONTINUOUS_MAX, min(0.3, t_cap))
    if t_cap - debut < BAR_MIN_GROW:
        debut, t_cap = t_cap, t_cap + BAR_MIN_GROW
    monte = lambda t: capital * rate_functions.smooth(float(np.clip((t - debut) / (t_cap - debut),
                                                                     0, 1)))
    cues.at(debut, Niveau(colonne, lambda t: haut(monte(t)), debut),
            Compteur(valeur, monte, lambda t: centre_valeur(monte(t)), ecrire_vers(capital),
                     dessiner, debut),
            rt=t_cap - debut)
    cues.meta["frame_end"] = 0.0
    cues.meta["first_data"] = debut

    libre = t_cap
    for k, (tranches, bornes, lab, rappel, n) in enumerate(groupes):
        key = f"perte_{k + 1}"
        t0 = max(rev.t(key), libre)
        if rev.t(key) < libre - 1e-6:
            print(f"[ATTENTION] {sid} : {key} demande a {rev.t(key):.2f} s alors que ce qui "
                  f"precede finit a {libre:.2f} s : la tranche part a {libre:.2f} s",
                  file=sys.stderr, flush=True)
        rt = rev.run_time(key, CONTINUOUS_MAX if n > 1 else EROSION_RT)
        rt = max(min(rt, cues.dur - t0), MIN_RT)
        geste = min(rt, EROSION_TRANCHE) if n > 1 else rt
        pas = (rt - geste) / (n - 1) if n > 1 else 0.0
        departs = [t0 + j * pas for j in range(n)]
        # L'information au mot : le montant s'ecrit quand la tranche part.
        cues.at(t0, FadeIn(lab, scale=0.6), *([Create(rappel)] if rappel is not None else []),
                rt=LABEL_RT)
        for j, r in enumerate(tranches):
            cues.at(departs[j], Detache(r, dx, col), rt=geste)

        # La colonne cede chaque tranche une image apres son depart : aucun
        # jour entre les deux. La valeur, elle, defile en continu.
        def niveau(t, bornes=bornes, departs=departs):
            partis = sum(1 for d in departs if t >= d + 1.5 / 30)
            return haut(bornes[partis])

        fin_compte = t0 + (rt - 0.7 * geste if n > 1 else rt)
        # Une tranche seule : la valeur ne descend qu'une fois la tranche
        # partie sur le cote (fin du glissement, 80 % du geste), sinon elle
        # passerait sur elle. Annee par annee, les tranches sont fines et
        # partent une a une : la valeur descend en continu.
        debut_compte = t0 if n > 1 else t0 + 0.8 * rt

        def reste_a(t, bornes=bornes, t0=debut_compte, fin=fin_compte, n=n):
            u = float(np.clip((t - t0) / max(fin - t0, 1e-6), 0, 1))
            a, b = bornes[0], bornes[-1]
            return a * (b / a) ** u if (n > 1 and b > 0) else a + (b - a) * u

        cues.at(t0, Niveau(colonne, niveau, t0),
                Compteur(valeur, reste_a, lambda t, f=reste_a: centre_valeur(f(t)),
                         ecrire_vers(bornes[-1]), dessiner, t0),
                rt=rt)
        libre = t0 + rt

    if "reste" in rev.fixed:
        t_r = rev.t("reste")
        if t_r < libre - 1e-6:
            print(f"[ATTENTION] {sid} : reste a {t_r:.2f} s, avant la fin de la derniere perte "
                  f"({libre:.2f} s) : la valeur restante s'affirme a {libre:.2f} s",
                  file=sys.stderr, flush=True)
            t_r = libre
        if t_r < cues.dur:
            grand = valeur.copy().scale(1.3)
            grand.move_to(valeur.get_bottom(), aligned_edge=DOWN)
            trait = Line(grand.get_corner(DL) + DOWN * 0.08, grand.get_corner(DR) + DOWN * 0.08,
                         stroke_color=col, stroke_width=3)
            cues.at(t_r, Restyle(valeur, grand), Create(trait), rt=LABEL_RT)
    if total is not None:
        rev.default("cumul", libre + 0.3)
        t_c = max(rev.t("cumul"), 0.0)
        if t_c < cues.dur:
            cues.at(t_c, Create(accolade[0]), Create(accolade[1]), Create(accolade[2]),
                    FadeIn(total, shift=RIGHT * 0.15),
                    rt=max(min(rev.run_time("cumul", PUNCTUAL_MAX), cues.dur - t_c), MIN_RT))
    return VGroup(colonne, valeur, *[g[0] for g in groupes], *labels)


# =============================================================================
# Cascade  -  du brut au net (essai : video/outils/essais/cascade.json)
# Parties : depart, marche_k, arrivee - des barres, montees « v3-phrase »
# =============================================================================

CASCADE_MARCHES_MAX = 6
CASCADE_PAS_MAX = 2.6    # entraxe maximal de deux colonnes


def Cascade(seg, cues):
    """Graphique en cascade : un resultat decompose en etapes successives,
    du brut au net.

    Parametres du brief :
      depart    la valeur de depart (le brut), sourcee
      marches   [{"montant": v, "nature": "perte" | "gain"}], 6 au plus, une
                par etape que la voix nomme (R9) ; `montant` positif, le
                moteur ecrit le signe et choisit la couleur (R10)
      arrivee   la valeur d'arrivee (le net), sourcee : le moteur ne la
                calcule pas (R3), il verifie seulement qu'elle est bien celle
                ou menent les marches
      format    ecriture des valeurs : "pct", "euro", "nombre"   OBLIGATOIRE
      couleur   celle de la barre de depart : "INTEREST" (defaut : un
                rendement, un gain), "CONTRIB" (une somme versee), "TEAL"
    Parties : depart, marche_1..n, arrivee. Chacune est une barre : elle
    monte (ou descend, pour une perte) depuis le niveau precedent et atteint
    sa valeur sur son mot, ou sa valeur s'ecrit ; regle des barres v3-phrase.
    Ancres d'overlay : depart, marche_k, arrivee (le nom, sous la colonne) ;
    source_g (la source, sous le nom ; g = 1 pour le depart, k + 1 pour la
    marche k, n + 2 pour l'arrivee).
    """
    import nombres
    sid = seg.get("id", "?")
    mb = seg["manim_brief"]
    for cle in ("depart", "marches", "arrivee", "format"):
        if mb.get(cle) is None or mb.get(cle) == []:
            raise SystemExit(f"{sid} : Cascade attend `{cle}` (depart, marches, arrivee, format)")
    kind = mb["format"]
    depart, arrivee = float(mb["depart"]), float(mb["arrivee"])
    marches = mb["marches"]
    if len(marches) > CASCADE_MARCHES_MAX:
        raise SystemExit(f"{sid} : Cascade, {len(marches)} marches ({CASCADE_MARCHES_MAX} au plus)")
    niveaux = [depart]
    for i, m in enumerate(marches):
        if m.get("nature") not in ("perte", "gain", "manque_a_gagner") \
                or m.get("montant") is None:
            raise SystemExit(f"{sid} : marches[{i}] attend `montant` et `nature` "
                             f"(\"perte\", \"gain\" ou \"manque_a_gagner\")")
        v = abs(float(m["montant"]))
        niveaux.append(niveaux[-1] + (v if m["nature"] == "gain" else -v))
    # R3 : l'arrivee est donnee, pas calculee. On verifie seulement que le
    # dessin et le chiffre disent la meme chose.
    tol = max(0.011, 0.001 * max(abs(x) for x in niveaux))
    if abs(niveaux[-1] - arrivee) > tol:
        raise SystemExit(f"{sid} : Cascade, les marches menent a {niveaux[-1]:g} et `arrivee` "
                         f"vaut {arrivee:g} : corrige les valeurs dans les sources")
    col0 = _PALETTE.get(mb.get("couleur", "INTEREST"), mb.get("couleur", INTEREST))
    if ManimColor(col0) == ManimColor(NEG) and depart >= 0:
        raise SystemExit(f"{sid} : Cascade, la barre de depart ne se trace pas en NEG, "
                         f"reserve a ce qui est perdu")
    col_fin = NEG if arrivee < 0 else col0

    # --- geometrie -------------------------------------------------------
    n = len(marches) + 2
    gauche = X_LEFT + 0.5
    droite = GRAPHE_DROITE if reserve_encarts(cues) else X_RIGHT - 0.5
    pas = min((droite - gauche) / n, CASCADE_PAS_MAX)
    x0 = (gauche + droite) / 2 - pas * (n - 1) / 2
    bw = 0.62 * pas
    ylo, yhi = min(niveaux + [arrivee, 0.0]), max(niveaux + [arrivee, 0.0])
    negatif = ylo < 0
    haut, bas = 1.75, (-1.05 if negatif else -1.55)
    fr = Frame(0, 1, ylo, yhi, w=1.0, h=haut - bas, center=[0, (haut + bas) / 2, 0])
    base = Line([x0 - pas / 2, fr.py(0), 0], [x0 + pas * (n - 0.5), fr.py(0), 0],
                stroke_color=RULE, stroke_width=2.4)

    def colonne(g, a, b, couleur, hachure=False):
        """La barre de la colonne g, du niveau a au niveau b (elle part de a)."""
        r = Rectangle(width=bw, height=max(abs(fr.wy(b - a)), 0.006), fill_color=couleur,
                      fill_opacity=0.92, stroke_width=0)
        r.move_to([x0 + g * pas, fr.py(a), 0], aligned_edge=DOWN if b >= a else UP)
        if hachure:
            r = Hachure.sur(r, couleur)
        return r, (DOWN if b >= a else UP)

    bars, order, liaisons = {}, [], {}
    y_nom = fr.py(ylo) - (0.62 if negatif else 0.20)

    def poser(key, g, rect, edge, lab, sous=False):
        if sous:
            lab.next_to(rect, DOWN, buff=0.14)
        else:
            lab.next_to(rect, UP, buff=0.14)
        bars[key] = (rect, lab, edge)
        cues.partie(key, rect, lab)
        order.append(key)
        cues.etiquette(lab, (rect.get_left()[0], rect.get_right()[0],
                             rect.get_bottom()[1], rect.get_top()[1]), key, key)
        cues.point(key, (x0 + g * pas, y_nom))
        cues.anchor_align[key] = UP
        cues.anchor_widths[key] = pas - 0.2
        cues.point(f"source_{g + 1}", (x0 + g * pas, y_nom - 0.50))
        cues.anchor_widths[f"source_{g + 1}"] = pas - 0.2

    def liaison(g, niveau):
        """Fin trait pointille, du bord de la colonne g - 1 a celui de la g."""
        return DashedLine([x0 + (g - 1) * pas + bw / 2, fr.py(niveau), 0],
                          [x0 + g * pas - bw / 2, fr.py(niveau), 0], dash_length=0.07,
                          stroke_color=INK_SOFT, stroke_width=1.6)

    rect, edge = colonne(0, 0.0, depart, col0)
    poser("depart", 0, rect, edge, txt(nombres.fmt(depart, kind), SZ_BODY, INK, weight=SEMIBOLD),
          sous=depart < 0)
    for i, m in enumerate(marches):
        key = f"marche_{i + 1}"
        couleur = COULEUR_SENS[m["nature"]]
        manque = m["nature"] == "manque_a_gagner"
        rect, edge = colonne(i + 1, niveaux[i], niveaux[i + 1], couleur, hachure=manque)
        lab = txt(montant_signe(m["montant"], m.get("format", kind), m["nature"]), SZ_BODY,
                  couleur, weight=SEMIBOLD)
        poser(key, i + 1, rect, edge, lab)
        liaisons[key] = liaison(i + 1, niveaux[i])
        cues.sens.append({"nom": key, "nature": m["nature"], "objets": [rect], "montant": lab,
                          "motif": [rect] if manque else []})
    rect, edge = colonne(n - 1, 0.0, arrivee, col_fin)
    if arrivee < 0:
        lab = txt(montant_signe(arrivee, kind, "perte"), SZ_TITLE, NEG, weight=SEMIBOLD)
        cues.sens.append({"nom": "arrivee", "nature": "perte", "objets": [rect], "montant": lab})
    else:
        lab = txt(nombres.fmt(arrivee, kind), SZ_TITLE, INK, weight=SEMIBOLD)
    poser("arrivee", n - 1, rect, edge, lab, sous=arrivee < 0)
    liaisons["arrivee"] = liaison(n - 1, arrivee)

    # --- calendrier : celui des barres (BARS_RULE) --------------------------
    rev = Reveal(seg, cues, order, t0=1.6, rt=PUNCTUAL_MAX, margin=0.6)
    _warn_unnamed(sid, order, rev)
    times = _named_times(order, rev)
    tracks = {k: [(1.0, times[k])] for k in order}
    frame_end = _frame_end(tracks)
    _build_frame(cues, base, [], [], frame_end)
    cues.meta["frame_end"] = frame_end
    elements = seg.get("_elements") or {}
    decl = {elements.get(r["element"], r["element"]): r.get("declencheur")
            for r in mb.get("revelations") or []}
    runs, first_motion, surges = _bars_after_voice(sid, seg.get("_voix"), order, times,
                                                   frame_end, decl)
    cues.meta["first_data"] = first_motion
    grown = {}
    for g, k in enumerate(order):
        rect, lab, edge = bars[k]
        t0, t1 = runs[k][0][0][0], runs[k][0][-1][0]
        cues.at(t0, GrowBar(rect, edge), rt=t1 - t0)
        if k in liaisons:
            # Le trait part du niveau precedent quand la marche se met en route.
            cues.at(t0, Create(liaisons[k]), rt=min(LABEL_RT, t1 - t0))
        arrive = t0 if k in surges else t1
        rev.times[k] = arrive
        cues.at(arrive, FadeIn(lab, scale=0.6), rt=LABEL_RT)
        grown[k] = t1
        cues.anchor_times[f"source_{g + 1}"] = t1
        cues.anchor_times[k] = t0

    # Attente de plus de 4 s entre deux marches : celle dont la voix parle
    # encore est encadree au milieu de l'attente, comme une barre (voir Bars).
    mises = []
    for g, (prev, k) in enumerate(zip(order, order[1:])):
        s_k = runs[k][0][0][0]
        fin = rev.times[prev] + max(LABEL_RT, SOURCE_RT if f"source_{g + 1}" in cues.anchors
                                    else 0.0)
        if s_k - fin <= MAX_STILL_BARS:
            continue
        c = _mot_proche(seg.get("_voix"), (fin + s_k) / 2, fin + GAP, s_k - MIN_RT - GAP)
        arrivees = [o for o in order if grown.get(o, 1e9) <= c]
        if prev not in arrivees:
            continue
        box = SurroundingRectangle(VGroup(*bars[prev][:2]), color=INK, buff=0.08,
                                   stroke_width=2.6, corner_radius=0.05)
        autres = [m for o in arrivees if o != prev for m in bars[o][:2]]
        retour = [Restyle(m, m.copy()) for m in autres]
        cues.at(c, Create(box), *[_dim_to(m, 0.32) for m in autres],
                rt=min(PUNCTUAL_MAX, s_k - c - GAP))
        cues.at(s_k, FadeOut(box, introducer=True), *retour, rt=0.4)
        mises.append((prev, round(c, 2), round(s_k, 2)))
    cues.meta["mises_en_avant"] = mises
    cues.meta["noms_meme_taille"] = True
    return VGroup(*[VGroup(bars[k][0], bars[k][1]) for k in order], *liaisons.values())


# =============================================================================
# Grille  -  « x fois sur 10 » (essai : video/outils/essais/grille.json)
# Parties : groupe_k (la vague, surgit), valeur_k (etiquette)
# =============================================================================

GRILLE_FORMES = {10: (2, 5), 20: (4, 5), 100: (10, 10)}    # taille -> (lignes, colonnes)
GRILLE_PAS = {10: 1.25, 20: 0.95, 100: 0.38}               # entraxe des cases
GRILLE_COULEURS = {"gain": INTEREST, "perte": NEG, "manque_a_gagner": MANQUE, "neutre": TEAL}
GRILLE_PICTO_LARGE = 0.78   # largeur maximale d'un pictogramme, en part du pas
GRILLE_ETEINT = 0.22     # opacite d'une case eteinte (gris de la charte)


def Grille(seg, cues):
    """Une frequence rendue visible : sur une grille de 10, 20 ou 100 cases,
    celles du cas decrit s'allument une a une.

    Parametres du brief :
      taille    10, 20 ou 100 cases par grille                  OBLIGATOIRE
      groupes   [{"cases": n, "valeur": v, "format": "pct", "nature": ...}],
                un ou deux. `cases` : le nombre de cases allumees - ce que la
                voix arrondit (« pres de sept fois sur dix » : 7 sur 10) ;
                `valeur` : la valeur exacte, sourcee, ecrite a cote (68,9 %) ;
                `nature` : "gain" (un succes, ambre), "perte" (un echec, une
                perte, NEG) ou "neutre" (ni l'un ni l'autre, vert d'eau).
      icone     un pictogramme du catalogue a la place des cercles
    Parties : groupe_k - sur son mot, ses cases s'allument en vague (1,5 s au
    plus) ; valeur_k - la valeur exacte (par defaut, sur le meme mot).
    Les grilles eteintes sont du decor, posees des l'ouverture.
    Ancres d'overlay : groupe_k (le nom du groupe, au-dessus de sa grille).
    """
    import nombres
    from pictos import picto
    from style import SZ_BIG
    sid = seg.get("id", "?")
    mb = seg["manim_brief"]
    taille = mb.get("taille")
    if taille not in GRILLE_FORMES:
        raise SystemExit(f"{sid} : Grille, `taille` parmi {', '.join(map(str, GRILLE_FORMES))} "
                         f"(recu {taille!r})")
    groupes = mb.get("groupes") or []
    if not 1 <= len(groupes) <= 2:
        raise SystemExit(f"{sid} : Grille attend un ou deux `groupes`")
    for i, g in enumerate(groupes):
        if g.get("cases") is None or g.get("valeur") is None \
                or g.get("nature") not in GRILLE_COULEURS:
            raise SystemExit(f"{sid} : groupes[{i}] attend `cases`, `valeur` et `nature` "
                             f"({', '.join(GRILLE_COULEURS)})")
        n = g["cases"]
        if int(n) != n or not 0 <= n <= taille:
            raise SystemExit(f"{sid} : groupes[{i}].cases = {n!r}, entier de 0 a {taille}")
        # R3 : le moteur n'arrondit pas. Il verifie seulement que les cases
        # allumees sont bien l'arrondi de la valeur exacte, a la case pres.
        if g.get("format", "pct") == "pct":
            exact = float(g["valeur"]) / 100 * taille
            if abs(exact - n) > 0.5 + 1e-9:
                raise SystemExit(f"{sid} : groupes[{i}], {n} cases sur {taille} ne sont pas "
                                 f"l'arrondi de {g['valeur']} % ({exact:.2f} cases)")

    # --- geometrie ---------------------------------------------------------
    lignes, colonnes = GRILLE_FORMES[taille]
    deux = len(groupes) == 2
    gauche = X_LEFT + 0.4
    droite = GRAPHE_DROITE if reserve_encarts(cues) else X_RIGHT - 0.4
    labels = [txt(nombres.fmt(float(g["valeur"]), g.get("format", "pct")),
                  SZ_BIG if not deux else 72, GRILLE_COULEURS[g["nature"]], weight=SEMIBOLD)
              for g in groupes]
    pas = GRILLE_PAS[taille]
    # Deux grilles : valeur sous chacune. Une seule : valeur a sa droite.
    ecart = 1.3
    if deux:
        large = 2 * colonnes * pas + ecart
    else:
        large = colonnes * pas + 0.7 + labels[0].width
    # Avec des encarts, seules les grilles se reduisent : l'ecart entre elles,
    # ou la valeur a droite d'une grille seule, gardent leur taille et comptent
    # dans la place, pour que rien n'entre dans la colonne des encarts. Sans
    # encart, le calcul d'avant (il peut deborder un peu sur la marge
    # exterieure, sans rien toucher).
    encarts = reserve_encarts(cues)
    fixe = (ecart if deux else 0.7 + labels[0].width) if encarts else 0.0
    k = min(1.0, (droite - gauche - fixe) / (large - fixe),
            4.1 / (lignes * pas) if deux else 1.0)
    pas *= k
    w, h = colonnes * pas, lignes * pas
    milieu = (gauche + droite) / 2
    cy = 0.0 if deux else -0.45
    if deux:
        centres = [milieu - (w + ecart) / 2, milieu + (w + ecart) / 2]
    else:
        centres = [milieu - (0.7 + labels[0].width) / 2]

    icone = mb.get("icone")

    def case(x, y, couleur, eteinte, manque=False):
        if icone:
            m = picto(icone, MUTED if eteinte else couleur, hauteur=pas * 0.70)
            # Un pictogramme plus large que haut (billet) tient dans le pas de
            # la grille : 0,78 du pas au plus, il ne chevauche pas son voisin.
            if m.width > pas * GRILLE_PICTO_LARGE:
                m.scale(pas * GRILLE_PICTO_LARGE / m.width)
            m.move_to([x, y, 0])
            if eteinte:
                _set_alpha(m, GRILLE_ETEINT + 0.2)
            elif manque:
                m = pointille(m, couleur, pas=0.06)
            return m
        if manque and not eteinte:
            return disque_hachure(x, y, pas * 0.34, couleur)
        return Dot([x, y, 0], radius=pas * 0.34, color=MUTED if eteinte else couleur,
                   fill_opacity=GRILLE_ETEINT if eteinte else 1.0, stroke_width=0)

    fonds, vagues, order = [], {}, []
    for gi, g in enumerate(groupes):
        cx = centres[gi]
        couleur = GRILLE_COULEURS[g["nature"]]
        places = [(cx - w / 2 + (c + 0.5) * pas, cy + h / 2 - (r + 0.5) * pas)
                  for r in range(lignes) for c in range(colonnes)]
        fond = VGroup(*[case(x, y, couleur, True) for x, y in places])
        cues.cases.append((f"groupe_{gi + 1}",
                           [(float(m.get_left()[0]), float(m.get_right()[0]),
                             float(m.get_bottom()[1]), float(m.get_top()[1])) for m in fond],
                           colonnes))
        manque = g["nature"] == "manque_a_gagner"
        allumees = VGroup(*[case(x, y, couleur, False, manque)
                            for x, y in places[:int(g["cases"])]])
        lab = labels[gi]
        if deux:
            lab.move_to([cx, cy - h / 2 - 0.30 - lab.height / 2, 0])
        else:
            lab.move_to([cx + w / 2 + 0.7 + lab.width / 2, cy, 0])
        key = f"groupe_{gi + 1}"
        fonds.append(fond)
        vagues[key] = (allumees, lab)
        cues.partie(key, fond, allumees, lab)
        cues.distinct(key, lab)        # la valeur exacte est l'element valeur_k
        order.append(key)
        cues.point(key, (cx, cy + h / 2 + 0.42))
        cues.anchor_align[key] = ORIGIN
        cues.anchor_colors[key] = couleur if g["nature"] != "neutre" else INK_SOFT
        # Avec des encarts, le nom ne deborde pas sur leur colonne.
        cues.anchor_widths[key] = w + (ecart - 0.3 if deux else 1.0)
        if encarts:
            cues.anchor_widths[key] = min(cues.anchor_widths[key], 2 * (droite - cx) - 0.02,
                                          2 * (cx - gauche) - 0.02)
        if g["nature"] != "neutre":
            # Une frequence n'est pas un montant : sa couleur dit le sens, sans signe.
            cues.sens.append({"nom": key, "nature": g["nature"], "objets": [allumees],
                              "montant": lab, "signe": False,
                              "motif": [allumees] if manque else []})

    # --- calendrier ----------------------------------------------------------
    extras = [f"valeur_{i + 1}" for i in range(len(groupes))]
    rev = Reveal(seg, cues, order, extras=extras, t0=1.6, rt=PUNCTUAL_MAX, margin=0.6)
    _warn_unnamed(sid, order, rev)
    times = _named_times(order, rev)
    for key in order:
        rev.default(key, times[key])
    # Les grilles eteintes : le decor, pose pendant l'attente du premier mot.
    frame_end = _frame_end({key: [(0.0, times[key])] for key in order})
    if frame_end < MIN_RT:
        cues.add(*fonds)
    else:
        for fond in fonds:
            cues.at(0.0, FadeIn(fond, lag_ratio=0.0), rt=frame_end)
    cues.meta["frame_end"] = frame_end
    cues.meta["first_data"] = min(times.values())
    for i, key in enumerate(order):
        allumees, lab = vagues[key]
        if len(allumees):
            rev.at(key, FillPictos(allumees, [(0.0, 0.0), (1.0, 1.0)]), rt=PUNCTUAL_MAX)
        # La valeur exacte s'ecrit sur le mot du groupe, sauf si la voix
        # l'enonce plus tard (valeur_k).
        vk = f"valeur_{i + 1}"
        rev.default(vk, rev.t(key))
        if rev.t(vk) < cues.dur:
            cues.at(rev.t(vk), FadeIn(lab, scale=0.6), rt=LABEL_RT)
    return VGroup(*fonds, *[v[0] for v in vagues.values()], *labels)


# =============================================================================
# Distribution  -  la dispersion des resultats (essais : essais/distribution*.json)
# Parties : points (trace), zone, mediane, cas (surgissements)
# =============================================================================

DISTRIBUTION_POINTS_MAX = 600    # points dessines, au plus
DISTRIBUTION_CLASSES_MAX = 24
DISTRIBUTION_CHUTE = 0.45        # duree de la chute d'un point, en secondes
DISTRIBUTION_TEINTE = 0.14       # opacite de la zone des resultats negatifs


class Chute(Animation):
    """Des points tombent un a un du haut du graphique et s'empilent. L'objet
    tel qu'il est construit est l'histogramme fini. `departs` : l'instant de
    depart de chaque point, en secondes depuis le debut de l'animation."""

    def __init__(self, points, departs, y_haut, **kw):
        self.departs = [float(d) for d in departs]
        self.y_haut = float(y_haut)
        self.places = [p.get_center().copy() for p in points]
        super().__init__(points, rate_func=linear, introducer=True, **kw)

    def interpolate_mobject(self, alpha):
        t = alpha * self.run_time
        for p, d, c in zip(self.mobject.submobjects, self.departs, self.places):
            u = float(np.clip((t - d) / DISTRIBUTION_CHUTE, 0.0, 1.0))
            p.move_to([c[0], self.y_haut + (c[1] - self.y_haut) * u * u, 0])
            p.set_fill(opacity=min(1.0, u * 6.0))


def _signe_moins(s):
    """Le vrai signe moins devant une valeur negative."""
    return SIGNE_SENS["perte"] + s[1:] if s.startswith("-") else s


def Distribution(seg, cues):
    """La dispersion de tous les resultats possibles : des points tombent un
    a un et s'empilent en histogramme.

    Parametres du brief :
      classes     {"debut": x0, "pas": p, "effectifs": [n1, n2, ...]} : les
                  resultats ranges par tranche de largeur p a partir de x0 -
                  des comptes sources (R3), 24 tranches au plus   OBLIGATOIRE
      format      ecriture des valeurs de l'axe : "pct", "euro", "nombre"
                                                                  OBLIGATOIRE
      total       le nombre de resultats, ecrit en compteur ; doit etre la
                  somme des effectifs                             OBLIGATOIRE
      par_point   combien de resultats vaut un point (defaut 1) ; 600 points
                  dessines au plus. Au-dela de 1, une legende discrete
                  « 1 point = N <unite> » s'ecrit sous le compteur
      unite       le nom des resultats, au pluriel (« periodes ») : obligatoire
                  avec par_point > 1
      seuil       en dessous, un resultat est negatif (defaut 0) ; doit etre
                  une borne de tranche
      zone_negative  true (defaut) : sous le seuil, une perte pour le
                  spectateur (le rendement d'une strategie) - zone teintee,
                  points et part en NEG ; false : l'autre option l'emporte
                  (l'ecart entre deux options) - points et part en vert
                  d'eau, sans teinte
      part_negative  {"valeur": v, "format": "pct"} : la part des resultats
                  sous le seuil, ecrite dans la zone
      couleur     celle des resultats au-dessus du seuil : "INTEREST"
                  (defaut), "CONTRIB", "TEAL"
      mediane     {"valeur": v} : un trait pointille et sa valeur
      cas         {"valeur": v} : le cas du spectateur, marque et chiffre
    Parties : points (les points tombent a partir de son mot, 6 s au plus ;
    le compteur defile jusqu'a `total`), zone, mediane, cas (surgissent).
    Ancres d'overlay : total, zone, mediane, cas (le nom de chacun).
    Le compteur et la legende des points ont leur colonne, a droite du
    graphique : les points qui tombent ne passent jamais dessous.
    """
    import nombres
    sid = seg.get("id", "?")
    mb = seg["manim_brief"]
    cl = mb.get("classes") or {}
    for cle in ("debut", "pas", "effectifs"):
        if cl.get(cle) is None:
            raise SystemExit(f"{sid} : Distribution attend classes.{cle}")
    if not mb.get("format") or mb.get("total") is None:
        raise SystemExit(f"{sid} : Distribution attend `format` et `total`")
    kind = mb["format"]
    x0, pas = float(cl["debut"]), float(cl["pas"])
    eff = [int(n) for n in cl["effectifs"]]
    n_c = len(eff)
    if not 2 <= n_c <= DISTRIBUTION_CLASSES_MAX or pas <= 0 or min(eff) < 0:
        raise SystemExit(f"{sid} : Distribution, 2 a {DISTRIBUTION_CLASSES_MAX} tranches, "
                         f"`pas` positif, effectifs positifs ou nuls")
    total = int(mb["total"])
    if sum(eff) != total:
        raise SystemExit(f"{sid} : Distribution, `total` vaut {total} et les effectifs font "
                         f"{sum(eff)} : corrige les valeurs dans les sources")
    par = int(mb.get("par_point", 1))
    nb = [int(round(n / par)) for n in eff]
    unite = str(mb.get("unite") or "").strip()
    if par > 1 and not unite:
        raise SystemExit(f"{sid} : Distribution, `par_point` = {par} demande `unite`, le nom "
                         f"des resultats au pluriel (« periodes ») : il s'ecrit dans la legende "
                         f"« 1 point = {par} ... »")
    if par < 1 or sum(nb) > DISTRIBUTION_POINTS_MAX:
        raise SystemExit(f"{sid} : Distribution, {sum(nb)} points a dessiner "
                         f"({DISTRIBUTION_POINTS_MAX} au plus) : augmente `par_point`")
    x1 = x0 + n_c * pas
    seuil = float(mb.get("seuil", 0.0))
    # Sous le seuil : une perte pour le spectateur (NEG), un manque a gagner
    # (MANQUE, zone hachuree), ou l'autre option qui l'emporte (neutre, vert
    # d'eau). `zone_negative` : true = perte, false = neutre.
    sous = mb.get("sous_seuil")
    if sous is None:
        sous = "perte" if mb.get("zone_negative", True) else "neutre"
    elif "zone_negative" in mb:
        raise SystemExit(f"{sid} : Distribution, `sous_seuil` et `zone_negative` ensemble : "
                         f"garde `sous_seuil`")
    if sous not in ("perte", "manque_a_gagner", "neutre"):
        raise SystemExit(f"{sid} : Distribution, `sous_seuil` parmi perte, manque_a_gagner, "
                         f"neutre (recu {sous!r})")
    perte = sous == "perte"
    col_sous = {"perte": NEG, "manque_a_gagner": MANQUE, "neutre": TEAL}[sous]
    k_seuil = (seuil - x0) / pas
    if abs(k_seuil - round(k_seuil)) > 1e-6 or not 0 <= round(k_seuil) <= n_c:
        raise SystemExit(f"{sid} : Distribution, `seuil` ({seuil:g}) doit etre une borne de "
                         f"tranche entre {x0:g} et {x1:g}")
    k_seuil = int(round(k_seuil))
    zone = True
    col = _PALETTE.get(mb.get("couleur", "INTEREST"), mb.get("couleur", INTEREST))
    if ManimColor(col) == ManimColor(NEG):
        raise SystemExit(f"{sid} : Distribution, `couleur` ne peut pas etre NEG, reserve aux "
                         f"resultats negatifs")
    for cle in ("mediane", "cas"):
        if mb.get(cle) and not x0 <= float(mb[cle].get("valeur", x0 - 1)) <= x1:
            raise SystemExit(f"{sid} : Distribution, {cle}.valeur hors de l'axe "
                             f"({x0:g} a {x1:g})")

    # --- geometrie ---------------------------------------------------------
    # A droite, une colonne pour le compteur, son nom et la legende des
    # points, hors de la zone ou ils tombent. Le graphique remonte assez pour
    # que le titre de l'axe tienne a 0,15 au moins de la source.
    gauche = X_LEFT + 0.5
    bord = GRAPHE_DROITE if reserve_encarts(cues) else X_RIGHT - 0.3
    large_info = 2.7
    droite = bord - large_info - 0.35
    x_info = droite + 0.35
    haut, bas = 1.45, -2.15
    fr = Frame(x0, x1, 0, 1, w=droite - gauche, h=haut - bas,
               center=[(gauche + droite) / 2, (haut + bas) / 2, 0])
    cw = fr.wx(pas)
    # Le plus gros point qui laisse tenir la plus haute pile sous la bande du
    # haut, reservee a la part sous le seuil et a son nom (1,1 unite).
    for r in (0.11, 0.095, 0.08, 0.07, 0.06, 0.05, 0.042, 0.035, 0.03, 0.025):
        ecart = 2 * r * 1.16
        par_rang = max(1, int(cw * 0.92 / ecart))
        if int(np.ceil(max(nb) / par_rang)) * ecart <= (haut - bas) - 1.1:
            break
    points, classe_de = VGroup(), []
    for c, n in enumerate(nb):
        cx = fr.px(x0 + (c + 0.5) * pas)
        dessous = c < k_seuil
        for j in range(n):
            rang, place = divmod(j, par_rang)
            dans_rang = min(par_rang, n - rang * par_rang)
            x = cx + (place - (dans_rang - 1) / 2) * ecart
            points.add(Dot([x, bas + 0.06 + r + rang * ecart, 0], radius=r,
                           color=col_sous if dessous else col, fill_opacity=1, stroke_width=0))
            classe_de.append(c)

    base = Line([gauche, bas, 0], [droite, bas, 0], stroke_color=RULE, stroke_width=2.4)
    saut = max(1, int(np.ceil((n_c + 1) / 9)))
    bornes = sorted({k for k in range(0, n_c + 1, saut)} | ({k_seuil} if zone else set()))
    # Une graduation trop proche du seuil lui cede la place.
    bornes = [k for k in bornes if k == k_seuil or not zone or abs(k - k_seuil) >= saut]

    def graduations(ks):
        labs = []
        for k in ks:
            lab = txt(_signe_moins(nombres.fmt(x0 + k * pas, kind)), SZ_SOURCE, MUTED)
            lab.move_to([fr.px(x0 + k * pas), bas - 0.24 - lab.height / 2, 0])
            lab.nom = f"graduation « {lab.text} »"
            lab.graduation = float(x0 + k * pas)
            labs.append(lab)
        return labs

    def serrees(labs):
        return any(b.get_left()[0] - a.get_right()[0] < MARGE_ENCART - 1e-6
                   for a, b in zip(labs, labs[1:]))

    # Deux graduations voisines gardent MARGE_ENCART entre elles : un graphique
    # etroit (colonne des encarts reservee) en porte moins, a pas regulier
    # autour du seuil - sinon le signe moins de l'une passe sous la precedente.
    xlabels = graduations(bornes)
    while serrees(xlabels) and len(bornes) > 2:
        saut += 1
        bornes = [k for k in range(n_c + 1) if (k - k_seuil) % saut == 0]
        xlabels = graduations(bornes)
    cues.point("axe_x", ((gauche + droite) / 2, bas - 0.95))

    ecrire = lambda v: nombres.fmt(int(round(v)), "nombre", 0)
    dessiner = lambda s: txt(s, SZ_TITLE, INK, weight=SEMIBOLD)
    compte = dessiner(ecrire(total))
    compte.move_to([x_info, haut - 0.25, 0], aligned_edge=LEFT)
    cues.point("total", (x_info, haut - 0.78))
    cues.anchor_align["total"] = LEFT
    cues.anchor_widths["total"] = large_info
    legende = None
    if par > 1:
        # Un point ne vaut pas un resultat : la legende le dit, discretement.
        # « point » est le seul mot que le moteur ecrit ; l'unite vient du brief.
        legende = txt(f"1 point = {nombres.num(par)} {unite}", SZ_SOURCE, MUTED)
        if legende.width > large_info:
            legende.scale_to_fit_width(large_info)
        legende.move_to([x_info, haut - 1.30, 0], aligned_edge=LEFT)
        legende.role, legende.nom = "libelle", f"legende des points « {legende.text} »"

    teinte, part = None, None
    if zone and k_seuil > 0:
        if perte:
            teinte = Rectangle(width=fr.px(seuil) - gauche, height=haut - bas, fill_color=NEG,
                               fill_opacity=DISTRIBUTION_TEINTE, stroke_width=0)
            teinte.move_to([gauche, bas, 0], aligned_edge=DL)
        if sous == "manque_a_gagner":
            teinte = Hachure(gauche, fr.px(seuil), bas, haut, MANQUE, fond=0.05, rayures=0.30,
                             contour=False)
        large_zone = max(fr.px(seuil) - gauche - 0.40, 0.6)
        limite = DashedLine([fr.px(seuil), bas, 0], [fr.px(seuil), haut, 0], dash_length=0.08,
                            stroke_color=col_sous if sous != "neutre" else INK_SOFT,
                            stroke_width=2.0)
        sous_seuil = VGroup(*[p for p, c in zip(points, classe_de) if c < k_seuil])
        if mb.get("part_negative"):
            pn = mb["part_negative"]
            part = txt(nombres.fmt(float(pn["valeur"]), pn.get("format", "pct")), SZ_TITLE,
                       col_sous, weight=SEMIBOLD)
            # La part et son nom s'arretent a 0,20 du trait du seuil.
            if part.width > large_zone:
                part.scale_to_fit_width(large_zone)
            part.move_to([gauche + 0.20, haut - 0.30, 0], aligned_edge=LEFT)
            part.nom = f"part sous le seuil « {part.text} »"
        cues.point("zone", (gauche + 0.20, haut - 0.80))
        cues.anchor_align["zone"] = LEFT
        cues.anchor_colors["zone"] = col_sous
        cues.anchor_widths["zone"] = large_zone
        cues.traits.append(("trait du seuil", (fr.px(seuil), fr.px(seuil), bas, haut + 0.45),
                            set(), set()))
        if sous != "neutre":
            # La part des resultats sous le seuil est une frequence : sans signe.
            cues.sens.append({"nom": "zone", "nature": sous, "objets": [teinte, limite,
                                                                         sous_seuil],
                              "montant": part, "signe": False,
                              "motif": [teinte, limite] if sous == "manque_a_gagner" else []})

    def repere(cle, niveau, plein, cote=None):
        """Trait vertical a la valeur, sa valeur ecrite au-dessus du graphique."""
        v = float(mb[cle]["valeur"])
        x = fr.px(v)
        # Deux rangs a 0,60 : un nom qui monte en apparaissant (0,2) ne passe
        # pas sur le rang du dessous.
        y = haut + 0.32 + 0.60 * niveau
        if plein:
            trait = Line([x, bas, 0], [x, y - 0.22, 0], stroke_color=INK, stroke_width=3.0)
        else:
            trait = DashedLine([x, bas, 0], [x, y - 0.22, 0], dash_length=0.12,
                               stroke_color=INK_SOFT, stroke_width=2.4)
        lab = txt(_signe_moins(nombres.fmt(v, mb[cle].get("format", kind))), SZ_LABEL, INK,
                  weight=SEMIBOLD)
        lab.nom = f"valeur de {cle} « {lab.text} »"
        a_droite = x <= (gauche + droite) / 2 if cote is None else cote == "droite"
        lab.move_to([x, y, 0])
        # Les autres traits verticaux (seuil, autre repere) montent jusqu'a
        # ce rang : la valeur ne se pose pas a cheval sur l'un d'eux, elle
        # glisse le long de son propre trait pour en rester a MARGE_ENCART ;
        # son nom part du cote ou il a la place, jusqu'au trait suivant.
        ecart = MARGE_ENCART + 0.01
        pied = lab.get_bottom()[1] - MARGE_ENCART
        autres = [c for n, (c, sommet) in colonnes.items() if n != cle and sommet > pied]
        lo = max([c + ecart for c in autres if c < x - 1e-6], default=-1e9)
        hi = min([c - ecart for c in autres if c > x + 1e-6], default=1e9)
        if lab.get_left()[0] < lo:
            lab.shift(RIGHT * (min(lo, x) - lab.get_left()[0]))
        elif lab.get_right()[0] > hi:
            lab.shift(LEFT * (lab.get_right()[0] - max(hi, x)))
        place_d = hi - (lab.get_right()[0] + 0.15)
        place_g = (lab.get_left()[0] - 0.15) - lo
        if (place_d if a_droite else place_g) < 1.6 and                 (place_g if a_droite else place_d) > (place_d if a_droite else place_g):
            a_droite = not a_droite
        cues.point(cle, (lab.get_right()[0] + 0.15, y) if a_droite
                   else (lab.get_left()[0] - 0.15, y))
        cues.anchor_align[cle] = LEFT if a_droite else RIGHT
        cues.anchor_widths[cle] = max(min(2.6, place_d if a_droite else place_g), 0.6)
        cues.etiquette(lab, (x, x, y - 0.22, y - 0.22), cle, cle)
        cues.traits.append((f"trait de {cle}", (x, x, bas, y + 0.20), {id(lab)}, {cle}))
        return trait, lab, x

    extras = []
    med = cas = None
    # Les traits verticaux que les valeurs contournent : {nom: (abscisse,
    # sommet)}, le sommet etant le haut du rang ou s'ecrit la valeur du trait.
    proche = bool(mb.get("mediane") and mb.get("cas")) and abs(
        fr.px(float(mb["cas"]["valeur"])) - fr.px(float(mb["mediane"]["valeur"]))) < 3.6
    colonnes = {"seuil": (fr.px(seuil), haut + 0.45)} if zone and k_seuil > 0 else {}
    # Deux reperes proches : celui de gauche s'ecrit au rang du haut, son nom
    # vers la gauche ; celui de droite au rang du bas, son nom vers la droite.
    # Aucun nom ne croise alors le trait de l'autre, qui monte jusqu'a son rang.
    rang = {"mediane": (0, None), "cas": (0, None)}
    if proche:
        a_gauche = "mediane" if float(mb["mediane"]["valeur"]) <= float(mb["cas"]["valeur"])             else "cas"
        rang = {c: ((1, "gauche") if c == a_gauche else (0, "droite")) for c in rang}
    for cle in ("mediane", "cas"):
        if mb.get(cle):
            colonnes[cle] = (fr.px(float(mb[cle]["valeur"])),
                             haut + 0.32 + 0.60 * rang[cle][0] + 0.20)
    if mb.get("mediane"):
        med = repere("mediane", rang["mediane"][0], False, rang["mediane"][1])
        extras.append("mediane")
    if mb.get("cas"):
        cas = repere("cas", rang["cas"][0], True, rang["cas"][1])
        extras.append("cas")
    if zone and k_seuil > 0:
        extras.insert(0, "zone")

    # --- calendrier ----------------------------------------------------------
    rev = Reveal(seg, cues, ["points"], extras=extras, t0=1.6, rt=CONTINUOUS_MAX, margin=0.6)
    t0 = rev.t("points")
    frame_end = _frame_end({"points": [(0.0, t0)]})
    _build_frame(cues, base, [], xlabels, frame_end)
    cues.meta["frame_end"] = frame_end
    cues.meta["first_data"] = t0
    rt = max(min(rev.run_time("points", CONTINUOUS_MAX), CONTINUOUS_MAX, cues.dur - t0), MIN_RT)
    # Les points tombent dans un ordre tire une fois pour toutes (graine fixe) :
    # la silhouette se dessine partout a la fois, comme les resultats arrivent.
    ordre = np.random.default_rng(20261114).permutation(len(points))
    etale = max(rt - DISTRIBUTION_CHUTE, 0.0)
    departs = [0.0] * len(points)
    for rang, i in enumerate(ordre):
        departs[i] = etale * rang / max(len(points) - 1, 1)
    # Dans une meme pile, celui du dessous tombe d'abord.
    for c in range(n_c):
        ids = [i for i, cc in enumerate(classe_de) if cc == c]
        for i, d in zip(ids, sorted(departs[i] for i in ids)):
            departs[i] = d
    tombes = sorted(departs)

    def compte_a(t):
        arrives = np.searchsorted(tombes, t - t0 - DISTRIBUTION_CHUTE, side="right")
        return total * arrives / max(len(points), 1) if t < t0 + rt - 1e-6 else total

    centre = compte.get_center().copy()
    cues.at(t0, Chute(points, departs, haut),
            Compteur(compte, compte_a, lambda t: centre, ecrire, dessiner, t0), rt=rt)
    if legende is not None:
        cues.at(t0, FadeIn(legende), rt=0.5)
    fin = t0 + rt
    if zone and k_seuil > 0:
        rev.default("zone", fin + 0.3)
        anims = ([FadeIn(teinte)] if teinte is not None else []) + [Create(limite)] \
            + ([FadeIn(part, scale=0.6)] if part else [])
        rev.at("zone", *anims, rt=PUNCTUAL_MAX)
        cues.partie("zone", teinte, limite, part, sous_seuil)
    for cle, obj in (("mediane", med), ("cas", cas)):
        if obj is not None:
            rev.default(cle, rev.last + 0.4)
            rev.at(cle, Create(obj[0]), FadeIn(obj[1], scale=0.6), rt=PUNCTUAL_MAX)
            cues.partie(cle, obj[0], obj[1])
    return VGroup(points, compte, *([legende] if legende is not None else []))


COMPONENTS = {
    "BarRace": BarRace,
    "StackedBars": StackedBars,
    "LineChart": LineChart,
    "BarChart": BarChart,
    "StackedAreaChart": StackedAreaChart,
    "FunnelScatter": FunnelScatter,
    "BarStrip": BarStrip,
    "Timeline": Timeline,
    "Bars": Bars,
    "Areas": Areas,
    "Comparaison": Comparaison,
    "Flux": Flux,
    "Erosion": Erosion,
    "Cascade": Cascade,
    "Grille": Grille,
    "Distribution": Distribution,
}


# =============================================================================
# Accent  -  souligner un element apres la derniere valeur (toutes familles)
# =============================================================================
# Regle d'Alexandre du 17/11/2026 : les fins de plan ne sont tenues ni par des
# encarts ni par un mouvement artificiel, mais par une revelation de sens,
# calee sur la phrase de conclusion. `accents: [{"element": cle}]` dans le
# brief, `accent_k` dans les revelations : sur son mot, l'element designe
# garde toute sa presence, le reste du graphique s'estompe a ACCENT_ESTOMPE en
# ACCENT_RT, un trait fin dans la couleur de sa nature l'entoure, et cet etat
# dure jusqu'a la fin du plan.

ACCENTS_MAX = 2
ACCENT_ESTOMPE = 0.45
ACCENT_RT = 0.4
ACCENT_COULEURS = {"gain": INTEREST, "perte": NEG, "manque_a_gagner": MANQUE, "neutre": INK}


def _feuilles(m):
    return {id(x) for x in m.family_members_with_points()}


class Presence(Animation):
    """Change la presence (opacite du trait et du fond) d'un objet sans
    toucher a sa forme : un trace en cours reste trace jusqu'ou il en est.
    Un Transform vers une copie faite a la construction lui rendrait toute
    sa longueur - l'accent montrerait ce que la voix n'a pas encore dit."""

    def __init__(self, m, cible, **kw):
        self.cible = cible
        super().__init__(m, introducer=True, **kw)

    def interpolate_mobject(self, alpha):
        a = self.rate_func(alpha)
        for sm, s0, c in zip(self.mobject.family_members_with_points(),
                             self.starting_mobject.family_members_with_points(),
                             self.cible.family_members_with_points()):
            sm.set_stroke(opacity=interpolate(s0.get_stroke_opacity(),
                                              c.get_stroke_opacity(), a), family=False)
            sm.set_fill(opacity=interpolate(s0.get_fill_opacity(),
                                            c.get_fill_opacity(), a), family=False)


def _revelations(cues):
    """{id(piece): fin de sa revelation}. Une piece est revelee a la fin de
    l'animation qui l'introduit (la premiere qui la touche) ; un trace par
    morceaux, a la fin de son dernier morceau. Une piece posee en decor et
    jamais animee l'est des le debut ; une piece absente n'y figure pas."""
    from build_objets import _deplier
    fins, trace = {}, set()
    for t0, anims, rt in sorted(cues.items, key=lambda c: c[0]):
        for a in [x for y in anims for x in _deplier(y)]:
            m = getattr(a, "mobject", None)
            if m is None or isinstance(a, Courant):
                continue
            morceau = isinstance(a, (TracePiece, AreaSweep))
            for f in _feuilles(m):
                if f not in fins:
                    fins[f] = t0 + rt
                    if morceau:
                        trace.add(f)
                elif morceau and f in trace:
                    fins[f] = max(fins[f], t0 + rt)
    for m in cues.static:
        for f in _feuilles(m):
            fins.setdefault(f, 0.0)
    return fins


def _accents(seg, cues):
    mb = (seg or {}).get("manim_brief") or {}
    spec = mb.get("accents")
    if not spec:
        return
    sid = seg.get("id", "?")
    if not isinstance(spec, list) or len(spec) > ACCENTS_MAX:
        raise SystemExit(f"{sid} : `accents`, une liste de {ACCENTS_MAX} elements au plus "
                         f"([{{\"element\": cle}}])")
    tops = {}
    for r in mb.get("reveals") or []:
        if isinstance(r, dict) and str(r.get("target", "")).startswith("accent_"):
            tops[r["target"]] = float(r.get("at", r.get("start", 0.0)))
    for r in mb.get("revelations") or []:
        if str(r.get("element", "")).startswith("accent_"):
            tops.setdefault(r["element"], float(r["t_rel_s"]))
    from build_objets import objets_avant, _deplier as _deplier_
    deja = []                      # pieces des elements deja accentues
    origines = {}
    fins = _revelations(cues)
    cues.accents_avant = []        # pour make check : (nom, cle, instant, fin de revelation)
    for k, a in enumerate(spec, 1):
        cle = a.get("element") if isinstance(a, dict) else None
        if cle not in cues.parties:
            raise SystemExit(f"{sid} : accents[{k - 1}].element {cle!r} inconnu ; elements "
                             f"de ce plan : {', '.join(sorted(cues.parties)) or 'aucun'}")
        nom = f"accent_{k}"
        if nom not in tops:
            raise SystemExit(f"{sid} : {nom} sans revelation - ecris {{\"element\": "
                             f"\"{nom}\", \"t_rel_s\": ..., \"declencheur\": ...}}")
        t = cues.late(tops[nom], ACCENT_RT + 0.2)
        membres = [m for m in cues.parties[cle] if m is not None]
        pieces = set()
        for m in membres:
            pieces |= _feuilles(m)
        # Un accent ne rend jamais visible ce qui n'est pas encore revele
        # (regle du 17/11/2026). `presentes` : les pieces deja a l'ecran a
        # l'instant de l'accent ; `complet` : la revelation de l'objet est
        # finie (courbe tracee jusqu'au bout, barre a sa hauteur). make check
        # refuse l'accent pose avant la revelation complete de son element ;
        # le moteur, lui, ne montre alors que ce qui est deja la.
        avant = objets_avant(cues, t)
        from scenes import Efface
        effaces = set()
        for t0, anims_, _ in cues.items:
            if t0 < t:
                for x in anims_:
                    for y in _deplier_(x):
                        if isinstance(y, Efface):
                            effaces |= _feuilles(y.mobject)
        presentes = set()
        for m in avant:
            presentes |= _feuilles(m)

        def complet(m):
            return all(fins.get(f, float("inf")) <= t + 1e-6 for f in _feuilles(m))

        # La regle porte sur l'element de l'accent seul : un objet de la
        # partie qui est un element distinct (la valeur exacte d'une Grille,
        # `valeur_k`) peut arriver apres l'accent, sur son propre mot.
        a_part = set()
        for m in cues.distincts.get(cle, ()):
            a_part |= _feuilles(m)
        fin_el = max((fins.get(f, float("inf")) for f in pieces - a_part), default=0.0)
        if fin_el > t + 1e-6:
            cues.accents_avant.append((nom, cle, t, fin_el))
        visibles = [m for m in membres if _feuilles(m) and _feuilles(m) <= presentes
                    and not _feuilles(m) <= effaces]
        nature = next((e["nature"] for e in cues.sens if e["nom"] == cle), "neutre")
        cadre = SurroundingRectangle(VGroup(*(visibles or membres)),
                                     color=ACCENT_COULEURS[nature], buff=0.16,
                                     stroke_width=2.2, corner_radius=0.08)
        cadre = _sur_la_base(cues, cadre, ACCENT_COULEURS[nature])
        cadre.nom = f"cadre de {nom} ({cle})"
        garde = pieces | {p for d in deja for p in d}
        anims = []

        def estomper(m):
            f = _feuilles(m)
            if not f or f <= garde or f <= effaces:
                # Un objet deja efface (le libelle d'une Frise) ne revient pas
                # a l'ecran par l'estompe (15/12/2026).
                return
            if f & garde:
                for sm in m.submobjects:
                    estomper(sm)
                return
            a = _dim_to(m, ACCENT_ESTOMPE)
            # Un trace en cours s'estompe la ou il en est, sans se completer.
            anims.append(a if complet(m) else Presence(m, a.target_mobject))

        def retablir(m, origine):
            f = _feuilles(m)
            if not f & presentes:
                return                  # pas encore a l'ecran : il n'y entre pas ici
            if f <= presentes:
                anims.append(Restyle(m, origine) if complet(m) else Presence(m, origine))
                return
            for sm, so in zip(m.submobjects, origine.submobjects):
                retablir(sm, so)

        for m in avant:
            estomper(m)
        if deja:
            # Un element estompe par l'accent precedent retrouve sa presence.
            for m in membres:
                if id(m) in origines:
                    retablir(m, origines[id(m)])
        cues.at(t, *([Create(cadre)] if visibles else []), *anims, rt=ACCENT_RT)
        cues.accents.append((nom, cle, cadre, nature))
        deja.append(pieces | _feuilles(cadre))     # son cadre reste present, lui aussi
        if k == 1:
            # Etat d'origine de tout ce qui pourrait etre accentue ensuite.
            for a2 in spec[1:]:
                c2 = a2.get("element") if isinstance(a2, dict) else None
                for m in cues.parties.get(c2, []):
                    if m is not None:
                        origines[id(m)] = m.copy()


def englober_noms(cues):
    """Le cadre d'un accent englobe le nom de son element, sans jamais le
    couper (decision d'Alexandre du 16/12/2026, EP003 S01 « Un ETF », S09
    « Depositaire »). Le nom est un overlay pose apres le composant : le
    cadre s'agrandit une fois les overlays poses (scenes.add_overlays)."""
    if not getattr(cues, "accents", None) or not cues.noms:
        return
    mobs = list(cues.static) + [getattr(a, "mobject", None) for _, anims, _ in cues.items
                                for a in anims]
    for nom, cle, cadre, nature in cues.accents:
        ancre = cues.noms.get(cle)
        if not ancre:
            continue
        noms = [m for m in mobs if m is not None
                and str(getattr(m, "nom", "")).startswith(f"{ancre} « ")]
        if not noms:
            continue
        lab = noms[0]
        b = 0.16
        x0 = min(cadre.get_left()[0], lab.get_left()[0] - b)
        x1 = max(cadre.get_right()[0], lab.get_right()[0] + b)
        y0 = min(cadre.get_bottom()[1], lab.get_bottom()[1] - b)
        y1 = max(cadre.get_top()[1], lab.get_top()[1] + b)
        neuf = RoundedRectangle(width=x1 - x0, height=y1 - y0, corner_radius=0.08,
                                stroke_color=ACCENT_COULEURS[nature], stroke_width=2.2,
                                fill_opacity=0).move_to([(x0 + x1) / 2, (y0 + y1) / 2, 0])
        cadre.become(neuf)
        cadre.nom = f"cadre de {nom} ({cle}, son nom compris)"


def _lignes_base(cues):
    """Les lignes de base du plan (barres, jauges) : (x0, x1, y)."""
    vus, out = set(), []
    mobs = list(cues.static) + [getattr(a, "mobject", None) for _, anims, _ in cues.items
                                for a in anims]
    for m in mobs:
        if m is None:
            continue
        for sm in m.get_family():
            if getattr(sm, "ligne_base", False) and id(sm) not in vus:
                vus.add(id(sm))
                out.append((float(sm.get_left()[0]), float(sm.get_right()[0]),
                            float(sm.get_center()[1])))
    return out


def _base_sous(cues, b):
    """La ligne de base sur laquelle repose la boite b (x0, x1, y0, y1) : la plus
    haute des lignes qu'elle chevauche en x et qui ne sont pas au-dessus de son
    bas (a 0,05 pres). None s'il n'y en a pas."""
    ys = [y for x0, x1, y in _lignes_base(cues)
          if min(x1, b[1]) - max(x0, b[0]) > 1e-6 and y <= b[2] + 0.05]
    return max(ys) if ys else None


def _sur_la_base(cues, cadre, couleur):
    """Un cadre d'accent ne descend jamais sous la ligne de base des barres
    (decision d'Alexandre du 12/12/2026, vu sur EP003 S14) : il s'arrete sur
    elle."""
    b = (float(cadre.get_left()[0]), float(cadre.get_right()[0]),
         float(cadre.get_bottom()[1]), float(cadre.get_top()[1]))
    y = _base_sous(cues, (b[0], b[1], b[2] + 0.16, b[3]))
    if y is None or b[2] >= y - 1e-6:
        return cadre
    neuf = RoundedRectangle(width=b[1] - b[0], height=b[3] - y, corner_radius=0.08,
                            stroke_color=couleur, stroke_width=2.2, fill_opacity=0)
    return neuf.move_to([(b[0] + b[1]) / 2, (b[3] + y) / 2, 0])


def fautes_cadres_base(cues):
    """Refus : un cadre d'accent qui passe sous la ligne de base sur laquelle
    repose son element (12/12/2026)."""
    out = []
    for nom, cle, cadre, _ in getattr(cues, "accents", []):
        b = (float(cadre.get_left()[0]), float(cadre.get_right()[0]),
             float(cadre.get_bottom()[1]), float(cadre.get_top()[1]))
        y = _base_sous(cues, (b[0], b[1], b[2] + 0.16, b[3]))
        if y is not None and b[2] < y - 0.01:
            out.append(f"cadre de {nom} ({cle}) : il descend de {y - b[2]:.2f} sous la ligne "
                       f"de base - un cadre d'accent s'arrete sur elle".replace(".", ","))
    return out


def _avec_accents(composant, nom):
    def famille(seg, cues):
        if ((seg or {}).get("manim_brief") or {}).get("y_min") is not None and nom != "LineChart":
            raise SystemExit(f"{(seg or {}).get('id', '?')} : y_min interdit dans {nom} - "
                             f"barres, bandes et jauges partent toujours de 0 (LineChart seulement)")
        out = composant(seg, cues)
        _accents(seg, cues)
        return out
    famille.__name__, famille.__doc__ = composant.__name__, composant.__doc__
    return famille


COMPONENTS = {nom: _avec_accents(f, nom) for nom, f in COMPONENTS.items()}

# Scene : une idee mise en image (video/famille_scene.py), famille en essai
# depuis le 05/12/2026, hors catalogue jusqu'a sa validation a l'ecran.
from famille_scene import Scene as _Scene  # noqa: E402
COMPONENTS["Scene"] = _Scene
# Image : une image fixe en Ken Burns (video/famille_image.py), famille en
# essai depuis le 11/12/2026, hors catalogue jusqu'a sa validation a l'ecran.
from famille_image import Image as _Image  # noqa: E402
COMPONENTS["Image"] = _Image
# Compteur : un montant en tres grand qui defile (video/famille_compteur.py),
# validee a l'ecran le 12/12/2026, au catalogue.
from famille_compteur import Compteur as _Compteur  # noqa: E402
COMPONENTS["Compteur"] = _Compteur

# Frise : une ligne du temps qui se trace, des evenements sur leurs mots
# (video/famille_frise.py), validee a l'ecran le 12/12/2026, au catalogue.
from famille_frise import Frise as _Frise  # noqa: E402
# Accent commun branche (15/12/2026) : evt_k, axe, gap.
COMPONENTS["Frise"] = _avec_accents(_Frise, "Frise")

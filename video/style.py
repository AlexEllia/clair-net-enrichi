# -*- coding: utf-8 -*-
"""Identite visuelle - Clair net enrichi.

Un seul endroit pour la palette, la typographie et la geometrie de cadre.
Toutes les scenes s'y referent : c'est ce qui fait tenir la charte d'un
episode a l'autre.
"""

from manim import *

# --- Palette -----------------------------------------------------------------
# Fond encre profonde, texte creme, deux series opposees en bleu ardoise et
# ambre. Le couple bleu/ambre reste lisible en deuteranopie et protanopie ;
# c'est pour cela qu'il porte l'opposition centrale de la chaine
# (ce que vous versez / ce que le capital verse).

BG          = "#0F1319"   # encre
BG_LIFT     = "#161C25"   # vignette haute
INK         = "#F4F6F8"   # texte principal
INK_SOFT    = "#C8D0DA"   # texte secondaire
MUTED       = "#7F8A9C"   # sources, mentions
RULE        = "#232C38"   # grilles, filets
RULE_SOFT   = "#1A222C"

CONTRIB     = "#5B8DEF"   # ce que vous versez
INTEREST    = "#F2B33D"   # ce que le capital vous verse
TEAL        = "#3FC0A5"   # troisieme serie
NEG         = "#E2725B"   # negatif, perte
MANQUE      = "#BD6700"   # manque a gagner : un ecart defavorable avec une autre option,
                          # sans perte reelle. Orange brule, plus sombre qu'INTEREST et NEG
                          # (L* 52 contre 77 et 61) : il s'en distingue d'abord par la
                          # luminance, ce que gardent la deuteranopie et la protanopie.
                          # Toujours avec son motif (pointilles ou hachures).
WHITE_DIM   = "#9AA5B4"

# --- Typographie -------------------------------------------------------------
# Charte du 05/12/2026 (choix « E » d'Alexandre) : Fraunces 800 pour les titres
# et les mots-cles, Inter pour tout le reste (chiffres, etiquettes, encarts,
# source). Aucun nombre n'est compose en Fraunces, meme dans un titre : il
# passe en Inter Display (make check le refuse sinon). Fichiers fixes derives
# des polices variables de Google Fonts : assets/polices/PROVENANCE.md.
# Les chiffres d'Inter y sont figes en largeur egale (tnum).
FONT         = "Inter"           # opsz 14 : etiquettes, graduations, sources, encarts
FONT_DISPLAY = "Inter Display"   # opsz 32 : nombres en grand (taille >= SZ_TITLE)
FONT_TITRE   = "Fraunces"        # 800, opsz 144 : titres et mots-cles
FONT_MONO    = "Consolas"
TITRE_DES    = 46                # taille a partir de laquelle Inter passe en Display

SZ_TITLE   = 46
SZ_BIG     = 92
SZ_HUGE    = 132
SZ_BODY    = 34
SZ_LABEL   = 28
SZ_SOURCE  = 24

import os as _os
import re as _re
from pathlib import Path as _Path

POLICES_DIR = _Path(__file__).resolve().parent.parent / "assets" / "polices"
# (famille, graisse Manim) -> fichier ; une graisse absente prend la plus proche.
POLICES_FICHIERS = {
    ("Inter", "NORMAL"): "inter/Inter-Regular.ttf",
    ("Inter", "SEMIBOLD"): "inter/Inter-SemiBold.ttf",
    ("Inter", "BOLD"): "inter/Inter-Bold.ttf",
    ("Inter Display", "SEMIBOLD"): "inter/InterDisplay-SemiBold.ttf",
    ("Inter Display", "BOLD"): "inter/InterDisplay-Bold.ttf",
    ("Inter Display", "ULTRABOLD"): "inter/InterDisplay-ExtraBold.ttf",
    ("Fraunces", "ULTRABOLD"): "fraunces/Fraunces-ExtraBold.ttf",
}
_GRAISSES = {
    "Inter": {"THIN": "NORMAL", "ULTRALIGHT": "NORMAL", "LIGHT": "NORMAL", "BOOK": "NORMAL",
              "NORMAL": "NORMAL", "MEDIUM": "SEMIBOLD", "SEMIBOLD": "SEMIBOLD", "BOLD": "BOLD",
              "ULTRABOLD": "BOLD", "HEAVY": "BOLD", "ULTRAHEAVY": "BOLD"},
    "Inter Display": {"THIN": "SEMIBOLD", "ULTRALIGHT": "SEMIBOLD", "LIGHT": "SEMIBOLD",
                      "BOOK": "SEMIBOLD", "NORMAL": "SEMIBOLD", "MEDIUM": "SEMIBOLD",
                      "SEMIBOLD": "SEMIBOLD", "BOLD": "BOLD", "ULTRABOLD": "ULTRABOLD",
                      "HEAVY": "ULTRABOLD", "ULTRAHEAVY": "ULTRABOLD"},
}


def chemin_police(famille, graisse):
    f = POLICES_FICHIERS.get((famille, str(graisse).upper()))
    return str(POLICES_DIR / f) if f else None


def dossier_polices_utilisateur():
    return _Path(_os.environ.get("LOCALAPPDATA", "")) / "Microsoft" / "Windows" / "Fonts"


CLE_POLICES = r"Software\Microsoft\Windows NT\CurrentVersion\Fonts"


def chemin_canonique(p):
    """Forme comparable d'un chemin : nom long (jamais ALEXAN~1), resolu,
    casse et separateurs normalises. LOCALAPPDATA peut etre ecrit en forme
    courte 8.3 selon le shell qui lance Python (05/12/2026 : la
    non-regression refusait des polices que l'installeur jugeait en place)."""
    return _os.path.normcase(_os.path.realpath(str(p)))


def polices_inscrites():
    """{chemin canonique : nom de la valeur} des polices inscrites dans le
    registre de l'utilisateur."""
    import winreg
    out = {}
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, CLE_POLICES) as cle:
            i = 0
            while True:
                try:
                    nom, val, _ = winreg.EnumValue(cle, i)
                except OSError:
                    break
                out[chemin_canonique(val)] = nom
                i += 1
    except OSError:
        pass
    return out


def etat_polices():
    """Seul juge de l'installation, pour style.py comme pour l'installeur :
    [(fichier du depot, chemin installe, faute ou None)]. Les polices de la
    charte sont installees pour l'utilisateur Windows
    (video/outils/installer_polices.py), identiques a celles du depot.
    Jamais manimpango.register_font : manimpango rajoute alors chaque police a
    la table de Pango a chaque texte rendu, et la memoire du processus fuit
    (05/12/2026)."""
    import hashlib
    md5 = lambda p: hashlib.md5(_Path(p).read_bytes()).hexdigest()  # noqa: E731
    inscrites = polices_inscrites()
    out = []
    for rel in sorted(set(POLICES_FICHIERS.values())):
        src = POLICES_DIR / rel
        dest = _Path(_os.path.realpath(dossier_polices_utilisateur() / src.name))  # nom long
        if not dest.exists():
            faute = "non installee"
        elif md5(dest) != md5(src):
            faute = "installee, mais differente du depot"
        elif chemin_canonique(dest) not in inscrites:
            faute = "copiee, mais absente du registre utilisateur"
        else:
            faute = None
        out.append((src, dest, faute))
    return out


def polices_non_installees():
    """Les fautes d'etat_polices(), une phrase par police."""
    return [f"{src.name} : {faute}" for src, _, faute in etat_polices() if faute]


if not _os.environ.get("CNE_SANS_VERIF_POLICES"):
    _fautes = polices_non_installees()
    if _fautes:
        raise RuntimeError("polices de la charte : " + " ; ".join(_fautes)
                           + ". Lancer : python video/outils/installer_polices.py")

_CMAP_TITRE = None


def _cmap_titre():
    global _CMAP_TITRE
    if _CMAP_TITRE is None:
        from fontTools.ttLib import TTFont
        _CMAP_TITRE = set(TTFont(chemin_police(FONT_TITRE, "ULTRABOLD"), lazy=True).getBestCmap())
    return _CMAP_TITRE


# Un nombre : signe eventuel, chiffres et separateurs internes, unite collee.
NOMBRE_RE = _re.compile(r"[−+\-]?\d(?:[\d    .,]*\d)?"
                        r"(?:[    ]?[%€$£])?")


def morceaux_titre(s):
    """Decoupe un texte de titre en [(debut, fin, en_inter)] : les nombres,
    et tout caractere absent de Fraunces (espace fine insecable U+202F, U+2009,
    fleche), vont en Inter Display ; le reste en Fraunces."""
    inter = [False] * len(s)
    for m in NOMBRE_RE.finditer(s):
        for i in range(m.start(), m.end()):
            inter[i] = True
    cm = _cmap_titre()
    for i, c in enumerate(s):
        if c not in "\n" and ord(c) not in cm:
            inter[i] = True
    out, i = [], 0
    while i < len(s):
        j = i
        while j < len(s) and inter[j] == inter[i]:
            j += 1
        out.append((i, j, inter[i]))
        i = j
    return out

# --- Geometrie ---------------------------------------------------------------
# Cadre Manim : 14.222 x 8.0 unites pour du 16/9.
FW, FH = 14.222, 8.0

Y_TOP      = 3.05    # ancre "titre_haut"
Y_BOTTOM   = -3.30   # ancre "bas"
X_LEFT     = -6.30   # marge de securite gauche
X_RIGHT    = 6.30

PLOT_W     = 10.2    # aire de trace
PLOT_H     = 4.5
PLOT_C     = np.array([0.0, -0.35, 0.0])   # centre de l'aire de trace


def txt(s, size=SZ_BODY, color=INK, weight=NORMAL, font=None):
    """Texte courant : Inter (opsz 14) sous SZ_TITLE, Inter Display au-dela
    (nombres en grand). Graisse ramenee a la plus proche disponible."""
    if font is None:
        font = FONT_DISPLAY if size >= TITRE_DES else FONT
    if font in _GRAISSES:
        weight = _GRAISSES[font].get(str(weight).upper(), weight)
    if font == FONT_TITRE:
        return titre(s, size, color)
    return Text(s, font=font, font_size=size, color=color, weight=weight)


def titre(s, size=SZ_TITLE, color=INK):
    """Titre ou mot-cle : Fraunces 800 ; les nombres et les caracteres absents
    de Fraunces passent en Inter Display gras. `spans_inter` garde les plages
    pour make check (aucun chiffre compose en Fraunces)."""
    t2f, t2w, spans = {}, {}, []
    for a, b, inter in morceaux_titre(s):
        if inter:
            t2f[f"[{a}:{b}]"] = FONT_DISPLAY
            t2w[f"[{a}:{b}]"] = BOLD
            spans.append((a, b))
    t = Text(s, font=FONT_TITRE, font_size=size, color=color, weight=ULTRABOLD,
             t2f=t2f, t2w=t2w)
    t.spans_inter = spans
    t.texte_titre = s
    return t


def title_top(s):
    """Titre d'ancrage haut : discret, jamais concurrent du graphe."""
    t = titre(s, SZ_TITLE, INK)
    t.move_to([0, Y_TOP, 0])
    return t


def source_line(s):
    """Ligne de source en pied d'image. Petite, grise, jamais centree fort."""
    t = txt(s, SZ_SOURCE, MUTED)
    t.move_to([0, Y_BOTTOM - 0.30, 0])
    if t.width > FW - 1.6:
        t.scale_to_fit_width(FW - 1.6)
    return t


def legend_chip(s, color, size=SZ_LABEL):
    """Pastille de legende : carre de couleur + libelle."""
    dot = RoundedRectangle(width=0.26, height=0.26, corner_radius=0.06,
                           fill_color=color, fill_opacity=1, stroke_width=0)
    lab = txt(s, size, INK_SOFT)
    g = VGroup(dot, lab).arrange(RIGHT, buff=0.22)
    return g


def backdrop():
    """Fond + vignette haute tres douce. Pose une fois par scene."""
    base = Rectangle(width=FW + 0.2, height=FH + 0.2,
                     fill_color=BG, fill_opacity=1, stroke_width=0)
    glow = Rectangle(width=FW + 0.2, height=FH + 0.2, stroke_width=0)
    glow.set_fill(color=[BG_LIFT, BG, BG], opacity=0.85)
    glow.set_sheen_direction(UP)
    return VGroup(base, glow)


def fade_up(m, shift=0.28):
    """Entree maison : le texte monte de quelques pixels en apparaissant."""
    return FadeIn(m, shift=UP * shift)


def euro(v, decimals=0):
    """Montant en euros, dans la langue du rendu (voir nombres.py)."""
    import nombres
    return nombres.euro(v, decimals)


def pct(v, decimals=1):
    import nombres
    return nombres.pct(v, decimals)

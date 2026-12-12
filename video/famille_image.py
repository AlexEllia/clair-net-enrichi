"""Famille Image : une image fixe en Ken Burns (essai depuis le 11/12/2026).

Une image du dossier `images/` de son episode (`episodes/EPxxx/images/`) ou,
pour un plan d'essai du moteur, de `video/outils/essais/images/`, et de lui
seul (12/12/2026), inscrite au `credits.md` de ce dossier sous
une licence admise (domaine public, CC0, fourni par l'utilisateur). Elle couvre
l'image entiere et se deplace lentement d'un cadrage de depart a un cadrage
d'arrivee (zoom et centre), sur toute la duree du plan. Pour designer une
zone, le reste de l'image s'assombrit doucement, sans bulle ni fleche. Le
credit s'ecrit en petit en pied d'image.

Rendu : l'image est recadree a chaque image du film, a la resolution de
sortie, par une transformation affine en virgule flottante (PIL, bicubique) :
le mouvement ne saute pas d'un pixel a l'autre comme le ferait un
ImageMobject deplace par la camera Cairo. L'assombrissement et les degrades
de lisibilite (bandeau de pied, degrade du titre) sont composes dans le meme
tableau.
"""
import re
import unicodedata
from functools import lru_cache
from pathlib import Path

import numpy as np
from manim import LEFT, Animation, FadeIn, ImageMobject, VectorizedPoint, config, rate_functions

from style import BG, INK, INK_SOFT, FW, FH, txt

RACINE = Path(__file__).resolve().parent.parent
ESSAIS = RACINE / "video" / "outils" / "essais" / "images"


def dossier_images(seg):
    """Le seul dossier ou chercher les images d'un segment (decision
    d'Alexandre du 12/12/2026) : `images/` de son episode pour un segment
    d'episode (`_ep`, pose par briefs.with_voice), video/outils/essais/images/
    pour un plan d'essai (`"role": "essai"`, ou un identifiant `essai_...` :
    les references figees gardent leur segment d'origine) ; None sinon. Pas
    de dossier images/ a la racine."""
    if seg.get("_ep"):
        return Path(seg["_ep"]) / "images"
    if seg.get("role") == "essai" or str(seg.get("id", "")).startswith("essai_"):
        return ESSAIS
    return None


def _lieu(dossier):
    try:
        return dossier.relative_to(RACINE).as_posix() + "/"
    except ValueError:
        return dossier.as_posix() + "/"


def trouver(nom, dossier):
    """Le chemin de l'image dans `dossier`, ou None."""
    if nom and dossier is not None and (dossier / nom).is_file():
        return dossier / nom
    return None
LICENCES = ("domaine public", "cc0", "fourni par l'utilisateur")

ZOOM_MAX = 1.35        # par rapport a l'image qui couvre juste l'ecran
VITESSE_ZOOM = 0.04    # par seconde, au plus : un Ken Burns est lent
VITESSE_DEPL = 0.45    # unites d'ecran par seconde, au plus, au centre
ENTREE_RT = 0.8        # fondu d'arrivee de l'image
ZONE_RT = 0.9
IMMOBILE_MAX = 8.0     # s au plus sans zone nouvelle ni image nouvelle (11/12/2026)
MOTS_MAX = 3           # legende et titre compris, source et credit non compris
SZ_LEGENDE = 21          # l'assombrissement s'etablit en 0,9 s
SOMBRE = 0.58          # assombrissement hors de la zone designee
FLOU = 0.045           # largeur du bord doux, en part de la largeur d'ecran
SZ_CREDIT = 17
BANDEAU_OP = 0.80      # bandeau de pied : le fond de la charte a 80 %, bords francs
BANDEAU_MARGE = 0.20   # au-dessus de la ligne legende / credit : couvre l'entourage
                       # mesure par le controle de contraste (ANNEAU, 0,16)
CONTRASTE_MIN = 4.5    # texte contre les pixels rendus qui l'entourent (11/12/2026)


def _faute(sid, msg):
    raise SystemExit(f"{sid} : Image - {msg}")


def _plat(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode()
    return re.sub(r"\s+", " ", s.replace("’", "'")).strip().lower()


def lire_credits(chemin):
    """{fichier: {colonne: valeur}} lu dans le tableau d'un `credits.md`,
    colonnes nommees par l'en-tete (au moins Fichier, Auteur, Source,
    Licence ; d'autres, comme les liens, sont gardees telles quelles)."""
    chemin = Path(chemin)
    out, tete = {}, None
    if not chemin.exists():
        return out
    for ligne in chemin.read_text(encoding="utf-8").splitlines():
        if not ligne.strip().startswith("|"):
            tete = None
            continue
        cases = [c.strip() for c in ligne.strip().strip("|").split("|")]
        if tete is None:
            tete = [_plat(c) for c in cases]
            continue
        if all(set(c) <= set("-: ") for c in cases):
            continue
        d = dict(zip(tete, cases))
        f = d.get("fichier", "").strip("`")
        if f:
            out[f] = d
    return out


def credits_de(nom, dossier):
    """La ligne de credits de l'image, lue dans le credits.md de son dossier."""
    p = trouver(nom, dossier)
    return lire_credits(p.parent / "credits.md").get(nom) if p else None


def licence_admise(lic):
    return _plat(lic) in LICENCES


def verifier_image(nom, dossier):
    """Fautes d'une image : absente du dossier, absente des credits, licence
    non admise. [] si elle peut etre montree."""
    fautes = []
    if dossier is None:
        return ["image d'un segment sans episode ni role d'essai : aucun dossier d'images "
                "(episodes/EPxxx/images/, ou video/outils/essais/images/ pour un essai)"]
    if not nom:
        return [f"`image` manque : le nom d'un fichier de {_lieu(dossier)}"]
    p = trouver(nom, dossier)
    if p is None:
        return [f"{nom} introuvable dans {_lieu(dossier)}"]
    lieu = f"{_lieu(dossier)}credits.md"
    cr = credits_de(nom, dossier)
    if cr is None:
        fautes.append(f"{nom} absente de {lieu} : une image n'est montree qu'avec son "
                      f"auteur, sa source et sa licence")
    else:
        manque = [c for c in ("auteur", "source", "licence") if not cr.get(c)]
        if manque:
            fautes.append(f"{nom} : {lieu} ne dit pas {', '.join(manque)}")
        elif not licence_admise(cr["licence"]):
            fautes.append(f"{nom} : licence {cr['licence']!r} non admise (domaine public, CC0 "
                          f"ou fourni par l'utilisateur)")
    return fautes


@lru_cache(maxsize=4)
def _charger(chemin, w_max):
    """L'image en RGB flottant, reduite si elle depasse largement ce dont le
    zoom maximal a besoin (le recadrage de chaque image en est plus rapide)."""
    from PIL import Image as PImage
    im = PImage.open(chemin).convert("RGB")
    if im.width > w_max:
        h = round(im.height * w_max / im.width)
        im = im.resize((w_max, h), PImage.LANCZOS)
    return im


def _cadrage(c):
    z = float(c.get("zoom", 1.0))
    u, v = (float(x) for x in c.get("centre", [0.5, 0.5]))
    return z, u, v


class Plan:
    """Geometrie : quelle part de l'image l'ecran montre a un instant."""

    def __init__(self, w, h, dep, arr, t0, t1, utile=(0.0, 0.0, 1.0, 1.0)):
        self.w, self.h = w, h
        self.utile = tuple(float(x) for x in utile)
        wu = (self.utile[2] - self.utile[0]) * w
        hu = (self.utile[3] - self.utile[1]) * h
        # Unites d'ecran par pixel au zoom 1 : la partie utile couvre l'ecran.
        self.s0 = max(FW / wu, FH / hu)
        self.dep, self.arr = dep, arr
        self.t0, self.t1 = t0, t1

    def etat(self, t):
        a = 0.0 if self.t1 <= self.t0 else min(max((t - self.t0) / (self.t1 - self.t0), 0), 1)
        a = rate_functions.ease_in_out_sine(a)
        (z0, u0, v0), (z1, u1, v1) = self.dep, self.arr
        return z0 + (z1 - z0) * a, u0 + (u1 - u0) * a, v0 + (v1 - v0) * a

    def fenetre(self, t):
        """(u0, u1, v0, v1) : la part de l'image a l'ecran (v vers le bas)."""
        z, u, v = self.etat(t)
        hw = FW / (2 * self.s0 * z * self.w)
        hh = FH / (2 * self.s0 * z * self.h)
        return u - hw, u + hw, v - hh, v + hh

    def vers_ecran(self, t, u, v):
        z, uc, vc = self.etat(t)
        k = self.s0 * z
        return (u - uc) * self.w * k, (vc - v) * self.h * k


class KenBurns(Animation):
    """Tout le plan : le recadrage, le fondu d'arrivee, l'assombrissement des
    zones, les degrades de lisibilite. Anime un point invisible (pour le
    calendrier) et ecrit le tableau de pixels de `fond`."""

    def __init__(self, fond, plan, image, t_entree, zones, haut, bande, dur, **kw):
        self.fond, self.plan, self.image = fond, plan, image
        self.t_entree, self.zones, self.dur = t_entree, zones, dur
        self.haut = haut          # y (unites) du bas du bandeau de tete, ou None
        self.bande = bande        # y (unites) du haut du bandeau de pied
        super().__init__(VectorizedPoint(), rate_func=rate_functions.linear, **kw)

    def interpolate_mobject(self, alpha):
        self.fond.pixel_array = self.pixels(alpha * self.dur)

    def pixels(self, t):
        from PIL import Image as PImage
        W, H = config.pixel_width, config.pixel_height
        u0, u1, v0, v1 = self.plan.fenetre(t)
        im = self.image
        # Pixel (x, y) de la sortie -> pixel de l'image : affine en flottants.
        sx = (u1 - u0) * im.width / W
        sy = (v1 - v0) * im.height / H
        coef = (sx, 0.0, u0 * im.width + 0.5 * sx - 0.5,
                0.0, sy, v0 * im.height + 0.5 * sy - 0.5)
        out = im.transform((W, H), PImage.AFFINE, coef, resample=PImage.BICUBIC)
        a = np.asarray(out, dtype=np.float32) / 255.0
        noir = np.ones((H, W), dtype=np.float32)
        # Zones : hors de la zone designee, l'image s'assombrit doucement.
        d = self.sombre(t)
        if d is not None:
            niveau, rect = d
            x0, y0 = self.plan.vers_ecran(t, rect[0], rect[1])
            x1, y1 = self.plan.vers_ecran(t, rect[2], rect[3])
            px = lambda x: (x / FW + 0.5) * W
            py = lambda y: (0.5 - y / FH) * H
            f = FLOU * W
            xs = np.arange(W, dtype=np.float32) + 0.5
            ys = np.arange(H, dtype=np.float32) + 0.5
            ix = _doux(xs, px(x0), px(x1), f)
            iy = _doux(ys, py(y0), py(y1), f)
            noir *= 1.0 - niveau * (1.0 - iy[:, None] * ix[None, :])
        a *= noir[:, :, None]
        # Bandeaux (11/12/2026) : le fond de la charte a 80 %, sur toute la
        # largeur, bords francs ; en pied sous la ligne source / credit /
        # legende, en tete sous le titre quand il y en a un.
        bg = np.array(_rgb(BG), dtype=np.float32)
        y0 = int(round((0.5 - self.bande / FH) * H))
        a[y0:] = a[y0:] * (1 - BANDEAU_OP) + bg[None, None, :] * BANDEAU_OP
        if self.haut is not None:
            y1 = int(round((0.5 - self.haut / FH) * H))
            a[:y1] = a[:y1] * (1 - BANDEAU_OP) + bg[None, None, :] * BANDEAU_OP
        # Fondu d'arrivee depuis le fond de la charte.
        e = min(max((t - self.t_entree) / ENTREE_RT, 0.0), 1.0)
        e = rate_functions.smooth(e)
        if e < 1.0:
            a = a * e + bg[None, None, :] * (1 - e)
        rgba = np.empty((H, W, 4), dtype=np.uint8)
        rgba[:, :, :3] = np.clip(a * 255 + 0.5, 0, 255).astype(np.uint8)
        rgba[:, :, 3] = 255
        return rgba

    def sombre(self, t):
        """(niveau, rect) de l'assombrissement a l'instant t, ou None."""
        actif = [z for z in self.zones if z["t"] <= t]
        if not actif:
            return None
        z = actif[-1]
        u = min((t - z["t"]) / ZONE_RT, 1.0)
        u = rate_functions.smooth(u)
        if len(actif) == 1:
            return SOMBRE * u, z["rect"]
        p = actif[-2]["rect"]
        rect = [a + (b - a) * u for a, b in zip(p, z["rect"])]
        return SOMBRE, rect


def _doux(xs, a, b, f):
    """1 dans [a, b], 0 au-dela de f, raccord doux (smoothstep) entre les deux."""
    a, b = min(a, b), max(a, b)
    g = np.clip((xs - (a - f)) / f, 0, 1)
    d = np.clip(((b + f) - xs) / f, 0, 1)
    s = lambda x: x * x * (3 - 2 * x)
    return s(g) * s(d)


def _rgb(h):
    h = h.lstrip("#")
    return [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]


def Image(seg, cues):
    """Parametres du brief :
      image      nom d'un fichier du dossier images/ de l'episode (pour un
                 plan d'essai : video/outils/essais/images/), inscrit au
                 credits.md de ce dossier (domaine public, CC0, fourni par
                 l'utilisateur).
      cadre_utile [u0, v0, u1, v1] : la part de l'image qui est la photo,
                 sans les marges du tirage ou du scan (toute l'image par
                 defaut). Le cadrage n'en sort jamais.
      ken_burns  {"depart": {"zoom": 1.0, "centre": [u, v]},
                  "arrivee": {"zoom": 1.15, "centre": [u, v]}} ; u, v : un
                 point de l'image en part de sa largeur et de sa hauteur,
                 depuis le coin haut gauche, mis au centre de l'ecran. Zoom de
                 1 (la partie utile couvre juste l'ecran) a 1,35. u, v et les
                 zones se mesurent sur le fichier entier.
      zones      [{"rect": [u0, v0, u1, v1]}] : une zone designee par
                 l'assombrissement doux du reste, sur `zone_k`.
    Revelations : image (l'image arrive en fondu ; 0 par defaut), zone_k.
    Ancres d'overlay : lieu (legende facultative de lieu et de date, en
    petit en pied a gauche : « New York, 1920 »), titre_haut (facultatif),
    bas (la source). Trois mots au plus, legende et titre compris. Le credit
    s'ecrit seul en pied, a droite, lu dans le credits.md de l'image.
    """
    from components import Reveal, MIN_RT
    sid = seg.get("id", "?")
    mb = seg["manim_brief"]
    nom = mb.get("image")
    dossier = dossier_images(seg)
    fautes = verifier_image(nom, dossier)
    if fautes:
        _faute(sid, " ; ".join(fautes))
    kb = mb.get("ken_burns") or {}
    if "depart" not in kb or "arrivee" not in kb:
        _faute(sid, "`ken_burns` attend un cadrage de `depart` et un d'`arrivee` "
                    "({\"zoom\": z, \"centre\": [u, v]})")
    dep, arr = _cadrage(kb["depart"]), _cadrage(kb["arrivee"])
    zones_b = mb.get("zones") or []

    keys = ["image"] + [f"zone_{k}" for k in range(1, len(zones_b) + 1)]
    rev = Reveal(seg, cues, keys, t0=0.0, rt=ZONE_RT, margin=0.6)
    t_img = min(rev.t("image"), max(cues.dur - 1.0, 0.0))
    cues.meta["frame_end"] = 0.0
    cues.meta["first_data"] = t_img

    from PIL import Image as PImage
    chemin = trouver(nom, dossier)
    utile = [float(x) for x in mb.get("cadre_utile", [0.0, 0.0, 1.0, 1.0])]
    if len(utile) != 4 or not (0 <= utile[0] < utile[2] <= 1 and 0 <= utile[1] < utile[3] <= 1):
        _faute(sid, "`cadre_utile` attend [u0, v0, u1, v1], des parts de l'image entre 0 et 1")
    with PImage.open(chemin) as im0:
        w0, h0 = im0.size
    # Largeur utile : ce que montre le zoom maximal a la resolution de sortie.
    s0 = Plan(w0, h0, dep, arr, 0, 1, utile).s0
    besoin = int(np.ceil(config.pixel_width * ZOOM_MAX * (w0 * s0) / FW)) + 8
    image = _charger(str(chemin), min(w0, max(besoin, 64)))
    plan = Plan(image.width, image.height, dep, arr, t_img, cues.dur, utile)

    zones = []
    for k, z in enumerate(zones_b, 1):
        r = [float(x) for x in z.get("rect", [])]
        if len(r) != 4 or not (0 <= r[0] < r[2] <= 1 and 0 <= r[1] < r[3] <= 1):
            _faute(sid, f"zone_{k} : `rect` attend [u0, v0, u1, v1], des parts de l'image "
                        f"entre 0 et 1, u0 < u1 et v0 < v1")
        zones.append({"t": rev.t(f"zone_{k}"), "rect": r, "cle": f"zone_{k}"})
    if any(b["t"] < a["t"] for a, b in zip(zones, zones[1:])):
        _faute(sid, "les zones se designent dans l'ordre")

    # Credit, en petit en pied d'image, a droite ; au-dessus de la source
    # quand il y en a une.
    bas = any(ov.get("ancre") == "bas" for ov in seg.get("overlay_texte") or [])
    cr = credits_de(nom, dossier)
    auteur = cr["auteur"][:1].upper() + cr["auteur"][1:]
    texte = f"{auteur}, {cr['source']}, {_licence_affichee(cr['licence'])}"
    credit = txt(texte, size=SZ_CREDIT, color=INK_SOFT)
    credit.set_opacity(0.82)
    y = -FH / 2 + 0.30 + (0.46 if bas else 0.0)
    credit.move_to([FW / 2 - 0.35 - credit.width / 2, y + credit.height / 2, 0])
    credit.role, credit.nom = "libelle", f"credit {texte}"
    credit.set_z_index(60)
    # Le credit et la legende entrent avec l'image, pas avec le fondu du plan
    # (decision d'Alexandre du 12/12/2026, vu sur EP003 S20b : credit seul
    # sur fond noir pendant une seconde).
    cues.at(t_img, FadeIn(credit), rt=min(ENTREE_RT, max(cues.dur - t_img, MIN_RT)))
    cues.meta.setdefault("pas_avant", {})["lieu"] = t_img
    # Legende de lieu et de date : en petit, en pied a gauche, sur la ligne du
    # credit.
    cues.point("lieu", (-FW / 2 + 0.35, float(credit.get_center()[1])))
    cues.anchor_align["lieu"] = LEFT
    cues.anchor_widths["lieu"] = 4.5
    cues.anchor_colors["lieu"] = INK
    cues.meta.setdefault("tailles", {})["lieu"] = SZ_LEGENDE

    # Haut du bandeau de pied : juste au-dessus du credit et de la legende.
    h_leg = txt("Ag", size=SZ_LEGENDE).height
    bande = max(float(credit.get_top()[1]),
                float(credit.get_center()[1]) + h_leg / 2) + BANDEAU_MARGE

    fond = ImageMobject(np.zeros((4, 4, 4), dtype=np.uint8))
    fond.stretch_to_fit_width(FW).stretch_to_fit_height(FH).move_to([0, 0, 0])
    fond.set_z_index(-90)
    # Bandeau de tete : sous le titre (pose a Y_TOP par scenes.add_overlays),
    # avec la meme marge que celui du pied.
    from style import titre, Y_TOP, SZ_TITLE
    titres = [titre(ov.get("texte_fr", ""), SZ_TITLE) for ov in seg.get("overlay_texte") or []
              if ov.get("ancre") == "titre_haut"]
    haut = (Y_TOP - max(t.height for t in titres) / 2 - BANDEAU_MARGE) if titres else None
    kb_anim = KenBurns(fond, plan, image, t_img, zones, haut, bande, cues.dur)
    fond.pixel_array = kb_anim.pixels(0.0)
    cues.meta["fond"] = [fond]
    # Au calendrier : le mouvement lent de l'image court tout le plan.
    cues.at(0.0, kb_anim, rt=cues.dur)
    for z in zones:
        cues.at(z["t"], _Marque(), rt=min(ZONE_RT, max(cues.dur - z["t"], MIN_RT)))

    # La source se lit sur le bandeau, au-dessus d'une photo claire : en
    # INK_SOFT, MUTED n'y atteint pas 4,5:1 (contraste mesure au rendu).
    cues.meta["couleur_source"] = INK_SOFT
    cues.meta["image"] = {"nom": nom, "plan": plan, "zones": zones, "t": t_img,
                          "dur": cues.dur, "bande": bande,
                          "dep": dep, "arr": arr, "credit": texte}
    return VectorizedPoint()


def _licence_affichee(lic):
    p = _plat(lic)
    return {"domaine public": "domaine public", "cc0": "CC0",
            "fourni par l'utilisateur": "image fournie"}.get(p, lic)


class Porte(Animation):
    """Tient l'image parmi les objets animes (scenes.run_cues) : son tableau
    de pixels change a chaque image, ecrit par KenBurns."""

    def interpolate_mobject(self, alpha):
        pass


class _Marque(Animation):
    """Repere de calendrier : l'assombrissement d'une zone, dessine par
    KenBurns. Ne touche rien."""

    def __init__(self, **kw):
        super().__init__(VectorizedPoint(), **kw)

    def interpolate_mobject(self, alpha):
        pass


def fautes_image(seg, cues):
    """Ken Burns lent et dans l'image, zones visibles a leur heure, ancres
    admises. La licence est jugee a la construction (verifier_image)."""
    fautes = []
    info = cues.meta.get("image")
    if not info:
        return fautes
    plan = info["plan"]
    # Credit et legende : jamais affiches sans leur image (12/12/2026).
    for t, anims, rt in cues.items:
        for a in anims:
            nom = str(getattr(getattr(a, "mobject", None), "nom", ""))
            quoi = "credit affiche" if nom.startswith("credit ") else \
                "legende affichee" if nom.startswith("lieu ") else None
            if quoi and t < info["t"] - 1e-6:
                fautes.append(f"{quoi} a {t:.2f} s, avant son image ({info['t']:.2f} s)"
                              .replace(".", ","))
    for m in cues.static:
        nom = str(getattr(m, "nom", ""))
        if nom.startswith(("credit ", "lieu ")) and info["t"] > 1e-6:
            fautes.append(f"{'credit pose' if nom.startswith('credit ') else 'legende posee'} des "
                          f"0 s, avant son image ({info['t']:.2f} s)".replace(".", ","))
    from famille_scene import mots
    n_mots = 0
    for ov in seg.get("overlay_texte") or []:
        a = ov.get("ancre")
        if a not in ("lieu", "titre_haut", "bas"):
            fautes.append(f"overlay sur l'ancre {a!r} : une image ne porte qu'une legende de "
                          f"lieu et de date (lieu), un titre et une source ; elle designe par "
                          f"l'assombrissement, sans bulle ni fleche")
        elif a != "bas":
            n_mots += len(mots(ov.get("texte_fr", "")))
    if n_mots > MOTS_MAX:
        fautes.append(f"{n_mots} mots a l'ecran (legende et titre compris, source et credit non "
                      f"compris) : une image en montre {MOTS_MAX} au plus")
    # R6 pour une image (11/12/2026) : le mouvement lent fait vivre l'ecran,
    # mais pas plus de 8 s sans zone nouvelle ni image nouvelle.
    tops = [info["t"]] + [z["t"] for z in info["zones"]] + [info["dur"]]
    for a, b in zip(tops, tops[1:]):
        if b - a > IMMOBILE_MAX + 1e-6:
            fautes.append(f"image sans zone nouvelle de {a:.2f} a {b:.2f} s ({b - a:.2f} s) : "
                          f"{IMMOBILE_MAX:.0f} s au plus ; designe une zone ou change "
                          f"d'image".replace(".", ","))
    for nom, (z, u, v) in (("depart", info["dep"]), ("arrivee", info["arr"])):
        if not 1.0 - 1e-9 <= z <= ZOOM_MAX + 1e-9:
            fautes.append(f"ken_burns : zoom {z:g} au {nom} ; de 1 a {ZOOM_MAX:g}".replace(
                ".", ","))
    d = max(plan.t1 - plan.t0, 1e-6)
    (z0, u0, v0), (z1, u1, v1) = info["dep"], info["arr"]
    if abs(z1 - z0) / d > VITESSE_ZOOM + 1e-9:
        fautes.append(f"ken_burns : zoom de {z0:g} a {z1:g} en {d:.1f} s, trop vif "
                      f"({VITESSE_ZOOM:g} par seconde au plus)".replace(".", ","))
    k = plan.s0 * max(z0, z1)
    depl = np.hypot((u1 - u0) * plan.w * k, (v1 - v0) * plan.h * k)
    if depl / d > VITESSE_DEPL + 1e-9:
        fautes.append(f"ken_burns : deplacement de {depl:.1f} unites en {d:.1f} s, trop vif "
                      f"({VITESSE_DEPL:g} par seconde au plus)".replace(".", ","))
    if (z0, u0, v0) == (z1, u1, v1):
        fautes.append("ken_burns : depart et arrivee identiques ; l'image doit bouger")
    for i in range(21):
        t = plan.t0 + d * i / 20
        a0, a1, b0, b1 = plan.fenetre(t)
        u = plan.utile
        if a0 < u[0] - 1e-6 or a1 > u[2] + 1e-6 or b0 < u[1] - 1e-6 or b1 > u[3] + 1e-6:
            fautes.append(f"ken_burns : a {t:.1f} s le cadrage sort de l'image (bord vide) ; "
                          f"rapproche le centre du milieu ou zoome davantage".replace(".", ","))
            break
    for z in info["zones"]:
        for t in (z["t"], z["t"] + ZONE_RT, min(z["t"] + 2.5, cues.dur)):
            x0, y1 = plan.vers_ecran(t, z["rect"][0], z["rect"][1])
            x1, y0 = plan.vers_ecran(t, z["rect"][2], z["rect"][3])
            if x0 < -FW / 2 or x1 > FW / 2 or y0 < -FH / 2 or y1 > FH / 2:
                fautes.append(f"{z['cle']} : la zone sort de l'ecran a {t:.1f} s".replace(
                    ".", ","))
                break
            if (x1 - x0) * (y1 - y0) > 0.6 * FW * FH:
                fautes.append(f"{z['cle']} : la zone couvre plus de 60 % de l'ecran, elle ne "
                              f"designe rien")
                break
    return fautes


# --- Contraste, mesure sur les images rendues (decision du 11/12/2026) -------

def _lin(c):
    """sRGB (0-1) -> lineaire."""
    c = np.asarray(c, dtype=np.float64)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def _lum(rgb):
    """Luminance relative (WCAG) d'un tableau [..., 3] en sRGB 0-1."""
    l = _lin(rgb)
    return 0.2126 * l[..., 0] + 0.7152 * l[..., 1] + 0.0722 * l[..., 2]


ANNEAU = (0.04, 0.16)   # l'entourage d'un texte : de 0,04 a 0,16 unite de sa boite
CENTILE = 5             # on juge les 5 % de pixels les moins contrastes


def textes_a_juger(seg, dur, ep_dir=None):
    """[(nom, boite, couleur rgb, opacite, instant ou il est entierement pose)]
    de chaque texte du plan : titre, legende, source, credit."""
    import build
    cues = build.composer(seg, dur, ep_dir)
    fins = {}
    for t, anims, rt in cues.items:
        for a in anims:
            for y in build._deplier(a):
                m = getattr(y, "mobject", None)
                if m is not None:
                    fins[id(m)] = max(fins.get(id(m), 0.0), t + rt)
    out, vus = [], set()
    for m, t, a in build._objets(cues):
        if getattr(m, "role", None) != "libelle" or id(m) in vus:
            continue
        vus.add(id(m))
        sm = next(x for x in m.family_members_with_points() if x.get_fill_opacity() > 0)
        out.append((str(getattr(m, "nom", "texte")), build._boite(m),
                    np.array(sm.get_fill_color().to_rgb(), dtype=np.float64),
                    float(sm.get_fill_opacity()), fins.get(id(m), t)))
    return out


def fautes_contraste(seg, dur, video, ep_dir=None):
    """Le contraste entre chaque texte et les pixels rendus qui l'entourent,
    image par image, du moment ou le texte est pose a la fin du plan. Refuse
    sous 4,5:1 (WCAG AA). Renvoie (fautes, lignes du rapport)."""
    import subprocess
    import json
    textes = textes_a_juger(seg, dur, ep_dir)
    info = json.loads(subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
         "stream=width,height,r_frame_rate", "-of", "json", str(video)],
        capture_output=True, text=True, check=True).stdout)["streams"][0]
    W, H = int(info["width"]), int(info["height"])
    n, d = info["r_frame_rate"].split("/")
    fps = float(n) / float(d)
    k = W / FW

    def px(b, p):
        return (max(int((b[0] - p + FW / 2) * k), 0), min(int((b[1] + p + FW / 2) * k), W),
                max(int((FH / 2 - b[3] - p) * k), 0), min(int((FH / 2 - b[2] + p) * k), H))
    masques = []
    for nom, b, c, op, t0 in textes:
        x0, x1, y0, y1 = px(b, ANNEAU[1])
        i0, i1, j0, j1 = px(b, ANNEAU[0])
        m = np.ones((y1 - y0, x1 - x0), dtype=bool)
        m[j0 - y0:j1 - y0, i0 - x0:i1 - x0] = False
        masques.append((x0, x1, y0, y1, m))
    pire = [(np.inf, None) for _ in textes]
    proc = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(video), "-f", "rawvideo",
                             "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    taille, i = W * H * 3, 0
    while True:
        buf = proc.stdout.read(taille)
        if len(buf) < taille:
            break
        t = i / fps
        img = np.frombuffer(buf, dtype=np.uint8).reshape(H, W, 3)
        for j, ((nom, b, c, op, t0), (x0, x1, y0, y1, m)) in enumerate(zip(textes, masques)):
            if t < t0 - 1e-6:
                continue
            fond = img[y0:y1, x0:x1][m].astype(np.float64) / 255.0
            texte = op * c[None, :] + (1 - op) * fond      # compose comme au rendu
            lf, lt = _lum(fond), _lum(texte)
            r = (np.maximum(lf, lt) + 0.05) / (np.minimum(lf, lt) + 0.05)
            v = float(np.percentile(r, CENTILE))
            if v < pire[j][0]:
                pire[j] = (v, t)
        i += 1
    proc.wait()
    fautes, lignes = [], []
    for (nom, *_), (v, t) in zip(textes, pire):
        if t is None:
            continue
        ok = v >= CONTRASTE_MIN
        lignes.append(f"  contraste {v:5.2f}:1 au plus bas ({t:5.2f} s)  {nom[:60]}"
                      + ("" if ok else "   << REFUS"))
        if not ok:
            fautes.append(f"contraste {v:.2f}:1 a {t:.2f} s pour {nom!r} : "
                          f"{CONTRASTE_MIN:g}:1 au moins contre les pixels qui l'entourent"
                          .replace(".", ","))
    return fautes, lignes

# -*- coding: utf-8 -*-
"""Derive les polices fixes de la charte depuis les polices variables de
Google Fonts (assets/polices/*/source/), et ecrit assets/polices/PROVENANCE.md.

    python video/outils/deriver_polices.py

Charte du 05/12/2026 : Fraunces 800 pour les titres et les mots-cles,
Inter pour tout le reste (chiffres, etiquettes, encarts, source).

- Pango sous Windows gere mal les polices variables : chaque graisse
  employee devient un fichier fixe, axes figes.
- Taille optique (opsz) selon l'usage : Fraunces au maximum (titres et
  mots-cles seulement) ; Inter a opsz 14 (dessin pour petites tailles :
  etiquettes, graduations, sources, encarts) ; « Inter Display » a opsz 32
  pour les nombres en grand (taille >= SZ_TITLE, nombres d'un titre).
- Les chiffres de largeur egale (tnum) d'Inter sont figes dans la table
  cmap : ils valent partout (Manim, miniatures PIL) sans option a activer.
- Table STAT retiree des fichiers fixes : les familles s'appellent
  « Fraunces », « Inter », « Inter Display » pour Pango.
- Licence OFL 1.1 sans nom reserve : les fichiers derives gardent le nom
  de leur famille et sont accompagnes de OFL.txt.
"""
import hashlib
import subprocess
from pathlib import Path

from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

RACINE = Path(__file__).resolve().parents[2]
POL = RACINE / "assets" / "polices"
DEPOT = "https://github.com/google/fonts"
COMMIT = "4662aa00aa3cbe69de11428b65ead922c2ab9683"   # google/fonts, 04/12/2026

SOURCES = {
    "fraunces": ("fraunces/source/Fraunces[SOFT,WONK,opsz,wght].ttf",
                 "ofl/fraunces/Fraunces[SOFT,WONK,opsz,wght].ttf"),
    "inter": ("inter/source/Inter[opsz,wght].ttf", "ofl/inter/Inter[opsz,wght].ttf"),
}

# (source, fichier, famille, style, graisse, axes, figer tnum, usage)
DERIVES = [
    ("fraunces", "fraunces/Fraunces-ExtraBold.ttf", "Fraunces", "ExtraBold", 800,
     {"wght": 800, "opsz": 144, "SOFT": 0, "WONK": 0}, False,
     "titres et mots-cles"),
    ("inter", "inter/Inter-Regular.ttf", "Inter", "Regular", 400,
     {"wght": 400, "opsz": 14}, True, "texte courant, graduations, sources"),
    ("inter", "inter/Inter-SemiBold.ttf", "Inter", "SemiBold", 600,
     {"wght": 600, "opsz": 14}, True, "etiquettes, encarts, valeurs"),
    ("inter", "inter/Inter-Bold.ttf", "Inter", "Bold", 700,
     {"wght": 700, "opsz": 14}, True, "accents en petite taille"),
    ("inter", "inter/InterDisplay-SemiBold.ttf", "Inter Display", "SemiBold", 600,
     {"wght": 600, "opsz": 32}, True, "nombres en grand (>= SZ_TITLE)"),
    ("inter", "inter/InterDisplay-Bold.ttf", "Inter Display", "Bold", 700,
     {"wght": 700, "opsz": 32}, True, "nombres d'un titre en Fraunces"),
    ("inter", "inter/InterDisplay-ExtraBold.ttf", "Inter Display", "ExtraBold", 800,
     {"wght": 800, "opsz": 32}, True, "chiffre geant des miniatures"),
]


def figer_tnum(f):
    """Remplace dans la cmap chaque glyphe que la fonction tnum substitue
    (substitutions simples) par sa forme tabulaire. Renvoie le nombre de
    caracteres changes."""
    gsub = f["GSUB"].table
    index = {i for fr in gsub.FeatureList.FeatureRecord if fr.FeatureTag == "tnum"
             for i in fr.Feature.LookupListIndex}
    subst = {}
    for i in sorted(index):
        lk = gsub.LookupList.Lookup[i]
        for st in lk.SubTable:
            if lk.LookupType == 7:          # extension
                st = st.ExtSubTable
            if hasattr(st, "mapping"):
                subst.update(st.mapping)
    n = 0
    for t in f["cmap"].tables:
        if not t.isUnicode():
            continue
        for cp, g in list(t.cmap.items()):
            if g in subst:
                t.cmap[cp] = subst[g]
                n += 1
    return n


def nommer(f, famille, style, graisse):
    """Noms : famille typographique (16/17) = famille + style ; famille
    historique (1/2) a quatre styles : Regular et Bold dans la famille,
    les autres graisses en famille a part (« Inter SemiBold », Regular)."""
    ribbi = style in ("Regular", "Bold")
    fam1 = famille if ribbi else f"{famille} {style}"
    sty2 = style if ribbi else "Regular"
    complet = f"{famille} {style}" if style != "Regular" else famille
    ps = f"{famille.replace(' ', '')}-{style}"
    nt = f["name"]
    for nid in (1, 2, 3, 4, 6, 16, 17, 21, 22, 25):
        nt.removeNames(nameID=nid)
    for nid, val in ((1, fam1), (2, sty2), (3, f"{ps};clair-net-enrichi"), (4, complet), (6, ps),
                     (16, famille), (17, style)):
        nt.setName(val, nid, 3, 1, 0x409)
    os2 = f["OS/2"]
    os2.usWeightClass = graisse
    sel = os2.fsSelection & ~0b1100001     # italique, gras, regular
    sel |= (1 << 5) if style == "Bold" else (1 << 6) if ribbi else 0
    os2.fsSelection = sel
    f["head"].macStyle = 1 if style == "Bold" else 0


def git_sha(p):
    return subprocess.run(["git", "hash-object", str(p)], capture_output=True, text=True,
                          check=True).stdout.strip()


def md5(p):
    return hashlib.md5(Path(p).read_bytes()).hexdigest()


def main():
    lignes = [
        "# Provenance des polices de la charte",
        "",
        "Charte du 05/12/2026 : **Fraunces 800** pour les titres et les mots-cles, **Inter** pour "
        "tout le reste. Aucun nombre n'est compose en Fraunces (refuse par `make check`).",
        "",
        "Genere par `python video/outils/deriver_polices.py` : ne pas modifier a la main.",
        "",
        "## Sources",
        "",
        f"Depot {DEPOT}, commit `{COMMIT}` (04/12/2026). Licence : SIL Open Font License 1.1, "
        "sans nom reserve (`OFL.txt` dans chaque dossier).",
        "",
        "| Fichier | Chemin dans le depot | Octets | Empreinte git (blob) |",
        "|---|---|---|---|",
    ]
    for cle, (loc, dep) in SOURCES.items():
        p = POL / loc
        lignes.append(f"| `{loc}` | `{dep}` | {p.stat().st_size} | `{git_sha(p)}` |")
    for d in ("fraunces", "inter"):
        p = POL / d / "OFL.txt"
        lignes.append(f"| `{d}/OFL.txt` | `ofl/{d}/OFL.txt` | {p.stat().st_size} | `{git_sha(p)}` |")
    lignes += ["", "## Fichiers derives (axes figes)", "",
               "| Fichier | Famille | Style | Axes | Chiffres tabulaires figes | Usage | md5 |",
               "|---|---|---|---|---|---|---|"]
    for src, sortie, famille, style, graisse, axes, tnum, usage in DERIVES:
        # recalcTimestamp=False : la table head garde la date de la source,
        # pour que deux executions donnent les memes fichiers (memes md5).
        f = TTFont(POL / SOURCES[src][0], recalcTimestamp=False)
        f = instancer.instantiateVariableFont(f, axes, updateFontNames=False)
        n = figer_tnum(f) if tnum else 0
        nommer(f, famille, style, graisse)
        # Sans table STAT, DirectWrite (Pango sous Windows) nomme la famille
        # d'apres les noms 16/17 ; avec elle, il ajoute la taille optique
        # (« Fraunces 144pt »).
        if "STAT" in f:
            del f["STAT"]
        out = POL / sortie
        f.save(out)
        ax = ", ".join(f"{k} {v}" for k, v in axes.items())
        lignes.append(f"| `{sortie}` | {famille} | {style} | {ax} | "
                      f"{f'oui ({n} caracteres)' if tnum else 'non (aucun nombre en Fraunces)'} | "
                      f"{usage} | `{md5(out)}` |")
        print(f"{sortie} : {ax}" + (f", tnum fige sur {n} caracteres" if tnum else ""))
    lignes += ["", "Fraunces : SOFT 0 (valeur par defaut). WONK 0, choix d'Alexandre du "
               "05/12/2026 sur vignette : n, h, m droits. La valeur par defaut du fichier "
               "est WONK 1 (formes « penchees » des n, h, m aux grandes tailles optiques).", ""]
    (POL / "PROVENANCE.md").write_text("\n".join(lignes), encoding="utf-8")


if __name__ == "__main__":
    main()

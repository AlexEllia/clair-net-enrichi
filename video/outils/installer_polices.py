# -*- coding: utf-8 -*-
"""Installe les polices de la charte pour l'utilisateur Windows (sans droits
administrateur), comme Segoe UI l'est pour le systeme.

    python video/outils/installer_polices.py               installe ou met a jour
    python video/outils/installer_polices.py --verifier    dit ce qui manque
    python video/outils/installer_polices.py --desinstaller

Pourquoi (05/12/2026) : enregistrees par manimpango.register_font, les polices
du depot etaient rajoutees a la table de polices de Pango (DirectWrite) a
CHAQUE texte rendu (manimpango, cmanimpango.pyx, text2svg) : la memoire et les
ressources DirectWrite du processus grossissaient a chaque plan, jusqu'a
l'echec (800705af, puis ArrayMemoryError). Installees pour l'utilisateur,
Pango les trouve comme Segoe UI, sans rien recharger.

Les fichiers de assets/polices/ font foi : style.py refuse de demarrer si une
police installee manque ou differe de celle du depot (md5). Apres
`deriver_polices.py`, relancer ce script.
"""
import ctypes
import hashlib
import os
import shutil
import sys
import winreg
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE / "video"))
os.environ["CNE_SANS_VERIF_POLICES"] = "1"
import style  # noqa: E402

CLE = r"Software\Microsoft\Windows NT\CurrentVersion\Fonts"


def nom_complet(p):
    from fontTools.ttLib import TTFont
    return TTFont(p, lazy=True)["name"].getDebugName(4)


def md5(p):
    return hashlib.md5(Path(p).read_bytes()).hexdigest()


def prevenir_windows(p, ajouter):
    gdi = ctypes.WinDLL("gdi32")
    (gdi.AddFontResourceW if ajouter else gdi.RemoveFontResourceW)(str(p))
    u32 = ctypes.WinDLL("user32")
    res = ctypes.c_size_t()
    u32.SendMessageTimeoutW(0xFFFF, 0x001D, 0, 0, 0x0002, 1000, ctypes.byref(res))


def main():
    args = sys.argv[1:]
    if "--verifier" in args:
        fautes = style.polices_non_installees()
        print("\n".join(fautes) if fautes else "polices installees, identiques au depot")
        sys.exit(1 if fautes else 0)
    style.dossier_polices_utilisateur().mkdir(parents=True, exist_ok=True)
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, CLE) as cle:
        # Meme juge que style.py (style.etat_polices) : les deux ne peuvent
        # plus se contredire. Le registre recoit le chemin en nom long.
        for src, dest, faute in style.etat_polices():
            nom = f"{nom_complet(src)} (TrueType)"
            if "--desinstaller" in args:
                try:
                    winreg.DeleteValue(cle, nom)
                except FileNotFoundError:
                    pass
                if dest.exists():
                    prevenir_windows(dest, False)
                    dest.unlink()
                print(f"retiree : {dest.name}")
                continue
            if faute is None:
                print(f"{'deja a jour':12} {dest.name}  ({nom})")
                continue
            if dest.exists() and md5(dest) != md5(src):
                prevenir_windows(dest, False)
            if not dest.exists() or md5(dest) != md5(src):
                shutil.copyfile(src, dest)
            winreg.SetValueEx(cle, nom, 0, winreg.REG_SZ, str(dest))   # nom long
            prevenir_windows(dest, True)
            print(f"{'corrigee':12} {dest.name}  ({nom}) : etait {faute}")
    if "--desinstaller" not in args:
        fautes = style.polices_non_installees()
        print("\n".join(fautes) if fautes else "verifie : polices installees, identiques au depot")


if __name__ == "__main__":
    main()

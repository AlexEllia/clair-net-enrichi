# -*- coding: utf-8 -*-
"""Rend un plan dans un processus a part (appele par build.render_segment).

    python video/rendu_plan.py <commande.json>

Le fichier de commande donne seg, dur, out_dir, media_dir, width, height.
Le chemin du plan rendu est ecrit sur la derniere ligne de la sortie.

Filet de securite du 05/12/2026 : quand le processus se termine, Windows
reprend toute sa memoire, quelle que soit la cause d'une fuite (Manim, Pango,
DirectWrite). Un episode ou une non-regression ne cumulent plus d'un plan a
l'autre.
"""
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
os.environ["CNE_RENDU_ICI"] = "1"     # ce processus rend lui-meme, sans relancer


def main():
    c = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    import build
    dest = build.render_segment(c["seg"], c["dur"], Path(c["out_dir"]), Path(c["media_dir"]),
                                c["width"], c["height"])
    print(f"\nPLAN={dest}", flush=True)


if __name__ == "__main__":
    main()

# -*- coding: utf-8 -*-
"""Rendu de segments d'un episode avec leur voix, hors montage.

    python video/outils/rendre_segments.py EP003 S10 S20

Chaque segment est rendu en 1920x1080 tel que le build le rend (deux plans
enchaines compris), cale sur sa voix, puis muxe avec audio/Sxx.wav dans
episodes/EPxxx/video/pilotes/Sxx.mp4. Ni le montage (EPxxx.mp4, video/plans)
ni script.json ne sont touches. Les controles ne sont pas rejoues : lancer
`build.py --ep EPxxx --check` avant.
"""
import copy
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
PROJECT = ROOT.parent


def main():
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    import build
    import nombres
    from briefs import with_voice
    from timeline import load_durations, ajuster
    nombres.set_locale("fr")
    ep = sys.argv[1]
    ep_dir = PROJECT / "episodes" / ep
    script = json.loads((ep_dir / "script.json").read_text(encoding="utf-8"))
    durs = ajuster(script, load_durations(ep_dir / "audio" / "durations.json"))
    vdir = ep_dir / "video" / "pilotes"
    vdir.mkdir(parents=True, exist_ok=True)
    for sid in sys.argv[2:]:
        brut = next((s for s in script["segments"] if s["id"] == sid), None)
        if brut is None:
            raise SystemExit(f"{ep} : segment {sid} introuvable dans script.json")
        seg = with_voice(copy.deepcopy(brut), ep_dir)
        d = durs[sid]
        media = vdir / f"_manim_{sid}"
        raw = build.render_segment(seg, d.audio, vdir, media, 1920, 1080)
        plan = build.conform(raw, d, vdir / f"{sid}_image.mp4", round(d.total * build.FPS))
        raw.unlink(missing_ok=True)
        out = vdir / f"{sid}.mp4"
        build.sh(["ffmpeg", "-y", "-loglevel", "error", "-i", str(plan),
                  "-i", str(ep_dir / "audio" / f"{sid}.wav"),
                  "-af", f"apad=whole_dur={d.total:.3f}", "-c:v", "copy", "-c:a", "aac",
                  "-b:a", "192k", "-t", f"{d.total:.3f}", str(out)])
        plan.unlink(missing_ok=True)
        shutil.rmtree(media, ignore_errors=True)
        print(f"{sid} : {out} ({d.audio:.2f} s de voix, {d.total:.2f} s au total)", flush=True)


if __name__ == "__main__":
    main()

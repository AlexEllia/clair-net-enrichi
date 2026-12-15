# -*- coding: utf-8 -*-
"""Montage d'un episode : rendu des plans, collage, mixage.

    python video/build.py --ep EP001
    python video/build.py --ep EP001 --only S01 S26 --preview

La duree de chaque plan est celle de son fichier audio. Rien d'autre ne decide
du montage : le script fixe le contenu, la voix fixe le tempo.
"""

import argparse
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

PROJECT = ROOT.parent
FPS = 30


def sh(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8",
                       errors="replace", **kw)
    if r.returncode != 0:
        sys.stderr.write((r.stderr or "")[-4000:] + "\n")
        raise SystemExit(f"echec : {' '.join(str(c) for c in cmd[:6])}...")
    return r


def probe(path):
    r = sh(["ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "csv=p=0", str(path)])
    return float(r.stdout.strip())


# --- Rendu d'un plan ---------------------------------------------------------

def render_segment(seg, dur, out_dir, media_dir, width, height):
    """Rend le plan du segment. Un segment a deux plans (`plans`) est rendu
    plan par plan, puis enchaine en fondu (FONDU_PLANS) : meme nom de fichier,
    meme duree, l'audio et le montage n'en savent rien.

    Chaque plan est rendu dans un processus Python a part (video/rendu_plan.py,
    05/12/2026) : la memoire est rendue a Windows entre deux plans, quelle que
    soit la cause d'une fuite. CNE_RENDU_ICI=1 rend dans le processus courant
    (le processus enfant lui-meme, ou une mesure de memoire)."""
    import os
    if not os.environ.get("CNE_RENDU_ICI"):
        return _render_isole(seg, dur, out_dir, media_dir, width, height)
    from briefs import sous_plans, FONDU_PLANS
    sp = sous_plans(seg, dur)
    if sp:
        (pa, _, da), (pb, debut_b, db) = sp[0]
        a = _render_un(pa, da, out_dir, media_dir, width, height)
        b = _render_un(pb, db, out_dir, media_dir, width, height)
        dest = out_dir / f"{seg['id']}.mp4"
        sh(["ffmpeg", "-y", "-loglevel", "error", "-i", str(a), "-i", str(b),
            "-filter_complex",
            f"[0:v]fps={FPS},format=yuv420p[a];[1:v]fps={FPS},format=yuv420p[b];"
            f"[a][b]xfade=transition=fade:duration={FONDU_PLANS}:offset={debut_b:.4f}",
            "-r", str(FPS), "-c:v", "libx264", "-preset", "medium", "-crf", "14",
            "-pix_fmt", "yuv420p", "-an", str(dest)])
        a.unlink(missing_ok=True)
        b.unlink(missing_ok=True)
        return dest
    return _render_un(seg, dur, out_dir, media_dir, width, height)


def _render_isole(seg, dur, out_dir, media_dir, width, height):
    """Lance video/rendu_plan.py et rend sa sortie comme si le rendu avait eu
    lieu ici (stdout et stderr recopies, dans cet ordre, une fois fini)."""
    import os
    import tempfile
    Path(out_dir).mkdir(parents=True, exist_ok=True)
    fd, cmd = tempfile.mkstemp(prefix=f"rendu_{seg['id']}_", suffix=".json")
    os.close(fd)
    cmd = Path(cmd)
    try:
        cmd.write_text(json.dumps({"seg": seg, "dur": dur, "out_dir": str(out_dir),
                                   "media_dir": str(media_dir), "width": width,
                                   "height": height}, ensure_ascii=False), encoding="utf-8")
        env = dict(os.environ, CNE_RENDU_ICI="1", PYTHONIOENCODING="utf-8")
        r = subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "rendu_plan.py"), str(cmd)],
                           capture_output=True, text=True, encoding="utf-8", errors="replace",
                           env=env)
    finally:
        cmd.unlink(missing_ok=True)
    lignes = (r.stdout or "").rstrip("\n").split("\n")
    plan = lignes[-1][len("PLAN="):] if lignes and lignes[-1].startswith("PLAN=") else None
    sortie = "\n".join(lignes[:-1] if plan else lignes).strip("\n")
    if sortie:
        print(sortie, flush=True)
    if r.stderr:
        sys.stderr.write(r.stderr)
        sys.stderr.flush()
    if r.returncode != 0 or not plan:
        raise RuntimeError(f"rendu de {seg['id']} : le processus de rendu a echoue "
                           f"(code {r.returncode}). Fin de sa sortie d'erreur :\n"
                           f"{(r.stderr or '')[-3000:]}")
    return Path(plan)


def _render_un(seg, dur, out_dir, media_dir, width, height):
    from manim import tempconfig
    from scenes import SegmentScene
    from style import BG

    dest = out_dir / f"{seg['id']}.mp4"
    with tempconfig({
        "pixel_width": width,
        "pixel_height": height,
        "frame_rate": FPS,
        "media_dir": str(media_dir),
        "output_file": seg["id"],
        "disable_caching": True,
        "flush_cache": True,
        "verbosity": "ERROR",
        "progress_bar": "none",
        "background_color": BG,
    }):
        scene = SegmentScene(seg=seg, dur=dur,
                             anchors_path=out_dir / f"{seg['id']}.anchors.json")
        scene.render()
        src = Path(scene.renderer.file_writer.movie_file_path)
    shutil.move(str(src), str(dest))
    # Plan Image : le contraste de chaque texte se mesure sur les images
    # rendues, du debut a la fin du plan (famille_image, 11/12/2026). Bloquant.
    if (seg.get("manim_brief") or {}).get("composant") == "Image":
        from famille_image import fautes_contraste
        fautes, lignes = fautes_contraste(seg, dur, dest)
        print(f"{seg['id']} : contraste des textes, mesure au rendu", flush=True)
        for x in lignes:
            print(_ascii(x), flush=True)
        if fautes:
            raise SystemExit(_ascii(f"{seg['id']} : REFUS - " + " ; ".join(fautes)))
    return dest


def _ascii(s):
    """Une ligne de journal en ASCII, comme les autres messages du moteur : les
    textes cites (« New York », « donnee ») s'y ecrivent sans accent ni
    guillemet francais, lisibles quel que soit l'encodage du lecteur
    (PowerShell 5.1 lit un journal sans BOM en cp1252)."""
    import unicodedata
    s = str(s).replace("\u00ab ", '"').replace(" \u00bb", '"').replace("\u00ab", '"').replace("\u00bb", '"').replace("\u2019", "'")
    s = s.replace("\u202f", " ").replace("\u00a0", " ").replace("\u2192", "->")
    s = unicodedata.normalize("NFKD", s)
    return "".join(c for c in s if not unicodedata.combining(c)).encode(
        "ascii", "replace").decode("ascii")


def conform(src, d, dest, frames):
    """Cale le plan sur sa voix puis tient la derniere image pendant le silence.

    Le rendu est coupe a `d.audio` - rien ne bouge apres le dernier mot - puis
    la derniere image est clonee jusqu'a la fin du plan. Un rendu trop court est
    prolonge de la meme facon.

    La longueur est donnee en images, pas en secondes : `frames` vient des
    bornes absolues de la timeline arrondies a l'image, pour que les arrondis
    ne s'accumulent pas d'un plan a l'autre."""
    sh(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src),
        "-vf", f"trim=duration={d.audio:.3f},setpts=PTS-STARTPTS,"
               f"tpad=stop_mode=clone:stop_duration={d.total + 3:.3f}",
        "-r", str(FPS), "-frames:v", str(frames),
        "-c:v", "libx264", "-preset", "medium", "-crf", "18",
        "-pix_fmt", "yuv420p", "-an", str(dest)])
    return dest


# --- Montage -----------------------------------------------------------------

def concat(paths, dest, extra=None):
    lst = dest.parent / (dest.stem + "_list.txt")
    lst.write_text("".join(f"file '{Path(p).resolve().as_posix()}'\n" for p in paths), encoding="utf-8")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0",
           "-i", str(lst)] + (extra or []) + [str(dest)]
    sh(cmd)
    lst.unlink(missing_ok=True)
    return dest


def voice_track(ep_dir, order, durations, dest):
    """Les voix bout a bout, chacune suivie de sa respiration."""
    tmp = dest.parent / "_silences"
    tmp.mkdir(exist_ok=True)
    parts = []
    for sid in order:
        parts.append(ep_dir / "audio" / f"{sid}.wav")
        sil = durations[sid].silence
        if sil > 0:
            p = tmp / f"sil_{sil:.3f}.wav"
            if not p.exists():
                sh(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi",
                    "-i", "anullsrc=r=44100:cl=mono", "-t", f"{sil:.3f}",
                    "-c:a", "pcm_s16le", str(p)])
            parts.append(p)
    # Re-encodage en PCM plutot que -c copy : les silences et les voix doivent
    # partager le meme format, et la duree des silences doit etre exacte.
    concat(parts, dest, extra=["-c:a", "pcm_s16le", "-ar", "44100", "-ac", "1"])
    shutil.rmtree(tmp, ignore_errors=True)
    return dest


def _md5_variants(data):
    """Empreintes md5 d'un meme contenu en fins de ligne d'origine, LF et
    CRLF : git rend le catalogue en CRLF sur Windows et le garde en LF, sans
    que son contenu change."""
    import hashlib
    lf = data.replace(b"\r\n", b"\n")
    return {hashlib.md5(v).hexdigest() for v in (data, lf, lf.replace(b"\n", b"\r\n"))}


def _catalogue_commit(md5):
    """(commit, date) de la version de video/CATALOGUE.md dont l'empreinte est
    `md5`, cherchee dans l'historique git - lecture seule. None si aucune."""
    try:
        log = subprocess.run(["git", "log", "--format=%h %ad", "--date=short", "--",
                              "video/CATALOGUE.md"], cwd=PROJECT, capture_output=True,
                             text=True, timeout=20)
        for line in log.stdout.split("\n"):
            if not line.strip():
                continue
            h, date = line.split(" ", 1)
            blob = subprocess.run(["git", "show", f"{h}:video/CATALOGUE.md"], cwd=PROJECT,
                                  capture_output=True, timeout=20)
            if blob.returncode == 0 and md5 in _md5_variants(blob.stdout):
                return h, date
    except (OSError, subprocess.SubprocessError):
        pass
    return None


def check_catalogue(ep, script):
    """Le script a-t-il ete ecrit contre la version actuelle du catalogue ?

    Chaque script.json porte meta.catalogue_md5, l'empreinte de
    video/CATALOGUE.md que la redaction a lu. Un ecart n'est pas bloquant :
    le catalogue a change depuis, et le script peut ne plus en suivre toutes
    les regles. Renvoie la ligne a afficher dans le rapport de make check.
    """
    want = str((script.get("meta") or {}).get("catalogue_md5") or "").strip().lower()
    if not want:
        return "catalogue : le script ne porte pas meta.catalogue_md5, version d'origine inconnue"
    if want in _md5_variants((ROOT / "CATALOGUE.md").read_bytes()):
        return f"catalogue : script ecrit contre la version actuelle ({want[:8]})"
    found = _catalogue_commit(want)
    if found:
        where = (f"celle du commit {found[0]} ({found[1]}) ; ce qui a change depuis : "
                 f"git diff {found[0]} -- video/CATALOGUE.md")
    else:
        where = "une version absente de l'historique git (catalogue non commite ?)"
    msg = (f"{ep} : le script a ete ecrit contre une autre version du catalogue - {where}. "
           f"Il peut ne plus en suivre toutes les regles.")
    from timeline import warn
    warn(msg)
    return f"catalogue : AUTRE VERSION ({want[:8]}) - {where}"


def check_revelations(segments, durations, plans_dir=None, sources=(), ep_dir=None):
    """Deux defauts distincts des plans manim :

    - l'ouverture inerte : le cadre est construit, aucune donnee ne bouge
      encore (correctif : premiere donnee plus tot dans le script) ;
    - R6, les temps morts internes de plus de 4 s entre la premiere donnee et
      la derniere revelation (correctif : rapprocher ou ajouter des
      revelations).

    R6 se juge sur ce que voit le spectateur : quand le plan est deja rendu
    (`plans_dir`/Sxx.mp4) et plus recent que `sources` (script, durees de la
    voix), ses temps morts sont mesures en pixels (densite.py)
    et ce sont eux qui declenchent l'avertissement. Sinon, ou en complement,
    le calendrier : exact quand le composant se construit (animations
    reellement posees, overlays compris), estime depuis le script sinon. La
    mesure en pixels voit un temps mort ~0,5 s plus long que le calendrier :
    un fondu adouci ne se voit qu'a ~20 % d'opacite."""
    import contextlib
    import io
    from briefs import resolve, still_times, opening, MAX_STILL, with_voice
    from components import COMPONENTS, Cues
    from scenes import add_overlays
    import densite

    rows = []
    a_plat = []
    for s in segments:
        try:
            sp = plans_du_segment(s, durations[s["id"]].audio, ep_dir) \
                if s.get("type_visuel") == "manim" else None
        except SystemExit:
            continue
        if sp:
            a_plat += [(plan, d, False) for plan, _, d in sp[0]]
        else:
            a_plat.append((s, durations[s["id"]].audio, True))
    for s, dur, entier in a_plat:
        if not (s.get("manim_brief") or {}).get("revelations"):
            continue
        if ep_dir is not None and entier:
            s = with_voice(s, ep_dir)
        intervals, target, meta = None, s, None
        try:
            with contextlib.redirect_stderr(io.StringIO()):
                target, fam = resolve(s, dur, log=False)
                cues = Cues(dur)
                cues.anchors = {o["ancre"] for o in s.get("overlay_texte") or []}
                COMPONENTS[fam](target, cues)
                add_overlays(s, cues, "manim")
            intervals = [(t, t + rt) for t, _, rt in cues.items]
            meta = cues.meta
        except SystemExit:
            pass
        op = opening(target, meta, dur)
        stills = still_times(target, dur, intervals)
        pixels, perime = None, False
        plan = plans_dir / f"{s['id']}.mp4" if plans_dir and entier else None
        if plan is not None and plan.exists():
            # Un rendu plus ancien que le script ou que la voix montre un autre
            # plan : on ne le mesure pas, le calendrier fait foi.
            perime = any(p.exists() and plan.stat().st_mtime < p.stat().st_mtime
                         for p in sources)
            if not perime:
                times = sorted(float(r["t_rel_s"]) for r in s["manim_brief"]["revelations"])
                first = op[1] if op and op[1] is not None else times[0]
                pixels = densite.plages_plan(plan, first, times[-1])
        rows.append((s["id"], op, stills, intervals is None, pixels, perime))

    print(f"\n  plans manim : ouverture inerte et temps morts internes (> {MAX_STILL:.0f} s)")
    print(f"  {'seg':<4} {'cadre':>6} {'1re donnee':>11} {'ouverture':>10}  "
          f"{'R6, calendrier':<34} {'R6, pixels du plan rendu':<28} calendrier")
    for sid, op, stills, est, pixels, perime in rows:
        f, d, inert, _ = op if op else (0, 0, 0, est)
        internal = "; ".join(f"{l:.2f} s ({a} -> {b})" for a, b, _, l in stills) or "-"
        if perime:
            vu = "rendu perime, non mesure"
        elif pixels is None:
            vu = "pas de rendu"
        else:
            vu = "; ".join(f"{l:.1f} s a {a:.1f} s" for a, l in pixels) or "-"
        print(f"  {sid:<4} {f:5.2f}s {d:10.2f}s {inert:9.2f}s  {internal:<34} {vu:<28} "
              f"{'estime' if est else 'exact'}")
        if inert > MAX_STILL:
            print(f"[ATTENTION] {sid} : ouverture inerte de {inert:.2f} s", file=sys.stderr)
        if pixels is not None:
            for a, l in pixels:
                print(f"[ATTENTION] {sid} : ecran fige {l:.1f} s a partir de {a:.1f} s "
                      f"(R6, mesure en pixels sur le plan rendu)", file=sys.stderr)
        else:
            for a, b, _, l in stills:
                print(f"[ATTENTION] {sid} : ecran fige {l:.2f} s entre {a!r} et {b!r} "
                      f"(R6, calendrier : aucun plan rendu a jour a mesurer)", file=sys.stderr)
    if any(r[3] for r in rows):
        print("  estime = segment pas encore traduit : type de chaque partie devine sur son "
              "nom ; une barre monte jusqu'a 6 s avant son mot, une courbe, une aire ou une "
              "bande est supposee ne rien anticiper (prudent)")
    if any(r[4] is not None for r in rows):
        print("  R6 se juge en pixels quand le plan est rendu (video/densite.py) : un fondu ne "
              "se voit qu'a ~20 % d'opacite, la mesure compte donc ~0,5 s de plus que le "
              "calendrier.")


CHAINE = ("mention", "ecran_fin")


def _famille(s):
    """Nom de la famille d'un plan manim pour les rapports ; « A + B » pour un
    segment a deux plans."""
    mb = s.get("manim_brief") or {}
    if isinstance(mb.get("plans"), list):
        return " + ".join(str(p.get("composant", "?")) for p in mb["plans"] if isinstance(p, dict))
    return mb.get("composant", "manim")


def check_chaine(segments):
    """Un plan de chaine (mention, ecran_fin) est compose par le moteur seul :
    il ne porte ni manim_brief ni overlay_texte. Bloquant, au check comme au
    build. Renvoie la ligne du rapport."""
    fautes = [f"{s['id']} ({s['type_visuel']}) porte {k}" for s in segments
              if s.get("type_visuel") in CHAINE
              for k in ("manim_brief", "overlay_texte") if s.get(k)]
    if fautes:
        raise SystemExit("plans de chaine : " + " ; ".join(fautes)
                         + " - ni manim_brief ni overlay_texte (video/CATALOGUE.md)")
    n = sum(1 for s in segments if s.get("type_visuel") in CHAINE)
    return f"plans de chaine : {n}, sans brief ni overlay" if n else "plans de chaine : aucun"


class _SceneMuette:
    """Tient lieu de scene pour composer un plan de chaine sans le rendre."""

    def add(self, *m):
        return self


def _visible(anim):
    """L'animation touche-t-elle quelque chose qui se voit ? Un encart pose
    hors de l'image (quatrieme encart « centre ») s'anime sans rien montrer."""
    from style import FW, FH
    m = getattr(anim, "mobject", None)
    if m is None:
        return False
    try:
        x, y = m.get_center()[:2]
    except Exception:
        return True
    return abs(x) <= FW / 2 and abs(y) <= FH / 2


def composer(seg, dur, ep_dir=None):
    """Le calendrier du plan (Cues) tel que la scene le jouera, sans rendu."""
    import contextlib
    import io
    from briefs import resolve, with_voice
    from components import COMPONENTS, Cues
    from scenes import add_overlays

    if isinstance((seg.get("manim_brief") or {}).get("plans"), list):
        raise SystemExit(f"{seg.get('id')} : segment a deux plans - chaque plan se compose "
                         f"seul (build.plans_du_segment)")
    if ep_dir is not None and "_ep" not in seg:
        seg = with_voice(seg, ep_dir)
    visual = seg["type_visuel"]
    cues = Cues(dur)
    cues.anchors = {o["ancre"] for o in seg.get("overlay_texte") or []}
    with contextlib.redirect_stderr(io.StringIO()):
        if visual in CHAINE:
            import plans_chaine
            getattr(plans_chaine, visual)(_SceneMuette(), seg, dur, cues)
        else:
            if visual == "manim":
                target, fam = resolve(seg, dur, log=False)
                COMPONENTS[fam](target, cues)
            add_overlays(seg, cues, visual)
    return cues


def plans_du_segment(seg, dur, ep_dir=None):
    """None pour un segment ordinaire ; pour un segment a deux plans,
    ([(plan, debut, duree)] x 2, infos) - voir briefs.sous_plans. La voix
    reelle est lue ici quand `ep_dir` est donne."""
    from briefs import sous_plans, with_voice
    if not isinstance((seg.get("manim_brief") or {}).get("plans"), list):
        return None
    if ep_dir is not None and "_ep" not in seg:
        seg = with_voice(seg, ep_dir)
    return sous_plans(seg, dur)


def _fautes_plans(infos):
    """Ce que la decoupe elle-meme a de fautif."""
    out = []
    if infos["aligne"] is False:
        out.append("declencheur du second plan introuvable dans l'alignement de la voix : il "
                   "entre sur son `t_rel_s` estime")
    for nom in infos["avant"]:
        out.append(f"plan b : {nom} est ecrit avant l'entree du plan "
                   f"({infos['debut_b']:.2f} s)")
    return out


def calendrier_nouveaute(seg, dur, ep_dir=None):
    """[(debut, fin)] de tout ce qui arrive a l'ecran pendant le plan, tel que
    le moteur le posera : revelations, etiquettes, overlays, mises en avant,
    argent qui circule. Ne compte pas : ce qui s'anime hors de l'image.
    Segment a deux plans : les deux calendriers bout a bout, sur la ligne de
    temps du segment, et le fondu enchaine entre eux."""
    sp = plans_du_segment(seg, dur, ep_dir)
    if sp:
        from briefs import FONDU_PLANS
        out = [(sp[1]["debut_b"], sp[1]["debut_b"] + FONDU_PLANS)]
        for plan, t0, d in sp[0]:
            out += [(a + t0, min(b, d) + t0) for a, b in calendrier_nouveaute(plan, d)]
        return sorted(out)
    cues = composer(seg, dur, ep_dir)
    out = []
    for t, anims, rt in cues.items:
        if t >= dur:
            continue
        if any(_visible(a) for a in anims):
            out.append((t, min(t + rt, dur)))
    return sorted(out)


def check_nouveaute(segments, durations, ep_dir):
    """Controle bloquant : aucun intervalle de plus de 4 s sans element
    nouveau, du debut a la fin de la voix de chaque plan, quel que soit son
    type_visuel. Jugee au calendrier du moteur, sans rendu.

    Renvoie (lignes du rapport, fautes) ; l'appelant refuse s'il y a des
    fautes. L'ecran de fin est juge sur toute sa duree, prolongation comprise."""
    from briefs import _gaps, MAX_STILL
    lignes, fautes = [], []
    for s in segments:
        sid, visual = s["id"], s["type_visuel"]
        if visual == "mention":
            # Exception inscrite au catalogue : la carte de mention est une
            # respiration, exclue de R6 au check comme en pixels.
            lignes.append(f"  {sid:<4} {visual:<15} exclue de R6 (exception du catalogue)")
            continue
        if visual == "ecran_fin":
            # Anime par construction jusqu'a la derniere image (courbe
            # parcourue, pictogrammes en derive) : ces mouvements continus ne
            # sont pas au calendrier. Il se juge en pixels, au controle final.
            lignes.append(f"  {sid:<4} {visual:<15} anime en continu par le moteur, juge en "
                          f"pixels au controle final")
            continue
        d = durations[sid]
        dur = d.total if visual == "ecran_fin" else d.audio
        kind = _famille(s) \
            if visual == "manim" else visual
        try:
            cal = calendrier_nouveaute(s, dur, ep_dir)
        except SystemExit as e:
            fautes.append(f"{sid} ({kind}) : calendrier impossible a etablir - {e}")
            lignes.append(f"  {sid:<4} {kind:<15} calendrier impossible")
            continue
        trous = [(a, b) for a, b in _gaps(cal, 0.0, dur) if b - a > MAX_STILL]
        tous = _gaps(cal, 0.0, dur)
        pire = max(tous, key=lambda g: g[1] - g[0]) if tous else (0.0, 0.0)
        lignes.append(f"  {sid:<4} {kind:<15} {len(cal):3d} arrivees, plus long intervalle "
                      f"{pire[1] - pire[0]:5.2f} s (de {pire[0]:.2f} a {pire[1]:.2f} s)"
                      + ("   << REFUS" if trous else ""))
        for a, b in trous:
            fautes.append(f"{sid} ({kind}) : {b - a:.2f} s sans element nouveau, "
                          f"de {a:.2f} a {b:.2f} s")
    return lignes, fautes


def _boite(m):
    return (float(m.get_left()[0]), float(m.get_right()[0]),
            float(m.get_bottom()[1]), float(m.get_top()[1]))


def _chevauche(a, b, marge=0.03):
    """Deux boites (x0, x1, y0, y1) se recouvrent-elles de plus de `marge` ?"""
    return (min(a[1], b[1]) - max(a[0], b[0]) > marge
            and min(a[3], b[3]) - max(a[2], b[2]) > marge)


def _proche(a, b, marge):
    """Deux boites sont-elles a moins de `marge` l'une de l'autre ?"""
    return (max(a[0], b[0]) - min(a[1], b[1]) < marge
            and max(a[2], b[2]) - min(a[3], b[3]) < marge)


def _objets(cues):
    """[(objet, premier instant, animation)] de tout ce que le plan pose, les
    groupes d'animations deplies. Les particules qui circulent (Courant) n'ont
    pas de place fixe : leur chemin, deja compte, les represente."""
    from components import Courant
    out, vus = [], set()

    def voir(a, t):
        sous = getattr(a, "animations", None)
        if sous:
            for x in sous:
                voir(x, t)
            return
        m = getattr(a, "mobject", None)
        if m is None or isinstance(a, Courant):
            return
        out.append((m, t, a))

    for t, anims, _ in sorted(cues.items, key=lambda c: c[0]):
        for a in anims:
            voir(a, t)
    for m in cues.static:
        out.append((m, 0.0, None))
    return out


def _nom_element(m):
    x, y = m.get_center()[:2]
    return f"{type(m).__name__} du graphique en ({x:.1f} ; {y:.1f})"


VISIBLE = 0.2          # sous 20 % d'opacite, un objet ne se voit pas (densite.py)
ECHANTILLONS_S = 12    # images examinees par seconde d'animation


def _est_texte(m):
    """Un texte : libelle, encart, ou tout objet qui porte des lettres ou des
    chiffres (valeur, compteur, montant)."""
    from manim import Text, MarkupText
    if getattr(m, "role", None) in ("libelle", "encart"):
        return True
    return any(isinstance(x, (Text, MarkupText)) for x in m.get_family())


def _opacite(m):
    o = 0.0
    for sm in m.family_members_with_points():
        o = max(o, float(sm.get_fill_opacity()))
        if sm.get_stroke_width() > 1e-3:
            o = max(o, float(sm.get_stroke_opacity()))
    return o


def _pieces(m, texte):
    """Ce qui se juge separement : un texte d'un bloc ; un groupe graphique
    piece par piece (les points d'un histogramme, les tranches d'une colonne)."""
    if texte or len(m.submobjects) < 2 or m.has_points():
        return [m]
    return list(m.submobjects)


def _zones(pc, texte):
    """Ce qu'occupe vraiment une piece : sa boite, ou, pour un trait sans
    remplissage (lien, ligne, arc), une suite de petites boites le long du
    trait - la boite d'un trait en biais couvre surtout du vide."""
    b = _boite(pc)
    if texte or not pc.has_points() or (b[1] - b[0] < 0.3 or b[3] - b[2] < 0.3):
        return [b]
    if pc.get_fill_opacity() > 1e-3 or pc.get_stroke_width() <= 1e-3:
        return [b]
    e = 0.05
    out = []
    for f in [i / 24 for i in range(25)]:
        q = pc.point_from_proportion(f)
        out.append((q[0] - e, q[0] + e, q[1] - e, q[1] + e))
    return out


def _deplier(a):
    sous = getattr(a, "animations", None)
    if sous:
        return [x for y in sous for x in _deplier(y)]
    return [a]


def _nom_mobile(m, a=None):
    if getattr(m, "nom", None):
        return m.nom
    texte = getattr(m, "text", None)
    if texte:
        return f"« {texte} »"
    x, y = m.get_center()[:2]
    de = f" ({type(a).__name__})" if a is not None else ""
    return f"{type(m).__name__}{de} en ({x:.1f} ; {y:.1f})"


def mouvements(seg, dur, ep_dir=None):
    """Fautes de placement en mouvement : un element qui, pendant son
    animation, passe sous un autre ou un autre sous lui - un point qui tombe
    derriere un compteur, une valeur qui defile sur une colonne.

    Le plan est rejoue sans rendu, chaque animation echantillonnee
    (ECHANTILLONS_S par seconde). Un element est en mouvement quand il occupe
    une place qu'il n'aura plus a la fin de son animation (chute, glissement,
    compteur qui descend, texte qui monte en apparaissant) ; ce qui grandit
    dans sa place finale (barre, trace) n'en est pas. Il est juge contre tout
    ce qui est a l'ecran au meme instant, visible (20 % d'opacite au moins),
    des que l'un des deux est un texte ; deux elements graphiques peuvent se
    croiser. L'argent qui circule (Courant) suit son chemin, deja juge.
    Renvoie [message], une faute par paire, a son premier instant."""
    import contextlib
    import io
    import numpy as np
    from components import Courant
    with contextlib.redirect_stderr(io.StringIO()):
        cues = composer(seg, dur, ep_dir)
    etats = {}         # id(piece) -> {"m", "parent", "texte", "nom", "ech": [(t, boite, op)]}
    mobiles = []       # (t, id piece, boite)

    def fiche(piece, parent, texte, a):
        f = etats.get(id(piece))
        if f is None:
            f = etats[id(piece)] = {"m": piece, "parent": id(parent), "texte": texte,
                                    "nom": _nom_mobile(parent if texte else piece, a),
                                    "ech": []}
        return f

    for m in cues.static:
        texte = _est_texte(m)
        for pc in _pieces(m, texte):
            fiche(pc, m, texte, None)["ech"].append((0.0, _boite(pc), _opacite(pc),
                                                     _zones(pc, texte)))

    for t0, anims, rt in sorted(cues.items, key=lambda c: c[0]):
        if t0 >= dur:
            continue
        rt = max(min(rt, dur - t0), 0.05)
        for a in [x for y in anims for x in _deplier(y)]:
            m = getattr(a, "mobject", None)
            if m is None or isinstance(a, Courant):
                continue
            texte = _est_texte(m)
            a.run_time = rt
            alphas = np.linspace(0.0, 1.0, max(8, int(np.ceil(rt * ECHANTILLONS_S))) + 1)
            serie = []
            try:
                a.begin()
                for al in alphas:
                    a.interpolate(float(al))
                    serie.append((t0 + al * rt, [(pc, _boite(pc), _opacite(pc),
                                                  _zones(pc, texte))
                                                 for pc in _pieces(m, texte)]))
            except Exception:
                serie = [(t0, [(pc, _boite(pc), _opacite(pc), _zones(pc, texte))
                               for pc in _pieces(m, texte)])]
            fin = {id(pc): b for pc, b, _, _ in serie[-1][1]}
            for t, rangs in serie:
                for pc, b, op, zs in rangs:
                    fiche(pc, m, texte, a)["ech"].append((t, b, op, zs))
                    f = fin.get(id(pc))
                    if f is None or op < VISIBLE:
                        continue
                    dehors = (b[0] < f[0] - 0.02 or b[1] > f[1] + 0.02
                              or b[2] < f[2] - 0.02 or b[3] > f[3] + 0.02)
                    if dehors:
                        mobiles.append((t, id(pc), zs))

    for f in etats.values():
        f["ech"].sort(key=lambda e: e[0])
        f["t"] = [e[0] for e in f["ech"]]

    import bisect

    def etat(f, t):
        i = bisect.bisect_right(f["t"], t + 1e-9) - 1
        return f["ech"][i] if i >= 0 else None

    fautes, vues = [], set()
    textes = [f for f in etats.values() if f["texte"]]
    tous = list(etats.values())
    for t, pid, zm in mobiles:
        f = etats[pid]
        for g in (tous if f["texte"] else textes):
            if g is f or g["parent"] == f["parent"]:
                continue
            e = etat(g, t)
            if e is None or e[2] < VISIBLE:
                continue
            if not any(_chevauche(x, y) for x in zm for y in e[3]):
                continue
            cle = (f["nom"], g["nom"])
            if cle in vues:
                continue
            vues.add(cle)
            fautes.append(f"en mouvement, {f['nom']} passe sous {g['nom']} a {t:.2f} s"
                          if not f["texte"] else
                          f"en mouvement, {f['nom']} passe sur {g['nom']} a {t:.2f} s")
    return fautes


TITRE_AVANT = 1.0      # un titre de plan manim apparait dans la premiere seconde
ENCARTS_MAX = 2        # encarts « centre » d'un plan manim, titre et source non compris
REPRISE_MOTS = 3       # mots consecutifs de la voix qu'un encart ne reprend pas


def _mots(s):
    """Les mots d'un texte, pour comparer un encart a la voix : sans casse ni
    ponctuation, les nombres ecrits en chiffres retires."""
    import re
    return re.findall(r"[^\W\d_]+", str(s).casefold())


def fautes_encarts(seg):
    """Regles des encarts d'un plan manim (16/11/2026) : deux encarts
    « centre » au plus, et aucun ne reprend REPRISE_MOTS mots consecutifs du
    `vo_fr` du segment - la colonne d'encarts n'est pas un second sous-titre.
    Un seul `titre_haut` : il reste affiche tout le plan, rien ne le remplace.
    Renvoie [message]."""
    if seg.get("type_visuel") != "manim":
        return []
    ov = seg.get("overlay_texte") or []
    ctr = [o for o in ov if o.get("ancre") == "centre"]
    out = []
    if len(ctr) > ENCARTS_MAX:
        out.append(f"{len(ctr)} encarts « centre » (maximum {ENCARTS_MAX} par plan, titre et "
                   f"source non compris) : un encart reste affiche jusqu'a la fin du plan, "
                   f"rien ne tourne")
    titres = [o for o in ov if o.get("ancre") == "titre_haut"]
    if len(titres) > 1:
        out.append(f"{len(titres)} titres `titre_haut` : un seul, il reste affiche tout le plan")
    voix = _mots(seg.get("vo_fr") or "")
    suites = {tuple(voix[i:i + REPRISE_MOTS]) for i in range(len(voix) - REPRISE_MOTS + 1)}
    for o in ctr:
        m = _mots(o.get("texte_fr") or "")
        for i in range(len(m) - REPRISE_MOTS + 1):
            if tuple(m[i:i + REPRISE_MOTS]) in suites:
                out.append(f"encart « {o['texte_fr']} » reprend la voix (« "
                           f"{' '.join(m[i:i + REPRISE_MOTS])} ») : un encart dit ce que la "
                           f"voix ne dit pas (une hypothese, une unite, une reserve), il ne la "
                           f"sous-titre pas")
                break
    return out


TEXTE_MOTS_MAX = 3     # mots a l'ecran au meme instant, titre compris (12/12/2026)
TYPO_PART_MAX = 0.25   # part de typo_cinetique dans la duree d'un episode, au-dela : signalee


def mots_ecran(texte):
    """Les mots d'un texte affiche, comptes comme le spectateur les lit : un
    nombre groupe ou decimal (« 1 249 », « 0,12 ») est un mot, une elision ou un trait
    d'union (« l'ETF », « hit-parade », « S&P ») aussi ; les signes seuls
    (+, −, =, →, €, %, ·, ?) n'en sont pas."""
    import re
    s = re.sub(r"(?<=\d)[    ](?=\d{3}(?!\d))", "", str(texte))
    s = re.sub(r"(?<=\d)[,.](?=\d)", "", s)
    return re.findall(r"[^\W_]+(?:['’&-][^\W_]+)*", s)


def _ancre_texte(m):
    """(ancre, texte) d'un overlay marque par scenes._marque, ou None."""
    nom = str(getattr(m, "nom", "") or "")
    if " « " not in nom or not nom.endswith(" »"):
        return None
    a, t = nom.split(" « ", 1)
    return (a, t[:-2]) if " " not in a else None


def fautes_budget_texte(seg, cues, objets, dur):
    """Budget de texte (regle du 12/12/2026) : pas plus de TEXTE_MOTS_MAX mots
    a l'ecran au meme instant, titre compris, dans toutes les familles et en
    typographie. Ne comptent pas, dans un graphique chiffre (plan manim hors
    Scene et Image) : les valeurs que le moteur ecrit, les titres d'axes, les
    legendes, les noms des elements du graphique (options, noeuds, liens,
    colonnes) ; la source (`bas`, `source_g`) ne compte nulle part. Comptent
    donc : le titre, les encarts et l'etiquette (Compteur) d'un graphique,
    les libelles et l'etiquette d'ecart d'une Frise ;
    tout texte d'une typographie, d'un fond anime, d'un b-roll, d'une Scene,
    d'une Image.
    Juge au calendrier : un texte compte de son arrivee a la fin de sa sortie
    en fondu, ou a la fin du plan. Renvoie [message] (le pire instant)."""
    import re
    from scenes import Efface, SPLIT_DOT
    visual = seg.get("type_visuel")
    comp = (seg.get("manim_brief") or {}).get("composant")
    graphe = visual == "manim" and comp not in ("Scene", "Image")

    def compte(ancre):
        if re.fullmatch(r"bas|source_\d+", ancre):
            return False
        # Les libelles d'une Frise comptent (reglage d'Alexandre, 12/12/2026).
        return (not graphe or ancre in ("titre_haut", "centre", "etiquette")
                or (comp == "Frise" and (re.fullmatch(r"libelle_\d+", ancre) is not None
                                         or ancre == "ecart")))

    fins = {}
    for t, anims, rt in cues.items:
        for a in anims:
            for y in _deplier(a):
                if isinstance(y, Efface):
                    k = id(y.mobject)
                    fins[k] = min(fins.get(k, float("inf")), t + rt)
    textes, vus, trouves = [], set(), []
    noms_objets = {(o["ancre"], o["texte_fr"]) for o in cues.meta.get("noms_objets") or []}
    for m, t, a in objets:
        if id(m) in vus or isinstance(a, Efface):
            continue
        at = _ancre_texte(m)
        if not at:
            continue
        vus.add(id(m))
        trouves.append(at)
        # Le nom d'un objet de Scene (`nom`, 16/12/2026) est un nom
        # d'element : hors du budget, comme le nom d'une barre.
        if at in noms_objets:
            continue
        if compte(at[0]) and mots_ecran(at[1]):
            textes.append((t, fins.get(id(m), dur), at[1]))
    # Textes que le moteur pose sans les marquer (centre d'un fond anime ou
    # d'un b-roll, fleche ou valeurs successives d'une typographie) : comptes
    # de leur instant a la fin du plan, ce qui est leur presence reelle (ils
    # s'empilent) ; des valeurs successives (« a · b · c »), une a la fois.
    ov = seg.get("overlay_texte") or []
    ctr = [o for o in ov if o.get("ancre") == "centre"]
    for o in ov:
        cle = (o.get("ancre", ""), o.get("texte_fr", ""))
        if cle in trouves:
            trouves.remove(cle)
            continue
        if not compte(cle[0]) or not mots_ecran(cle[1]):
            continue
        texte = cle[1]
        if (cle[0] == "centre" and len(ctr) == 1 and SPLIT_DOT in texte
                and visual in ("typo_cinetique", "fond_anime", "broll")):
            texte = max((p.strip() for p in texte.split(SPLIT_DOT)),
                        key=lambda p: len(mots_ecran(p)))
        textes.append((float(o.get("t_rel_s") or 0.0), dur, texte))
    pire = (0, None, [])
    for s in sorted({t for t, _, _ in textes}):
        la = [(t, x) for t, f, x in textes if t <= s + 1e-6 and f > s + 1e-6]
        n = sum(len(mots_ecran(x)) for _, x in la)
        if n > pire[0]:
            pire = (n, s, [x for _, x in sorted(la, key=lambda c: c[0])])
    if pire[0] <= TEXTE_MOTS_MAX:
        return []
    return [f"{pire[0]} mots a l'ecran a {pire[1]:.2f} s ("
            + " + ".join(f"« {x} »" for x in pire[2])
            + f") : {TEXTE_MOTS_MAX} au plus au meme instant, titre compris (hors graphique "
              f"chiffre : valeurs, axes, legendes, noms des elements ; source non comprise)"]


def part_typo(segments, tl):
    """(duree en typo_cinetique, duree totale) de l'episode, au montage."""
    typo = {s["id"] for s in segments if s.get("type_visuel") == "typo_cinetique"}
    d = sum(r["fin_s"] - r["debut_s"] for r in tl["segments"] if r["id"] in typo)
    return d, float(tl["duree_totale_s"])


# Fichier de police de chaque (famille, graisse) que le moteur emploie :
# style.POLICES_FICHIERS (Fraunces, Inter, Inter Display, dans assets/polices),
# plus les polices Windows encore admises. Une police absente de ces tables est
# une faute : le check ne saurait pas dire si ses caracteres existent.
POLICES_WINDOWS = {
    ("Consolas", "NORMAL"): "consola.ttf", ("Consolas", "BOLD"): "consolab.ttf",
}
_CMAPS = {}
BLANCS_LIGNE = "\n\r\t"


def _fichier_police(font, poids):
    import os
    import style
    p = style.chemin_police(font, poids)
    if p:
        return p
    f = POLICES_WINDOWS.get((font, poids))
    return os.path.join(os.environ.get("WINDIR", "C:/Windows"), "Fonts", f) if f else None


def _cmap(fichier):
    if fichier not in _CMAPS:
        from fontTools.ttLib import TTFont
        try:
            f = TTFont(fichier, fontNumber=0, lazy=True)
            _CMAPS[fichier] = set(f.getBestCmap())
        except (OSError, Exception):
            _CMAPS[fichier] = None
    return _CMAPS[fichier]


def glyphes_absents(textes):
    """Regle du 17/11/2026 : tout caractere non ASCII d'un texte affiche
    (lettre accentuee, signe, espace fine) existe dans la police de ce texte.
    Sinon Pango le prend dans une autre police, ou l'omet.
    Regle du 05/12/2026 : aucun chiffre n'est compose en Fraunces, meme dans
    un titre ; un texte en Fraunces porte ses plages Inter (`spans_inter`,
    style.titre), et chaque caractere est verifie dans la police de sa plage.
    Renvoie les fautes."""
    import re
    import os
    import style
    out, vus = [], set()
    for x in textes:
        brut = str(getattr(x, "original_text", None) or getattr(x, "text", ""))
        brut = re.sub(r"<[^>]*>", "", brut)
        font = getattr(x, "font", "") or style.FONT
        poids = str(getattr(x, "weight", "NORMAL") or "NORMAL").upper()
        if font == style.FONT_TITRE:
            s = getattr(x, "texte_titre", brut)
            spans = getattr(x, "spans_inter", [])
            f_t = style.chemin_police(style.FONT_TITRE, "ULTRABOLD")
            f_i = style.chemin_police(style.FONT_DISPLAY, "BOLD")
            if any(c.isdigit() for i, c in enumerate(s) if not any(a <= i < b for a, b in spans)):
                out.append(f"titre « {s[:40]} » : nombre compose en Fraunces ; les nombres "
                           f"d'un titre ou d'un mot-cle passent en Inter (style.titre)")
            for i, c in enumerate(s):
                if ord(c) <= 0x7E or c in BLANCS_LIGNE:
                    continue
                inter = any(a <= i < b for a, b in spans)
                fichier = f_i if inter else f_t
                cm = _cmap(fichier)
                if cm is not None and ord(c) not in cm and (fichier, c) not in vus:
                    vus.add((fichier, c))
                    out.append(f"caractere « {c} » (U+{ord(c):04X}) absent de "
                               f"{os.path.basename(fichier)}, dans « {s[:40]} »")
            continue
        fichier = _fichier_police(font, poids)
        cm = _cmap(fichier) if fichier else None
        if cm is None:
            cle = (font, poids, "police")
            if cle not in vus:
                vus.add(cle)
                out.append(f"texte « {brut[:40]} » : police {font} {poids} introuvable, ses "
                           f"caracteres ne peuvent pas etre verifies")
            continue
        for c in sorted({c for c in brut if ord(c) > 0x7E and c not in BLANCS_LIGNE}):
            if ord(c) not in cm and (font, poids, c) not in vus:
                vus.add((font, poids, c))
                out.append(f"caractere « {c} » (U+{ord(c):04X}) absent de la police {font} "
                           f"{poids.lower()} ({os.path.basename(fichier)}), dans « {brut[:40]} »")
    return out


def nombre_ecrit(texte):
    """Le premier nombre d'un texte ecrit a la francaise (« 1 000 000 $ »,
    « −45 % », « 2,5 % », « an 10 »), ou None."""
    import re
    t = re.sub(r"\s", "", str(texte).replace("\u202f", "").replace("\u00a0", ""))
    m = re.search(r"([\u2212-]?)(\d+(?:,\d+)?)", t)
    if not m:
        return None
    v = float(m.group(2).replace(",", "."))
    return -v if m.group(1) else v


def collisions(seg, dur, ep_dir=None, strict=True):
    """Fautes de placement d'un plan, jugees sur les boites englobantes de
    tout ce que le moteur y pose :

    - un encart « centre » qui sort de l'image, ou qui recouvre un element du
      graphique, un libelle, ou un autre encart present en meme temps que lui -
      ou qui s'en approche, comme du bord de l'image, a moins de
      MARGE_ENCART (tous les plans) ;
    - un libelle (titre, nom d'axe, d'option, de noeud, de lien, legende,
      source) qui sort de l'image, qui recouvre un autre libelle ou s'en
      approche a moins de MARGE_ENCART, ou, pour Flux, un noeud, un montant
      ou le trace d'un lien ;
    - un element qui, en mouvement, passe sous un autre ou un autre sous lui
      (voir `mouvements`), pendant toute la duree de son animation.

    Un encart est juge sur toute sa presence : de son arrivee a sa sortie en
    fondu (ou a la fin du plan). Le reste du plan est tenu pour present du
    debut a la fin : un encart ne passe pas non plus la ou un element viendra.

    Renvoie (fautes, nombre d'encarts, nombre de libelles, remarques). Un
    encart qui ne fait que serrer de trop pres (sans recouvrir) est une faute
    si `strict` (script ecrit contre le catalogue actuel, plan d'essai), une
    simple remarque sinon (script anterieur a la regle)."""
    from style import FW, FH
    from scenes import Efface
    mb_log = seg.get("manim_brief") or {}
    if mb_log.get("echelle_y") == "log":
        # Un axe logarithmique n'a pas de zero : refus, quel que soit l'age du
        # script, d'une valeur nulle ou negative (donnees et origine).
        pts = [v for r in mb_log.get("donnees") or [] for v in r[1:]
               if isinstance(v, (int, float))]
        if mb_log.get("origine") is not None:
            pts.append(mb_log["origine"][1])
        mauvais = sorted({v for v in pts if v <= 0})
        if mauvais or mb_log.get("composant") != "LineChart":
            quoi = (f"valeur nulle ou negative ({', '.join(f'{v:g}' for v in mauvais[:4])}) "
                    f"sur un axe logarithmique : il n'a pas de zero") if mauvais else \
                "echelle_y \"log\" ne vaut que pour LineChart"
            return [quoi], 0, 0, []
    if mb_log.get("y_min") is not None:
        # Axe qui ne part pas de 0 (regle du 17/11/2026) : LineChart seulement ;
        # barres, bandes et jauges partent toujours de 0. Quel que soit l'age
        # du script.
        y_min = mb_log["y_min"]
        pts = [v for r in mb_log.get("donnees") or [] for v in r[1:]
               if isinstance(v, (int, float))]
        if mb_log.get("origine") is not None:
            pts.append(mb_log["origine"][1])
        quoi = None
        if mb_log.get("composant") != "LineChart":
            quoi = (f"y_min interdit dans {mb_log.get('composant')} : barres, bandes et "
                    f"jauges partent toujours de 0 (LineChart seulement)")
        elif mb_log.get("echelle_y") == "log":
            quoi = "y_min ne se combine pas avec echelle_y \"log\""
        elif isinstance(y_min, bool) or not isinstance(y_min, (int, float)):
            quoi = f"y_min doit etre un nombre (recu {y_min!r})"
        elif pts and y_min > min(pts) + 1e-9:
            quoi = (f"y_min {y_min:g} au-dessus de la plus petite valeur ({min(pts):g}) : "
                    f"la courbe sortirait par le bas")
        if quoi:
            return [quoi], 0, 0, []
    sp = plans_du_segment(seg, dur, ep_dir)
    if sp:
        # Deux plans : chacun est juge comme un plan entier (placement,
        # encarts, titre dans sa premiere seconde, mouvements).
        fautes, remarques, n_e, n_l = list(_fautes_plans(sp[1])), [], 0, 0
        if not strict:
            remarques, fautes = fautes, []
        for plan, _, d in sp[0]:
            f, e, l, r = collisions(plan, d, None, strict)
            fautes += [f"plan {plan['_plan']} : {x}" for x in f]
            remarques += [f"plan {plan['_plan']} : {x}" for x in r]
            n_e, n_l = n_e + e, n_l + l
        # Scene continuee d'un plan a l'autre (12/12/2026).
        (pa, _, da), (pb, _, db) = sp[0]
        fautes += [f"plan b : {x}" for x in fautes_suite(pa, da, pb, db, "plan a", "plan b")]
        return fautes, n_e, n_l, remarques
    cues = composer(seg, dur, ep_dir)
    objets = _objets(cues)
    sorties = {id(m): t for m, t, a in objets if isinstance(a, Efface)}
    encarts, libelles, graphe, vus = [], [], [], set()
    for m, t, a in objets:
        if id(m) in vus or isinstance(a, Efface):
            continue
        vus.add(id(m))
        if m.width < 1e-6 and m.height < 1e-6:
            continue
        role = getattr(m, "role", None)
        if role == "encart":
            encarts.append((m, t, sorties.get(id(m), dur)))
        elif role == "libelle":
            libelles.append(m)
        else:
            graphe.append(m)
    fautes, remarques = [], []
    bord = (-FW / 2, FW / 2, -FH / 2, FH / 2)
    # Chaque caractere d'un texte affiche existe dans sa police (17/11/2026),
    # quel que soit l'age du script.
    from manim import Text as _T, MarkupText as _MT
    vus_p, tous_t = set(), []
    for m, _, _ in objets:
        for x in m.get_family():
            if isinstance(x, (_T, _MT)) and id(x) not in vus_p:
                vus_p.add(id(x))
                tous_t.append(x)
    fautes += glyphes_absents(tous_t)

    def hors(b):
        return b[0] < bord[0] or b[1] > bord[1] or b[2] < bord[2] or b[3] > bord[3]

    # Marge minimale autour d'un encart, et entre deux libelles, dans tous
    # les plans.
    from components import MARGE_ENCART
    marge = MARGE_ENCART
    pres = f"serre de trop pres (moins de {MARGE_ENCART:.2f})".replace(".", ",")

    def noter(v, msg):
        (remarques if v == pres and not strict else fautes).append(msg)

    def verbe(b, c):
        """« recouvre », « serre de trop pres », ou None si la marge est libre."""
        if _chevauche(b, c):
            return "recouvre"
        return pres if marge and _proche(b, c, marge - 1e-6) else None

    for i, (e, t0, t1) in enumerate(encarts):
        b = _boite(e)
        if hors(b):
            fautes.append(f"encart {e.nom} sort de l'image")
        elif marge and hors((b[0] - marge + 1e-6, b[1] + marge - 1e-6,
                             b[2] - marge + 1e-6, b[3] + marge - 1e-6)):
            noter(pres, f"encart {e.nom} {pres} le bord de l'image")
        touche = [(v, g) for g in graphe for v in [verbe(b, _boite(g))] if v]
        if touche:
            v = "recouvre" if any(x == "recouvre" for x, _ in touche) else pres
            noter(v, f"encart {e.nom} {v} {len(touche)} element(s) du graphique, "
                     f"dont {_nom_element(touche[0][1])}")
        for l in libelles:
            v = verbe(b, _boite(l))
            if v:
                noter(v, f"encart {e.nom} {v} le libelle {l.nom}")
        for f, u0, u1 in encarts[i + 1:]:
            v = verbe(b, _boite(f))
            if min(t1, u1) - max(t0, u0) > 1e-6 and v:
                noter(v, f"encart {e.nom} {v} l'encart {f.nom} "
                         f"(ensemble de {max(t0, u0):.2f} a {min(t1, u1):.2f} s)")
    for i, l in enumerate(libelles):
        b = _boite(l)
        if hors(b):
            fautes.append(f"libelle {l.nom} sort de l'image")
        for m in libelles[i + 1:]:
            v = verbe(b, _boite(m))
            if v:
                noter(v, f"libelle {l.nom} {v} le libelle {m.nom}")
        if l.nom.startswith(("noeud_", "lien_", "objet_", "action_")):
            noms = sorted({nom for nom, o in getattr(cues, "obstacles", []) if _chevauche(b, o)})
            if noms:
                fautes.append(f"libelle {l.nom} recouvre {', '.join(noms)}")
    # Textes propres au graphique (graduations, valeurs, compteur, part d'une
    # zone...) : juges entre eux et contre les libelles comme deux libelles
    # entre eux - ni recouvrement, ni moins de MARGE_ENCART. Une ancre posee
    # telle quelle par le composant (nom d'un compteur, d'une zone, d'une
    # mediane, source sous sa categorie) nomme le texte du graphique le plus
    # proche d'elle : ils forment un bloc, dont l'ecart est celui de la
    # famille ; seul leur recouvrement est refuse.
    from manim import Text, MarkupText
    textes, vus_t = [], set()
    for g in graphe:
        for x in g.get_family():
            if isinstance(x, (Text, MarkupText)) and id(x) not in vus_t and x.width > 1e-6:
                vus_t.add(id(x))
                textes.append(x)

    def nom_t(x):
        return getattr(x, "nom", None) or f"texte du graphique « {getattr(x, 'text', '?')} »"

    from components import dist_boites as _d
    bloc = {}
    for l in libelles:
        ancre = l.nom.split(" «")[0]
        if textes and (ancre in cues.anchor_align or ancre.startswith("source_")):
            bloc[id(l)] = id(min(textes, key=lambda x: _d(_boite(l), _boite(x))))

    def verbe_t(b, c):
        """Comme `verbe`, la marge mesuree en distance reelle entre les deux
        boites (deux graduations en coin, a l'origine, ne se serrent pas)."""
        if _chevauche(b, c):
            return "recouvre"
        return pres if _d(b, c) < marge - 1e-6 else None

    def noter_t(msg):
        # Regle du 15/11/2026 : refus pour un script au catalogue actuel et un
        # plan d'essai, remarque pour un script anterieur.
        (fautes if strict else remarques).append(msg)

    for i, x in enumerate(textes):
        b = _boite(x)
        for y in textes[i + 1:]:
            # Les lignes d'un meme texte sur deux lignes (nom d'une categorie
            # de Bars, 16/12/2026) ne se jugent pas entre elles.
            if getattr(x, "bloc", None) is not None and getattr(x, "bloc", None) == \
                    getattr(y, "bloc", None):
                continue
            v = verbe_t(b, _boite(y))
            if v:
                noter_t(f"{nom_t(x)} {v} {nom_t(y)}")
        for l in libelles:
            v = verbe_t(b, _boite(l))
            if v and not (v == pres and bloc.get(id(l)) == id(x)):
                noter_t(f"libelle {l.nom} {v} {nom_t(x)}")
    # Traits de repere (seuil, mediane, cas) : aucun texte qui n'est pas le
    # leur ne les touche ni ne se pose a cheval dessus.
    for nom, zt, siens, ancres in getattr(cues, "traits", []):
        for x in textes:
            if id(x) not in siens and _d(_boite(x), zt) < marge - 1e-6:
                noter_t(f"{nom_t(x)} touche le {nom} ou le {pres}")
        for l in libelles:
            if l.nom.split(" «")[0] not in ancres and _d(_boite(l), zt) < marge - 1e-6:
                noter_t(f"libelle {l.nom} touche le {nom} ou le {pres}")
    # Flux : le montant d'un lien ne croise jamais le trajet de ce lien,
    # particules comprises (regle du 16/11/2026).
    from components import dist_boite as _dp
    for nom, lab, trajet, rayon in getattr(cues, "montants", []):
        d = min(_dp(_boite(lab), q) for q in trajet)
        if d < rayon - 1e-6:
            noter_t(f"{nom} croise le trajet de son lien (a {d:.2f} de son axe, particules "
                    f"de rayon {rayon:.2f})")
    # Grille : deux cases voisines ne se chevauchent pas (pictogramme plus
    # large que le pas).
    for nom, boites, cols in getattr(cues, "cases", []):
        paires = [(i, i + 1) for i in range(len(boites) - 1) if (i + 1) % cols]             + [(i, i + cols) for i in range(len(boites) - cols)]
        n = sum(1 for i, j in paires if _chevauche(boites[i], boites[j], 0.0))
        if n:
            noter_t(f"{nom} : {n} paire(s) de cases voisines se chevauchent (pictogramme plus "
                    f"large que le pas de la grille)")
    # Etiquettes de valeur : chacune au plus pres de ce qu'elle chiffre.
    from components import ANCRE_MAX, ANCRE_TOL, ETIQUETTES_MAX, dist_boite, dist_boites
    n_sans_nom = cues.meta.get("etiquettes_sans_point_nomme", 0)
    if n_sans_nom > ETIQUETTES_MAX:
        fautes.append(f"{n_sans_nom} etiquettes de valeur sans aucun point nomme (maximum "
                      f"{ETIQUETTES_MAX}) : nomme les points que la voix enonce "
                      f"(`series_k_point_j`), les autres ne feront que tracer")
    etiquettes = getattr(cues, "etiquettes", [])
    base = getattr(cues, "ligne_de_base", None)
    # Graduations exactes (regle du 17/11/2026), toutes familles, quel que
    # soit l'age du script : le nombre ecrit est la valeur de sa position.
    vus_g = set()
    for g in graphe:
        for x in g.get_family():
            v = getattr(x, "graduation", None)
            if v is None or id(x) in vus_g:
                continue
            vus_g.add(id(x))
            lu = nombre_ecrit(getattr(x, "text", ""))
            if lu is None:
                fautes.append(f"graduation « {getattr(x, 'text', '?')} » : aucun nombre lisible "
                              f"(position {v:g})")
            elif abs(lu - v) > 1e-6 * max(1.0, abs(v)):
                fautes.append(f"graduation « {getattr(x, 'text', '?')} » placee a {v:g} : elle "
                              f"doit ecrire sa valeur exacte (pas de 1, 2 ou 5, ou la decimale)")
    # Axe qui ne part pas de 0 : sa marque de coupure est la.
    y_min = (seg.get("manim_brief") or {}).get("y_min")
    if isinstance(y_min, (int, float)) and not isinstance(y_min, bool) and y_min > 0 \
            and getattr(cues, "coupure", None) is None:
        fautes.append(f"axe vertical a partir de {y_min:g} sans marque de coupure")
    # Accolades d'ecart d'un LineChart : alignees sur leurs points, lisibles.
    from components import ECART_MIN, contraste, RAPPEL_CONTRASTE
    from style import BG
    for a in getattr(cues, "accolades", []):
        tr = a["trait"]
        bas_, haut_ = sorted((float(tr.get_start()[1]), float(tr.get_end()[1])))
        lo_, hi_ = sorted(a["attendu"])
        if abs(bas_ - lo_) > 0.005 or abs(haut_ - hi_) > 0.005:
            fautes.append(f"{a['nom']} : ses bouts ({bas_:.2f} ; {haut_:.2f}) ne sont pas a la "
                          f"hauteur de ses points ({lo_:.2f} ; {hi_:.2f})")
        if a["haut"] < ECART_MIN - 1e-9:
            noter_t(f"{a['nom']} : {a['haut']:.2f} unite a l'ecran (minimum "
                    f"{ECART_MIN:.2f}, ecart de {a['ecart']:.4g} sur un axe de {a['axe']:.4g}) : "
                    f"elle se lit mal - fais partir l'axe plus haut (`\"y_min\": v`, "
                    f"LineChart), ou montre l'ecart autrement")
    # Traits de rappel : clairs et visibles sur le fond.
    for lab, _, _, nom in getattr(cues, "etiquettes", []):
        r_ = getattr(lab, "rappel", None)
        if r_ is None:
            continue
        k = contraste(r_.get_stroke_color(), BG)
        if (k < RAPPEL_CONTRASTE - 1e-6 or r_.get_stroke_opacity() < 0.9
                or r_.get_stroke_width() < 2.0):
            noter_t(f"trait de rappel de « {getattr(lab, 'text', '?')} » ({nom}) peu visible : "
                    f"contraste {k:.1f} sur le fond (minimum {RAPPEL_CONTRASTE:.1f}), "
                    f"opacite {r_.get_stroke_opacity():.2f}, epaisseur {r_.get_stroke_width():.1f}")
    # Une courbe finit son trace TRACE_FIN_MARGE au moins avant la fin de son
    # plan (regle du 17/11/2026) : le spectateur la voit entiere avant la coupe.
    from components import TRACE_FIN_MARGE
    for cle, t_fin in sorted(getattr(cues, "fins_trace", {}).items()):
        if t_fin > dur - TRACE_FIN_MARGE + 1e-6:
            # Instants comptes depuis le debut du segment, comme dans le script
            # (plan b : decales de son entree). La fin d'un plan a est le mot du
            # plan b, fin du fondu enchaine.
            t0_ = float(seg.get("_plan_debut") or 0.0)
            noter_t(f"trace de {cle} fini a {t_fin + t0_:.2f} s, {dur - t_fin:.2f} s avant la "
                    f"fin du plan ({dur + t0_:.2f} s, temps du segment ; minimum "
                    f"{TRACE_FIN_MARGE:.0f} s) : fixe sa fin plus tot (`{cle}_fin` sur un "
                    f"declencheur)")
    # LineChart : aucun texte du graphique (valeur d'un point, d'une accolade,
    # d'un facteur, graduation) n'est traverse par une courbe (17/11/2026).
    from components import croise
    for k, pts in sorted(getattr(cues, "courbes", {}).items()):
        for x in textes:
            if croise(_boite(x), pts):
                noter_t(f"{nom_t(x)} traverse par la courbe de la serie {k + 1}")
    for lab, cible, serie, nom in etiquettes:
        b = _boite(lab)
        texte = getattr(lab, "text", "?")
        d = dist_boites(b, cible)
        # La valeur d'un point ne se pose pas sous l'axe, parmi les
        # graduations, ni a cheval sur lui (regles des 16 et 17/11/2026).
        if base is not None and b[2] < base:
            fautes.append(f"etiquette « {texte} » de {nom} sous l'axe, parmi les graduations"
                          if b[3] < base else
                          f"etiquette « {texte} » de {nom} a cheval sur l'axe")
        if d > ANCRE_MAX + 1e-6:
            fautes.append(f"etiquette « {texte} » de {nom} a {d:.2f} de son point "
                          f"(maximum {ANCRE_MAX:.2f})")
        for _, autre, _, nom2 in etiquettes:
            if nom2 != nom and autre != cible and dist_boites(b, autre) < d - ANCRE_TOL:
                fautes.append(f"etiquette « {texte} » de {nom} plus proche de {nom2} "
                              f"({dist_boites(b, autre):.2f}) que de son point ({d:.2f})")
        for k, pts in getattr(cues, "courbes", {}).items():
            if isinstance(serie, int) and k != serie:
                dk = min(dist_boite(b, p) for p in pts)
                if dk < d - ANCRE_TOL:
                    fautes.append(f"etiquette « {texte} » de {nom} plus proche de la courbe "
                                  f"de la serie {k + 1} ({dk:.2f}) que de son point ({d:.2f})")
    # Nombres insecables : aucun retour a la ligne ne coupe un nombre, ni
    # entre ses groupes de chiffres ni avant son unite (regle du 17/11/2026).
    import nombres
    vus_n = set()
    for m, _, _ in objets:
        blocs = [x for x in m.get_family() if isinstance(x, (Text, MarkupText))]
        ecrits = [getattr(x, "text", "") for x in blocs]
        if (len(blocs) > 1 and getattr(m, "role", None) == "libelle"
                and all(isinstance(x, (Text, MarkupText)) for x in m.submobjects)):
            ecrits = ["\n".join(ecrits)]       # un libelle ecrit ligne par ligne
        for e in ecrits:
            for fin, debut in nombres.coupures(e):
                if (e, fin, debut) not in vus_n:
                    vus_n.add((e, fin, debut))
                    lu = " ".join(str(e).split())
                    noter_t(f"nombre coupe en fin de ligne dans « {lu} » "
                            f"(« {fin} » / « {debut} »)")
    # Legende : la pastille a la couleur de sa serie, une legende par serie
    # (regle du 17/11/2026).
    legs = [o for o in seg.get("overlay_texte") or [] if o.get("ancre") == "legende"]
    n_series = len(getattr(cues, "legend_colors", []) or [])
    if legs and n_series:
        if len(legs) > n_series:
            noter_t(f"{len(legs)} legendes pour {n_series} serie(s) : une legende par serie")
        dites = [o.get("serie") for o in legs if o.get("serie") is not None]
        for k in dites:
            if not isinstance(k, int) or isinstance(k, bool) or not 1 <= k <= n_series:
                noter_t(f"legende : `serie` {k!r} hors des series du plan (1 a {n_series})")
        if len(set(map(str, dites))) < len(dites):
            noter_t("legende : deux legendes nomment la meme serie (`serie`)")
        from manim import ManimColor
        vues_s = {}
        for l in libelles:
            k = getattr(l, "serie", None)
            if k is None or not l.nom.startswith("legende "):
                continue
            if k in vues_s:
                noter_t(f"libelle {l.nom} et {vues_s[k]} portent la pastille de la meme serie")
            vues_s[k] = l.nom
            attendu = ManimColor(cues.legend_colors[k % n_series]).to_hex().lower()
            if ManimColor(l[0].get_fill_color()).to_hex().lower() != attendu:
                noter_t(f"libelle {l.nom} : pastille d'une autre couleur que la serie {k + 1}")
    # Accent : jamais avant la revelation complete de son element (courbe
    # tracee jusqu'au bout, barre a sa hauteur) - regle du 17/11/2026.
    for nom, cle, t_acc, fin_el in getattr(cues, "accents_avant", []):
        quand = (f"complete a {fin_el:.2f} s" if fin_el != float("inf")
                 else "jamais revele en entier dans ce plan")
        noter_t(f"{nom} pose a {t_acc:.2f} s, avant la revelation complete de {cle} ({quand}) : "
                f"un accent vient apres que son element est entierement apparu")
    # Encarts d'un plan manim : deux au plus, aucun ne reprend la voix.
    for x in fautes_encarts(seg):
        noter_t(x)
    # Budget de texte (12/12/2026) : trois mots au plus au meme instant, titre
    # compris, toutes familles et typographie.
    for x in fautes_budget_texte(seg, cues, objets, dur):
        noter_t(x)
    # Un cadre d'accent ne passe pas sous la ligne de base (12/12/2026).
    from components import fautes_cadres_base
    fautes += fautes_cadres_base(cues)
    # Scene : trois mots au plus, objets dans l'image et ecartes, camera
    # legere (famille_scene.fautes_scene).
    scene_ = (seg.get("manim_brief") or {}).get("composant") == "Scene"
    if scene_:
        from famille_scene import fautes_scene
        fautes += fautes_scene(seg, cues)
    # Image : Ken Burns lent et dans l'image, zones visibles, sans bulle ni
    # fleche (famille_image.fautes_image) ; la licence se juge a la
    # construction.
    if (seg.get("manim_brief") or {}).get("composant") == "Image":
        from famille_image import fautes_image
        fautes += fautes_image(seg, cues)
    # Compteur (12/12/2026) : ancres admises, une etiquette, montant
    # et annee dans l'image quelle que soit la valeur (famille_compteur).
    compteur_ = (seg.get("manim_brief") or {}).get("composant") == "Compteur"
    if compteur_:
        from famille_compteur import fautes_compteur
        fautes += fautes_compteur(seg, cues)
    # Frise (12/12/2026) : ancres admises, trois mots par libelle,
    # dates et libelles dans l'image et ecartes (famille_frise.fautes_frise).
    if (seg.get("manim_brief") or {}).get("composant") == "Frise":
        from famille_frise import fautes_frise
        fautes += fautes_frise(seg, cues)
    # Titre d'un plan manim : obligatoire, pose dans la premiere seconde. Une
    # Scene n'en a pas besoin : son titre compterait dans ses trois mots.
    # (voir aussi Image ci-dessous)
    # Une Image non plus (decision du 11/12/2026) : une legende de lieu et de
    # date, facultative, en tient lieu.
    image_ = (seg.get("manim_brief") or {}).get("composant") == "Image"
    # Un Compteur non plus : son etiquette tient lieu de titre (R11).
    # Une Frise non plus (reglage d'Alexandre du 12/12/2026) : ses libelles
    # tiennent le budget de trois mots.
    frise_ = (seg.get("manim_brief") or {}).get("composant") == "Frise"
    if seg.get("type_visuel") == "manim" and not scene_ and not image_ and not compteur_ \
            and not frise_:
        t_titre = [t for m, t, a in objets if getattr(m, "role", None) == "libelle"
                   and str(getattr(m, "nom", "")).startswith("titre_haut ")]
        if not t_titre:
            noter_t("plan manim sans titre (`titre_haut`) : un titre, pose dans la premiere "
                    "seconde, reste affiche tout le plan")
        elif min(t_titre) > TITRE_AVANT + 1e-6:
            noter_t(f"titre pose a {min(t_titre):.2f} s : un titre de plan manim apparait dans "
                    f"la premiere seconde ({TITRE_AVANT:.0f} s au plus) et reste tout le plan")
    # Plan b : un element dont le mot tombait pendant le fondu d'entree est pose
    # a la fin du fondu (briefs.sous_plans, 12/12/2026) ; refuse seulement s'il
    # n'arrive plus avant l'element suivant.
    if seg.get("_recales"):
        from briefs import FONDU_PLANS
        revs = [(r["element"], float(r["t_rel_s"]))
                for r in (seg.get("manim_brief") or {}).get("revelations") or []]
        for el, t_mot in seg["_recales"]:
            suivants = [(t, e) for e, t in revs if e != el and t > t_mot + 1e-6]
            if suivants and min(suivants)[0] <= FONDU_PLANS + 1e-6:
                t_s, e_s = min(suivants)
                noter_t(f"{el} : son mot tombe pendant le fondu d'entree ({t_mot:.2f} s apres "
                        f"son debut) ; pose a la fin du fondu ({FONDU_PLANS:.2f} s), il "
                        f"n'arrive plus avant {e_s} ({t_s:.2f} s)")
    # Second plan d'un segment : aucun trace ne commence avant que le plan soit
    # entre - fondu enchaine fini, titre et axes en place (regle du 17/11/2026).
    if seg.get("_plan") == "b" and cues.meta.get("first_data") is not None:
        from briefs import FONDU_PLANS
        fin_titre = max([t + rt for t, anims, rt in cues.items
                         for x in anims for y in _deplier(x)
                         if str(getattr(getattr(y, "mobject", None), "nom", "")
                                ).startswith("titre_haut ")] or [0.0])
        fin_axes = float(cues.meta.get("frame_end") or 0.0)
        pret = max(FONDU_PLANS, fin_titre, fin_axes)
        debut = float(cues.meta["first_data"])
        if debut < pret - 1e-6:
            noter_t(f"le premier trace commence {debut:.2f} s apres le debut du fondu, avant "
                    f"que le plan soit en place ({pret:.2f} s : fondu {FONDU_PLANS:.2f} s, titre "
                    f"{fin_titre:.2f} s, axes {fin_axes:.2f} s) - laisse ce temps entre le "
                    f"declencheur du plan et sa premiere valeur")
    # Pendant les animations : rien de ce qui bouge ne passe sous un autre.
    for x in mouvements(seg, dur, ep_dir):
        (fautes if strict else remarques).append(x)
    return fautes, len(encarts), len(libelles), remarques


def fautes_suite(avant, d_avant, apres, d_apres, nom_avant, nom_apres):
    """Continuite d'une scene (12/12/2026) : si `apres` est une Scene
    qui declare `"suite": true`, elle commence exactement ou `avant` s'arrete
    (famille_scene.fautes_continuite). [] sinon."""
    mb = apres.get("manim_brief") or {}
    if not mb.get("suite"):
        return []
    if mb.get("composant") != "Scene":
        return ["`suite` ne vaut que pour une Scene"]
    if (avant.get("manim_brief") or {}).get("composant") != "Scene" \
            or avant.get("type_visuel") != "manim":
        return [f"`suite` : {nom_avant} n'est pas une Scene, il n'y a rien a continuer"]
    from famille_scene import etat_fin, etat_debut, fautes_continuite
    try:
        return fautes_continuite(etat_fin(avant, d_avant), etat_debut(apres, d_apres),
                                 nom_avant, nom_apres)
    except SystemExit as e:
        return [f"continuite non jugee : {e}"]


def _bouts_du_segment(seg, dur, ep_dir):
    """(premier plan, sa duree), (dernier plan, sa duree) d'un segment."""
    sp = plans_du_segment(seg, dur, ep_dir)
    if sp:
        (pa, _, da), (pb, _, db) = sp[0]
        return (pa, da), (pb, db)
    # Segment ordinaire : la voix reelle, comme pour un segment a deux plans.
    if ep_dir is not None and "_ep" not in seg:
        from briefs import with_voice
        seg = with_voice(seg, ep_dir)
    return (seg, dur), (seg, dur)


def fautes_suites(segments, durations, ep_dir):
    """Une scene qui continue celle du segment precedent (`suite` dans son
    premier plan) : continuite jugee entre la fin du precedent et son debut."""
    out = []
    for prec, s in zip(segments, segments[1:]):
        if s.get("type_visuel") != "manim":
            continue
        (premier, d1), _ = _bouts_du_segment(s, durations[s["id"]].audio, ep_dir)
        if not (premier.get("manim_brief") or {}).get("suite"):
            continue
        _, (dernier, d0) = _bouts_du_segment(prec, durations[prec["id"]].audio, ep_dir)
        out += [f"{s['id']} : {x}" for x in fautes_suite(dernier, d0, premier, d1,
                                                           prec["id"], s["id"])]
    return out


def check_placement(segments, durations, ep_dir, strict=True):
    """Controle bloquant : aucun encart ni libelle ne recouvre quoi que ce
    soit ni ne sort de l'image, a aucun instant (voir `collisions`). Les plans
    de chaine, composes par le moteur sans overlay, n'en portent pas.
    Renvoie (lignes du rapport, fautes)."""
    lignes, fautes = [], []
    for s in segments:
        sid, visual = s["id"], s["type_visuel"]
        if visual in CHAINE:
            continue
        kind = _famille(s) \
            if visual == "manim" else visual
        try:
            f, n_e, n_l, rq = collisions(s, durations[sid].audio, ep_dir, strict)
        except SystemExit:
            # Composant que le moteur ne sait pas construire : le build s'y
            # arretera de lui-meme ; rien a juger ici.
            lignes.append(f"  {sid:<4} {kind:<15} non juge : composant non construit")
            continue
        lignes.append(f"  {sid:<4} {kind:<15} {n_e} encart(s), {n_l:2d} libelle(s)"
                      + (f"   << REFUS ({len(f)})" if f else ""))
        lignes += [f"       remarque : {x}" for x in rq]
        fautes += [f"{sid} ({kind}) : {x}" for x in f]
    # Scene continuee d'un segment a l'autre (12/12/2026) : bloquant
    # quel que soit l'age du script (la fonction est nouvelle).
    suites = fautes_suites(segments, durations, ep_dir)
    lignes += [f"  continuite : {x}   << REFUS" for x in suites]
    fautes += suites
    return lignes, fautes


def _teintes(m):
    """Couleurs reellement portees par un objet : celle du trait de chaque
    piece tracee, celle du fond de chaque piece pleine."""
    out = set()
    for sm in m.family_members_with_points():
        c = sm.get_stroke_color() if sm.get_stroke_width() > 1e-3 else sm.get_fill_color()
        out.add(c.to_hex().upper())
    return out


def fautes_sens(seg, dur, ep_dir=None, strict=True):
    """Fautes de code couleur de sens d'un plan : (fautes, remarques, nombre
    d'elements juges).

    Ce que le plan presente comme une perte est trace en NEG et son montant
    porte le signe moins ; un gain est en ambre (INTEREST), avec un signe
    plus. Juge deux fois : sur le brief (une `couleur` ou un `montant` qui
    contredit la `nature`) et sur les objets que le moteur pose vraiment.

    Un lien trace en NEG sans `nature` : refuse si `strict` (script ecrit
    contre le catalogue actuel, plan d'essai), simple remarque sinon (script
    anterieur a la regle)."""
    from components import SIGNE_SENS, NATURES, _PALETTE, a_motif
    from style import NEG, INTEREST, MANQUE
    # La charte fait foi, pas la table du moteur : c'est elle que l'on controle.
    COULEUR_SENS = {"gain": INTEREST, "perte": NEG, "manque_a_gagner": MANQUE}
    fautes, remarques = [], []
    sp = plans_du_segment(seg, dur, ep_dir)
    if sp:
        n = 0
        for plan, _, d in sp[0]:
            f, r, k = fautes_sens(plan, d, None, strict)
            fautes += [f"plan {plan['_plan']} : {x}" for x in f]
            remarques += [f"plan {plan['_plan']} : {x}" for x in r]
            n += k
        return fautes, remarques, n
    mb = seg.get("manim_brief") or {}
    if mb.get("composant") == "Flux":
        for i, ln in enumerate(mb.get("liens") or [], 1):
            nature = ln.get("nature", "neutre")
            if nature not in NATURES:
                fautes.append(f"link_{i} : nature {nature!r} inconnue ({', '.join(NATURES)})")
                continue
            if nature == "manque_a_gagner":
                # Regle d'Alexandre du 15/11/2026, sans egard a l'age du script :
                # un lien de Flux est un mouvement d'argent ; un manque a gagner
                # est un ecart, rien ne circule. Sur EP004 S07 et S22, la fleche
                # arrivait sur le spectateur et se lisait comme une somme recue.
                fautes.append(f"link_{i} : manque_a_gagner interdit sur un lien de Flux - un "
                              f"manque a gagner n'est pas un mouvement d'argent, c'est un "
                              f"ecart : montre-le par une Comparaison, des Bars, une Cascade, "
                              f"une Grille ou une Distribution")
                continue
            c = ln.get("couleur")
            if nature == "neutre":
                if _PALETTE.get(c, c) == COULEUR_SENS["perte"]:
                    (fautes if strict else remarques).append(
                        f"link_{i} est trace en NEG sans `nature` : NEG dit une perte, "
                        f"ecris \"nature\": \"perte\" (ou change de couleur)")
                continue
            if c is not None and _PALETTE.get(c, c) != COULEUR_SENS[nature]:
                fautes.append(f"link_{i} : {nature} declare en couleur {c} - "
                              + {"perte": "une perte se trace en NEG, jamais en ambre ni en bleu",
                                 "gain": "un gain se trace en ambre (INTEREST)",
                                 "manque_a_gagner": "un manque a gagner se trace en MANQUE, "
                                                    "en pointilles"}[nature])
            v = ln.get("montant")
            if v is not None and float(v) < 0 and nature == "gain":
                fautes.append(f"link_{i} : gain de montant negatif ({v})")
    comp = mb.get("composant")
    # Scene : NEG dit une perte. Un objet trace ou rempli en NEG sans action de
    # perte sur lui est refuse ; une action de perte se dessine en NEG, un gain
    # en ambre (juge ensuite sur les objets poses, cues.sens).
    if comp == "Scene":
        pertes = {a.get("objet") for a in mb.get("actions") or []
                  if a.get("nature", "perte" if a.get("action") == "fondre" else "neutre")
                  == "perte"}
        for k, o in enumerate(mb.get("objets") or [], 1):
            for cle in ("couleur", "remplissage"):
                c = o.get(cle)
                if c is not None and _PALETTE.get(c, c) == COULEUR_SENS["perte"]                         and k not in pertes:
                    fautes.append(f"objet_{k} : {cle} NEG sans action de perte - NEG dit une "
                                  f"perte (\"nature\": \"perte\" sur l'action qui la montre)")
    # Comparaison a ligne de reference : la reference est neutre, la jauge
    # suspendue dit un manque a gagner ou une perte, rien d'autre.
    if comp == "Comparaison" and mb.get("reference"):
        from components import REFERENCE_NATURES
        k = mb["reference"].get("option") if isinstance(mb["reference"], dict) else None
        nats = mb.get("natures") or ["neutre", "neutre"]
        if k in (1, 2) and len(nats) == 2:
            if nats[k - 1] != "neutre":
                fautes.append(f"option_{k} : la reference est un repere neutre, pas "
                              f"{nats[k - 1]!r} - ecris \"neutre\" a son rang dans `natures`")
            if nats[2 - k] not in REFERENCE_NATURES:
                fautes.append(f"option_{3 - k} : sous une ligne de reference, la jauge dit un "
                              f"manque_a_gagner ou une perte, pas {nats[2 - k]!r}")
    # Toutes familles : jamais une valeur a 0 a cote d'un manque a gagner. Une
    # colonne vide a cote d'une jauge fait lire que l'autre option rapporte
    # plus (EP004 S07 et S22, plan du 16/11/2026) : la reference est une ligne.
    zeros = []
    if comp == "Comparaison" and not mb.get("reference"):
        nats = mb.get("natures") or []
        if "manque_a_gagner" in nats:
            zeros = [f"value_{g + 1}" for g, r in enumerate(mb.get("donnees") or [])
                     if float(r[1]) == 0 and nats[int(r[0]) - 1] != "manque_a_gagner"]
    elif comp == "Bars" and "manque_a_gagner" in (mb.get("natures") or []):
        nats, simple = mb["natures"], mb.get("mode") == "simple"
        for g, r in enumerate(mb.get("donnees") or []):
            for s_i, val in enumerate(r[1:]):
                i = g if simple else s_i
                nat = nats[i] if i < len(nats) else None
                if float(val) == 0 and nat != "manque_a_gagner":
                    zeros.append(f"bar_{g + 1}" if simple else f"bar_{g + 1}_{s_i + 1}")
    elif comp == "Grille":
        gr = mb.get("groupes") or []
        if any(g.get("nature") == "manque_a_gagner" for g in gr):
            zeros = [f"groupe_{i + 1}" for i, g in enumerate(gr)
                     if g.get("cases") == 0 and g.get("nature") != "manque_a_gagner"]
    for nom in zeros:
        fautes.append(f"{nom} : valeur a 0 a cote d'un manque a gagner - une colonne a 0 fait "
                      f"lire que l'autre option rapporte plus ; la reference est une ligne "
                      f"(Comparaison, `reference`)")
    from components import ACCENTS_MAX, ACCENT_COULEURS
    if isinstance(mb.get("accents"), list) and len(mb["accents"]) > ACCENTS_MAX:
        fautes.append(f"{len(mb['accents'])} accents (maximum {ACCENTS_MAX} par plan)")
        return fautes, remarques, 0
    cues = composer(seg, dur, ep_dir)
    # Accent : le cadre porte la couleur de la nature de ce qu'il entoure.
    for nom, cle, cadre, nature in getattr(cues, "accents", []):
        voulu = ACCENT_COULEURS[nature].upper()
        vues = _teintes(cadre)
        if vues != {voulu}:
            fautes.append(f"{nom} ({cle}, {nature}) : cadre en {', '.join(sorted(vues))} au "
                          f"lieu de {voulu}")
    # L'ambre dit un gain (decision d'Alexandre du 16/12/2026, EP003 S08 b et
    # S14) : une serie, une barre ou une jauge en ambre doit etre declaree en
    # gain (`natures`). Juge sur ce que le moteur pose vraiment, couleur par
    # defaut comprise.
    motifs_ambre = {"LineChart": r"series_\d+", "Areas": r"area_\d+",
                    "Bars": r"bar_\d+(_\d+)?", "Comparaison": r"value_\d+"}
    if comp in motifs_ambre:
        import re
        gains = {e["nom"] for e in cues.sens if e["nature"] == "gain"}
        ambre = INTEREST.upper()
        for cle, objs in sorted(cues.parties.items()):
            if not re.fullmatch(motifs_ambre[comp], cle) or cle in gains or not objs:
                continue
            if ambre in _teintes(objs[0]):
                (fautes if strict else remarques).append(
                    f"{cle} en ambre sans etre declare en gain - l'ambre (INTEREST) dit un "
                    f"gain : ecris \"gain\" a son rang dans `natures`, ou une autre couleur "
                    f"dans `couleurs` (CONTRIB, TEAL, WHITE_DIM)")
    for e in cues.sens:
        nature, nom = e["nature"], e["nom"]
        voulu = COULEUR_SENS[nature].upper()
        vues = set()
        for m in e["objets"] + ([e["montant"]] if e["montant"] is not None else []):
            vues |= _teintes(m)
        if vues != {voulu}:
            fautes.append(f"{nom} : {nature} dessine en {', '.join(sorted(vues))} au lieu de "
                          f"{voulu}")
        if nature == "manque_a_gagner":
            # Le second signal, sans la couleur : pointilles ou hachures.
            motifs = e.get("motif") or []
            sans = [m for m in motifs if not a_motif(m)]
            if not motifs or sans:
                fautes.append(f"{nom} : manque a gagner sans son motif (pointilles pour un "
                              f"trait, hachures pour une surface)")
        # Le signe ne vaut que pour un montant : une frequence (Grille) dit son
        # sens par sa seule couleur.
        if e["montant"] is not None and e.get("signe", True) and nature in SIGNE_SENS:
            texte = getattr(e["montant"], "text", "")
            if not texte.startswith(SIGNE_SENS[nature]):
                fautes.append(f"{nom} : montant « {texte} » sans signe "
                              f"{'moins' if nature == 'perte' else 'plus'}")
    return fautes, remarques, len(cues.sens)


def check_sens(segments, durations, ep_dir, strict=True):
    """Controle bloquant du code couleur de sens (voir `fautes_sens`).
    `strict` : le script a ete ecrit contre le catalogue actuel.
    Renvoie (lignes du rapport, fautes)."""
    lignes, fautes = [], []
    for s in segments:
        sid = s["id"]
        if s["type_visuel"] != "manim":
            continue
        kind = _famille(s)
        try:
            f, rq, n = fautes_sens(s, durations[sid].audio, ep_dir, strict)
        except SystemExit as e:
            f, rq, n = [f"non construit - {e}"], [], 0
        if not (f or rq or n):
            continue
        lignes.append(f"  {sid:<4} {kind:<15} {n} gain(s) ou perte(s) declare(s)"
                      + (f"   << REFUS ({len(f)})" if f else ""))
        lignes += [f"       remarque : {x}" for x in rq]
        fautes += [f"{sid} ({kind}) : {x}" for x in f]
    return lignes or ["  aucun gain ni perte declare"], fautes


def refuser_sens(fautes):
    raise SystemExit(f"REFUS : {len(fautes)} faute(s) de code couleur de sens (controle "
                     f"bloquant) :\n  " + "\n  ".join(fautes)
                     + "\nUne perte : NEG et signe moins ; un gain : ambre et signe plus "
                       "(video/CATALOGUE.md, R10).")


def refuser_placement(fautes):
    raise SystemExit(f"REFUS : {len(fautes)} faute(s) de placement (encart ou libelle qui "
                     f"recouvre un element ou sort de l'image, controle bloquant) :\n  "
                     + "\n  ".join(fautes)
                     + "\nRaccourcis le libelle ou deplace l'element (video/CATALOGUE.md, "
                       "section 3).")


def refuser_nouveaute(fautes):
    from briefs import MAX_STILL
    raise SystemExit(f"REFUS : {len(fautes)} intervalle(s) de plus de {MAX_STILL:.0f} s sans "
                     f"element nouveau (R6, controle bloquant) :\n  " + "\n  ".join(fautes)
                     + "\nAjoute une revelation ou un overlay visible dans chaque intervalle "
                       "(video/CATALOGUE.md, R6).")


def check_density(final, tl, segments, dest):
    """Controle final : carte de densite de l'episode monte, en pixels.

    Avertit pour chaque plage figee de plus de 4 s, quel que soit le type de
    plan. Ne bloque rien : le montage est deja ecrit."""
    import densite
    kinds = {s["id"]: _famille(s)
             if s["type_visuel"] == "manim" else s["type_visuel"] for s in segments}
    segs = [{"id": r["id"], "type_visuel": kinds.get(r["id"], "?"),
             "debut_s": r["debut_s"], "fin_s": r["fin_s"]} for r in tl["segments"]]
    res = densite.carte(final, segs, dest)
    print(f"densite     : {dest / 'densite.png'}  (ecran fige > {densite.MAX_STILL:.0f} s : "
          f"{res['total_fige_s']:.0f} s sur {res['duree_s']:.0f} s, "
          f"{100 * res['part_fige']:.0f} %, {len(res['plages'])} plages)")
    for p in res.get("plages_exclues") or []:
        print(f"              hors R6 (exception du catalogue) : {p['segment']} "
              f"({p['type_visuel']}), {p['duree_s']:.1f} s a partir de "
              f"{p['debut_segment_s']:.1f} s")
    for p in res["plages"]:
        print(f"[ATTENTION] {p['segment']} ({p['type_visuel']}) : ecran fige {p['duree_s']:.1f} s "
              f"a partir de {p['debut_segment_s']:.1f} s", file=sys.stderr)


def main():
    # Une console Windows en cp1252 ne sait pas ecrire le vrai signe moins ni
    # l'espace fine : le rapport ne doit pas s'arreter pour autant.
    for flux in (sys.stdout, sys.stderr):
        try:
            flux.reconfigure(errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser()
    ap.add_argument("--ep", required=True)
    ap.add_argument("--only", nargs="*", default=None,
                    help="ne rendre que ces segments (le montage est alors partiel)")
    ap.add_argument("--preview", action="store_true", help="960x540, rendu rapide")
    ap.add_argument("--skip-render", action="store_true",
                    help="reutilise les plans deja rendus")
    ap.add_argument("--check", action="store_true",
                    help="ecrit et affiche la timeline, sans aucun rendu")
    ap.add_argument("--locale", default="fr",
                    help="typographie des nombres a l'ecran (fr, en)")
    args = ap.parse_args()

    ep_dir = PROJECT / "episodes" / args.ep
    if not ep_dir.exists():
        raise SystemExit(f"episode introuvable : {ep_dir}")

    from timeline import (load_durations, build_timeline, write_timeline, print_timeline,
                          ajuster, Duree)
    import nombres
    nombres.set_locale(args.locale)

    script = json.loads((ep_dir / "script.json").read_text(encoding="utf-8"))
    # ecran_fin : prolonge en silence jusqu'a 20 s (timeline.ajuster).
    durations = ajuster(script, load_durations(ep_dir / "audio" / "durations.json"))
    segments = script["segments"]
    chaine_line = check_chaine(segments)

    # Contre quelle version du catalogue le script a-t-il ete ecrit ? Un ecart
    # est signale a chaque build, sans rien bloquer.
    cat_line = check_catalogue(args.ep, script)

    # La timeline est la seule source des timecodes : ecrite avant tout rendu,
    # elle sert aussi aux sous-titres et au controle final.
    tl = build_timeline(args.ep, script, durations, ep_dir, strict=True)
    # Les timecodes ecrits dans metadonnees.md doivent etre ceux du montage.
    from timeline import _titres_meta
    ecarts = [(m[0], c["tc"], c["titre"]) for m, c in zip(_titres_meta(ep_dir), tl["chapitres"])
              if m[0] != c["tc"]]
    if ecarts:
        from timeline import warn
        warn(f"{args.ep} : metadonnees.md ne porte pas les timecodes du montage : "
             + "; ".join(f"{a} au lieu de {b} ({t})" for a, b, t in ecarts))
    write_timeline(tl, ep_dir / "build")
    if args.check:
        print_timeline(tl)
        print(f"\n  {cat_line}")
        print(f"  {chaine_line}")
        check_revelations(segments, durations, ep_dir / "video" / "plans_cales",
                          (ep_dir / "script.json", ep_dir / "audio" / "durations.json"),
                          ep_dir=ep_dir)
        print(f"\n  ecrit : {ep_dir / 'build' / 'timeline.json'}")
        print(f"          {ep_dir / 'build' / 'chapitres.txt'}")
        from briefs import MAX_STILL
        # Un script ecrit contre le catalogue actuel en connait toutes les
        # regles ; dans un script anterieur, les regles venues depuis (marge
        # autour d'un encart, lien NEG sans `nature`) sont seulement signalees.
        md5_script = str((script.get("meta") or {}).get("catalogue_md5") or "").strip().lower()
        actuel = md5_script in _md5_variants((ROOT / "CATALOGUE.md").read_bytes())
        lignes, fautes = check_nouveaute(segments, durations, ep_dir)
        print(f"\n  element nouveau : aucun intervalle de plus de {MAX_STILL:.0f} s, tout "
              f"type de plan (bloquant)")
        print("\n".join(lignes))
        lignes_p, fautes_p = check_placement(segments, durations, ep_dir, strict=actuel)
        print("\n  placement : aucun encart ni libelle ne recouvre un element ni ne sort de "
              "l'image (bloquant)")
        print("\n".join(lignes_p))
        lignes_s, fautes_s = check_sens(segments, durations, ep_dir, strict=actuel)
        print("\n  sens : une perte en NEG avec son signe moins, un gain en ambre avec son "
              "signe plus (bloquant)")
        print("\n".join(lignes_s))
        # Part de la typographie (12/12/2026) : un quart de la duree de
        # l'episode au plus ; refus pour un script au catalogue actuel,
        # remarque pour un script anterieur (decision d'Alexandre).
        d_typo, d_tot = part_typo(segments, tl)
        part = d_typo / d_tot if d_tot else 0.0
        print(f"\n  typographie : {d_typo:.1f} s sur {d_tot:.1f} s, soit "
              f"{100 * part:.1f} % de l'episode ({100 * TYPO_PART_MAX:.0f} % au plus, "
              f"{'bloquant' if actuel else 'remarque : script anterieur'})".replace(".", ","))
        refus = []
        if part > TYPO_PART_MAX:
            msg = (f"typo_cinetique : {100 * part:.1f} % de la duree de l'episode "
                   f"({d_typo:.1f} s sur {d_tot:.1f} s), plus d'un quart".replace(".", ","))
            if actuel:
                refus.append(f"REFUS - {msg}")
            else:
                print(f"       remarque : {msg}")
        for f, refuser in ((fautes, refuser_nouveaute), (fautes_p, refuser_placement),
                           (fautes_s, refuser_sens)):
            if f:
                try:
                    refuser(f)
                except SystemExit as e:
                    refus.append(str(e))
        if refus:
            raise SystemExit("\n".join(refus))
        print("  controles bloquants : passes")
        return


    vdir = ep_dir / "video"
    scenes_dir, conf_dir, media_dir = vdir / "plans", vdir / "plans_cales", vdir / "_manim"
    for d in (scenes_dir, conf_dir, media_dir):
        d.mkdir(parents=True, exist_ok=True)

    w, h = (960, 540) if args.preview else (1920, 1080)
    todo = [s for s in segments if not args.only or s["id"] in args.only]
    frames = {r["id"]: round(r["fin_s"] * FPS) - round(r["debut_s"] * FPS)
              for r in tl["segments"]}

    # --- rendu ---------------------------------------------------------------
    t0 = time.time()
    for i, seg in enumerate(todo, 1):
        sid = seg["id"]
        d = durations[sid]
        out = scenes_dir / f"{sid}.mp4"
        if args.skip_render and out.exists():
            print(f"[{i:2d}/{len(todo)}] {sid}  (deja rendu)", flush=True)
        else:
            comp = (" + ".join(p.get("composant", "?") for p in seg["manim_brief"]["plans"])
                    if "plans" in (seg.get("manim_brief") or {})
                    else seg["manim_brief"]["composant"]) \
                if seg["type_visuel"] == "manim" else seg["type_visuel"]
            print(f"[{i:2d}/{len(todo)}] {sid}  {comp:<18} {d.audio:5.2f}s"
                  f" + {d.silence:.2f}s tenus", flush=True)
            # La scene ne dure que le temps de la voix : aucune animation ne
            # peut partir pendant la respiration, qui est ajoutee au calage.
            from briefs import with_voice
            # Un ecran de fin s'anime toute sa duree, prolongation comprise :
            # rien n'est tenu fige pendant le silence.
            vit = d.total if seg["type_visuel"] == "ecran_fin" else d.audio
            render_segment(with_voice(seg, ep_dir), vit, scenes_dir, media_dir, w, h)
        cale = Duree(d.total, 0.0, d.total) if seg["type_visuel"] == "ecran_fin" else d
        conform(out, cale, conf_dir / f"{sid}.mp4", frames[sid])
    print(f"-- plans rendus en {time.time() - t0:.0f}s", flush=True)

    if args.only:
        print("montage partiel : plans dans", conf_dir)
        return

    # --- bande son -----------------------------------------------------------
    order = [s["id"] for s in segments]
    voice = voice_track(ep_dir, order, durations, vdir / "voix.wav")
    offsets = {r["id"]: r["debut_s"] for r in tl["segments"]}

    # --- sous-titres ---------------------------------------------------------
    from subtitles import build_srt
    n_cards = build_srt(ep_dir / "audio" / "alignments", order, offsets,
                        vdir / f"{args.ep}.srt")

    # --- image + son ---------------------------------------------------------
    mute = vdir / "_image.mp4"
    concat([conf_dir / f"{sid}.mp4" for sid in order], mute, extra=["-c", "copy"])

    # --- musique de fin et mastering (config/charte.json, musique_fin.py) ---
    import musique_fin
    voix, sr = musique_fin.lire_wav(voice)
    fin = next((r for r in tl["segments"]
                if any(s["id"] == r["id"] and s["type_visuel"] == "ecran_fin"
                       for s in segments)), None)
    piste, rapport, _ = musique_fin.bande_finale(
        voix, sr, fin and fin["fin_voix_s"], musique_fin.duree_image(mute),
        fin and (fin["debut_s"], fin["fin_voix_s"]))
    bande = vdir / "bande.wav"
    musique_fin.ecrire_wav(bande, piste, sr)

    final = vdir / f"{args.ep}.mp4"
    sh(["ffmpeg", "-y", "-loglevel", "error", "-i", str(mute), "-i", str(bande),
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "44100",
        "-movflags", "+faststart", "-shortest", str(final)])
    mute.unlink(missing_ok=True)
    shutil.rmtree(media_dir, ignore_errors=True)

    # --- controle ------------------------------------------------------------
    vd, ad = probe(final), tl["duree_totale_s"]
    mm, ss = divmod(int(vd), 60)
    print()
    print(f"video   : {final}")
    print(f"duree   : {mm}:{ss:02d}  ({vd:.2f}s, timeline {ad:.2f}s, ecart {vd - ad:+.2f}s)")
    print(f"sous-titres : {vdir / (args.ep + '.srt')}  ({n_cards} cartons)")
    if "mastering" in rapport:
        m = rapport["mastering"]
        print(f"mastering   : {m['avant_lufs']} -> {m['apres_lufs']} LUFS, crete "
              f"{m['avant_dbtp']} -> {m['apres_dbtp']} dBTP, gain {m['gain_db']:+.2f} dB, "
              f"limiteur sur {100 * m['part_limitee']:.1f} % des echantillons")
    if "musique_fin" in rapport:
        mf = rapport["musique_fin"]
        f = mf.get("apres_mastering", mf["avant_mastering"])
        print(f"musique fin : des {mf['debut_s']:.2f} s, {f['ecart_sous_voix_db']} dB sous la "
              f"voix, fin a {f['musique_fin_lufs']} LUFS" + (f"  {mf['ATTENTION']}"
                                                              if "ATTENTION" in mf else ""))
    print(f"timeline    : {ep_dir / 'build' / 'timeline.json'}")
    print(f"chapitres   : {ep_dir / 'build' / 'chapitres.txt'}")
    if vd < 480:
        print("ATTENTION : sous 8 minutes, les coupures intermediaires ne se debloquent pas")
    for k, m in enumerate(tl["midrolls"], 1):
        print(f"mid-roll {k} : {m['tc']}  (apres {m['apres']})")
    check_density(final, tl, segments, ep_dir / "build")
    if any(s["type_visuel"] == "ecran_fin" for s in segments):
        import plans_chaine
        z = plans_chaine.exporter_zones(ep_dir / "build" / "ecran_fin_zones.png",
                                        vdir / "_zones")
        shutil.rmtree(vdir / "_zones", ignore_errors=True)
        fin = next(r for r in tl["segments"]
                   if any(s["id"] == r["id"] and s["type_visuel"] == "ecran_fin"
                          for s in segments))
        print(f"ecran fin   : {fin['id']}, voix {fin['duree_audio_s']:.2f} s + "
              f"{fin['silence_apres_s']:.2f} s de prolongation silencieuse ; zones : {z}")


if __name__ == "__main__":
    main()

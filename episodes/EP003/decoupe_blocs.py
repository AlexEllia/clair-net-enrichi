# -*- coding: utf-8 -*-
"""EP003 - decoupe des blocs en segments (phase 5). Frontiere = milieu de la pause entre le dernier caractere
d'un segment et le premier caractere (balise exclue) du suivant. Alignements re-bases sur le debut du segment.
Jonction entre blocs : pause effective portee a 1,4 s (silence_apres_s du dernier segment du bloc)."""
import json, os, re, wave
EP = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(EP, "audio"); B = os.path.join(A, "blocs")
M = json.load(open(os.path.join(EP, "tts_manifest.json"), encoding="utf-8"))
tt = {g["id"]: g["texte_tts"] for g in M["segments"]}
os.makedirs(os.path.join(A, "alignments"), exist_ok=True)
JONCTION = 1.4
dur = {}; info = []
for bi, bloc in enumerate(M["blocs"]):
    al = json.load(open(os.path.join(B, f"{bloc['id']}_alignement.json"), encoding="utf-8"))["alignment"]
    ch, st, en = al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]
    texte = "".join(ch); assert texte == " ".join(tt[i] for i in bloc["segments"])
    w = wave.open(os.path.join(B, f"{bloc['id']}_brut.wav")); sr = w.getframerate(); nf = w.getnframes()
    frames = w.readframes(nf); sw = w.getsampwidth(); nc = w.getnchannels(); w.close()
    fin_fichier = nf / sr
    pos = 0; spans = []
    for sid in bloc["segments"]:
        t = tt[sid]; a, b = pos, pos + len(t); pos = b + 1
        m = re.match(r"\[[^\]]+\]\s*", t); c0 = a + (m.end() if m else 0)        # premier caractere hors balise
        # premier/dernier caractere non blanc
        while texte[c0].isspace(): c0 += 1
        c1 = b - 1
        while texte[c1].isspace(): c1 -= 1
        spans.append((sid, a, b, c0, c1))
    cuts = [0.0]
    for (s1, a1, b1, c01, c11), (s2, a2, b2, c02, c12) in zip(spans, spans[1:]):
        cuts.append(round((en[c11] + st[c02]) / 2, 4))
    cuts.append(fin_fichier)
    for k, (sid, a, b, c0, c1) in enumerate(spans):
        t0, t1 = cuts[k], cuts[k + 1]
        i0, i1 = int(round(t0 * sr)), int(round(t1 * sr))
        out = wave.open(os.path.join(A, f"{sid}.wav"), "wb"); out.setnchannels(nc); out.setsampwidth(sw); out.setframerate(sr)
        out.writeframes(frames[i0 * sw * nc:i1 * sw * nc]); out.close()
        seg_al = {"characters": ch[a:b], "character_start_times_seconds": [round(x - t0, 4) for x in st[a:b]],
                  "character_end_times_seconds": [round(x - t0, 4) for x in en[a:b]],
                  "debut_voix_s": round(st[c0] - t0, 4), "fin_voix_s": round(en[c1] - t0, 4), "coupe_dans_bloc_s": [t0, t1], "bloc": bloc["id"]}
        json.dump(seg_al, open(os.path.join(A, "alignments", f"{sid}.json"), "w", encoding="utf-8"), ensure_ascii=False)
        dur[sid] = {"duree_audio_s": round((i1 - i0) / sr, 3), "silence_apres_s": 0.0}
    info.append({"bloc": bloc["id"], "fin_fichier": fin_fichier, "fin_derniere_voix": en[spans[-1][4]],
                 "debut_premiere_voix": st[spans[0][3]], "dernier": spans[-1][0]})
# jonctions
for prev, nxt in zip(info, info[1:]):
    naturelle = (prev["fin_fichier"] - prev["fin_derniere_voix"]) + nxt["debut_premiere_voix"]
    dur[prev["dernier"]]["silence_apres_s"] = round(max(0.0, JONCTION - naturelle), 3)
    print(f"jonction {prev['bloc']}->{nxt['bloc']} : pause naturelle {naturelle:.3f} s, silence ajoute {dur[prev['dernier']]['silence_apres_s']} s")
for sid in dur: dur[sid]["duree_totale_s"] = round(dur[sid]["duree_audio_s"] + dur[sid]["silence_apres_s"], 3)
json.dump(dur, open(os.path.join(A, "durations.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
tot_a = sum(v["duree_audio_s"] for v in dur.values()); tot = sum(v["duree_totale_s"] for v in dur.values())
print(f"voix (coupure a coupure) {tot_a:.2f} s ; total avec jonctions {tot:.2f} s = {int(tot//60)} min {tot%60:.1f} s")
print(json.dumps({k: v["duree_totale_s"] for k, v in dur.items()}))

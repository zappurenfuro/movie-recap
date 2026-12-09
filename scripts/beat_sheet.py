"""Sentence-level picture sync for full recaps. See references/sync-editing.md.

Run from the recap's work folder, which holds sync.json:
  {"source": "film.mp4", "alignment": "vo_aligned.json", "export": "recap.mp4",
   "fps": 24, "nameplates": ["ANNA"], "ffmpeg": "optional path"}

  cuts                       detect the film's camera cuts -> cuts.txt
  sheet START END STEP NAME  labelled source frames -> sheets/NAME.jpg
  shots START END NAME       frames of every camera shot in a range
  words [ID_PREFIX ...]      narration sentences with word times
  build [ID_PREFIX ...]      specs/<id>.txt -> beats/<id>.json
  check                      pre-render gates; writes edit_manifest.json
  qa [ID_PREFIX ...]         one export frame per beat at its cue word, plus black stretches
"""
import bisect, json, re, shutil, subprocess, sys, textwrap
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
from pathlib import Path

LEAD, PLATE, MIN_SHOT, HELD, MAX_SHOT, CUT_SCORE = 0.25, 2.6, 1.5, 4.5, 6.0, 0.2


def cfg():
    c = json.loads(Path("sync.json").read_text(encoding="utf-8"))
    c["ffmpeg"] = c.get("ffmpeg") or shutil.which("ffmpeg")
    c.setdefault("fps", 24)
    return c


def narration():
    d = json.loads(Path(cfg()["alignment"]).read_text(encoding="utf-8"))
    paras, total = d["paragraphs"], d["total_dur"]
    for i, p in enumerate(paras):
        p["from"] = 0.0 if i == 0 else p["start"]
        p["to"] = paras[i + 1]["start"] if i + 1 < len(paras) else total
    return paras, total


def sentences(paras):
    out = []
    for p in paras:
        cur = []
        for i, w in enumerate(p["words"]):
            cur.append(w)
            if re.search(r"[.?!]['\"]?$", w["w"].strip()) or i + 1 == len(p["words"]):
                out.append({"id": f"S{len(out):03d}", "para": p["id"], "s": cur[0]["s"], "e": cur[-1]["e"],
                            "words": cur, "text": " ".join(x["w"].strip() for x in cur)})
                cur = []
    return out


def word_times(p, word):
    norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
    return [w["s"] for w in p["words"] if norm(w["w"]) == norm(word)]


def wanted(paras, prefixes):
    return [p for p in paras if not prefixes or any(p["id"].startswith(x) for x in prefixes)]


def build(prefixes):
    paras, _ = narration()
    sents = sentences(paras)
    Path("beats").mkdir(exist_ok=True)
    for p in wanted(paras, prefixes):
        shots, plate = [], None
        for line in Path("specs", p["id"] + ".txt").read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("NAMEPLATE"):
                _, name, t = line.split()
                plate = {"name": name, "out_time": float(t)}
                continue
            head, shows = line.split("|", 1)
            cue, src_in = head.split()
            if cue.startswith("@"):
                t, _, word = cue[1:].partition(":")
                t = float(t)
            else:
                word, _, n = cue.partition("#")
                times = word_times(p, word)
                if len(times) < int(n or 1):
                    sys.exit(f"{p['id']}: cue '{cue}' is not in the narration")
                t = times[int(n or 1) - 1] - LEAD
            shots.append({"out_start": round(t, 3), "src_in": float(src_in), "word": word, "shows": shows.strip()})
        shots[0]["out_start"] = round(p["from"], 3)
        mine = [s for s in sents if s["para"] == p["id"]]
        for s, nxt in zip(shots, shots[1:] + [{"out_start": p["to"]}]):
            s["dur"] = round(nxt["out_start"] - s["out_start"], 3)
            if s["dur"] <= 0:
                sys.exit(f"{p['id']}: cues out of order at {s['out_start']}")
            before = [x["id"] for x in mine if x["s"] <= s["out_start"] + LEAD + 0.3]
            s["sid"] = before[-1] if before else mine[0]["id"]
        out = {"para": p["id"], "shots": shots, **({"nameplate": plate} if plate else {})}
        Path("beats", p["id"] + ".json").write_text(json.dumps(out, indent=1), encoding="utf-8")
        print(p["id"], len(shots), "shots")


def load_cuts():
    t, out = 0.0, []
    for line in Path("cuts.txt").read_text().splitlines():
        m = re.search(r"pts_time:([\d.]+)", line)
        if m:
            t = float(m[1])
        elif "scene_score=" in line and float(line.split("=")[1]) > CUT_SCORE:
            out.append(t)
    return out


def check():
    c = cfg()
    fps = c["fps"]
    paras, total = narration()
    by_id = {p["id"]: p for p in paras}
    shots, plates = [], []
    for p in paras:
        b = json.loads(Path("beats", p["id"] + ".json").read_text(encoding="utf-8"))
        shots += [dict(s, para=p["id"]) for s in b["shots"]]
        if b.get("nameplate"):
            plates.append((b["nameplate"]["name"], b["nameplate"]["out_time"]))
    shots.sort(key=lambda s: s["out_start"])
    bounds = [round(s["out_start"] * fps) for s in shots] + [round(total * fps)]
    bounds[0] = 0
    cuts = load_cuts()
    fail, note, used = [], [], {}
    for i, s in enumerate(shots):
        s["f0"], s["nf"] = bounds[i], bounds[i + 1] - bounds[i]
        length = s["nf"] / fps
        tag = f"[{s['para']} out {s['out_start']:.2f} src {s['src_in']:.2f}]"
        if not MIN_SHOT <= length <= MAX_SHOT:
            fail.append(f"length {length:.2f}s {tag}")
        elif length > HELD:
            note.append(f"held {length:.2f}s, only for an action that must be read {tag} {s['shows'][:60]}")
        if s["word"] and not any(s["out_start"] - 0.05 <= t < s["out_start"] + length for t in word_times(by_id[s["para"]], s["word"])):
            fail.append(f"cue '{s['word']}' is not spoken during the shot {tag}")
        inside = [x for x in cuts if s["src_in"] + 0.5 / fps < x < s["src_in"] + length - 0.5 / fps]
        if inside:
            fail.append(f"camera cut inside the shot at src {[round(x, 2) for x in inside]} {tag}")
        # two clips of one camera shot look like a repeat even when their source ranges don't overlap
        k = bisect.bisect_right(cuts, s["src_in"] + 0.5 / fps)
        if k in used:
            note.append(f"same camera shot as out {used[k]:.2f}, looks repeated {tag}")
        used[k] = s["out_start"]
    spans = sorted((s["src_in"], s["src_in"] + s["nf"] / fps, s["out_start"]) for s in shots)
    for a, b in zip(spans, spans[1:]):
        if b[0] < a[1] - 0.05:
            fail.append(f"source footage reused: out {a[2]:.2f} and out {b[2]:.2f}")
    if sorted(n for n, _ in plates) != sorted(c.get("nameplates", [])):
        fail.append(f"nameplates in beats {plates} differ from sync.json")
    for name, t in plates:
        if not any(s["f0"] / fps - 0.05 <= t and t + PLATE <= (s["f0"] + s["nf"]) / fps + 0.05 for s in shots):
            fail.append(f"nameplate {name} at {t} does not fit inside one shot")
    Path("edit_manifest.json").write_text(json.dumps({"total_dur": total, "nameplates": plates, "shots": shots}, indent=1), encoding="utf-8")
    for line in note:
        print("LOOK", line)
    for line in fail:
        print("FAIL", line)
    print(f"{len(shots)} shots, {len(fail)} failures, {len(note)} to look at")
    return 1 if fail else 0


def grab(video, t, width):
    from PIL import Image
    r = subprocess.run([cfg()["ffmpeg"], "-v", "error", "-ss", f"{t:.3f}", "-i", video, "-frames:v", "1",
                        "-vf", f"scale={width}:-2", "-f", "image2pipe", "-vcodec", "mjpeg", "-"], capture_output=True)
    return Image.open(BytesIO(r.stdout)).convert("RGB")


def grid(video, cells, name, cols, width=320, side=0):
    """cells = [(time, label)]. side > 0 puts one cell per row with its label beside it."""
    from PIL import Image, ImageDraw, ImageFont
    with ThreadPoolExecutor(8) as ex:
        ims = list(ex.map(lambda x: grab(video, x[0], width), cells))
    font = ImageFont.load_default(15)
    w, h = width + side, ims[0].height + (0 if side else 20)
    h = max(h, 100)
    sheet = Image.new("RGB", (w * cols, h * ((len(cells) + cols - 1) // cols)), (20, 20, 20))
    d = ImageDraw.Draw(sheet)
    for i, ((_, label), im) in enumerate(zip(cells, ims)):
        x, y = (i % cols) * w, (i // cols) * h
        sheet.paste(im, (x, y + (0 if side else 20)))
        d.multiline_text((x + (width + 8 if side else 4), y + 3), label, font=font, fill=(255, 255, 0))
    out = Path("sheets", name + ".jpg")
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out, quality=82)
    print(out, len(cells), "frames")


def qa(prefixes):
    c = cfg()
    fps = c["fps"]
    paras, _ = narration()
    text = {s["id"]: s["text"] for s in sentences(paras)}
    shots = json.loads(Path("edit_manifest.json").read_text(encoding="utf-8"))["shots"]
    for p in wanted(paras, prefixes):
        cells = []
        for s in (x for x in shots if x["para"] == p["id"]):
            start, end = s["f0"] / fps, (s["f0"] + s["nf"]) / fps
            hits = [t for t in word_times(p, s["word"]) if start - 0.05 <= t < end] if s["word"] else []
            t = min(hits[0] + 0.15, end - 0.1) if hits else (start + end) / 2
            head = f"{int(t // 60)}:{t % 60:04.1f}  src {s['src_in']:.1f}  {s['sid']}  cue '{s['word']}'"
            cells.append((t, "\n".join([head] + textwrap.wrap(text.get(s["sid"], ""), 64))))
        grid(c["export"], cells, "qa/" + p["id"], 1, 384, 520)
    r = subprocess.run([c["ffmpeg"], "-hide_banner", "-hwaccel", "auto", "-i", c["export"], "-an",
                        "-vf", "blackdetect=d=0.5", "-f", "null", "-"], capture_output=True, text=True, errors="replace")
    black = re.findall(r"black_start:\S+ black_end:\S+ black_duration:\S+", r.stderr)
    print("black stretches:", *(black or ["none"]), sep="\n  ")


def main(argv):
    cmd, args = argv[0], argv[1:]
    if cmd == "cuts":
        c = cfg()
        subprocess.run([c["ffmpeg"], "-v", "error", "-hwaccel", "auto", "-i", c["source"], "-an", "-vf",
                        "scale=320:-2,select='gt(scene,0.12)',metadata=print:file=cuts.txt", "-f", "null", "-"], check=True)
        print(len(load_cuts()), "camera cuts")
    elif cmd == "sheet":
        a, b, step = map(float, args[:3])
        times = [a + i * step for i in range(int((b - a) / step + 1e-6) + 1)]
        grid(cfg()["source"], [(t, f"{t:.1f}s") for t in times], args[3], 6)
    elif cmd == "shots":
        a, b = map(float, args[:2])
        edges = [a] + [x for x in load_cuts() if a < x < b] + [b]
        cells = []
        for s, e in zip(edges, edges[1:]):
            n = max(1, round((e - s) / 3)) if e - s >= 0.6 else 0
            cells += [(s + (e - s) * (i + 0.5) / n, f"{s:.2f}-{e:.2f}") for i in range(n)]
        grid(cfg()["source"], cells, args[2], 5)
    elif cmd == "words":
        paras, _ = narration()
        ids = {p["id"] for p in wanted(paras, args)}
        for s in sentences(paras):
            if s["para"] in ids:
                print(s["id"], s["para"], " ".join(f"{w['w'].strip()}@{w['s']:.1f}" for w in s["words"]))
    elif cmd == "build":
        build(args)
    elif cmd == "check":
        return check()
    elif cmd == "qa":
        qa(args)
    else:
        sys.exit(__doc__)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:] or ["help"]))

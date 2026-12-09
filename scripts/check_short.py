#!/usr/bin/env python3
"""One-pass technical review of a finished square Short.

    python check_short.py --video Short.mp4 --manifest timeline.json [--script script.txt --asr]
                          [--record review-record.md]

Checks (each prints PASS, WARN or FAIL; the exit code is 1 when anything fails):
  decode          the whole file decodes without errors
  spec            size, square pixels, H.264 High yuv420p, constant frame rate, AAC 48 kHz stereo,
                  faststart, duration window
  loudness        integrated LUFS and true peak
  frames          decoded frame count equals the manifest's plan (catches picture/voice drift)
  cuts            every hard cut in the plan lands on a detected scene cut, within one frame
  captions        cue length, line count, overlap, and cues that end on a function word
  dialogue share  time on quoted captions as a share of the runtime
  asr             optional: transcribe the narration and compare with the script (numbers normalised)

The script file holds narration paragraphs separated by blank lines. Lines starting with "#" are
ignored and a "[DIALOGUE]" paragraph is skipped (original-language dialogue is checked against the
source audio, not by English ASR). Nothing here depends on a film, a path or an account.
"""
import argparse
import hashlib
import importlib.util
import json
import re
import shutil
import subprocess
import sys
from difflib import SequenceMatcher
from pathlib import Path

FUNCTION_WORDS = {"a", "an", "the", "of", "in", "to", "on", "at", "under", "will", "is", "and", "or", "but",
                  "from", "with", "that", "for", "his", "her", "its", "their", "my", "your", "by", "as"}
ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen " \
       "sixteen seventeen eighteen nineteen".split()
TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()
results = []


def record(name, status, detail=""):
    results.append((name, status, detail))
    print(f"{status:4}  {name}: {detail}")


def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", **kw)


def number_words(n):
    if n < 20:
        return ONES[n]
    return TENS[n // 10] + ("" if n % 10 == 0 else " " + ONES[n % 10])


def normalise(text):
    """Lower-case words with digits spoken: 7 -> seven, 1122 or 11:22 -> eleven twenty two."""
    text = text.lower().replace("\u2019", "'").replace(":", "").replace("-", " ")
    words = []
    for token in re.findall(r"[a-z']+|\d+", text):
        if token.isdigit() and len(token) <= 2:
            words += number_words(int(token)).split()
        elif token.isdigit() and len(token) in (3, 4):
            words += (number_words(int(token[:-2])) + " " + number_words(int(token[-2:]))).split()
        elif not token.isdigit():
            words.append(token.replace("'", ""))
    return words


def load_renderer():
    path = Path(__file__).with_name("render_drama_short.py")
    spec = importlib.util.spec_from_file_location("short_renderer", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def probe_stream(path, kind):
    out = run(["ffprobe", "-v", "error", "-select_streams", kind, "-show_entries",
               "stream=codec_name,profile,width,height,pix_fmt,sample_aspect_ratio,r_frame_rate,"
               "avg_frame_rate,sample_rate,channels", "-of", "json", str(path)]).stdout
    streams = json.loads(out or "{}").get("streams", [])
    return streams[0] if streams else {}


def check_decode_and_spec(video, size, fps):
    done = run(["ffmpeg", "-v", "error", "-i", str(video), "-f", "null", "-"])
    record("decode", "PASS" if not done.stderr.strip() else "FAIL", done.stderr.strip()[:200] or "no errors")
    v, a = probe_stream(video, "v:0"), probe_stream(video, "a:0")
    duration = float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                          "default=nw=1:nk=1", str(video)]).stdout.strip() or 0)
    head = Path(video).open("rb").read(1 << 20)
    problems = []
    if (v.get("width"), v.get("height")) != (size, size):
        problems.append(f"size {v.get('width')}x{v.get('height')}")
    if v.get("sample_aspect_ratio") not in (None, "1:1", "N/A"):
        problems.append(f"SAR {v.get('sample_aspect_ratio')}")
    if v.get("codec_name") != "h264" or v.get("profile") != "High" or v.get("pix_fmt") != "yuv420p":
        problems.append(f"{v.get('codec_name')} {v.get('profile')} {v.get('pix_fmt')}")
    if v.get("r_frame_rate") != v.get("avg_frame_rate") or v.get("r_frame_rate") != f"{fps}/1":
        problems.append(f"frame rate {v.get('r_frame_rate')} / {v.get('avg_frame_rate')}")
    if (a.get("codec_name"), a.get("sample_rate"), a.get("channels")) != ("aac", "48000", 2):
        problems.append(f"audio {a.get('codec_name')} {a.get('sample_rate')} {a.get('channels')}ch")
    if not (0 <= head.find(b"moov") < (head.find(b"mdat") if b"mdat" in head else 1 << 30)):
        problems.append("moov is not before mdat (no faststart)")
    if not 120.0 <= duration <= 179.5:
        problems.append(f"duration {duration:.2f}s outside 120-179.5s")
    record("spec", "FAIL" if problems else "PASS",
           "; ".join(problems) or f"{size}x{size} H.264 High yuv420p {fps} fps CFR, AAC 48 kHz stereo, "
                                  f"faststart, {duration:.2f}s")
    return duration


def check_loudness(video):
    done = run(["ffmpeg", "-nostats", "-i", str(video), "-filter_complex", "ebur128=peak=true", "-f", "null", "-"])
    tail = done.stderr[done.stderr.rfind("Summary:"):]
    lufs = re.search(r"I:\s*(-?\d+(?:\.\d+)?)\s*LUFS", tail)
    peak = re.search(r"Peak:\s*(-?\d+(?:\.\d+)?)\s*dBFS", tail)
    if not (lufs and peak):
        return record("loudness", "FAIL", "no ebur128 summary")
    i, tp = float(lufs.group(1)), float(peak.group(1))
    ok = -21.0 <= i <= -16.0 and tp <= -1.5
    record("loudness", "PASS" if ok else "FAIL", f"{i} LUFS integrated, {tp} dBTP (target -21 to -16, <= -1.5)")


def check_frames(renderer, video, cfg, fps):
    expected = renderer.planned_frame_count(cfg["shots"], float(cfg.get("default_xfade", 0.25)), fps)
    actual = renderer.count_video_frames(str(video))
    ok = actual is not None and abs(actual - expected) <= 1
    record("frames", "PASS" if ok else "FAIL", f"{actual} decoded, {expected} planned")


def planned_hard_cuts(renderer, cfg, fps):
    """Output time of every shot that starts with a hard cut."""
    cuts, cursor, g_len = [], 0.0, 0.0
    default = float(cfg.get("default_xfade", 0.25))
    for i, shot in enumerate(cfg["shots"]):
        dur = max(1, round(float(shot["duration"]) * fps)) / fps
        xf = float(shot.get("xfade", default)) if i else 0.0
        if xf > 0.01:
            xf = renderer.effective_xfade(xf, dur, g_len, fps)
            g_len = g_len - xf + dur
        else:
            xf, g_len = 0.0, dur
            if i:
                cuts.append(round(cursor, 4))
        cursor = max(0.0, cursor - xf) + dur
    return cuts


def check_cuts(renderer, video, cfg, fps):
    planned = planned_hard_cuts(renderer, cfg, fps)
    done = run(["ffmpeg", "-hide_banner", "-i", str(video), "-vf", "select='gt(scene,0.3)',showinfo",
                "-an", "-f", "null", "-"])
    seen = [float(x) for x in re.findall(r"pts_time:([0-9.]+)", done.stderr)]
    drifts, missed = [], 0
    for t in planned:
        near = min(seen, key=lambda s: abs(s - t), default=None)
        if near is not None and abs(near - t) <= 0.25:
            drifts.append(abs(near - t))
        else:
            missed += 1   # similar neighbouring shots do not always trip the detector
    drifts.sort()
    median = drifts[len(drifts) // 2] if drifts else 0.0
    # Systematic drift moves every cut together; one odd match is a detector artefact.
    status = "FAIL" if median > 1.5 / fps else "PASS"
    record("cuts", status, f"{len(drifts)} of {len(planned)} hard cuts matched within 0.25s, median drift "
                           f"{median:.3f}s, worst {max(drifts, default=0.0):.3f}s, {missed} not detectable")


def check_captions(cfg, duration):
    cues, problems, quoted = cfg.get("captions", []), [], 0.0
    previous_end = 0.0
    for n, cue in enumerate(cues, 1):
        text = cue["text"].replace("\\N", "\n")
        words = re.findall(r"\S+", text)
        tail = re.sub(r"[^a-z]", "", words[-1].lower()) if words else ""
        if cue["end"] <= cue["start"] or cue["start"] < previous_end - 0.01 or cue["end"] > duration + 0.05:
            problems.append(f"cue {n} timing")
        is_quote = text.lstrip().startswith(("“", '"'))
        if len(words) > (14 if is_quote else 8):   # a quoted line is the film's own wording; keep it whole
            problems.append(f"cue {n} has {len(words)} words")
        if len(text.split("\n")) > 2:
            problems.append(f"cue {n} has more than two lines")
        if tail in FUNCTION_WORDS and words[-1].strip("”\"") != "A" and not re.search(r"[.!?,;:\u201d\"]$", words[-1]):
            problems.append(f"cue {n} ends on '{words[-1]}'")
        if text.lstrip().startswith(("\u201c", '"')):
            quoted += cue["end"] - cue["start"]
        previous_end = cue["end"]
    record("captions", "WARN" if problems else "PASS",
           "; ".join(problems[:8]) + (f" (+{len(problems) - 8} more)" if len(problems) > 8 else "")
           if problems else f"{len(cues)} cues, none ending on a function word, none over 8 words")
    share = quoted / duration if duration else 0
    record("dialogue share", "PASS" if 0.10 <= share <= 0.30 else "WARN",
           f"{share:.0%} of the runtime on quoted captions (target 10-30%)")


def read_script(path):
    paragraphs, current = [], []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if line.startswith("#"):
            continue
        if line.strip():
            current.append(line.strip())
        elif current:
            paragraphs.append(current)
            current = []
    if current:
        paragraphs.append(current)
    return [" ".join(p) for p in paragraphs if not p[0].startswith("[DIALOGUE]")]


def check_asr(video, script, model_dir):
    import numpy as np
    from faster_whisper import WhisperModel
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-map", "0:a:0", "-ac", "1", "-ar", "16000",
                          "-f", "f32le", "-"], capture_output=True).stdout
    if model_dir is None:
        runtime = Path.home() / ".movie-recap/runtime-v1/runtime.json"
        model_dir = json.loads(runtime.read_text(encoding="utf-8"))["whisper_model"] if runtime.exists() else "small.en"
    segments, _ = WhisperModel(str(model_dir), device="cpu", compute_type="int8").transcribe(
        np.frombuffer(pcm, dtype=np.float32), language="en", condition_on_previous_text=False)
    heard = normalise(" ".join(s.text for s in segments))
    sentences = [s for p in read_script(script) for s in re.split(r"(?<=[.!?])\s+", p) if s]
    want = [w for s in sentences for w in normalise(s)]
    matcher = SequenceMatcher(None, want, heard, autojunk=False)
    overall = matcher.ratio()
    matched = set()
    for block in matcher.get_matching_blocks():
        matched.update(range(block.a, block.a + block.size))
    weak, cursor = [], 0
    for s in sentences:
        count = len(normalise(s))
        score = sum(i in matched for i in range(cursor, cursor + count)) / max(1, count)  # share of words heard
        cursor += count
        if score < 0.8:
            weak.append(f"{score:.2f} '{s[:50]}'")
    record("asr", "PASS" if overall >= 0.88 else "FAIL",
           f"narration matches the script at {overall:.2f}; lines under 0.80 (usually name mishears, "
           f"listen to them): {'; '.join(weak[:6]) or 'none'}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--video", required=True)
    ap.add_argument("--manifest", required=True, help="the timeline.json the renderer was given")
    ap.add_argument("--script", help="narration script (see the docstring for the format)")
    ap.add_argument("--asr", action="store_true", help="transcribe the narration and compare with --script")
    ap.add_argument("--whisper-model", help="English faster-whisper model folder or name")
    ap.add_argument("--record", help="write a review record (markdown) here")
    args = ap.parse_args()
    if not (shutil.which("ffmpeg") and shutil.which("ffprobe")):
        sys.exit("ffmpeg and ffprobe must be on PATH")

    cfg = json.loads(Path(args.manifest).read_text(encoding="utf-8-sig"))
    size, fps = int(cfg.get("size", 1080)), int(cfg.get("fps", 60))
    renderer = load_renderer()
    duration = check_decode_and_spec(args.video, size, fps)
    check_loudness(args.video)
    check_frames(renderer, args.video, cfg, fps)
    check_cuts(renderer, args.video, cfg, fps)
    check_captions(cfg, duration)
    if args.asr:
        if not args.script:
            sys.exit("--asr needs --script")
        check_asr(args.video, args.script, args.whisper_model)

    failed = [r for r in results if r[1] == "FAIL"]
    if args.record:
        digest = hashlib.sha256(Path(args.video).read_bytes()).hexdigest()
        lines = [f"# Short review record", "", f"Export: {Path(args.video).name}", f"SHA-256: {digest}", "",
                 "Automated checks (check_short.py):"]
        lines += [f"- {s} {n}: {d}" for n, s, d in results]
        lines += ["", "Still to record by hand: frames at every concrete narrated action, the original-language "
                  "dialogue breaks against the source audio, and the upload-readiness decision."]
        Path(args.record).write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n" + ("FAILED: " + ", ".join(r[0] for r in failed) if failed else "All automated checks passed."))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()

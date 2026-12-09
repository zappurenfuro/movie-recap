#!/usr/bin/env python3
"""
Render a 1080x1080 (1:1) drama recap YouTube Short from a locally supplied film and a timeline manifest.

Features:
- 1:1 square reframing per shot with custom horizontal crop offset (x_pos: 0.0=left, 0.5=center, 1.0=right)
  and optional smooth linear pan (x_pos_end) and zoom factor
- Optional whole-edit horizontal flip (hflip) applied BEFORE captions
- Per-shot circular/box Gaussian blur regions for cigarettes, gore, nudity, or foreign subtitles
- Smooth 0.20s-0.30s cross-dissolves (xfade) or hard cuts between shots
- Hybrid audio mix: English VO + original-audio dialogue breaks + diegetic SFX + continuous auto-ducked BGM
- Loudness normalization (default -18.0 LUFS, true peak <= -1.5 dBTP)
- Pixel-exact ASS caption generator anchored at bottom-center y=78.8% (MarginV=229 on 1080x1080)
- Media verification with ffprobe or PyAV and a loudness report from ebur128

Manifest JSON schema:
{
  "source_video": "path/to/episode.mkv",
  "vo_audio": "path/to/narration.wav",           # Aligned narration stem, silent during dialogue breaks
  "bgm_audio": "path/to/music.mp3",              # Optional continuous music bed
  "size": 1080,                                  # 1080 (default) or 720 for SD sources
  "fps": 60,                                     # 60 (default) or 30
  "hflip": false,                                # Optional global horizontal flip before captions
  "target_lufs": -18.0,                          # Target integrated loudness (-16 to -21)
  "bgm_db": -19.0,                               # BGM level relative to VO/dialogue
  "default_xfade": 0.25,                         # Cross-dissolve duration in seconds (0 for hard cut)
  "font_name": "Arial Rounded MT Bold",          # Fallback: Arial Bold
  "font_size": 48,
  "shots": [
    {
      "src_in": 120.5,
      "duration": 3.2,
      "x_pos": 0.5,                              # 0.0 (left) .. 1.0 (right)
      "x_pos_end": 0.5,                          # Optional smooth pan target
      "zoom": 1.0,                               # >= 1.0 extra zoom
      "xfade": 0.25,                             # Transition FROM previous shot (0 for hard cut)
      "keep_orig_audio": false,                  # true for original-language dialogue breaks or SFX
      "orig_audio_db": 0.0,                      # Gain adjustment for kept original audio
      "blurs": [                                 # Optional safety blur boxes (normalized 0..1 coords in 1:1 output)
        {"x": 0.4, "y": 0.6, "w": 0.15, "h": 0.15, "sigma": 22}
      ]
    }
  ],
  "captions": [
    {"start": 0.0, "end": 2.3, "text": "The witness takes a seat."},
    {"start": 21.0, "end": 23.5, "text": "\"I saw the door close.\""}
  ]
}
"""

import argparse
from functools import lru_cache
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile


@lru_cache(maxsize=1)
def ffmpeg_executable():
    """Find a system or runtime FFmpeg build that can caption and mix this edit."""
    required = {"ass", "xfade", "ebur128", "loudnorm", "sidechaincompress"}

    def candidates():
        if binary := shutil.which("ffmpeg"):
            yield binary
        try:
            import imageio_ffmpeg
            yield imageio_ffmpeg.get_ffmpeg_exe()
        except (ImportError, RuntimeError):
            return

    failures = []
    for binary in candidates():
        try:
            result = subprocess.run([binary, "-hide_banner", "-filters"], capture_output=True,
                                    text=True, encoding="utf-8", errors="replace")
        except OSError as error:
            failures.append(str(error))
            continue
        available = {parts[1] for line in result.stdout.splitlines()
                     if len(parts := line.split()) > 1}
        missing = required - available
        if result.returncode == 0 and not missing:
            return os.path.abspath(binary)
        failures.append(f"{binary}: missing {', '.join(sorted(missing))}")
    raise RuntimeError("A working FFmpeg build with libass and audio filters is required. "
                       + " / ".join(failures))


def run(cmd, check=True):
    if cmd[0] == "ffmpeg":
        cmd = [ffmpeg_executable(), *cmd[1:]]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if check and r.returncode != 0:
        print("COMMAND FAILED:", " ".join(cmd), file=sys.stderr)
        print(r.stderr[-2500:], file=sys.stderr)
        sys.exit(r.returncode)
    return r


def media_info(path):
    """Use ffprobe when supplied by the system, otherwise the installed PyAV."""
    if ffprobe := shutil.which("ffprobe"):
        probe = run([ffprobe, "-v", "error", "-print_format", "json",
                     "-show_format", "-show_streams", path])
        return json.loads(probe.stdout)
    import av
    with av.open(str(path)) as container:
        streams = []
        for stream in container.streams:
            codec = stream.codec_context
            if stream.type == "video":
                streams.append({"codec_type": "video", "codec_name": codec.name,
                                "width": codec.width, "height": codec.height,
                                "pix_fmt": codec.format.name, "avg_frame_rate": str(stream.average_rate),
                                "tags": dict(stream.metadata)})
            elif stream.type == "audio":
                streams.append({"codec_type": "audio", "codec_name": codec.name,
                                "sample_rate": codec.sample_rate, "channels": codec.channels})
        return {"format": {"duration": container.duration / av.time_base}, "streams": streams}


class HardwareEncodeError(RuntimeError):
    """The selected NVIDIA encoder failed during picture encoding."""


def video_options(encoder, final=False):
    quality = "18" if final else "16"
    if encoder == "h264_nvenc":
        return ["-c:v", encoder, "-preset", "p5", "-rc", "vbr",
                "-cq", quality, "-b:v", "0", "-profile:v", "high"]
    preset = "medium" if final else "veryfast"
    return ["-c:v", "libx264", "-profile:v", "high", "-preset", preset, "-crf", quality]


def select_encoder(size, fps):
    with tempfile.TemporaryDirectory(prefix="drama_encoder_probe_") as folder:
        probe = os.path.join(folder, "probe.mp4")
        result = run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
                      f"testsrc2=size={size}x{size}:rate={fps}", "-frames:v", "8",
                      *video_options("h264_nvenc"), "-pix_fmt", "yuv420p", probe], check=False)
        if not result.returncode:
            result = run(["ffmpeg", "-v", "error", "-xerror", "-i", probe,
                          "-map", "0:v:0", "-f", "null", "-"], check=False)
        if result.returncode:
            print(f"NVENC probe failed; using libx264. {result.stderr.strip()}", file=sys.stderr)
            return "libx264"
    return "h264_nvenc"


def run_picture_encode(cmd, encoder):
    result = run(cmd, check=False)
    if result.returncode:
        if encoder == "h264_nvenc" and "nvenc" in result.stderr.lower():
            raise HardwareEncodeError(result.stderr[-2500:])
        raise RuntimeError(f"Picture encode failed: {result.stderr[-2500:]}")


def fmt_ass_time(sec: float) -> str:
    sec = max(0.0, sec)
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = sec % 60
    cs = int(round((s - int(s)) * 100))
    si = int(s)
    if cs >= 100:
        cs -= 100
        si += 1
    return f"{h}:{m:02d}:{si:02d}.{cs:02d}"


def build_ass(captions, out_path, size=1080, font_name="Arial Rounded MT Bold", font_size=48):
    """
    Generate pixel-accurate ASS subtitles for the square recap layout:
    - Bottom-center (Alignment=2)
    - Bottom baseline at 78.8% height -> MarginV = round(size * 0.212) = 229 on 1080x1080
    - Bold white text, heavy solid black outline (~4.5px at 1080p), subtle shadow & smooth fade
    """
    margin_v = int(round(size * 0.212))
    margin_h = int(round(size * 0.09))
    outline = round(size * 0.0042, 2)
    shadow = round(size * 0.0014, 2)
    scaled_font = int(round(font_size * (size / 1080.0)))

    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {size}
PlayResY: {size}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,{font_name},{scaled_font},&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,{outline},{shadow},2,{margin_h},{margin_h},{margin_v},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = [header]
    for cap in captions:
        st = fmt_ass_time(float(cap["start"]))
        en = fmt_ass_time(float(cap["end"]))
        txt = cap["text"].replace("\n", "\\N")
        lines.append(f"Dialogue: 0,{st},{en},Default,,0,0,0,,{{\\fad(60,40)}}{txt}\n")

    with open(out_path, "w", encoding="utf-8") as f:
        f.writelines(lines)


def render_shot(source, shot, out_mp4, size, fps, hflip, idx, encoder):
    src_in = float(shot["src_in"])
    dur = float(shot["duration"])
    x_pos = max(0.0, min(1.0, float(shot.get("x_pos", 0.5))))
    x_end = max(0.0, min(1.0, float(shot.get("x_pos_end", x_pos))))
    zoom = max(1.0, float(shot.get("zoom", 1.0)))
    blurs = shot.get("blurs", [])

    # Crop to 1:1 square from source (handles both landscape 16:9 and portrait/square sources)
    # Using expression with smooth linear pan from x_pos -> x_end across duration
    crop_side = f"min(iw,ih)/{zoom:.4f}"
    if abs(x_end - x_pos) > 1e-4 and dur > 0:
        x_expr = f"(iw-{crop_side})*({x_pos:.4f}+({x_end - x_pos:.4f})*min(t/{dur:.4f},1))"
    else:
        x_expr = f"(iw-{crop_side})*{x_pos:.4f}"
    y_expr = f"(ih-{crop_side})*0.5"

    vfilters = [
        f"crop=w='{crop_side}':h='{crop_side}':x='{x_expr}':y='{y_expr}'",
        f"scale={size}:{size}:flags=lanczos",
        f"fps={fps}",
        "setsar=1",
    ]
    if hflip:
        vfilters.append("hflip")

    # Build filter_complex if blurs are requested, else simple -vf
    # Read slightly past the planned end: a 24 fps source otherwise yields one frame short after
    # the fps filter, and the loss accumulates into audible drift. -frames:v below is the exact limit.
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-ss", f"{src_in:.4f}",
        "-t", f"{dur + 0.15:.4f}",
        "-i", source,
    ]

    if blurs:
        fc_parts = [f"[0:v]{','.join(vfilters)}[base]"]
        cur = "base"
        for bi, b in enumerate(blurs):
            bx = int(round(float(b["x"]) * size))
            by = int(round(float(b["y"]) * size))
            bw = max(8, int(round(float(b["w"]) * size)))
            bh = max(8, int(round(float(b["h"]) * size)))
            sigma = float(b.get("sigma", 22))
            bx = max(0, min(size - bw, bx))
            by = max(0, min(size - bh, by))
            nxt = f"b{bi}"
            fc_parts.append(
                f"[{cur}]split=2[bg{bi}][fg{bi}];"
                f"[fg{bi}]crop={bw}:{bh}:{bx}:{by},gblur=sigma={sigma}[bl{bi}];"
                f"[bg{bi}][bl{bi}]overlay={bx}:{by}[{nxt}]"
            )
            cur = nxt
        cmd += ["-filter_complex", ";".join(fc_parts), "-map", f"[{cur}]"]
    else:
        cmd += ["-vf", ",".join(vfilters), "-map", "0:v:0"]

    keep_orig = bool(shot.get("keep_orig_audio", False))
    if keep_orig:
        gain_db = float(shot.get("orig_audio_db", 0.0))
        cmd += [
            "-map", "0:a:0?",
            "-af", f"aresample=48000,atrim=end={dur:.6f},volume={gain_db}dB,afade=t=in:d=0.04,afade=t=out:st={max(0, dur-0.05):.4f}:d=0.05",
            "-c:a", "aac", "-ar", "48000", "-ac", "2", "-b:a", "192k",
        ]
    else:
        cmd += ["-an"]

    exact_frames = max(1, int(round(dur * fps)))
    cmd += [
        *video_options(encoder),
        "-pix_fmt", "yuv420p",
        "-frames:v", str(exact_frames),  # no output -t: it would cut video by timestamp and lose a frame
        out_mp4,
    ]
    run_picture_encode(cmd, encoder)


def effective_xfade(xf, dur_k, g_len, fps):
    """Dissolve length actually used: clamped as before, then snapped to whole frames."""
    xf = max(1.0 / fps, min(xf, dur_k * 0.4, g_len * 0.4))
    return max(1, round(xf * fps)) / fps


def planned_frame_count(shots, default_xfade, fps):
    """Frames the manifest asks for, with every shot and dissolve on whole frames."""
    durs = [max(1, round(float(s["duration"]) * fps)) / fps for s in shots]
    total, g_len = 0.0, durs[0]
    for i in range(1, len(shots)):
        xf = float(shots[i].get("xfade", default_xfade))
        if xf <= 0.01:
            total += g_len
            g_len = durs[i]
        else:
            g_len = g_len - effective_xfade(xf, durs[i], g_len, fps) + durs[i]
    return round((total + g_len) * fps)


def assemble_video(shot_files, shots, default_xfade, out_video, encoder, fps):
    if len(shot_files) == 1:
        shutil.copy2(shot_files[0], out_video)
        return float(shots[0]["duration"])

    # Probe each rendered shot and snap to whole frames (ffprobe reports millisecond-truncated
    # durations) so xfade offsets never drift.
    actual_durs = [round(float(media_info(path)["format"]["duration"]) * fps) / fps for path in shot_files]

    # Partition into contiguous xfade groups separated by hard cuts (xfade <= 0.01)
    groups = []
    cur_group = [0]
    for i in range(1, len(shot_files)):
        xf = float(shots[i].get("xfade", default_xfade))
        if xf <= 0.01:
            groups.append(cur_group)
            cur_group = [i]
        else:
            cur_group.append(i)
    groups.append(cur_group)

    work_dir = os.path.dirname(out_video)
    group_files = []
    total_len = 0.0

    for gi, idxs in enumerate(groups):
        if len(idxs) == 1:
            idx0 = idxs[0]
            group_files.append(shot_files[idx0])
            total_len += actual_durs[idx0]
            continue

        g_out = os.path.join(work_dir, f"group_{gi:03d}.mp4")
        cmd = ["ffmpeg", "-y", "-v", "error"]
        for idx in idxs:
            cmd += ["-i", shot_files[idx]]

        fc = []
        for k in range(len(idxs)):
            fc.append(f"[{k}:v]settb=AVTB,setpts=PTS-STARTPTS[s{k}]")

        cur_v = "s0"
        g_len = actual_durs[idxs[0]]
        for k in range(1, len(idxs)):
            shot_idx = idxs[k]
            xf = float(shots[shot_idx].get("xfade", default_xfade))
            dur_k = actual_durs[shot_idx]
            xf = effective_xfade(xf, dur_k, g_len, fps)
            offset = max(0.0, g_len - xf)
            out_lbl = f"v{k}"
            fc.append(f"[{cur_v}][s{k}]xfade=transition=fade:duration={xf:.6f}:offset={offset:.6f}[{out_lbl}]")
            g_len = offset + dur_k
            cur_v = out_lbl

        cmd += [
            "-filter_complex", ";".join(fc),
            "-map", f"[{cur_v}]",
            *video_options(encoder),
            "-pix_fmt", "yuv420p",
            g_out,
        ]
        run_picture_encode(cmd, encoder)
        group_files.append(g_out)
        total_len += g_len

    if len(group_files) == 1:
        shutil.copy2(group_files[0], out_video)
        return total_len

    # Re-encode join via concat filter or fast concat demuxer (all groups share exact size/fps/codec/pix_fmt)
    list_txt = os.path.join(work_dir, "groups_concat.txt")
    with open(list_txt, "w", encoding="utf-8") as f:
        for gf in group_files:
            esc = gf.replace("\\", "/").replace("'", "'\\''")
            f.write(f"file '{esc}'\n")

    run([
        "ffmpeg", "-y", "-v", "error",
        "-f", "concat", "-safe", "0", "-i", list_txt,
        "-an", "-c:v", "copy",
        out_video,
    ])
    return total_len


def build_orig_audio_track(shot_files, shots, default_xfade, total_dur, out_wav, fps):
    """Align any kept original-audio dialogue/SFX clips onto the assembled video timeline."""
    active = []
    cursor = g_len = 0.0
    for i, s in enumerate(shots):
        dur = max(1, round(float(s["duration"]) * fps)) / fps
        xf = float(s.get("xfade", default_xfade)) if i > 0 else 0.0
        if xf > 0.01:
            xf = effective_xfade(xf, dur, g_len, fps)
            g_len = g_len - xf + dur
        else:
            xf, g_len = 0.0, dur
        start = max(0.0, cursor - xf)
        if s.get("keep_orig_audio", False):
            active.append((shot_files[i], start, dur))
        cursor = start + dur

    if not active:
        return False

    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-t", f"{total_dur:.4f}", "-i", "anullsrc=r=48000:cl=stereo"]
    fc = []
    mix_inputs = ["[0:a]"]
    for idx, (sf, start, _dur) in enumerate(active, 1):
        cmd += ["-i", sf]
        ms = int(round(start * 1000))
        fc.append(f"[{idx}:a]adelay={ms}|{ms},apad=whole_dur={total_dur:.4f}[oa{idx}]")
        mix_inputs.append(f"[oa{idx}]")

    fc.append(f"{''.join(mix_inputs)}amix=inputs={len(mix_inputs)}:normalize=0:duration=first[aout]")
    cmd += ["-filter_complex", ";".join(fc), "-map", "[aout]", "-ar", "48000", "-ac", "2", out_wav]
    run(cmd)
    return True


def count_video_frames(path):
    out = run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames",
               "-show_entries", "stream=nb_read_frames", "-of", "default=nw=1:nk=1", path],
              check=False).stdout.strip()
    return int(out) if out.isdigit() else None


def validate_output(path, planned_frames=None, assembled_frames=None):
    info = media_info(path)
    vs = next(s for s in info["streams"] if s["codec_type"] == "video")
    aus = next(s for s in info["streams"] if s["codec_type"] == "audio")
    dur = float(info["format"]["duration"])

    l = run(["ffmpeg", "-nostats", "-i", path, "-filter_complex", "ebur128=peak=true", "-f", "null", "-"], check=False)
    sub = l.stderr[l.stderr.rfind("Summary:"):]
    def grab(pat):
        m = re.search(pat, sub)
        return float(m.group(1)) if m else None

    report = {
        "path": os.path.abspath(path),
        "width": vs["width"],
        "height": vs["height"],
        "video_encoder": vs.get("tags", {}).get("encoder"),
        "pix_fmt": vs["pix_fmt"],
        "fps": vs["avg_frame_rate"],
        "duration_s": round(dur, 3),
        "shorts_3min_ok": 120.0 <= dur <= 179.5,
        "integrated_lufs": grab(r"I:\s*(-?\d+(?:\.\d+)?)\s*LUFS"),
        "lra_lu": grab(r"LRA:\s*(-?\d+(?:\.\d+)?)\s*LU"),
        "true_peak_dbtp": grab(r"Peak:\s*(-?\d+(?:\.\d+)?)\s*dBFS"),
        "audio": f"{aus['codec_name']} {aus['sample_rate']}Hz {aus['channels']}ch",
    }
    if planned_frames is not None:
        actual = count_video_frames(path)
        report["frames_expected"] = planned_frames
        report["frames_actual"] = actual
        report["timeline_ok"] = actual is not None and abs(actual - planned_frames) <= 1
    print("\n=== VALIDATION REPORT ===")
    print(json.dumps(report, indent=2))
    if not report["shorts_3min_ok"]:
        print("Outside the skill's 120.0–179.5 second production window.", file=sys.stderr)
    if report.get("timeline_ok") is False:
        print(f"TIMELINE MISMATCH: the manifest plans {planned_frames} frames but the export has "
              f"{report['frames_actual']}. Picture and the narration/caption timeline have drifted "
              "apart; do not publish until this is resolved.", file=sys.stderr)
    return report


def main():
    ap = argparse.ArgumentParser(description="Render a narrated 1:1 drama recap Short")
    ap.add_argument("--manifest", required=True, help="Path to timeline.json")
    ap.add_argument("--output", required=True, help="Output MP4 path")
    ap.add_argument("--ass-out", default=None, help="Optional path to save generated .ass subtitles")
    ap.add_argument("--cpu", action="store_true", help="Use the software H.264 encoder explicitly")
    args = ap.parse_args()

    with open(args.manifest, encoding="utf-8-sig") as manifest:
        cfg = json.load(manifest)
    size = int(cfg.get("size", 1080))
    fps = int(cfg.get("fps", 60))
    encoder = "libx264" if args.cpu else select_encoder(size, fps)
    try:
        render_project(cfg, args, size, fps, encoder)
    except HardwareEncodeError as error:
        print(f"NVENC failed during rendering; retrying the full edit with libx264. {error}", file=sys.stderr)
        render_project(cfg, args, size, fps, "libx264")


def render_project(cfg, args, size, fps, encoder):
    print(f"Picture encoder: {encoder}", flush=True)
    hflip = bool(cfg.get("hflip", False))
    default_xfade = float(cfg.get("default_xfade", 0.25))
    target_lufs = float(cfg.get("target_lufs", -18.0))
    bgm_db = float(cfg.get("bgm_db", -19.0))
    shots = cfg["shots"]

    work = tempfile.mkdtemp(prefix="drama_short_")
    try:
        # 1. Render individual 1:1 reframed shots
        shot_files = []
        for idx, s in enumerate(shots):
            sf = os.path.join(work, f"shot_{idx:03d}.mp4")
            src = s.get("source_video", cfg["source_video"])
            render_shot(src, s, sf, size, fps, hflip, idx, encoder)
            shot_files.append(sf)

        # 2. Assemble video track with cross-dissolves
        raw_vid = os.path.join(work, "assembled.mp4")
        total_dur = assemble_video(shot_files, shots, default_xfade, raw_vid, encoder, fps)

        # 3. Assemble audio stems (VO + kept original dialogue/SFX + auto-ducked BGM)
        orig_wav = os.path.join(work, "orig_audio.wav")
        has_orig = build_orig_audio_track(shot_files, shots, default_xfade, total_dur, orig_wav, fps)
        vo_path = cfg.get("vo_audio")
        bgm_path = cfg.get("bgm_audio")

        final_mix = os.path.join(work, "mix.wav")
        cmd = ["ffmpeg", "-y", "-v", "error"]
        idx_map = {}
        next_i = 0
        if vo_path and os.path.exists(vo_path):
            cmd += ["-i", vo_path]; idx_map["vo"] = next_i; next_i += 1
        if has_orig:
            cmd += ["-i", orig_wav]; idx_map["orig"] = next_i; next_i += 1
        if bgm_path and os.path.exists(bgm_path):
            cmd += ["-stream_loop", "-1", "-i", bgm_path]; idx_map["bgm"] = next_i; next_i += 1

        if next_i == 0:
            raise RuntimeError("No audio streams found (provide vo_audio, bgm_audio, or keep_orig_audio shots).")

        fc = []
        fg_streams = []
        if "vo" in idx_map:
            fc.append(f"[{idx_map['vo']}:a]aresample=48000,aformat=channel_layouts=stereo,apad=whole_dur={total_dur:.4f},atrim=0:{total_dur:.4f}[vo]")
            fg_streams.append("[vo]")
        if "orig" in idx_map:
            fc.append(f"[{idx_map['orig']}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{total_dur:.4f}[orig]")
            fg_streams.append("[orig]")

        if fg_streams:
            if len(fg_streams) == 2:
                fc.append("[vo][orig]amix=inputs=2:normalize=0:duration=first[fg]")
            else:
                fc.append(f"{fg_streams[0]}anull[fg]")

        if "bgm" in idx_map and fg_streams:
            fc.append(
                f"[{idx_map['bgm']}:a]aresample=48000,aformat=channel_layouts=stereo,"
                f"atrim=0:{total_dur:.4f},volume={bgm_db}dB,afade=t=out:st={max(0, total_dur-1.0):.4f}:d=1.0[bgm]"
            )
            fc.append("[fg]asplit=2[fg_main][fg_sc]")
            fc.append("[bgm][fg_sc]sidechaincompress=threshold=0.03:ratio=4:attack=30:release=300[bgm_duck]")
            fc.append("[fg_main][bgm_duck]amix=inputs=2:normalize=0:duration=first[pre_norm]")
        elif "bgm" in idx_map:
            fc.append(f"[{idx_map['bgm']}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{total_dur:.4f}[pre_norm]")
        else:
            fc.append("[fg]anull[pre_norm]")

        fc.append(f"[pre_norm]loudnorm=I={target_lufs:.1f}:TP=-1.5:LRA=6[final_a]")
        cmd += ["-filter_complex", ";".join(fc), "-map", "[final_a]", "-ar", "48000", "-ac", "2", final_mix]
        run(cmd)

        # 4. Generate ASS captions (anchored at y=78.8%)
        # Filter expressions use a simple filename even if the output path has apostrophes.
        ass_path = os.path.join(work, "captions.ass")
        captions = cfg.get("captions", [])
        if captions:
            build_ass(
                captions,
                ass_path,
                size=size,
                font_name=cfg.get("font_name", "Arial Rounded MT Bold"),
                font_size=int(cfg.get("font_size", 48)),
            )
            if args.ass_out:
                shutil.copyfile(ass_path, args.ass_out)

        # 5. Burn captions and mux final MP4
        final_cmd = ["ffmpeg", "-y", "-v", "error", "-i", raw_vid, "-i", final_mix]
        if captions:
            # Escape Windows path for FFmpeg ass filter
            ass_esc = ass_path.replace("\\", "/").replace(":", "\\:")
            final_cmd += ["-vf", f"ass='{ass_esc}'"]
        final_cmd += [
            "-map", "0:v:0", "-map", "1:a:0",
            *video_options(encoder, final=True),
            "-pix_fmt", "yuv420p", "-r", str(fps),
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
            "-movflags", "+faststart",
            "-shortest",
            args.output,
        ]
        run_picture_encode(final_cmd, encoder)
        report = validate_output(args.output, planned_frame_count(shots, default_xfade, fps))
        if report.get("timeline_ok") is False:
            sys.exit(3)
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    main()

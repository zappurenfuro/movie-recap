"""Full-recap narration with a paid ElevenLabs voice. Spends credits only with --yes.

  python synth_elevenlabs.py SCRIPT.txt WORKDIR --whisper MODEL [--env-file .env] [--ffmpeg PATH] [--say STIC=S.T.I.C.] [--yes]

SCRIPT.txt holds paragraphs as "[id]" on one line followed by the text, separated by blank lines.
The key comes from ELEVENLABS_API_KEY or --env-file and is never printed.
Without --yes the character cost and remaining quota are shown and nothing is synthesized.
Unchanged paragraphs are reused, so a rerun only pays for edited ones. --offline never touches the network.
Writes WORKDIR/vo/, WORKDIR/vo_master.wav and WORKDIR/vo_aligned.json (the input of beat_sheet.py).
"""
import argparse, hashlib, json, os, re, shutil, subprocess, sys, urllib.request, wave
from pathlib import Path

VOICE = "cjVigY5qzO86Huf0OWal"  # Eric, smooth and trustworthy
MODEL = "eleven_multilingual_v2"
SETTINGS = {"stability": 0.55, "similarity_boost": 0.78, "style": 0.12, "use_speaker_boost": True}
API = "https://api.elevenlabs.io/v1/"
GAP, TAIL, RATE = 0.28, 1.5, 48000


def paragraphs(path):
    text = Path(path).read_text(encoding="utf-8").replace("\r\n", "\n")
    return [(i, t.strip()) for i, t in re.findall(r"^\[(\w+)\]\n(.*?)(?=\n\s*\n\[|\Z)", text, flags=re.S | re.M)]


def bodies(paras, say):
    spoken = []
    for _, text in paras:
        for pair in say:
            old, new = pair.split("=", 1)
            text = re.sub(rf"\b{re.escape(old)}\b", new, text)
        spoken.append(text)
    out = []
    for i, text in enumerate(spoken):
        body = {"text": text, "model_id": MODEL, "voice_settings": SETTINGS}
        if i:
            body["previous_text"] = spoken[i - 1][-220:]  # keeps the delivery continuous across paragraphs
        if i + 1 < len(spoken):
            body["next_text"] = spoken[i + 1][:220]
        out.append(json.dumps(body, sort_keys=True).encode())
    return out, spoken


def request(path, key, data=None):
    headers = {"xi-api-key": key, "Content-Type": "application/json"}
    with urllib.request.urlopen(urllib.request.Request(API + path, data=data, headers=headers), timeout=90) as r:
        return r.read()


def read_key(env_file):
    key = os.environ.get("ELEVENLABS_API_KEY")
    if not key and env_file:
        m = re.search(r"(?:ELEVENLABS_API_KEY|XI_API_KEY|ELEVEN_API_KEY)\s*=\s*['\"]?([^\s'\"#]+)",
                      Path(env_file).read_text(encoding="utf-8", errors="ignore"))
        key = m and m[1]
    if not key:
        sys.exit("No ElevenLabs key: set ELEVENLABS_API_KEY or pass --env-file.")
    return key


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("script")
    ap.add_argument("workdir", type=Path)
    ap.add_argument("--whisper", help="faster-whisper model path or name, for word timing")
    ap.add_argument("--env-file")
    ap.add_argument("--ffmpeg", default=shutil.which("ffmpeg"))
    ap.add_argument("--say", action="append", default=[], metavar="WORD=SPOKEN")
    ap.add_argument("--voice", default=VOICE)
    ap.add_argument("--yes", action="store_true", help="the user approved spending the shown credits")
    ap.add_argument("--offline", action="store_true", help="reuse cached audio only")
    a = ap.parse_args()

    paras = paragraphs(a.script)
    if not paras:
        sys.exit("No [id] paragraphs found in the script.")
    payloads, spoken = bodies(paras, a.say)
    vo = a.workdir / "vo"
    vo.mkdir(parents=True, exist_ok=True)
    stamps = [hashlib.sha256(a.voice.encode() + p).hexdigest() for p in payloads]
    todo = [i for i, (pid, _) in enumerate(paras)
            if not ((vo / f"{pid}.mp3").is_file() and (vo / f"{pid}.sha").is_file() and (vo / f"{pid}.sha").read_text() == stamps[i])]
    cost = sum(len(spoken[i]) for i in todo)
    print(f"{len(paras)} paragraphs, {len(todo)} to synthesize, {cost:,} characters")
    key = None
    if todo:
        if a.offline:
            sys.exit(f"--offline, but {len(todo)} paragraphs are not cached.")
        key = read_key(a.env_file)
        sub = json.loads(request("user/subscription", key))
        left = sub["character_limit"] - sub["character_count"]
        print(f"ElevenLabs quota remaining: {left:,}")
        if cost > left:
            sys.exit("Not enough quota. Use the local voice or shorten the script.")
        if not a.yes:
            print("Nothing synthesized. Get the user's approval for this cost, then add --yes.")
            return
    if not a.whisper or not a.ffmpeg:
        sys.exit("--whisper and ffmpeg are required to assemble the narration.")

    import numpy as np
    from faster_whisper import WhisperModel
    whisper = WhisperModel(a.whisper, device="cpu", compute_type="int8")
    out, clips, t = [], [], 0.0
    for i, (pid, text) in enumerate(paras):
        mp3, wav = vo / f"{pid}.mp3", vo / f"{pid}.wav"
        if i in todo:
            mp3.write_bytes(request(f"text-to-speech/{a.voice}?output_format=mp3_44100_128", key, payloads[i]))
            (vo / f"{pid}.sha").write_text(stamps[i])
        subprocess.run([a.ffmpeg, "-y", "-v", "error", "-i", str(mp3), "-af",
                        "atempo=1.10,silenceremove=start_periods=1:start_silence=0.02:start_threshold=-45dB,areverse,"
                        "silenceremove=start_periods=1:start_silence=0.04:start_threshold=-45dB,areverse",
                        "-ar", str(RATE), "-ac", "2", str(wav)], check=True)
        with wave.open(str(wav), "rb") as f:
            pcm = np.frombuffer(f.readframes(f.getnframes()), np.int16).reshape(-1, 2)
        mono = subprocess.run([a.ffmpeg, "-v", "error", "-i", str(wav), "-f", "s16le", "-ac", "1", "-ar", "16000", "-"],
                              capture_output=True, check=True).stdout
        segs, _ = whisper.transcribe(np.frombuffer(mono, np.int16).astype(np.float32) / 32768, word_timestamps=True)
        words = [{"w": w.word.strip(), "s": round(t + w.start, 3), "e": round(t + w.end, 3)} for s in segs for w in (s.words or [])]
        dur = len(pcm) / RATE
        out.append({"id": pid, "text": text, "start": round(t, 3), "end": round(t + dur, 3), "words": words})
        clips.append((round(t * RATE), pcm))
        t += dur + GAP

    total = t + TAIL
    master = np.zeros((round(total * RATE), 2), np.int16)
    for at, pcm in clips:
        master[at:at + len(pcm)] = pcm[:len(master) - at]
    with wave.open(str(a.workdir / "vo_master.wav"), "wb") as f:
        f.setnchannels(2)
        f.setsampwidth(2)
        f.setframerate(RATE)
        f.writeframes(master.tobytes())
    (a.workdir / "vo_aligned.json").write_text(json.dumps(
        {"voice_id": a.voice, "model_id": MODEL, "total_dur": round(total, 3), "paragraphs": out}, indent=1), encoding="utf-8")
    print(f"Narration {total / 60:.2f} min -> {a.workdir / 'vo_master.wav'}")


if __name__ == "__main__":
    main()

# Movie Recap

[Download the latest release](https://github.com/zappurenfuro/movie-recap/releases/latest)

A skill for Claude Code and Codex that makes a full narrated recap and a square YouTube Short or Instagram Reel from a local film or episode. You can request either format separately.

```text
Claude Code: /movie-recap Lucky
Codex:       $movie-recap Lucky
```

The agent reads the footage, writes the scripts, generates voiceovers, edits the videos, and checks the outputs. The installer sets up the skill, an isolated Python environment, FFmpeg, and local voice/recognition models automatically. This is an agent workflow, not a standalone rendering application; Claude Code or Codex must still perform the editing.

## Install

### Ask your agent to install it

Paste this into Claude Code or Codex:

```text
Install https://github.com/zappurenfuro/movie-recap for the app I am using.
Read AGENTS.md, README.md and references/setup.md first. Show me the
dependencies, models, download requirements and install locations, then ask
my permission before installing them. Separately ask whether I want automatic
YouTube uploads or local files only. If I choose YouTube, open Studio, let me
sign in myself, and confirm my channel and publishing visibility. Keep all
account information private and outside the repository. Verify the runtime
and tell me how to invoke the skill. Do not render or upload a movie yet.
```

The guided setup has two separate choices: permission to install, then optional
YouTube publishing. No author's channel, branding or account is bundled. See
[first-time setup](references/setup.md) and [publishing](references/publishing.md).

### Install from a terminal

Requires 64-bit Python **3.11, 3.12, or 3.13**, internet access for initial setup, and Claude Code or Codex. Git is only needed for the clone option. On systems where Python is named `python3`, substitute it for `python` below. Setup runs its local speech checks on CPU and requires no administrator access. Rendering uses a working hardware encoder when available.

Clone this repository and run the installer:

```sh
git clone https://github.com/zappurenfuro/movie-recap.git
cd movie-recap
python install.py --target both
```

Or download and extract the repository ZIP, open a terminal in the extracted folder, and run the last command. Choose one app if preferred:

```sh
python install.py --target claude
python install.py --target codex
```

The installer creates an isolated media runtime, downloads the full-recap narrator and Whisper models, and runs media and speech checks before installing the skill. Each installation gets a private `runtime.json` with the verified paths. The square Short uses the bundled drama workflow, a separate narrator, and the included picture renderer.

Before any installation writes or downloads, it prints the plan and asks for
permission. First setup also asks separately about automatic YouTube uploads.
Saying yes marks the connection pending; your agent must still open Studio,
let you sign in and confirm your destination. Passwords and tokens never
belong in chat or in this repository.

Allow roughly **3 GB of free space** for setup, plus separate space for movie editing. Models total approximately 650 MB; package downloads add more. Download size varies by platform. Completed downloads are reused. Interruptions may require restarting a partial file; rerun the same command to continue setup.

| App | Personal install destination | Invocation |
| --- | --- | --- |
| Claude Code | `~/.claude/skills/movie-recap/SKILL.md` | `/movie-recap Lucky` |
| Codex | `~/.agents/skills/movie-recap/SKILL.md` | `$movie-recap Lucky` |

These are the documented [Claude Code](https://code.claude.com/docs/en/skills) and [Codex](https://learn.chatgpt.com/docs/build-skills) skill locations. Reopen your session if the skill does not appear. Codex does not register a custom `/movie-recap` slash command merely from this filename; use `$movie-recap` or its skill picker. Local installation does not automatically install the skill into cloud/Cowork sessions.

For installation in one project only:

```sh
python install.py --target both --project "/path/to/movie-project"
```

To preview destinations without downloads or writes, add `--dry-run`. The installer leaves identical skills unchanged and refuses to overwrite a different skill unless you pass `--update`; updates keep a timestamped backup. Normal runs reuse the runtime, verify model hashes and rerun the smoke checks.

Optional flags:

```sh
# Choose another disk for the shared runtime.
python install.py --target both --runtime-dir "/path/to/movie-recap-runtime"

# Advanced: install only instructions and supply your own tools/models.
python install.py --target both --skill-only
```

`--skill-only` does not verify or remove an existing runtime pointer. A default installation runs the checks again and refreshes it.

### Install through your coding agent

You can also give Claude Code or Codex this installation prompt:

```text
Install https://github.com/zappurenfuro/movie-recap for both Claude Code and
Codex. Follow references/setup.md: show the dependency plan, wait for my
installation permission, and separately ask about automatic YouTube uploads.
If I opt in, follow references/publishing.md and let me sign in myself.
Verify the runtime. Keep account settings private. Do not render a movie yet.
```

For only one app, replace `--target both` with `--target claude` or `--target codex`.

For noninteractive execution, the agent must first obtain both answers in chat,
then use `--yes --publishing local` or `--yes --publishing youtube`. `--yes`
approves installation only; it never enables uploads by itself. On updates,
omitting `--publishing` preserves existing private preferences. An explicit
`--publishing local` turns automatic publishing off. Settings live in
`~/.movie-recap/` (or `<project>/.movie-recap/` for project installs), never in
the repository. Actual publishing requires browser access in the agent host.

The agent still needs permission to access the repository and write to the relevant skill directory. A GitHub upload alone does not install the skill for other users.

## What setup installs

- An isolated Python virtual environment, separate from global/user packages.
- FFmpeg for rendering, with ffprobe when available and PyAV for probing. The isolated runtime can use the platform binary shipped by `imageio-ffmpeg`.
- NumPy, Pillow, edge-tts, PyAV, ONNX Runtime, kokoro-onnx, faster-whisper and Hugging Face download support. Primary versions are in `requirements-runtime.txt`; resolved versions are recorded in `runtime.json`.
- The Kokoro v1.0 ONNX model and voice data, with `am_michael` selected by the skill. Both downloads have pinned SHA-256 checksums.
- A pinned multilingual Whisper base model for source-film dialogue and an English base model for narration alignment. The default narration is English. Speech-recognition results still need checking against the actual footage and available subtitles.

The installer checks speech and media dependencies, full-recap narration, H.264/AAC encoding and decoding, and Whisper word alignment. The Short uses `edge-tts` to send its authored narration text to Microsoft during production. Network access to Microsoft is required for that voice. Setup records the local checks in `runtime.json`.

Use a local agent session with shell execution and access to the movie folder. Picture rendering tries hardware H.264 encoding first and falls back to software. The local speech runtime works on CPU. The skill must use the installed runtime paths rather than asking you to activate its environment manually. Paid services are not used by this installer.

### Platform notes and troubleshooting

End-to-end setup has been tested on Windows x64 with Python 3.13. The installer uses portable Python code and dependency wheels for other supported platforms, but macOS and Linux have not been end-to-end tested here. Unsupported architectures or missing dependency wheels produce an installation error instead of a false success.

- If Python is missing or outside 3.11–3.13, install a supported 64-bit Python first. The installer cannot install the interpreter that runs it.
- If Linux reports that `venv`/`ensurepip` is missing, install your distribution's Python venv package, then rerun. No privileged OS-package changes are attempted automatically.
- If GitHub, PyPI or Hugging Face downloads fail, check your connection/proxy and rerun the same command. A failed runtime check prevents this run from changing installed skills; completed files remain available for retry.
- If an existing skill differs, use `--update` to preserve a backup and install the new version.
- Keep the shared runtime folder in place after installation. Moving it makes its saved paths stale; rerun with the desired `--runtime-dir` to install and register that location.
- If you installed only a standalone `SKILL.md` through another tool, rerun this repository's installer for automatic dependency setup.

Models and binaries are downloaded from their upstream sources; they are not bundled into this repository. Their respective licenses apply. Source references: [kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx), [Kokoro model](https://huggingface.co/hexgrad/Kokoro-82M), [faster-whisper](https://github.com/SYSTRAN/faster-whisper), [Whisper base](https://huggingface.co/Systran/faster-whisper-base), and [imageio-ffmpeg](https://github.com/imageio/imageio-ffmpeg).

## Use

Open your movie project in the app, for example:

```text
movie-project/
  Lucky.mkv
  Lucky.en.srt   # optional source subtitles
```

Then enter `/movie-recap Lucky` in Claude Code or `$movie-recap Lucky` in Codex. You can also supply a quoted full video path. If several episodes match the title, the agent asks which episode rather than choosing arbitrarily.

Both formats are generated by default. To request only one:

```text
/movie-recap Lucky full only
/movie-recap Lucky reel only
```

Use `$movie-recap` for the equivalent Codex requests. The source stays unchanged, and another run uses new output folders rather than overwriting a previous edit.

## Fresh content and reusable production code

Each new recap uses fresh source analysis, newly written scripts and newly generated narration. The workflow reuses compatible production code, installed models and tools rather than rebuilding them for every movie. An explicitly requested revision may retain unaffected content.

Independent work can overlap: transcription with visual sampling, approved narration synthesis with shot inspection, and thumbnails or draft upload copy with rendering. Picture timing still follows measured speech. Same-run retries may reuse verified unchanged results; previous movie analyses, scripts and voices are not a shortcut for a fresh run.

The installer includes `scripts/run_jobs.py`, a dependency-aware command runner with bounded concurrency, exclusive resource labels, logs and timings. See [production guidance](references/production.md) for its manifest and limitations. It schedules media helpers supplied by the agent; it is not a complete automatic editor. Existing compatible media helpers should be reused before writing missing logic. Export settings, narration pacing and verification requirements are preserved; no fixed production time is promised.

## What you get

**Full recap:** at least ten minutes, complete story coverage and no original-film audio. The story is told through how things work and why people choose, and the picture follows it sentence by sentence: whoever or whatever the narrator names is on screen as it is said. Narration runs at 1.10x over separated source excerpts with a 2.5–3.5 second median, in native, unflipped 1920 x 1080 with brief character nameplates and the film title in the letterbox bar. Kokoro narrates by default; a paid ElevenLabs voice is optional and asks before spending. No logo or burned-in captions. For authorized uploads, retain the original edit when Studio reports a regional block affecting strictly less than 10% of the overall audience. Ask before proceeding when audience impact is unavailable. Larger or worldwide blocks can receive a separately reviewed fallback; no edit guarantees claim removal.

**Short and Reel.** One 2–3 minute square cut follows a complete story from the film. It uses natural Edge TTS narration, selected original-dialogue breaks, a quiet music bed and burned-in lower-third captions. By default, the same reviewed master serves both short-form destinations. The drama workflow and GPU-first renderer come in the package.

```text
Lucky-Full-Recap/
  Lucky-recap-with-narration.mp4
  Lucky-narration-TTS.srt
  Lucky-captions-display.srt
  youtube-upload.txt
  thumbnails/
    thumbnail-01.png
    thumbnail-02.png
    thumbnail-03.png through thumbnail-10.png

Lucky-Reel-Recap/
  Lucky-drama-short.mp4
  Lucky-script.txt
  Lucky-captions.ass
  upload-copy.txt
```

The full recap comes with separate natural-phrase and display subtitles. Its YouTube upload sheet includes three original headline options informed by high-performing recaps of the same movie. The agent selects the strongest fit for the actual opening and thumbnail, and saves the other two for a later request. Ten source stills are delivered. For an authorized long-form upload, three distinct thumbnails are tested against that one fixed headline. The Short comes with editable ASS captions and separate YouTube and Instagram copy.

Quiet separate music may be included. The optional Undertow credit block is supplied for users who manually add that song; the song itself is not bundled or automatically inserted.

## Updating and customization

After reviewing a newer revision:

```sh
git pull --ff-only
python install.py --target both --update
```

Edit `SKILL.md` to change the workflow and rerun the installer with `--update` to synchronize installed copies. Edit the full and Reel sections separately so settings do not leak between formats. Keep your media and generated exports outside this repository.

The agent owns review and corrections before any upload. It reviews the complete finished export at normal speed with sound when its tools support audiovisual perception. Otherwise it performs the documented alternative: complete decoding and technical checks, finished-narration ASR against the script, whole-story comprehension review and timed inspection of the rendered scenes. It fixes narration that gets ahead of the footage and rechecks corrected exports. It records the actual method and limitations privately and never presents sampled frames as a continuous watch-through. Routine review does not require the user to watch every video.

Local delivery is the default. If you explicitly enable automatic publishing and confirm your destination, the agent uploads reviewed full videos and narrated Shorts to your YouTube channel with relevant metadata. Long-form videos receive English subtitles and three-thumbnail A/B testing with one fixed title. It verifies the saved test status rather than assuming that uploaded images mean the test is running. After both uploads are published, it sets and verifies the Short's Related video to the matching full recap. Instagram requires separate opt-in. You can override standing authorization for any run. No automatic copyright disputes or appeals are included.

## Repository contents and testing

Publish `SKILL.md`, `README.md`, `AGENTS.md`, `install.py`, `runtime_setup.py`, `requirements-runtime.txt`, `.gitignore`, `scripts/`, `references/`, and `tests/`. The installer copies the skill and its scripts/references into each selected app. Release archives contain reviewed tracked files only. Never publish installed runtimes, runtime.json, models, media, account preferences, channel IDs, cookies, tokens, browser profiles, personal paths or Python caches.

Run the offline installer checks with:

```sh
python -m unittest discover -s tests -v
```

The normal installer performs the separate real model-download, narration, encoding, decoding and recognition checks. Tests that mock downloads are not a substitute for that end-to-end setup.

---
name: movie-recap
description: Create a full narrated movie recap and a square drama Short from a local film or episode. Use for either format or both, with captions, upload copy and full-recap thumbnails.
---

# Movie recap

## First writing priority

- Make the story interesting in words someone would actually say. Apply this to titles, the on-screen hook, narration, captions, descriptions, and upload copy.
- For each future full recap, research successful same-film titles and write three original options. Pick the one that best fits the footage, thumbnail and opening.
- Find the specific choice, desire, or contradiction in the film that would make you tell a friend about it. For The Housemaid, “She hired a maid hoping her husband would cheat” makes the wife's motive worth hearing. Find each film's own angle.
- Let the title and thumbnail raise a question. Give the opening narration a job of its own: either start with an immediate visual action and its stakes, or use a **delayed-reveal visual contradiction** (letting bizarre details build cleanly over the first 45–65 seconds before revealing the premise, or opening on an in-media-res framing scene like a loan interview before flashing back). Never rush into breathless trailer hype.
- Write **mechanism and deduction storytelling**, not a bullet-point plot summary. Explain *how* a scheme, rule, price, clue, or trick actually works and *why* a character draws their conclusion (concrete numbers, physical tests, visual props, ironic details). Connect beats with smooth logical prose (`however`, `meanwhile`, `by contrast`, `in reply`, `instead of`, `before he can carry out that plan`).
- **Present-tense voice, calm tone, and sentence rhythm:** Narrate the main story consistently in **present tense**, reserving **past tense** specifically for flashbacks and backstory (`"Back then..."`, `"When the experiment began..."`) so listeners always feel where they are in time. Target clean, punchy sentences (~14–19 words average, varying naturally between short 8–11 word turns and 18–24 word cause-and-effect sentences). Avoid exclamation-mark melodrama and rhetorical question spam—use a rare story question only when a real scene turn genuinely poses one (e.g., *"If he refused his father's money, how did he pay the fees?"*).
- **Mid-film retention architecture (90–120s micro-arcs):** Across a 16–22 minute script, prevent middle-act sag by structuring Act 2 as a chain of concrete mini-problems (`attempt -> specific setback -> deduction or discovery -> bigger stake`) every 90–120 seconds, anchoring stakes in specific numbers, deadlines, or physical proofs whenever the film provides them.
- **Nameplate + Role-Label naming discipline:** Display authentic character names visually via brief on-screen intro nameplates on first appearance, while keeping **spoken narration** capped to 1–2 core protagonist names and referring to supporting characters consistently by crystal-clear relational roles (`the father`, `the mother`, `the hired grandmother`, `the banker`, `his uncle`, `the buyer`, `his school friend`). Listeners should never have to juggle 5+ unfamiliar names by ear.
- Carry that interest through the script with cause and effect. For a complicated turn, name who made the choice, what they knew then, and what changed for someone else. Give a reveal room to land. When the film displays on-screen foreign text or epilogue cards, weave their exact facts smoothly into the narration while those cards are visible. Skip forced cliffhangers, stock suspense lines, and repeated summaries.
- Land the ending calmly on the final visual beat with an understated closing line (such as `"That's where the film ends."`)—no verbal subscribe pleas, no moralizing recap essay, no trailing summary.
- **Script only what the film shows.** Before synthesizing narration, find a source timestamp for every concrete action and object, and rewrite any line that has none. Picture and voice must tell the same story; follow [sentence-level sync](references/sync-editing.md).
- Before synthesizing, read the opening and the whole script aloud. Rewrite any line you stumble over or would never say in conversation. Check that a first-time viewer can follow each change of person, place, or motive. Keep captions faithful to the finished narration.

## Invocation and default scope

Claude Code: `/movie-recap Lucky`.
Codex: `$movie-recap Lucky` (or select this skill in the host's skill picker).
A quoted video path or folder also works. Read the title/path and optional scope from the invocation message. Claude Code arguments: $ARGUMENTS. If that token is not expanded by the host, use the user's actual message, not the literal token as a filename.

A movie or episode request produces both Part A (the full story) and Part B (one square Short) by default. “Full only” or `--full-only` runs Part A. “Short only”, “Reel only”, `--short-only` or `--reel-only` runs Part B. Resolve a single source and share this run’s fresh inspection between the two edits. Each format has its own script, voice and timeline. For a request to inspect, install or edit the skill, perform that task without starting production.

## First setup and private publishing preferences

For installation or onboarding, read [setup guidance](references/setup.md). Show dependencies, models, destinations and download requirements before requesting installation permission. Dependency approval never authorizes uploads. Ask separately whether to enable automatic YouTube publishing; default to local delivery until the user opts in and signs in. Follow [publishing guidance](references/publishing.md) for sign-in handoff, destination verification and private authorization. Read project-local `.movie-recap/setup.json` first, otherwise the home equivalent. An explicit `local` setting disables standing automatic uploads; `youtube_pending_signin` is not completed authorization. Existing explicit private preferences remain valid when no new setup setting overrides them.

## Resolve the input

Before a production run, resolve private setup and publishing preferences as described in references/publishing.md, including project overrides. Explicit standing authorization there satisfies this skill's upload permission requirement for the named accounts and outputs unless disabled by setup settings or the current request. After verification, publish each authorized cut using the platform settings below, without asking again. Verify the signed-in destination before posting. On retry, check for an existing post before creating another. Return verified public links and report blocked destinations separately. Skill edits and discussions do not trigger uploads. This authorization covers publishing only and does not extend to claim disputes.

1. Start in the user's selected project folder. Search for supplied local video files (`.mkv`, `.mp4`, `.mov`, `.m4v`, `.webm`, `.avi`) and sidecar subtitles. Prefer an explicit supplied path. For a title such as Lucky, match filenames and relevant subfolders, ignoring punctuation/case and common release suffixes.
2. Exclude previous recap exports, trailers, samples, thumbnails and temporary work from source selection. Probe candidate media before choosing; do not pick a file merely because it is longest. Verify identity from footage, credits and subtitles.
3. If there is exactly one plausible source for the requested title, proceed without asking. If Lucky matches multiple episodes, or two different films remain plausible, ask one concise question identifying the candidates. Do not silently combine episodes or select an arbitrary one. With no title, use the sole clear source; otherwise ask. If no source exists, report where you looked and request its path. Do not download a film automatically.
4. Create the requested `<Title>-Full-Recap` and/or `<Title>-Reel-Recap` folders beside the source. Use a consistent unused `-Edit-2`, `-Edit-3`, etc. suffix when needed to preserve an existing edit. Include the episode identifier when applicable.
5. Create a scoped task work folder outside the final folders. Read applicable project instructions, but keep the two mode contracts separate. Do not overwrite an unrelated existing AGENTS.md. If project instructions need persisting, keep them at the source root or within a separate task workspace, not among lean final outputs.

## Tools, voice and actual execution

### Automatically installed runtime

Open the installed `runtime.json` and follow `manifest_path` to the shared ready manifest. Use the verified Python and media tools. Part A uses the Kokoro model and voices, and both formats can use the multilingual and English Whisper models for source recognition and word alignment. For a Short-only run with user-supplied tools, check just the Short dependencies listed in its guide.

If the pointer is absent, also check `~/.movie-recap/runtime-v1/runtime.json`, then perform the portable discovery below. If the shared manifest is absent, stale, or not ready, explain the actual setup error and direct the user to run this repository's `python install.py --target claude` or `--target codex` (with `--update` when replacing a skill). If the user has asked you to set up dependencies and the repository is available, run the installer yourself. Do not report a successful setup merely because a manifest file exists; check the referenced executables/models. Never include runtime.json in a public repository because it contains machine-specific paths.

Use hardware H.264 picture encoding when a short local encode and decode pass with the intended settings. Prefer NVIDIA NVENC where available, or another quality-matched hardware H.264 encoder verified on the machine. Keep H.264 High, yuv420p, square pixels and the intended frame rate. Use software H.264 if hardware encoding fails and record the encoder actually used. Final audio muxes can stream-copy compatible picture. Picture encoding is separate from CPU/GPU model inference.

The full recap uses Kokoro `am_michael` at 1.00× synthesis with exactly one `atempo=1.10` adjustment. Optional paid voice: when the user has an ElevenLabs key and wants it, `scripts/synth_elevenlabs.py` narrates with a calm, clear voice (Eric). Run it without `--yes` first to show the character cost and remaining quota, spend only after approval, and never print or store the key. The square Short uses the voice, pauses and original-dialogue breaks in the [drama Short guide](references/drama-short-recap.md). Edge TTS sends the authored narration text to Microsoft over the network. Respect the user’s privacy and service preferences. Ask before using paid alternatives.

Portable dependency discovery:
- Locate Python and FFmpeg/ffprobe from the active environment or user-supplied paths. If installed, `imageio_ffmpeg.get_ffmpeg_exe()` can locate an FFmpeg binary.
- Locate the Kokoro ONNX model and voice data from the user's installed TTS environment. Do not assume a particular username, download folder or operating system. If the files are missing, report the required assets and ask for their paths or permission for setup as needed.
- Look for cached faster-whisper models in the current user's Hugging Face cache or a user-specified model directory. Probe CUDA support and fall back to CPU when needed.
- Discover equivalent local tools on each machine. Do not package model weights, API credentials, or film footage with this skill.

## Reuse, fresh content and overlapping work

- Reuse working general-purpose code, installed tools/models, schemas, render/filter builders, subtitle utilities, validation and packaging logic before writing replacements. Inspect compatibility first; adapt only missing behavior. Keep code separate from movie-specific data. Never carry old film paths, plots, scripts, source-time maps, narration, branding or credentials into a new job or public helper.
- Every new recap production requires fresh analysis of the supplied source, newly written full/Reel scripts and newly synthesized narration. Do not read or reuse earlier recap analyses, generated transcripts, scripts, shot selections or voices as a shortcut. Source-provided subtitles are valid input. Share the current run's fresh analysis between its full and Reel, keeping their scripts and editorial contracts separate. An explicit revision such as “same video, change the crop” may preserve unaffected content; do not unnecessarily regenerate it.
- Same-run retries may reuse validated unchanged results. Record source identity, script revision, voice/model/rate, transforms, encoder settings and helper version with intermediates. Invalidate affected work and dependent timing, subtitles, pictures and chapters when inputs change. File existence alone is not cache validation. A new fresh run must not inherit an old content cache.
- Overlap independent work: transcription with visual sampling; synthesis of approved natural paragraphs with shot inspection; thumbnails and draft upload copy with rendering. Full and Reel may advance independently after current-run analysis. Finalize picture durations and captions only after relevant voice is measured/aligned, and chapters after the timeline is locked. Do not synthesize unreviewed drafts just to keep workers busy.
- Use the reusable [job runner](scripts/run_jobs.py) for shell stages when helpful; read [its manifest and workflow guidance](references/production.md). It provides dependencies, bounded concurrency, exclusive resources and stage timings. It does not analyze films or build edits. Reuse compatible local production helpers rather than recreating them; write only missing logic. Keep editorial review with the agent. Use a long-lived TTS process to retain loaded models across paragraphs where supported.
- Start conservatively with two independent jobs and one heavy job per constrained resource. Benchmark GPU TTS or additional workers before adoption; preserve pronunciation, pauses, voice and encoding quality. Reduce concurrency if memory or CPU/GPU contention slows work. Overlapping processes does not authorize spawning agents or paid services.
- Measure elapsed time from source inspection through final verification, including setup, corrections and failures. Record stage timings separately; never sum overlapping durations or equate a cached rerender with fresh production. Do not shorten the story, exceed narration speed limits, lower export quality or skip checks for a speed target.

## Shared production workflow

1. Probe source streams, duration, active dimensions, frame rate and audio language. Follow [source dialogue subtitles](references/source-subtitles.md) for either format. Check embedded tracks and sidecars, download matching dialogue subtitles if needed, then verify and repair timing against the actual cut before relying on them. Use local ASR for uncovered material. Share the verified cues with the Short. Check visible events against the footage, including the ending for a full recap. Distinguish dreams, flashbacks, legends and uncertain outcomes from actual events. Web research may corroborate film identity and year.
2. Write plain, specific English narration with accurate cause and effect. Avoid AI slogans, stacked dramatic fragments, invented dialogue and repetitive filler. Build a source-time map with exact passages for each narrated event. Full covers the complete story. The Short tells one self-contained sequence with its own choice, turn and payoff.
3. Synthesize complete paragraphs or natural sentences, not short display-caption fragments. Join them into natural passages. Reserve the Short’s original-dialogue breaks as you lock its timeline. Measure the actual adjusted speech, then build the picture timeline. Preserve syllables and don't stretch audio to fit arbitrary shot durations.
4. Align words to the generated voice. Audit omissions, proper names and unexpected speech. With faster-whisper, avoid supplying the entire expected script as `initial_prompt`; it can hallucinate words or skip openings. If audio decoding fails because of a PyAV API mismatch, use FFmpeg to decode mono 16 kHz PCM and pass a NumPy array to Whisper. Inspect low-confidence results instead of accepting fabricated word timestamps.
5. Keep a temporary edit manifest containing source in/out, output start/end, narration phrase anchors, freeze points and transforms. Place named actions at their spoken phrase or slightly before. Inspect intermediate action frames and rendered shot boundaries. Never cover 'they kiss' with a frozen hug or 'searching CCTV' with an unrelated shot until several seconds later.
6. Render the full recap using Part A and the Reel using Part B; independent work may overlap within machine limits. Reuse only the current run's fresh source analysis, not the full recap's transformed picture. Keep timing frame-accurate with a consistent CFR, explicit frame counts and concat durations. Check same-run cached renders against current script, source selection and settings; invalidate changed clips instead of reusing stale files. Encode compatible picture batches once and stream-copy their assembly where possible. Rerender only affected batches when a correction permits, then recheck the final assembled export.
7. Mix clear narration with a quiet separate appropriate bed. A restrained original synthesized underscore is acceptable. Do not add Undertow automatically. Explicit audio mapping must exclude all film audio from the full export. Use H.264 High, yuv420p, CFR, square pixels, AAC-LC stereo (48 kHz is suitable), and MP4 faststart for both modes.
8. For the full recap, align narration and produce the two SRTs specified in Part A. For the Short, prepare timed cues for narration and quoted dialogue, burn them into the square master and retain the editable ASS file.
9. Decode each requested export completely. Verify dimensions, duration, frame count, audio headroom and action-to-phrase sync. Check the full recap’s two SRTs, thumbnail stills and noncontinuous edits. Check the Short’s quoted dialogue, caption placement and final audio mix against its script. Complete the agent-owned review below before any upload.
10. Only after verification, clean task-generated temporary files using an explicitly verified path within the task project. Preserve sources, previous edits, shared tools/models, instructions and deliverables. Do not remove shared caches. If cleanup is blocked by the host, do not retry through another shell or language to bypass the block; report the retained location and reason. Never publish, upload or dispute claims without explicit authorization.

## Final package contract

Use the verified film or episode label for `<Title>`. A paired run delivers two finished MP4s.

```text
<Title>-Full-Recap/
  <Title>-recap-with-narration.mp4
  <Title>-narration-TTS.srt
  <Title>-captions-display.srt
  youtube-upload.txt
  thumbnails/
    thumbnail-01.png
    thumbnail-02.png
    thumbnail-03.png through thumbnail-10.png
<Title>-Reel-Recap/
  <Title>-drama-short.mp4
  <Title>-script.txt
  <Title>-captions.ass
  upload-copy.txt
```

Do not create a full-recap no-narration video or empty original-audio SRT. Full upload copy is mandatory in this combined workflow, not optional. Do not add a logo, watermark or channel branding unless the user explicitly requests it and supplies the asset. Install the complete package so the Short guide and renderer are available.

## Part A — Full recap

## Default full-recap style: clean noncontinuous editing

- Apply the clean noncontinuous editing rules below to full recaps only. The Reel uses its own picture and pacing rules.
- For the first YouTube full recap, aim for **a 2.5–3.5 second median shot length** across **all three acts** (typically `1.5–6s` dynamically: quicker `1.6–2.8s` cuts for concrete prop/screen inserts, longer `4.5–6s` holds for key exchanges or emotional reactions; keep a **~1.5s minimum shot floor** to avoid jittery flash cuts, and avoid slowing down or rushing in Act 3). Use clean hard cuts between scenes—do **not** insert decorative fade-to-blacks between ordinary scenes (reserve black frames only for the film's own epilogue cards and the final fade-out). Cut on visual beat and spoken noun/verb changes. A story scene can span several separated shots. Use stable, relevant moving passages and check for internal cuts inside the source footage too.
- Introduce who is involved and what they want before jumping to the consequence. Give each important decision and reaction room to register. When time or location changes, orient the listener with a short cue. Read the whole script aloud, simplify stiff phrases, and use names when pronouns are ambiguous. Apply the same conversational wording to titles, hooks, descriptions and captions. If the telling feels hurried, expand into a fuller 16–22 minute runtime rather than compressing out clever setups and deductions.
- Upload the clean first edit under the user's authorized publishing preferences and inspect the actual YouTube Studio restriction before deciding on a fallback. A claim that leaves the video watchable can be reported and left in place. If a regional block affects strictly less than 10% of the audience according to YouTube Studio's audience-impact figure, proceed with publication of that original edit without asking again; do not render or upload a fallback. Preserve its pacing and report the percentage and restriction in the handoff. Use audience impact, not the percentage of countries or geographical area, and assess the video's overall blocked audience rather than each claim separately. Exactly 10% does not qualify. If the percentage is unavailable, do not guess that it is below the threshold.
- For a worldwide viewing block or an audience impact of 10% or more, the existing fallback workflow applies: a separate edit may use tighter ceilings of 3.00 seconds per ordinary shot and 2.00 seconds per excerpt of an extended scene. Review the claimed passages and remove or replace restricted material with cleared movie footage as needed. Preserve the clear narration and pacing, retain the first cut, verify the revised export and its subtitles, and check the replacement upload's status. Shorter clips do not establish clearance. If a regional block's audience impact cannot be established, report that uncertainty and ask how to proceed before making a fallback.
- Pass the selected timing rules into both the renderer and verifier. Check the first cut at normal speed for comprehension and check shot durations in the exported timeline. Override any reused helper that still forces two- or three-second cuts on the first version.
- At every cut, switch to a visibly different shot from a separated source moment that matches the narration. Leave unused source footage between consecutive excerpts and check the exported cut boundaries. For example, a 60-second narrated section about a ten-minute film scene should draw short excerpts from separated moments of that scene, not sixty consecutive seconds disguised as adjacent three-second cuts. Keep the cause and effect understandable, and show each named action or prop when it is narrated; do not insert unrelated footage just to create a gap.
- Deliver **clean, unflipped, uncropped native cinema** on the first edit: no global `1.10x` zoom, no whole-video horizontal flip (`hflip`), and no artificial freeze-frame zooms (keep on-screen texts, phones, prices, signs, and epilogue cards 100% readable). Preserve natural source colors and exclude all frying effects. Mute all original-film audio in the final export.
- Include the clean orientation overlays defined below (brief character intro nameplates on first key appearance, centered `Movie Title (Year)` in the bottom letterbox bar, and optional silent end-of-video Like/Subscribe pill). Keep the minimum ten-minute floor (16–22 min sweet spot for rich films), 1.10x narrator rate, one narrated export, useful separate subtitles, thumbnails and upload package unless explicitly changed by the user.

## Inputs and output location

- Identify the actual movie from the supplied footage, credits, and available subtitles. Do not rely on a filename alone or confuse similarly titled films.
- Preserve the source media unchanged.
- Create a new, clearly named output subfolder inside the movie's source folder. Do not overwrite a previous edit without instruction.
- Reuse available local tools and models. Ask before incurring new paid service charges.
- Do not edit standing preferences during an ordinary render. When requested, save personal preferences locally or update explicitly selected installed copies/templates. Never publish personal preferences upstream without a separate request and privacy review. Preserve unrelated instructions.

## Duration and pacing: mandatory

- The finished recap must be AT LEAST 10:00 long. Ten minutes is a floor, never a target or upper limit.
- For feature films with rich setups, schemes, character turns, or emotional arcs, target the **16–22 minute sweet spot (~3,000–4,000 words)** so small deductions, visual clues, and payoffs have room to breathe instead of being compressed into a rushed 11–13 minute summary. A 25–30 minute recap is also acceptable when the story needs it.
- Use the required 1.10x narration rate; do not accelerate further, rush cuts, remove necessary context, or compress the ending to fit ten minutes.
- Maintain lively, continuous narrative momentum (~180–195 WPM equivalent flow). Keep ordinary inter-sentence gaps tight (`0.15–0.35s`) and avoid unintentional dead air (`>= 0.6s`) except for deliberate dramatic beats. Do not pad the runtime with repetition, dead air, or irrelevant footage.
- Keep delivery natural at the required 1.10x narration rate, with clear phrasing and breathing pauses. Do not force an identical words-per-minute rate across sentences.
- Keep narration fluid while covering each idea with relevant noncontinuous clips at 2.5–3.5s dynamic pacing. Do not speed up speech to fit a single clip; use additional relevant excerpts. Choose understandable moments rather than cutting mechanically on a fixed timer.

## Narration and audio speed: mandatory

- Every speech/audio speed adjustment must remain between 0.90x and 1.10x, inclusive, relative to the original generated or recorded audio.
- The cumulative effective speed must also remain within that range. Never stack compliant-looking operations to exceed the limit.
- Full-recap narration must use a cumulative effective speed of 1.10x relative to the unadjusted generated voice. Generate naturally at 1.00x and apply one 1.10x tempo adjustment, or an equivalent single adjustment; never stack beyond 1.10x. This replaces the previous preference for 1.00x or slower narration. Original-film audio is excluded from the exports.
- If narration outlasts a clip, extend the narration window and cover it with more relevant noncontinuous clips, each within its applicable clip limit. Do not force the voice to fit.
- Never trim spoken words or final syllables to meet a timestamp. Measure actual audio lengths and leave natural breathing room.
- Keep voice identity, rate, loudness, and delivery consistent. Use punctuation and deliberate pauses for expression.
- Verify and record any applied speed changes, including synthesis rate and postprocessing. When available, audit generated speech for omitted words and pronunciation problems.
- Use quiet continuous mood-matched music below the narrator so the story stays alive without dead silence. Keep the music bed cleanly balanced at roughly **`-21` to `-23 dB` below speech RMS** across all acts (ducked smoothly, never competing with dialogue or fading into total silence). Master the finished full-recap audio to approximately **`-16.0 LUFS`** integrated (acceptable range `-15.5` to `-16.5 LUFS`, true peak `<= -1.5 dBTP`) for strong clarity on phone and laptop speakers. Keep music separate from the voice while working, but remove temporary stems after verification unless requested as deliverables.
- Exclude ALL original-film audio from the final export: dialogue, music, ambience, screams and sound effects. Do not insert original-audio breaks or leave silent interludes intended for them. The narrated export contains narration plus the separate music bed. This replaces all earlier original-audio quotas.

## Final deliverables: one narrated video and a lean folder

- Deliver exactly ONE final MP4: `<Movie>-recap-with-narration.mp4`, with finished picture, narration and quiet separate music. No original-film audio.
- Do not generate or retain a no-narration MP4, preview, standalone picture export, alternate resolution or duplicate final video unless explicitly requested.
- Keep only useful final assets: the narrated MP4, narration-TTS.srt, captions-display.srt, youtube-upload.txt (including chapters, optional music credit and thumbnail source notes), and ten thumbnail pictures. Keep project AGENTS.md at the source-project root rather than duplicating it inside the deliverable folder.
- Do not deliver an empty original-audio SRT, original-audio timing file, redundant narration TXT, separate chapter file, audio stems, render scripts, debug logs, contact sheets, intermediate videos or duplicate reports by default. The narration-TTS SRT already preserves the script. Put any necessary brief verification/usage notes in the handoff or clearly separate editing notes inside the upload package.
- Use a clearly scoped temporary work directory during creation. After the final export and useful assets have passed verification, remove task-generated temporary clips, audio, caches and other unnecessary work files. On Windows, verify the resolved absolute cleanup target is inside this task's project directory before using native PowerShell Remove-Item with -LiteralPath. Preserve source media, the project instructions, useful final assets, previous user edits and unrelated files. Do not clean other projects without authorization.
- See Part B for the square Short’s deliverables.

- **No burned-in dialogue captions, logos, watermarks, decorative title cards, or persistent chapter headers.** However, full recaps SHOULD include these three clean, viewer-helpful orientation overlays by default (unless the user requests a completely text-free edit):
  1. **Character intro nameplates:** Brief (`2.0–2.8s`) crisp white uppercase italic name label (with subtle dark drop shadow/outline for legibility) positioned cleanly in open space beside the character (lower-left, lower-right, or upper-left—never over their face) on the **first clear appearance** of each core character (typically 4–7 core characters max; never repeat on later scenes or clutter minor extras). Pair this with the role-label naming discipline in narration so viewers get authentic names visually without verbal overload.
  2. **Persistent bottom-bar film title:** Subtle, centered small white sans-serif `Movie Title (Year)` placed cleanly inside the **bottom black letterbox bar** (never overlapping active movie footage; omit or limit to a brief 5-second corner cue if the source fills 16:9 with no letterbox bar).
  3. **Optional silent Like/Subscribe pill:** A small, clean dark translucent card (`Enjoying the recap?`) fading in quietly near the lower center for ~4–5 seconds around 30–45 seconds before the end, with zero spoken interruption.
- Export editor-compatible MP4: H.264 High, 8-bit yuv420p (4:2:0), constant frame rate and AAC-LC stereo. Explicitly set the pixel format; do not deliver H.264 High 4:4:4. Verify the encoded format as well as successful decoding.
- Final full-recap videos must be exactly 1920 x 1080 (16:9 canvas). Preserve the footage's native proportions and clean unflipped orientation, fitting it inside the canvas with centered black letterbox bars above/below when needed (e.g., 138-pixel bars for 1920 x 804 footage). Never stretch the picture or crop it to fill 16:9. The bottom black bar holds only the subtle centered `Movie Title (Year)` label—not burned-in subtitles. Reels and standalone thumbnail rules are unchanged.

## TTS-first SRT for Subtitle Edit / EdgeTts

- Supply one complete, valid, UTF-8 `.srt` file, sequentially numbered, containing the full authored narration in the original speaking order.
- Preserve exact wording; do not omit or summarize text while creating subtitles.
- Prefer complete sentences or natural speaking phrases. Split long sentences only at logical breathing points where each segment sounds natural independently.
- Never fragment a sentence into individual words or disconnected short clauses. Combine very short complete sentences with neighboring narration when appropriate.
- Aim for roughly 2–7 seconds per entry; longer entries are acceptable for natural delivery. Do not enforce display-caption character limits or frequent line breaks.
- Use punctuation to guide intonation. Keep each speaker separate; do not mix speakers in a cue.
- Base timings on actual generated audio where available. Before synthesis, use a realistic relaxed reading-rate estimate with breathing time; revise the timeline after synthesis rather than forcing audio into estimates.
- Keep ordinary continuous-speech gaps approximately 0–200 ms. Use longer gaps only for deliberate narration pauses and transitions, not original-audio breaks.
- Require positive cue durations, sequential timestamps, and no overlaps. Check that reconstructing all SRT text reproduces the entire narration exactly.
- Do not include effect labels, music labels, or original-film dialogue in the narrator's TTS SRT. Do not reserve gaps for original-film audio.
- Explain when relevant that a different EdgeTts voice can change durations; recheck alignment. Do not create an unrequested no-narration export.

## Story and visual editing

- Ground the script in the supplied film's subtitles, dialogue, and actual footage across the full story, including the ending. Check critical actions visually and distinguish interpretation from explicit plot events.
- Use plain, specific sentences. Avoid generic dramatic slogans, manufactured suspense, vague chapter names, repeated rhetorical questions, and documentary-style filler.
- Match footage to the narration. Preserve comprehensible chronology and identify characters clearly without overloading listeners with names.
- Narration-to-picture synchronization is mandatory. When a person, object, location, or action is mentioned, show the relevant image at that phrase or just before it; do not reveal it three to five seconds later. For example, show the CCTV monitors/search footage when the narrator describes searching the cameras, rather than holding an unrelated reaction shot until afterward.
- **Hard gate: sentence-level beat sheet, never procedural spreading.** Never generate shots by spreading in-points evenly across a paragraph's source window, snapping a few "anchors", or any other formula. That method produced pictures that lagged the narration by several seconds, skipped stated actions entirely (the eraser being written on and slid by foot, a hand being raised, money pushed back, the world clocks), and repeated one character's intro shot three times. Instead, for **every narration sentence**, take the key noun/verb word times from the word alignment, find the exact moment in the film with labelled contact sheets (scan at 2s, pin boundaries at 0.5s), and record `out_start`, `dur`, `src_in`, sentence id, cue word and what the frame shows. Each shot must sit inside one continuous camera shot, start no later than its cue word, and never reuse a source moment (two clips from one camera shot count as reuse). Show the person the sentence is about. Hold continuous readable actions (finger codes, writing, a slide, a reveal) up to 6s instead of chopping them. For long films, split the paragraphs across parallel subagents with one shared brief. Follow [sentence-level sync](references/sync-editing.md) and use `scripts/beat_sheet.py` for sheets, beat specs, pre-render checks and QA.
- **Hard gate: per-sentence sync QA.** Before upload, extract one frame at each sentence's cue-word time from the finished export (not 16 spread frames), print the sentence text beside each frame, and check that every frame shows what the sentence says. Fix every mismatch before upload. A sparse sample is not a sync review. Check the export for black stretches too.
- Select and inspect exact source in-points, not approximate scene timestamps. Align important reveals/actions to spoken phrase timings, including within a sentence. Audit concrete visual references throughout the edit and correct delayed or mismatched shots before delivery.
- Show the actual action stated by the narration, not merely the same people or a nearby moment. If the narration says an embrace turns into a kiss, the kiss itself must play at that phrase; a frozen hug is not an adequate match. Apply this to every concrete event, including falls, discoveries, attacks, object use and escapes.
- **Visual-prop-first scripting and noun-level sync:** While inspecting the film, log concrete visual props, screens, numbers, prices, texts, physical tests, visual gags, and epilogue cards *before* finalizing the script. Write lines that naturally reference what viewers are actually looking at, and place each concrete prop or action shot right on its spoken noun or verb (not 3–5 seconds late, and never covered by a generic reaction shot).
- Inspect the progression through each action, not just first/last frames. Map the action's source timestamp to its spoken phrase and show the decisive action within the selected moving clip. Choose a better source passage, adjust picture timing or revise inaccurate narration when needed; keep the scene's cause and effect understandable.
- Inspect the actual rendered first and last frames of important shots. A source reverse-angle cut can occur a fraction of a second after the chosen in-point; select a clean moving passage within the applicable limit or trim right before the unwanted source cut. Do not hold a blank transition or an overexposed flash.
- **Clean, unflipped, uncropped native cinema (default):** Edit and deliver all source clips in their **normal, unmirrored orientation** with **native framing**—no mandatory `1.10x` global crop and no whole-video horizontal flip (`hflip`). Keeping footage unflipped and uncropped preserves readable phone screens, price tags, bank balances, signs, and epilogue cards and avoids clipping faces or props. (If a user explicitly requests a zoom or flip on a specific job, follow that request; never claim zoom/flip prevents copyright claims or strikes.)
- **Prefer clean moving footage over freeze-frames:** Do not use routine or decorative hard-zoom freeze-frames. Keep visual flow natural and cinematic with dynamic 2.5–3.5s moving cuts. Reserve a brief, static (zero-shake) hold only as a rare fallback when no usable moving footage exists to keep a crucial detail visible—never add shake, jitter, vibration, wobble, or pixel-stepping zooms.
- Preserve the film's source colors and clean image. No added frying effects: noise/grain, RGB separation, pixelation, aggressive sharpening, randomized hue/saturation/contrast shifts or compensating gamma treatments. Never claim visual transforms prevent copyright claims, blocks or strikes.
- Keep source aspect ratio and important subjects intact; avoid indiscriminate heavy cropping and excessive color changes.

## Separate visual-caption SRT: mandatory

- Deliver two useful subtitle files: `<Movie>-narration-TTS.srt` for voice generation and `<Movie>-captions-display.srt` for readable narrator captions.
- Shorten the visual caption cues without changing the narration script, generated audio, delivery rate, or pauses. Never use the short display-caption file as the TTS input.
- Use short readable phrases, generally about 4–9 words per cue and at most two lines, aiming for around 32–42 characters per line. Prefer one line when feasible. Do not show whole long narration sentences as a bulky three-line block.
- Split at natural phrase boundaries, sentence endings, and speaker changes. Preserve every spoken narration word in order; do not join different speakers or unrelated sentences.
- Align display cues to actual spoken words, not merely proportional sentence duration. Avoid overlap, flashing single words, and captions that remain far beyond their spoken phrase.
- SRT carries text and timings, not reliable styling. Recommend bold outlined sans-serif text directly over the footage; do not add black text bands or shrink the picture. Leave the final video free of burned-in captions unless explicitly requested.

## Verification and handoff

- Verify the final MP4 duration is at least 600 seconds (16–22 min sweet spot for rich feature stories) and that picture, narration and subtitle timing match.
- Verify the final video is exactly 1920 x 1080 with square pixels, correct native source proportions, unflipped orientation (no accidental horizontal flip or unwanted global crop), and centered black padding where necessary.
- Verify the clean orientation overlays: each core character intro nameplate appears cleanly on their first clear appearance with exact spelling and no overlap/clipping; the bottom-bar `Movie Title (Year)` sits centered inside the bottom letterbox bar without touching active footage; and any optional end Like/Subscribe pill fades in/out cleanly without interrupting narration.
- Verify exactly one narrated final video deliverable, no burned-in dialogue captions, valid picture/audio streams, successful decoding, integrated loudness near `-16.0 LUFS` (true peak `<= -1.5 dBTP`), and minimal dead-air gaps.
- Inspect frames across the timeline and complete the mandatory agent-owned review before uploading, checking noun-level prop/screen sync and smooth noncontinuous cuts. Correct narration-to-picture mismatches and verify the final corrected export. Use the alternative review below when continuous audiovisual perception is unavailable; disclosure alone without performing those checks is insufficient.
- Validate SRT numbering, timings, wording preservation, and speed-limit compliance, including the required cumulative 1.10x narration rate. Base the edit and subtitle timings on the measured adjusted narration.
- Provide links to the narrated video, both useful SRT files, upload package and thumbnail options, with actual duration, file size and concise verification notes. Verify that no unnecessary files remain in the final folder.
- Audit every rendered clip: moving footage plus any freeze/zoom must follow the selected timing rules. Inspect source in/out points to confirm successive excerpts are genuinely noncontinuous, rather than adjacent pieces of the same passage. Verify the final mix has no source-film audio.
- Do not upload, publish, dispute claims, or send messages without explicit authorization.

## Thumbnail stills: mandatory for full recaps

- Before choosing full-recap thumbnails, search YouTube for successful recaps of the exact same film, verifying the year/version. Inspect the actual thumbnails of several leading relevant results, considering visible views and upload age rather than assuming search order identifies the most viral video. Where available, compare performance with the channel's usual uploads. Exclude trailers, unrelated films and Shorts from the long-form reference comparison. Describe these as the strongest references found, not an exhaustive ranking or proof that a thumbnail caused the views.
- Use those references to guide scene selection and framing: identify the characters, expressions, action, important objects and composition, then locate the corresponding scene in the supplied source film and inspect nearby frames. Recreate the strongest matching or similar real-film shot from the user's footage; do not download and reuse another creator's finished thumbnail. If a reference adds text, objects, composites or generated details, use it to understand the hook and find the closest genuine scene. Do not assume the altered image exists in the movie or reproduce its invented details. When no suitable same-film recap reference can be found or accessed, record the limitation and use recognizable source moments supported by distributor material or documented audience edits.
- Record reference video URLs, observed views, publication dates or ages, research date, the visual hook, and matching source timestamps in private editing notes. Mark approximate matches and alterations honestly. High views are a reference signal, not evidence of causation or a guaranteed result. Compare candidate crops at phone size against the chosen title before selecting the three distinct thumbnail-only test options; keep the ten-image delivery requirement below.
- Deliver ten distinct, upload-ready source stills named thumbnail-01 through thumbnail-10 in the thumbnails folder. Scout more than ten candidates across the film, then compare them at mobile-feed size. Favor an image that creates an immediate **visual paradox or mystery-object curiosity gap** alongside the title: an ironic juxtaposition (e.g., billionaires dragging giant garbage bags), a tight close-up of a mysterious object paired with an intense readable face, a person facing a concrete threat, or a clue large enough to recognize instantly on a phone screen. Crop deliberately to keep faces, gestures and the key object readable together. Choose ten different compositions and story moments, including a strong spoiler-light option. A dim conversation close-up or tiny distant subject needs a specific visual reason to make the set.
- Use actual source-film frames and deliver upload-ready YouTube thumbnails in exact 16:9 dimensions. Default to 1280x720 pixels for these film-frame exports; use a larger 16:9 size when useful source detail supports it. Crop and, when needed, zoom/reposition around the main subject before resizing. Do not stretch the image or retain cinematic black bars; keep faces and essential action inside the crop. Light, clean editorial micro-contrast/clarity enhancement (slight exposure balance, contrast, and crisp unsharp masking for mobile-feed legibility) is allowed and encouraged when source frames look flat or dim—never add text, captions, branding, composites, fake objects, or over-saturated frying.
- Keep each thumbnail below 2 MB for compatibility with mobile uploads. Use optimized PNG, or high-quality JPG if necessary to meet that size; reflect the actual extension in the handoff. Verify dimensions, aspect ratio, file size, image decoding and the final composition for all ten options.
- Keep native source orientation and believable film colors for the standalone thumbnails. Do not add text, captions, branding, composites, or generated imagery unless requested. This thumbnail sizing rule supersedes the earlier native-resolution/native-aspect-ratio requirement and applies only to full recaps.
- Choose visually clear, compelling moments with readable expressions, an important object, or a distinctive situation. Provide meaningfully different options rather than adjacent frames of the same shot. Prefer frames without motion blur, blinks, transitions, credits, embedded subtitles, or excessive gore.
- Inspect all ten extracted images before delivery. Record their exact source timestamps and short descriptions in the thumbnail notes section of `youtube-upload.txt`; select the strongest three distinct options for the long-form thumbnail A/B test and identify one preferred default. Provide links or inline previews. Do not create a redundant thumbnail-options text file.
- These ten images are supporting deliverables and do not change the one-final-video requirement. This requirement applies only to full recaps, not Reels.

## Mandatory agent-owned review before uploading

- Own the review, corrections and upload decision for every narrated full recap and square Short/Reel. Do not ask the user to watch every export or confirm a routine review pass. After the checks below pass and identified issues are fixed, proceed under the existing publishing authorization without another approval request. A user-requested manual review or hold still takes precedence.
- When tools can actually perceive moving picture and audible narration together, review the entire finished export at normal 1.0x player speed, without skipping. This is its intended delivery speed, not undoing the narration's production speed adjustment. Contiguous review sessions are acceptable when coverage is recorded.
- When continuous audiovisual perception is unavailable, perform an agent review using the available tools instead: decode the complete export; verify audio levels, duration, frame counts and subtitle integrity; compare ASR of narration passages with the script, check original dialogue separately against the film and quoted captions, and investigate unexpected speech; review the entire script for cause and effect and pacing; inspect the rendered shot sequence across the whole timeline with timed captions or phrase anchors. Inspect frames at each concrete narrated action and its surrounding cut, sampling within shots as needed to catch delayed actions or internal source cuts. Use targeted motion/audio review where supported. Contact sheets alone are insufficient for exact action timing. Resolve suspicious ASR results with focused checks rather than accepting hallucinations or blindly trusting a similarity score. These checks authorize proceeding under the user's preference, but are not equivalent to a continuous watch/listen pass.
- Judge whether a first-time viewer can follow who is acting, where the story is, and how each event causes the next. Check spoken references against the actual visible action, including changes within a sentence. Introduce the relevant person, object or context just before or as it is mentioned, and show the named action at its spoken phrase. A shot from the correct scene is insufficient if the action itself happens several seconds later.
- Record each mismatch with the output timestamp, spoken phrase, visible action and correction. Fix narration that gets ahead of the footage by adjusting the source in-point, choosing a better excerpt or moving the cut to the phrase. Where the sentence packs in more events than viewers can follow, rewrite or space the narration naturally and regenerate the affected voice and captions. Do not apply a blanket audio delay, speed up the whole video or add unrelated footage to conceal local timing errors. Preserve each format's existing clip and noncontinuous-edit rules.
- Rerender affected batches when possible, assemble the corrected final export, and recheck subtitles and technical integrity. Review each correction with the preceding and following story beats, then assess the final export using the applicable method above. Repeat until identified timing and comprehension problems are resolved. Fallback edits and replacement uploads require the same review.
- Keep a concise private review record in the project work area: exact export path and SHA-256, actual review method, coverage and sampled timestamps, timecoded issues and their resolution, limitations, and upload-readiness decision. Distinguish a complete audiovisual pass from an agent review using technical checks, ASR and timed frame inspection; do not label the latter as watched/listened or claim continuous coverage from elapsed playback time. Any subsequent picture, narration or timing change invalidates the affected checks and requires review of the new export. The identical narrated square master shared by Shorts and Instagram needs one review, not separate platform reviews.
- The agent review is an upload gate, including private or unlisted uploads for platform checks. Lack of continuous audiovisual tooling alone is not a reason to stop or ask for user watch-throughs: finish the alternative checks, record the limitation honestly, then upload if ready. Do not upload with known unresolved synchronization, speech or export defects. Attempt repairs autonomously; ask only for a concrete blocker requiring user action, such as sign-in, missing source material or a publishing decision outside the standing authorization. This review policy does not expand upload destinations or authorize copyright disputes.

## Full recap uploads

### YouTube Studio settings for full videos and Shorts

For every authorized YouTube upload, open Show more. Explicitly select No for paid promotion on unsponsored recaps and No for AI use when the finished edit meets none of the disclosure criteria shown in Studio. If the facts change, answer accurately. Set Video language to English (English (United States) is also fine). Enter relevant film-specific tags as individual tags within the 500-character budget. After saving, verify both radio selections, language and tag chips on each upload separately. The English subtitle track is a separate setting.

- For every authorized long-form YouTube upload, attach the final captions-display.srt as a timed English subtitle track and use Studio's thumbnail-only A/B testing with exactly three thumbnails selected from the ten delivered options. Keep one chosen title identical across the test; do not enable title testing or combined title-and-thumbnail testing. This rule does not apply to Shorts or Instagram Reels.
- Choose the three thumbnails yourself using the same-film recap reference research above, comparing them at phone size against the same headline. Favor recognizable subjects, a specific story clue and an accurate promise. Use meaningfully different compositions or moments rather than near-identical adjacent frames; if references all repeat one shot, supplement it with strong distinct source-film alternatives. Record the three filenames, test order and preferred default in youtube-upload.txt. Keep the title fixed and let the channel's own thumbnail-only test evaluate these reference-informed choices.
- Verify all three thumbnail previews, the thumbnail-only test configuration, saved test status and English subtitle track in Studio. Report whether the test is running or scheduled; do not describe merely uploading three images as an active test. If Studio does not offer the test for that upload, use the preferred default thumbnail, complete the otherwise authorized upload, and report the unavailable feature. Do not wait for a winner or change the title while the test runs unless asked.

## Link the YouTube Short to its full recap

- After both the narrated YouTube Short and its matching full recap are published, edit the Short in YouTube Studio and set its Related video to that full recap. This is part of the authorized paired-upload workflow; do not ask again for permission to link the pair.
- Match the verified film or episode and the current run's uploaded video IDs, not just similar titles. For a batch, link each Short only to its own full recap. If an approved replacement full upload supersedes the first, update the related-video selection to the intended published replacement.
- Save the Short and reopen its details to verify the saved Related video selection points to the correct full video. Record the result with the private publishing status and report any failure or unavailable feature; do not claim the link is set merely because the picker was opened.
- If either upload is pending, blocked from publication, or absent in a single-format run, leave the link pending rather than selecting an unrelated or older video. Resume after the matching full recap is published. Do not change account eligibility settings to unlock the feature without authorization. This rule applies to YouTube Shorts only, not Instagram Reels.

## Research and write full-recap YouTube titles

1. For each new full recap, look for three high-performing long-form recaps of the same film and year or the same episode. Verify the match on each video page. For each reference, record the URL, channel, upload date, observed views, research date and the scene or dilemma its title sells. Consider age and performance against the channel’s usual uploads when those figures are available.
2. Write exactly three original titles in everyday language, each within YouTube’s 100-character limit. Give each a different reason to click, drawn from the actual edit. One might follow a decision, another a relationship under pressure, and another a strange rule or financial/ironic paradox with a consequence. **For lesser-known or international films, keep the YouTube title 100% premise-first** rather than spending characters on an unfamiliar movie title (the verified `Movie Title (Year)` already lives in the bottom letterbox bar and description). Read each aloud. Write from the footage using your own phrasing, and discard any draft that copies or lightly paraphrases a reference. If fewer than three references are available, record the gap and still write all three titles from the film.
3. Choose the title a first-time viewer can grasp most easily alongside the thumbnail. Check that the opening delivers its promise and the wording leaves a real question for the story to answer. Rank by that fit and the strength of the writing. Competitor view counts belong in the research notes.
4. In `youtube-upload.txt`, label option 1 **Upload title** and options 2 and 3 **Saved alternatives**. Keep research notes separate from the copy-ready description. Publish option 1 and hold it fixed across the A/B test of exactly three thumbnails. Keep the two alternatives for a later user-requested change. This workflow applies to future full recaps.

## YouTube upload package template

Always provide and save `youtube-upload.txt` containing:

1. The selected upload title and two saved alternatives from the full-recap title workflow. Keep the reference links and observations in the editing notes.
2. A copy-ready description with a specific premise, film name/year, full-spoiler notice, verified chapter timestamps from the final edit, and a brief relevant subscription invitation.
3. A relevant comma-separated tag list within YouTube's 500-character tag budget. Do not pad it with unrelated popular titles.
4. Three short thumbnail-text options and one concrete visual concept without excessive gore.
5. One pinned comment asking a specific story question.
6. Appropriate category, language, audience setting, playlist suggestion, subtitle upload reminder, and end-screen suggestion. Base audience/age decisions on the actual material; do not promise ad suitability.
7. Any music attribution actually required by the assets used. Do not add fictitious credits or imply that a copyright disclaimer grants permission.

Chapter timestamps must come from the delivered edit. Update them whenever the edit timing changes.

## Optional Undertow music credit: full recaps only

- If the user plans to manually add "Undertow" by Scott Buckley, include a separate optional credit block in `youtube-upload.txt`. Do not insert the song automatically or claim it is already present. Verify the current license and attribution requirements before recommending it.
- Supply this credit for the YouTube video description:

```text
Music: "Undertow" by Scott Buckley.
Released under CC BY 4.0.
https://www.scottbuckley.com.au/library/undertow/
https://creativecommons.org/licenses/by/4.0/
```

- If the user trims, loops, or otherwise modifies the music, include a brief accurate changes statement with the credit; do not invent changes. Keep this optional block separate from credits for assets actually present in the delivered edit.
- This is licensed music requiring attribution, not a promise of no Content ID claims. Keep claim-release guidance in handoff notes when needed, not in the public description: https://www.scottbuckley.com.au/library/copyright-claims-release/
- This preference applies only to full recaps. Do not change Reel instructions or rebuild existing exports for this documentation update.

## Part B — Square drama Short

Read and execute the bundled [drama Short workflow](references/drama-short-recap.md) whenever the request includes a Short or Reel. It governs story selection, writing, voice, dialogue, square framing, captions and rendering. A single invocation of this package is sufficient. Keep the script, editable ASS, narrated square master and `upload-copy.txt` in the Short output folder. Include separately labeled copy for YouTube Shorts and Instagram Reels. Use that master for each authorized destination after the mandatory parent review, and verify the Short's Related video when both YouTube uploads are published.

## Installation and invocation reference

The installed skill folder must be named `movie-recap` and contain `SKILL.md`. No logo asset is bundled or required. In the GitHub source repository, `README.md` explains setup and `install.py` installs this file into that folder.
- Claude Code personal installation: `~/.claude/skills/movie-recap/`; project installation: `<project>/.claude/skills/movie-recap/`. Invoke `/movie-recap Lucky`.
- Codex personal installation: `~/.agents/skills/movie-recap/`; project installation: `<project>/.agents/skills/movie-recap/`. Invoke `$movie-recap Lucky`, or select the skill in the picker. A custom slash command is not registered in Codex simply by naming a skill.
- Open the folder containing the source film as the project, or pass its explicit path. Reopen the session if the installed skill does not appear. Local filesystem installation does not automatically install it into Claude's cloud/Cowork environments.
- Copy the whole folder or extract its ZIP to move it to another machine. Models and runtimes are not included in the ZIP; run the repository installer to download and verify them on that machine. Changes to an installed copy do not automatically update another copy.

Host syntax references: https://code.claude.com/docs/en/skills and https://learn.chatgpt.com/docs/build-skills

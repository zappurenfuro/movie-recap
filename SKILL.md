---
name: movie-recap
description: Create a full narrated movie recap and a short Instagram Reel from a user-supplied local film or episode, including subtitles, thumbnails, and upload copy. Use when asked to run movie-recap or produce these recap packages from local footage.
---

# Movie recap

## First writing priority

- Make the story interesting in words someone would actually say. Apply this to titles, the on-screen hook, narration, captions, descriptions, and upload copy.
- Find the specific choice, desire, or contradiction in the film that would make you tell a friend about it. For The Housemaid, “She hired a maid hoping her husband would cheat” makes the wife's motive worth hearing. Find each film's own angle.
- Let the title and thumbnail raise a question. Give the opening narration a job of its own. Start with an action the viewer can picture and enough context to understand why it matters to this person.
- Carry that interest through the script with cause and effect. For a complicated turn, name who made the choice, what they knew then, and what changed for someone else. Give a reveal room to land. Skip forced cliffhangers, stock suspense lines, and repeated summaries.
- Before synthesizing, read the opening and the whole script aloud. Rewrite any line you stumble over or would never say in conversation. Check that a first-time viewer can follow each change of person, place, or motive. Keep captions faithful to the finished narration.

## Invocation and default scope

Claude Code: `/movie-recap Lucky`.
Codex: `$movie-recap Lucky` (or select this skill in the host's skill picker).
A quoted video path or folder also works. Read the title/path and optional scope from the invocation message. Claude Code arguments: $ARGUMENTS. If that token is not expanded by the host, use the user's actual message, not the literal token as a filename.

Default: finish BOTH the full recap and the Reel, including the files below. Treat this as an instruction to execute the work, not just write a script, outline, or editing plan. Full-only or Reel-only applies only when the user explicitly requests it. Do not start rendering merely because someone asks to inspect, install, explain, or modify this skill.

This file contains both current recap templates, consolidated without obsolete preference history. Full-only editing rules must never leak into the Reel. Explicit current user instructions override these defaults. Do not change the source templates or other movie projects during a normal run.

## First setup and private publishing preferences

For installation or onboarding, read [setup guidance](references/setup.md). Show dependencies, models, destinations and download requirements before requesting installation permission. Dependency approval never authorizes uploads. Ask separately whether to enable automatic YouTube publishing; default to local delivery until the user opts in and signs in. Follow [publishing guidance](references/publishing.md) for sign-in handoff, destination verification and private authorization. Read project-local `.movie-recap/setup.json` first, otherwise the home equivalent. An explicit `local` setting disables standing automatic uploads; `youtube_pending_signin` is not completed authorization. Existing explicit private preferences remain valid when no new setup setting overrides them.

## Resolve the input

Before a production run, resolve private setup and publishing preferences as described in references/publishing.md, including project overrides. Explicit standing authorization there satisfies this skill's upload permission requirement for the named accounts and outputs unless disabled by setup settings or the current request. After verification, publish each authorized cut using the platform settings below, without asking again. Verify the signed-in destination before posting. On retry, check for an existing post before creating another. Return verified public links and report blocked destinations separately. Skill edits and discussions do not trigger uploads. This authorization covers publishing only and does not extend to claim disputes.

1. Start in the user's selected project folder. Search for supplied local video files (`.mkv`, `.mp4`, `.mov`, `.m4v`, `.webm`, `.avi`) and sidecar subtitles. Prefer an explicit supplied path. For a title such as Lucky, match filenames and relevant subfolders, ignoring punctuation/case and common release suffixes.
2. Exclude previous recap exports, trailers, samples, thumbnails and temporary work from source selection. Probe candidate media before choosing; do not pick a file merely because it is longest. Verify identity from footage, credits and subtitles.
3. If there is exactly one plausible source for the requested title, proceed without asking. If Lucky matches multiple episodes, or two different films remain plausible, ask one concise question identifying the candidates. Do not silently combine episodes or select an arbitrary one. With no title, use the sole clear source; otherwise ask. If no source exists, report where you looked and request its path. Do not download a film automatically.
4. Keep the source unchanged. Create new `<Title>-Full-Recap` and `<Title>-Reel-Recap` folders beside the source. If either already exists, choose a consistent unused `-Edit-2`, `-Edit-3`, etc. pair rather than overwriting previous work. Use the episode identifier in names when applicable.
5. Create a scoped task work folder outside the final folders. Read applicable project instructions, but keep the two mode contracts separate. Do not overwrite an unrelated existing AGENTS.md. If project instructions need persisting, keep them at the source root or within a separate task workspace, not among lean final outputs.

## Tools, voice and actual execution

### Automatically installed runtime

Before searching global tools, read `runtime.json` next to this installed SKILL.md. Follow its `manifest_path` and reread the shared manifest; require `status: ready`. Use its absolute `python`, `ffmpeg`, `kokoro_model`, `kokoro_voices`, `source_whisper_model` (multilingual source-film recognition), and `whisper_model` (English narration alignment) paths. These paths remove any need for users to activate a virtual environment or locate models manually. Use PyAV from this Python environment for probing; the installer does not provide a separate ffprobe executable. Prefer CPU by default and only use an available GPU after verifying it works.

If the pointer is absent, also check `~/.movie-recap/runtime-v1/runtime.json`, then perform the portable discovery below. If the shared manifest is absent, stale, or not ready, explain the actual setup error and direct the user to run this repository's `python install.py --target claude` or `--target codex` (with `--update` when replacing a skill). If the user has asked you to set up dependencies and the repository is available, run the installer yourself. Do not report a successful setup merely because a manifest file exists; check the referenced executables/models. Never include runtime.json in a public repository because it contains machine-specific paths.

This is an agent workflow, not a standalone video-rendering program. Inspect and reuse compatible production helpers before authoring missing editing logic. Discover FFmpeg/ffprobe (or PyAV probing), Python, a TTS engine and ASR/alignment tools. Probe a short encode before committing to a long render. Use compatible CPU encoding if NVENC is unavailable. Never claim a completed video when only text instructions were produced.

Default narrator: local Kokoro `am_michael`, English, synthesized at 1.00x. Full: apply exactly one `atempo=1.10` adjustment. Reel: prefer 1.00x, shorten the script before considering up to 1.30x. Do not silently switch voices between outputs or claim an exact Instagram voice. Reuse installed models; ask before paid services. If required local execution or a usable voice is unavailable, report the specific blocker without pretending a standalone SKILL.md installs those capabilities. The repository installer provides automatic setup.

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

1. Probe source streams, duration, active dimensions, frame rate, audio language and subtitles. Read dialogue and sample the entire story including its ending. Use local ASR if usable subtitles are missing; visually verify important actions rather than trusting ASR guesses. Distinguish dreams, flashbacks, legends and uncertain outcomes from actual events. Web research may corroborate film identity/year; never replace footage analysis with a plot guess.
2. Write plain, specific English narration with accurate cause and effect. Avoid AI slogans, stacked dramatic fragments, invented dialogue and repetitive filler. Build a source-time map with exact passages for each narrated event. Full covers the complete story. Reel establishes context and stops at the beginning of the climax, with its own script and spoiler cutoff.
3. Synthesize complete paragraphs or natural sentences, not short display-caption fragments. Join them into continuous narration with natural breathing pauses. Measure the actual adjusted speech, then build the picture timeline. Preserve syllables and don't stretch audio to fit arbitrary shot durations.
4. Align words to the generated voice. Audit omissions, proper names and unexpected speech. With faster-whisper, avoid supplying the entire expected script as `initial_prompt`; it can hallucinate words or skip openings. If audio decoding fails because of a PyAV API mismatch, use FFmpeg to decode mono 16 kHz PCM and pass a NumPy array to Whisper. Inspect low-confidence results instead of accepting fabricated word timestamps.
5. Keep a temporary edit manifest containing source in/out, output start/end, narration phrase anchors, freeze points and transforms. Place named actions at their spoken phrase or slightly before. Inspect intermediate action frames and rendered shot boundaries. Never cover 'they kiss' with a frozen hug or 'searching CCTV' with an unrelated shot until several seconds later.
6. Render the full recap using Part A and the Reel using Part B; independent work may overlap within machine limits. Reuse only the current run's fresh source analysis, not the full recap's transformed picture. Keep timing frame-accurate with a consistent CFR, explicit frame counts and concat durations. Check same-run cached renders against current script, source selection and settings; invalidate changed clips instead of reusing stale files. Encode compatible picture batches once and stream-copy their assembly where possible; reuse the Reel picture stream for its two mixes. Rerender only affected batches when a correction permits, then recheck the final assembled export.
7. Mix clear narration with a quiet separate appropriate bed. A restrained original synthesized underscore is acceptable. Do not add Undertow automatically. Explicit audio mapping must exclude all film audio from the full export. Use H.264 High, yuv420p, CFR, square pixels, AAC-LC stereo (48 kHz is suitable), and MP4 faststart for both modes.
8. Generate natural-phrase TTS SRT and short display SRT independently from the same narration words and measured timings. Use the shared subtitle rules from Part A for both; its no-original-audio/full-only export restrictions do not override Part B. Preserve every word, punctuation and order. Supply upload copy and thumbnails as specified.
9. Validate complete decoding, expected frame count/duration, dimensions, codec profile, audio headroom, nonoverlapping SRT timing and exact script reconstruction. Audit every full clip's total duration and noncontinuous source selection. Compare the two Reel picture streams/timings. Inspect thumbnails and narrated actions. Complete the mandatory agent-owned review below before any upload, using its documented alternative when continuous audiovisual perception is unavailable. Do not delegate routine review to the user.
10. Only after verification, clean task-generated temporary files using an explicitly verified path within the task project. Preserve sources, previous edits, shared tools/models, instructions and deliverables. Do not remove shared caches. If cleanup is blocked by the host, do not retry through another shell or language to bypass the block; report the retained location and reason. Never publish, upload or dispute claims without explicit authorization.

## Final package contract

Replace `<Title>` with the verified film/episode label. Default delivery has THREE MP4s total: one full and two Reel versions.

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
  <Title>-recap-with-narration.mp4
  <Title>-recap-without-narration.mp4
  narration.txt
  <Title>-narration-TTS.srt
  <Title>-captions-display.srt
  instagram-copy.txt
```

Do not create a full-recap no-narration video or empty original-audio SRT. Full upload copy is mandatory in this combined workflow, not optional. Do not add a logo, watermark or channel branding unless the user explicitly requests it and supplies the asset. SKILL.md carries the editorial instructions; locally available rendering and voice tools are still needed.

## Part A — Full recap

## Default full-recap style: clean noncontinuous editing

- Apply the clean noncontinuous editing rules below to full recaps only. The Reel uses its own picture and pacing rules.
- For the first YouTube full recap, aim for roughly four seconds per shot. Let a glance, exchange, or discovery play longer when the viewer needs it. Cut sooner when the action has finished. A story scene can span several separated shots. Use stable, relevant passages and check for cuts inside the source footage too.
- Introduce who is involved and what they want before jumping to the consequence. Give each important decision and reaction room to register. When time or location changes, orient the listener with a short cue. Read the whole script aloud, simplify stiff phrases, and use names when pronouns are ambiguous. Apply the same conversational wording to titles, hooks, descriptions and captions. If the telling feels hurried, trim secondary detail or extend the runtime and pauses.
- Upload the four-second edit first under the user's authorized publishing preferences and inspect the actual YouTube Studio restriction before deciding on a fallback. A claim that leaves the video watchable can be reported and left in place. If a regional block affects strictly less than 10% of the audience according to YouTube Studio's audience-impact figure, proceed with publication of that original edit without asking again; do not render or upload a fallback. Preserve its slower pacing and report the percentage and restriction in the handoff. Use audience impact, not the percentage of countries or geographical area, and assess the video's overall blocked audience rather than each claim separately. Exactly 10% does not qualify. If the percentage is unavailable, do not guess that it is below the threshold.
- For a worldwide viewing block or an audience impact of 10% or more, the existing fallback workflow applies: a separate edit may use the previous ceilings of 3.00 seconds per ordinary shot and 2.00 seconds per excerpt of an extended scene. Review the claimed passages and remove or replace restricted material with cleared footage or original visuals as needed. Preserve the clear narration and pacing, retain the first cut, verify the revised export and its subtitles, and check the replacement upload's status. Shorter clips do not establish clearance. If a regional block's audience impact cannot be established, report that uncertainty and ask how to proceed before making a fallback.
- Pass the selected timing rules into both the renderer and verifier. Check the first cut at normal speed for comprehension and check shot durations in the exported timeline. Override any reused helper that still forces two- or three-second cuts on the first version.
- At every cut, switch to a visibly different shot from a separated source moment that matches the narration. Leave unused source footage between consecutive excerpts and check the exported cut boundaries. For example, a 60-second narrated section about a ten-minute film scene should draw short excerpts from separated moments of that scene, not sixty consecutive seconds disguised as adjacent three-second cuts. Keep the cause and effect understandable, and show each named action when it is narrated; do not insert unrelated footage just to create a gap.
- Add occasional purposeful hard-zoom freezes, with no shake. Preserve natural source colors and exclude all frying effects. Mute all original-film audio in the final export.
- Keep the existing minimum ten-minute duration, 1.10x narrator rate, final centered 1.10x crop and whole-video flip, one narrated export, useful separate subtitles, thumbnails and upload package unless explicitly changed by the user.

## Inputs and output location

- Identify the actual movie from the supplied footage, credits, and available subtitles. Do not rely on a filename alone or confuse similarly titled films.
- Preserve the source media unchanged.
- Create a new, clearly named output subfolder inside the movie's source folder. Do not overwrite a previous edit without instruction.
- Reuse available local tools and models. Ask before incurring new paid service charges.
- Do not edit standing preferences during an ordinary render. When requested, save personal preferences locally or update explicitly selected installed copies/templates. Never publish personal preferences upstream without a separate request and privacy review. Preserve unrelated instructions.

## Duration and pacing: mandatory

- The finished recap must be AT LEAST 10:00 long. Ten minutes is a floor, never a target or upper limit.
- Prioritize clear, relaxed narration and enough time to understand each scene. A 15-, 20-, or 30-minute recap is acceptable when the story needs it.
- Use the required 1.10x narration rate; do not accelerate further, rush cuts, remove necessary context, or compress the ending to fit ten minutes.
- Do not pad the runtime with repetition, dead air, or irrelevant footage. Expand useful explanation and allow purposeful pauses.
- Keep delivery natural at the required 1.10x narration rate, with clear phrasing and breathing pauses. Do not force an identical words-per-minute rate across sentences.
- Keep narration relaxed while covering each idea with relevant noncontinuous clips at the selected pacing. Do not speed up speech to fit a single clip; use additional relevant excerpts. Choose understandable moments rather than cutting mechanically every second.

## Narration and audio speed: mandatory

- Every speech/audio speed adjustment must remain between 0.90x and 1.10x, inclusive, relative to the original generated or recorded audio.
- The cumulative effective speed must also remain within that range. Never stack compliant-looking operations to exceed the limit.
- Full-recap narration must use a cumulative effective speed of 1.10x relative to the unadjusted generated voice. Generate naturally at 1.00x and apply one 1.10x tempo adjustment, or an equivalent single adjustment; never stack beyond 1.10x. This replaces the previous preference for 1.00x or slower narration. Original-film audio is excluded from the exports.
- If narration outlasts a clip, extend the narration window and cover it with more relevant noncontinuous clips, each within its applicable clip limit. Do not force the voice to fit.
- Never trim spoken words or final syllables to meet a timestamp. Measure actual audio lengths and leave natural breathing room.
- Keep voice identity, rate, loudness, and delivery consistent. Use punctuation and deliberate pauses for expression.
- Verify and record any applied speed changes, including synthesis rate and postprocessing. When available, audit generated speech for omitted words and pronunciation problems.
- Use quiet appropriate music below the narrator. Keep music separate from the voice while working, but remove temporary stems after verification unless requested as deliverables.
- Exclude ALL original-film audio from the final export: dialogue, music, ambience, screams and sound effects. Do not insert original-audio breaks or leave silent interludes intended for them. The narrated export contains narration plus the separate music bed. This replaces all earlier original-audio quotas.

## Final deliverables: one narrated video and a lean folder

- Deliver exactly ONE final MP4: `<Movie>-recap-with-narration.mp4`, with finished picture, narration and quiet separate music. No original-film audio.
- Do not generate or retain a no-narration MP4, preview, standalone picture export, alternate resolution or duplicate final video unless explicitly requested.
- Keep only useful final assets: the narrated MP4, narration-TTS.srt, captions-display.srt, youtube-upload.txt (including chapters, optional music credit and thumbnail source notes), and ten thumbnail pictures. Keep project AGENTS.md at the source-project root rather than duplicating it inside the deliverable folder.
- Do not deliver an empty original-audio SRT, original-audio timing file, redundant narration TXT, separate chapter file, audio stems, render scripts, debug logs, contact sheets, intermediate videos or duplicate reports by default. The narration-TTS SRT already preserves the script. Put any necessary brief verification/usage notes in the handoff or clearly separate editing notes inside the upload package.
- Use a clearly scoped temporary work directory during creation. After the final export and useful assets have passed verification, remove task-generated temporary clips, audio, caches and other unnecessary work files. On Windows, verify the resolved absolute cleanup target is inside this task's project directory before using native PowerShell Remove-Item with -LiteralPath. Preserve source media, the project instructions, useful final assets, previous user edits and unrelated files. Do not clean other projects without authorization.
- This lean-output rule applies to full recaps only. Reel deliverables continue to follow the separate Reel template.

- No burned-in captions. Do not add logos, watermarks, branding, decorative title cards, persistent chapter headers or presentation-style text without a request.
- Export editor-compatible MP4: H.264 High, 8-bit yuv420p (4:2:0), constant frame rate and AAC-LC stereo. Explicitly set the pixel format; do not deliver H.264 High 4:4:4. Verify the encoded format as well as successful decoding.
- Final full-recap videos must be exactly 1920 x 1080 (16:9 canvas). Preserve the footage's proportions: apply the established picture crop/zoom and whole-video flip to the active image, then fit it inside the canvas with black letterbox bars above/below when needed. For 1920 x 804 footage, use 138-pixel black bars at both top and bottom. Never stretch the picture or crop it to fill 16:9. These bars are for aspect-ratio preservation, not a separate caption band. Reels and standalone thumbnail rules are unchanged.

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
- Select and inspect exact source in-points, not approximate scene timestamps. Align important reveals/actions to spoken phrase timings, including within a sentence. Audit concrete visual references throughout the edit and correct delayed or mismatched shots before delivery.
- Show the actual action stated by the narration, not merely the same people or a nearby moment. If the narration says an embrace turns into a kiss, the kiss itself must play at that phrase; a frozen hug is not an adequate match. Apply this to every concrete event, including falls, discoveries, attacks, object use and escapes.
- Inspect the progression through each action, not just first/last frames. Map the action's source timestamp to its spoken phrase and show the decisive action within the selected clip before cutting or freezing. Never freeze a lead-in frame so that the narrated event never appears. Choose a better source passage, adjust picture timing or revise inaccurate narration when needed; keep the scene's cause and effect understandable.
- Inspect the actual rendered first and last frames of important shots, including any held frame. A source reverse-angle cut can occur a fraction of a second after the chosen in-point; first look for a relevant moving passage within the applicable limit or another suitable shot. If neither covers the narration, a selective freeze before the reverse cut may keep the named person or object visible. Do not hold a blank transition or an overexposed flash.
- Edit all source clips in their normal, unmirrored orientation, including cuts, freezes, pans, zooms and cropping; retain source colors. Do not selectively flip individual clips during this stage.
- Full recaps require one additional, constant 1.10x centered picture zoom across the entire assembled edit, before the final horizontal flip. Enlarge width and height uniformly to 110% and crop equally from opposing edges back to the original output dimensions. Keep the center fixed, preserve aspect ratio, and do not animate this global zoom or add shake. This is picture magnification, independent of narration speed.
- Apply this global zoom exactly once, identically to the final video, on top of any deliberate per-shot edits. Account for its crop when choosing shots so important faces, objects, and narrated actions remain visible. Audio, duration, subtitle timing, and standalone thumbnail framing are unaffected. Treat it as editorial styling, not copyright protection; it does not prevent claims, blocks, or strikes.
- After all clips are merged and the complete edit is finished, apply ONE horizontal flip to the entire assembled movie picture before letterbox padding. Flip every movie frame, including screens, signs, timers and documents, even when their text becomes reversed. There are no text-readability exceptions for source footage.
- Apply the same final whole-video flip to the final video, preserving identical picture timing, audio, and separate SRT files. Remove any inherited per-clip mirroring before this final flip so that double flipping does not restore some shots to their original orientation.
- Use noncontinuous moving excerpts and occasional end-frame freezes with a pronounced hard zoom. Do not freeze every clip or routinely hold a frame through an entire narration paragraph.
- A freeze is appropriate when narration about a specific person, object or action lasts longer than the useful footage showing it, or when a particular moment benefits from emphasis. Let the useful action play first, choose a clear relevant frame, and hold only as long as needed within the same applicable total clip limit. Cover any remaining narration with another relevant noncontinuous excerpt. Preserve phrase-to-picture alignment and natural narration pacing; do not speed up the voice to avoid a necessary hold.
- Prefer moving footage within the applicable clip limit when a freeze adds nothing. Use freezes selectively for emphasis or to keep a relevant subject visible; never to pad the ten-minute minimum. These edits are styling, not copyright protection.
- For selected freeze frames, use a clear hard zoom toward the relevant person or object, for emphasis on the selected subject. A roughly 1.65x close-up and brief end hold are useful references, not quotas. Keep the subject visible after the final crop; use a stable focal point without shake or oscillation. The moving portion, freeze and zoom together count together as one shot under the selected timing rules.
- Never add shake, jitter, vibration, wobble, random offsets, or repeated back-and-forth movement to freeze frames or other footage. Keep a stable focal point and a continuous smooth motion path; a fully static hold is preferable to unstable movement.
- Prevent rendering-induced jitter as well as intentional shake. Use a rendering method with smooth subpixel interpolation or sufficient oversampling; do not accept visible pixel stepping or alternating crop positions during zooms. Review representative rendered freeze/pan/zoom passages in motion at normal playback speed, including entry and exit. Still-frame contact sheets alone cannot verify motion smoothness. Correct any visible jitter before delivery.
- Preserve the film's source colors and clean image. No added frying effects: noise/grain, RGB separation, pixelation, aggressive sharpening, randomized hue/saturation/contrast shifts or compensating gamma treatments. Retain the established centered 1.10x crop and final whole-video horizontal flip. Never claim these edits prevent copyright claims, blocks or strikes.
- Keep source aspect ratio and important subjects intact. Allow stronger focused zooms while retaining the subject and necessary scene context; avoid indiscriminate heavy cropping and excessive color changes.

## Separate visual-caption SRT: mandatory

- Deliver two useful subtitle files: `<Movie>-narration-TTS.srt` for voice generation and `<Movie>-captions-display.srt` for readable narrator captions.
- Shorten the visual caption cues without changing the narration script, generated audio, delivery rate, or pauses. Never use the short display-caption file as the TTS input.
- Use short readable phrases, generally about 4–9 words per cue and at most two lines, aiming for around 32–42 characters per line. Prefer one line when feasible. Do not show whole long narration sentences as a bulky three-line block.
- Split at natural phrase boundaries, sentence endings, and speaker changes. Preserve every spoken narration word in order; do not join different speakers or unrelated sentences.
- Align display cues to actual spoken words, not merely proportional sentence duration. Avoid overlap, flashing single words, and captions that remain far beyond their spoken phrase.
- SRT carries text and timings, not reliable styling. Recommend bold outlined sans-serif text directly over the footage; do not add black text bands or shrink the picture. Leave the final video free of burned-in captions unless explicitly requested.

## Verification and handoff

- Verify the final MP4 duration is at least 600 seconds and that picture, narration and subtitle timing match.
- Verify the final video is exactly 1920 x 1080 with square pixels, correct source proportions and centered black padding where necessary.
- Verify the constant 1.10x centered zoom covers every frame in the final export, with equal opposing-edge crops and unchanged output dimensions/aspect ratio. Check representative shots and hard-zoom freezes for lost subjects and ensure the global zoom was not applied twice.
- Verify the horizontal flip was applied once to the entire completed picture in the final export, with no per-clip exceptions or double flips. Compare representative final frames, including text-bearing shots and freezes, against the unflipped assembled edit.
- Verify exactly one narrated final video deliverable, no burned-in captions, valid picture/audio streams, successful decoding, and reasonable loudness/peak levels.
- Inspect frames, hard-zoom freezes and transitions, and complete the mandatory agent-owned review before uploading. Correct narration-to-picture mismatches and verify the final corrected export. Use the alternative review below when continuous audiovisual perception is unavailable; disclosure alone without performing those checks is insufficient.
- Review freeze placement and duration across the full edit: each hold should solve a specific timing or emphasis need, rather than being a default applied to every shot. Replace unnecessary holds with suitable moving footage and check that necessary holds end when the narration moves to the next idea.
- Validate SRT numbering, timings, wording preservation, and speed-limit compliance, including the required cumulative 1.10x narration rate. Base the edit and subtitle timings on the measured adjusted narration.
- Provide links to the narrated video, both useful SRT files, upload package and thumbnail options, with actual duration, file size and concise verification notes. Verify that no unnecessary files remain in the final folder.
- Audit every rendered clip: moving footage plus any freeze/zoom must follow the selected timing rules. Inspect source in/out points to confirm successive excerpts are genuinely noncontinuous, rather than adjacent pieces of the same passage. Verify the final mix has no source-film audio.
- Do not upload, publish, dispute claims, or send messages without explicit authorization.

## Thumbnail stills: mandatory for full recaps

- Research recognizable scenes before choosing a thumbnail. Look for specific moments highlighted by the distributor, filmmakers or documented audience edits. Locate the shot in the supplied film and compare nearby frames at phone size for a clear face, expression and story detail. Cite the evidence in editing notes when calling a moment viral.
- Deliver ten distinct, upload-ready source stills named thumbnail-01 through thumbnail-10 in the thumbnails folder. Scout more than ten candidates across the film, then compare them at mobile-feed size. Favor an image that tells the title story on its own: a person facing the threat, a striking action or reveal, or a clue large enough to recognize. Crop deliberately to keep faces, gestures and the key object readable together. Choose ten different compositions and story moments, including a strong spoiler-light option. A dim conversation close-up or tiny distant subject needs a specific visual reason to make the set.
- Use actual source-film frames and deliver upload-ready YouTube thumbnails in exact 16:9 dimensions. Default to 1280x720 pixels for these film-frame exports; use a larger 16:9 size when useful source detail supports it. Crop and, when needed, zoom/reposition around the main subject before resizing. Do not stretch the image or retain cinematic black bars; keep faces and essential action inside the crop.
- Keep each thumbnail below 2 MB for compatibility with mobile uploads. Use optimized PNG, or high-quality JPG if necessary to meet that size; reflect the actual extension in the handoff. Verify dimensions, aspect ratio, file size, image decoding and the final composition for all ten options.
- Keep source orientation and colors for the standalone thumbnails; the final whole-video flip rule applies to the videos. Do not add text, captions, branding, composites, or generated imagery unless requested. This thumbnail sizing rule supersedes the earlier native-resolution/native-aspect-ratio requirement and applies only to full recaps.
- Choose visually clear, compelling moments with readable expressions, an important object, or a distinctive situation. Provide meaningfully different options rather than adjacent frames of the same shot. Prefer frames without motion blur, blinks, transitions, credits, embedded subtitles, or excessive gore.
- Inspect all ten extracted images before delivery. Record their exact source timestamps and short descriptions in the thumbnail notes section of `youtube-upload.txt`; select the strongest three distinct options for the long-form thumbnail A/B test and identify one preferred default. Provide links or inline previews. Do not create a redundant thumbnail-options text file.
- These ten images are supporting deliverables and do not change the one-final-video requirement. This requirement applies only to full recaps, not Reels.

## Mandatory agent-owned review before uploading

- Own the review, corrections and upload decision for every narrated full recap and vertical Short/Reel. Do not ask the user to watch every export or confirm a routine review pass. After the checks below pass and identified issues are fixed, proceed under the existing publishing authorization without another approval request. A user-requested manual review or hold still takes precedence.
- When tools can actually perceive moving picture and audible narration together, review the entire finished export at normal 1.0x player speed, without skipping. This is its intended delivery speed, not undoing the narration's production speed adjustment. Contiguous review sessions are acceptable when coverage is recorded.
- When continuous audiovisual perception is unavailable, perform an agent review using the available tools instead: decode the complete export; verify audio levels, duration, frame counts and subtitle integrity; compare ASR of the finished narration with the complete script and investigate omissions, extra speech and pronunciation concerns; review the entire script for cause and effect and pacing; inspect the rendered shot sequence across the whole timeline with timed captions or phrase anchors. Inspect frames at each concrete narrated action and its surrounding cut, sampling within shots as needed to catch delayed actions or internal source cuts. Use targeted motion/audio review where supported. Contact sheets alone are insufficient for exact action timing. Resolve suspicious ASR results with focused checks rather than accepting hallucinations or blindly trusting a similarity score. These checks authorize proceeding under the user's preference, but are not equivalent to a continuous watch/listen pass.
- Judge whether a first-time viewer can follow who is acting, where the story is, and how each event causes the next. Check spoken references against the actual visible action, including changes within a sentence. Introduce the relevant person, object or context just before or as it is mentioned, and show the named action at its spoken phrase. A shot from the correct scene is insufficient if the action itself happens several seconds later.
- Record each mismatch with the output timestamp, spoken phrase, visible action and correction. Fix narration that gets ahead of the footage by adjusting the source in-point, choosing a better excerpt or moving the cut to the phrase. Where the sentence packs in more events than viewers can follow, rewrite or space the narration naturally and regenerate the affected voice and captions. Do not apply a blanket audio delay, speed up the whole video or add unrelated footage to conceal local timing errors. Preserve each format's existing clip and noncontinuous-edit rules.
- Rerender affected batches when possible, assemble the corrected final export, and recheck subtitles and technical integrity. Review each correction with the preceding and following story beats, then assess the final export using the applicable method above. Repeat until identified timing and comprehension problems are resolved. Fallback edits and replacement uploads require the same review.
- Keep a concise private review record in the project work area: exact export path and SHA-256, actual review method, coverage and sampled timestamps, timecoded issues and their resolution, limitations, and upload-readiness decision. Distinguish a complete audiovisual pass from an agent review using technical checks, ASR and timed frame inspection; do not label the latter as watched/listened or claim continuous coverage from elapsed playback time. Any subsequent picture, narration or timing change invalidates the affected checks and requires review of the new export. The identical narrated vertical file shared by Shorts and Instagram needs one review, not separate platform reviews.
- The agent review is an upload gate, including private or unlisted uploads for platform checks. Lack of continuous audiovisual tooling alone is not a reason to stop or ask for user watch-throughs: finish the alternative checks, record the limitation honestly, then upload if ready. Do not upload with known unresolved synchronization, speech or export defects. Attempt repairs autonomously; ask only for a concrete blocker requiring user action, such as sign-in, missing source material or a publishing decision outside the standing authorization. This review policy does not expand upload destinations or authorize copyright disputes.

## Full recap uploads

### YouTube Studio settings for full videos and Shorts

For every authorized YouTube upload, open Show more. Explicitly select No for paid promotion on unsponsored recaps and No for AI use when the finished edit meets none of the disclosure criteria shown in Studio. If the facts change, answer accurately. Set Video language to English (English (United States) is also fine). Enter relevant film-specific tags as individual tags within the 500-character budget. After saving, verify both radio selections, language and tag chips on each upload separately. The English subtitle track is a separate setting.

- For every authorized long-form YouTube upload, attach the final captions-display.srt as a timed English subtitle track and use Studio's thumbnail-only A/B testing with exactly three thumbnails selected from the ten delivered options. Keep one chosen title identical across the test; do not enable title testing or combined title-and-thumbnail testing. This rule does not apply to Shorts or Instagram Reels.
- Choose the three thumbnails yourself, comparing them at phone size against the same headline. Favor recognizable subjects, a specific story clue and an accurate promise. Use meaningfully different compositions or moments rather than near-identical adjacent frames. Record the three filenames, test order and preferred default in youtube-upload.txt.
- Verify all three thumbnail previews, the thumbnail-only test configuration, saved test status and English subtitle track in Studio. Report whether the test is running or scheduled; do not describe merely uploading three images as an active test. If Studio does not offer the test for that upload, use the preferred default thumbnail, complete the otherwise authorized upload, and report the unavailable feature. Do not wait for a winner or change the title while the test runs unless asked.

## Link the YouTube Short to its full recap

- After both the narrated YouTube Short and its matching full recap are published, edit the Short in YouTube Studio and set its Related video to that full recap. This is part of the authorized paired-upload workflow; do not ask again for permission to link the pair.
- Match the verified film or episode and the current run's uploaded video IDs, not just similar titles. For a batch, link each Short only to its own full recap. If an approved replacement full upload supersedes the first, update the related-video selection to the intended published replacement.
- Save the Short and reopen its details to verify the saved Related video selection points to the correct full video. Record the result with the private publishing status and report any failure or unavailable feature; do not claim the link is set merely because the picker was opened.
- If either upload is pending, blocked from publication, or absent in a single-format run, leave the link pending rather than selecting an unrelated or older video. Resume after the matching full recap is published. Do not change account eligibility settings to unlock the feature without authorization. This rule applies to YouTube Shorts only, not Instagram Reels.

## YouTube upload package template

Always provide and save `youtube-upload.txt` containing:

1. Write one recommended YouTube headline and three alternatives under 100 characters each. Pitch the strangest true part of the movie the way you would tell a friend who has never heard of it. Use the person's role or relationship, a concrete action, and the detail that makes their predicament worth clicking. Clickbait and playful exaggeration are welcome when the events, scale, and stakes hold up on screen. Prefer one flowing headline in everyday language. Skip vague teases, stacked dramatic fragments, and automatic film-name or "Movie Recap" suffixes. Give each alternative a different story angle. Read each aloud and check that a stranger can tell who did what and why it matters. When the thumbnail shows a relationship, try saying the surprising thing one person wants from the other in one conversational sentence. Leave the reason for viewers to discover.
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

## Part B — Short recap for Instagram Reels

Only this part governs the Reel. Full-only duration, speed, clip ceiling, whole-picture zoom/flip and canvas rules do not apply.

## Hard duration and story structure
- EVERY final video must be at least 45.000 seconds and at most 75.000 seconds, inclusive, including all pauses, audio tails, transitions and closing frames. Aim for 45.5–74.5 seconds to leave encoding margin. This is a runtime requirement, separate from TTS playback speed.
- Write a concise recap that establishes the protagonist, situation, threat and escalation, then stops at the beginning of the climax.
- Do not show or narrate the climax's outcome, resolution, final defeat, survival outcome or ending.
- Open immediately with a concrete, accurate hook from the film. Avoid generic scene-setting and misleading invented stakes.
- Build curiosity through a specific unresolved decision or danger. A genuine prediction question is welcome. Do not promise a second part when none is planned.
- Use few character names and plain, natural sentences. Remove secondary plots rather than packing the entire film into rushed narration.

## Voice and timing
- Use the user's selected consistent voice when provided. Otherwise use the established local narrator, Kokoro am_michael, without asking again. Disclose it as a local voice, not an exact Instagram-provided voice. If that voice is unavailable, report the missing dependency and ask only if a materially different substitute is needed.
- Generate and measure narration BEFORE final picture editing.
- TTS may be accelerated to 1.20x or 1.30x when useful. Maximum cumulative effective speed is 1.30x; record synthesis and postprocessing rates and never stack beyond the cap.
- Retain natural punctuation and brief breathing pauses. Never cut words or final syllables to meet the limit.
- Favor a slightly calmer delivery and an enjoyable watch over maximum information density. Speed increases are optional, not a target. Shorten the script and remove secondary details before accelerating speech or adding rapid cuts; use the available 45–75-second window for clear phrasing and breathing room.
- Adjust the script and edit to fit the 45–75-second runtime. If too short, add useful setup or escalation before the climax, not filler or dead air. If too long, tighten the script without revealing the resolution. Keep the existing 1.30x maximum cumulative TTS speed.
- Keep narration clear above quiet music. Original-film audio moments are optional; no long-form ten-break quota applies.

## Picture
- Render both short mixes on the same 1080 × 1920 black canvas for Instagram Reels and YouTube Shorts. Fill a central picture window roughly 1080 × 800, preserving proportions. Reframe each shot horizontally around the face, action or clue. Widen the framing when two subjects need to read together.
- Default to original orientation and source colors. No mandatory horizontal flip or color grade.
- Match every concrete spoken reference to the relevant shot at the phrase or slightly before it, including within-sentence changes.
- Inspect exact source in-points and rendered shot boundaries. Avoid delayed reveals, blank frames, unrelated reverse angles and accidental spoilers.
- Prefer purposeful moving footage. Optional smooth holds/pans/zooms must not shake, wobble or jitter.
- Minimize end-frame freezes. Let relevant source footage continue naturally for most of each shot; do not routinely play a fraction of a second and freeze the remainder of a narration segment. Use a brief freeze only when it serves a specific emphasis or transition, and avoid repeated freezes across consecutive shots.
- Slow the visual pace slightly. Let viewers recognize the setting, follow the action and digest each idea before changing scenes. Generally favor several seconds of continuous, relevant footage (often about 3–6 seconds, longer when useful), without enforcing a fixed shot length. Avoid habitual one-second cuts or rapid jumps between locations; brief cuts should be motivated by a specific action or reveal.
- Choose source passages that remain relevant for the intended hold, including any cuts already inside the film. If a passage becomes unrelated or blurry, find a better continuous passage rather than routinely solving it with a long freeze. Preserve precise phrase-to-picture matching by simplifying narration and choosing shots that cover the whole idea; do not delay a required reveal to slow the cut rate.
- Burn one selected hook into the upper black area and the word-aligned display captions into the lower black area. Use centered bold white sans-serif type, short balanced lines and generous margins. Check a phone-size preview including the longest cue, cuts and shots with off-center subjects. The silent-narration mix keeps the identical captioned picture.

## Deliverables and verification
- Deliver exactly two final MP4s: with narration, and identical picture/timing without narration. Retain music and selected original audio in the latter.
- Keep intermediate videos inside _work.
- Supply narration.txt, natural-phrase narration-TTS.srt and compact captions-display.srt. Preserve every narration word in both SRTs.
- Align display captions to spoken words, split at natural phrases, use at most two short lines, avoid word-by-word flashing.
- Verify both final media durations satisfy 45.000 <= duration <= 75.000 seconds, their pictures/timing match, all streams decode, sound has headroom, and SRT timestamps are sequential with no overlap.
- Verify the final shot and final narrated line stop before the climax's outcome or resolution.
- Complete the mandatory agent-owned review of the narrated vertical export before uploading, using the alternative checks above when continuous audiovisual perception is unavailable. Check that footage mostly keeps moving, freezes are brief and occasional, and scene changes allow comprehension. Inspect internal source cuts as well as edit boundaries. Correct narration that precedes its relevant footage and revise rushed sequences; runtime compliance alone does not establish an enjoyable pace. Handle review and corrections yourself, then proceed under existing upload authorization without requesting a user watch-through.
- Report runtime, voice/rate, relevant limitations, and file links. If replacing narration using the no-narration export, recheck duration and alignment.
- Reuse local tools; ask before paid services. Do not upload or publish without authorization.

## Instagram description and on-screen hook
- Include instagram-copy.txt with every Reel delivery.
- Begin the copy-ready post caption with the film title and verified year, for example: "🎬 Colony (2026)". Follow it with a fuller story description in two or three natural paragraphs, roughly 120–200 words when useful.
- Use specific plot context, character motivations, escalating danger and an unresolved dilemma. Avoid generic promotional filler.
- Preserve the Reel's spoiler cutoff in the description too: no climax outcome, resolution or ending. Do not reveal additional late twists just to lengthen it.
- Include a short relevant hashtag line and an optional genuine discussion question.
- Choose the hook yourself. Pitch one strange thing that actually happens in the edit in words someone would say to a friend. Prefer a concrete action, object or question. Read it aloud. Include the exact chosen hook in instagram-copy.txt.
- Hooks should be specific, accurate and intriguing, like the headline above the footage in the examples. Avoid generic "you won't believe" copy, invented stakes, ending spoilers or false part-two promises.
- Keep the hook visible across the edit. Use one to three balanced lines and keep platform controls clear of the text.
- Keep the hook separate from the narration and subtitle text. Deliver both editable SRTs alongside the finished captioned videos.

## Installation and invocation reference

The installed skill folder must be named `movie-recap` and contain `SKILL.md`. No logo asset is bundled or required. In the GitHub source repository, `README.md` explains setup and `install.py` installs this file into that folder.
- Claude Code personal installation: `~/.claude/skills/movie-recap/`; project installation: `<project>/.claude/skills/movie-recap/`. Invoke `/movie-recap Lucky`.
- Codex personal installation: `~/.agents/skills/movie-recap/`; project installation: `<project>/.agents/skills/movie-recap/`. Invoke `$movie-recap Lucky`, or select the skill in the picker. A custom slash command is not registered in Codex simply by naming a skill.
- Open the folder containing the source film as the project, or pass its explicit path. Reopen the session if the installed skill does not appear. Local filesystem installation does not automatically install it into Claude's cloud/Cowork environments.
- Copy the whole folder or extract its ZIP to move it to another machine. Models and runtimes are not included in the ZIP; run the repository installer to download and verify them on that machine. Changes to an installed copy do not automatically update another copy.

Host syntax references: https://code.claude.com/docs/en/skills and https://learn.chatgpt.com/docs/build-skills

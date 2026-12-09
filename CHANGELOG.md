# Changelog

## 2.1.1

- Fix a renderer bug that lost one frame on some shots cut from 24 fps footage, which let the picture drift up to 0.2 s behind the narration and captions. Shots now read slightly past their end and are limited by frame count; dissolves snap to whole frames. The renderer compares the export with the manifest's planned frame count, reports `frames_expected` and `frames_actual`, and exits with code 3 on a mismatch.
- Add `scripts/check_short.py`, a one-command technical review for a finished Short: decode, spec, loudness, frame count, hard-cut positions, caption rules and an optional narration-versus-script transcription check, with a review record and SHA-256.
- Shorten the Short workflow without cutting a check: a claims table against the film's timeline before synthesis, subtitle-cue break edges for non-English audio, whole-frame timelines, resynthesizing only changed blocks, and caption cues that never end on a function word.

## 2.1.0

- Full recaps are now cut sentence by sentence: every named person, object and action is on screen as it is said. Adds `references/sync-editing.md` and `scripts/beat_sheet.py` (contact sheets, beat specs, pre-render checks, per-sentence QA and black-stretch detection).
- New storytelling rules: explain how things work, present tense, role labels instead of many names, a small problem every 90-120 seconds, and no narrated action the film does not show.
- Cleaner picture by default: native, unflipped and uncropped, with no routine freeze zooms. Adds brief character nameplates, a film title in the letterbox bar and 2.5-3.5 second median pacing.
- Optional paid ElevenLabs narrator (`scripts/synth_elevenlabs.py`) with a cost preview and explicit approval. Kokoro stays the default.
- Source subtitles are checked and retimed against the actual cut (`references/source-subtitles.md`, `scripts/retime_source_srt.py`).

## 2.0.0

- Research successful long-form recaps of the same film and draft three original, conversational titles. Pick the title that best fits the opening and thumbnail, save the other two for later, and keep the title fixed during the three-thumbnail test.
- Replace the short vertical preview and its second audio mix with one narrated square drama Short. The package includes the story and caption workflow, a GPU-first picture renderer with CPU fallback, an editable ASS file and upload copy for both short-form destinations.
- Add Edge TTS support for the Short narrator. The full recap retains its separate narration, subtitle tracks and thumbnail package. Publishing remains a separate opt-in.

## 1.3.0

- Require agent-owned review of every final narrated export before uploading, including normal-speed audiovisual review when supported and a documented alternative covering complete decoding, ASR, script comprehension and timed scene inspection otherwise. Fix narration that gets ahead of the footage and recheck corrected exports; routine review is not delegated to the user.
- Link each published YouTube Short to its matching full recap with Related video, verify the saved selection and keep upload records private.

- Use exactly three distinct thumbnails in a thumbnail-only A/B test for authorized long-form YouTube uploads, keeping the title fixed and verifying the saved test status. Use the preferred default if testing is unavailable.
- Preserve the original edit when Studio reports a regional block affecting strictly less than 10% of the overall audience. Ask when audience impact is unavailable; do not infer it from country counts.
- Keep public onboarding, private publishing opt-in and account-data exclusions intact.

## 1.2.0

- Add first-install guidance for people who paste the repository URL into their coding agent.
- Show pinned dependencies, model downloads, destinations and setup requirements before asking installation permission. Noninteractive installs require an explicit consent flag.
- Ask separately about automatic YouTube publishing, with local output as the default. Add a browser sign-in handoff, channel/visibility confirmation and private settings. Existing private preferences survive updates.
- Update the editorial workflow: conversational scripts and titles, calmer roughly four-second full-recap shots, ten thumbnail choices and a selected thumbnail, vertical captioned Reels/Shorts, and English YouTube subtitles and metadata.
- Keep personal account details, branding, credentials, runtime paths and production data out of public packages. Instagram remains a separate opt-in.
- Add consent, pending-connection and preference-preservation tests. The runtime downloads and media smoke checks are unchanged.

## 1.1.0

- Add reusable job scheduling, bounded overlapping work and fresh-content requirements.

## 1.0.0

- Initial skill, isolated runtime installer and local narration/model setup.

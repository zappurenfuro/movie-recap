# Source dialogue subtitles

Use this for the movie timeline before writing either recap. One verified source file serves both formats in the same run.

## Find the dialogue

1. Inspect embedded subtitle streams and nearby sidecars first. Check language, dialogue coverage and the audio track actually used. A forced-only translation, commentary track or captions for a different dub can leave most dialogue unaccounted for. Use a readable matching track or sidecar when available.
2. If there is no usable local dialogue file, **search for and download one**. Look for captions from the distributor or a subtitle catalog. Search with the verified title, year or season/episode, language, edition and release/runtime clues. Use the provider’s download button or an already configured client. Save the subtitle in the private work folder. For a ZIP, extract just the chosen subtitle. Parse the file to confirm it contains timed dialogue spanning the spoken scenes. Use public release metadata for the search and keep the source video and audio local.
3. A translation can help with story analysis. For a Short that quotes an actor, verify the line or its translation against the selected audio and its exact boundaries. On a Short-only run, concentrate timing checks and any transcription on the sequence used.

## Check and repair the timing

- Compare identifiable spoken lines near the start, middle and end of the portion being used against the local audio. Avoid logos, silence and music. Record both the subtitle timestamp and the actual time the line starts. Brief listening or short local ASR samples in the spoken language are sufficient for this check. Translate the meaning when needed; word-for-word text matching across languages is unreliable.
- If the cues already line up, use them as supplied. If every checked line is early or late by the same amount, apply one offset. If the delay grows or shrinks steadily, use two well-separated matching lines to correct clock drift. A changed edit with extra or missing scenes needs a better release match or local transcription of the affected passages. A single stretch across an inserted scene makes the surrounding cues unreliable.
- For a text SRT, use [the bundled retimer](../scripts/retime_source_srt.py). Use a new output path. Each anchor is **subtitle seconds first, then actual video seconds**. If a subtitle line starts at 120.0 seconds and the actor says it at 122.4 seconds, run:

  ```text
  python scripts/retime_source_srt.py source.srt aligned.srt --anchor 120.0 122.4
  ```

  For uniform drift, add a second measured `--anchor SUB_SECONDS VIDEO_SECONDS`. Pass `--duration VIDEO_SECONDS` to bound the result to the media. After any correction, check additional spoken lines that were not used to fit it, including on both sides of a suspected edit and at every dialogue clip chosen for the Short. Use only the coverage that passes.
- If the search fails or matching remains unreliable, transcribe the missing portions locally with the source-language Whisper model. Use whole-film ASR when the full recap needs dialogue across the film and no reliable coverage survives. Keep a short work note with the source, language/edition, timing correction and checked landmarks.

Keep cue text on disk. Pull timestamped passages as needed and make a compact scene map for the script. Always verify visible actions against footage. Build the published SRT/ASS from the finished recap audio and edit timeline; the source subtitles are working material.

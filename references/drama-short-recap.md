# Square drama Short

Use one scene or closely connected sequence from the verified film or episode. Deliver one narrated 1:1 edit for the requested short-form destinations. The normal canvas is 1080 × 1080 at 30 or 60 fps. Keep the finished duration between 120 and 179 seconds, including dissolves and the closing frame. A 145–165 second cut usually leaves room for reactions and dialogue.

## Choose the sequence and write it

Find a conflict the viewer can understand in the first few seconds. Look for a concrete action that seems out of place, a choice someone has to make, or a rule with a visible consequence. Follow two or three central people through the setup, escalation, decision and payoff. Start with the actual moment under discussion. Establish who wants what, let the turn land and end once the opening question has an answer. A secondary plot or an extended introduction can usually go.

Before synthesizing anything, make a claims table: one row per concrete claim in the script (who, what, when, in which order) with the source cue or timestamp that proves it. Check order and timing against the film's own timeline, such as exam sections, breaks, clocks and on-screen cards, not against memory. A claim with no row gets rewritten. This is the cheapest place to catch a wrong "when", because a wrong claim found after rendering costs a new voice, caption pass and render.

Write a fresh script from the source footage. Use natural transitions and names or roles that are easy to follow. Read the entire script aloud from a first-time viewer’s perspective. If the reason for a decision is missing, supply it before moving on. Check the timing and pronunciation of names and numbers before locking the edit.

## Build the audio timeline

Use Microsoft Edge TTS `en-US-GuyNeural` at a native rate of +10% to +12% by default. The `edge-tts` client sends the authored narration text to Microsoft’s online service. Honor a user’s local-only choice and agree on an alternative voice if needed. Synthesize natural sentences or paragraphs and leave breathing space. Roughly 185–210 words per minute during active speech is a starting point. Cut secondary details if a listener needs more time.

Reserve two to five short original-dialogue breaks at moments where hearing the actor matters. When the source audio is not English, do not trust English speech recognition on it: it invents words. Take each dialogue break's edges from the subtitle cue times, then confirm them with a short RMS check around each cut so a break never starts mid-word or runs into the next line. Quote translations faithfully. Leave room for the reaction to a spoken line. Choose a suitable music bed and keep it comfortably below speech. Align narration with word timestamps and check difficult phrases against the generated audio. Create a narration stem with silence during the dialogue breaks. Place the measured narration, dialogue, music and picture on one timeline, accounting for overlap at dissolves. Give every shot and dissolve a whole number of frames before you build the timeline; the renderer snaps to frames and the checker compares the export with that plan. Keep one shot list file and synthesize all narration blocks in one pass. After a wording fix, resynthesize only the changed blocks and rebuild; unchanged voice, alignment and shots are still valid.

## Cut and caption the picture

Reframe each shot around the speaking face, action or clue. Let movement finish and use a hard cut for a quick exchange or a short dissolve (about a quarter of a second) between scenes. Check what remains visible after the square crop. Show an object or action as it is named. Add local blur only for a specific editorial need.

Use bold white lower-third captions with a black outline, directly on the picture. At 1080 square, start with a 46–50 px bold sans-serif font, bottom-center alignment and a 229 px bottom margin. Write one or two short lines per cue of about 3-8 words, split at sentence endings, commas and speaker changes, and never end a cue on an article, preposition, conjunction or auxiliary ("under the", "will"): move that word to the next cue. Cues never overlap. Quoted film dialogue may run longer so the line stays whole, and put quoted original dialogue in double quotation marks. Keep the subtitles clear of the speaker's face and platform controls.

## Render and verify

Use [the bundled renderer](../scripts/render_drama_short.py). Its opening docstring documents the manifest fields. Use absolute media paths. Set `vo_audio` to the measured narration stem and `bgm_audio` to the chosen bed. Supply ordered `shots` with source times, durations, framing, incoming transitions and `keep_orig_audio` on the selected dialogue/SFX passages. Supply a nonempty `captions` array with final start, end and text values for narration and dialogue. Create the output directory first.

```text
<runtime-python> <skill-folder>/scripts/render_drama_short.py --manifest <work>/timeline.json --output <output>/<Title>-drama-short.mp4 --ass-out <output>/<Title>-captions.ass
```

The renderer probes hardware H.264 encoding and falls back to software when needed. Verify the finished H.264 High/yuv420p picture, square pixels, constant frame rate, 48 kHz stereo AAC, headroom and complete decoding. Target –16 to –21 LUFS and a true peak at or below –1.5 dBTP. Run [the checker](../scripts/check_short.py) on every candidate export; it decodes the file, checks the spec, loudness, frame count against the plan, hard-cut positions, captions and, with `--asr --script`, the narration against the script, and it writes the review record with the SHA-256. It does not replace looking at the frames at each narrated action, listening to the dialogue breaks against the source audio, or the parent skill's review. The renderer also fails with exit code 3 when the export's frame count does not match the plan.

Compare the rendered captions with the script and the quoted audio. Inspect transitions, active faces and the ending at normal playback speed, and complete the review required by the parent skill before posting.

To iterate quickly without lowering the export, fix the script and shot list first, then render once. Use contact sheets of the changed range, not whole-film sheets, and render the full export only after those pass; the full render is the only one that is checked, reviewed and published. Never publish from a proxy or partial render.

Deliver the MP4, editable ASS, final narration/dialogue script and `upload-copy.txt`. Write separate YouTube Shorts and Instagram sections using the correct movie or episode, a readable account of this sequence, relevant hashtags and actual music attribution. Keep exact frame/voice verification and any platform-specific publishing decisions in private working notes.

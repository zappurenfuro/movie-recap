# Square drama Short

Use one scene or closely connected sequence from the verified film or episode. Deliver one narrated 1:1 edit for the requested short-form destinations. The normal canvas is 1080 × 1080 at 30 or 60 fps. Keep the finished duration between 120 and 179 seconds, including dissolves and the closing frame. A 145–165 second cut usually leaves room for reactions and dialogue.

## Choose the sequence and write it

Find a conflict the viewer can understand in the first few seconds. Look for a concrete action that seems out of place, a choice someone has to make, or a rule with a visible consequence. Follow two or three central people through the setup, escalation, decision and payoff. Start with the actual moment under discussion. Establish who wants what, let the turn land and end once the opening question has an answer. A secondary plot or an extended introduction can usually go.

Write a fresh script from the source footage. Use natural transitions and names or roles that are easy to follow. Read the entire script aloud from a first-time viewer’s perspective. If the reason for a decision is missing, supply it before moving on. Check the timing and pronunciation of names and numbers before locking the edit.

## Build the audio timeline

Use Microsoft Edge TTS `en-US-GuyNeural` at a native rate of +10% to +12% by default. The `edge-tts` client sends the authored narration text to Microsoft’s online service. Honor a user’s local-only choice and agree on an alternative voice if needed. Synthesize natural sentences or paragraphs and leave breathing space. Roughly 185–210 words per minute during active speech is a starting point. Cut secondary details if a listener needs more time.

Reserve two to five short original-dialogue breaks at moments where hearing the actor matters. Quote translations faithfully. Leave room for the reaction to a spoken line. Choose a suitable music bed and keep it comfortably below speech. Align narration with word timestamps and check difficult phrases against the generated audio. Create a narration stem with silence during the dialogue breaks. Place the measured narration, dialogue, music and picture on one timeline, accounting for overlap at dissolves.

## Cut and caption the picture

Reframe each shot around the speaking face, action or clue. Let movement finish and use a hard cut for a quick exchange or a short dissolve (about a quarter of a second) between scenes. Check what remains visible after the square crop. Show an object or action as it is named. Add local blur only for a specific editorial need.

Use bold white lower-third captions with a black outline, directly on the picture. At 1080 square, start with a 46–50 px bold sans-serif font, bottom-center alignment and a 229 px bottom margin. Write one or two short lines per cue, split at sentence endings and speaker changes, and put quoted original dialogue in double quotation marks. Keep the subtitles clear of the speaker's face and platform controls.

## Render and verify

Use [the bundled renderer](../scripts/render_drama_short.py). Its opening docstring documents the manifest fields. Use absolute media paths. Set `vo_audio` to the measured narration stem and `bgm_audio` to the chosen bed. Supply ordered `shots` with source times, durations, framing, incoming transitions and `keep_orig_audio` on the selected dialogue/SFX passages. Supply a nonempty `captions` array with final start, end and text values for narration and dialogue. Create the output directory first.

```text
<runtime-python> <skill-folder>/scripts/render_drama_short.py --manifest <work>/timeline.json --output <output>/<Title>-drama-short.mp4 --ass-out <output>/<Title>-captions.ass
```

The renderer probes hardware H.264 encoding and falls back to software when needed. Verify the finished H.264 High/yuv420p picture, square pixels, constant frame rate, 48 kHz stereo AAC, headroom and complete decoding. Target –16 to –21 LUFS and a true peak at or below –1.5 dBTP. Compare the rendered captions with the script and the quoted audio. Inspect transitions, active faces and the ending at normal playback speed, and complete the review required by the parent skill before posting.

Deliver the MP4, editable ASS, final narration/dialogue script and `upload-copy.txt`. Write separate YouTube Shorts and Instagram sections using the correct movie or episode, a readable account of this sequence, relevant hashtags and actual music attribution. Keep exact frame/voice verification and any platform-specific publishing decisions in private working notes.

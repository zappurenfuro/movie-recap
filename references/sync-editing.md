# Sentence-level picture sync (full recaps)

The goal: whatever the narrator names is on screen while it is being said. Viewers follow the story with their eyes, so this matters as much as the script.

## 1. Before any narration is synthesized

- Watch the film through contact sheets and write the script from what is on screen.
- For every concrete action or object in the script (someone raises a hand, pushes money back, writes on an eraser), find its source timestamp. If the film does not show it, rewrite the line. Finding this after paid narration is expensive.
- Check names, objects and cause and effect against the frames, not only the subtitles.

## 2. Beat specs

Work folder: `sync.json`, the narration word alignment, `specs/<paragraph id>.txt`. Run `scripts/beat_sheet.py` (its header documents `sync.json` and every command) from that folder.

One line per shot:

```text
<cue> <source seconds> | <what the frame shows>
eraser   612.5  | close-up: she writes the answers on the eraser
slides   618.0  | her shoe slides the eraser across the floor
@131.4:foot 621.3 | his foot stops it
NAMEPLATE ANNA 12.5
```

The cue is a spoken word; the shot starts 0.25 s before it and ends where the next one starts. `word#2` is the second occurrence, `@time[:word]` sets the start by hand.

- `cuts` once, to detect the film's camera cuts.
- `words <id>` for word times, `shots A B name` to see every camera shot in a range, `sheet A B 0.5 name` to pin an action.
- Never spread shots evenly across a source window or generate them by formula.
- For long films, split the paragraphs between parallel subagents with this file as their shared brief.

## 3. What each shot must satisfy

- Show the person the sentence is about. Check this explicitly in scenes with two similar characters or parallel actions.
- Show the named object or action no later than its word.
- One continuous camera shot. 1.5–6 s; usually 2.5–3.5 s. Hold past 4.5 s only for an action that has to be read.
- Never reuse footage. Two clips from one camera shot count as a repeat even if their time ranges differ.
- For abstract sentences, use a reaction of the person being discussed, from the same scene.
- Keep story order unless the narration itself flashes back.

`build` then `check`. Fix every `FAIL`, or keep it on purpose (an action that reads better across a film cut) and record why in the review record. Inspect every `LOOK`. `check` writes `edit_manifest.json` with frame-exact `f0`/`nf` for the renderer, so cuts do not drift over a long timeline. Render picture in batches from it, so a fix re-renders only its batch, and stream-copy the finished audio.

## 4. Review the finished export

`qa` writes one sheet per paragraph: the exported frame at each cue word beside the sentence. Read every sheet. It also lists black stretches. After a fix, re-render, rerun `check` and `qa` for the affected paragraphs, and record the new export hash.

Report any line the footage still cannot support, with its timestamp, instead of calling the sync perfect.

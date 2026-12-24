---
name: pocketmmd
description: Generates MMD (MikuMikuDance) dance videos with sound, vertical 9:16 by default or any aspect ratio (16:9, 1:1, 4:5) and length asked for, from a PMX model, a song and a real VMD dance motion, rendered entirely in the workspace with three.js and ffmpeg. Handles music sync, IK and physics, toon shading, an original stage and camera plan designed for each song, lip-sync, blinks, eye contact and quality checks. Use whenever someone wants an MMD video, MMD Short, Reel or TikTok, a character dancing to a song, a PMX or VMD file rendered, or uploads .pmx, .vmd or MMD zip files, even if they only say "make her dance to this". Also finds the song's existing motion online and links the creator's download page.
---

# PocketMMD

Model + song + real dance motion in, MP4 with sound out (vertical unless they ask for another shape). The person may be on a phone with no PC, so do all the work here and never hand them editing steps.

## Inputs

| Input | Needed? | If missing |
|---|---|---|
| Model .zip (.pmx + textures + readme) | Required | Ask for it |
| Song (mp3, wav, m4a) | Required | Ask for it |
| Dance motion .vmd | Required | Find it with them (step 2) |
| Camera style | Optional | Design beat-synced shots in `PROJ/config.json`, planned from this dance |
| Backdrop or look | Optional | Design an original stage in `PROJ/web/stage.js`, matched to the character and song |
| Aspect ratio | Optional | 9:16 vertical (Shorts, Reels, TikTok). Others: 16:9 (YouTube), 1:1, 4:5 (feed posts), any `W:H`. Set with `sync.py --ratio` |
| Duration | Optional | Up to 30 s from the start of the dance. Set with `sync.py --length SEC` (or `full`), or pick the part with `--section A B` |

Ask about ratio and duration only if their message leaves the use unclear; "a Short" or "a Reel" already means 9:16. Longer videos render proportionally longer (about 2 s per frame at 1080 on the short side), so give the time estimate before a long one. The length can never be more than the motion (step 3).

Camera .vmd files can't be loaded by these scripts yet. If someone sends one, say so, and use its cut times and mood as the brief for your own shots.

The dance must be an existing motion made for this song. Hand-made or generated dancing looks stiff next to it, so if no motion exists, say so and ask for another song. Don't substitute.

## The scripts are a starting point

The scripts do the steps that have one right answer, and do them reliably: unpacking, file checks, music sync, rendering and the final checks (`unpack.py`, `unrar.mjs`, `check_files.py`, `sync.py`, `render.mjs`, `finish.py`, `sheet.py`). Use those as they are.

Everything creative is a default you may replace for this project whenever the model or idea needs it. Put a file with the same name in `PROJ/web/` and it is used instead: `stage.js` (the set), `look.js` (her shading and outlines), `cam.js` (the camera), `face.js` (expressions), even `bake.html` (physics) or `main.js` (the renderer). For a step of your own after the bake, such as your own hair simulation, write `PROJ/after_bake.py`. Contracts are in `references/custom.md`.

Reach for this when the built-in part holds the idea back, not by habit: a model whose textures don't suit the built-in toon shader, a camera move the shot format can't express, physics that needs a different approach. Replace the smallest part that does the job, keep the checks, and still send the test clip before the full render.

## 1. Set up and check the files

```bash
bash SKILL/scripts/setup.sh                       # three.js 0.160.0, puppeteer-core, Python libraries
mkdir -p PROJ/model && python3 -I SKILL/scripts/unpack.py model.zip PROJ/model
node SKILL/scripts/unrar.mjs motion.rar PROJ/motion   # for .rar files
python3 SKILL/scripts/check_files.py PROJ PROJ/model/.../X.pmx PROJ/motion/X.vmd
```

`SKILL` is this folder, `PROJ` a new empty folder. If setup reports something blocked, tell the person what was blocked and ask; don't work around it.

Read every readme and the model comment that `check_files.py` prints. Tell the person the rules on video use, editing, commercial use, AI and credits. Stop if they forbid this use.

`check_files.py` writes `PROJ/config.json` and guesses each material's `kind` (body, face, hair, eye). Correct wrong guesses there, since `kind` decides the shading. A long list of missing moving bones means the motion won't fit this model.

**Name the song.** Read the file name and tags (`ffprobe -show_entries format_tags`). If that leaves doubt, ask for the title and artist. A wrong guess wastes the motion search.

## 2. Find the motion

Skip this if they attached one. Otherwise search the web for `SONG ARTIST MMD motion DL`, `SONG vmd`, `SONG モーション配布`, `SONG 动作配布`. Creators post on YouTube (link in the description), DeviantArt, BowlRoll, BOOTH, Ko-fi, Patreon, Fanbox and Bilibili.

Offer up to three, free ones first. For each give the creator's own page, the creator, free or paid, length, rules and any password hint, and write "not confirmed" for whatever the page didn't show. Link a matching camera or stage too if there is one. Say exactly which file to download, then wait for the upload.

Link only original creators. Re-upload sites break the creators' rules, and download pages usually need the person's own click or login.

## 3. Sync to the music

```bash
python3 SKILL/scripts/sync.py PROJ song.mp3 --pack-audio PROJ/motion/pack.wav   # motion came with audio: exact match
python3 SKILL/scripts/sync.py PROJ song.mp3 --start 0 --section 45 70           # full-song dance: choose 15-30 s of it
python3 SKILL/scripts/sync.py PROJ song.mp3 --length 20 --ratio 16:9            # asked-for length and shape
```

**Ratio and duration.** `--ratio W:H` saves `"ratio"` in `config.json` (default `9:16`). Renders keep 1080 px on the short side, so 16:9 is 1920x1080, 1:1 is 1080x1080 and 4:5 is 1080x1350. You can also edit `"ratio"` directly. Changing it needs no new sync: rebuild (`build.mjs`) to refresh the framing report, then look again, since a wide frame shows much more of the stage at the sides. `--length SEC` sets how long the video is, starting at 0:00 of the motion (default 30, `full` for the whole dance). To start somewhere else, use `--section A B` instead.

`--pack-audio` is by far the most reliable, so use it whenever the motion includes a wav or mp3. Without it, a full-song dance normally starts at 0:00 of the original track, which the test clip has to confirm. If the lips are in a separate file, add `--lips lips.vmd`. If the reported drop is wrong, set `--drop BEAT`.

This writes the clip, beat grid, mouth data, shot list, blinks and palette. Running it again replaces the shots, blinks, winks and palette, so tune those afterwards.

The video can only be as long as the motion. When someone asks for 30 s and the dance is 21 s, `sync.py` prints a `!!` line. Tell them rather than looping moves.

## 4. Build and look

```bash
node SKILL/scripts/build.mjs PROJ           # dance + IK + physics, chain repair, eye contact, framing report
node SKILL/scripts/render.mjs PROJ sheet
python3 SKILL/scripts/sheet.py PROJ/out/sheet PROJ/out/contact.jpg 10
```

Open the contact sheet and actually look at it, then at full-size stills of tight shots and hands near the face (`render.mjs PROJ stills 45,320`). Check for wrong colours, transparent or white parts, clipping, face or feet out of frame, and hair or ribbons in odd places. Fix by editing `config.json`: read `references/config.md` for shots, palette, materials and eye contact, and `references/troubleshooting.md` when something looks wrong. If the shading itself doesn't suit the model, write `PROJ/web/look.js` (`references/custom.md`). Get this basic version right first, then design.

### Design it: a new idea every time

The built-in neon hearts and automatic shots exist so the pipeline runs on the first try. They are a fallback, not the result. When the person gave no backdrop, camera or look, two people with two songs should get two clearly different videos, so make real choices here. `build.mjs` prints `TO DO` lines until you have.

**If they did specify something** (a motif, palette, place, vibe, camera style), follow it exactly, design only what they left open, and set `"look": "given"` in `config.json` if they asked for the built-in look.

1. **Find the idea.** From the character (outfit colours, role, world), the song (meaning, tempo, era) and the dance (`python3 SKILL/scripts/moves.py PROJ`), write down three different one-line concepts, each naming a place, a light and a moment. Drop the one that would suit any song, and drop neon arches, purple-pink clubs and floating hearts unless the song truly calls for them, because that is where everyone lands by default. Pick the most specific. Save it as `"concept"` in `config.json` and tell the person in one line.
2. **Build the stage.** Write `PROJ/web/stage.js` following `references/stage.md`: structure with depth, a lighting idea, a floor treatment, particles or props, and one signature moment on the drop. Set `palette` and rim light from the concept. Take the main colours from what contrasts with her outfit, and keep the backdrop darker than she is (under about .85 brightness, usually well under), so she stays the focus. Invent it; don't rebuild a known game, film or concert stage.
3. **Direct the camera.** Rewrite `shots` around what `moves.py` shows (or write `PROJ/web/cam.js` when the shot format can't express the idea): wide for kicks, turns and travel, tight for quiet beats, a yaw where the face is clear, the drop on its biggest move even if that is a beat after the hit, and the last shot facing her final pose. Give the edit one habit of its own (slow orbits, hard punch-ins, low heroic angles, long takes with a sudden burst). Cut length should follow the song: 2 beats when it drives, 6-8 when it breathes.
4. **Check it.** Rebuild, since eye contact follows the camera, then view the contact sheet and full-size stills. Ask whether someone could tell this song and character from the still alone. If not, push the idea further.

## 5. Test clip, then wait

```bash
node SKILL/scripts/render.mjs PROJ stills F1,F2,F3,F4
node SKILL/scripts/render.mjs PROJ video --from A --to B      # 90 frames across the drop
python3 SKILL/scripts/finish.py PROJ --test
```

Send four stills and the 3-second test with sound. Say how long the full render will take (frames x the measured seconds per frame), what the readmes require, and anything they should know, such as length or arms crossing the face. Wait for their OK: the full render is the slow part, and only they can judge the motion and sound by eye and ear.

## 6. Full render and checks

```bash
node SKILL/scripts/render.mjs PROJ video --max-min 9     # exit code 3 = run it again to continue
python3 SKILL/scripts/finish.py PROJ
```

It renders at 1080 px on the short side (1080x1920 for 9:16) and 30 fps, in 30-frame segments, so a stopped run resumes. Expect about 2 s per frame on 2 CPU cores without a GPU. 16:9 has the same pixel count as 9:16, so expect a similar time; 1:1 and 4:5 have fewer pixels. Measure the real speed on the test clip. If that's far too slow, use `--w 720` (short side) and tell them. `finish.py` checks length, frames, black and frozen frames, audio peak and offset, and cuts against the beat. Fix whatever it flags before sending `PROJ/out/short.mp4`.

Also send a thumbnail (a close-up still with short text), three titles, a description, hashtags and full credits: song and artist, game or model copyright holder, model maker, motion maker, and camera or stage makers if used.

## Ground rules

- Report only what was tested. You can check frames and numbers, not watch or listen, so ask them to play the test.
- Follow every readme. Never share or bundle the model, motion or song files. Most MMD models ban commercial use, so suggest leaving monetization off, and mention that music can be claimed automatically.
- All ages: no low camera angles under skirts, no revealing edits. The floor reflection already fades above the shins.

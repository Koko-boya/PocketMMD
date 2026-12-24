---
name: pocketmmd-blender
description: PC edition of PocketMMD. Generates MMD (MikuMikuDance) dance videos with sound in the person's own Blender, driven through Blender MCP and the MMD Tools add-on, from a PMX model, a song and a real VMD dance motion. Vertical 9:16 by default or any aspect ratio (16:9, 1:1, 4:5) and length asked for, at 1080p or higher. Handles music sync, physics, an original stage and camera plan designed for each song, blinks and mouth, test clip and checks, rendered on their GPU with Eevee or Cycles. Use instead of the web pocketmmd skill whenever Blender MCP tools are connected, or someone wants MMD rendered in Blender or on their PC.
---

# PocketMMD for Blender (PC)

Model + song + real dance motion in, MP4 with sound out, rendered by the person's own Blender. Two channels, each for what it does well:

- **Blender MCP**, i.e. MCP for Blender (`execute_blender_code`, `get_scene_info`, `get_viewport_screenshot`): build the scene live in their open Blender, look at it, tweak it. They can watch it happen.
- **The shell** (`blender -b ...`): physics bake and every render. They take minutes and would time out an MCP call or freeze their Blender window.

`SKILL` below is this folder. `PROJ` is a new empty project folder. `BLENDER` is the full path to blender(.exe) that `setup.py` prints. Use `python` on Windows (`python3` there is often the Microsoft Store stub) and `python3` elsewhere.

## Inputs

| Input | Needed? | If missing |
|---|---|---|
| Model .zip (.pmx + textures + readme) | Required | Ask for it |
| Song (mp3, wav, m4a) | Required | Ask for it |
| Dance motion .vmd | Required | Find it with them (step 2) |
| Camera style | Optional | Design beat-synced shots in `PROJ/config.json`, planned from this dance |
| Backdrop or look | Optional | Design an original stage in `PROJ/stage.py`, matched to the character and song |
| Aspect ratio | Optional | 9:16. Others: 16:9, 1:1, 4:5, any `W:H` (`sync.py --ratio`) |
| Duration | Optional | Up to 30 s from the start of the dance (`sync.py --length SEC` or `full`, or `--section A B`) |
| Resolution | Optional | 1080 on the short side. A PC can do more: set `"short": 1440` or `2160` in `config.json` |

The dance must be an existing motion made for this song; don't substitute generated dancing. Camera .vmd files aren't loaded yet: use their cut times and mood as the brief for your own shots.

## 0. Set up (once per PC)

```bash
python SKILL/scripts/setup.py --install
```

It checks Python libraries, ffmpeg, Blender 4.2+, MMD Tools and the Blender MCP add-on, and prints the fix for each `MISSING` line. Ask before installing anything it reports missing, and tell them what it is. MMD Tools installs from Blender's official extension site with `"BLENDER" -c extension install -s -e mmd_tools`.

Blender MCP is [MCP for Blender](https://github.com/ahujasid/mcp-for-blender) (formerly blender-mcp; `uvx blender-mcp` still works). It needs both halves: the MCP server in Claude Code and the add-on in Blender. `uvx mcp-for-blender setup` does both; by hand it is `claude mcp add blender -- uvx mcp-for-blender` and `uvx mcp-for-blender install-addon`. Restart Claude Code after adding the server. In Blender: 3D view sidebar `N` > **MCP for Blender** > **Connect to MCP server**. If the MCP tools aren't available, say so and use the headless fallbacks below.

Ask the person to open **a new empty Blender file** (File > New > General). `scene.py` clears the scene it builds in and saves it as `PROJ/scene.blend`.

## 1. Check the files

```bash
python -I SKILL/scripts/unpack.py model.zip PROJ/model
python SKILL/scripts/check_files.py PROJ PROJ/model/.../X.pmx PROJ/motion/X.vmd
```

Read every readme and the model comment it prints. Tell the person the rules on video use, editing, commercial use, AI and credits. Stop if they forbid this use. Missing textures render pink or white: find them before going on. A long list of missing moving bones means the motion won't fit this model.

Name the song from its file name and tags (`ffprobe -show_entries format_tags`); ask for title and artist if in doubt.

## 2. Find the motion

Skip if they attached one. Otherwise search for `SONG ARTIST MMD motion DL`, `SONG vmd`, `SONG モーション配布`, `SONG 动作配布` (YouTube descriptions, DeviantArt, BowlRoll, BOOTH, Ko-fi, Patreon, Fanbox, Bilibili). Offer up to three, free first, with the creator's own page, free or paid, length, rules and password hint ("not confirmed" where the page didn't say). Link only original creators. Say which file to download, then wait.

## 3. Sync to the music

```bash
python SKILL/scripts/sync.py PROJ song.mp3 --pack-audio PROJ/motion/pack.wav   # motion came with audio: exact match
python SKILL/scripts/sync.py PROJ song.mp3 --start 0 --section 45 70           # full-song dance: choose a part
python SKILL/scripts/sync.py PROJ song.mp3 --length 20 --ratio 16:9            # asked-for length and shape
```

Same as the web edition: clip, beat grid, drop, mouth data, a first shot list, blinks and palette go into `config.json`. Use `--pack-audio` whenever the motion includes audio. `--lips lips.vmd` for a separate lip file, `--drop BEAT` if the drop is wrong. When the asked length doesn't fit the motion, it prints `!!`: tell them rather than looping moves.

## 4. Build in Blender and look

Through MCP, `execute_blender_code` with:

```python
import runpy; runpy.run_path(r"SKILL/scripts/blender/scene.py", init_globals={"PROJ": r"PROJ"}, run_name="__main__")
```

(Headless fallback: `"BLENDER" -b --python-exit-code 1 --python SKILL/scripts/blender/scene.py -- PROJ`.)

It imports model and motion with MMD Tools, builds the physics, adds the song, blinks and mouth (only where the motion has none), keys the camera from `shots`, builds the stage, sets the render size from `ratio`, saves `PROJ/scene.blend` and turns their viewport to the camera. It prints a framing report per shot, as the web edition does. A long build can outlast the MCP reply; it still finishes in Blender, so check with `get_scene_info` before running it again.

Then look, twice:
- `get_viewport_screenshot` for a quick look in their viewport (Material Preview, not final lighting).
- Real frames: `"BLENDER" -b PROJ/scene.blend --python-exit-code 1 --python SKILL/scripts/blender/render.py -- PROJ sheet`, then `python SKILL/scripts/sheet.py PROJ/out/sheet PROJ/out/contact.jpg 10` and open the contact sheet. Full-size stills of tight shots and hands near the face: `... -- PROJ stills 45,320`.

Check for pink or white parts (missing textures), see-through or black hair (blend mode), clipping, face or feet out of frame, hair or skirt through the body (physics). Fixes are in `references/blender.md`. Get this basic version right first, then design.

**Live tweaks through MCP are lost on the next `scene.py` run.** Put lasting changes in `config.json` (shots, palette, ratio, short, preroll) or `PROJ/stage.py`, and rebuild. A quick one-off tweak is fine if you save with `bpy.ops.wm.save_mainfile()` before rendering, because renders read `PROJ/scene.blend` from disk.

### Design it: a new idea every time

The built-in stage and automatic shots exist so the pipeline runs on the first try. They are a fallback, not the result; `scene.py` says so while they're in use. When the person gave no backdrop, camera or look, two songs should get two clearly different videos. If they specified something, follow it exactly and design only what they left open.

1. **Find the idea.** From the character (outfit colours, role, world), the song (meaning, tempo, era) and the dance, write three one-line concepts, each naming a place, a light and a moment. Drop any that would suit any song, and drop neon arches, purple-pink clubs and floating hearts unless the song calls for them. Save the chosen one as `"concept"` in `config.json` and tell the person in one line.
2. **Build the stage** in `PROJ/stage.py` (contract and space in `references/blender.md`): structure with depth, a lighting idea, a floor, props or particles, one signature moment on the drop. Blender gives you real lights, materials and geometry; Poly Haven assets through MCP (CC0) are fine for textures and HDRIs. Keep the backdrop darker than she is so she stays the focus. Invent it; don't rebuild a known game, film or concert stage.
3. **Direct the camera.** Rewrite `shots`: wide for kicks, turns and travel, tight for quiet beats, the drop on its biggest move, the last shot facing her final pose. Give the edit one habit of its own. Cut length follows the song: 2 beats when it drives, 6-8 when it breathes.
4. **Check it.** Rebuild, view the contact sheet and stills, and ask whether someone could tell this song and character from a still alone.

## 5. Test clip, then wait

```bash
"BLENDER" -b PROJ/scene.blend --python-exit-code 1 --python SKILL/scripts/blender/render.py -- PROJ stills F1,F2,F3,F4
"BLENDER" -b PROJ/scene.blend --python-exit-code 1 --python SKILL/scripts/blender/render.py -- PROJ test A B   # 90 frames across the drop
```

Give them the four stills and `PROJ/out/test.mp4` to play. Say how long the full render will take (frames x the measured seconds per frame, plus the physics bake), what the readmes require, and anything they should know. Wait for their OK: only they can judge motion and sound by eye and ear.

## 6. Full render and checks

```bash
"BLENDER" -b PROJ/scene.blend --python-exit-code 1 --python SKILL/scripts/blender/render.py -- PROJ video
```

It bakes the physics, renders `PROJ/out/video.mp4` with sound, and checks frame count, size and sound length (`RESULT` line). On a recent GPU Eevee takes well under a second per 1080p frame. `--engine cycles --samples 64` for a path-traced look, much slower. Fix whatever it flags before handing it over. If ffmpeg is installed you can also check for black or frozen frames: `ffmpeg -i PROJ/out/video.mp4 -vf blackdetect=d=0.03,freezedetect=d=0.15 -f null -`.

Then give a thumbnail (a close-up still with short text), three titles, a description, hashtags and full credits: song and artist, game or model copyright holder, model maker, motion maker, and camera or stage makers if used.

## Ground rules

- Report only what was tested. You can check frames and numbers, not watch or listen, so ask them to play the test.
- Follow every readme. Never share or bundle the model, motion or song files. Most MMD models ban commercial use, so suggest leaving monetization off, and mention that music can be claimed automatically.
- All ages: no low camera angles under skirts, no revealing edits.
- Their Blender is their workspace: don't touch other files, preferences or add-ons beyond what setup reports, and ask before installing anything.

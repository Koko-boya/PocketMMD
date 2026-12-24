# Changelog

## Unreleased (pc-blender branch)

- New PC edition, `skills/pocketmmd-blender`: renders in your own Blender through Blender MCP and MMD Tools instead of three.js.
  - `scene.py` builds the scene live in Blender (model, motion, physics, song, blinks and mouth, camera, stage, render size) and saves `scene.blend`.
  - `render.py` bakes physics and renders stills, a contact sheet, the test clip and the full video headless with `blender -b`, then checks frames, size and sound.
  - Same shot format and camera maths as the web edition (checked to match), same ratio and duration options, higher resolutions.
  - Stages are written as `PROJ/stage.py` with Blender geometry, materials and lights; a simple built-in stage is the fallback.
  - `setup.py` checks Python libraries, ffmpeg, Blender, MMD Tools and the Blender MCP add-on.

## 0.2.0

- New option: aspect ratio. 9:16 stays the default; 16:9, 1:1, 4:5 or any `W:H` can be set with `sync.py --ratio` or `"ratio"` in `config.json`. The short side is 1080 px, and `render.mjs --w` now sets the short side.
- New option: duration. `sync.py --length SEC` (or `full`) sets the video length; `--section A B` still picks a part. `sync.py` warns when the asked length doesn't fit the motion or song.
- The framing check in `build.mjs` follows the chosen ratio and only asks for the bottom 10% to be clear on non-vertical videos.
- The stage guide lists the visible width at each ratio.

## 0.1.0

First public release.

- Renders a vertical 1080x1920, 30 fps MMD video with sound from a PMX model, a song and a VMD dance.
- Includes music sync, IK and physics, toon shading, lip-sync, blinks and eye contact.
- Guides Claude to design a new stage and camera plan for each song.
- Loads its pages in memory instead of from a local web server, so it doesn't need access to `127.0.0.1`, which some sandboxes block.
- Sends a test clip for approval before the full render, then runs automatic quality checks.

Renamed from MMD Shorts Generator. The tools folder is now `~/.pocketmmd` (was `~/.mmd-shorts`) and its environment variable is `POCKETMMD_HOME` (was `MMD_SHORTS_HOME`). If you used the old version, remove the old skill and run setup again.

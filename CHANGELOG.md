# Changelog

## Unreleased

- The scripts are now a starting point rather than a fixed path. `SKILL.md` says which steps to use as they are (unpacking, checks, sync, rendering) and which creative parts to replace per project when the model or idea needs it.
- The character shader moved from `main.js` into its own file, `scripts/web/look.js`. A project can replace it with `PROJ/web/look.js`, or give single materials their own shader through `forMaterial`.
- `build.mjs` runs `PROJ/after_bake.py` after the bake if it exists, for a project's own physics, poses or placement.
- New `references/custom.md`: what each replaceable file must export, the `bake.bin` layout and the config switches.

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

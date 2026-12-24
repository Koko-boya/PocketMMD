# Replacing parts of the pipeline

The scripts are a working default, not a required path. When a model, song or idea needs something they don't do, replace that part for this project only. The skill folder stays as it is.

## Web files: same name in `PROJ/web/`

Pages load each file from `PROJ/web/` first and fall back to `scripts/web/`. Copy the built-in file as a starting point, or write a new one that keeps its exports.

| File | What it decides | Must export or keep |
|---|---|---|
| `stage.js` | Everything behind and around her | See `stage.md` |
| `look.js` | Her shading and outlines | `vs`, `fsT`, `fsO`; optional `uniforms`, `forMaterial` (below) |
| `cam.js` | Where the camera is on each frame | `camAt(t, f, smooth, {B, T0, SC, NF, shots})` (below) |
| `face.js` | Blinks, winks, mouth, expression | `expr(t, i, lip, C)` returns `{morph name: weight}`. Names the model lacks are skipped |
| `bake.html` | Animation, IK and physics, baked once | `window.run(o)` saves `/data/bake0.bin` and `/data/names.json` in the same layout |
| `main.js` | The whole renderer | `window.frame`, `grab`, `jpg`, `campos`, `framing`, `info` and `ready`, as the built-in one has them |

Replace the smallest file that does the job: a new shader is `look.js`, not a new `main.js`. `render.mjs` notices changed files in `PROJ/web/` and re-renders instead of reusing old segments.

### look.js

```js
export const vs = outline => `...`;   // vertex shader; outline = 1 for the outline pass (pushed out along the normal)
export const fsT = `...`;              // fragment shader of the character
export const fsO = `...`;              // fragment shader of the outline
export const uniforms = {};            // optional: extra uniforms for every material
export const forMaterial = (name, settings, index) => ({});  // optional: {vs, fsT, fsO, uniforms} for one material
```

`settings` is that material's entry in `config.json` `materials`, so a look can read its own keys there too (for example `"shine": 0.4`). The uniforms every material already has are listed at the top of `scripts/web/look.js`. The scene has no lights: shading is done in the shader from `L` (light direction) and the textures.

Use this when a model's textures don't fit the built-in toon shading: a game model with other kinds of maps, a flat cel look, a painterly look, a model with only colour textures that needs its own shadow colours.

### cam.js

`camAt` gets the time `t` in seconds, the frame `f`, smoothed body points `smooth.c` (body centre), `smooth.h` (head) and `smooth.hs` (smoothed head), each an array of `THREE.Vector3` per frame, and the shot list. It returns `{pos, tgt, fov, roll, dof, name, fo}`: camera position and target (`Vector3`), field of view in degrees, roll in radians, backdrop blur (0-4), the shot's name and `fo` (`'c'` for full-body shots, used by the framing check). It must be a pure function of time, since frames are drawn in any order.

Write your own when the shot format can't express the idea: handheld drift, an orbit locked to her turns, a camera that follows a hand, a dolly through the set. Shots in `config.json` can carry any extra keys your `cam.js` reads.

## A step of your own: `PROJ/after_bake.py`

If it exists, `build.mjs` runs `python3 PROJ/after_bake.py PROJ` after the bake, chain repair and eye contact, and before the framing report. It may rewrite `data/bake.bin`, for example to run its own hair or cloth simulation, adjust poses, or move her.

- `data/bake.bin`: float32, `frames + 1` frames x bones x 16, the world matrix of every bone in three.js order (column-major, translation in elements 12-14). Units are MMD units, y up, she faces +z.
- `data/names.json`: `names` (bone names), `par` (parent index, -1 for none), `rest` (rest offset from the parent), `phys` (indices of bones moved by physics).

Eye contact was worked out before this step, so if the step turns her head or moves her far, mention it or redo the gaze.

## Switches in config.json

- `"fix_chains": "off"` skips the chain repair.
- `"eye_contact": 0` keeps the dance's own head.
- `"look": "given"` silences the design `TO DO` notes.

## What stays

Whatever you replace, keep `finish.py` and the framing report, run the test clip before the full render, and follow the ground rules in `SKILL.md`.

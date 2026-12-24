# config.json

`check_files.py` and `sync.py` create it. Edit, then rebuild (`build.mjs`) if you touched shots, motion, section, `eye_contact` or `fix_chains`; otherwise just render again.

## Shots
One object per shot; `[start, end]` pairs move across the shot.

| Key | Meaning |
|---|---|
| `b` | start beat (first shot is -1) |
| `fo` | follow: `h` head (tight close-ups), `hs` smoothed head (waist, thigh), `c` body centre (full body) |
| `y` | height: offset from the head for `h`/`hs`, height above the floor for `c` |
| `s` | visible height in model units: 7-12 close-up, 13-19 waist to thigh, 28-36 full body |
| `yw` `p` `r` | yaw, pitch, roll in degrees. Positive yaw sees her from her left side |
| `f` | lens field of view, 28-36 |
| `d` | backdrop blur, 0-4 (whole numbers). 0 is fully sharp, good for wide shots of a detailed set |
| `x` | sideways shift |
| `snap` | `1` = fast pull-out, for the drop |

The automatic list starts on a close-up, cuts every 4 beats, alternates tight and wide, puts a wide `snap` shot on the drop and ends close. Treat it as a first draft: `b` can be any beat, including halves, so shots can last 1 beat or 10. For the last shot, choose the yaw that faces her final pose. Phone apps cover roughly the top 10% and bottom 20% of a vertical video, so keep head and feet clear of them. For other ratios `build.mjs` only asks for the bottom 10% to be clear. It prints this per shot.

## Shape and length
- `ratio`: `"W:H"`, default `"9:16"`. `"16:9"`, `"1:1"`, `"4:5"` or any other. Set it with `sync.py --ratio` or edit it here. The short side is 1080 px (`render.mjs --w` changes it).
- `s` sets the visible **height**, whatever the ratio, so the same shots frame her the same way top to bottom. A landscape frame adds room at the sides: use `x` to put her off-centre, and pull full-body shots a little tighter (lower `s`) so she doesn't look small.
- `frames` and `audio.duration` hold the length. Change them only by running `sync.py` again with `--length` or `--section`. To lower the feet value, raise `s` or lower `y`.

## Look
- `concept`: your one-line idea. `look`: `"given"` when the person chose the look, which silences the `TO DO` notes.
- `motif`: `heart`, `star` or `circle`, the shape the built-in stage uses. Your own stage can use it too, through `heart(p)`.
- `palette`: `[[beat, [r, g, b]], ...]`, blended over time. Cooler before the drop and brighter after it reads well. Your stage reads it as `mood`. Keep values under about .85 so she stays the brightest thing on screen.
- `confetti`: burst on the drop in the built-in stage, on or off.

## Materials
Keyed by material name.
- `kind`: `body`, `face`, `hair`, `eye`. Eyes, brows and lashes are `eye` (no shadow, no outline).
- `alpha`: what the texture's alpha means. `none`, `blend` (see-through), `emission` (glow mask), `blush` (cheek mask). Game models often store masks there: a part that vanishes needs `none` or `emission`, a solid block that should be lace needs `blend`.
- `light`, `ramp`, `rows`: game-style light map (G = shade threshold, B = shine, A = material row) and shadow ramp. Found automatically by file name. Remove them if shading looks scrambled; the plain two-tone look then takes over. On a `face`, `light` is a face shadow map read from its alpha.
- `double`: draw both sides. Turn on for skirts, sleeves or hair with holes.
- `outline`: 0-1.5. `hide`: skip the part. `tint`: `[r, g, b, a]`.
- A project `PROJ/web/look.js` replaces the shading itself, for every material or only some (`references/custom.md`). It can read extra keys you add to a material here.

## Face
- `blinks`: times in seconds. `winks`: `[start, end]` pairs. Mouth comes from the motion's lip keys, or from loudness if it has none. Loudness is approximate, so tell the person.
- `eye_contact`: 0 keeps the dance's own head, .92 follows the camera. The head turns up to 68 degrees sideways, and lets go when she faces away.

## Physics
- `fix_chains`: `auto` re-simulates chains stretched past 3x, `off`, or a list of root bone names, for example `["右リボン_01"]`.

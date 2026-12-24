# Blender reference

## config.json keys used by the Blender edition

| Key | Meaning |
|---|---|
| `shots` | Camera plan, same format as the web edition (below). `scene.py` keys the camera on every frame from it |
| `ratio` | `"W:H"`, default `"9:16"` |
| `short` | Pixels on the short side, default 1080. 1440 or 2160 are fine on a PC |
| `engine` | `"eevee"` (default) or `"cycles"` |
| `palette` | `[[beat, [r, g, b]], ...]`, given to the stage as `x.palette` and `x.mood(frame)` |
| `blinks`, `winks` | Times in seconds; added only when the motion has no blink or wink keys of its own |
| `blender_scale` | MMD Tools import scale, default 0.08 (her head ends up about 1.3 m high) |
| `preroll` | Frames of physics simulated before the clip starts, default 60 |
| `concept`, `look` | Your one-line idea; `"look": "given"` when the person chose the look |

### Shots
One object per shot; `[start, end]` pairs move across the shot.

| Key | Meaning |
|---|---|
| `b` | start beat (first shot is -1) |
| `fo` | follow: `h` head (tight close-ups), `hs` smoothed head (waist, thigh), `c` body centre (full body) |
| `y` | height: offset from the head for `h`/`hs`, height above the floor for `c` (MMD units) |
| `s` | visible height in MMD units: 7-12 close-up, 13-19 waist to thigh, 28-36 full body. Height, whatever the ratio |
| `yw` `p` `r` | yaw, pitch, roll in degrees. Positive yaw sees her from her left side |
| `f` | vertical field of view, 28-36 |
| `d` | background blur 0-4: camera depth of field, f/32 (sharp) down to f/1.2 |
| `x` | sideways shift |
| `snap` | `1` = fast pull-out, for the drop |

The framing report: phone apps cover the top 10% and bottom 20% of a vertical video, so keep head and feet clear; other ratios only need the bottom 10%. To lower the feet value, raise `s` or lower `y`. A landscape frame has room at the sides: use `x` to put her off-centre, and pull full-body shots a little tighter.

## Writing PROJ/stage.py

```python
import bpy, math
def build(x):
    U = x.U                                   # metres per MMD unit at her size: she is about 20 U tall
    m, em = x.emission('Glow', (1, .6, .3), 2)
    x.box('Column', (0, 30 * U, 20 * U), (2 * U, 2 * U, 40 * U), m)
    for F in x.beats:                          # pulse on every beat
        x.key(em.inputs['Strength'], 'default_value', F, 6)
        x.key(em.inputs['Strength'], 'default_value', F + x.beat * .5, 2)
```

`scene.py` runs it after the model and camera exist, with everything put in the `Stage` collection. What `x` holds:

- `x.sc` scene, `x.C` config, `x.U` metres per MMD unit at her size, `x.S` import scale, `x.SC` her size (1 = the reference model).
- `x.first`, `x.last` scene frames of the clip, `x.fps` 30, `x.beat` frames per beat, `x.beats` scene frame of every beat, `x.drop` scene frame of the drop.
- `x.palette` `[(frame, [r, g, b]), ...]`, `x.mood(frame)` the blended colour, `x.camera` the camera object, `x.centre` her smoothed centre per clip frame (Blender coordinates).
- Helpers: `x.box(name, centre, size, mat)`, `x.disc(name, radius, mat)`, `x.arc(name, radius, height, a0, a1, mat)` (curved wall, angle 0 straight behind her), `x.mesh(name, verts, faces, mat)`, `x.emission(name, colour, strength)` → (material, emission node), `x.principled(name, colour, roughness, metallic)`, `x.material(name)` → (material, node tree) to build your own, `x.light(name, 'AREA'|'POINT'|'SPOT'|'SUN', location, watts, colour, size, target)`, `x.key(owner, attr, frame, value)` to set and keyframe anything.
- Plain `bpy` works too: any geometry, modifiers, geometry nodes, particles, volumes.

Rules:
- Animate with keyframes, not Python drivers: drivers with Python expressions are off by default in Blender, and every frame must come out the same in any order.
- No randomness without a fixed seed (`random.Random(7)`).
- Keep the backdrop darker than she is (emission under about 1 near her, more only for small accents), so she stays the brightest thing. Standard view transform is on, so colours look as painted and bright emission clips to white.
- In Eevee, glossy floors need `sc.eevee.use_raytracing` (on by default here). There is no bloom setting in Eevee 4.2+: fake glow with soft emissive cards, or the compositor's Glare node (its API changed in Blender 5, so test it).

## Space

MMD Tools turns her to face **-Y** (Blender's front view). She dances near X -4 U to 4 U, Y -1 U to 10 U. The camera works at Y -15 U to -60 U and swings up to about 60 degrees either way, so the set needs to be wide and curved or layered, not one flat card. Useful depths behind her: props Y +12 U to +20 U, structure +20 U to +35 U, back wall +40 U to +60 U.

In a full-body shot the frame shows about (width = height × W/H):

| Behind her | Height | Top edge at Z | Width 9:16 | Width 1:1 | Width 16:9 |
|---|---|---|---|---|---|
| Y 0 (her) | 34 U | 25 U | 19 U | 34 U | 60 U |
| Y +25 U | 48 U | 32 U | 27 U | 48 U | 85 U |
| Y +50 U | 62 U | 39 U | 35 U | 62 U | 110 U |

Keep the pieces that sell the idea inside those widths, and carry walls and floor at least three times wider for when the camera swings round. Keep props out of a 6 U circle around her and out of the line between her and the camera.

## Looking through MCP

- `get_viewport_screenshot` shows their 3D view. `scene.py` puts it in camera view and Material Preview; for a lit preview set `space.shading.type = 'RENDERED'` (slower). Scrub with `bpy.context.scene.frame_set(F)`.
- `get_scene_info` lists the objects: use it to confirm a long build finished.
- Keep MCP calls short. Physics bakes and renders go through `render.py` in the shell.

## Troubleshooting

| Looks like | Fix |
|---|---|
| Pink parts | Missing texture: find the file `check_files.py` reported and put it where the model expects, then rebuild |
| Hair or lace black, or see-through in the wrong places | Select the material and set Blend Mode / Render Method: `mat.surface_render_method = 'DITHERED'` (4.2+), or `'BLENDED'` for real transparency, then save |
| Hair or skirt through the body at the start | Physics started in a bad pose: raise `preroll` (e.g. 120), or move `--section` by half a second |
| Hair explodes or flies off | Check `sc.rigidbody_world.substeps_per_frame` (raise to 10-20) and that the model's physics built (`root.mmd_root.is_built`) |
| No physics at all | MMD Tools didn't build the rig: in MCP select the model root and run `bpy.ops.mmd_tools.build_rig()`, save, render again |
| Mouth doesn't move | The motion has no lip keys and the model lacks あいうえお shape keys; say so |
| Motion looks offset from the music | Use `--pack-audio`, or check the song version; `--start` sets where motion frame 0 falls in the song |
| Everything too dark or washed out | Tune the lights in the stage; keep `view_transform` Standard for toon colours |
| Render very slow | Lower `--samples`, use Eevee, or `--short 720` for tests |
| `MMD Tools is not enabled` | `"BLENDER" -c extension install -s -e mmd_tools`, or enable it in Preferences > Add-ons |
| Headless Blender prints "BlenderMCP: cannot start server in background mode" | Harmless: the MCP add-on only runs in Blender's window |

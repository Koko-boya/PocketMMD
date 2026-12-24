# Troubleshooting

| What you see | Cause and fix |
|---|---|
| Ribbon or hair stretched into a line | A broken physics chain. `build.mjs` lists the most stretched bones; name the root in `fix_chains` |
| Hair or skirt through the body at the start | The physics began in a bad pose. Move `--section` by half a second and rebuild |
| Repeated frames, stutter | Sampling exactly on a key edge. `bake.html` samples 4 ms late for this reason; keep that if you edit it |
| Green or black blotches in bright areas | Colour above 1 went through a contrast curve. Clamp before any curve in `main.js` |
| Part of the model missing or white | Wrong `alpha` or missing texture. See Materials in `config.md` |
| Scrambled patches of shade | Light map of another format. Remove `light`, `ramp`, `rows` for that material |
| Head snaps | Limits applied without smoothing afterwards. `gaze.py` smooths after every limiting pass |
| Hand covers the face on a key beat | Part of the dance. Change that shot's yaw, or cut half a beat later |
| Click at the start of the audio | Hard start through the AAC encoder. `sync.py` fades in over 60 ms |
| Pack audio does not match | Another version or a sped-up edit. Ask for that version, or pass the pack audio as the song with `--start 0` |
| Dance is off the beat | Wrong `--start`. Find the first strong move and its beat, adjust in steps of 0.05 s and render a new test |
| Feet slide or knees bend oddly | The model's legs are much shorter or longer than the motion's original model. Pick another motion or model, or mention it |
| Text or `.pmd` model | Only `.pmx` is supported by `check_files.py`. Ask for the PMX version |
| Shell stops long renders | `--max-min 9`, then run the same command again |
| No Chrome | `npx @puppeteer/browsers install chrome@stable`, then `export CHROME=/path/to/chrome`. The latest version needs Node 22.12 or newer; on Node 18 or 20 use `npx @puppeteer/browsers@2.5.0` |
| `ERR_BLOCKED_BY_ADMINISTRATOR` | A browser policy blocks the page. Versions before the in-memory loader opened `127.0.0.1`, which some sandboxes block, so update the skill. If it still appears, tell the person what is blocked and ask; don't install another browser to get past the policy |

## Why three.js 0.160.0
It still ships the MMD loader, IK solver and Bullet physics in `examples/jsm`. Newer releases may not. Blender with MMD Tools also works, but took about 35 s a frame on 2 CPU cores where this took about 1 to 2 s.

## Tested on
A 31k-triangle game-style PMX with 204 rigid bodies, using a 21-second dance: with and without light maps, from the start and from mid-song, with and without lip keys. Other models may need material fixes in `config.json`.

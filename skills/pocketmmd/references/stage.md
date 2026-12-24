# Designing a stage

Create `PROJ/web/stage.js`. It replaces the built-in stage completely and can't break the character, camera or shading, which live elsewhere. Read `scripts/web/stage.js` for a full working example of the techniques, but design your own rather than recolouring it.

## Contract

```js
export default function stage({THREE, C, U, B, T0, DROP, SC, NF, SM, plane, motif}) {
  const bg = new THREE.Group(), near = new THREE.Group();
  // ... add meshes ...
  return {
    bg,                       // behind her: blurred per shot (d), and mirrored in the floor
    near,                     // around her: sharp, no blur. Particles, props, foreground
    floor: `vec3 ground(vec2 wp, vec2 q, vec3 r, float fre) { ... }`,  // GLSL colour of the floor
    fade: [26, 44],           // floor fades into bg between these distances behind the origin
    rim: [[r,g,b],[r,g,b]],   // edge light on her: right side, left side
    update({t, f, beat, bar, drop, camera, centre, dropCentre, spec}) {}  // move things, optional
  };
}
```

- `C` config, `B` seconds per beat, `DROP` drop time in seconds, `SC` her size (1 = about 17 units to the head).
- `SM(glsl, {add, u, p})` makes a material from a fragment `void main(){...}`. `add` = glowing, `u` = extra uniforms (declare them in your GLSL), `p` = extra material settings. Ready inside: `vU` (uv), `vW` (world position), `t`, `beat` (1 on the beat, falling to 0), `bar` (beats / 2), `flash` (1 on the drop, falling), `drop` (seconds since the drop, negative before), `mood` (palette colour), `spec[24]` (music level, low to high), `heart(vec2)` (distance to the motif shape), `hash(vec2)`.
- `plane(w, h, material, x, y, z)` makes a flat piece. Any THREE geometry works. Materials must be `SM` or another unlit shader, since there are no scene lights.
- In `ground`: `wp` world x,z; `q` x,z from the dancer; `r` blurred reflection; `fre` how mirror-like it is here. Return `base + r*fre` for gloss, or `base + r*fre*.2` for wood or stone. Her shadow is added for you.

## Space

She dances near x -4 to 4, z -10 to 1, facing +z. The camera sits at z +15 to +60 and swings up to about 60 degrees either way, so the set needs to be wide and curved or layered, not one flat card. Useful depths: props -12 to -20, structure -20 to -35, back wall -40 to -60.

With the default 9:16 ratio the picture is tall and narrow, so sets are easily built too wide to be seen. In a wide shot the frame shows about the following. The height doesn't change with `ratio`; the width is the height x W/H.

| Depth | Height | Top edge at y | Width 9:16 | Width 1:1 | Width 16:9 |
|---|---|---|---|---|---|
| z 0 (her) | 34 | 25 | 19 | 34 | 60 |
| z -25 | 48 | 32 | 27 | 48 | 85 |
| z -50 | 62 | 39 | 35 | 62 | 110 |

Keep the pieces that sell the idea inside those widths, and carry walls and ground to at least three times wider for when the camera swings round. A 16:9 frame already sees most of that, so fill the sides with real structure instead of leaving empty floor. Check one wide still early.

 Keep `near` props out of a 6-unit circle around her and out of the line between her and the camera.

Everything must be a pure function of time. No `Math.random()` and no state carried between frames, because frames are drawn in any order and in resumed batches. Use `hash` or a seeded generator.

## What makes it look designed

- **Depth in three layers.** Something close, something structural, something far. Flat backdrops look like wallpaper once the camera orbits.
- **One light source with a reason:** a moon, a window, a sign, stage spots. Give it a direction and let the floor catch it.
- **Two main colours and one accent**, chosen against her outfit. White or pale outfit: mid to deep saturated backgrounds. Dark outfit: lighter, hazier ones.
- **Shape in the shader.** Folds, tiles, bricks, waves, clouds and windows are cheap as GLSL on a plane, and stay sharp in wide shots.
- **Quiet, then a moment.** Hold something back before the drop, then change the whole picture on it: lights switch on, a curtain opens, petals lift, the sky turns.
- **Music in the set.** Tie one or two things to `beat` or `spec`. If everything pulses, nothing does.
- **Calm behind her head.** Put fine detail to the sides and low down.

## Starting points to twist, not to copy

Rooftop water tanks at blue hour. A paper pop-up book. A greenhouse in rain. A tiny train platform at night. A record shop where sleeves light up. An aquarium tunnel. A laundromat with spinning drums. A snow globe. A sunflower field under a storm front. A shadow-puppet theatre. A lighthouse deck. A festival street after closing.

The best idea usually comes from one concrete detail in the lyrics, title or outfit.

## Speed

Every pixel is shaded on the CPU. Keep loops short, stay under about 60 overlapping see-through pieces, and time a still after each big addition (`render.mjs PROJ stills 100`).

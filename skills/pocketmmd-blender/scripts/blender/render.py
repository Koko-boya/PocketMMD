"""render.py : bakes the physics and renders PROJ/scene.blend. Run it headless from the shell, never through MCP
(a render blocks Blender for minutes and the MCP call would time out).

  blender -b PROJ/scene.blend --python-exit-code 1 --python SKILL/scripts/blender/render.py -- PROJ stills 0,45,320
  ... -- PROJ sheet [--every 15]      small frames every N frames and around each cut -> out/sheet_*.jpg
  ... -- PROJ test A B                clip frames A..B with sound -> out/test.mp4 (90 frames across the drop)
  ... -- PROJ video                   the whole clip with sound -> out/video.mp4, then checks it

Frames are counted from the start of the clip (0 = first frame of the video).
Options: --short PX (pixels on the short side, default config "short" or 1080), --samples N (default 32),
         --engine eevee|cycles, --no-bake (reuse the physics already baked in this run's file)."""
import bpy, os, sys, glob, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common

P = common.project(globals())
A = common.args(globals())
C = common.load(P)
common.need(C, 'shots', 'run sync.py and scene.py first')
mode = A[0] if A else 'video'


def opt(k, d):
    return type(d)(A[A.index('--' + k) + 1]) if '--' + k in A else d


sc = bpy.context.scene
first, last = common.frames(C)
N = int(C['frames'])
r = sc.render
short = opt('short', int(C.get('short', 1080)) if mode != 'sheet' else 270)
r.resolution_x, r.resolution_y = common.dims(C, short)
r.resolution_percentage, r.fps, r.fps_base = 100, 30, 1
eng = opt('engine', str(C.get('engine', 'eevee')))
r.engine = common.engine(eng)
samples = opt('samples', 8 if mode == 'sheet' else 32)
if r.engine == 'CYCLES':
    sc.cycles.samples = samples
    common.setp(sc.cycles, 'use_denoising', True)
else:
    common.setp(sc.eevee, 'taa_render_samples', samples)
os.makedirs(os.path.join(P, 'out'), exist_ok=True)

# which frames (clip-relative)
if mode == 'stills':
    todo = [int(x) for x in A[1].split(',')]
elif mode == 'sheet':
    e = opt('every', 15)
    cuts = [round((C['beat']['first'] + q['b'] * C['beat']['len']) * 30) for q in C['shots']]
    todo = sorted({f for f in list(range(0, N, e)) + [c + d for c in cuts for d in (-1, 1)] + [N - 1] if 0 <= f < N})
    for old in glob.glob(os.path.join(P, 'out', 'sheet_*.jpg')):
        os.remove(old)
elif mode == 'test':
    a, b = int(A[1]), int(A[2])
    todo = list(range(max(0, a), min(N, b)))
elif mode == 'video':
    todo = list(range(N))
else:
    raise common.Stop(f'unknown mode {mode!r}: stills, sheet, test or video')
if not todo:
    raise common.Stop('no frames to render')

# physics: bake from the pre-roll up to the last frame needed
rbw = sc.rigidbody_world
if rbw and rbw.enabled and '--no-bake' not in A:
    pc = rbw.point_cache
    pc.frame_end = max(pc.frame_start + 1, first + max(todo))
    t = time.time()
    bpy.ops.ptcache.free_bake_all()
    bpy.ops.ptcache.bake_all(bake=True)
    print(f'physics baked, frames {pc.frame_start}-{pc.frame_end} in {time.time() - t:.0f} s')

t0 = time.time()
if mode in ('stills', 'sheet'):
    s = r.image_settings
    common.setp(s, 'media_type', 'IMAGE')
    s.file_format, s.quality = 'JPEG', 90
    for f in todo:
        sc.frame_set(first + f)
        r.filepath = os.path.join(P, 'out', f'{"sheet" if mode == "sheet" else "still"}_{f:04d}.jpg')
        bpy.ops.render.render(write_still=True)
    print(len(todo), 'images,', f'{(time.time() - t0) / len(todo):.2f} s each, {r.resolution_x}x{r.resolution_y}')
else:
    s = r.image_settings
    common.setp(s, 'media_type', 'VIDEO')
    s.file_format = 'FFMPEG'
    ff = r.ffmpeg
    for k, v in (('format', 'MPEG4'), ('codec', 'H264'), ('constant_rate_factor', 'HIGH'), ('ffmpeg_preset', 'GOOD'), ('gopsize', 30),
                 ('audio_codec', 'AAC'), ('audio_bitrate', 256), ('audio_channels', 'STEREO'), ('audio_mixrate', 44100)):
        common.setp(ff, k, v)
    name = 'test' if mode == 'test' else 'video'
    out = os.path.join(P, 'out', name + '.mp4')
    for old in glob.glob(os.path.join(P, 'out', name + '*.mp4')):
        os.remove(old)
    sc.frame_start, sc.frame_end = first + todo[0], first + todo[-1]
    r.filepath = out
    r.use_file_extension = True
    bpy.ops.render.render(animation=True)
    made = sorted(glob.glob(os.path.join(P, 'out', name + '*.mp4')), key=os.path.getmtime)
    if made and made[-1] != out:
        os.replace(made[-1], out)  # some versions add the frame range to the name
    n = len(todo)
    print(f'{n} frames in {(time.time() - t0) / 60:.1f} min, {(time.time() - t0) / n:.2f} s/frame')

    # checks: frame count, size, sound length
    clip = bpy.data.movieclips.load(out)
    got, size = clip.frame_duration, tuple(clip.size)
    bpy.data.movieclips.remove(clip)
    try:
        import aud
        snd = aud.Sound(out)
        sound = snd.length / snd.specs[0]
    except Exception as e:
        sound = None
        print('  (could not read the sound track:', e, ')')
    probs = []
    if got != n: probs.append(f'{got} frames instead of {n}')
    if size != (r.resolution_x, r.resolution_y): probs.append(f'size {size} instead of {(r.resolution_x, r.resolution_y)}')
    if sound is None or abs(sound - n / 30) > .1: probs.append(f'sound {sound if sound is None else round(sound, 2)} s for {n / 30:.2f} s of video')
    print(f'video {size[0]}x{size[1]}, {got} frames = {got / 30:.2f} s, sound {sound and round(sound, 2)} s')
    print('RESULT', 'CHECK: ' + '; '.join(probs) if probs else 'all checks passed', out)

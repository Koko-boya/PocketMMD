"""Shared helpers for the scripts that run inside Blender (scene.py, render.py).

Coordinates: the shot maths is shared with the web edition and works in MMD units with three.js axes
(y up, she faces +z). Blender is z up and MMD Tools turns her to face -Y, so three (x, y, z) = Blender (x, -z, y) / scale."""
import bpy, os, sys, json, re
from mathutils import Matrix

class Stop(Exception):
    """A problem to fix before going on. Not SystemExit, which can close a live Blender."""


MARGIN = 30  # frames of held first pose MMD Tools puts before the motion, so physics can settle
T2B = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))  # three.js axes -> Blender axes
B2T = T2B.transposed()


def project(g):
    """Project folder: runpy init_globals={"PROJ": ...} through MCP, or `-- PROJ` on the blender command line."""
    p = g.get('PROJ')
    if not p and '--' in sys.argv:
        rest = sys.argv[sys.argv.index('--') + 1:]
        p = rest[0] if rest else None
    if not p:
        raise Stop('pass the project folder: blender -b --python X.py -- PROJ, or runpy init_globals={"PROJ": r"..."}')
    return os.path.abspath(p)


def args(g):
    """Arguments after the project folder (or init_globals ARGS=[...])."""
    if g.get('ARGS') is not None:
        return [str(x) for x in g['ARGS']]
    return sys.argv[sys.argv.index('--') + 2:] if '--' in sys.argv else []


def load(P):
    with open(os.path.join(P, 'config.json'), encoding='utf-8') as f:
        return json.load(f)


def need(C, key, how):
    if key not in C:
        raise Stop(f'config.json has no "{key}": {how}')


def ratio(C):
    m = re.fullmatch(r'\s*(\d+(?:\.\d+)?)\s*[:x/]\s*(\d+(?:\.\d+)?)\s*', str(C.get('ratio', '9:16')))
    if not m or not float(m[1]) or not float(m[2]):
        raise Stop(f'config.json "ratio" must look like "9:16", "16:9", "1:1" or "4:5", not {C.get("ratio")!r}')
    return float(m[1]), float(m[2])


def dims(C, short):
    """Output size: `short` pixels on the short side, both sides even."""
    a, b = ratio(C)
    e = lambda x: max(2, int(round(x / 2)) * 2)
    return (e(short), e(short * b / a)) if a <= b else (e(short * a / b), e(short))


def frames(C):
    """First and last scene frame of the clip. Clip frame f is scene frame first + f."""
    first = int(C['motion_start']) + MARGIN
    return first, first + int(C['frames']) - 1


def scale(C):
    return float(C.get('blender_scale', 0.08))


def beat_frame(C, beat, first):
    """Scene frame of a beat number (fractions allowed)."""
    return first + (C['beat']['first'] + beat * C['beat']['len']) * 30


def engine(name=None):
    ids = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items]
    if name and name.upper() == 'CYCLES':
        return 'CYCLES'
    for k in ('BLENDER_EEVEE_NEXT', 'BLENDER_EEVEE'):
        if k in ids:
            return k
    return ids[0]


def setp(obj, attr, value):
    """Set a property that may not exist, or may take other values, in this Blender version."""
    try:
        setattr(obj, attr, value)
        return True
    except (AttributeError, TypeError, ValueError) as e:
        print(f'  (skipped {attr}={value!r}: {e})')
        return False


def strips(se):
    return se.strips if hasattr(se, 'strips') else se.sequences  # Blender 4.4+ / older


def model(sc=None):
    """(root, armature, meshes) of the MMD model in the scene."""
    sc = sc or bpy.context.scene
    roots = [o for o in sc.objects if getattr(o, 'mmd_type', '') == 'ROOT']
    if not roots:
        raise Stop('no MMD model in the scene: run scene.py first')
    r = roots[0]
    kids = r.children_recursive
    arm = next(o for o in kids if o.type == 'ARMATURE')
    meshes = [o for o in kids if o.type == 'MESH' and getattr(o, 'mmd_type', 'NONE') == 'NONE']
    return r, arm, meshes


def bone(arm, name_j):
    """Pose bone by its Japanese MMD name (MMD Tools may rename 左足首 to 足首.L)."""
    for pb in arm.pose.bones:
        mb = getattr(pb, 'mmd_bone', None)
        if mb is not None and mb.name_j == name_j:
            return pb
    return arm.pose.bones.get(name_j)

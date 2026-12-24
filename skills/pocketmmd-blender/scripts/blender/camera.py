"""Camera from config.json "shots" (same format and maths as the web edition), keyed on every frame, plus a framing report.

Shot keys: b start beat | fo follow: h head, hs head smooth, c body centre | y height offset | s visible height (MMD units)
yw/p/r yaw, pitch, roll in degrees | f vertical field of view | d background blur 0-4 | snap fast pull-out | x sideways shift.
Pairs [start, end] move across the shot. See references/blender.md."""
import bpy, math
from mathutils import Vector, Matrix
import common

D = math.pi / 180
FSTOP = [32, 5.6, 2.8, 1.8, 1.2]  # d 0 (sharp) .. 4 (soft background)


def cl(x):
    return min(1.0, max(0.0, x))


def gauss(raw, sg):
    n, r = len(raw), int(math.ceil(sg * 3))
    w = [math.exp(-i * i / 2 / sg / sg) for i in range(-r, r + 1)]
    W = sum(w)
    out = []
    for f in range(n):
        o = Vector((0, 0, 0))
        for k, i in enumerate(range(-r, r + 1)):
            o += raw[min(n - 1, max(0, f + i))] * w[k]
        out.append(o / W)
    return out


def cam_at(t, f, sm, B, T0, SC, NF, shots):
    """Port of web/cam.js camAt: position, target (three.js axes, MMD units), fov, roll, blur, shot name, follow."""
    b = (t - T0) / B + 1e-4
    E = (NF / 30 - T0) / B
    i = 0
    while i < len(shots) - 1 and b >= shots[i + 1]['b']:
        i += 1
    s = shots[i]
    e = shots[i + 1]['b'] if i < len(shots) - 1 else E
    st = max(s['b'], -.1)
    u = cl((b - st) / max(.01, e - st))
    u = 1 - (1 - u) ** 1.7
    if s.get('snap'):
        u = 1 - math.exp(-(b - st) * 1.6)
    L = lambda a: a[0] + (a[1] - a[0]) * u if isinstance(a, (list, tuple)) else a
    c = sm[s['fo']][min(f, NF)]
    tg = Vector((c.x + L(s.get('x', 0)) * SC, L(s['y']) * SC if s['fo'] == 'c' else c.y + (1.2 + L(s['y'])) * SC, c.z))
    ph = b - math.floor(b)
    fov = L(s['f'])
    sp = L(s['s']) * SC * (1 - .022 * math.exp(-ph * 4))
    d = sp / 2 / math.tan(fov * D / 2)
    y, p = L(s['yw']) * D, L(s['p']) * D
    pos = Vector((tg.x + math.sin(y) * math.cos(p) * d, max(.6, tg.y + math.sin(p) * d), tg.z + math.cos(y) * math.cos(p) * d))
    return pos, tg, fov, L(s.get('r', 0)) * D * .6, int(L(s.get('d', 0))), s.get('n', '?'), s['fo']


def look(pos, tg, roll):
    """three.js Camera.lookAt with up = (sin roll, cos roll, 0): columns are the camera's x, y, z axes."""
    z = (pos - tg).normalized()
    x = Vector((math.sin(roll), math.cos(roll), 0)).cross(z)
    x = x.normalized() if x.length > 1e-6 else Vector((1, 0, 0))
    y = z.cross(x)
    return Matrix((x, y, z)).transposed()


def build(sc, arm, C, S, first):
    """Key the camera for clip frames 0..frames-1 and print the framing report. Returns the camera and the smoothed centre path."""
    NF, B, T0, shots = int(C['frames']), C['beat']['len'], C['beat']['first'], C['shots']
    jH, jC = common.bone(arm, '頭'), common.bone(arm, 'センター')
    feet = [p for p in (common.bone(arm, '左足首'), common.bone(arm, '右足首')) if p]
    if not jH or not jC:
        raise common.Stop('the model has no 頭 or センター bone, so the camera cannot follow her')
    SC = (common.B2T @ (arm.matrix_world @ arm.data.bones[jH.name].head_local)).y / S / 16.78

    # sample her head, centre and ankles on every frame (physics off: it doesn't move them, and would slow this down)
    rbw = sc.rigidbody_world
    was = rbw.enabled if rbw else None
    if rbw:
        rbw.enabled = False
    raw_c, raw_h, raw_f = [], [], []
    dg = bpy.context.evaluated_depsgraph_get()
    for f in range(NF + 1):
        sc.frame_set(first + f)
        ev = arm.evaluated_get(dg)
        mw = ev.matrix_world
        w = lambda pb: common.B2T @ (mw @ ev.pose.bones[pb.name].head) / S
        raw_c.append(w(jC)); raw_h.append(w(jH)); raw_f.append([w(p) for p in feet])
    if rbw:
        rbw.enabled = was
    sm = {'c': gauss(raw_c, 14), 'h': gauss(raw_h, 5), 'hs': gauss(raw_h, 14)}

    cd = bpy.data.cameras.new('PocketMMD Camera')
    cam = bpy.data.objects.new('PocketMMD Camera', cd)
    sc.collection.objects.link(cam)
    sc.camera = cam
    cd.sensor_fit, cd.sensor_height, cd.clip_start, cd.clip_end = 'VERTICAL', 24, .05, 500
    cd.dof.use_dof = True
    cam.rotation_mode = 'QUATERNION'
    rw, rh = sc.render.resolution_x, sc.render.resolution_y
    low = .80 if rh > rw else .90  # phone apps cover the bottom ~20% of a vertical video
    prev, rep = None, {}
    for f in range(NF):
        pos, tg, fov, roll, blur, name, fo = cam_at(f / 30, f, sm, B, T0, SC, NF, shots)
        R3 = look(pos, tg, roll)
        q = (common.T2B @ R3).to_quaternion()
        if prev is not None and prev.dot(q) < 0:
            q.negate()
        prev = q
        F = first + f
        cam.location = common.T2B @ (pos * S)
        cam.rotation_quaternion = q
        cam.keyframe_insert('location', frame=F)
        cam.keyframe_insert('rotation_quaternion', frame=F)
        cd.lens = 12 / math.tan(fov * D / 2)
        cd.keyframe_insert('lens', frame=F)
        cd.dof.focus_distance = (pos - tg).length * S
        cd.dof.aperture_fstop = FSTOP[max(0, min(4, blur))]
        cd.dof.keyframe_insert('focus_distance', frame=F)
        cd.dof.keyframe_insert('aperture_fstop', frame=F)
        if f % 3 == 0:  # framing: where head top, chin and feet land on screen (0 = top/left, 1 = bottom/right)
            tv = math.tan(fov * D / 2); th = tv * rw / rh
            def pt(p, dy):
                v = R3.transposed() @ (p + Vector((0, dy * SC, 0)) - pos)
                z = max(1e-6, -v.z)
                return .5 + v.x / z / th / 2, .5 - v.y / z / tv / 2
            o = rep.setdefault(f'{name} @{next((q_["b"] for q_ in shots if q_.get("n") == name), "?")}', dict(head=1, chin=0, feet=0, side=0))
            top, chin = pt(raw_h[f], 2.4), pt(raw_h[f], -.1)
            o['head'] = min(o['head'], top[1]); o['chin'] = max(o['chin'], chin[1]); o['side'] = max(o['side'], abs(top[0] - .5))
            if fo == 'c':
                o['feet'] = max([o['feet']] + [pt(p, -1.2)[1] for p in raw_f[f]])
    print(f'framing {C.get("ratio", "9:16")} (0 = top of screen, 1 = bottom; keep head top > .08, chin < {low:.2f}, feet < {low:.2f}, side < .30)')
    for k, o in rep.items():
        w = [m for m, bad in (('HEAD HIGH', o['head'] < .08), ('FACE LOW', o['chin'] > low), ('FEET LOW', o['feet'] > low), ('OFF CENTRE', o['side'] > .3)) if bad]
        print(' ', k.ljust(22), 'head %.2f chin %.2f feet %s side %.2f' % (o['head'], o['chin'], '%.2f' % o['feet'] if o['feet'] else '-', o['side']), ', '.join(w))
    centre = [common.T2B @ (c * S) for c in sm['c']]
    return cam, SC, centre

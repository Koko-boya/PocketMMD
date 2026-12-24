"""scene.py : builds the whole PocketMMD scene in Blender from PROJ/config.json and saves it as PROJ/scene.blend.

Through Blender MCP (execute_blender_code), in the person's open Blender, which should be a new empty file:
    import runpy; runpy.run_path(r"SKILL/scripts/blender/scene.py", init_globals={"PROJ": r"PROJ"}, run_name="__main__")
Headless, when MCP isn't connected:
    blender -b --python SKILL/scripts/blender/scene.py -- PROJ

It clears the scene first, so run it again after changing shots, ratio, length, PROJ/stage.py or the model.
Steps: model + motion (MMD Tools), physics, song, blinks and mouth, camera from the shots, stage, render settings, save."""
import bpy, os, sys, json, math, importlib, types
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
for p in (HERE, os.path.dirname(HERE)):
    if p not in sys.path:
        sys.path.insert(0, p)
import common, camera
importlib.reload(common); importlib.reload(camera)  # a live Blender keeps old copies of these modules
from pmx import vmd


def select(objs, active):
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = active


def clear(sc):
    if sc.rigidbody_world:
        try:
            bpy.ops.rigidbody.world_remove()
        except Exception as e:
            print('  (could not remove the old rigid body world:', e, ')')
    for o in list(sc.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for c in list(sc.collection.children_recursive):
        bpy.data.collections.remove(c)
    if sc.sequence_editor:
        st = common.strips(sc.sequence_editor)
        for s in list(st):
            st.remove(s)
    for blocks in (bpy.data.meshes, bpy.data.armatures, bpy.data.cameras, bpy.data.lights, bpy.data.materials, bpy.data.actions, bpy.data.images, bpy.data.sounds):
        for b in list(blocks):
            if b.users == 0:
                blocks.remove(b)


def import_vmd(path, S):
    try:
        bpy.ops.mmd_tools.import_vmd(filepath=path, scale=S, margin=common.MARGIN, update_scene_settings=False)
    except TypeError:  # older MMD Tools
        bpy.ops.mmd_tools.import_vmd(filepath=path, scale=S, margin=common.MARGIN)


def face(P, C, meshes, first):
    """Blinks, winks and an audio-driven mouth, only where the motion has none of its own."""
    M = dict(vmd(os.path.join(P, C['motion']))[2])
    if C.get('lips'):
        M.update(vmd(os.path.join(P, C['lips']))[2])
    has = lambda k: len(M.get(k, [])) > 2

    def kb(*names):
        for n in names:
            for o in meshes:
                k = o.data.shape_keys
                if k and n in k.key_blocks:
                    return k.key_blocks[n]

    def key(block, pts):
        for F, v in pts:
            block.value = v
            block.keyframe_insert('value', frame=F)

    done = []
    b = kb('まばたき')
    if b and not has('まばたき'):
        for t in C.get('blinks', []):
            F = first + round(t * 30); key(b, [(F - 2, 0), (F, 1), (F + 1, 1), (F + 4, 0)])
        done.append('blinks')
    wk = kb('ウィンク', 'ウィンク２', 'ウィンク右')
    if wk and not has(wk.name):
        for s, e in C.get('winks', []):
            S0, E0 = first + round(s * 30), first + round(e * 30); key(wk, [(S0 - 3, 0), (S0, 1), (E0, 1), (E0 + 3, 0)])
        done.append('winks')
    if not any(has(k) for k in 'あいうえお'):
        lip = json.load(open(os.path.join(P, 'data', 'perf.json'), encoding='utf-8'))['lip']
        for k, arr in lip.items():
            blk = kb(k)
            if blk:
                key(blk, [(first + i, round(v, 3)) for i, v in enumerate(arr) if i % 2 == 0])
        done.append('mouth from loudness (approximate)')
    print('face:', ', '.join(done) or "the motion's own keys")


class Stage(types.SimpleNamespace):
    """What PROJ/stage.py's build(x) receives. Numbers in U (one MMD unit at her size, in metres)."""

    def link(self, ob):
        self.col.objects.link(ob)
        return ob

    def mesh(self, name, verts, faces, mat=None):
        me = bpy.data.meshes.new(name)
        me.from_pydata(verts, [], faces)
        me.update()
        if mat:
            me.materials.append(mat)
        return self.link(bpy.data.objects.new(name, me))

    def box(self, name, centre, size, mat=None):
        cx, cy, cz = centre; sx, sy, sz = (s / 2 for s in size)
        v = [(cx + a * sx, cy + b * sy, cz + c * sz) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]
        f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
        return self.mesh(name, v, f, mat)

    def disc(self, name, radius, mat=None, z=0.0, segs=96):
        v = [(0, 0, z)] + [(radius * math.cos(2 * math.pi * i / segs), radius * math.sin(2 * math.pi * i / segs), z) for i in range(segs)]
        return self.mesh(name, v, [(0, 1 + i, 1 + (i + 1) % segs) for i in range(segs)], mat)

    def arc(self, name, radius, height, a0, a1, mat=None, segs=72, z=0.0):
        """Curved wall around her; angle 0 is straight behind her (+Y), faces point inward."""
        v = []
        for i in range(segs + 1):
            a = math.radians(a0 + (a1 - a0) * i / segs)
            v += [(radius * math.sin(a), radius * math.cos(a), z), (radius * math.sin(a), radius * math.cos(a), z + height)]
        return self.mesh(name, v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(segs)], mat)

    def material(self, name):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        for n in list(nt.nodes):
            if n.type != 'OUTPUT_MATERIAL':
                nt.nodes.remove(n)
        return m, nt

    @staticmethod
    def output(nt):
        return next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')

    def emission(self, name, color, strength=1.0):
        m, nt = self.material(name)
        e = nt.nodes.new('ShaderNodeEmission')
        e.inputs['Color'].default_value = (*color, 1); e.inputs['Strength'].default_value = strength
        nt.links.new(e.outputs[0], self.output(nt).inputs['Surface'])
        return m, e

    def principled(self, name, color, roughness=.5, metallic=0.0):
        m, nt = self.material(name)
        b = nt.nodes.new('ShaderNodeBsdfPrincipled')
        b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Roughness'].default_value = roughness; b.inputs['Metallic'].default_value = metallic
        nt.links.new(b.outputs[0], self.output(nt).inputs['Surface'])
        return m

    def light(self, name, kind, location, watts, color=(1, 1, 1), size=None, target=None):
        ld = bpy.data.lights.new(name, kind)
        ld.energy, ld.color = watts, color
        if size and kind == 'AREA':
            ld.size = size
        ob = self.link(bpy.data.objects.new(name, ld))
        ob.location = location
        tgt = Vector(target) if target else Vector((0, 0, 12 * self.U))
        ob.rotation_mode = 'QUATERNION'
        ob.rotation_quaternion = (tgt - Vector(location)).to_track_quat('-Z', 'Y')
        return ob

    @staticmethod
    def key(owner, attr, frame, value):
        """Set and keyframe a property, e.g. key(node.inputs['Strength'], 'default_value', F, 8)."""
        setattr(owner, attr, value)
        owner.keyframe_insert(attr, frame=frame)

    def mood(self, F):
        """Palette colour at a scene frame."""
        p = self.palette
        if F <= p[0][0]:
            return p[0][1]
        for (f0, c0), (f1, c1) in zip(p, p[1:]):
            if F <= f1:
                u = (F - f0) / max(1e-6, f1 - f0)
                return [a + (b - a) * u for a, b in zip(c0, c1)]
        return p[-1][1]


def stage(P, C, sc, S, SC, first, last, cam, centre):
    col = bpy.data.collections.new('Stage')
    sc.collection.children.link(col)
    B = C['beat']['len'] * 30
    beats, b = [], 0
    while common.beat_frame(C, b, first) <= last:
        beats.append(common.beat_frame(C, b, first)); b += 1
    pal = sorted((common.beat_frame(C, k, first), c) for k, c in C.get('palette', [[0, [.4, .3, .7]]]))
    x = Stage(bpy=bpy, sc=sc, C=C, col=col, S=S, SC=SC, U=SC * S, first=first, last=last, fps=30, beat=B,
              beats=beats, drop=common.beat_frame(C, C['beat']['drop'], first), palette=pal, camera=cam, centre=centre)
    path = os.path.join(P, 'stage.py')
    src = path if os.path.exists(path) else os.path.join(HERE, 'stage_default.py')
    mod = types.ModuleType('pocketmmd_stage'); mod.__file__ = src
    exec(compile(open(src, encoding='utf-8').read(), src, 'exec'), mod.__dict__)
    mod.build(x)
    print('stage:', 'PROJ/stage.py' if src == path else 'built-in (a fallback: design PROJ/stage.py)', '|', len(col.all_objects), 'objects')


def main():
    P = common.project(globals())
    C = common.load(P)
    common.need(C, 'motion_frames', 'run check_files.py first')
    common.need(C, 'beat', 'run sync.py first')
    try:
        bpy.ops.mmd_tools.import_model.get_rna_type()
    except Exception:
        raise common.Stop('MMD Tools is not enabled in this Blender: blender -c extension install -s -e mmd_tools')
    sc = bpy.context.scene
    clear(sc)
    S = common.scale(C)
    first, last = common.frames(C)

    r = sc.render
    r.fps, r.fps_base = 30, 1
    r.resolution_x, r.resolution_y = common.dims(C, int(C.get('short', 1080)))
    r.resolution_percentage = 100
    r.engine = common.engine(C.get('engine'))
    common.setp(sc.view_settings, 'view_transform', 'Standard')  # keeps toon colours as painted
    common.setp(sc.eevee, 'use_raytracing', True)  # floor reflections (Eevee 4.2+)
    common.setp(sc.eevee, 'taa_render_samples', 32)

    bpy.ops.mmd_tools.import_model(filepath=os.path.join(P, C['model']), scale=S)
    root, arm, meshes = common.model(sc)
    for o in root.children_recursive:
        if getattr(o, 'mmd_type', 'NONE') not in ('NONE', 'ROOT') or o.type == 'EMPTY':
            o.hide_render = True  # rigid bodies, joints and helpers
    select([root, arm] + meshes, root)
    import_vmd(os.path.join(P, C['motion']), S)
    if C.get('lips'):
        select(meshes, meshes[0])
        import_vmd(os.path.join(P, C['lips']), S)

    mr = getattr(root, 'mmd_root', None)
    if mr is not None and not getattr(mr, 'is_built', True):
        select([root], root)
        try:
            bpy.ops.mmd_tools.build_rig()
        except Exception as e:
            print('!! physics build failed:', e)
    rbw = sc.rigidbody_world
    if rbw:
        rbw.point_cache.frame_start = max(1, first - int(C.get('preroll', 60)))
        rbw.point_cache.frame_end = last
    sc.frame_start, sc.frame_end = first, last

    se = sc.sequence_editor or sc.sequence_editor_create()
    common.strips(se).new_sound('song', os.path.join(P, 'data', 'clip.wav'), 1, first)

    face(P, C, meshes, first)
    cam, SC, centre = camera.build(sc, arm, C, S, first)
    stage(P, C, sc, S, SC, first, last, cam, centre)

    sc.frame_set(first)
    out = os.path.join(P, 'scene.blend')
    bpy.ops.wm.save_as_mainfile(filepath=out)
    if not bpy.app.background:  # show the shot in the person's viewport
        for win in bpy.context.window_manager.windows:
            for a in win.screen.areas:
                if a.type == 'VIEW_3D':
                    a.spaces.active.region_3d.view_perspective = 'CAMERA'
                    a.spaces.active.shading.type = 'MATERIAL'
    print(f'scene: {r.resolution_x}x{r.resolution_y} {r.engine}, frames {first}-{last} ({C["frames"]} = {C["frames"] / 30:.1f} s),',
          f'physics {"on" if rbw else "off"}, her size {SC:.2f} | saved {out}')
    if C.get('look') != 'given':  # nudge: the built-in look is a fallback, not a design
        todo = []
        if not os.path.exists(os.path.join(P, 'stage.py')):
            todo.append('the stage is still the built-in one: design your own in PROJ/stage.py (references/blender.md)')
        auto = os.path.join(P, 'data', 'auto_shots.json')
        if os.path.exists(auto) and json.load(open(auto, encoding='utf-8')) == C['shots']:
            todo.append('the shots are still the automatic ones: plan them from the dance')
        if not C.get('concept'):
            todo.append('no "concept" in config.json: write the one-line idea first')
        for t in todo:
            print('TO DO ', t)
        if todo:
            print('(if the person chose this look themselves, set "look": "given")')


if __name__ == '__main__':
    main()

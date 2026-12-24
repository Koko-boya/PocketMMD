"""The built-in stage: a curved glowing wall, a ring of pillars that pulse on the beat, a glossy floor and three lights.
It exists so the pipeline runs on the first try. It is a fallback, not a design: write PROJ/stage.py instead
(contract in references/blender.md)."""
import bpy, math


def build(x):
    U = x.U  # metres per MMD unit at her size: she is about 20 U tall, her head bone at 16.8 U

    # world: almost black, tinted by the first palette colour
    w = x.sc.world or bpy.data.worlds.new('PocketMMD World')
    x.sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes.get('Background')
    if bg:
        bg.inputs[0].default_value = (*[c * .04 for c in x.palette[0][1]], 1)
        bg.inputs[1].default_value = 1

    # floor: dark and glossy, so the set and her rim light reflect in it
    floor = x.disc('Floor', 160 * U, x.principled('Floor', (.012, .010, .016), roughness=.22))

    # curved back wall: glow rises from the floor and fades out above her, coloured by the palette
    m, nt = x.material('Wall')
    tc, sep, ramp = nt.nodes.new('ShaderNodeTexCoord'), nt.nodes.new('ShaderNodeSeparateXYZ'), nt.nodes.new('ShaderNodeValToRGB')
    mul, em, rgb = nt.nodes.new('ShaderNodeMath'), nt.nodes.new('ShaderNodeEmission'), nt.nodes.new('ShaderNodeRGB')
    nt.links.new(tc.outputs['Generated'], sep.inputs[0]); nt.links.new(sep.outputs['Z'], ramp.inputs['Fac'])
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[0].color = 0.0, (.35, .35, .35, 1)
    ramp.color_ramp.elements[1].position, ramp.color_ramp.elements[1].color = .45, (0, 0, 0, 1)
    ramp.color_ramp.elements.new(.10).color = (1, 1, 1, 1)
    mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = .45  # keep the wall well under her brightness
    nt.links.new(ramp.outputs['Color'], mul.inputs[0]); nt.links.new(mul.outputs[0], em.inputs['Strength'])
    nt.links.new(rgb.outputs[0], em.inputs['Color']); nt.links.new(em.outputs[0], x.output(nt).inputs['Surface'])
    for F, col in x.palette:
        x.key(rgb.outputs[0], 'default_value', F, (*col, 1))
    x.arc('Back wall', radius=50 * U, height=95 * U, a0=-105, a1=105, mat=m)

    # pillars in a half ring behind her, pulsing on every beat and flashing on the drop
    pm, pem = x.emission('Pillars', (1, .55, .85), .5)
    for i in range(11):
        a = math.radians(-75 + i * 15)
        x.box(f'Pillar {i}', (math.sin(a) * 30 * U, math.cos(a) * 30 * U, 22 * U), (.6 * U, .6 * U, 44 * U), pm)
    for k, F in enumerate(x.beats):
        peak = 8 if abs(F - x.drop) < 1 else (3 if k % 2 == 0 else 2)
        x.key(pem.inputs['Strength'], 'default_value', F, peak)
        x.key(pem.inputs['Strength'], 'default_value', F + x.beat * .6, .5)

    # lights: soft key from the front, two coloured rims from behind
    x.light('Key', 'AREA', (0, -40 * U, 30 * U), 120, (1, .97, .95), size=20 * U)
    x.light('Rim right', 'AREA', (24 * U, 18 * U, 22 * U), 120, (1, .5, .8), size=10 * U)
    x.light('Rim left', 'AREA', (-24 * U, 18 * U, 22 * U), 120, (.45, .7, 1), size=10 * U)

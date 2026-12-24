#!/usr/bin/env python3
"""check_files.py PROJECT MODEL.pmx MOTION.vmd  -> report + starter PROJECT/config.json (paths must be inside PROJECT)

Reports the model comment, missing textures, required bones, the motion's length and whether it has lip and blink keys.
Blender's MMD Tools does the materials, so unlike the web version nothing is written about them."""
import sys, os, json
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pmx import Pmx, vmd

proj, mp, vp = [os.path.abspath(x) for x in sys.argv[1:4]]
rel = lambda p: os.path.relpath(p, proj).replace(os.sep, '/')
assert not rel(mp).startswith('..') and not rel(vp).startswith('..'), 'model and motion must be inside the project folder'

m = Pmx(mp); root = os.path.dirname(mp)
print('MODEL', m.head[1] or m.head[0], '| tris', m.nf, '| bones', len(m.bones), '| rigid bodies', len(m.rigid))
print('model comment:\n ', (m.head[3] or m.head[2])[:900].replace('\r\n', '\n  '))

def find(t):  # case-insensitive lookup, as MMD on Windows does
    q = root
    for part in t.replace('\\', '/').split('/'):
        if not os.path.isdir(q): return None
        hit = next((x for x in os.listdir(q) if x.lower() == part.lower()), None)
        if hit is None: return None
        q = os.path.join(q, hit)
    return q

miss = sorted({t for _, t, *_ in m.mats if t and not find(t)})
print('MISSING TEXTURES (they will render pink or white):' if miss else 'textures: all found', miss or '')
print('materials:', len(m.mats), '| hidden (alpha 0):', [a for a, t, d, *_ in m.mats if d[3] < .02] or 'none')

nb = {b[0] for b in m.bones}; nm = {x[0] for x in m.morphs}
need = ['センター', '頭', '首', '上半身', '左足首', '右足首']
print('required bones missing:', [x for x in need if x not in nb] or 'none')

n, B, M, c, ik = vmd(vp); last = max([k[0] for v in B.values() for k in v] + [0]); mv = [k for k, v in B.items() if len(v) > 1]
print('MOTION made for', repr(n), '| frames', last + 1, f'= {last / 30:.1f}s | moving bones', len(mv), '| missing on model:', [k for k in mv if k not in nb] or 'none')
if not B and c: print('!! this is a CAMERA file, not a dance')
print('lip morphs with keys in motion:', [k for k in 'あいうえお' if len(M.get(k, [])) > 2] or 'none (audio-driven mouth will be used)')
print('blink keys in motion:', 'yes' if len(M.get('まばたき', [])) > 2 else 'no (blinks will be added)')
print('expression morphs on model:', [k for k in ('まばたき', 'ウィンク', 'ウィンク２', 'にっこり', '笑い', 'あ', 'い', 'う', 'え', 'お') if k in nm])

cf = os.path.join(proj, 'config.json')
cfg = json.load(open(cf, encoding='utf-8')) if os.path.exists(cf) else {}
cfg.update(model=rel(mp), motion=rel(vp), motion_frames=last + 1)
cfg.setdefault('blender_scale', 0.08); cfg.setdefault('preroll', 60)
json.dump(cfg, open(cf, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('wrote', cf)

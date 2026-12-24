#!/usr/bin/env python3
"""check_files.py PROJECT MODEL.pmx MOTION.vmd  -> report + starter PROJECT/config.json (paths must be inside PROJECT)"""
import sys,os,re,json,glob
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from pmx import Pmx,vmd
import numpy as np
from PIL import Image
proj,mp,vp=[os.path.abspath(x) for x in sys.argv[1:4]]; rel=lambda p:os.path.relpath(p,proj).replace(os.sep,'/')
assert not rel(mp).startswith('..') and not rel(vp).startswith('..'),'model and motion must be inside the project folder'
m=Pmx(mp); root=os.path.dirname(mp); print('MODEL',m.head[1] or m.head[0],'| tris',m.nf,'| bones',len(m.bones),'| rigid bodies',len(m.rigid)); print('model comment:\n ',(m.head[3] or m.head[2])[:900].replace('\r\n','\n  '))
def find(t):
    q=root
    for part in t.replace('\\','/').split('/'):
        if not os.path.isdir(q): return None
        hit=next((x for x in os.listdir(q) if x.lower()==part.lower()),None)
        if hit is None: return None
        q=os.path.join(q,hit)
    return q
allimg=[p for p in glob.glob(root+'/**/*',recursive=True) if p.lower().endswith(('.png','.jpg','.jpeg','.tga','.bmp','.dds'))]
os.makedirs(proj+'/data/tex',exist_ok=True)
def web(p): # browsers cannot read tga/bmp/dds
    if p.lower().endswith(('.png','.jpg','.jpeg')): return rel(p)
    o=proj+'/data/tex/'+re.sub(r'\W+','_',os.path.relpath(p,root))+'.png'; Image.open(p).convert('RGBA').save(o); return rel(o)
mats={}; miss=[]; used=[]
def kind(n):
    n=n.lower()
    if re.search(r'eye|目|瞳|眉|まつ|睫|白目|星|brow|lash|iris|highlight|ハイライト',n): return 'eye'
    if re.search(r'hair|髪|发|髮|bang|前髪',n): return 'hair'
    if re.search(r'face|顔|颜|脸|臉|口|mouth|歯|teeth|舌|tongue',n): return 'face'
    return 'body'
lights=[p for p in allimg if re.search(r'light_?map',os.path.basename(p),re.I)]; ramps=[p for p in allimg if re.search(r'ramp',os.path.basename(p),re.I)]
for i,(name,t,diff,fl,fc) in enumerate(m.mats):
    k=kind(name); e=dict(kind=k,double=bool(fl&1) or k=='hair' or bool(re.search(r'(_D|両面|double)$',name,re.I)),diffuse=[round(x,3) for x in diff],alpha='none',outline={'body':1,'hair':1,'face':.55,'eye':0}[k])
    if t:
        p=find(t)
        if not p: miss.append((name,t))
        else:
            e['tex']=web(p); used.append(p); im=Image.open(p)
            if im.mode in('RGBA','LA','PA') or 'transparency' in im.info:
                a=np.asarray(im.convert('RGBA').resize((512,512)))[...,3]; op=(a>240).mean()
                if op<.10: e['alpha']='blush' if k in('face','eye') else 'emission'   # alpha used as data, not opacity
                elif (a<250).mean()>.002: e['alpha']='blend'
            b=os.path.basename(p); pre=re.split(r'_(?:Color|Diffuse|D)\b|_Color',b,flags=re.I)[0]
            l=next((x for x in lights if os.path.basename(x).startswith(pre+'_')),None); r=[x for x in ramps if os.path.basename(x).startswith(pre+'_')]; r=next((x for x in r if 'cool' in x.lower()),r[0] if r else None)
            if l and k in('body','hair'): e['light']=web(l); lights_used=used.append(l)
            if l and r and k in('body','hair'): e['ramp']=web(r); e['rows']=max(1,Image.open(r).size[1]//2)
    if diff[3]<.02: e['hide']=True
    mats[name if name not in mats else f'{name}#{i}']=e
left=[x for x in lights if x not in used]
for e in mats.values():
    if e['kind']=='face' and left: e['light']=web(next((x for x in left if 'face' in x.lower()),left[0]))
print('MISSING TEXTURES' if miss else 'textures: all found',miss or '')
for k,e in mats.items(): print('  material',k,{x:y for x,y in e.items() if x not in('diffuse',)})
nb={b[0] for b in m.bones}; nm={x[0] for x in m.morphs}; need=['センター','頭','首','上半身','左足首','右足首']; print('required bones missing:',[x for x in need if x not in nb] or 'none')
n,B,M,c,ik=vmd(vp); last=max([k[0] for v in B.values() for k in v]+[0]); mv=[k for k,v in B.items() if len(v)>1]
print('MOTION made for',repr(n),'| frames',last+1,f'= {last/30:.1f}s | moving bones',len(mv),'| missing on model:',[k for k in mv if k not in nb] or 'none')
if not B and c: print('!! this is a CAMERA file, not a dance')
print('lip morphs with keys in motion:',[k for k in 'あいうえお' if len(M.get(k,[]))>2] or 'none (audio-driven mouth will be used)'); print('expression morphs on model:',[k for k in('まばたき','ウィンク','にっこり','にこり','笑い','優しい','上','あ','い','う','え','お') if k in nm])
cf=proj+'/config.json'; cfg=json.load(open(cf)) if os.path.exists(cf) else {}
cfg.update(model=rel(mp),motion=rel(vp),motion_frames=last+1,materials=mats); cfg.setdefault('motif','heart'); cfg.setdefault('confetti',True); cfg.setdefault('eye_contact',.92); cfg.setdefault('fix_chains','auto')
json.dump(cfg,open(cf,'w'),ensure_ascii=False,indent=1); print('wrote',cf,'- check each material kind before rendering')

#!/usr/bin/env python3
"""moves.py PROJECT [blocked] : what the dance does on each beat, so shots can be planned around it. Run after build.mjs.
'blocked' prints only where an arm covers the face from the current cameras."""
import numpy as np,json,sys,os
from scipy.ndimage import gaussian_filter1d as G
P=sys.argv[1]; C=json.load(open(P+'/config.json')); n=json.load(open(P+'/data/names.json'))['names']; ix=n.index; N=C['frames']+1; B=np.fromfile(P+'/data/bake.bin','f').reshape(N,len(n),4,4).astype(float); p=lambda b:B[:,ix(b),3,:3]
hd=p('頭'); SC=(hd[:,1].max())/16.9; L,T0=C['beat']['len'],C['beat']['first']; fr=lambda b:int(np.clip(round((T0+b*L)*30),0,N-2)); up,fw=B[:,ix('頭'),1,:3],B[:,ix('頭'),2,:3]; face=hd+up*.9*SC+fw*.7*SC
ch=B[:,ix('上半身2' if '上半身2' in n else '上半身'),2,:3]; yaw=np.degrees(np.arctan2(ch[:,0],ch[:,2]))
arms=[[p(s+'ひじ'),p(s+'手首'),p(s+'中指３') if s+'中指３' in n else p(s+'手首')] for s in '左右' if s+'ひじ' in n]
def hits(cam):
    d=face-cam; D=np.linalg.norm(d,axis=1); d/=D[:,None]; bad=np.zeros(N,bool)
    for a in arms:
        for q0,q1 in zip(a,a[1:]):
            for u in np.linspace(0,1,6):
                q=q0+(q1-q0)*u-cam; t=(q*d).sum(1); bad|=(np.linalg.norm(q-d*t[:,None],axis=1)<.62*SC)&(t<D-.1*SC)
    return bad
if os.path.exists(P+'/data/cams.json'):
    bad=hits(np.array(json.load(open(P+'/data/cams.json')))); sh=C['shots']; out=[]
    for i,s in enumerate(sh):
        a=fr(max(0,s['b'])); b=fr(sh[i+1]['b']) if i+1<len(sh) else N-1; k=bad[a:b]
        if k.mean()>.12: out.append(f"  {s['n']} @{s['b']}: arm over the face {k.mean()*100:.0f}% of the shot, frames {a+int(np.argmax(k))}-{a+len(k)-1-int(np.argmax(k[::-1]))}")
    print('face covered by an arm:' if out else 'face covered by an arm: nothing long'); print('\n'.join(out)) if out else None
if len(sys.argv)>2: sys.exit()
v=sum(np.linalg.norm(np.gradient(G(p(b),1,axis=0),axis=0),axis=1) for b in('左手首','右手首','左足首','右足首','頭')); wy=np.maximum(p('左手首')[:,1],p('右手首')[:,1]); fy=[p(s+'足首')[:,1]-p(s+'足首')[:,1].min() for s in '左右']; w=np.linalg.norm(p('左手首')-p('右手首'),axis=1); nb=int((N/30-T0)/L)
clear={}
c=p('センター'); 
for y in range(-60,61,15): clear[y]=~hits(hd+np.array([np.sin(np.radians(y)),0,np.cos(np.radians(y))])*40*SC)
print('beat  time   chest faces   energy  what happens                       yaw angles with a clear face')
for b in range(nb):
    a,z=fr(b),max(fr(b)+1,fr(b+1)); m=slice(a,z); t=[]
    if wy[m].max()>hd[m,1].max()+1.8*SC: t.append('hands high')
    if w[m].max()>11*SC: t.append('arms wide')
    if max(f[m].max() for f in fy)>2.2*SC: t.append('leg lift')
    if max(fy[0][m].max(),fy[1][m].max())>4*SC: t[-1]='HIGH KICK'
    if abs(c[z-1]-c[a])[[0,2]].max()>1.3*SC: t.append('travels')
    if np.ptp(np.unwrap(np.radians(yaw[m])))>.6: t.append('turns')
    e=v[m].mean()/v.mean(); ok=[y for y in clear if clear[y][m].mean()>.85]
    print(f"{b:4d} {T0+b*L:6.2f}s {yaw[m].mean():+6.0f} deg    {'#'*int(min(8,round(e*3))):8s} {', '.join(t) or '-':34s} {ok if ok else 'none - go wide or cut away'}"+('   <- drop' if b==C['beat']['drop'] else ''))
print(f'final pose: chest faces {yaw[-15:].mean():+.0f} deg, so a yaw near that sees her front'); 

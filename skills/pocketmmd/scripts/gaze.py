#!/usr/bin/env python3
"""gaze.py PROJECT [report] : turns neck and head towards the camera within natural limits, keeping the dance's quick head accents."""
import numpy as np,json,sys
from scipy.spatial.transform import Rotation as Ro
from scipy.ndimage import gaussian_filter1d as G
P=sys.argv[1]; C=json.load(open(P+'/config.json')); J=json.load(open(P+'/data/names.json')); n=J['names']; par=J['par']; ix=n.index; N=C['frames']+1; cam=np.array(json.load(open(P+'/data/cams.json')))
load=lambda p:np.fromfile(P+'/data/'+p,'f').reshape(N,len(n),4,4).astype(float); rm=lambda B,j:np.transpose(B[:,j,:3,:3],(0,2,1))
def err(B):
    H=rm(B,ix('頭')); d=cam-(B[:,ix('頭'),3,:3]+H[:,:,1]*.9); d/=np.linalg.norm(d,axis=1)[:,None]; return np.degrees(np.arccos(np.clip((H[:,:,2]*d).sum(1),-1,1))),H,d
st=lambda a:'median %.1f, p90 %.1f, max %.1f deg off the lens'%(np.median(a),np.percentile(a,90),a.max())
if len(sys.argv)>2:
    B=load('bake.bin'); a,H,_=err(B); w=np.array([np.degrees(Ro.from_matrix(H[i+1]@H[i].T).magnitude()) for i in range(N-1)]); print('eye contact now:',st(a),'| fastest head turn %.1f deg/frame at frame %d'%(w.max(),w.argmax())); sys.exit()
B=load('bake.bin'); a,H,d=err(B); F=H[:,:,2]; ch=rm(B,ix('上半身2' if '上半身2' in n else '上半身')); print('dance as is:',st(a))
ax=np.cross(F,d); ax/=np.linalg.norm(ax,axis=1)[:,None]+1e-9; w=1-np.clip((a-85)/45,0,1); w=w*w*(3-2*w)   # let go when she faces away
v=G(ax*(np.radians(a)*C.get('eye_contact',.92)*w)[:,None],2.6,axis=0)
for _ in range(4):
    for f in range(N):
        for _ in range(60):
            l=ch[f].T@Ro.from_rotvec(v[f]).as_matrix()@H[f]; yaw=np.degrees(np.arctan2(l[0,2],l[2,2])); pit=np.degrees(np.arcsin(np.clip(l[1,2],-1,1)))
            if (abs(yaw)<=68 and abs(pit)<=42) or np.linalg.norm(v[f])<.01: break
            v[f]*=.985
    v=G(v,2.2,axis=0)
nk=ix('首'); N0=rm(B,nk); PN=rm(B,par[nk]); direct=par[ix('頭')]==nk; qn=[];qh=[]
for f in range(N):
    Hn=Ro.from_rotvec(v[f]).as_matrix()@H[f]; nn=Ro.from_rotvec(v[f]*.4).as_matrix()@N0[f] if direct else N0[f]; hp=nn if direct else rm(B[f:f+1],par[ix('頭')])[0]
    qn.append(Ro.from_matrix(PN[f].T@nn).as_quat()); qh.append(Ro.from_matrix(hp.T@Hn).as_quat())
for q in(qn,qh):
    for i in range(1,N):
        if q[i]@q[i-1]<0: q[i]=-q[i]
o={'頭':np.array(qh).ravel().round(6).tolist()}
if direct: o['首']=np.array(qn).ravel().round(6).tolist()
json.dump(o,open(P+'/data/look.json','w'))

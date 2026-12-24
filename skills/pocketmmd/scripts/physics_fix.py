#!/usr/bin/env python3
"""physics_fix.py PROJECT : finds physics chains that stretched apart and re-simulates them (gravity, bones' own lengths, body/skirt/floor collision).
bake0.bin -> bake.bin. config "fix_chains": "auto", "off" or a list of root bone names."""
import numpy as np,json,sys
P=sys.argv[1]; C=json.load(open(P+'/config.json')); J=json.load(open(P+'/data/names.json')); n=J['names']; par=J['par']; R=np.array(J['rest'],float); phys=set(J['phys']); N=C['frames']+1
B=np.fromfile(P+'/data/bake0.bin','f').reshape(N,len(n),4,4).astype(float); X0=B[:,:,3,:3]; kids={}
for i,p in enumerate(par): kids.setdefault(p,[]).append(i)
def y0(i):
    y=0
    while i>=0: y+=R[i][1]; i=par[i]
    return y
SC=y0(n.index('頭'))/16.78; st={}
for i in phys:
    p=par[i]; L=np.linalg.norm(R[i])
    if p>=0 and L>.02: st[i]=float((np.linalg.norm(X0[:,i]-X0[:,p],axis=1)/L).max())
print('most stretched physics bones:',[(n[i],round(v,2)) for i,v in sorted(st.items(),key=lambda t:-t[1])[:6]],'(1 = rest length; hair and skirt up to ~2 is normal)')
roots=[]; fc=C.get('fix_chains','auto')
if isinstance(fc,list): roots=[n.index(x) for x in fc if x in n]
elif fc=='auto':
    for i,v in st.items():
        if v<3: continue
        while par[i] in phys: i=par[i]
        if i not in roots: roots.append(i)
def chain(i):
    c=[i]
    while len(kids.get(c[-1],[]))==1: c.append(kids[c[-1]][0])
    return c
def rot(a,b):
    a=a/np.linalg.norm(a); b=b/np.linalg.norm(b); v=np.cross(a,b); c=a@b
    if c<-.9999: return np.diag([1,-1,-1.])
    K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+K+K@K/(1+c)
def cap(X,a,b,ra,rb):
    ab=b-a; u=np.clip(((X-a)@ab)/(ab@ab+1e-9),0,1)[:,None]; q=a+ab*u; d=X-q; l=np.linalg.norm(d,axis=1,keepdims=True)+1e-9; r=ra+(rb-ra)*u; return np.where(l<r,q+d/l*r,X)
body=[n.index(x) for x in('下半身','左足','左ひざ','左足首','右足','右ひざ','右足首') if x in n]
for root in roots:
    I=chain(root); m=len(I); pa=par[root]
    if m<3: print('skip short chain',n[root]); continue
    seg=np.linalg.norm(R[I[1:]],axis=1); tr=lambda M:R[root]@M[:3,:3]+M[3,:3]; d0=R[I[1]]/seg[0]; X=np.array([tr(B[0][pa])+(d0@B[0][pa][:3,:3])*seg[:k].sum() for k in range(m)]); O=X.copy(); sub=8; dt=1/30/sub; out=np.zeros((N,m,3))
    for f in range(-60,N):
        for s in range(sub):
            t=max(0,f-1+(s+1)/sub); a=int(min(t,N-2)); u=min(1,t-a); M0,M1=B[a],B[a+1]; Lp=lambda j:M0[j][3,:3]*(1-u)+M1[j][3,:3]*u
            rp=tr(M0[pa])*(1-u)+tr(M1[pa])*u; fd=(d0@M0[pa][:3,:3])*(1-u)+(d0@M1[pa][:3,:3])*u; fd/=np.linalg.norm(fd)
            w=np.sin((f+s/sub)*.13+np.arange(m)*.35)[:,None]*np.array([3.,0,1.5])*SC; V=(X-O)*.985; O=X.copy(); X=X+V+(np.array([0,-55.*SC,0])+w)*dt*dt
            if len(body)==7: P7=[Lp(j) for j in body]; mid=(P7[1]+P7[4])/2; kn=(P7[2]+P7[5])/2
            for _ in range(14):
                X[0]=rp; X[1]=X[1]*.5+(rp+fd*seg[0])*.5
                for k in range(m-1):
                    e=X[k+1]-X[k]; l=np.linalg.norm(e)+1e-9; c=e*(l-seg[k])/l
                    if k==0: X[1]-=c
                    else: X[k]+=c*.5; X[k+1]-=c*.5
                for k in range(m-2):
                    e=X[k+2]-X[k]; l=np.linalg.norm(e)+1e-9; mn=(seg[k]+seg[k+1])*.93
                    if l<mn: c=e/l*(mn-l)*.25; X[k+2]+=c; X[k]-=c*(k>0)
                if len(body)==7 and rp[1]<P7[0][1]+4*SC:
                    Y=cap(X,P7[0]+np.array([0,2.2*SC,0]),mid,1.25*SC,1.7*SC); Y=cap(Y,mid,mid+(kn-mid)*.85,1.7*SC,3.3*SC)
                    for k_,an in((2,3),(5,6)): Y=cap(Y,P7[k_],P7[an],.65*SC,.5*SC)
                    X[2:]=Y[2:]
                X[:,1]=np.maximum(X[:,1],.12*SC)
        if f>=0: out[f]=X
    for f in range(N):
        Gm=B[f][pa][:3,:3].T
        for k in range(m):
            if k<m-1: Gm=rot(Gm@R[I[k+1]],out[f,k+1]-out[f,k])@Gm
            M=np.eye(4); M[:3,:3]=Gm.T; M[3,:3]=out[f,k]; B[f][I[k]]=M
    ln=np.linalg.norm(np.diff(out,axis=1),axis=2).sum(1); print('re-simulated',n[root],f'({m} bones): length {ln.min():.2f}-{ln.max():.2f}, rest {seg.sum():.2f}')
B.astype('f').tofile(P+'/data/bake.bin')
for s in '左右':
    if s+'つま先' in n and s+'足首' in n:
        a=B[:,n.index(s+'つま先'),3,:3]; k=B[:,n.index(s+'足首'),3,1]; v=np.linalg.norm(np.diff(a[:,[0,2]],axis=0),axis=1); dn=(k[1:]<k.min()+.4*SC)&(k[:-1]<k.min()+.4*SC); print('foot',s,'planted',int(dn.sum()),'frames, median slide %.3f units/frame'%(np.median(v[dn]) if dn.any() else 0),'| lowest toe %.2f'%a[:,1].min())
print('nan' if np.isnan(B).any() else 'no NaN')

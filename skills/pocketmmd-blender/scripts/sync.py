#!/usr/bin/env python3
"""sync.py PROJECT SONG [--pack-audio F | --start SEC] [--section A B | --length SEC|full] [--ratio W:H] [--lips F.vmd] [--drop BEAT]
--pack-audio  audio shipped with the motion: its exact place in SONG is found by cross-correlation
--start       song time at which motion frame 0 happens (default 0, normal for full-song dances)
--section     part of the MOTION to use, in seconds (default: from 0, up to --length)
--length      video length in seconds from the start of the motion (default 30); 'full' = the whole motion. Ignored with --section
--ratio       output shape, saved as "ratio" in config.json: 9:16 (default), 16:9, 1:1, 4:5 ... Kept from the last run when omitted"""
import sys,os,json,argparse,subprocess
sys.stdout.reconfigure(encoding='utf-8',errors='replace')
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,librosa,soundfile as sf
from scipy.signal import fftconvolve
from scipy.ndimage import gaussian_filter1d as G
from pmx import vmd
ap=argparse.ArgumentParser(); ap.add_argument('proj'); ap.add_argument('song'); ap.add_argument('--pack-audio'); ap.add_argument('--start',type=float); ap.add_argument('--section',type=float,nargs=2); ap.add_argument('--lips'); ap.add_argument('--drop',type=int)
ap.add_argument('--length',type=lambda v:float('inf') if v.lower()=='full' else float(v)); ap.add_argument('--ratio'); A=ap.parse_args()
P=A.proj; cf=P+'/config.json'; cfg=json.load(open(cf,encoding='utf-8')); os.makedirs(P+'/data',exist_ok=True); sr=44100
if A.ratio:
    import re; m=re.fullmatch(r'\s*(\d+(?:\.\d+)?)\s*[:x/]\s*(\d+(?:\.\d+)?)\s*',A.ratio)
    if not m or not float(m[1]) or not float(m[2]): sys.exit('!! --ratio must look like 9:16, 16:9, 1:1 or 4:5')
    cfg['ratio']=f'{m[1]}:{m[2]}'
if A.lips: cfg['lips']=os.path.relpath(os.path.abspath(A.lips),os.path.abspath(P)).replace(os.sep,'/')
LEN=30. if A.length is None else A.length; assert LEN>=3,'--length shorter than 3 s'
def dec(f,o): subprocess.run(['ffmpeg','-v','error','-y','-i',f,'-ar',str(sr),'-ac','2',o],check=True); return sf.read(o)[0]
song=dec(A.song,P+'/data/song.wav'); mono=song.mean(1); start=A.start or 0.
if A.pack_audio:
    b=dec(A.pack_audio,P+'/data/pack.wav').mean(1); d=len(b)/sr; res=[]; q=8; low=librosa.resample(mono,orig_sr=sr,target_sr=sr//q)
    for s in np.linspace(.05,.9,6)*(d-2):
        y=b[int(s*sr):int((s+2)*sr)]; ylo=librosa.resample(y,orig_sr=sr,target_sr=sr//q); c=fftconvolve(low,ylo[::-1],mode='valid'); e=np.sqrt(np.maximum(1e-9,fftconvolve(low**2,np.ones(len(ylo)),mode='valid'))*(ylo@ylo)); c=c/e; k=int(c.argmax())*q; w=2205; a0=max(0,k-w); x=mono[a0:k+len(y)+w]; k2=a0+int(fftconvolve(x,y[::-1],mode='valid').argmax()); res.append((k2/sr-s,float(c.max())))
    off=np.array([r[0] for r in res]); cc=np.array([r[1] for r in res]); start=float(np.median(off)); ok=(abs(off-start)<.01).sum()
    print('pack audio found at',round(start,3),'s | agreeing windows',f'{ok}/6','| correlation',cc.round(2).tolist())
    if ok<4: sys.exit('!! pack audio does not match this song file (other version or speed?). Ask for the matching song or use the pack audio as SONG with --start 0')
elif A.start is None: print('!! no pack audio and no --start: assuming the motion starts at 0:00 of the song. Verify in the 3 s test.')
s0,s1=A.section or (0,LEN); want=s1-s0; s1=min(s1,cfg['motion_frames']/30,len(mono)/sr-start); N=int(round((s1-s0)*30))
if N%2: N-=1
if A.section is None and cfg['motion_frames']/30<=LEN: N=min(N,cfg['motion_frames']-1); N-=N%2
if (A.section or A.length is not None) and want!=float('inf') and N/30<want-.5: print('!! asked for %.1f s but only %.1f s fit: the motion or the song ends there. Tell the person; do not loop moves.'%(want,N/30))
ms=int(round(s0*30)); t0=start+ms/30; dur=N/30; assert N>=90,'section shorter than 3 s'
clip=song[int(round(t0*sr)):int(round(t0*sr))+int(round(dur*sr))].copy(); clip*=min(1,.72/max(1e-6,abs(clip).max())); fi,fo=int(.06*sr),int(.45*sr); clip[:fi]*=np.sin(np.linspace(0,np.pi/2,fi))[:,None]; clip[-fo:]*=(np.cos(np.linspace(0,np.pi,fo))*.5+.5)[:,None]; sf.write(P+'/data/clip.wav',clip,sr,subtype='PCM_16')
# beats: tempo from the whole song, phase from the section
y=librosa.resample(mono,orig_sr=sr,target_sr=22050); _,bt=librosa.beat.beat_track(y=y,sr=22050,units='time'); idx=np.arange(len(bt)); dd=np.diff(bt); med=np.median(dd); idx=np.concatenate([[0],np.cumsum(np.maximum(1,np.round(dd/med)))]); p=np.polyfit(idx,bt,1); L=float(p[0]); print('tempo %.2f bpm, beat fit error %.0f ms'%(60/L,1000*np.std(bt-np.polyval(p,idx))))
s=y[int(t0*22050):int((t0+dur)*22050)]; h=256; on=librosa.onset.onset_strength(y=s,sr=22050,hop_length=h); T=np.arange(len(on))*h/22050; ph=max(np.arange(0,L,.005),key=lambda q:np.interp(np.arange(q,dur,L),T,on).sum())
S=np.abs(librosa.stft(s,hop_length=h)); f=librosa.fft_frequencies(sr=22050); tt=np.arange(S.shape[1])*h/22050; nb=int((dur-ph)/L); kick=np.array([S[f<120][:,(tt>=ph+i*L)&(tt<ph+(i+1)*L)].mean() for i in range(nb)]); rms=np.array([np.sqrt((s[int((ph+i*L)*22050):int((ph+(i+1)*L)*22050)]**2).mean()) for i in range(nb)])
cand=[i for i in range(4,max(5,nb-7),4)]; sc=[(kick[i:i+2].mean()/kick.mean()-kick[max(0,i-2):i].mean()/kick.mean())+1.5*(rms[i:i+2].mean()/rms.mean()-rms[max(0,i-2):i].mean()/rms.mean()) for i in cand]; drop=A.drop if A.drop is not None else cand[int(np.argmax(sc))]
print('section: motion %.2f-%.2f s, song %.3f-%.3f s, %d frames, %d beats | first beat %.3f s | drop at beat %d = %.2f s'%(s0,s0+dur,t0,t0+dur,N,nb,ph,drop,ph+drop*L)); print('drop scores',{c:round(float(v),2) for c,v in zip(cand,sc)})
# spectrum for the stage and mouth shapes
S=np.abs(librosa.stft(np.pad(s,(0,2048)),hop_length=735))[:,:N]; ed=np.geomspace(60,9000,25); sp=np.log1p(3*np.array([S[(f>=a)&(f<max(b,a+12))].mean(0) for a,b in zip(ed,ed[1:])])); sp=np.clip(sp/(np.percentile(sp,97,axis=1,keepdims=True)+1e-6),0,1.1)
for i in range(1,N): sp[:,i]=np.maximum(sp[:,i],sp[:,i-1]*.86)
M=vmd(A.lips or os.path.join(P,cfg['motion']))[2]; lip={}
if any(len(M.get(k,[]))>2 for k in 'あいうえお'):
    for k in 'あいうえお':
        a=np.array(sorted(set(M.get(k,[(0,0.)])))); lip[k]=np.clip(G(np.interp(np.arange(N)+ms,a[:,0],a[:,1]),.8)*1.15,0,1)
    src='motion file'
else:
    v=S[(f>300)&(f<3200)].mean(0); v=np.clip((v-np.percentile(v,25))/(np.percentile(v,95)-np.percentile(v,25)+1e-6),0,1); v=G(v,1.); w=.5+.5*np.sin(np.arange(N)*.55); lip={'あ':v*.55*w,'い':v*.25*(1-w),'う':v*.2*(1-w),'え':v*.2*w,'お':v*.35*(1-w)}; src='audio loudness (approximate, not real lip-sync)'
json.dump(dict(spec=sp.T.round(3).tolist(),lip={k:np.round(x,3).tolist() for k,x in lip.items()}),open(P+'/data/perf.json','w')); print('mouth from',src)
# default edit: a new shot every 4 beats, wide on the drop, close-up to open and end
W=[dict(n='waist',fo='hs',y=[-2.6,-3.4],s=[15,17.5],yw=[24,-4],p=[-3,1],r=[3,-1],f=32,d=3),dict(n='thigh left',fo='hs',y=[-4,-3.6],s=[19,17],yw=[-34,-14],p=[2,2],r=[-3,1],f=30,d=3),dict(n='bust',fo='h',y=[-.2,-1.4],s=[9.5,13],yw=[14,-12],p=[3,0],r=[3,-2],f=28,d=4),dict(n='waist right',fo='hs',y=[-2.8,-3.4],s=[15,18],yw=[34,12],p=[-2,2],r=[3,0],f=30,d=3),dict(n='thigh',fo='hs',y=[-3.8,-3.0],s=[18,15],yw=[16,-10],p=[1,0],r=[0,2],f=30,d=3)]
FU=[dict(n='full low',fo='c',y=[8.3,8.0],s=[35,33],yw=[26,-6],p=[-4,0],r=[2,0],f=36,d=1),dict(n='full front',fo='c',y=[8.2,8.0],s=[34.5,32.5],yw=[-10,8],p=[3,1],r=[0,0],f=30,d=1),dict(n='full orbit',fo='c',y=[8.2,8.0],s=[33,34],yw=[-32,8],p=[1,2],r=[-2,0],f=34,d=1)]
sh=[dict(b=-1,n='open close-up',fo='h',y=[.75,.3],s=[7.6,11.5],yw=[20,-4],p=[-6,2],r=[-5,2],f=30,d=4)]; i=j=0; end=nb-(nb%4 or 4); wide=False
if nb-end<2: end-=4
for b in range(4,end,4):
    if b==drop: sh.append(dict(b=b,n='DROP full',fo='c',y=[8.3,7.9],s=[28,34],yw=[-3,5],p=[0,2],r=[0,0],f=32,d=1,snap=1)); wide=True
    elif wide or b<drop: sh.append(dict(b=b,**W[i%5])); i+=1; wide=False
    else: sh.append(dict(b=b,**FU[j%3])); j+=1; wide=True
sh.append(dict(b=end,n='end',fo='hs',y=[-2.0,-.7],s=[14,10.5],yw=[-22,-40],p=[0,-4],r=[2,-3],f=30,d=4))
rng=np.random.default_rng(3); bl=[]; x=.95
while x<dur-.6: bl.append(round(float(x),2)); x+=rng.uniform(1.5,2.5)
cfg.update(frames=N,motion_start=ms,audio=dict(song_start=round(t0,3),duration=round(dur,3)),beat=dict(len=round(L,5),first=round(float(ph),3),drop=int(drop)),shots=sh,blinks=bl,winks=[[1.42,1.95],[round(dur-.65,2),round(dur+.4,2)]],palette=[[-1,[.46,.30,.74]],[drop-.4,[.40,.28,.76]],[drop,[.80,.34,.62]],[nb*.45,[.74,.33,.64]],[nb*.5,[.32,.44,.82]],[nb*.64,[.34,.42,.82]],[nb*.67,[.78,.36,.66]],[nb,[.84,.44,.58]]])
json.dump(sh,open(P+'/data/auto_shots.json','w')); cfg['palette']=sorted([[round(float(a),2),c] for a,c in cfg['palette']],key=lambda r:r[0]); json.dump(cfg,open(cf,'w',encoding='utf-8'),ensure_ascii=False,indent=1); print('shots:',[(q['b'],q['n']) for q in sh])

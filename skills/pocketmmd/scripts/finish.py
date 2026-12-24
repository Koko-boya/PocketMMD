#!/usr/bin/env python3
"""finish.py PROJECT [--test] : joins segments, adds audio, writes out/short.mp4 (or out/test.mp4) and checks it."""
import sys,os,glob,json,subprocess,re
import numpy as np,soundfile as sf
P=os.path.abspath(sys.argv[1]); test='--test' in sys.argv; C=json.load(open(P+'/config.json')); d=P+('/data/segtest' if test else '/data/seg'); S=sorted(x for x in glob.glob(d+'/*.mp4') if '.tmp.' not in x); assert S,'no segments, run render.mjs video first'
a=int(os.path.basename(S[0])[:5])/30; o=P+('/out/test.mp4' if test else '/out/short.mp4'); open(P+'/data/l.txt','w').write(''.join(f"file '{x}'\n" for x in S)); run=lambda c:subprocess.run(c,capture_output=True,text=True)
nf=sum(int(run(['ffprobe','-v','error','-show_entries','stream=nb_frames','-of','csv=p=0',x]).stdout.strip().strip(',')) for x in S); D=nf/30
if not test: assert nf==C['frames'],f'only {nf} of {C["frames"]} frames rendered - run render.mjs video again'
r=run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',P+'/data/l.txt','-ss',f'{a:.4f}','-t',f'{D:.4f}','-i',P+'/data/clip.wav','-map','0:v','-map','1:a','-c:v','copy']+(['-af','afade=t=in:d=0.03'] if test else [])+['-c:a','aac','-b:a','256k','-movflags','+faststart',o]); assert r.returncode==0,r.stderr
p=json.loads(run(['ffprobe','-v','error','-show_entries','format=duration,size:stream=codec_name,width,height,nb_frames,duration','-of','json',o]).stdout); v,au=p['streams'][:2]; e=run(['ffmpeg','-hide_banner','-i',o,'-vf','blackdetect=d=0.03:pix_th=0.08,freezedetect=n=0.0003:d=0.15','-f','null','-']).stderr
subprocess.run(['ffmpeg','-v','error','-y','-i',o,'-c:a','pcm_f32le',P+'/data/f.wav']); x,sr=sf.read(P+'/data/f.wav'); c,_=sf.read(P+'/data/clip.wav'); c=c[int(a*sr):int((a+D)*sr)].mean(1); m=x.mean(1); k=min(len(c),len(m)); w=int(min(1.5,D/2)*sr); i=k//3; q=np.fft.irfft(np.fft.rfft(m[i:i+w],2*w)*np.conj(np.fft.rfft(c[i:i+w],2*w))); lag=int(q.argmax()); lag=lag-2*w if lag>w else lag
res={'video':f"{v['codec_name']} {v['width']}x{v['height']}, {v['nb_frames']} frames, {float(v['duration']):.2f} s",'audio':f"{au['codec_name']}, {float(au['duration']):.2f} s, peak {abs(x).max():.2f}, offset {lag/sr*1000:.1f} ms",'black':re.findall(r'black_start:[\d.]+',e),'frozen':re.findall(r'freeze_start: [\d.]+',e),'size MB':round(int(p['format']['size'])/1e6,1)}
t=run(['ffmpeg','-hide_banner','-i',o,'-vf',"scale=270:-1,select='gt(scene,0.16)',showinfo",'-f','null','-']).stderr; cuts=[round(float(z)+(a if test else 0),2) for z in re.findall(r'pts_time:([\d.]+)',t)]; plan=[round(C['beat']['first']+q['b']*C['beat']['len'],2) for q in C['shots'] if q['b']>0]; plan=[z for z in plan if a<z<a+D]
res['cuts']=f"{sum(any(abs(z-y)<.05 for y in cuts) for z in plan)}/{len(plan)} planned cuts seen on the beat (similar neighbouring shots may not register)"
for key,val in res.items(): print(f'{key:8}',val if val!=[] else 'none')
bad=res['black'] or res['frozen'] or abs(x).max()>=.99 or abs(lag/sr)>.02 or abs(float(v['duration'])-float(au['duration']))>.06; print('RESULT','CHECK THE ITEMS ABOVE' if bad else 'all checks passed',o)

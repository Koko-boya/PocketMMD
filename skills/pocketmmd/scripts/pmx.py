"""Minimal PMX model and VMD motion readers (standard library only)."""
import struct,collections
class Pmx:
  def __init__(s,p):
    d=s.d=open(p,'rb').read(); s.o=0
    assert d[:4]==b'PMX '; s.o=8; n=d[8]; g=list(d[9:9+n]); s.o=9+n; s.enc='utf-16-le' if g[0]==0 else 'utf-8'; uv,vi,ti,mi,bi,mo,ri=g[1:8]
    s.head=[s.t() for _ in range(4)]
    nv=s.i(); s.nv=nv; s.pos=[]
    for _ in range(nv):
      s.pos.append(struct.unpack_from('<3f',d,s.o)); s.o+=32+16*uv; k=d[s.o]; s.o+=1
      s.o+={0:bi,1:2*bi+4,2:4*bi+16,3:2*bi+40,4:4*bi+16}[k]+4
    nf=s.i(); s.nf=nf//3; s.o+=nf*vi
    s.tex=[s.t() for _ in range(s.i())]
    s.mats=[]
    for _ in range(s.i()):
      a=s.t(); s.t(); diff=struct.unpack_from('<4f',d,s.o); s.o+=16+12+4+12; fl=d[s.o]; s.o+=1; s.o+=20
      t=s.x(ti); sp=s.x(ti); s.o+=1; sh=d[s.o]; s.o+=1
      if sh: toon=d[s.o]; s.o+=1
      else: toon=s.x(ti)
      s.t(); fc=s.i(); s.mats.append((a,s.tex[t] if t>=0 else None,diff,fl,fc//3))
    s.bones=[]
    for _ in range(s.i()):
      a=s.t(); s.t(); p=struct.unpack_from('<3f',d,s.o); s.o+=12; par=s.x(bi); s.o+=4; f=struct.unpack_from('<H',d,s.o)[0]; s.o+=2
      s.o+= bi if f&1 else 12
      app=None
      if f&0x300: app=(s.x(bi),struct.unpack_from('<f',d,s.o)[0]); s.o+=4
      if f&0x400: s.o+=12
      if f&0x800: s.o+=24
      if f&0x2000: s.o+=4
      ik=None
      if f&0x20:
        tgt=s.x(bi); loop=s.i(); ang=struct.unpack_from('<f',d,s.o)[0]; s.o+=4; L=[]
        for _ in range(s.i()):
          j=s.x(bi); q=d[s.o]; s.o+=1
          if q: s.o+=24
          L.append(j)
        ik=(tgt,L)
      s.bones.append((a,p,par,f,app,ik))
    s.morphs=[]
    for _ in range(s.i()):
      a=s.t(); s.t(); pan,ty=d[s.o],d[s.o+1]; s.o+=2; n=s.i(); sz={0:mo+4,1:vi+12,2:bi+28,3:vi+16,4:vi+16,5:vi+16,6:vi+16,7:vi+16,8:mi+1+112,9:mo+4,10:ri+25}[ty]; s.o+=n*sz; s.morphs.append((a,pan,ty,n))
    for _ in range(s.i()):
      s.t(); s.t(); s.o+=1; 
      for _ in range(s.i()):
        k=d[s.o]; s.o+=1; s.o+= bi if k==0 else mo
    s.rigid=[]
    for _ in range(s.i()):
      a=s.t(); s.t(); b=s.x(bi); s.o+=1+2+1+36+20; m=d[s.o]; s.o+=1; s.rigid.append((a,b,m))
    s.joints=s.i()
  def i(s): v=struct.unpack_from('<i',s.d,s.o)[0]; s.o+=4; return v
  def x(s,n): v=int.from_bytes(s.d[s.o:s.o+n],'little',signed=True); s.o+=n; return v
  def t(s): n=s.i(); v=s.d[s.o:s.o+n].decode(s.enc,'replace'); s.o+=n; return v
def vmd(p):
  d=open(p,'rb').read(); o=50; B=collections.defaultdict(list); M=collections.defaultdict(list)
  dec=lambda b:b.split(b'\0')[0].decode('cp932','replace')
  n,=struct.unpack_from('<I',d,o); o+=4
  for _ in range(n): B[dec(d[o:o+15])].append(struct.unpack_from('<I7f',d,o+15)); o+=111
  n,=struct.unpack_from('<I',d,o); o+=4
  for _ in range(n): M[dec(d[o:o+15])].append(struct.unpack_from('<If',d,o+15)); o+=23
  c=0;ik=[]
  if o+4<=len(d): c,=struct.unpack_from('<I',d,o); o+=4+61*c
  if o+4<=len(d): n,=struct.unpack_from('<I',d,o); o+=4+28*n
  if o+4<=len(d): n,=struct.unpack_from('<I',d,o); o+=4+9*n
  if o+4<=len(d):
    n,=struct.unpack_from('<I',d,o); o+=4
    for _ in range(n):
      f,sh,k=struct.unpack_from('<IBI',d,o); o+=9; e=[]
      for _ in range(k): e.append((dec(d[o:o+20]),d[o+20])); o+=21
      ik.append((f,sh,e))
  return dec(d[30:50]),B,M,c,ik

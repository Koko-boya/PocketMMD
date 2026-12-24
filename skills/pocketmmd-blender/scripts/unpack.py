"""unpack.py FILE.zip DEST : unzips with Japanese and Chinese file names intact, and refuses paths outside DEST."""
import zipfile,sys,os
src,dst=sys.argv[1:3]; z=zipfile.ZipFile(src)
for i in z.infolist():
    n=i.filename
    if not i.flag_bits&0x800:
        raw=n.encode('cp437','replace')
        for e in('utf-8','cp932','gbk'):
            try: n=raw.decode(e);break
            except Exception: pass
    p=os.path.realpath(os.path.join(dst,n.replace('\\','/')))
    assert p.startswith(os.path.realpath(dst)+os.sep) or p==os.path.realpath(dst),'path outside DEST: '+n
    if n.endswith('/'): os.makedirs(p,exist_ok=True); continue
    os.makedirs(os.path.dirname(p),exist_ok=True)
    try: open(p,'wb').write(z.read(i))
    except Exception as x: print('ERR',n,x)

import sys,glob; from PIL import Image,ImageDraw
pre,out,cols=sys.argv[1],sys.argv[2],int(sys.argv[3]); fs=sorted(glob.glob(pre+'_*.jpg')); im=[Image.open(f) for f in fs]; w,h=im[0].size; rows=-(-len(im)//cols); S=Image.new('RGB',(w*cols,h*rows))
for i,(f,x) in enumerate(zip(fs,im)): ImageDraw.Draw(x).text((6,6),f[-8:-4],fill='yellow'); S.paste(x,((i%cols)*w,(i//cols)*h))
S.save(out,quality=88)

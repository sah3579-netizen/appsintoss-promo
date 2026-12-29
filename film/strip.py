import sys,glob,os
from PIL import Image,ImageDraw
F=sorted(sum((glob.glob(p) for p in sys.argv[2:]),[])); I=[Image.open(f) for f in F]; w,h=I[0].size; n=len(I); c=min(n,int(os.environ.get('COL',8))); r=-(-n//c); S=Image.new('RGB',(c*(w+4),r*(h+4)),'#111')
for i,(f,im) in enumerate(zip(F,I)): S.paste(im,((i%c)*(w+4),(i//c)*(h+4))); ImageDraw.Draw(S).text(((i%c)*(w+4)+6,(i//c)*(h+4)+4),os.path.basename(f)[:-4],fill='#ff0')
S.save(sys.argv[1],quality=85); print(S.size)

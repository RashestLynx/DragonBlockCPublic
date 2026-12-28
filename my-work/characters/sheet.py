import sys,glob,os
from PIL import Image,ImageDraw
d='build/run/*/screenshots/'; out,cols,crop,*pats=sys.argv[1:]; crop=float(crop); cols=int(cols)
fs=sorted(f for p in pats for f in glob.glob(d+p)); ims=[]
for f in fs:
    m=Image.open(f).convert('RGB'); w,h=m.size; m=m.crop((int(w*(1-crop)/2),int(h*(1-crop)/2),int(w*(1+crop)/2),int(h*(1+crop)/2))); m=m.resize((480,int(480*m.height/m.width))); ImageDraw.Draw(m).text((4,4),os.path.basename(f)[-34:],fill='yellow'); ims.append(m)
h=ims[0].height; S=Image.new('RGB',(480*cols,h*((len(ims)+cols-1)//cols)))
for i,m in enumerate(ims): S.paste(m,(i%cols*480,i//cols*h))
S.save(out)

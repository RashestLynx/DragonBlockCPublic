import re,sys
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
import glob,os
font=glob.glob(os.path.expanduser('~/.claude/plugins/cache/universal-modder/universal-modder/*/um/fonts'))[0]+'/SpaceGrotesk-Bold.ttf'
K=2; W,H=1280*K,720*K; SL=70*K
# scene, centre x, top y, height of the crop in the 1920x1080 frame
P=[('wave/00106',895,95,800),('kaio1/00030',958,185,720),(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]))]
E=[0,455*K,850*K,W]; out=Image.new('RGB',(W,H))
for i,(n,cx,ty,h) in enumerate(P):
    x0=E[i]-(SL if i else 0); x1=min(W,E[i+1]+SL); w=x1-x0; cw=h*w/H
    im=Image.open(f'film/{n}.png').convert('RGB')
    if n.startswith('gods1'): im.paste(im.crop((340,120,800,205)).resize((460,68)).crop((0,0,460,68)),(340,204))
    l=max(0,min(1920-cw,cx-cw/2)); im=im.crop((int(l),ty,int(l+cw),ty+h)).resize((w,H),Image.LANCZOS)
    im=ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.35)).enhance(1.12)
    m=Image.new('L',(W,H)); a=E[i]; b=E[i+1]
    ImageDraw.Draw(m).polygon([(a+SL/2 if i else 0,0),(b+SL/2 if i<2 else W,0),(b-SL/2 if i<2 else W,H),(a-SL/2 if i else 0,H)],fill=255)
    lay=Image.new('RGB',(W,H)); lay.paste(im,(x0,0)); out.paste(lay,(0,0),m)
d=ImageDraw.Draw(out)
for b in E[1:3]: d.line([(b+SL/2,-9),(b-SL/2,H+9)],fill='white',width=8*K)
sh=Image.new('L',(1,H)); [sh.putpixel((0,y),int(max(0,min(1,max((.3-y/H)/.3*.75,(y/H-.7)/.3)))*170)) for y in range(H)]
out.paste((5,7,14),(0,0,W,H),sh.resize((W,H)))
def text(t,size,y,col,st,x=640,an='mm'):
    f=ImageFont.truetype(font,size*K); s=Image.new('L',(W,H)); ImageDraw.Draw(s).text((x*K,(y+6)*K),t,font=f,fill=230,anchor=an,stroke_width=st*K); out.paste((0,0,0),(0,0,W,H),s.filter(ImageFilter.GaussianBlur(7*K)))
    d=ImageDraw.Draw(out); d.text((x*K,y*K),t,font=f,fill=col,anchor=an,stroke_width=st*K,stroke_fill=(12,14,24)); print(t,d.textlength(t,font=f)/K)
text('DRAGON BLOCK C',136,88,(255,221,84),12); text('ON MINECRAFT 26.4.1',72,650,(255,255,255),9,44,'lm')
out.resize((1280,720),Image.LANCZOS).save('thumbnail.png'); 

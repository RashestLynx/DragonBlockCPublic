# Draws the prompts of the controller: round black buttons with a coloured sign, pills for the shoulder buttons, and the grey bars that fade out at both ends. For Java and (read from here) Bedrock.
# Names: first letter x Xbox, p PlayStation, n Switch, k keyboard; second letter the button as Pad.java counts it: a south, b east, c west, d north, e back, g start, h LS, i RS, j LB, k RB, l-o D-pad up down left right, p LT, q RT, r the whole D-pad.
import os,sys
from PIL import Image,ImageDraw,ImageFont,ImageFilter
O=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../src/main/resources/assets/dbcport/textures/gui/pad'); os.makedirs(O,exist_ok=True)
K=4; N=64*K; F=lambda s: ImageFont.truetype('C:/Windows/Fonts/trebucbd.ttf',int(s*K))
def body(w,round_=True,h=64):
    """Glossy black with a grey rim."""
    im=Image.new('RGBA',(w*K,h*K)); d=ImageDraw.Draw(im); r=h*K//2 if round_ else 15*K; box=lambda i:(i*K,i*K,w*K-1-i*K,h*K-1-i*K)
    d.rounded_rectangle(box(1),r,fill=(12,12,14,255)); d.rounded_rectangle(box(3),r-2*K,fill=(92,94,98,255)); d.rounded_rectangle(box(6),r-5*K,fill=(22,22,25,255))
    gl=Image.new('RGBA',im.size); q=ImageDraw.Draw(gl); q.rounded_rectangle((9*K,8*K,w*K-9*K,h*K*0.5),r//2,fill=(255,255,255,62)); im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(3*K))); return im
def save(im,n,w=96,h=64): a=Image.new('RGBA',(96*K,64*K)); a.alpha_composite(im,((96*K-im.width)//2,0)); a.resize((96,64),Image.LANCZOS).save(O+'/'+n+'.png') # all on the same canvas
def word(im,t,c,s,dy=0):
    d=ImageDraw.Draw(im); d.text((im.width/2,im.height/2+dy*K),t,font=F(s),fill=c+(255,),anchor='mm' if len(t)>1 or not t.isalnum() else 'mm')
def letter(t,c):
    im=body(64); d=ImageDraw.Draw(im); f=F(46); b=d.textbbox((0,0),t,font=f); x=(im.width-b[2]-b[0])/2; y=(im.height-b[3]-b[1])/2; d.text((x,y),t,font=f,fill=c+(255,)); return im
def shape(i,c):
    im=body(64); d=ImageDraw.Draw(im); c+=(255,); k=lambda *a:tuple(v*K for v in a)
    if i==0: d.line(k(20,20,44,44),c,6*K); d.line(k(44,20,20,44),c,6*K)
    elif i==1: d.ellipse(k(17,17,47,47),outline=c,width=5*K)
    elif i==2: d.rectangle(k(19,19,45,45),outline=c,width=5*K)
    else: d.polygon(k(32,11,50,43,14,43),fill=c); d.polygon(k(32,22,41,38,23,38),fill=(24,24,27,255))
    return im
def pill(t,round_=True):
    """A word in the same square: a flat pill, so that every prompt has the same place."""
    im=Image.new('RGBA',(96*K,64*K)); b=body(96,False,52); im.alpha_composite(b,(0,6*K)); s=36 if len(t)<3 else 27 if len(t)<5 else 21
    while ImageDraw.Draw(im).textlength(t,font=F(s))>80*K: s-=1
    d=ImageDraw.Draw(im); b=d.textbbox((0,0),t,font=F(s)); d.text(((im.width-b[2]-b[0])/2,(im.height-b[3]-b[1])/2),t,font=F(s),fill=(236,236,240,255)); return im
def cross(on):
    im=body(64); d=ImageDraw.Draw(im); k=lambda *a:tuple(v*K for v in a); g=(112,114,120,255); w=(246,246,250,255); arms=[(26,13,38,27),(26,37,38,51),(13,26,27,38),(37,26,51,38)]
    d.rectangle(k(26,13,38,51),fill=g); d.rectangle(k(13,26,51,38),fill=g)
    for i,a in enumerate(arms):
        if on<0 or on==i: d.rectangle(k(*a),fill=w)
    return im
L='abcdefghijklmnopqr'; X=((108,194,74),(226,76,52),(70,140,226),(232,206,44)); P=((127,168,240),(240,104,104),(230,138,202),(80,208,168)); W=(238,238,242)
for s,names in(('x',['A','B','X','Y','View','','Menu','LS','RS','LB','RB']),('p',['','','','','Create','','Options','L3','R3','L1','R1']),('n',['B','A','Y','X','-','','+','LS','RS','L','R'])):
    for i,t in enumerate(names):
        if i==5: continue
        im=shape(i,P[i]) if s=='p' and i<4 else letter(t,X[i] if s=='x' else W) if i<4 or t in '+-' else pill(t); save(im,s+L[i])
    for i in range(4): save(cross(i),s+L[11+i])
    save(cross(-1),s+'r')
    for i,t in zip((15,16),{'x':('LT','RT'),'p':('L2','R2'),'n':('ZL','ZR')}[s]): save(pill(t),s+L[i],96)
for i,t in((0,'Space'),(1,'Shift'),(2,'F'),(9,'Wheel -'),(10,'Wheel +'),(12,'Q'),(15,'R-click'),(16,'Click')): save(pill(t),'k'+L[i],96)
def bar(n,c,edge):
    w,h=256,28; im=Image.new('RGBA',(w,h)); p=im.load()
    for x in range(w):
        a=min(1,x/46,(w-1-x)/22); a=a*a*(3-2*a)
        for y in range(h): top=y in(0,1) or y in(h-1,h-2); col=edge if top else tuple(int(v*(1.06-0.14*y/h)) for v in c); p[x,y]=tuple(min(255,v) for v in col)+(int(a*(205 if top else 168)),)
    im.save(O+'/'+n+'.png')
bar('bar',(104,112,116),(66,72,76)); bar('bar_hot',(240,140,40),(176,84,16)); Image.new('RGBA',(4,4)).save(O+'/zz.png')
for f in os.listdir(O):
    if f.endswith('.png'): open(O+'/'+f+'.mcmeta','w').write('{"texture":{"blur":true,"clamp":true}}')
if len(sys.argv)>1:
    fs=sorted(f for f in os.listdir(O) if f.endswith('.png')); im=Image.new('RGB',(1000,760),(170,200,215))
    for i,f in enumerate(fs): a=Image.open(O+'/'+f).convert('RGBA'); im.paste(a,(10+i%9*108,10+i//9*78),a)
    im.save(sys.argv[1])

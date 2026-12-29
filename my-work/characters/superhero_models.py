"""Shapes and pictures of the Super Hero characters, drawn from scratch after the film and the manga. Run by make_superhero.py."""
import json,math,os,random
import numpy as np
from PIL import Image
RES=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','src','main','resources')
A=RES+'/assets/dbcport/'
rgb=lambda c:np.array([c>>16&255,c>>8&255,c&255],float)
class Face:
    """One side of a box. put() works in model units, so a detail stays where it is at any resolution."""
    def __init__(s,w,h,D,base): s.D=D; s.w=w; s.h=h; s.a=np.zeros((max(1,h*D),max(1,w*D),3))+rgb(base); s.raw=np.zeros(s.a.shape[:2],bool)
    def put(s,x,y,w,h,c,flat=True):
        D=s.D; x0,y0,x1,y1=[int(round(v*D)) for v in(x,y,x+w,y+h)]; x0=max(0,x0); y0=max(0,y0); s.a[y0:y1,x0:x1]=rgb(c); s.raw[y0:y1,x0:x1]=flat; return s
    def text(s,x,y,rows,c,k=None):
        """rows of a small picture; every letter is one pixel, looked up in k or painted in c"""
        for j,r in enumerate(rows):
            for i,q in enumerate(r):
                if q not in ' .': X,Y=int(round(x*s.D))+i,int(round(y*s.D))+j; (0<=Y<s.a.shape[0] and 0<=X<s.a.shape[1]) and (s.a.__setitem__((Y,X),rgb(k[q] if k else c)),s.raw.__setitem__((Y,X),True))
        return s
class Fig:
    def __init__(s,name,tex=None,D=2,W=128,H=128,scale=1.0,size=(.6,1.8),seed=1):
        s.name=name; s.tex=tex or 'sh_'+name.lower(); s.D=D; s.W=W; s.H=H; s.scale=scale; s.size=size; s.parts=[]; s.img=np.zeros((H*D,W*D,4),np.uint8); s.x=s.y=s.row=0; s.rnd=np.random.RandomState(seed); s.rects=[]
    def place(s,w,h):
        if s.x+w>s.W: s.x=0; s.y+=s.row; s.row=0
        u,v=s.x,s.y; s.x+=w; s.row=max(s.row,h); assert s.y+s.row<=s.H,(s.name,'picture is full',s.y+s.row); return u,v
    def box(s,x,y,z,w,h,d,base,paint=None,grow=0,shade=True):
        """paint: side -> function(Face); sides f b r l u d. r is the character's right."""
        u,v=s.place(2*(w+d),h+d); D=s.D
        at={'u':(d,0,w,d),'d':(d+w,0,w,d),'r':(0,d,d,h),'f':(d,d,w,h),'l':(d+w,d,d,h),'b':(2*d+w,d,w,h)}
        for k,(a,b,c,e) in at.items():
            if not c or not e: continue
            q=Face(c,e,D,base)
            if paint:
                for g in('*',k):
                    if g in paint: paint[g](q)
            n=1+s.rnd.uniform(-.045,.035,q.a.shape[:2]); H=q.a.shape[0]
            if shade and k in 'frlb': n*=np.linspace(1.04,.86,H)[:,None]
            if k=='d': n*=.75
            n=np.where(q.raw,1,n); p=np.clip(q.a*n[...,None],0,255).astype(np.uint8); X,Y=(u+a)*D,(v+b)*D; s.img[Y:Y+p.shape[0],X:X+p.shape[1],:3]=p; s.img[Y:Y+p.shape[0],X:X+p.shape[1],3]=255
        return [u,v,x,y,z,w,h,d,grow,0,s.W,s.H]
    def part(s,p,at,rot,boxes,**an):
        o={'p':p,'at':list(at),'rot':[round(r,4) for r in rot],'b':boxes}; o.update(an)
        if p<0 and s.scale!=1: k=s.scale; o['m']=[k,0,0,0,0,k,0,round(1.5*(1-k),5),0,0,k,0]
        s.parts.append(o); return len(s.parts)-1
    def save(s,models,sizes):
        Image.fromarray(s.img).save(A+'textures/entity/npc/%s.png'%s.tex); models[s.name]={'tex':s.tex,'size':list(s.size),'parts':s.parts}; sizes[s.name]=list(s.size)
HEAD={'yaw':[0,.7854,0],'pitch':[.7854,0,0]}
def moves(models):
    g=models['gohanmaster']['parts']; c=lambda i:{k:g[i][k] for k in('walk','hit','idle') if k in g[i]}
    return {'body':c(19),'ra':c(20),'la':c(21),'rl':c(22),'ll':c(23)}

# ---- hair made of tapering spikes ----
def spike(rx,rz,at,sizes,back=0.0):
    """boxes along a leaning line, thinner and thinner"""
    b=[]; y=0
    for w,h in sizes: b.append((-w/2,y-h,-w/2,w,h,w)); y-=h-1
    return {'at':list(at),'rot':[rx,0,rz],'boxes':b,'kids':[]}
def lock(at,rz,segs):
    """one lock that bends: every piece hangs on the last. segs: (turn, width, length)"""
    root=None; last=None; up=0
    for i,(rx,w,h) in enumerate(segs):
        k={'at':list(at) if i==0 else [0,-up+.6,0],'rot':[rx,0,rz if i==0 else 0],'boxes':[(-w/2,-h,-w/2,w,h,w)],'kids':[]}; up=h
        if last: last['kids']=[k]
        else: root=k
        last=k
    return root
def forelock(k=1.0,side=-1): return lock((side*2.3,-6.4,-2.8),side*.06,[(.5,4,3),(.7,4,max(2,int(2*k))),(.65,3,2),(.6,3,3),(.3,3,3),(.05,2,3),(-.1,1,3)])
BIG=[(4,6),(3,5),(2,5),(1,4)]; MID=[(4,4),(3,4),(2,4),(1,3)]; SMALL=[(3,4),(2,3),(1,3)]
HUGE=[(5,6),(5,5),(4,5),(3,4),(2,4),(1,3)]; LONG=[(5,5),(4,5),(4,4),(3,4),(2,3),(1,3)]; WIDE=[(4,5),(4,4),(3,4),(2,3),(1,3)]
def beast_hair():
    """After the film's model sheet: long spikes swept back side by side from the hairline to the nape, a fan from the front, one thick lock arching over the brow."""
    l=[forelock(1.1)]
    for rx,rz,at,z in((-.26,.06,(1.1,-6,-2.2),WIDE),(-.24,.3,(2.4,-5.8,-2),WIDE),(-.24,-.26,(-2,-5.8,-2),WIDE),(-.4,.5,(2.6,-5.2,-1.2),WIDE),(-.4,-.5,(-2.6,-5.2,-1.2),WIDE),
      (-.52,.02,(0,-6,-.6),HUGE),(-.56,.24,(1.6,-5.6,-.4),LONG),(-.56,-.24,(-1.6,-5.6,-.4),LONG),
      (-.8,.1,(.8,-5.4,.6),HUGE),(-.82,-.16,(-1,-5.2,.6),HUGE),(-.8,.44,(2.2,-4.8,.4),LONG),(-.8,-.46,(-2.2,-4.8,.4),LONG),
      (-1,0,(0,-4.4,1.2),HUGE),(-1,.32,(1.8,-4,1),LONG),(-1,-.34,(-1.8,-4,1),LONG),
      (-1.16,.12,(1,-3,1.4),LONG),(-1.16,-.14,(-1,-3,1.4),LONG),(-1.16,.42,(2.2,-2.8,1),WIDE),(-1.16,-.42,(-2.2,-2.8,1),WIDE),(-1.32,.1,(1.2,-1.8,1.4),WIDE),(-1.32,-.1,(-1.2,-1.8,1.4),WIDE)): l.append(spike(rx,rz,at,z))
    return l
def gohan_hair():
    """His own hair in the film: short and unruly, spikes out at the sides, a small fringe on his right."""
    S5=[(4,3),(3,3),(2,3),(1,2)]; S4=[(3,3),(2,3),(1,2)]; S3=[(3,2),(2,2),(1,2)]; l=[]
    l+=[lock((-1.6,-7,-3.4),-.1,[(1.5,2,2),(.7,2,3),(.5,1,2)]),lock((-3,-6.8,-3.2),-.35,[(1.4,2,2),(.8,2,2),(.4,1,2)]),lock((.2,-7.2,-3.4),.1,[(1.3,2,2),(.9,1,3)])]
    for rx,rz,at,z in((.05,.1,(1,-6.4,-2.2),S5),(.1,-.22,(-1.4,-6.4,-2.2),S5),(0,.5,(2.6,-6,-2),S4),(.05,-.6,(-2.8,-6,-2),S4),(-.25,-.02,(0,-6.4,-.2),S5),(-.25,.34,(2,-6,0),S5),(-.25,-.4,(-2,-6,0),S5),(-.1,1.0,(3,-5.2,-1),S4),(-.1,-1.05,(-3,-5.2,-1),S4),(-.2,1.35,(3,-4,-.2),S3),(-.2,-1.35,(-3,-4,-.2),S3),
      (-.65,.12,(.8,-5.8,1.4),S5),(-.65,-.3,(-1.4,-5.6,1.4),S5),(-.7,.6,(2.4,-5,1.4),S4),(-.7,-.7,(-2.4,-5,1.4),S4),(-1.1,.1,(.6,-4.4,2),S4),(-1.1,-.4,(-1.8,-4.2,2),S4),(-1.1,.5,(2.2,-4,2),S4),(-1.55,.2,(1.4,-2.6,2),S3),(-1.55,-.2,(-1.4,-2.6,2),S3)): l.append(spike(rx,rz,at,z))
    return l
def short_hair(k=0,lock=True):
    l=[forelock(.7)] if lock else []
    for rx,rz,at,z in((-.1,.15,(1,-6.8,-2),SMALL),(-.15,-.35,(-2,-6.4,-1.8),SMALL),(-.2,.55,(2.6,-6,-1.4),SMALL),(-.5,.1,(.8,-6.4,.4),SMALL),(-.55,-.4,(-1.8,-6,.4),SMALL),(-.6,.65,(2.6,-5.4,.6),SMALL),(-.6,-.8,(-2.6,-5.2,.6),SMALL),(-1,.1,(.4,-5.4,1.8),SMALL),(-1.1,.55,(2,-4.6,1.8),SMALL),(-1.1,-.5,(-2,-4.6,1.8),SMALL),(-1.6,.25,(1.4,-3,2),SMALL),(-1.6,-.25,(-1.4,-3,2),SMALL)): l.append(spike(rx,rz,at,z))
    return l
def wear(f,parent,hair,col,tip=None):
    def paint(q):
        H,W=q.a.shape[:2]
        for x in range(W): q.a[:,x]*=(1.08 if (x+f.rnd.randint(3))%3 else .86)
        if tip is not None: q.a[:max(1,H//5)]=q.a[:max(1,H//5)]*.4+rgb(tip)*.6
    tone=[1.0]
    def shade(t):
        """a lock darker at the root and lighter at the end; fine strands along it"""
        c=rgb(col)*(.86+.14*t)*tone[0]; c=c+(rgb(tip)-c)*max(0,t-.35)*.9 if tip is not None else c*(1+.12*t)
        def go_(q):
            q.a[:]=c
            for x in range(q.a.shape[1]): q.a[:,x]*=(1.05 if f.rnd.randint(3) else .9)
        return go_
    def go(o,p):
        if p==parent and any(len(b)>7 for b in o['boxes']): tone[0]=f.rnd.choice((.84,.94,1.04,1.12) if rgb(col).max()<224 else (.97,1.0,1.03))
        i=f.part(p,o['at'],o['rot'],[f.box(b[0],b[1],b[2],int(b[3]),int(b[4]),int(b[5]),col,{'*':paint if len(b)<8 else shade(b[7])},grow=b[6] if len(b)>6 else 0) for b in o['boxes']])
        for k in o['kids']: go(k,i)
    for o in hair: go(o,parent)

# ---- faces ----
def eyes(q,iris,white=0xFFFFFF,brow=0x1A1A1E,y=3.5,angry=True,glow=False):
    """two eyes on an 8 x 8 face at double size: 16 pixels across"""
    Y=int(y*2); K={'B':brow,'W':white,'I':iris,'P':0x101014 if not glow else iris}
    L=['BB......','.BBB....','.WWIB...','.WWPI...'] if angry else ['.BBB....','........','.WPI....','.WPI....']
    q.text(1,Y/2,L,0,K); q.text(3,Y/2,[r[::-1] for r in L],0,K)
def face(q,skin,iris,brow=0x1A1A1E,angry=True,mouth=None,**k):
    dark=int(sum(int(v*.72)<<s for v,s in zip(rgb(skin),(16,8,0)))); eyes(q,iris,brow=brow,angry=angry,**k); q.put(3.5,5,1,.5,dark); q.put(3,6.5,2,.5,mouth if mouth is not None else dark)
def spots(rnd,c,n,big=2):
    def go(q):
        H,W=q.a.shape[:2]
        for _ in range(int(n*H*W/100)+1):
            x,y=rnd.randint(0,W),rnd.randint(0,H); w,h=rnd.randint(1,big+1),rnd.randint(1,big+1); q.a[y:y+h,x:x+w]=rgb(c)
    return go
def rows(*r):
    """bands from top to bottom: (first row, height, colour)"""
    def go(q):
        for y,h,c in r: q.put(0,y,q.w,h,c,False)
    return go
both=lambda *f:(lambda q:[g(q) for g in f])

SKIN=0xF4C9A0; GI=0x4A3F9C; SASH=0xA8283C
def human(f,mv,skin,head=None,body=None,arm=None,leg=None,torso=(8,12,4),aw=4,base=None,hold=True,lw=4):
    """head, body, two arms, two legs, with the common movements; gives back the numbers of the parts"""
    b=base or {}; w,h,d=torso; hd=f.part(-1,(0,0,0),(0,0,0),[f.box(-4,-8,-4,8,8,8,b.get('head',skin),head)],**HEAD)
    bd=f.part(-1,(0,0,0),(0,0,0),[f.box(-w/2,0,-d/2,w,h,d,b.get('body',skin),body)],**mv['body']); ax=w/2+1; r=[]
    for k,x,o in(('ra',-ax,1-aw),('la',ax,-1)): r.append(f.part(-1,(x,2,0),(0,0,.1 if x<0 else -.1),[f.box(o,-2,-aw/2,aw,12,aw,b.get('arm',skin),arm)],**mv[k]))
    for k,x in(('rl',-lw/2),('ll',lw/2)): r.append(f.part(-1,(x,12,0),(0,0,0),[f.box(-lw/2,0,-lw/2,lw,12,lw,b.get('leg',skin),leg)],**mv[k]))
    return [hd,bd]+r

def gamma(n,mv):
    f=Fig('Gamma%d'%n,seed=n); Y,G,DG,W_,BK=0xD9A21B,0x5C6066,0x3E4147,0xE6E3F2,0x1D1E24; cape=0xC22C2C if n==1 else 0x2458C8
    def fr(q):
        q.put(0,0,8,8,G); q.put(1,4,6,4,W_); q.put(3.5,1,1,3,DG)
        K={'K':0x15161A,'Y':0xF5E03A,'P':0x101010}; e=['KK.....','KYKKK..','KYYPYK.','.KYYYK.','..KKK..']; q.text(.5,2.5,e,0,K); q.text(4,2.5,[r[::-1] for r in e],0,K); q.put(3.5,5,1,.5,0xB9B4CC); q.put(2.5,6.5,3,.5,0x4A3A55); q.put(0,6,1,2,DG); q.put(7,6,1,2,DG)
    side=lambda q:(q.put(0,6,8,2,DG,False),)
    num=['.##.','###.','.##.','.##.','.##.','####'] if n==1 else ['.###.','##.##','...##','..##.','.##..','#####']
    def bf(q):
        for y in(2,4.5,7): q.put(.5,y,1,1,0xEDEDF2); q.put(6.5,y,1,1,0xEDEDF2)
        q.text(3-(0 if n==1 else .25),3,num,0xC4242A if n==1 else 0x1F4FC0); q.put(0,10,8,1.5,BK); q.put(3,9.5,2,2.5,0xC9CCD2); q.put(3.5,10,1,1.5,0x8D9198)
    belt=lambda q:q.put(0,10,q.w,1.5,BK)
    def arm(q): q.put(0,8.5,4,3.5,BK,False); q.put(1.5,7,1,1,0xEDEDF2)
    leg=rows((6,6,BK),(5.5,.5,0x2E3038))
    p=human(f,mv,W_,{'*':lambda q:q.put(0,0,q.w,q.h,G,False),'f':fr,'l':side,'r':side,'b':side},{'f':bf,'l':belt,'r':belt,'b':belt},{'*':arm},{'*':leg},base={'head':G,'body':Y,'arm':Y,'leg':Y}); hd,bd,ra,la=p[:4]
    # helmet: brow ridge, ear discs, then one tall fin or two swept back
    f.part(hd,(0,0,0),(0,0,0),[f.box(-5,-5,-1,1,3,3,0xB8BBC2),f.box(4,-5,-1,1,3,3,0xB8BBC2),f.box(-4,-9,-4,8,1,8,G)])
    if n==1: f.part(hd,(0,-8,-1),(-.32,0,0),[f.box(-.5,-8,-2,1,9,5,DG),f.box(-.5,-11,0,1,3,3,DG)])
    else:
        for s in(-1,1): f.part(hd,(s*2.6,-8,-.5),(-.38,0,s*.34),[f.box(-.5,-8,-1.5,1,9,3,DG),f.box(-.5,-11,-.5,1,3,2,DG)])
    # coat skirt, collar, cape, ray gun, puffy sleeves and trouser legs
    f.part(bd,(0,11,0),(0,0,0),[f.box(-4,0,-2,8,4,4,Y,{'f':lambda q:q.put(3.75,0,.5,4,0x9C7412)},grow=.55)])
    f.part(bd,(0,0,0),(0,0,0),[f.box(-5,-1,-3,10,2,6,cape)]); f.part(bd,(0,.5,2.8),(.13,0,0),[f.box(-6,0,0,12,19,1,cape,{'b':lambda q:[q.put(x,2,.5,17,cape-0x100810) for x in(2,5,9)]})])
    f.part(bd,(4.6,10,-1),(.5,0,-.12),[f.box(0,0,-1,1,4,2,cape),f.box(0,-2,0,1,2,1,0xB8BBC2)])
    for a,s in((ra,-1),(la,1)): f.part(a,(0,0,0),(0,0,0),[f.box(-3 if s<0 else -1,-2,-2,4,4,4,Y,{'l' if s>0 else 'r':lambda q:(q.put(.5,.5,3,3,0xF2F2F2),q.put(1,1,2,2,0xC4242A))},grow=.4),f.box(-3 if s<0 else -1,5,-2,4,2,4,Y,grow=.35)])
    for g in p[4:]: f.part(g,(0,0,0),(0,0,0),[f.box(-2,1,-2,4,5,4,Y,grow=.35)])
    return f

def cellmax(name,mv,arm=True):
    f=Fig(name,'sh_'+name.lower(),D=2,W=256,H=256,scale=3.0,size=(3.6,8.6),seed=7); G,R,K,PU,DG=0x8CC63C,0xC8322A,0x24141A,0x5C2A72,0x3C3E44; r=f.rnd
    gs={'*':spots(r,0x2C4A18,2.6,2)}; rs={'*':spots(r,0x4A0E12,3.4,2)}
    bd=f.part(-1,(0,-2,0),(.08,0,0),[f.box(-5,-2,-3,10,7,6,G,{**gs,'f':both(gs['*'],lambda q:(q.put(3.5,1,3,3,K),q.put(4.5,4,1,2,K)))}),f.box(-9,-12,-4,18,10,9,G,gs)],walk=[0,0,0])
    f.part(bd,(0,0,0),(0,0,0),[f.box(-8,-12,-6,8,8,3,R,rs),f.box(0,-12,-6,8,8,3,R,rs),f.box(-6,-13,-3,12,3,8,PU),f.box(-6,-13,3,12,9,3,R,rs)])
    f.part(-1,(0,3,0),(0,0,0),[f.box(-6,0,-4,12,4,7,R,rs),f.box(-2,0,-5,4,6,2,K),f.box(-6,3,-3,12,1,6,PU)])
    def fr(q):
        q.put(0,0,8,8,G); q.put(0,0,1.5,8,R); q.put(6.5,0,1.5,8,R); q.put(1.5,0,5,1.5,DG); E={'K':0x161616,'O':0xF39A1E,'P':0x101010,'W':0xFFF1C0}
        e=['KKK....','.KKKK..','.KWOPK.','..KOOK.']; q.text(1,2,e,0,E); q.text(3.5,2,[z[::-1] for z in e],0,E); q.put(3.5,4,1,1,0x5E8A24); q.put(2,5,4,2.5,PU); q.put(2.5,5.5,3,1.5,0xF4F4EA); q.put(2.5,6.1,3,.4,0x40303C)
        for x in(3,3.5,4,4.5,5): q.put(x,5.5,.5,1.5,0xD6D6CC) if x in(3.5,4.5) else None
    hd=f.part(-1,(0,-14,-4),(0,0,0),[f.box(-4,-7,-4,8,8,8,G,{'f':fr,'l':rs['*'],'r':rs['*'],'b':rs['*']}),f.box(-2,-10,-4,4,4,7,DG,{'f':lambda q:q.put(1,1,1,2,0x8D9096)})],yaw=[0,.5,0],pitch=[.5,0,0])
    for s in(-1,1): f.part(hd,(s*3.2,-5,-.5),(-.12,0,s*.2),[f.box(-2,-7,-2,4,8,5,R,rs),f.box(-1.5,-12,-1.5,3,6,4,R,rs),f.box(-1,-16,-1,2,5,3,R,rs),f.box(-.5,-19,-.5,1,4,2,R)])
    for k,s in(('ra',-1),('la',1)):
        if s>0 and not arm: f.part(bd,(10,-8,0),(0,0,-.3),[f.box(-2,-3,-3,4,6,6,0x3A1016,{'l':lambda q:q.put(1,1,4,4,0xE0603A)})]); continue
        a=f.part(-1,(s*11,-11,0),(0,0,-s*.12),[f.box(-4 if s<0 else -4,-4,-4,8,8,8,R,rs,grow=.5),f.box(-3,3,-3,6,7,6,G,gs),f.box(-4,9,-4,8,9,8,R,rs),f.box(-4,16,-4,8,1,8,PU,grow=.2)],**mv[k])
        f.part(a,(0,18,-1),(.1,0,0),[f.box(-3,0,-3,6,5,6,PU)]+[f.box(x,4,-3,1,4,2,G) for x in(-3,-1,1)]+[f.box(-2,4,1,1,3,2,G)])
    for k,s in(('rl',-1),('ll',1)):
        a=f.part(-1,(s*4.6,6,0),(0,0,-s*.05),[f.box(-3.5,0,-4,7,8,7,G,gs),f.box(-4,6,-5,8,3,8,R,rs),f.box(-3,8,-3,6,8,6,R,rs,grow=.4)],**mv[k]); f.part(a,(0,15,0),(0,0,s*.05),[f.box(-3,0,-6,6,3,9,G,gs),f.box(-3,1,-8,2,2,2,K),f.box(-1,1,-8,2,2,2,K),f.box(1,1,-8,2,2,2,K)])
    for s in(-1,1): f.part(bd,(s*3,-9,6),(.16,s*.22,s*-.24),[f.box(-4,0,0,8,27,1,0x2B2C33,{'b':lambda q:[q.put(x,1,.5,24,0x55575F) for x in(2,4,6)]}),f.box(-2,27,0,5,4,1,0x2B2C33)])
    t=f.part(-1,(0,5,3),(-.55,0,0),[f.box(-2.5,-2.5,0,5,5,7,R,rs)],idle=[[0,.12*math.sin(i*.52),0] for i in range(13)])
    for w,rx in((4,.35),(4,.45),(3,.4),(3,.3)): t=f.part(t,(0,0,6),(rx,.06,0),[f.box(-w/2,-w/2,0,w,w,7,R,{'d':lambda q:q.put(0,0,q.w,q.h,G,False),**rs})],idle=[[.05*math.cos(i*.52),.14*math.sin(i*.52),0] for i in range(13)])
    f.part(t,(0,0,9),(0,0,0),[f.box(-3,-3,-3,6,6,6,DG)]+[f.box(*b,0x24252A) for b in((-1,-5,-1,2,10,2),(-5,-1,-1,10,2,2),(-1,-1,-1,2,2,6))])
    return f

NG,OR=0x4DBF5F,0xF0922C
def piccolo(name,mv,orange=False,scale=1.0,size=(.6,1.8)):
    f=Fig(name,'sh_piccoloorange' if orange else 'sh_piccolosh',scale=scale,size=size,seed=3); S=OR if orange else NG; band=0xF1DDB4 if orange else 0xE9B7A4; PU=0x7A3FA0 if not orange else 0x8E3AA8; BK=0x4A4652
    def fr(q): face(q,S,0xD42A1E if orange else 0x141414,brow=0x8A4A10 if orange else 0x2A6E38); q.put(1,1.5,2,.5,0xC97418 if orange else 0x3BA04C); q.put(5,1.5,2,.5,0xC97418 if orange else 0x3BA04C)
    def bf(q):
        q.put(2.5 if q.w==8 else 2.5,0,q.w-5,3,S,False); q.put(q.w/2-1,3,2,1.5,S,False); q.put(0,9,q.w,2,BK); q.put(q.w/2-.25,0,.5,4,0xC97418 if orange else 0x3BA04C)
    belt=lambda q:q.put(0,9,q.w,2,BK)
    def arm(q): q.put(0,0,q.w,2.5,PU,False); q.put(0,2.5,q.w,5,band,False); [q.put(0,y,q.w,.5,0xC98A6A if not orange else 0xCDA46A) for y in(3.5,5,6.5)]; q.put(0,7.5,q.w,.5,0xC23028); q.put(0,8,q.w,2,0xB8362C if not orange else 0xC23028,False); q.put(0,10,q.w,2,S,False)
    leg=rows((8.5,3.5,0x8A5A2C),(8,.5,0x5C3A1A)); w=10 if orange else 8
    p=human(f,mv,S,{'f':fr},{'f':bf,'l':belt,'r':belt,'b':belt},{'*':arm,'u':lambda q:q.put(0,0,q.w,q.h,PU,False),'d':lambda q:q.put(0,0,q.w,q.h,S,False)},{'*':leg},torso=(w,12,5 if orange else 4),aw=5 if orange else 4,base={'body':PU,'leg':PU}); hd,bd=p[:2]
    for s in(-1,1):
        f.part(hd,(s*4,-4,0),(0,-s*.35,0),[f.box(-.5 if s<0 else -.5,-2,-1,1,3,3,S),f.box(-.5,-3,1,1,2,2,S)])
        f.part(hd,(s*1.4,-7,-4),(-.5,-s*.3,0),[f.box(-.5,-3,-1,1,3,1,S)]) if orange else f.part(hd,(s*1.4,-7,-4),(.3,-s*.4,0),[f.box(-.5,-2,-2,1,1,3,S),f.box(-.5,-4,-2,1,2,1,S)])
        if orange: f.part(hd,(s*1.4,-7,-4),(-.95,-s*.3,0),[f.box(-.5,-6,-1.4,1,4,1,S)])
    if orange:
        f.part(bd,(0,0,0),(0,0,0),[f.box(-5,1,-3,5,4,1,PU,{'*':lambda q:q.put(2.5,0,2.5,4,S,False)}),f.box(0,1,-3,5,4,1,PU,{'*':lambda q:q.put(0,0,2.5,4,S,False)})])
        for a in p[2:4]: f.part(a,(0,0,0),(0,0,0),[f.box(-4 if a==p[2] else -1,-2,-2.5,5,5,5,PU,grow=.6)])
    for g in p[4:]: f.part(g,(0,0,0),(0,0,0),[f.box(-2,0,-2,4,8,4,PU,grow=.4)])
    f.part(bd,(3,10,-3.2),(0,0,-.1),[f.box(-1,0,0,2,5,1,BK)])
    return f

def gohan(name,mv,beast):
    import sparking_models as K
    f=Fig(name,seed=5,H=512); S=SKIN; H=0xB6B8CA if beast else 0x1C1C22; DS=0xC99A6E
    def bf(q): q.put(2.5,0,3,2.5,S,False); q.put(3,2.5,2,1.5,S,False); q.put(0,9,8,2,SASH); q.put(3.75,.5,.5,2.5,DS)
    belt=lambda q:q.put(0,9,q.w,2,SASH)
    def arm(q): q.put(0,0,4,2,GI,False); q.put(0,7,4,3,0x24242C,False)
    p=human(f,mv,S,{'f':lambda q:face(q,S,0xE0201C if beast else 0x141414,brow=0x6E7086 if beast else 0x1A1A1E)},{'f':bf,'l':belt,'r':belt,'b':belt},{'*':arm,'u':lambda q:q.put(0,0,4,4,GI,False)},{'*':rows((8.5,3.5,0x9A7438),(8.5,.5,0x6E5226))},base={'body':GI,'leg':GI})
    f.part(p[0],(0,0,0),(0,0,0),[f.box(-4,-8,-4,8,2,8,H,grow=.12),f.box(-4,-6,1,8,5,3,H,grow=.12)]); wear(f,p[0],K.gohan_beast() if beast else K.gohan_grown(),H,0xE8E9F4 if beast else None)
    f.part(p[1],(2.5,10.5,-3.1),(0,0,-.12),[f.box(-1,0,0,2,5,1,SASH)])
    for g in p[4:]: f.part(g,(0,0,0),(0,0,0),[f.box(-2,0,-2,4,9,4,GI,grow=.35)])
    return K.trim_(f)

def saiyaman(n,mv,ssj=False):
    f=Fig('SaiyamanX%d'%n+('SSJ' if ssj else ''),seed=10+n,scale=.95,size=(.6,1.75)); LT,DK=0xDCE1EA,0x565A64; T,Q=(LT,DK) if n==1 else (DK,LT); GO=0xE8B936; RD=0xCC2E32
    S_=['.###.','#...#','#....','.###.','....#','#...#','.###.']
    def fr(q):
        if ssj: return face(q,SKIN,0x2FA8A0,brow=0xE8C22E)
        q.put(0,0,8,4,Q); q.text(2.75,.25,S_,RD); q.put(0,3.75,8,1.75,0x1E2A30); q.put(1,4,2.5,.5,0x5C8E96); q.put(1,5.5,6,2.5,SKIN); q.put(3,6.5,2.5,.5,0x9C4A3C); q.put(0,5.5,1,2.5,Q); q.put(7,5.5,1,2.5,Q)
    def bf(q): q.put(1,2,6,.5,T-0x202020); q.put(3.75,2,.5,5,T-0x202020); q.put(0,9.5,8,2,GO); q.put(2.5,9,3,3,0xD0D4DA); q.put(3,9.5,2,2,0x1C1C22); q.text(3.5,9.75,['.#','##','.#'] if n==1 else ['##','.#','#.','##'],0xFFFFFF)
    belt=lambda q:q.put(0,9.5,q.w,2,GO)
    arm=lambda q:(q.put(0,8,4,.75,GO),q.put(0,8.75,4,3.25,0xE9EBEF if n==1 else 0x3C3E46,False))
    p=human(f,mv,SKIN,{'f':fr},{'f':bf,'l':belt,'r':belt,'b':belt},{'*':arm},{'*':rows((8,.75,GO),(8.75,3.25,0xE9EBEF))},base={'head':SKIN if ssj else Q,'body':T,'arm':Q,'leg':Q})
    if ssj: f.part(p[0],(0,0,0),(0,0,0),[f.box(-4,-8,-4,8,2,8,0xFCE97A,grow=.12),f.box(-4,-6,1,8,5,3,0xFCE97A,grow=.12)]); wear(f,p[0],short_hair(lock=False),0xFCE97A,0xFFF8C8)
    else: f.part(p[0],(0,0,0),(0,0,0),[f.box(-4,-8,-4,8,4,8,Q,{'f':lambda q:q.text(2.75,.25,S_,RD)},grow=.35),f.box(-5,-5,-1,1,2,2,GO),f.box(4,-5,-1,1,2,2,GO)])
    f.part(p[1],(0,0,0),(0,0,0),[f.box(-5,-1,-3,10,2,6,RD)]); f.part(p[1],(0,.5,2.6),(.15,0,0),[f.box(-5,0,0,10,18,1,RD,{'b':lambda q:[q.put(x,2,.5,16,0x9E1E24) for x in(2,5,8)]})])
    return f

def beta(mv):
    f=Fig('Beta7',seed=20,scale=1.12,size=(.8,2.1)); S=0xB9A48E; B=0x3E6E8C; K=0x1C1C24; Y=0xE2B32E
    def fr(q): q.put(0,0,8,3,K); q.put(0,2,8,1,Y); face(q,S,0xC22A22,y=3.5); q.put(1,1.5,.5,6,0x6A4A3C); [q.put(.5,y,1.5,.25,0x6A4A3C) for y in(3,5,7)]
    def bf(q): q.put(3,2,4,5,0xE8E4D8); q.text(3.75,2.5,['###.','#..#','###.','#..#','#..#','###.'],0xB02A2A); q.put(0,10,10,1.5,K); q.put(4,9.5,2,2.5,Y); q.put(1,0,.5,9,0x2C5068)
    belt=lambda q:q.put(0,10,q.w,1.5,K)
    p=human(f,mv,S,{'f':fr,'*':lambda q:(q.put(0,0,q.w,3,K,False),q.put(0,2,q.w,1,Y))},{'f':bf,'l':belt,'r':belt,'b':belt},{'*':lambda q:(q.put(0,0,5,4,B,False),q.put(0,4,5,.5,0x6A4A3C),q.put(0,8.5,5,3.5,K,False))},{'*':rows((7,5,K))},torso=(10,12,5),aw=5,base={'body':B,'leg':B})
    f.part(p[0],(0,-8,0),(0,0,0),[f.box(-3,-1,-3,6,2,6,K)]); return f

def hedo(mv):
    f=Fig('DrHedo',seed=21,scale=.8,size=(.7,1.5)); W=0xF1F1F4; K=0x18181C
    def fr(q): face(q,SKIN,0x141414,angry=False); q.put(1,2.25,2.5,1,K); q.put(4.5,2.25,2.5,1,K); q.put(0,0,8,1.5,K); q.put(2.5,6.25,3,.5,0x9C4A3C); q.put(.5,5.5,1,1,0xF0A890); q.put(6.5,5.5,1,1,0xF0A890)
    def bf(q):
        for y in(2,5,8): q.put(3,y,1,1,0xB9BEC8); q.put(6.5,y,1,1,0xB9BEC8)
        q.put(7.5,2,2,2,0xF6D42C); q.text(7.5,2,['....','#..#','....','.##.'],K); q.put(0,0,3,1.5,0x2B3A66); q.put(4.75,1.5,.25,10,0xC9CCD6)
    p=human(f,mv,SKIN,{'f':fr,'*':lambda q:q.put(0,0,q.w,4,K,False)},{'f':bf},{'*':rows((9.5,2.5,SKIN))},{'*':rows((8.5,3.5,0xF0C22A))},torso=(10,12,7),base={'body':W,'arm':W,'leg':0x2E4E9C})
    f.part(p[0],(0,0,0),(0,0,0),[f.box(-4,-8,-4,8,3,8,K,{'f':lambda q:q.put(1,1,3,.5,0x4C5060)},grow=.4),f.box(-4,-6,0,8,5,4,K,grow=.4)]); f.part(p[1],(0,9,0),(0,0,0),[f.box(-5,0,-3.5,10,6,7,W,{'f':lambda q:q.put(4.75,0,.25,6,0xC9CCD6)},grow=.4)]); return f

def magenta(mv):
    f=Fig('Magenta',seed=22,scale=.82,size=(.8,1.5)); S=0xD9A070; M=0x9C2468; K=0x1E1A1E; GO=0xE8C040
    def fr(q): face(q,S,0x141414,brow=K); q.put(2,5.75,4,.75,K); q.put(3,6.75,2,.5,0x7A3A30)
    def bf(q): q.put(4,0,2,6,0xF2EFF2); q.put(4.5,.5,1,5.5,0xE2C044); q.put(3,0,1,5,0x6E1648); q.put(6,0,1,5,0x6E1648); q.put(4.75,7,.5,.5,GO); q.put(1.5,8,3,.25,GO)
    p=human(f,mv,S,{'f':fr},{'f':bf},{'*':rows((9.5,2.5,S))},{'*':rows((9.5,2.5,0xE9E2EE),(11,1,0x7A4A9C))},torso=(10,12,7),base={'body':M,'arm':M,'leg':M})
    f.part(p[0],(0,0,0),(0,0,0),[f.box(-4,-8,-1,8,3,5,K,grow=.4),f.box(-4,-6,1,8,4,3,K,grow=.35)]); f.part(p[1],(0,8,0),(0,0,0),[f.box(-5,0,-3.5,10,5,7,M,{'f':lambda q:q.put(4.75,0,.25,5,0x6E1648)},grow=.35)]); return f

def carmine(mv):
    f=Fig('Carmine',seed=23,scale=1.08,size=(.6,2.2)); S=SKIN; RD=0xA81E28; K=0x17171B
    def fr(q): face(q,S,0x141414,angry=False); q.put(.5,3.5,3,.25,K); q.put(4.5,3.5,3,.25,K); q.put(3.5,4,1,.25,K); q.put(.5,5.5,3,.25,K); q.put(4.5,5.5,3,.25,K); q.put(.5,3.5,.25,2,K); q.put(7.25,3.5,.25,2,K)
    def bf(q): q.put(3,0,2,5.5,0xF2EFEA); q.put(3.5,.5,1,6,0xD0303A); q.put(2,0,1,5,0x7A121A); q.put(5,0,1,5,0x7A121A); q.put(3.75,8,.5,.5,0xE8C040)
    p=human(f,mv,S,{'f':fr},{'f':bf},{'*':rows((9.5,2.5,S),(9,.5,0xF2EFEA))},{'*':rows((10,2,K))},aw=3,base={'body':RD,'arm':RD,'leg':RD})
    f.part(p[0],(0,0,0),(0,0,0),[f.box(-4,-8,-4,8,2,8,K,grow=.3),f.box(-4,-6,1,8,5,3,K,grow=.3),f.box(-4,-13,-4,8,5,9,K),f.box(-3,-14,-3,6,1,7,K)]); f.part(p[0],(0,-9,-4),(.25,0,0),[f.box(-4,-4,-5,8,5,6,K,{'f':lambda q:q.put(2,1,4,.5,0x50525E)}),f.box(-3,-3,-7,6,4,2,K)]); return f

def pan(mv):
    f=Fig('Pan',seed=24,scale=.6,size=(.5,1.15)); K=0x16161C; GY=0x9A9CB0; RD=0xB4262C
    def fr(q): face(q,SKIN,0x141414,angry=False); q.put(1.5,5.5,1,.5,0xF4A898); q.put(5.5,5.5,1,.5,0xF4A898); q.put(3,6.25,2,.75,0xC04038); q.put(0,0,8,2,K)
    def bf(q): q.put(1,2,6,5,0xDCDDE6); q.text(1.75,3,['##.###.#.#','##..#..###','##..#..#.#'],0x2C3860); q.put(0,10,8,2,K,False)
    p=human(f,mv,SKIN,{'f':fr},{'f':bf,'*':rows((10,2,K))},{'*':lambda q:(q.put(0,0,3,4,GY,False),q.put(0,9,3,3,RD,False))},{'*':rows((9,3,RD),(11.5,.5,0xE8E8E8))},aw=3,base={'body':GY,'leg':K})
    f.part(p[0],(0,0,0),(0,0,0),[f.box(-4,-8,-4,8,3,8,K,grow=.5),f.box(-4,-6,-1,8,6,5,K,grow=.5)]); 
    for s in(-1,1): f.part(p[0],(s*3.5,-2,1),(0,0,-s*.35),[f.box(-1,-1,-2,2,3,4,K)])
    return f

def old(name,src,models,sizes,k=1.0,size=None,paint=None):
    """a character of the mod in new colours and another size"""
    o=json.loads(json.dumps(models[src])); im=np.array(Image.open(A+'textures/entity/npc/%s.png'%o['tex']).convert('RGBA')); paint(im,np.random.RandomState(4)); o['tex']='sh_'+name.lower(); Image.fromarray(im).save(A+'textures/entity/npc/%s.png'%o['tex'])
    for p in o['parts']:
        if p['p']<0 and k!=1: g=p.setdefault('m',[1,0,0,0,0,1,0,0,0,0,1,0]); g[0]*=k; g[5]*=k; g[10]*=k; g[3]*=k; g[11]*=k; g[7]=g[7]*k+1.5*(1-k)
    o['size']=list(size or sizes[src]); models[name]=o; sizes[name]=o['size']; return name
def silver(im,r):
    H,W=im.shape[:2]; dark=(im[...,3]>0)&(im[...,:3].max(-1)<45); eye=np.zeros((H,W),bool); eye[8:16,8:16]=True; hair=dark&~eye
    v=r.randint(-14,10,(H,W)); im[...,:3][hair]=np.clip(np.stack([222+v,226+v,238+v],-1),0,255).astype(np.uint8)[hair]; im[...,:3][dark&eye]=(150,156,176)
def dinodroid(im,r):
    H,W=im.shape[:2]; a=im[...,:3].astype(float); m=im[...,3]>0; g=a.mean(-1,keepdims=True); brown=(a[...,0]>a[...,2]*1.6)&(a[...,0]<200)&m; o=np.clip(g/90*np.array([226,138,40]),0,255); im[...,:3][brown]=o[brown]
    for y in range(6,H,16):   # stitched together, like all of Hedo's first androids
        for x in range(0,W):
            if brown[y,x] and x%2==0:
                im[y,x,:3]=(70,38,20)
                if x%6==0: im[max(0,y-1):y+2,x,:3]=(70,38,20)
def build(models,sizes):
    mv=moves(models); L=[gamma(1,mv),gamma(2,mv),cellmax('CellMax',mv),cellmax('CellMax2',mv,False),piccolo('PiccoloSH',mv),piccolo('PiccoloOrange',mv,True,1.2,(.8,2.3)),piccolo('PiccoloGiant',mv,True,4.2,(3,8.2)),gohan('GohanSH',mv,False),gohan('GohanBeast',mv,True)]+[saiyaman(n,mv,s) for n in(1,2) for s in(False,True)]+[beta(mv),hedo(mv),magenta(mv),carmine(mv),pan(mv)]
    for f in L: f.save(models,sizes)
    return [f.name for f in L]+[old('Dinodroid','EntityDino01',models,sizes,.55,(3.4,6.2),dinodroid),old('GokuUI','Goku_enemy',models,sizes,paint=silver)]

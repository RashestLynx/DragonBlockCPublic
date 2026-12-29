"""Shapes and pictures of the characters that Sparking! ZERO has and the original mod has not, drawn from scratch. Run by make_sparking.py."""
import json,os
import numpy as np
import superhero_models as M
from superhero_models import Fig,HEAD,SKIN,face,rows,both,spots,spike,lock,wear,human,old,rgb
GOLD,GOLD_TIP,BLACK,BLUE_H=0xFCE97A,0xFFF8C8,0x1C1C22,0x3FC8F0
dk=lambda c,k=.72:int(sum(int(min(255,v*k))<<s for v,s in zip(rgb(c),(16,8,0))))
SRC={}; THEIRS=set()   # who wears hair of the mod: make_public.py keeps those out of the public repository
def borrow(f,parent,src,col,tip=None,grow=0):
    """the hair of a character of the mod, box by box, in another colour"""
    THEIRS.add(f.name); P=SRC[src]['parts']; root=next(i for i,p in enumerate(P) if 'yaw' in p); at={root:parent}
    def paint(q):
        for x in range(q.a.shape[1]): q.a[:,x]*=(1.08 if (x+f.rnd.randint(3))%3 else .86)
    for i,p in enumerate(P):
        if p['p'] not in at: continue
        b=[f.box(q[2],q[3],q[4],*[max(1,int(round(v))) for v in q[5:8]],col,{'*':paint},grow=q[8]+grow) for q in p['b'] if [round(v) for v in q[5:8]]!=[8,8,8]]
        at[i]=f.part(at[p['p']],p['at'],p['rot'],b)
def original_fourth(col,tip=None,bangs=True):
    """the mod's own hair of the fourth stage, which the user likes best: read from hair.json and laid out as Hair.java does it (56 places, each a lock of up to four pieces)"""
    def go(f,p):
        THEIRS.add(f.name); code=json.load(open(M.A+'hair/hair.json'))['ss4']; two=lambda i:(ord(code[i])-48)*10+ord(code[i+1])-48; dial=lambda i:(min(82,max(18,two(i)))-50)*.1
        side=[0,0,0,0,1,1,1,2,2,3]; right=[3,2,1,0,3,2,1,3,2,3]; left=[0,1,2,3,1,2,3,2,3,3]; wide=[1.1,1,.9,.8]; hinge=[0,1.5,2.5,2.5]
        for n in range(0 if bangs else 4,56):
            a=n*14; long=two(a)
            if not long: continue
            x,y,z,b,q=[dial(a+k) for k in(2,4,6,8,10)]; F,R,L,B=n<4,4<=n<14,14<=n<24,24<=n<40; i=n-(0 if F else 4 if R else 14 if L else 24 if B else 40)
            at=(-2.999+(i*2 if F else -1 if R else 7 if L else i%4*2),-7+(side[i]*2 if R or L else i//4*2 if B else -.5),-3.999+(right[i]*2+1 if R else left[i]*2+1 if L else 8 if B else 0 if F else i//4*2+.9))
            bend=[0,b*.3*(1-q*.3 if q>.5 else 1-q*.1 if q<-.5 else 1),b*.3,b*.3*(1+q*.1 if q>.5 else 1+q*.3 if q<-.5 else 1)]; grow=[1,min(long/33,1),min(1,max(0,(long-33)/33)),max(0,(long-66)/33)]; h=p[0]; tone=f.rnd.choice((.88,.95,1.02,1.09))
            for s in range(4):
                if s and grow[s]<=0: break
                c=rgb(col)*tone; c=c if tip is None else c+(rgb(tip)-c)*s/3*.55
                def paint(q_,c=c):
                    q_.a[:]=c
                    for k in range(q_.a.shape[1]): q_.a[:,k]*=(1.04 if f.rnd.randint(3) else .92)
                rot=(x,y,z) if s==0 else (bend[s],0,0) if F or B else (0,0,bend[s] if L else -bend[s])
                h=f.part(h,at if s==0 else (0,hinge[s]+grow[s-1]*.15-.15,0),rot,[f.box(-1,-1 if s==0 else 0,-1,2,max(1,int(round(3*grow[s]))),2,col,{'*':paint},grow=wide[s]-1)])
    return go
def cap(f,h,col,low=5): f.part(h,(0,0,0),(0,0,0),[f.box(-4,-8,-4,8,2,8,col,grow=.12),f.box(-4,-6,1,8,low,3,col,grow=.12)])
S5=[(4,4),(3,4),(2,3),(1,2)]; S6=[(4,5),(3,5),(2,4),(1,3)]; S3=[(3,3),(2,2),(1,2)]
def mane(n=7,front=True):
    """long hair of the third stage: swept up on top, a mane down to the waist"""
    l=[lock((-1.6,-7,-3.2),-.25,[(.9,2,2),(.8,2,3),(.4,1,3)]),lock((1.6,-7,-3.2),.25,[(.9,2,2),(.8,2,3),(.4,1,3)])] if front else []
    for rx,rz,at in((-.2,.12,(1,-6.4,-1.6)),(-.2,-.2,(-1.2,-6.4,-1.6)),(-.3,.55,(2.6,-6,-1)),(-.3,-.6,(-2.6,-6,-1)),(-.7,.05,(0,-6,.6)),(-.8,.6,(2.6,-5,.8)),(-.8,-.6,(-2.6,-5,.8))): l.append(spike(rx,rz,at,S6))
    for i in range(n):
        x=(i-(n-1)/2)*1.25; l.append(lock((x*.8,-4+abs(x)*.3,2.2),-x*.05,[(-1.7,4,4),(-.75,4,6),(-.25,4,6),(-.1,3,5),(.1,2,4),(.1,1,3)]))
    return l
def wild():
    """long loose black hair of the fourth stage"""
    l=[lock((-2.2,-6.8,-3),-.25,[(1.1,2,2),(.9,2,3),(.4,1,3)]),lock((1.4,-7,-3),.2,[(1.1,2,2),(.9,2,3),(.4,1,2)])]
    for rx,rz,at in((-.15,.35,(1.6,-6.4,-1.8)),(-.15,-.4,(-1.6,-6.4,-1.8)),(-.4,0,(0,-6.4,-.4)),(-.5,.8,(3,-5.4,0)),(-.5,-.8,(-3,-5.4,0)),(-.9,.3,(1.6,-5.4,1.4)),(-.9,-.3,(-1.6,-5.4,1.4)),(-.7,1.3,(3,-4,1)),(-.7,-1.3,(-3,-4,1))): l.append(spike(rx,rz,at,S5))
    for x in(-3,-1.4,.2,1.8,3.2): l.append(lock((x,-3.4,2.2),-x*.07,[(-1.7,4,3),(-.8,4,5),(-.2,3,4),(.1,2,3)]))
    return l
def sweep(at,rx,rz,w,length,bend=(0,0),n=5,flat=.8,tip=.9,fat=1.35):
    """one thick lock in n pieces, as the mod builds its hair, but running out into a point; bend: how much it turns in all; fat: above 1 it stays broad for longer"""
    root=last=None; h=length/n
    for i in range(n):
        k=w+(tip-w)*(i/(n-1))**fat; a=max(1,int(k)); g=(k-a)/2; d=max(1,int(round(a*flat))); L=int(round(h+1))
        q={'at':list(at) if i==0 else [0,-h,0],'rot':[rx,0,rz] if i==0 else [bend[0]/(n-1),0,bend[1]/(n-1)],'boxes':[(-a/2,-L,-d/2,a,L,d,g,i/(n-1))],'kids':[]}
        if last: last['kids']=[q]
        else: root=q
        last=q
    return root
def shingles(rows):
    """hair down the back in rows that lie over each other, every lock ending in a point that stands off a little. rows: (height, how far back, half width, locks, length, steepness)"""
    l=[]
    for r,(y,z,hw,n,length,rx) in enumerate(rows):
        for i in range(n):
            t=(i/(n-1)*2-1) if n>1 else 0; l.append(sweep((t*hw,y+abs(t)*.5,z-abs(t)*1.1),rx,-t*.4+(.06 if (i+r)%2 else -.05),5,length*(1-.12*abs(t))*(1.1 if (i+r)%2 else .92),(-.35,t*.3),5,.6))
    return l
def third(up=1.0,front=True):
    """hair of the third stage: no fringe but one single lock that falls over the brow (the user's wish), everything swept up and back, a mane of big overlapping locks as wide as the shoulders down past the belt"""
    l=[sweep((-1.3,-7.9,-3.7),2.45,-.3,3,5.1,(.95,.75),6,.6,.9)] if front else []
    l+=[sweep((-1.5,-6.8,-2.6),-.12,-.16,5,11*up,(-.75,.1)),sweep((1.8,-6.8,-2.6),-.16,.28,5,10.2*up,(-.7,-.1)),sweep((-3,-6.2,-2.2),-.2,-.6,5,10.6*up,(-.55,.25)),sweep((3.1,-6,-2.2),-.2,.72,5,11*up,(-.55,-.3)),
        sweep((.2,-7,-1),-.42,.05,6,11.4*up,(-.65,.05)),sweep((-1.8,-6.4,.5),-.72,-.3,6,11*up,(-.5,.05)),sweep((1.8,-6.2,.5),-.76,.34,6,10.4*up,(-.5,-.05)),sweep((0,-6,2.2),-1.15,0,6,10.5,(-.5,0))]
    for s,a in((-1,1.0),(1,.94)): l+=[sweep((s*3.4,-4.8,-1.4),-.45,s*1.2,5,10.4*a,(-.35,-s*.2)),sweep((s*3.5,-2.6,-.4),-.75,s*1.75,5,10*a,(-.3,s*.05)),sweep((s*3.3,-.6,1),-1.1,s*2.2,5,10*a,(-.25,s*.2)),sweep((s*2.9,-5,1.4),-1.0,s*.85,5,10.6*a,(-.4,0))]
    return l+shingles([(-4.8,3.4,2.6,3,10.5,-1.8),(-2,4.4,3.6,3,11.5,-2.25),(1.5,5.2,3.8,4,12,-2.5),(5.5,5.6,3.6,3,12,-2.7),(9.5,5.6,2,2,11,-2.85)])
def third_vegeta():
    """Vegeta's third stage as in Daima: no fringe, a pointed hairline, everything standing up in one tall flame of big smooth points that leans back, and only short points behind that end at the neck"""
    l=[{'at':[0,0,0],'rot':[0,0,0],'boxes':[(-4,-8,-4,8,1,8,.12,.3),(-4,-7,1,8,7,3,.12,.3),(-4,-7,-1,8,3,2,.12,.3),(-2,-7,-4,4,1,1,.14,.3),(-1,-6,-4,2,1,1,.16,.3)],'kids':[]}]
    big=lambda at,rx,rz,w,length,bend=(0,0):sweep(at,rx,rz,w,length,bend,6,.8,.7,1.15)
    l+=[big((-.4,-7.2,-2.8),.06,-.05,5,15,(-.5,.05)),big((-2.2,-7,-2.6),.02,-.26,5,12.5,(-.45,.22)),big((2.1,-7,-2.6),.02,.22,5,13.5,(-.45,-.18)),
        big((.6,-7,-.4),-.14,.04,6,19,(-.4,-.02)),big((-1.8,-6.8,.2),-.2,-.2,6,17,(-.4,.14)),big((2,-6.6,.8),-.3,.24,6,16.5,(-.35,-.14)),big((-.2,-6,2),-.52,-.03,6,17,(-.3,0))]
    for s,a in((-1,1.0),(1,.94)): l+=[big((s*3,-6,-1.8),-.06,s*.6,5,13*a,(-.35,-s*.42)),big((s*3.2,-4.6,-.4),-.3,s*.92,5,11.5*a,(-.3,-s*.4)),big((s*2.8,-5,1.8),-.68,s*.5,5,14*a,(-.25,-s*.2)),
        big((s*2.6,-3,2.4),-1.02,s*.62,5,11.5*a,(-.15,-s*.1)),big((s*2.2,-1.6,2.8),-1.55,s*.4,4,7.5*a,(-.1,0))]
    return l+[big((.2,-4,3),-.98,.04,6,14,(-.2,0)),big((0,-1.8,3),-1.5,0,5,9,(-.15,0)),big((-1,-.6,2.8),-2.05,-.08,4,5,(-.1,0)),big((1.1,-.6,2.8),-2.0,.1,4,4.6,(-.1,0))]
def small(at,rx,rz,w,length,bend=(0,0),n=4): return sweep(at,rx,rz,w,length,bend,n,.7,.7,1.05)
def fringe(k=1.0):
    """small pointed locks that hang on the brow, as after the haircut in the Room of Spirit and Time"""
    return [small((x,-7.7,-3.6),2.3,rz,w,l*k,(.72,b)) for x,rz,w,l,b in((-2.8,-.05,2,3.6,.05),(-1.5,.1,3,5.2,-.3),(.3,-.12,2,3.6,.1),(1.6,-.2,3,4.8,.2),(2.8,.05,2,3.2,-.05))]
def gohan_cut(gold=False):
    """Gohan's hair after his father cut it, after the anime: a close round cap; one big lock on the crown curls up and over to his right, two broad leaves lie to the right below it, on the left only small tufts; a point in the middle of the brow with a small one on each side; nothing hanging beside the face (the user's wish), short behind. gold: as a Super Saiyan the same cut stands up a little more, has more leaves and a parted brow"""
    big=lambda at,rx,rz,w,l,b=(0,0):sweep(at,rx,rz,w,l,b,7,.65,.5,1.25)
    l=[{'at':[0,0,0],'rot':[0,0,0],'boxes':[(-4,-8,-4,8,1,8,.35,.15),(-4,-9,-3,8,1,6,.35,.2),(-3,-9,-4,6,1,8,.35,.2),(-3,-10,-3,6,1,6,.3,.3),(-4,-8,-1,8,5,4,.45,.15),(-3,-8,1,6,5,3,.55,.15),(-4,-7,-2,8,2,1,.35,.1),(-3,-3,3,6,1,1,.3,.1)],'kids':[]}]
    if gold:
        gb=lambda at,rx,rz,w,l,b=(0,0):sweep(at,rx,rz,w,l,b,8,.65,.4,1.1)
        l+=[gb((-1.1,-9,-1.4),.04,0,5,8.4,(0,-.75)),gb((-2.5,-8.7,-1.4),.04,-.7,5,8,(0,-.75)),gb((-3.1,-7.6,-.8),0,-1.2,4,6.6,(0,-.65)),gb((-3.3,-6.6,.2),-.1,-1.65,3,4.8,(0,-.45)),
            gb((1.2,-9,-.6),-.05,.2,3,5,(0,-.1)),gb((2.4,-8.8,-.4),-.05,.62,3,5,(0,.1)),gb((3.1,-8,.2),-.05,1.05,3,4.6,(0,.2)),gb((3.5,-6.9,.8),-.1,1.5,2,3.4,(0,.25)),
            gb((-1.4,-8.8,1.2),-.3,-.35,4,7,(-.15,-.5)),gb((1.2,-8.6,1.4),-.45,.3,4,5.4,(-.15,0)),gb((-.2,-7.8,2.6),-.95,-.05,4,4.6,(-.2,0))]
        return l+[small((-.4,-7.9,-4),2.75,.42,2,4.6,(.2,-.75),6),small((.4,-7.9,-4.1),2.75,-.42,2,4.4,(.2,.75),6),small((-2.4,-7.7,-3.9),2.6,.2,2,2.8,(.45,-.2)),small((2.5,-7.7,-3.9),2.6,-.2,2,2.6,(.45,.2))]
    l+=[big((-1.2,-9,-1.2),.02,-.02,4,6.6,(0,-.8)),big((-2.7,-8.5,-1.2),.02,-.85,4,6.4,(0,-.75)),big((-3.2,-7,-.4),0,-1.5,3,4.8,(0,-.6)),
        big((2,-9,.2),-.1,.35,2,3,(0,-.2)),big((3,-8.5,.4),0,.95,2,3.2,(0,.2)),big((3.5,-7.2,1),-.1,1.45,2,2.6,(0,.3)),big((0,-8.4,2.4),-.95,-.1,4,3.6,(-.2,0))]
    return l+[small((-2.4,-7.6,-3.9),2.6,.06,2,2.6,(.45,-.05)),small((-.1,-7.6,-4),2.6,-.04,3,4.7,(.5,-.1),5),small((2.2,-7.6,-3.9),2.6,-.06,2,3,(.45,.05))]
def gohan_flame(k=1.0,bang=1.0):
    """Super Saiyan 2: everything stands up in one thick flame of long points, wider than the head, and one thin lock curls down over the brow"""
    big=lambda at,rx,rz,w,l,b=(0,0):sweep(at,rx,rz,w,l*k,b,6,.8,.6,1.05)
    l=[big((x,-7,-2.8),.08,z,4,h,(-.3,b)) for x,z,h,b in((-2.8,-.36,10.5,.12),(-1,-.12,13,.06),(.8,.1,12,-.05),(2.6,.34,11,-.12))]
    l+=[big((x,-6.8,-.8),-.1,z,5,h,(-.3,b)) for x,z,h,b in((-2.8,-.3,14.4,.1),(-.6,-.02,17.4,.04),(1,.12,16,-.04),(2.8,.36,13.8,-.1))]+[big((x,-6.4,1.2),-.36,z,5,h,(-.25,0)) for x,z,h in((-2,-.2,14.6),(.2,.02,15.6),(2.1,.22,14))]
    for s,a in((-1,1.0),(1,.95)): l+=[big((s*3.2,-6.2,-2.2),.02,s*.72,4,10.6*a,(-.1,-s*.12)),big((s*3.3,-5.2,-1),-.15,s*1.02,4,9*a,(-.1,-s*.1)),big((s*3.2,-4,.4),-.4,s*1.3,4,6.6*a,(-.1,-s*.1)),big((s*2.8,-5.6,1),-.4,s*.62,5,12*a,(-.2,-s*.05)),big((s*2.6,-4.6,2.2),-.75,s*.7,5,10*a,(-.15,0)),big((s*2.2,-2.8,2.8),-1.15,s*.6,4,6.6*a)]
    l+=[big((0,-5.4,2.4),-.66,.05,5,13.4,(-.2,0)),big((0,-4,3),-1.0,-.05,5,9.6,(-.1,0)),big((0,-2.4,3),-1.45,0,5,5.6),small((0,-1,3),-2.1,0,4,3.2)]
    return l+([sweep((-1.7,-7.3,-3.5),1.35,.16,2,9.6*bang,(1.75,-.3),8,.9,.8,1.7)] if bang else [])
def gohan_grown(k=1.0,bang=1.0):
    """the grown Gohan: short, standing up in uneven points that lean back, bare temples, one small lock on the brow"""
    big=lambda at,rx,rz,w,l,b=(0,0):sweep(at,rx,rz,w,l*k,b,5,.8,.7,1.0)
    l=[big((x,-7.1,-2.7),.12,z,4,h,(-.3,b)) for x,z,h,b in((-2.7,-.42,6.6,.1),(-1,-.14,8.4,.05),(1,.12,7.4,0),(2.7,.46,6.8,-.1))]+[big((x,-6.9,-.6),-.1,z,5,h,(-.25,b)) for x,z,h,b in((-2.7,-.38,8.2,.05),(-.2,.02,11,.1),(2.6,.36,9,-.05))]+[big((x,-6.2,1.4),-.5,z,5,h,(-.2,0)) for x,z,h in((-1.9,-.26,8.4),(1.8,.24,9))]
    for s,a in((-1,1.0),(1,.94)): l+=[big((s*3.1,-6.2,-1.4),-.02,s*.86,4,5.8*a),big((s*3,-5.2,.6),-.35,s*1.12,4,4.6*a),big((s*2.4,-4.8,2.4),-.9,s*.55,5,6.4*a),small((s*2.4,-3,3),-1.6,s*.3,4,3.2*a)]
    return l+[big((0,-4.6,2.8),-1.0,0,5,7),small((0,-2.8,3.2),-1.7,0,4,3.4)]+([small((-1.7,-7.6,-3.6),2.2,.06,2,5*bang,(.75,-.35),5),small((-.3,-7.7,-3.6),2.35,-.2,2,2.8*bang,(.6,0))] if bang else [])
def gohan_future():
    """the Gohan of the ruined future, after The History of Trunks: a smooth round dome, closely cut and plain behind; bare temples, three small points on the brow with skin showing between them (the user's choice), and on his right side only a tuft of big bent points, the highest curling up, the lowest hanging by the ear"""
    pt=lambda at,rx,rz,w,l,b=(0,0),flat=.6:sweep(at,rx,rz,w,l,b,8,flat,.5,1.0)
    l=[{'at':[0,0,0],'rot':[0,0,0],'boxes':[(-4,-8,-4,8,1,8,.3,.2),(-4,-10,-3,8,2,6,.5,.3),(-3,-10,-4,6,2,8,.5,.3),(-3,-11,-3,6,1,6,.6,.4),(-2,-12,-2,4,1,4,.6,.5),(-4,-8,-1,8,5,4,.45,.2),(-3,-8,1,6,6,3,.6,.2),(-4,-7,-2,8,2,1,.35,.15),(-4,-5,-2,8,1,1,.2,.1)],'kids':[]}]
    l+=[small((-2.7,-7.5,-3.9),2.6,.1,2,2.7,(.45,.05)),small((-.5,-7.5,-3.9),2.6,-.02,2,3.9,(.5,-.04)),small((1.7,-7.5,-3.9),2.6,-.1,2,3,(.45,-.05))]
    return l+[pt((-2.2,-9.4,-1.6),.02,-.42,5,7.6,(0,-1.0)),pt((-3,-8.6,-1),0,-1.12,5,7.8,(0,-.75)),pt((-3.4,-7.6,-.8),0,-1.75,4,5.6,(0,-.6)),pt((-3.6,-6.8,-.2),0,-2.2,3,4.6,(0,-.45)),pt((3.7,-6.8,1),0,1.9,2,2,(0,.3))]
def gohan_future_gold():
    """the same Gohan as a Super Saiyan, after The History of Trunks: short hair. A close crown of small pointed leaves rises only about a third of a head above the skull and is no wider than the head; from a parting in the middle short locks lie in bows on the forehead; cropped sides and back"""
    leaf=lambda at,rx,rz,w,l,b=(0,0):sweep(at,rx,rz,w,l,b,5,.6,.4,1.0)
    bow=lambda at,rz,w,l,b:sweep(at,0,rz,w,l,(0,b),7,.4,.4,1.2)
    l=[{'at':[0,0,0],'rot':[0,0,0],'boxes':[(-4,-8,-4,8,1,8,.3,0),(-4,-9,-3,8,1,6,.1,0),(-4,-7,-1,8,4,5,.35,.1),(-4,-7,-2,8,2,1,.3,.1),(-3,-3,3,6,1,1,.35,0)],'kids':[]}]
    l+=[leaf((x,-7.9,-3.2),.2,z,3,h,(-.1,b)) for x,z,h,b in((-3.1,-.2,3.4,.15),(-1.1,-.06,4.4,.05),(1,.08,4,-.05),(3.1,.22,3.2,-.15))]
    l+=[leaf((x,-8,-.4),0,z,4,h,(-.05,b)) for x,z,h,b in((-2.6,-.16,4.4,.1),(0,.02,5.4,0),(2.6,.18,4.2,-.1))]+[leaf((x,-7.8,2.4),-.25,z,4,h,(-.05,b)) for x,z,h,b in((-2.5,-.18,4,.1),(.1,0,4.8,0),(2.5,.2,3.8,-.1))]
    l+=[leaf((x,-8,-1.9),.1,z,3,h,(-.05,b)) for x,z,h,b in((-2.2,-.12,4.2,.05),(.6,.04,4.8,0),(2.2,.14,3.8,-.05))]+[leaf((x,-8,1.1),-.12,z,3,h,(-.05,b)) for x,z,h,b in((-1.5,-.08,4.8,.05),(1.4,.1,4.6,-.05))]
    for k in(-1,1): l+=[leaf((k*3.8,-6.6,-.6),.05,k*.22,2,2.6),leaf((k*3.8,-6,1.2),-.1,k*.24,3,2.8),leaf((k*3.6,-5.4,2.9),-.3,k*.2,3,2.8),leaf((k*1.4,-5.6,3.8),-.4,k*.08,3,3)]
    return l+[bow((.4,-7.7,-4.2),-1.15,2,5,-1.7),bow((.3,-7.6,-4.5),-1.5,2,4.4,-2.0),bow((.2,-7.7,-4.3),1.15,2,4.4,1.8)]
def one_arm(knot):
    """his left arm is gone: the part stays, so every movement still works, but it ends as a short sleeve with a knot"""
    def go(f,p): q=f.parts[p[3]]['b']; q[0][6]=5; q.append(f.box(0,3,-1,2,1,2,knot,grow=.35)); q.append(f.box(0,4,-1,1,2,1,knot)); q.append(f.box(1,4,0,1,1,1,knot))
    return go
def gohan_beast():
    """after the film's model sheet: a very high flame of long points swept back, and one thick lock that arches over the brow"""
    big=lambda at,rx,rz,w,l,b=(0,0):sweep(at,rx,rz,w,l,b,7,.8,.6,1.05)
    l=[big((x,-7,-2.8),-.05,x*.1,4,15-abs(x)*.8,(-.5,-x*.05)) for x in(-2.6,-.9,.9,2.6)]+[big((x,-6.8,-.8),-.3,x*.1,5,20-abs(x),(-.45,-x*.04)) for x in(-2.7,0,2.7)]+[big((x,-6.2,1.2),-.6,x*.1,5,20-abs(x),(-.35,-x*.03)) for x in(-1.7,1.7)]
    for s,a in((-1,1.0),(1,.95)): l+=[big((s*2.6,-5.4,1),-.75,s*.32,5,17*a,(-.3,0)),big((s*3.2,-6,-2),-.15,s*.6,4,13.5*a,(-.35,-s*.1)),big((s*3.4,-4.8,-.6),-.4,s*.85,4,12*a,(-.3,-s*.1)),big((s*3.2,-3.4,.8),-.7,s*.95,4,10*a,(-.25,-s*.1)),big((s*2.6,-4.4,2.2),-.95,s*.4,5,15*a,(-.2,-s*.1)),big((s*2.2,-2.2,2.8),-1.3,s*.4,4,9.5*a,(-.1,0))]
    return l+[big((0,-4.4,2.8),-1.05,0,5,17,(-.2,0)),big((0,-2.2,3),-1.45,0,5,10,(-.1,0)),small((0,-.8,3),-2.1,0,4,4),sweep((-1.8,-7.2,-3.2),1.05,.12,3,13,(2.0,-.25),9,.9,.8,1.5)]
def flame():
    """hair that stands straight up"""
    return [spike(rx,rz,at,S5) for rx,rz,at in((.12,.05,(.6,-6.4,-2.4)),(.1,-.22,(-1.6,-6.2,-2.2)),(.1,.3,(2.4,-6,-2)),(-.1,.1,(1,-6.4,0)),(-.1,-.15,(-1,-6.4,0)),(-.1,.45,(2.8,-5.8,0)),(-.1,-.45,(-2.8,-5.8,0)),(-.4,0,(0,-6,1.8)),(-.4,.4,(2,-5.6,1.8)),(-.4,-.4,(-2,-5.6,1.8)),(-.9,.2,(1.4,-4,2)),(-.9,-.2,(-1.4,-4,2)))]
def boyish(): return [lock((x,-7.2,-3.4),x*.08,[(1.3,2,2),(.8,2,2),(.3,1,1)]) for x in(-2.4,-.4,1.8)]+M.short_hair(lock=False)
def straight(f,h,col,length=6,fringe=True):
    f.part(h,(0,0,0),(0,0,0),[f.box(-4,-8,-4,8,2,8,col,grow=.35),f.box(-4,-6,0,8,length,4,col,grow=.35)]+([f.box(-4,-7,-4,8,2,1,col,grow=.38)] if fringe else []))

# ---- outfits: each gives the paint for body, arms and legs, the ground colours and the parts to add ----
def neck(q,s,w=3,d=2.5): c=q.w/2; q.put(c-w/2,0,w,d,s,False); q.put(c-w/2+.5,d,w-1,1,s,False)
def gi(c,sash,boots,under=None,wrist=None,sleeve=True,mark=None,pants=None):
    def make(s):
        def bf(q):
            if under: q.put(q.w/2-2,0,4,3.5,under,False)
            neck(q,s,2.5,1.5 if under else 2.5); q.put(0,9.5,q.w,1.5,sash)
            if mark: q.put(q.w/2+1,2.5,2,2,0xF4F4F0); q.put(q.w/2+1.5,3,1,1,mark)
        belt=lambda q:q.put(0,9.5,q.w,1.5,sash)
        def arm(q):
            q.put(0,0,q.w,4 if sleeve else 1.5,c,False)
            if under and sleeve: q.put(0,4,q.w,1,under,False)
            if wrist: q.put(0,7.5,q.w,2.5,wrist,False)
        leg=rows((8.5,3.5,boots),(8.5,.5,dk(boots)))
        return {'f':bf,'l':belt,'r':belt,'b':belt},{'*':arm,'u':lambda q:q.put(0,0,q.w,q.h,c,False)},{'*':leg},{'body':c,'leg':pants or c},[lambda f,p:f.part(p[1],(2.4,10.5,-3),(0,0,-.12),[f.box(-1,0,0,2,4,1,sash)])]+[lambda f,p:[f.part(g,(0,0,0),(0,0,0),[f.box(-2,0,-2,4,8,4,pants or c,grow=.3)]) for g in p[4:]]]
    return make
def plate(suit,arm_,trim,boots=0xF2F2EE,gloves=None,pads=True,flaps=True,bare=False,legs=None):
    def make(s):
        T=s if bare else suit
        def bf(q):
            q.put(0,0,q.w,9.5,arm_,False); q.put(1,5,q.w-2,.5,dk(arm_)); q.put(1,6.5,q.w-2,2.5,trim); q.put(1,7.5,q.w-2,.5,dk(trim)); q.put(q.w/2-1.5,0,3,1,T,False); q.put(0,0,1,3,trim); q.put(q.w-1,0,1,3,trim)
        sd=lambda q:(q.put(0,0,q.w,9.5,arm_,False),q.put(0,6.5,q.w,2.5,trim))
        def ar(q):
            if gloves is not None: q.put(0,7.5,q.w,4.5,gloves,False)
        ex=[]
        if pads: ex.append(lambda f,p:[f.part(p[1],(x*4,0,0),(0,0,x*.2),[f.box(-1 if x>0 else -5,-1,-3,6,2,6,trim),f.box(-1 if x>0 else -5,1,-3,6,1,6,arm_)]) for x in(-1,1)])
        if flaps: ex.append(lambda f,p:[f.part(p[1],(x*3.4,9.5,0),(0,0,-x*.18),[f.box(-1.5,0,-2.5,3,5,5,trim)]) for x in(-1,1)]+[f.part(p[1],(0,9.5,-2.2),(-.08,0,0),[f.box(-1.5,0,-.5,3,5,1,trim)])])
        return {'f':bf,'b':bf,'l':sd,'r':sd},{'*':ar},{'*':rows((8,4,boots),(10.5,.5,trim))},{'body':T,'arm':T,'leg':T if legs is None else legs},ex
    return make
def muscle(s):
    d=dk(s,.8)
    def go(q): q.put(1,3.5,q.w/2-1.5,.5,d); q.put(q.w/2+.5,3.5,q.w/2-1.5,.5,d); q.put(q.w/2-.25,1,.5,8,d); [q.put(q.w/2-1.5,y,3,.25,d) for y in(5.5,7,8.5)]
    return go
def bare(pants,boots,wrist=None,sash=None,fur=None,vest=None,band=None):
    def make(s):
        def bf(q):
            muscle(s)(q)
            if fur: q.put(0,0,1.5,12,fur,False); q.put(q.w-1.5,0,1.5,12,fur,False); q.put(0,8.5,q.w,3.5,fur,False)
            if vest: q.put(0,0,2.5,9.5,vest,False); q.put(q.w-2.5,0,2.5,9.5,vest,False)
            low(q)
        def low(q):
            if sash: q.put(0,9,q.w,2.5,sash,False)
            q.put(0,10.5,q.w,1.5,pants,False)
        ba=lambda q:(q.put(0,0,q.w,10.5,fur or vest or s,False),low(q))
        def ar(q):
            if fur: q.put(0,0,q.w,9,fur,False)
            if band: q.put(0,3,q.w,1,band)
            if wrist: q.put(0,7.5,q.w,2.5,wrist,False)
        return {'f':bf,'b':ba,'l':ba,'r':ba},{'*':ar},{'*':rows((8.5,3.5,boots),(8.5,.5,dk(boots)))},{'leg':pants},[lambda f,p:[f.part(g,(0,0,0),(0,0,0),[f.box(-2,0,-2,4,8,4,pants,grow=.35)]) for g in p[4:]]]
    return make
def coat(c,shirt,pants,boots,belt=0x3A2A20,sleeve=12,hands=None):
    def make(s):
        def bf(q): q.put(q.w/2-1.5,0,3,9.5,shirt,False); neck(q,s,2,1); q.put(0,9.5,q.w,1,belt); q.put(q.w/2-.5,9.5,1,1,0xE8C040); q.put(0,10.5,q.w,1.5,pants,False)
        o=lambda q:(q.put(0,9.5,q.w,1,belt),q.put(0,10.5,q.w,1.5,pants,False))
        ar=lambda q:(q.put(0,0,q.w,min(sleeve,9.5),c,False),q.put(0,9.5,q.w,2.5,hands or s,False))
        return {'f':bf,'b':o,'l':o,'r':o},{'*':ar},{'*':rows((8.5,3.5,boots),(8.5,.5,dk(boots)))},{'body':c,'leg':pants},[]
    return make
def robe(c,trim,boots,skirt=True,chest=None):
    def make(s):
        def bf(q): neck(q,s,2,1); q.put(q.w/2-.5,1.5,1,8,trim); q.put(0,9.5,q.w,1.5,trim); chest and q.put(1,2,q.w-2,4,chest)
        ar=lambda q:(q.put(0,0,q.w,8.5,c,False),q.put(0,8,q.w,1,trim))
        ex=[lambda f,p:f.part(p[1],(0,11,0),(0,0,0),[f.box(-4,0,-2,8,6,4,c,{'f':lambda q:q.put(3.5,0,1,6,trim)},grow=.6)])] if skirt else []
        return {'f':bf},{'*':ar},{'*':rows((9,3,boots))},{'body':c,'leg':dk(c,.8)},ex
    return make
def suit(c,chest,trim,s2=None):
    """smooth body: aliens, androids"""
    def make(s):
        def bf(q): q.put(1.5,1,q.w-3,5,chest); q.put(q.w/2-.25,1,.5,5,dk(chest)); q.put(2,7,q.w-4,4,trim)
        return {'f':bf},{'*':lambda q:(q.put(0,0,q.w,2,trim,False),q.put(0,7.5,q.w,2,trim,False))},{'*':rows((7,2,trim))},{'body':c,'arm':c,'leg':c},[]
    return make

# ---- things to add: f the figure, p head body right arm left arm right leg left leg ----
cape=lambda c,l=18:lambda f,p:[f.part(p[1],(0,0,0),(0,0,0),[f.box(-5,-1,-3,10,2,6,c)]),f.part(p[1],(0,.5,2.6),(.14,0,0),[f.box(-5,0,0,10,l,1,c,{'b':lambda q:[q.put(x,2,.5,l-2,dk(c)) for x in(2,5,8)]})])]
band=lambda c,tail=False:lambda f,p:[f.part(p[0],(0,0,0),(0,0,0),[f.box(-4,-6,-4,8,1,8,c,grow=.3)])]+([f.part(p[0],(1,-5.5,4.2),(.35,0,-.15),[f.box(-.5,0,0,1,6,1,c)])] if tail else [])
def horns(c,x=3,h=5,rz=.35,w=2):
    return lambda f,p:[f.part(p[0],(s*x,-7,-.5),(-.1,0,s*rz),[f.box(-w/2,-h,-w/2,w,h,w,c),f.box(-.5,-h-2,-.5,1,2,1,c)]) for s in(-1,1)]
def ears(c,l=3): return lambda f,p:[f.part(p[0],(s*4,-4,0),(0,-s*.35,s*.2),[f.box(-.5,-2,-1,1,3,2,c),f.box(-.5,-2-l+1,0,1,l,1,c)]) for s in(-1,1)]
feelers=lambda c:lambda f,p:[f.part(p[0],(s*1.4,-7,-4),(.3,-s*.4,0),[f.box(-.5,-2,-2,1,1,3,c),f.box(-.5,-4,-2,1,2,1,c)]) for s in(-1,1)]
def tail(c,n=4,w=2):
    def go(f,p):
        t=p[1]; at=(0,10.5,2)
        for i in range(n): t=f.part(t,at,(-.5 if i==0 else .28,.1,0),[f.box(-w/2,-w/2,0,w,w,5,c)]); at=(0,0,4.5)
    return go
puffs=lambda c:lambda f,p:[f.part(a,(0,0,0),(0,0,0),[f.box(-3 if a==p[2] else -1,-2,-2,4,3,4,c,grow=.5)]) for a in p[2:4]]
gloves=lambda c:lambda f,p:[f.part(a,(0,0,0),(0,0,0),[f.box(-3 if a==p[2] else -1,7,-2,4,2,4,c,grow=.4)]) for a in p[2:4]]
collar=lambda c,g=0xE8C040:lambda f,p:f.part(p[1],(0,0,0),(0,0,0),[f.box(-6,-1,-3,12,2,6,c,{'*':lambda q:q.put(0,1.5,q.w,.5,g)})])
def sword(blade=0xC8CCD6,hilt=0x8A5A2C,back=True): return lambda f,p:f.part(p[1],(3,-1,3),(0,0,.6),[f.box(-1,0,-.5,2,15,1,hilt),f.box(-1.5,-1,-1,3,1,2,0xE8B936),f.box(-.5,-5,-.5,1,4,1,0x3A3A44)])
hat=lambda c,h=3,brim=0:lambda f,p:f.part(p[0],(0,0,0),(0,0,0),[f.box(-4,-8-h+2,-4,8,h,8,c,grow=.5)]+([f.box(-6,-7,-6,12,1,12,c)] if brim else []))
def hairdo(kind,c,tip=None,capped=True):
    def go(f,p):
        if capped: cap(f,p[0],c)
        if isinstance(kind,str): borrow(f,p[0],kind,c)
        else: wear(f,p[0],kind,c,tip)
    return go
bob=lambda c,l=6,fr=True:lambda f,p:straight(f,p[0],c,l,fr)
def buns(c,x=3.6,y=-3,s=3): return lambda f,p:[f.part(p[0],(k*x,y,1),(0,0,-k*.3),[f.box(-1 if k>0 else -s+1,-1,-1,s,s+1,3,c)]) for k in(-1,1)]
LIST=[]
def who(name,title,fit,adds=(),skin=SKIN,eye=0x141414,brow=None,scale=1.0,size=None,calm=False,mark=None,aw=4,torso=(8,12,4),glow=False,head=None,mouth=None,seed=None):
    LIST.append((name,title,lambda mv:make(name,fit,adds,skin,eye,brow,scale,size,calm,mark,aw,torso,glow,head,mouth,seed or len(name)*7+3,mv)))
def make(name,fit,adds,skin,eye,brow,scale,size,calm,mark,aw,torso,glow,head,mouth,seed,mv):
    f=Fig(name,'sz_'+name.lower(),D=2,W=128,H=512,scale=scale,size=size or (round(max(.45,.6*min(scale,1.5)),2),round(1.85*scale,2)),seed=seed); b,a,l,base,ex=fit(skin)
    def fr(q): face(q,skin,eye,brow=0x1A1A1E if brow is None else brow,angry=not calm,mouth=mouth,glow=glow); mark and mark(q)
    p=human(f,mv,skin,{**(head or {}),'f':fr},b,a,l,torso=torso,aw=aw,base={'arm':skin,**base})
    for g in list(ex)+list(adds): g(f,p)
    return trim_(f)
def trim_(f):
    """cut the empty lower part of the picture off"""
    used=f.y+f.row; H=max(32,-(-used//32)*32)
    for p in f.parts:
        for b in p['b']: b[11]=H
    f.img=f.img[:H*f.D]; f.H=H; return f
SA=0xF2F2EE
G=lambda c=GOLD:hairdo('Goku_enemy',c); V=lambda c=BLACK:hairdo('Vegeta_enemy',c); GH=lambda c=BLACK:hairdo('Gohan_enemy',c); TR=lambda c:hairdo('Trunks_enemy',c,capped=False); BR=lambda c:hairdo('DBSBroly4',c,capped=False)
SSJ=dict(eye=0x2FA8A0,brow=0xE8C22E)
GOKU=gi(0xE8782A,0x2A54A8,0x2A54A8,0x2A54A8,0x2A54A8,mark=0x1A1A1E); PUR=gi(0x5A3C96,0xB0343C,0x8A5A2C,None,0xB0343C,sleeve=False); FUS=bare(0xF4F4F0,0x24242C,0x2A54A8,0x3FA8D8,vest=0x2C3E78)
eyeline=lambda c:lambda q:(q.text(1,4.5,['r.......','r.......','.rrrr...'],c),q.text(3,4.5,['.......r','.......r','...rrrr.'],c))   # the red rim round the eyes, below and outside
# ---- Dragon Ball ----
who('GokuKid','Goku (boy)',gi(0x2E5EB0,0xF0F0EA,0x2A3A80,None,0xB0343C,sleeve=False),[G(BLACK),tail(0x6A4424,3,1)],scale=.68,calm=True)
who('ChiChi','Chi-Chi',robe(0x7A3C9C,0xE8A030,0x2A3A80),[bob(BLACK,5),lambda f,p:f.part(p[0],(0,-8,2),(0,0,0),[f.box(-2,-2,-1,4,3,4,BLACK)])],calm=True,scale=.92)
# ---- Dragon Ball Z ----
who('GohanKid','Gohan (child)',PUR,[hairdo(gohan_cut(),BLACK,capped=False)],scale=.66,calm=True)
who('GohanBoy','Gohan (Super Saiyan)',PUR,[hairdo(gohan_cut(True),0xF0CE58,GOLD_TIP,capped=False),cape(SA,14)],scale=.8,**SSJ)
who('GohanSSJ2','Gohan (Super Saiyan 2)',PUR,[hairdo(gohan_flame(),GOLD,GOLD_TIP)],scale=.8,**SSJ)
who('GohanFuture','Gohan (Future)',GOKU,[hairdo(gohan_future(),BLACK,capped=False),one_arm(0x2A54A8)],mark=lambda q:(q.put(5,2,.5,4,0xB06A50),))
who('GohanFutureSSJ','Gohan (Future, Super Saiyan)',GOKU,[hairdo(gohan_future_gold(),0xEDC54E,GOLD_TIP,capped=False),one_arm(0x2A54A8)],mark=lambda q:(q.put(5,2,.5,4,0xB06A50),),**SSJ)
who('GreatSaiyaman','Great Saiyaman',gi(0x2FA05A,0xE8B936,0xF2F2EE,0x24242C,0xF2F2EE),[cape(0xC8322A),hat(0xE87A2A,4),lambda f,p:f.part(p[0],(0,0,0),(0,0,0),[f.box(-4,-5,-4,8,2,3,0x22303A,grow=.4)]),lambda f,p:[f.part(p[0],(s*3,-9.5,-2),(0,0,s*.3),[f.box(-.5,-4,-.5,1,4,1,0xE8B936)]) for s in(-1,1)]],calm=True)
who('GokuSSJ3','Goku (Super Saiyan 3)',GOKU,[hairdo(third(),GOLD,GOLD_TIP)],eye=0x2FA8A0,brow=0xE8B884)
who('VegetaMajin','Majin Vegeta',plate(0x243A7A,0x243A7A,0x243A7A,0xF2F2EE,0xF2F2EE,pads=False,flaps=False),[V(GOLD)],mark=lambda q:(q.text(3.25,.75,['M.M','MMM','M.M'],0x2A1A4A),),**SSJ)
who('VegetaApe','Great Ape Vegeta',plate(0x6A4424,0xE4DCC0,0xA8702C,0x6A4424),[lambda f,p:f.part(p[0],(0,0,0),(0,0,0),[f.box(-2.5,-4,-7,5,4,4,0xC89868,{'f':lambda q:(q.put(.5,2,4,1.5,0x5A1A18),q.put(.5,2,.75,.75,0xFFFFFF),q.put(3.75,2,.75,.75,0xFFFFFF),q.put(1,.5,1,.75,0x3A2214),q.put(3,.5,1,.75,0x3A2214))}),f.box(-4,-8,-4,8,8,8,0x5A3A1E,{'f':lambda q:q.put(1,3,6,5,0xC89868)},grow=.3)]),ears(0x5A3A1E,1),lambda f,p:tail(0x5A3A1E,5,2)(f,p),lambda f,p:f.part(p[0],(0,0,0),(0,0,0),[f.box(-3,-5,-4.6,6,1,1,0xE8201C,{'f':lambda q:(q.put(2.5,0,1,1,0x3A2214),)})])],skin=0x6A4424,eye=0xE8201C,scale=4,size=(2.8,7.4),aw=5,torso=(10,12,6),glow=True)
who('Goten','Goten',gi(0xE8782A,0x2A54A8,0x2A54A8,0x2A54A8,0x2A54A8),[G(BLACK)],scale=.62,calm=True)
who('GotenSSJ','Goten (Super Saiyan)',gi(0xE8782A,0x2A54A8,0x2A54A8,0x2A54A8,0x2A54A8),[hairdo('Goku_enemy2',GOLD)],scale=.62,**SSJ)
who('TrunksKid','Trunks (boy)',gi(0x3A7A4A,0xE8A030,0xB8842C,0xE8A030,0xE8A030),[TR(0xB9A2D8)],scale=.66,eye=0x3A78C8,brow=0x8A74A8)
who('TrunksKidSSJ','Trunks (boy, Super Saiyan)',gi(0x3A7A4A,0xE8A030,0xB8842C,0xE8A030,0xE8A030),[hairdo('Trunks_enemy2',GOLD,capped=False)],scale=.66,**SSJ)
who('Gotenks','Gotenks (Super Saiyan)',FUS,[hairdo(flame(),GOLD,0xD8C8F0),puffs(0xE8A030)],scale=.78,**SSJ)
who('GotenksSSJ3','Gotenks (Super Saiyan 3)',FUS,[hairdo(third(),GOLD,GOLD_TIP),puffs(0xE8A030)],scale=.78,eye=0x2FA8A0,brow=0xE8B884)
VT=gi(0x2A54A8,0x3FA8D8,0xF2F2EE,0xE8782A,0xF2F2EE); PO=lambda f,p:[f.part(p[0],(s*4.4,-2,0),(0,0,0),[f.box(-.5,0,-.5,1,2,1,0xE8B936)]) for s in(-1,1)]
who('Vegito','Vegito',VT,[V(0x2A2420),PO])
who('VegitoSSJ','Super Vegito',VT,[hairdo('Vegeta_enemy2',GOLD),PO],**SSJ)
who('VegitoBlue','Vegito (Super Saiyan Blue)',VT,[hairdo('Vegeta_enemy4',BLUE_H),PO],eye=0x2FA8E0,brow=0x2A9CC8)
who('GogetaSSJ','Super Gogeta',FUS,[hairdo('Vegeta_enemy2',GOLD),puffs(0xE8A030)],**SSJ)
who('GogetaBlue','Gogeta (Super Saiyan Blue)',FUS,[hairdo('Vegeta_enemy4',BLUE_H),puffs(0xE8A030)],eye=0x2FA8E0,brow=0x2A9CC8)
who('Nail','Nail',bare(0x3A4C9A,0x8A5A2C,0xE9B7A4,0x3FA8D8,vest=0x2C3A78),[ears(0x4DBF5F),feelers(0x4DBF5F)],skin=0x4DBF5F,brow=0x2A6E38)
who('PiccoloJr','Piccolo Jr.',gi(0x6A3C9C,0x3FA8D8,0x8A5A2C,None,0xC23028,sleeve=False),[ears(0x4DBF5F),hat(SA,4),cape(SA)],skin=0x4DBF5F,brow=0x2A6E38)
who('PiccoloJrGiant','Piccolo Jr. (giant)',gi(0x6A3C9C,0x3FA8D8,0x8A5A2C,None,0xC23028,sleeve=False),[ears(0x4DBF5F),feelers(0x4DBF5F)],skin=0x4DBF5F,brow=0x2A6E38,scale=4,size=(2.4,7.4))
who('Videl','Videl',coat(0xF2F2EE,0xE070A0,0x2A2A34,0xE8B936,sleeve=4,hands=0x2A8A5A),[bob(BLACK,5),buns(BLACK,3.6,-2,2)],eye=0x3A78C8,scale=.88)
who('MrSatan','Mr. Satan',gi(0x8A4A20,0xF2F2EE,0x2A2A34,None,0xF2F2EE),[cape(0xF2F2EE,14),lambda f,p:straight(f,p[0],0x2A2420,6,False),lambda f,p:[f.part(p[0],(0,0,0),(0,0,0),[f.box(x,-6+i*2,1,2,2,2,0x2A2420) for x in(-6,4) for i in(0,1,2)])]],mark=lambda q:(q.put(2,5.5,4,1,0x2A2420),q.put(2.5,7.25,3,.75,0x2A2420)))
who('MightyMask','Mighty Mask',gi(0x3A5AA8,0xE8B936,0xE8B936,0x2A2A34,0xE8B936),[hat(0x3A5AA8,4),lambda f,p:f.part(p[0],(0,0,0),(0,0,0),[f.box(-4,-3,-4,8,3,8,0x3A5AA8,grow=.35)]),cape(0xE8B936)],aw=4)
who('SupremeKai','Supreme Kai',robe(0x3A5AA8,0xE8B936,0xE8EAF0,chest=0xE05048),[hairdo(boyish(),0xF0F0F4),ears(0xC79AD8,2)],skin=0xC79AD8,scale=.85,calm=True,brow=0xF0F0F4)
who('Spopovich','Spopovich',bare(0x2A2A34,0xE8B936,0xE8B936,0xC23028,band=0xE8B936),[],skin=0xE8C8A8,scale=1.15,aw=5,torso=(10,12,5),mark=lambda q:(q.text(3.25,.75,['M.M','MMM','M.M'],0x2A1A4A),q.put(1,1.5,1,.25,0x8A4A50),q.put(6,5,1,.25,0x8A4A50)),eye=0xE0E0E0)
who('Bardock','Bardock',plate(0x24306A,0x2F5A48,0x4A8A3C,0x24306A,None,bare=True,legs=0x24306A),[G(BLACK),band(0xC23028,True),gloves(0xC23028)],mark=lambda q:(q.text(1,5,['r..r','.rr.'],0xB04A40),))
who('BardockSSJ','Bardock (Super Saiyan)',plate(0x24306A,0x2F5A48,0x4A8A3C,0x24306A,None,bare=True,legs=0x24306A),[hairdo('Goku_enemy2',GOLD),band(0xC23028,True),gloves(0xC23028)],mark=lambda q:(q.text(1,5,['r..r','.rr.'],0xB04A40),),**SSJ)
who('KingVegeta','King Vegeta',plate(0x24306A,0xF0F0EA,0xE8B936,0xF2F2EE,0xF2F2EE),[V(0x4A2A18),cape(0xB4262C)],mark=lambda q:(q.put(2,5.75,4,.5,0x4A2A18),q.put(3,6.5,2,1.5,0x4A2A18)))
who('Fasha','Fasha',plate(0xE070A0,0xE070A0,0x5A2A5A,0xE070A0,0xE070A0,bare=True,pads=False),[bob(BLACK,4)],scale=.92)
who('Tora','Tora',plate(0x24306A,0xE8E0C8,0x4A5A8A,0xE8E0C8,None,bare=True,legs=0x24306A),[hairdo(M.short_hair(),BLACK),gloves(0x4A5A8A)],scale=1.05)
# ---- the films ----
who('GarlicJr','Super Garlic Jr.',bare(0x6A3C9C,0xE8B936,0x3A2A5A,0x3A2A5A),[ears(0x8FBF6A,3),horns(0x6A9A4A,2,2,.2,1)],skin=0x8FBF6A,brow=0x4A7A30,scale=1.7,size=(1.3,3.2),aw=5,torso=(12,12,6),eye=0xE8D020)
def wheelo(mv):
    f=Fig('Wheelo','sz_wheelo',W=128,H=512,scale=2.4,size=(1.9,4.6),seed=31); C,Dk=0x7C8CA8,0x3A4258; r=f.rnd; j=lambda q:q.put(0,q.h/2-.5,q.w,1,Dk)
    bd=f.part(-1,(0,-2,0),(0,0,0),[f.box(-7,0,-4,14,11,8,C,{'*':j,'f':lambda q:(j(q),q.put(4,2,6,6,Dk),q.put(5,3,4,4,0xE84030))}),f.box(-4,11,-3,8,3,6,Dk)],walk=[0,0,0])
    hd=f.part(-1,(0,-2,0),(0,0,0),[f.box(-4,-2,-4,8,2,8,Dk),f.box(-4,-8,-4,8,6,8,0xA8E0D0,{'*':lambda q:(q.put(1,2,6,3.5,0xE8909A),q.put(1.5,1.25,5,1,0xF0A8B0),[q.put(x,1.5,.5,4,0xC06070) for x in(2.5,4,5.5)])}),f.box(-1,-1.8,-4.6,2,1,1,0xE84030)],**HEAD)
    for k,s in(('ra',-1),('la',1)): f.part(-1,(s*8.5,1,0),(0,0,-s*.1),[f.box(-2.5,-3,-3,5,5,6,C,{'*':j}),f.box(-1.5,2,-1.5,3,6,3,Dk),f.box(-2.5,8,-2.5,5,5,5,C)]+[f.box(x,13,-1,1,3,2,Dk) for x in(-2.5,-.5,1.5)],**mv[k])
    for k,s in(('rl',-1),('ll',1)): f.part(-1,(s*3,12,0),(0,0,0),[f.box(-1.5,0,-1.5,3,6,3,Dk),f.box(-2.5,5,-3,5,5,6,C,{'*':j}),f.box(-3,10,-4,6,2,8,Dk)],**mv[k])
    return trim_(f)
LIST.append(('Wheelo','Dr. Wheelo',wheelo))
who('Turles','Turles',plate(0x3A3A46,0x4A5648,0xC8A850,0x3A3A46,None,bare=True,legs=0x3A3A46),[G(BLACK),cape(SA,16),gloves(0xC8A850)],skin=0xC89468)
who('Slug','Lord Slug',plate(0x4A3A8A,0x5A4A9A,0xE8B936,0xE8B936,None),[hat(SA,3),lambda f,p:[f.part(p[0],(s*4.6,-6,0),(0,0,s*.3),[f.box(-1,-3,-1,2,4,2,0xE8E0C8)]) for s in(-1,1)],cape(0x3A2A6A)],skin=0x6AAE5A,brow=0x3A6E30,scale=1.12)
who('SlugGiant','Lord Slug (giant)',plate(0x4A3A8A,0x5A4A9A,0xE8B936,0xE8B936,None),[ears(0x6AAE5A),feelers(0x6AAE5A)],skin=0x6AAE5A,brow=0x3A6E30,scale=4.2,size=(2.6,7.8),eye=0xE8201C)
CO=dict(skin=0xE8E4F0,eye=0xE02838,brow=0x5A3A8A); dome=lambda c:lambda f,p:f.part(p[0],(0,0,0),(0,0,0),[f.box(-3,-9,-3,6,2,6,c),f.box(-4,-8,-4,8,3,8,c,{'f':lambda q:q.put(2,2,4,1,0xE8E4F0,False)},grow=.15)])
who('Cooler','Cooler',suit(0xE8E4F0,0x7A5AB8,0x7A5AB8),[dome(0x7A5AB8),tail(0xE8E4F0,4,2)],**CO)
who('CoolerFinal','Cooler (final form)',suit(0x7A6AB8,0xD8D4E8,0xD8D4E8),[dome(0xD8D4E8),lambda f,p:[f.part(p[0],(s*3,-7,-1),(-.3,0,s*.7),[f.box(-1,-6,-1,2,6,2,0xD8D4E8),f.box(-.5,-9,-.5,1,3,1,0xD8D4E8)]) for s in(-1,1)]+[f.part(p[0],(0,0,0),(0,0,0),[f.box(-4,-3,-4,8,3,2,0xD8D4E8,grow=.3)])],tail(0x7A6AB8,4,3),lambda f,p:[f.part(a,(0,6,0),(-.4,0,0),[f.box(-1,-2,1,2,3,4,0xD8D4E8)]) for a in p[2:4]]],skin=0x7A6AB8,eye=0xE02838,brow=0x3A2A6A,glow=True,scale=1.25,aw=5,torso=(10,12,5))
who('MetalCooler','Metal Cooler',suit(0xAEB8C8,0x6A7890,0x6A7890),[dome(0x6A7890),tail(0xAEB8C8,4,2)],skin=0xAEB8C8,eye=0xE02838,brow=0x4A5468,glow=True)
who('Salza','Salza',plate(0x3A3A7A,0xE8E0C8,0x6A4A9A,0xE8E0C8,0xE8E0C8),[hairdo(boyish(),0xE8D070)],skin=0x9AB8E8)
who('Android13','Android 13',coat(0xE8A030,0xF2F2EE,0x3A5A9A,0x8A5A2C,sleeve=2),[bob(0xE8E8F0,5,False),hat(0xC23028,2),lambda f,p:f.part(p[0],(0,-6,-4),(.1,0,0),[f.box(-3,-.5,-3,6,1,3,0xF2F2EE)])],eye=0x3A78C8,scale=1.05)
who('Android13F','Fused Android 13',bare(0xE8B936,0x3A5A9A,0xE8B936,0x2A2A34),[hairdo(flame(),0xE87A2A,0xF8B050)],skin=0x5A78C8,eye=0xF0E060,brow=0xB04A18,scale=1.3,aw=5,torso=(11,12,6),glow=True)
who('BrolyZ','Broly (Z)',bare(0xF2F2EE,0xE8B936,0xE8B936,0xC23028),[BR(0x1C1C22),lambda f,p:f.part(p[0],(0,0,0),(0,0,0),[f.box(-4,-6,-4,8,1,8,0xE8B936,{'f':lambda q:q.put(3.5,0,1,1,0x3A78C8)},grow=.3)]),collar(0xE8B936)],scale=1.12)
who('BrolyLSSJ','Legendary Super Saiyan Broly',bare(0xF2F2EE,0xE8B936,0xE8B936,0xC23028),[hairdo(flame(),0xE8F07A,0xF8FFC0),lambda f,p:f.part(p[0],(0,0,0),(0,0,0),[f.box(-4,-6,-4,8,1,8,0xE8B936,{'f':lambda q:q.put(3.5,0,1,1,0x3A78C8)},grow=.3)]),collar(0xE8B936)],eye=0xFFFFFF,brow=0xB8C040,glow=True,scale=1.5,size=(1.1,2.9),aw=6,torso=(13,12,7))
BO=coat(0x2A3A6A,0x5AB8A8,0xF2F2EE,0x6A4A2C,sleeve=12,hands=0x5AB8A8)
who('Bojack','Bojack',BO,[bob(0xE87A2A,8,False),lambda f,p:f.part(p[0],(0,0,0),(0,0,0),[f.box(-4,-8,-4,8,3,8,0x8A3A9A,grow=.45)])],skin=0x5AB8A8,brow=0xB04A18,scale=1.15)
who('BojackFull','Bojack (full power)',bare(0xF2F2EE,0x6A4A2C,None,0x8A3A9A),[bob(0xE0402A,8,False)],skin=0x9AC860,brow=0xA02A18,scale=1.35,aw=5,torso=(11,12,6))
who('Zangya','Zangya',coat(0x2A3A6A,0x8A3A9A,0xF2F2EE,0x6A4A2C,sleeve=3),[bob(0xE87A2A,10)],skin=0x7AC8D0,brow=0xB04A18,scale=.95)
def janemba(mv):
    f=Fig('Janemba','sz_janemba',W=256,H=512,scale=3,size=(3.4,5.6),seed=33); Y,PU,K=0xF2D23A,0x9A5AB8,0x3A2A4A
    hole=lambda n:lambda q:[(q.put(x,y,2,2,PU),q.put(x+.5,y+.5,1,1,K)) for x,y in [(f.rnd.randint(1,max(2,int(q.w)-2)),f.rnd.randint(1,max(2,int(q.h)-2))) for _ in range(n)]]
    f.part(-1,(0,1,0),(0,0,0),[f.box(-9,-5,-7,18,15,14,Y,{'*':hole(4)}),f.box(-7,-8,-5,14,3,10,Y)],walk=[0,0,0])
    hd=f.part(-1,(0,-6,-1),(0,0,0),[f.box(-4,-7,-4,8,8,8,Y,{'f':lambda q:(M.eyes(q,0x141414,angry=False),q.put(2,5.5,4,1.5,0x8A2030),q.put(2,5.5,4,.5,0xFFFFFF))})],**HEAD); horns(PU,3,3,.6)(f,[hd])
    for k,s in(('ra',-1),('la',1)): f.part(-1,(s*10,-3,0),(0,0,-s*.35),[f.box(-3,-2,-3,6,11,6,Y,{'*':hole(1)}),f.box(-3,9,-3,6,4,6,PU)],**mv[k])
    for k,s in(('rl',-1),('ll',1)): f.part(-1,(s*5,11,0),(0,0,0),[f.box(-3.5,0,-3.5,7,9,7,Y,{'*':hole(1)}),f.box(-3.5,9,-5,7,4,9,PU)],**mv[k])
    return trim_(f)
LIST.append(('Janemba','Janemba',janemba))
who('JanembaSuper','Super Janemba',suit(0xC8322A,0x7A4AA0,0x7A4AA0),[horns(0xE8D8B0,2.6,5,.4),tail(0xC8322A,5,2),collar(0x7A4AA0,0x5A2A7A),lambda f,p:f.part(p[0],(0,0,0),(0,0,0),[f.box(-4,-8,-4,8,3,8,0x7A4AA0,grow=.2)])],skin=0xE07048,eye=0xF0E060,brow=0x7A1A18,scale=1.12)
who('Tapion','Tapion',robe(0x2E6A6A,0xE8B936,0x8A5A2C),[hairdo(flame(),0xC8482A,0xE88050),ears(SKIN,3),cape(0x5A4A3A),sword(0xC8CCD6,0x3A6A8A)])
def hirudegarn(mv):
    f=Fig('Hirudegarn','sz_hirudegarn',W=256,H=512,scale=4,size=(3.2,8.2),seed=34); B,LT,K=0x6A5A48,0xA8987A,0x2A2420; g={'*':spots(f.rnd,dk(B,.7),2.4,2)}
    bd=f.part(-1,(0,-2,0),(.1,0,0),[f.box(-7,-6,-4,14,10,8,B,{**g,'f':lambda q:[q.put(3,y,8,.75,LT) for y in(2,4,6,8)]}),f.box(-5,4,-3,10,7,6,LT,{'f':lambda q:[q.put(1,y,8,.5,B) for y in(1,3,5)]})],walk=[0,0,0])
    hd=f.part(-1,(0,-8,-2),(0,0,0),[f.box(-4,-7,-4,8,7,8,B,{**g,'f':lambda q:(q.put(1,2,2,1.5,0xE8201C),q.put(5,2,2,1.5,0xE8201C),q.put(2,5,4,1.5,K),[q.put(x,5,.5,.75,0xF4F0E0) for x in(2,3,4,5)])}),f.box(-2,-4,-7,4,4,3,LT)],**HEAD); horns(0xE8D8B0,3,6,.55)(f,[hd]); f.part(hd,(0,-6,2),(-.7,0,0),[f.box(-1,-5,-1,2,6,2,0xE8D8B0)])
    for k,s in(('ra',-1),('la',1)): a=f.part(-1,(s*9,-6,0),(0,0,-s*.15),[f.box(-2.5,-3,-3,5,6,6,LT),f.box(-2,3,-2,4,10,4,B,g)],**mv[k]); f.part(a,(0,13,0),(0,0,0),[f.box(x,0,-1,1,4,2,0xE8D8B0) for x in(-2,-.5,1)])
    for k,s in(('rl',-1),('ll',1)): f.part(-1,(s*4,9,0),(0,0,0),[f.box(-2.5,0,-3,5,8,6,B,g),f.box(-2,8,-2,4,5,4,LT),f.box(-3,13,-5,6,2,8,K)],**mv[k])
    for s in(-1,1): f.part(bd,(s*3,-5,4),(.35,s*.6,-s*.25),[f.box(-6 if s<0 else -4,-3,0,10,20,1,0x8A9A5A,{'b':lambda q:[q.put(x,1,.5,18,0x5A6A3A) for x in(2,5,8)]})])
    tail(B,6,3)(f,[hd,bd]); return trim_(f)
LIST.append(('Hirudegarn','Hirudegarn',hirudegarn))
who('Pikkon','Pikkon',robe(0xF2F2EE,0x3A5AA8,0x6A4A2C),[hat(0xF2F2EE,3),cape(0xF2F2EE,14),ears(0x4AA060,1),lambda f,p:f.part(p[0],(0,-13.5,0),(0,0,0),[f.box(-3,0,-3,6,1,6,0xF8E060)])],skin=0x4AA060,brow=0x1E5A30,calm=True)
# ---- Dragon Ball GT ----
who('GokuGT','Goku (GT)',gi(0x3A78C8,0xF2F2EE,0x2A2A34,None,0xF2F2EE,pants=0xE8D8A0),[G(BLACK),tail(0x6A4424,3,1)],scale=.68,calm=True)
FURC=0xB4264C
who('GokuSS4','Goku (Super Saiyan 4)',bare(0xE8D070,0x2A54A8,0x2A54A8,0x2A54A8,fur=FURC),[original_fourth(0x2A2A34),tail(FURC,4,2)],eye=0xE8C030,mark=eyeline(FURC),scale=1.05)
who('VegetaSS4','Vegeta (Super Saiyan 4)',bare(0x2A2A34,0xF2F2EE,0x2A2A34,0xF2F2EE,fur=FURC),[original_fourth(0x4A2A20,bangs=False),V(0x4A2A20),tail(FURC,4,2)],eye=0xE8C030,mark=eyeline(FURC))
who('GogetaSS4','Gogeta (Super Saiyan 4)',bare(0xF2F2EE,0x24242C,0x2A54A8,0x3FA8D8,fur=FURC),[original_fourth(0xC4242C,0xE84A40),lambda f,p:f.part(p[1],(0,0,0),(0,0,0),[f.box(-5,-1,-3,3,8,6,0x8A6A2C),f.box(2,-1,-3,3,8,6,0x8A6A2C)]),tail(FURC,4,2)],eye=0xE8C030,mark=eyeline(FURC),scale=1.05)
who('PanGT','Pan (GT)',coat(0xC8322A,0xC8322A,0x8A98A8,0x6A7080,sleeve=2,hands=0x3A3A44),[bob(BLACK,5),lambda f,p:f.part(p[0],(0,0,0),(0,0,0),[f.box(-4,-8,-4,8,3,8,0xE87A2A,grow=.5)])],scale=.72)
who('TrunksGT','Trunks (GT)',coat(0x3A4A6A,0x2A2A34,0x8A8A92,0xE8B936,sleeve=2,hands=0x6A4A2C),[TR(0xB9A2D8)],eye=0x3A78C8,brow=0x8A74A8)
who('Uub','Uub',bare(0xF2F2EE,0x8A5A2C,0xE8B936,0xE8B936,vest=0xC87A3A),[hairdo('Vegeta_enemy',BLACK)],skin=0x9A6440)
who('UubMajin','Majuub',bare(0xF2F2EE,0xE8B936,0x2A2A34,0x2A2A34,vest=0xE8A0B8),[hairdo('Vegeta_enemy',BLACK),puffs(0xE8A0B8)],skin=0x9A6440)
who('BabyVegeta','Super Baby Vegeta',plate(0x3A4A8A,0xC23028,0xC8CCD6,0xC23028,0xF2F2EE,flaps=False),[hairdo('Vegeta_enemy',0xE8E8F0)],eye=0x3A78C8,brow=0xC8C8D0,mark=lambda q:(q.put(1,5,1,2,0xC23028),q.put(6,5,1,2,0xC23028)),scale=1.05)
who('BabyVegeta2','Super Baby Vegeta 2',plate(0x3A4A8A,0xE8B936,0xC23028,0xC23028,0xC23028,flaps=False),[hairdo(flame(),0xE8E8F0,0xFFFFFF)],eye=0x3A78C8,brow=0xC8C8D0,mark=lambda q:(q.put(1,5,1,2,0xC23028),q.put(6,5,1,2,0xC23028)),scale=1.18,aw=5,torso=(10,12,5))
who('BabyApe','Golden Great Ape Baby',plate(0xE8C850,0xE8E4F0,0xC23028,0xC23028),[lambda f,p:f.part(p[0],(0,0,0),(0,0,0),[f.box(-2.5,-4,-7,5,4,4,0xE8B890,{'f':lambda q:(q.put(.5,2,4,1.5,0x5A1A18),q.put(.5,2,.75,.75,0xFFFFFF),q.put(3.75,2,.75,.75,0xFFFFFF),q.put(1,.5,1,.75,0x3A2214),q.put(3,.5,1,.75,0x3A2214))}),f.box(-4,-8,-4,8,8,8,0xF0D050,{'f':lambda q:q.put(1,3,6,5,0xE8B890)},grow=.3),f.box(-3,-5,-4.6,6,1,1,0xE8201C)]),ears(0xF0D050,1),tail(0xF0D050,5,2)],skin=0xE8C850,eye=0xE8201C,scale=4.3,size=(3,8),aw=5,torso=(10,12,6),glow=True)
who('Hell17','Hell Fighter 17',coat(0x3A3A44,0x3A3A44,0x3A5A9A,0x6A7080,0x8A5A2C,sleeve=3),[bob(0x2A2A34,6,False),lambda f,p:wear(f,p[0],[lock((s*2.6,-7.4,-3.6),-s*.3,[(1.9,3,2),(.9,3,3),(.3,2,3)]) for s in(-1,1)],0x2A2A34),lambda f,p:f.part(p[1],(0,0,0),(0,0,0),[f.box(-2,-1,-3,4,3,6,0x3A8A5A)])],eye=0x7A3AB8)
who('Super17','Super Android 17',plate(0x3A3A44,0x4A4A56,0x8A8A96,0x2A2A34,0x2A2A34,flaps=False),[bob(0x2A2A34,7,False),lambda f,p:f.part(p[0],(0,0,0),(0,0,0),[f.box(-4,-8,-4,3,3,1,0x2A2A34,grow=.3),f.box(1,-8,-4,3,3,1,0x2A2A34,grow=.3)])],eye=0x2FA8A0,scale=1.2,aw=5,torso=(10,12,5))
def crest(c,n=5): return lambda f,p:[f.part(p[0],(0,-7+i*1.2,-1+i*1.4),(-.5-i*.25,0,0),[f.box(-.5,-4,-.5,1,4,2,c)]) for i in range(n)]
who('NuovaShenron','Nuova Shenron',suit(0xC8322A,0xE8A030,0xE8A030),[horns(0xE8A030,2.6,4,.5),tail(0xC8322A,5,2),crest(0xE8A030,3),collar(0xE8A030,0xB87A20)],skin=0xE07048,eye=0xF0E060,brow=0x7A1A18)
who('SynShenron','Syn Shenron',suit(0xE8E8EE,0x4A5A8A,0x4A5A8A),[horns(0x4A5A8A,2.8,5,.5),tail(0xE8E8EE,5,2),crest(0x4A5A8A)],skin=0xE8E8EE,eye=0xE8201C,brow=0x4A5A8A,scale=1.15,aw=5,torso=(10,12,5))
def balls(f,p): f.part(p[1],(0,0,0),(0,0,0),[f.box(x,y,-3.6,1,1,1,0xF0A020) for x,y in((-3,1),(2,1),(-1,2.5),(-3.5,4),(2.5,4),(0,5),(-1.5,6.5))])
who('OmegaShenron','Omega Shenron',suit(0x9AA8C8,0xE8E8EE,0x3A4668),[horns(0x3A4668,2.8,6,.6),tail(0x9AA8C8,5,3),crest(0x3A4668),collar(0x3A4668,0x20283C),balls,lambda f,p:[f.part(p[1],(s*4,0,3),(-.5,0,s*.6),[f.box(-1,-6,-1,2,7,2,0x3A4668)]) for s in(-1,1)]],skin=0x9AA8C8,eye=0xE8201C,brow=0x20283C,scale=1.3,aw=5,torso=(11,12,6),glow=True)
# ---- Daima and the rest ----
DM=gi(0xE8782A,0x2A54A8,0x2A2A34,0x2A54A8,0x2A54A8)
who('GokuMini','Goku (Mini)',DM,[G(BLACK)],scale=.66,calm=True)
who('GokuMiniSSJ','Goku (Mini, Super Saiyan)',DM,[hairdo('Goku_enemy2',GOLD)],scale=.66,**SSJ)
who('GokuSS4D','Goku (Super Saiyan 4, Daima)',bare(0xE8782A,0x2A2A34,0x2A54A8,0x2A54A8,fur=0xC03A5A),[original_fourth(0xA82C50,0xD04C70),tail(0xC03A5A,4,2)],eye=0xE8C030,mark=eyeline(0xC03A5A),scale=1.05)
who('VegetaMini','Vegeta (Mini)',plate(0x3A5A9A,0xF2F2EE,0xE8B936,0xF2F2EE,0xF2F2EE,pads=False,flaps=False),[V(BLACK)],scale=.64)
who('VegetaSSJ3','Vegeta (Super Saiyan 3)',plate(0x3A5A9A,0xF2F2EE,0xE8B936,0xF2F2EE,0xF2F2EE,pads=False,flaps=False),[hairdo(third_vegeta(),GOLD,GOLD_TIP,capped=False)],eye=0x2FA8A0,brow=0xE8B884)
who('Glorio','Glorio',coat(0x3A3A5A,0xE8E0C8,0x2A2A34,0x8A5A2C),[hairdo(M.short_hair(),0x5A3A6A),ears(0xE8B8A0,3)],skin=0xE8B8A0,scale=.98)
who('Panzy','Panzy',coat(0xE8A030,0xF2F2EE,0x6A4A9A,0x8A5A2C),[bob(0xE070A0,5),ears(0xF0C0B0,3),buns(0xE070A0,3.6,-6,2)],skin=0xF0C0B0,scale=.62,calm=True)
MJ=lambda c:lambda f,p:f.part(p[0],(0,-7.5,.5),(-.5,0,0),[f.box(-1.5,-3,-1.5,3,4,3,c),f.box(-1,-6,-1,2,3,2,c),f.box(-.5,-8,-.5,1,2,1,c)])
who('MajinKuu','Majin Kuu',bare(0xF2F2EE,0xE8B936,0x2A2A34,0x2A2A34),[MJ(0x7AB87A)],skin=0x7AB87A,eye=0xE8201C,brow=0x3A6A3A,scale=.75)
who('MajinDuu','Majin Duu',bare(0xF2F2EE,0xE8B936,0x2A2A34,0x2A2A34),[MJ(0xE89AB0),cape(0x6A4A9A,12)],skin=0xE89AB0,brow=0x8A3A50,calm=True,scale=1.05,size=(1,2),aw=5,torso=(13,12,9))
GM=robe(0x7A2A5A,0xE8B936,0x2A2A34); third=lambda q:(q.put(3,1,2,1.25,0xFFFFFF),q.put(3.5,1.25,1,.75,0xE8201C))
who('Gomah','Third Eye Gomah',GM,[bob(0xE8E8F0,6,False),ears(0x9A8AC8,4),cape(0x3A1A3A)],skin=0x9A8AC8,brow=0xE8E8F0,mark=third,scale=1.12)
who('GomahGiant','Third Eye Gomah (giant)',GM,[bob(0xE8E8F0,6,False),ears(0x9A8AC8,4),cape(0x3A1A3A),horns(0xE8D8B0,3,5,.5)],skin=0x9A8AC8,brow=0xE8E8F0,eye=0xE8201C,mark=third,scale=3.6,size=(2.4,6.8),aw=5,torso=(10,12,6),glow=True)
who('Shallot','Shallot',bare(0xE8E0C8,0x8A5A2C,0xC23028,0xC23028,vest=0x4A3A2C),[G(0x2A2420),cape(0xC23028,10),tail(0x6A4424,3,1)])
who('Chilled','Chilled',plate(0xE8E4F0,0x3A6A9A,0xE8B936,0xE8E4F0,None,flaps=False),[dome(0x4A9AC8),horns(0x3A3A44,3,4,.7),tail(0xE8E4F0,4,2),cape(0x7A2A5A)],**CO)
who('Jaco','Jaco',suit(0xE8E8EE,0x6A4A9A,0x6A4A9A),[lambda f,p:f.part(p[0],(0,0,0),(0,0,0),[f.box(-4,-8,-4,8,3,8,0x6A4A9A,grow=.3),f.box(-1,-10,-3,2,2,8,0x6A4A9A)])],skin=0xB8C8E0,eye=0xC23028,brow=0x6A4A9A,scale=.9,calm=True)
OLD_GOHANS=(('gohanmaster','gohan1',False),('Gohan_enemy','gohan1',False),('Gohan_enemy2','gohan1_ssj',True),('Gohan_enemy2_1','gohan2',False),('Gohan_enemy2_2','gohan2_ssj',True))
def regrow(models):
    """the five Gohans of the original mod keep body, clothes and face but wear our hair (the user's wish). Their old hair boxes stay as empty parts, so the numbers of the others do not move. Can be run again."""
    from PIL import Image
    for name,tex,gold in OLD_GOHANS:
        o=models[name]; f=Fig(name,'hair_'+tex,D=2,W=128,H=512,size=o['size'],seed=len(tex)+3); f.y=64
        f.img[:128,:256]=np.array(Image.open(M.A+'textures/entity/npc/%s.png'%tex).convert('RGBA').resize((256,128),0))
        for i,p in enumerate(o['parts'][:24]): f.parts.append({**p,'b':[] if 2<=i<=18 else [b[:11]+[512] for b in p['b']]})
        hairdo(gohan_flame(.8,.7) if gold else gohan_grown(),GOLD if gold else BLACK,GOLD_TIP if gold else None)(f,[0]); trim_(f).save(models,{})
def build(models,sizes):
    SRC.update(models); mv=M.moves(models); out={}; regrow(models)
    for n,t,go in LIST: go(mv).save(models,sizes); out[n]=t
    return out

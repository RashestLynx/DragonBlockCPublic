"""Beerus's planet, asked for by the user: after two pictures the user gave: two stepped pyramids upside down, purple and
shining like mirrors, their edges overgrown with teal leaves, loose pieces floating under the point, and a giant dark, twisted tree with a white palace winding up its trunk. Adds the building 'beerus_planet' to buildings.gz and writes its world. Can be run again."""
import gzip,struct,math,random,json,os,sys
P=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); R=P+'/src/main/resources/'; F=R+'dbcport/buildings.gz'; D=R+'data/dbcport/'
rnd=random.Random(12); C={}; TOP=130
GRASS,DIRT,PU,DK,BAND,WOOD='minecraft:warped_nylium','dbcport:namek_dirt','minecraft:purple_concrete','minecraft:obsidian','minecraft:purple_wool','minecraft:blue_terracotta'
STEM,LEAF='minecraft:warped_stem[axis=y]','minecraft:warped_wart_block'
def put(x,y,z,b): C[(int(round(x)),int(round(y)),int(round(z)))]=b
def slab(y,h,b,edge=None,hollow=0):
    """one square layer, half as wide as h, with cut corners"""
    for x in range(-h,h+1):
        for z in range(-h,h+1):
            if abs(x)+abs(z)>h*1.95: continue
            if hollow and max(abs(x),abs(z))<h-hollow and abs(x)+abs(z)<h*1.95-hollow*1.6: continue
            C[(x,y,z)]=edge if edge and (max(abs(x),abs(z))>h-2) else b
# ---- the body, from the top down, after the film's picture: 301 blocks across, walls that lean inwards, a second and much narrower ledge, then steps to a spire ----
H,LEDGE,DEEP=150,44,200   # half the width, how deep the second ledge lies, how deep the point (the Bedrock build presses what is under the second ledge together)
LG,SQ,WG='minecraft:light_gray_concrete','minecraft:smooth_quartz','minecraft:white_concrete'
ROWS=((3,146),(5,144),(9,141),(10,139),(28,116),(29,119),(32,117),(33,114),(39,92),(44,90),(47,117),(52,112),(53,114),(55,109),(62,101),(63,104),(65,96),(66,92),(112,62),(113,66),(116,64),(117,58),(146,44),(147,41),(149,24),(150,0),(153,0),(154,28),(158,27),(159,24),(166,20),(167,23),(169,22),(170,0),(175,0),(176,28),(179,28),(180,25),(188,12),(189,14),(190,10),(194,4),(200,1))   # measured in the picture
def half(i):
    for (a,b),(c,d) in zip(ROWS,ROWS[1:]):
        if a<=i<c: return round(b+(d-b)*(i-a)/(c-a)) if c-a>1 else b
    return 1
slab(TOP,H,GRASS); slab(TOP-1,H,DIRT); slab(TOP-2,H-1,DIRT,hollow=6)
slab(TOP-LEDGE,124,GRASS,hollow=30); slab(TOP-LEDGE-1,124,DIRT,hollow=30); slab(TOP-LEDGE-2,123,DIRT,hollow=30)
LIT=('minecraft:white_concrete','minecraft:light_gray_concrete','minecraft:purpur_block','minecraft:amethyst_block','minecraft:purple_wool',PU)
LINE={9,29,30,31,32,53,54,63,64,113,114,115,116,146,154,155,167,168,169,176,177,189}   # bright violet lines
SHADE=(PU,PU,WOOD,WOOD,DK,DK)
for i in [*range(3,LEDGE),*range(LEDGE+3,DEEP+1)]:
    h=half(i)
    if not h: continue
    more=0 if i in(LEDGE-1,DEEP) else max(0,h-half(i+1)); y=TOP-i; slab(y,h,PU,hollow=more+4 if h>9 and more<h else 0)
    for a in range(-h,h+1):
        for k,side in(((a,y,h),1),((a,y,-h),1),((h,y,a),0),((-h,y,a),0)):   # two sides shine, two lie in the shade
            for e in range(3):
                q=(k[0],y,k[2]-e*(1 if k[2]>0 else -1)) if side else (k[0]-e*(1 if k[0]>0 else -1),y,k[2])
                if q not in C or C[q]!=PU: continue
                f=a/max(1,h)*(1 if k[2 if side else 0]>0 else -1); n=((a*7+i*3)%5-2)*.05
                if i in LINE: C[q]=('minecraft:amethyst_block' if side else BAND) if i!=9 else BAND
                elif 32<i<LEDGE: C[q]=PU
                elif i<LEDGE: C[q]=(LIT[2] if (i-10)/18+abs(f)*.5+n*2<.55 else LIT[3] if (i-10)/18+abs(f)*.6+n*2<1.15 else BAND) if side else SHADE[max(0,min(5,int(2+(i-10)/14+abs(f+.4)*1.5+n*4)))]
                elif i<64: C[q]=LIT[max(1,min(4,int(2+abs(f+.5)*1.3+n*3)))] if side else SHADE[max(0,min(5,int(3.4+n*4)))]
                elif side: g=abs(f+.5)*1.25+(i-66)/60*(.5 if i<113 else 0)-(.25 if i>116 else 0)+n; C[q]=LIT[max(0,min(5,int(g*3.6)))]
                else: C[q]=SHADE[max(0,min(5,int(5.4-abs(f-.35)*2.6-(1.6 if i>116 else 0)+n*5)))]
W0=half(LEDGE-1)
for x in range(-W0+2,W0-1):   # dry ground under the upper part, woods only outside
    for z in range(-W0+2,W0-1):
        if (x,TOP-LEDGE,z) in C and (x,TOP-LEDGE+1,z) in C: C[(x,TOP-LEDGE,z)]=DIRT
def wood(x,y,z,n,r=0):
    for k in range(n): put(x,y+k,z,STEM)
    r=r or rnd.choice((2,3,3,4)); f=2 if r<4 else 3
    for a in range(-r,r+1):
        for b in range(-f,f+1):
            for c in range(-r,r+1):
                if a*a+b*b*1.6+c*c<=r*r+1.2: C.setdefault((x+a,y+n+b,z+c),LEAF)
def ring(half,y,inner,step,share):
    for x in range(-half,half+1,step):
        for z in range(-half,half+1,step):
            q=max(abs(x),abs(z),(abs(x)+abs(z))/1.95)
            if inner<=q and abs(x)+abs(z)<half*1.93 and rnd.random()<share: a,b=x+rnd.randint(-2,2),z+rnd.randint(-2,2); C.get((a,y,b))==GRASS and (a,y+1,b) not in C and wood(a,y+1,b,rnd.randint(4,8))
# ---- the road around the whole planet, for running, with lamps ----
RO=126
for x in range(-RO-4,RO+5):
    for z in range(-RO-4,RO+5):
        d=max(abs(x),abs(z),(abs(x)+abs(z))/1.62)
        if RO-2.5<=d<=RO+2.5: C[(x,TOP,z)]=SQ if RO-1.2<=d<=RO+1.2 else LG
ring(149,TOP,132,5,.95)
for x in range(-124,125,4):   # the second ledge: bushy woods that hang over its edge
    for z in range(-124,125,4):
        if max(abs(x),abs(z),(abs(x)+abs(z))/1.95)<113: continue
        a,b=x+rnd.randint(-1,1),z+rnd.randint(-1,1)
        if C.get((a,TOP-LEDGE,b))==GRASS and (a,TOP-LEDGE+1,b) not in C: wood(a,TOP-LEDGE+1,b,rnd.randint(2,5),rnd.choice((2,3)))
def bush(x,y,z,q,kinds):   # a round bush, or leaves that hang over an edge
    b=rnd.choice(kinds)
    for u in range(-q,q+1):
        for v in range(-q,q+1):
            for w in range(-q,q+1):
                if u*u+v*v*1.3+w*w<=q*q+.8: C.setdefault((round(x)+u,round(y)+v,round(z)+w),b)
TEAL=(LEAF,LEAF,LEAF,'minecraft:cyan_wool','minecraft:cyan_wool','minecraft:cyan_concrete','minecraft:prismarine')
for half0,y in((149,TOP),(123,TOP-LEDGE)):
    for k in range(-half0,half0+1,3):
        for s in(-1,1):
            for u,v in((k,s*half0),(s*half0,k)):
                if abs(u)+abs(v)<half0*1.95: bush(u+rnd.randint(-1,1),y+rnd.randint(-3,2),v+rnd.randint(-1,1),rnd.choice((3,3,4)),TEAL)
# ---- the tree ----
rnd=random.Random(int(os.environ.get('TREE','12')))
BARK,HIGH,PALE='minecraft:gray_terracotta','minecraft:purple_terracotta','minecraft:magenta_terracotta'; WOODS={WOOD,BARK,HIGH,PALE}
def limb(x,y,z,a,b,r,n,deep):   # gnarled: every branch bends its own way and ends in thin twigs
    turn,rise=rnd.uniform(-.045,.045),rnd.uniform(-.03,.045)
    for i in range(n):
        t=max(.95,r*(1-i/n*.4)); q=int(math.ceil(t))
        for u in range(-q,q+1):
            for v in range(-q,q+1):
                for w in range(-q,q+1):
                    if u*u+v*v+w*w<=t*t+.3: put(x+u,y+v,z+w,HIGH if v>t*.35 and (i//3+u)%4 else BARK if v<-t*.45 else WOOD)
        x+=math.cos(a)*math.cos(b); z+=math.sin(a)*math.cos(b); y+=math.sin(b); b+=rise+rnd.uniform(-.1,.1); a+=turn+rnd.uniform(-.14,.14)
        if y>TOP+118: b-=.06
        if y<TOP+64: b=max(b,.2)
        if y<TOP+66 and z>TZ+16 and abs(x)<26: b=1.1   # the palace stays free
        if i%7==6 and deep in(1,2,3) and r>1.2: limb(x,y,z,a+rnd.choice((-1,1))*rnd.uniform(.7,1.2),b+rnd.uniform(-.2,.6),.95,rnd.randint(5,10),0)
    if deep:
        m=3 if deep==2 else 2
        for k in range(m): limb(x,y,z,a+(k-(m-1)/2)*rnd.uniform(.8,1.25)+rnd.uniform(-.15,.15),min(1.2,max(-.25 if y>TOP+76 else .12,b+rnd.uniform(-.5,.4))),max(.95,r*.6),int(n*rnd.uniform(.6,.85)),deep-1)
TZ,IN,FL=-52,15.6,(0,18,36)   # where the trunk stands, how wide the rooms are, the floors
RAD=lambda y:20+19*math.exp(-y/11)-min(6,max(0,y-52)*.3)-max(0,y-74)*.75
ROPE=lambda a,y:abs(math.sin(a*1.5+y*.05))   # three thick strands that wind around each other
surf=lambda a,y:RAD(y)+(ROPE(a,y)**.6*8.5-3.2)*(1 if y<52 else .8)
for y in range(0,88):
    q=int(RAD(y))+7
    for x in range(-q,q+1):
        for z in range(-q,q+1):
            a=math.atan2(z,x); d=math.hypot(x,z); e=surf(a,y)+math.sin(a*12+y*.4)*.6
            if d>e: continue
            s=ROPE(a,y); g=math.sin(a*9+y*.33)+math.sin(a*17-y*.21)*.5
            C[(x,TOP+y,z+TZ)]=('minecraft:air' if d<=IN and y not in FL and y<=53 else BARK if s<.3 or g<-1.1 else PALE if s>.8 and g>1 else HIGH if s>.55 and g>-.2 else WOOD)
for a,y,b,r,n in((.2,66,.32,4.8,38),(1.3,73,.5,4.6,34),(2.3,62,.25,4.4,38),(3.2,74,.45,4.8,37),(4.25,68,.36,4.6,36),(5.35,75,.5,4.4,34),(2.9,58,.3,3.2,26),(6.0,60,.3,3.4,26),(.9,78,1.0,4.6,18),(4.0,78,.95,4.2,17),(1.9,68,.3,3.4,24),(5.0,58,.12,3.2,24)): limb(math.cos(a)*6,TOP+y,TZ+math.sin(a)*6,a,b,r,n,4)   # from the lowest to the crown
for k in range(9): a=k*2*math.pi/9; limb(math.cos(a)*24,TOP+9,TZ+math.sin(a)*24,a,-.36,4.6,26,0) if abs(math.sin(a)-1)>.12 else None   # roots
for k in[k for k,v in C.items() if v in WOODS and TOP-9<k[1]<=TOP-1]: C[k]=DIRT
Q,GL='minecraft:quartz_block','minecraft:glowstone'
R0=int(IN)
for f in FL:
    for x in range(-R0,R0+1):
        for z in range(-R0,R0+1):
            if math.hypot(x,z)<=IN: C[(x,TOP+f,z+TZ)]=SQ if (x//2+z//2)%2 else 'minecraft:purple_concrete'
    for x,z in((10,10),(-10,10),(10,-10),(-10,-10),(0,0)): C[(x,TOP+f+17,z+TZ)]=GL
    for k in range(6):   # columns along the wall
        a=k*math.pi/3+math.pi/6; x,z=round(math.cos(a)*13.5),round(math.sin(a)*13.5)
        for y in range(1,17): C[(x,TOP+f+y,z+TZ)]='minecraft:purpur_pillar[axis=y]' if y not in(5,6) else GL
# doorway with steps, windows, and the great orange orb over it
for y in range(1,12):
    for x in range(-4,5):
        for z in range(9,60):
            if y<8 or abs(x)<12-y: C.get((x,TOP+y,z+TZ)) in WOODS and C.__setitem__((x,TOP+y,z+TZ),'minecraft:air')
for f in FL[1:]:
    for s in(-1,1):
        for y in range(4,12):
            for z in range(-2,3):
                for x in range(14,32): C.get((s*x,TOP+f+y,z+TZ)) in WOODS and C.__setitem__((s*x,TOP+f+y,z+TZ),'minecraft:purple_stained_glass' if x==16 else 'minecraft:air')
# ---- the white palace: a stair winds once around the trunk, houses stand along it, the great hall with its arches looks over the training ground ----
WHITE=('minecraft:smooth_quartz','minecraft:quartz_block','minecraft:white_concrete'); TRIM='minecraft:purpur_block'; PURPLE=('minecraft:blue_wool','minecraft:purple_wool','minecraft:blue_wool')
A0,TURN=math.radians(62),math.radians(279)   # where the stair starts (right of the door), how far it winds
top=lambda u:36*min(1,u/.97)   # its height, u from 0 to 1
def cells(lo,hi,y0,y1,near,far):   # everything around the trunk between two angles and heights, near..far blocks from the bark
    for x in range(-60,61):
        for z in range(-60,61):
            d=math.hypot(x,z)
            if not 14<d<60: continue
            a=math.atan2(z,x)
            while a<lo: a+=2*math.pi
            if a<=hi:
                for y in range(y0,y1):
                    e=d-surf(a,y0)
                    if near<=e<=far: yield x,y,z,a,d,e
def house(lo,hi,y0,n,depth,seed):   # a white house with rows of windows
    face=WHITE[seed%3]; mid=(lo+hi)/2; roof=seed%4
    for x,y,z,a,d,e in cells(lo,hi,y0,y0+n+(4 if roof==3 else 1),-6,depth):
        v=y-y0; w=abs(a-mid)*d; half1=(hi-lo)/2*d; b=face
        if v>=n:
            if roof==3: b=TRIM if w<half1-(v-n)*1.6 else None
            elif not(e>depth-1.3 or w>half1-1.3) or int(w)%2: b=None
        elif v in(n-1,0): b=TRIM if v else face
        elif e>depth-1.2 and v%5 in(2,3) and int(w+.5)%3==1 and w<half1-1: b='minecraft:glowstone' if (seed*7+v//5*3+int(w))%5==0 else 'minecraft:purple_stained_glass'
        if b: C[(x,TOP+y,z+TZ)]=b
seed=0
for x in range(-60,61):   # the stair itself lies on a thick strand of the tree
    for z in range(-60,61):
        d=math.hypot(x,z); a=math.atan2(z,x); u=((A0-a)%(2*math.pi))/TURN
        if u>1 or d<14: continue
        h=top(u)*2; y=int(h)//2; e=d-surf(a,y); w=10.5 if u>.04 else 8
        if e>w: continue
        for v in range(-1,-6,-1):
            if e<=w+v*1.5+1 and y+v>0: C[(x,TOP+y+v,z+TZ)]=HIGH if v>-3 else WOOD if v>-5 else BARK
        if e<-1: continue
        if y>0: C[(x,TOP+y,z+TZ)]=SQ if e<w-1 else 'minecraft:quartz_block'
        for v in range(1,5):
            if e>4.4 or v>0 and C.get((x,TOP+y+v,z+TZ)) in WOODS: C[(x,TOP+y+v,z+TZ)]='minecraft:air'
        if int(h)%2 and e<w-1: C[(x,TOP+y+1,z+TZ)]='minecraft:quartz_slab[type=bottom]'
        if e>=w-1 and y>1: C[(x,TOP+y+1,z+TZ)]='minecraft:quartz_block'; (int(a*d)%3==0) and C.__setitem__((x,TOP+y+2,z+TZ),'minecraft:quartz_block')
u=.05
while u<.88:   # houses on its inner side
    k=rnd.uniform(.025,.05); hi=A0-u*TURN; lo=hi-k*TURN; y0=int(top(u))
    if rnd.random()<.86: lo+=2*math.pi*(lo<-math.pi); hi=lo+k*TURN; house(lo,hi,y0,rnd.randint(7,17),4.2,seed)
    seed+=1; u+=k+rnd.uniform(0,.012)
for y0,n0,depth,a0,a1 in((13,8,9,52,128),(20,7,5.5,60,122)):   # the town over the door
    a=math.radians(a0)
    for x,y,z,b,d,e in cells(math.radians(a0-3),math.radians(a1+3),y0-3,y0,-6,depth+2.5): (e<=depth+2.5-(y0-1-y)*1.7) and C.__setitem__((x,TOP+y,z+TZ),SQ if y==y0-1 else HIGH if y==y0-2 else WOOD)
    while a<math.radians(a1): k=rnd.uniform(.13,.22); house(a,min(a+k,math.radians(a1)),y0,n0-rnd.randint(0,3),depth-rnd.uniform(0,2.5),seed); seed+=1; a+=k
for a0,n0 in((100,13),(111,18),(123,11),(136,15)): house(math.radians(a0+4),math.radians(a0+13),1,n0,6.5,seed); seed+=1
# the great hall: a terrace on arches at the height of the top room, with two gabled fronts like temples
HY=FL[2]; ZF=TZ+45; ZB=TZ+15
for x in range(-19,20):
    for z in range(ZB,ZF+1):
        a=math.atan2(z-TZ,x); d=math.hypot(x,z-TZ)
        if d<=IN+.6: continue
        C[(x,TOP+HY,z)]=SQ if (x//2+z//2)%2 or abs(x)>17 else 'minecraft:purple_concrete'; C[(x,TOP+HY-1,z)]='minecraft:quartz_block'
        for v in range(1,12): C[(x,TOP+HY+v,z)]='minecraft:air'
        if abs(x)>=18 or z>=ZF-1:
            C[(x,TOP+HY-2,z)]='minecraft:quartz_block'
            if (abs(x)==19 or z==ZF): C[(x,TOP+HY+1,z)]='minecraft:quartz_block'; ((x+z)%2==0) and C.__setitem__((x,TOP+HY+2,z),'minecraft:quartz_block')
            m=(x+3)%7-3 if z>=ZF-1 else (z-ZB)%7-3
            for v in range(3,8):   # arches under the edge
                if abs(m)==3 or abs(m)+ (7-v)>6 and v<5: C[(x,TOP+HY-v,z)]='minecraft:quartz_block'
for v in range(2,17):   # it rests on a thick root that grows out of the trunk
    for x in range(-17,18):
        for z in range(TZ+16,ZF-1):
            if math.hypot(x*.9,z-TZ-14)<=34-v*1.5 and math.hypot(x,z-TZ)>IN: C[(x,TOP+HY-v,z)]=HIGH if v<4 else WOOD
def temple(cx,w,z0,z1,n):   # a front with columns, a gable and an open gate
    for x in range(-w-1,w+2):
        for z in range(z0,z1+1):
            for v in range(1,n+w+4):
                k=(cx+x,TOP+HY+v,z); g=v-n; b='minecraft:air'
                if v<=n and abs(x)<=w: b='minecraft:quartz_pillar[axis=y]' if z==z1 and abs(x)%3==w%3 else WHITE[0] if (abs(x)==w and z<z1-1 or z==z0+1 and (abs(x)>2 or v>5)) else 'minecraft:air'
                if v in(n,n+1): b=WHITE[1]
                if g>1 and abs(x)<=w+1-(g-2)*1.0: b=TRIM if abs(x)>w-(g-2)*1.0 else WHITE[2] if z in(z0,z1-1) else 'minecraft:air'
                if z==z1-1 and abs(x)<=1 and 3<=g<=4: b='minecraft:glowstone'
                if b!='minecraft:air' or v<=n: C[k]=b
for x in range(-15,16):   # the wall behind both fronts hides the bark
    for z in range(TZ+18,TZ+27):
        for v in range(1,13+(abs(x)%4<2)):
            C[(x,TOP+HY+v,z)]=WHITE[1] if v!=12 else TRIM
            if z==TZ+26 and v in(4,5,8,9) and abs(x)%4==2: C[(x,TOP+HY+v,z)]='minecraft:purple_stained_glass' if (x+v)%3 else 'minecraft:glowstone'
temple(7,6,TZ+26,TZ+35,14); temple(-8,5,TZ+26,TZ+33,10)
for x in range(-1,2):   # from the terrace into the top room
    for z in range(TZ+13,TZ+37):
        for v in range(1,5): C[(x+7 if z>TZ+17 else x,TOP+HY+v,z)]='minecraft:air'
for x in range(-1,9):
    for z in(TZ+15,TZ+16,TZ+17):
        for v in range(1,5): C[(x,TOP+HY+v,z)]='minecraft:air'
        if math.hypot(x,z-TZ)>IN: C[(x,TOP+HY,z)]=SQ
for x in range(-26,-16):   # where the stair arrives
    for z in range(TZ+13,TZ+42):
        if x>-23 and z<TZ+30 and ((x,TOP+HY,z) in C or (x,TOP+HY-1,z) in C):
            for v in range(1,4): C[(x,TOP+HY+v,z)]='minecraft:air'
for _ in range(95):   # blue and purple bushes between the houses
    u=rnd.uniform(.03,.97); a=A0-u*TURN; y=int(top(u)); d=surf(a,y)+rnd.choice((12,12.5,-.5,0)); up=-2 if d>surf(a,y)+5 else rnd.randint(12,20); bush(math.cos(a)*d,TOP+y+up,TZ+math.sin(a)*d,rnd.choice((2,3,3)),PURPLE)
for _ in range(60):
    a=rnd.uniform(0,2*math.pi); d=surf(a,0)+rnd.uniform(3,9); x,z=math.cos(a)*d,math.sin(a)*d
    if abs(x)>9 and abs(a-A0)>.35: bush(x,TOP+2,TZ+z,rnd.choice((2,3,4)),PURPLE)
for y in range(1,FL[2]+1): C[(0,TOP+y,TZ-15)]='minecraft:ladder[facing=south]'; C[(0,TOP+y,TZ-16)]=WOOD   # the ladder between the floors
W={k for k,v in C.items() if v in WOODS and k[1]>=TOP}; q=[(0,TOP+60,TZ)]; W.discard(q[0])   # one solid piece: whatever does not hang on the trunk goes
while q:
    x,y,z=q.pop()
    for d in((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)):
        k=(x+d[0],y+d[1],z+d[2])
        if k in W: W.remove(k); q.append(k)
print('loose pieces of the tree removed:',len(W)); [C.pop(k) for k in W]
# hall: a long table full of food. first floor: the bed with the hourglasses. top: bath
for x in range(-7,8):
    for z in(-1,0,1): C[(x,TOP+1,TZ+z)]='minecraft:quartz_slab[type=top]'
for x in(-6,-3,0,3,6): C[(x,TOP+2,TZ)]='minecraft:cake'
for x in range(-6,7,2): C[(x,TOP+1,TZ+3)]='minecraft:quartz_stairs[facing=south]'; C[(x,TOP+1,TZ-3)]='minecraft:quartz_stairs[facing=north]'
y=TOP+FL[1]+1
for x in range(-4,5):
    for z in range(-7,3): C[(x,y,TZ+z)]='minecraft:purple_wool' if z>-5 else 'minecraft:white_wool'
for s in(-1,1):
    for z in(-6,2):
        for k,b in enumerate(('minecraft:gold_block','minecraft:yellow_stained_glass','minecraft:yellow_stained_glass','minecraft:smooth_sandstone','minecraft:yellow_stained_glass','minecraft:yellow_stained_glass','minecraft:gold_block')): C[(s*8,y+k,TZ+z)]=b
y=TOP+FL[2]+1
for x in range(-8,9):
    for z in range(-8,9):
        d=math.hypot(x,z)
        if d<=8.2: C[(x,y,TZ+z)]=Q if d>6.8 else 'minecraft:water'
# ---- the training ground in front of the castle ----
AZ,AR=38,20
for x in range(-AR,AR+1):
    for z in range(-AR,AR+1):
        d=math.hypot(x,z)
        if d<=AR+.3: C[(x,TOP,AZ+z)]='minecraft:purple_concrete' if d>AR-1.6 or 8.6<d<9.8 else 'minecraft:smooth_stone' if (x//3+z//3)%2 else LG
def pillar(x,z,n):
    for y in range(1,n): C[(x,TOP+y,z)]='minecraft:purpur_pillar[axis=y]' if y<n-1 else GL
    C[(x,TOP+n,z)]='minecraft:purpur_block'
for k in range(12): a=k*math.pi/6+math.pi/12; pillar(round(math.cos(a)*(AR+2)),round(math.sin(a)*(AR+2))+AZ,8)   # pillars with serpents' heads, like the film's carvings
def way(ax,az,bx,bz,w):   # a paved way from one spot to another
    n=int(math.hypot(bx-ax,bz-az))*2
    for i in range(n+1):
        x,z=ax+(bx-ax)*i/n,az+(bz-az)*i/n
        for u in range(-w,w+1):
            for v in range(-w,w+1):
                k=(round(x)+u,TOP,round(z)+v)
                if C.get(k)==GRASS: C[k]=SQ if max(abs(u),abs(v))<w else LG
way(0,TZ+16,0,AZ-AR,3); way(0,AZ+AR,0,RO,2); way(AR,AZ,RO,AZ,2); way(-AR,AZ,-RO,AZ,2)
for z in range(68,122,12): pillar(-5,z,6); pillar(5,z,6)
for s in(-1,1):
    for x in range(32,122,15): pillar(s*x,AZ-4,5)
# a lake with an island, a pond, groves on the meadow
for cx,cz,ra,rb in((78,-30,34,25),(-76,84,19,14)):
    for x in range(cx-ra-3,cx+ra+4):
        for z in range(cz-rb-3,cz+rb+4):
            a=math.atan2(z-cz,x-cx); d=math.hypot((x-cx)/ra,(z-cz)/rb)+math.sin(a*3+1)*.05+math.sin(a*5)*.03; g=C.get((x,TOP,z))
            if g not in(GRASS,): continue
            if ra>30 and math.hypot(x-cx-6,z-cz)<6: continue
            if d<1: C[(x,TOP,z)]='minecraft:water'; C[(x,TOP-1,z)]='minecraft:water' if d<.85 else 'minecraft:sandstone'; C[(x,TOP-2,z)]='minecraft:sandstone'
            elif d<1.09: C[(x,TOP,z)]='minecraft:sandstone'
wood(84,TOP+1,-30,9,4)
n=0
while n<430:   # single trees and groves
    x,z=rnd.randint(-122,122),rnd.randint(-122,122)
    if max(abs(x),abs(z),(abs(x)+abs(z))/1.62)>RO-6 or math.hypot(x,z-TZ)<58 or math.hypot(x,z-AZ)<34 or abs(x)<9 and z>0 or abs(z-AZ)<8 or C.get((x,TOP,z))!=GRASS: n+=.2; continue
    for _ in range(rnd.choice((1,1,2,4))):
        a,b=x+rnd.randint(-7,7),z+rnd.randint(-7,7); C.get((a,TOP,b))==GRASS and (a,TOP+1,b) not in C and wood(a,TOP+1,b,rnd.randint(5,10))
    n+=1
# ---- moons ----
for mx,my,mz,r in((-205,TOP+38,30,16),(185,TOP+92,-150,10),(150,TOP-20,190,7),(-150,TOP-40,-190,9),(205,TOP-25,40,20)):
    for x in range(-r,r+1):
        for y in range(-r,r+1):
            for z in range(-r,r+1):
                if r*r-4*r<=x*x+y*y+z*z<=r*r+1: put(mx+x,my+y,mz+z,'minecraft:shroomlight' if (x*3+y*5+z)%23==0 else 'minecraft:orange_terracotta' if abs(math.sin(y*.5+math.sin(x*.4)+z*.13))<.25 else 'minecraft:smooth_sandstone' if y>-r*.3 else 'minecraft:pink_terracotta')
C={k:v for k,v in C.items() if v!='minecraft:air'}
# ---- write ----
raw=gzip.open(F).read(); pos=0
def sh():
    global pos; v=struct.unpack_from('>h',raw,pos)[0]; pos+=2; return v
def st():
    global pos; n=sh(); s=raw[pos:pos+n].decode(); pos+=n; return s
pal=[st() for _ in range(sh())]; B=[]
for _ in range(sh()):
    n=st(); c=struct.unpack_from('>i',raw,pos)[0]; B.append((n,c,raw[pos+4:pos+4+8*c])); pos+=4+8*c
B=[b for b in B if b[0]!='beerus_planet']; ix={t:i for i,t in enumerate(pal)}
for t in C.values():
    if t not in ix: ix[t]=len(pal); pal.append(t)
B.append(('beerus_planet',len(C),b''.join(struct.pack('>hhhh',*k,ix[t]) for k,t in sorted(C.items(),key=lambda q:(q[0][1],q[0][0],q[0][2])))))   # last, so that worlds which already have the others keep their numbers
out=struct.pack('>h',len(pal))+b''.join(struct.pack('>h',len(t.encode()))+t.encode() for t in pal)+struct.pack('>h',len(B))+b''.join(struct.pack('>h',len(n))+n.encode()+struct.pack('>i',c)+d for n,c,d in B)
gzip.open(F,'wb').write(out); print(len(C),'blocks',len(pal),'states',os.path.getsize(F),'y',min(k[1] for k in C),max(k[1] for k in C))
N='beerus_planet'; SKY,FOG='#f08a6c','#c8607c'
rd=lambda p:json.load(open(D+p+'/null_realm.json')); 
def wr(p,o): json.dump(o,open(D+p+'/%s.json'%N,'w'),indent=1)
o=rd('dimension'); o['type']='dbcport:'+N; o['generator']['settings']['biome']='dbcport:'+N; wr('dimension',o)
o=rd('dimension_type'); o['ambient_light']=.55; o['min_y']=-80; o['height']=o['logical_height']=368; o['attributes'].update({'minecraft:visual/sky_color':SKY,'minecraft:visual/fog_color':FOG,'minecraft:visual/ambient_light_color':'#fff0e0'}); wr('dimension_type',o)
o=rd('worldgen/biome'); o['attributes']={'minecraft:visual/sky_color':SKY,'minecraft:visual/fog_color':FOG}; wr('worldgen/biome',o)

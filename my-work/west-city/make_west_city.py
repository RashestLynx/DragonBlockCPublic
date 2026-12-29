"""West City with Capsule Corp, asked for by the user (an area of its own, like in DRAGON BALL Z: KAKAROT). Writes dbcport/west_city.gz in the form of buildings.gz, with one building 'west_city'.
Own design, no original of the mod: only in the drawn world. Coordinates start at 0,0 in the north-west; y 0 is the first free block over the ground. Only blocks both versions have, so that the land converter carries it to Bedrock."""
import gzip,struct,math,random,os
P=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); F=P+'/src/main/resources/dbcport/west_city.gz'
rnd=random.Random(1984); C={}; M='minecraft:'; G,N=50,9; L=G*N+12; MID=L//2; AIR=M+'air'
W,LG,GR,BK='white_concrete','light_gray_concrete','gray_concrete','black_concrete'; GLASS='light_blue_stained_glass'; LAMP='sea_lantern'; CREAM='smooth_sandstone'
def put(x,y,z,b): C[(round(x),round(y),round(z))]=b if ':' in b else M+b
def box(x0,y0,z0,x1,y1,z1,b):
    for x in range(min(x0,x1),max(x0,x1)+1):
        for y in range(min(y0,y1),max(y0,y1)+1):
            for z in range(min(z0,z1),max(z0,z1)+1): put(x,y,z,b)
def disc(cx,y,cz,r,b,keep=None):
    R=int(r)+1
    for x in range(-R,R+1):
        for z in range(-R,R+1):
            if x*x+z*z<=(r+.3)**2 and (keep is None or keep(x,z)): put(cx+x,y,cz+z,b)
def ring(cx,y,cz,r,f,inner=None):
    """one round of wall; f(angle in blocks along the wall, x, z) gives the block. inner: radius of the next round up, so that a slanting shell has no gaps"""
    lo=min(r-1,inner if inner is not None else r)-.7; R=int(r)+1
    for x in range(-R,R+1):
        for z in range(-R,R+1):
            d=math.hypot(x,z)
            if lo<d<=r+.3 or (r<1.2 and d<=r+.3):
                b=f(math.atan2(z,x),x,z)
                if b: put(cx+x,y,cz+z,b)
def dome(cx,y0,cz,r,h,f):
    rad=lambda i:r*math.sqrt(max(0,1-(i/h)**2))
    for i in range(int(h)+1): ring(cx,y0+i,cz,rad(i),lambda a,x,z,i=i:f(i,a,x,z),rad(i+1) if i<int(h) else 0)
def lights(cx,y,cz,r,step=6):
    for x in range(-int(r),int(r)+1,step):
        for z in range(-int(r),int(r)+1,step):
            if math.hypot(x,z)<r-1.5: put(cx+x,y,cz+z,LAMP)
def ladder(cx,cz,y0,y1):
    for y in range(y0,y1+1): put(cx,y,cz,W); put(cx,y,cz+1,'ladder[facing=south]')
def door(cx,cz,r,w=1,h=3,d=(0,1)):
    """an opening through a wall that stands r away"""
    for i in range(-w,w+1):
        for y in range(h):
            for k in range(-2,3):
                x,z=cx+d[0]*(r+k)+d[1]*i,cz+d[1]*(r+k)+d[0]*i; q=(round(x),y,round(z))
                if q in C: C[q]=AIR
def tree(x,z,kind=None,y=0):
    kind=kind or rnd.choice(['oak','oak','birch','cherry','palm']); n=rnd.randint(5,7)
    if kind=='palm':
        for i in range(n+2): put(x,y+i,z,'jungle_log[axis=y]')
        for a in range(8):
            c,s=round(math.cos(a*math.pi/4)),round(math.sin(a*math.pi/4))
            for i in range(1,5): put(x+c*i,y+n+2-(i==4)-(i==3 and c*s!=0),z+s*i,'jungle_leaves[persistent=true]')
        put(x,y+n+2,z,'jungle_leaves[persistent=true]'); return
    for dx in range(-2,3):
        for dz in range(-2,3):
            for dy in range(4):
                if dx*dx+dz*dz+(dy-1)**2*1.6<=6.2-(rnd.random()*1.5): put(x+dx,y+n-2+dy,z+dz,kind+'_leaves[persistent=true]')
    for i in range(n): put(x,y+i,z,kind+'_log[axis=y]')
def lamp(x,z):
    for y in range(4): put(x,y,z,'quartz_pillar[axis=y]')
    put(x,4,z,LAMP)
def bench(x,z,f): put(x,0,z,'birch_stairs[facing=%s]'%f)
def car(x,z,along,col):
    """a hover car, 3 by 5"""
    p=lambda a,y,b,t:put(x+(a if along=='z' else b),y,z+(b if along=='z' else a),t)
    for a in(-1,0,1):
        for b in range(-2,3): p(a,0,b,col+'_concrete')
        for b in(-1,0,1): p(a,1,b,'black_stained_glass')
    for b in(0,1): p(0,1,b,col+'_concrete')
    p(-1,0,-2,LAMP); p(1,0,-2,LAMP); p(-1,0,2,'red_concrete'); p(1,0,2,'red_concrete')
COLS=['white','white','light_gray','yellow','orange','light_blue','pink','lime','red','cyan']
WALLS=[W,'smooth_quartz',CREAM,'white_terracotta','light_blue_terracotta','yellow_terracotta','pink_terracotta','light_gray_concrete']
PANES=[GLASS,'cyan_stained_glass','blue_stained_glass','light_gray_stained_glass']
def furnish(cx,cz,y,r):
    k=rnd.randrange(4); q=int(r*.55)
    if k==0: put(cx-q,y,cz-q,'crafting_table'); put(cx-q+1,y,cz-q,'bookshelf'); put(cx-q+1,y+1,cz-q,'bookshelf')
    if k==1:
        for i in(0,1): put(cx+q,y,cz-q+i,'quartz_slab[type=top]'); put(cx+q-1,y,cz-q+i,'birch_stairs[facing=west]')
    if k==2: put(cx-q,y,cz+q-1,'red_bed[facing=north,part=head]'); put(cx-q,y,cz+q,'red_bed[facing=north,part=foot]')
    if k==3: put(cx+q,y,cz+q,'potted_fern'); put(cx+q,y,cz-q,'bookshelf')
# ---- towers and houses ----
def tower(cx,cz,r,h,wall,pane,top='dome'):
    h=h//5*5
    for y in range(h):
        k=y%5
        ring(cx,y,cz,r,lambda a,x,z:wall if k==4 or k==0 or int((a+math.pi)*r)%6==0 else pane)
        if k==4: disc(cx,y,cz,r-1,LG); lights(cx,y,cz,r)
    disc(cx,-1,cz,r,'smooth_stone')
    for y in range(0,h,5): furnish(cx,cz,y,r-1)
    if top=='dome': dome(cx,h,cz,r,r*.8,lambda i,a,x,z:wall if i<1 or int((a+math.pi)*3)%3==0 else pane); t=h+int(r*.8)
    elif top=='steps':
        t=h
        for q,n in((r-3,5),(r-6,5)):
            if q<3: break
            for y in range(t,t+n): ring(cx,y,cz,q,lambda a,x,z:wall if y%5 in(0,4) else pane)
            disc(cx,t+n-1,cz,q,wall); t+=n
        t-=1
    else: ring(cx,h,cz,r,lambda a,x,z:wall); t=h-1
    for i in range(1,7): put(cx,t+i,cz,W if i<6 else 'red_concrete')
    ladder(cx,cz,0,h-1 if top!='flat' else h); door(cx,cz,r)
    if top=='flat': C.pop((cx,h+1,cz),0)
def mushroom(cx,cz,h,r,wall,pane):
    for y in range(h): ring(cx,y,cz,4,lambda a,x,z:wall if (y+x+z)%7 else LAMP)
    disc(cx,-1,cz,4,'smooth_stone')
    for i,q in enumerate((7,10)): disc(cx,h+i,cz,q,wall,lambda x,z:math.hypot(x,z)>3 or i==9)
    disc(cx,h+2,cz,r,wall); lights(cx,h+2,cz,r)
    for y in range(h+3,h+7): ring(cx,y,cz,r,lambda a,x,z:pane if int((a+math.pi)*r)%8 else wall)
    dome(cx,h+7,cz,r,r*.55,lambda i,a,x,z:wall if i else 'yellow_concrete'); ladder(cx,cz,0,h+4); C.pop((cx,h+4,cz),0); put(cx,h+3,cz,W); door(cx,cz,4); 
    for i in range(6): put(cx,h+7+int(r*.55)+i,cz,W if i<5 else 'red_concrete')
def slabtower(cx,cz,a,b,h,wall,pane):
    """a tower with round corners"""
    h=h//5*5; ins=lambda x,z,e=0:(abs(x)/(a-e+.4))**4+(abs(z)/(b-e+.4))**4<=1
    for y in range(-1,h+1):
        for x in range(-a,a+1):
            for z in range(-b,b+1):
                if not ins(x,z): continue
                if not ins(x,z,1): put(cx+x,y,cz+z,wall if y%5 in(4,0) or y>=h-1 or (x if abs(z)>=b-1 else z)%4==0 else pane)
                elif y%5==4: put(cx+x,y,cz+z,LAMP if x%6==0 and z%6==3 else LG)
    for y in range(0,h-1,5): furnish(cx,cz,y,min(a,b)-1)
    ladder(cx,cz,0,h-1); C.pop((cx,h,cz),0); door(cx,cz,b)
    for x in(-a//2,a//2): box(cx+x-1,h,cz-1,cx+x+1,h+1,cz+1,LG)
def house(cx,cz,r,wall,pane,d=(0,1)):
    """a round capsule house"""
    dome(cx,0,cz,r,r*.95,lambda i,a,x,z:pane if 2<=i<=3 and any(abs(math.remainder(a-t,2*math.pi))*r<1.6 for t in(0,math.pi/2,math.pi,-math.pi/2)) else ('orange_concrete' if i==int(r*.95) else wall))
    disc(cx,-1,cz,r,'birch_planks'); put(cx,-1,cz,LAMP); door(cx,cz,r-1,0,2,d)
    if d[1]: put(cx+3,0,cz+3-d[1],'crafting_table')
    put(cx-3,0,cz-1,'red_bed[facing=north,part=head]'); put(cx-3,0,cz,'red_bed[facing=north,part=foot]'); put(cx+2,0,cz-3,'bookshelf'); put(cx+3,0,cz-2,'bookshelf')
    put(cx-1,0,cz-4 if r>5 else cz-3,'potted_fern')
def shop(cx,cz,a,b,wall,col):
    """a hall with a round roof, open to the street"""
    for x in range(-a,a+1):
        for z in range(-b,b+1):
            put(cx+x,-1,cz+z,'smooth_stone'); t=3+round(math.sqrt(max(0,1-(z/(b+.5))**2))*b*.7)
            for y in range(t+1):
                e=abs(x)==a or y>=t-(1 if abs(z)>b*.6 else 0) or abs(z)==b
                if e: put(cx+x,y,cz+z,wall if y>=t-1 or abs(x)==a and y in(0,) else GLASS if 1<=y<=3 and x%4 else wall)
    for x in range(-a,a+1):
        for i in(1,2): put(cx+x,4-(i==2),cz+b+i,(col if x//2%2 else 'white')+'_wool')
    door(cx,cz,b); 
    for x in range(-a+3,a-2,4): box(cx+x,0,cz-b+2,cx+x,1,cz-1,'bookshelf' if x%3 else 'barrel[facing=up]'); put(cx+x,-1,cz+1,LAMP)
def park(cx,cz,s):
    for i in range(-s,s+1):
        for w in(-1,0,1): put(cx+i,-1,cz+w,'smooth_sandstone'); put(cx+w,-1,cz+i,'smooth_sandstone')
    disc(cx,-1,cz,6,'smooth_sandstone'); fountain(cx,cz,4)
    for sx in(-1,1):
        for sz in(-1,1):
            tree(cx+sx*(s-4),cz+sz*(s-4)); tree(cx+sx*(s-4),cz+sz*5); tree(cx+sx*6,cz+sz*(s-4)); lamp(cx+sx*3,cz+sz*8)
            for _ in range(9): x,z=cx+sx*rnd.randint(3,s-1),cz+sz*rnd.randint(3,s-1); C.get((x,0,z)) or C.get((x,-1,z)) or put(x,0,z,rnd.choice(['poppy','dandelion','azure_bluet','oxeye_daisy','pink_tulip']))
    bench(cx-7,cz-2,'west'); bench(cx-7,cz+2,'west'); bench(cx+7,cz-2,'east'); bench(cx+7,cz+2,'east')
def fountain(cx,cz,r):
    disc(cx,-1,cz,r,'smooth_quartz'); ring(cx,0,cz,r,lambda a,x,z:'smooth_quartz'); disc(cx,0,cz,r-1,'water'); box(cx,0,cz,cx,3,cz,'quartz_pillar[axis=y]'); put(cx,4,cz,LAMP)
def parking(cx,cz,s):
    box(cx-s,-1,cz-s,cx+s,-1,cz+s,GR)
    for x in range(-s+2,s-1,6):
        for z in(-s+4,s-4):
            box(cx+x-1,-1,cz+z-3,cx+x-1,-1,cz+z+3,W); rnd.random()<.7 and car(cx+x+2,cz+z,'z',rnd.choice(COLS))
    for x in(-s,0,s): lamp(cx+x,cz)
# ---- streets ----
road=lambda v:min(range(N+1),key=lambda k:abs(v-6-G*k)); off=lambda v:v-6-G*road(v); PL0,PL1=6+3*G+9,6+6*G-9   # the plot of Capsule Corp
inplot=lambda x,z:PL0-3<=x<=PL1+3 and PL0-3<=z<=PL1+3
for x in range(L+1):
    for z in range(L+1):
        a,b=off(x),off(z); plot=inplot(x,z)
        if plot:
            if not(PL0<=x<=PL1 and PL0<=z<=PL1): put(x,-1,z,'smooth_stone')
            continue
        if abs(a)<=5 or abs(b)<=5:
            t=GR
            if abs(a)<=5 and abs(b)<=5: t=GR
            elif abs(a)<=5: t=W if a==0 and z%6<3 else W if 7<=abs(b)<=8 and x%2==0 else GR
            else: t=W if b==0 and x%6<3 else W if 7<=abs(a)<=8 and z%2==0 else GR
            put(x,-1,z,t)
        elif abs(a)<=8 or abs(b)<=8: put(x,-1,z,'smooth_stone')
for k in range(N+1):
    for m in range(N):
        for t in(17,33):
            for s in(-7,7):
                for x,z in((6+G*k+s,6+G*m+t),(6+G*m+t,6+G*k+s)):
                    if 0<=x<=L and 0<=z<=L and not inplot(x,z): lamp(x,z)
        if rnd.random()<.75:
            for x,z,w in((6+G*k+3,6+G*m+rnd.randint(12,38),'z'),(6+G*m+rnd.randint(12,38),6+G*k-3,'x')):
                if not inplot(x,z) and 4<x<L-4 and 4<z<L-4: car(x,z,w,rnd.choice(COLS))
# ---- the plots ----
kinds={}
for i in range(N):
    for j in range(N):
        if 3<=i<=5 and 3<=j<=5: continue
        cx,cz=6+G*i+25,6+G*j+25; e=max(abs(i-4),abs(j-4)); wall,pane=rnd.choice(WALLS),rnd.choice(PANES)
        if (i,j)==(4,6): park(cx,cz,16); continue
        k=rnd.choices(['tower','slab','mushroom','houses','shop','park','parking'],{2:[5,4,3,0,1,1,0],3:[4,3,2,2,2,1,1],4:[1,1,1,6,2,2,1]}[e])[0]; kinds[k]=kinds.get(k,0)+1
        if k=='tower': tower(cx,cz,rnd.randint(9,14),rnd.randint(30,70) if e==2 else rnd.randint(20,45),wall,pane,rnd.choice(['dome','dome','steps','flat']))
        if k=='slab': slabtower(cx,cz,rnd.randint(9,14),rnd.randint(8,13),rnd.randint(30,65) if e==2 else rnd.randint(20,40),wall,pane)
        if k=='mushroom': mushroom(cx,cz,rnd.randint(18,40),rnd.randint(11,14),wall,pane)
        if k=='houses':
            for sx in(-1,1):
                for sz in(-1,1): house(cx+sx*9,cz+sz*9,rnd.randint(6,7),rnd.choice(WALLS),rnd.choice(PANES),(0,sz)); box(cx+sx*9,-1,cz+sz*16,cx+sx*9,-1,cz+sz*17,'smooth_stone')
            tree(cx,cz)
        if k=='shop': shop(cx,cz-7,14,6,wall,rnd.choice(['red','blue','green','orange'])); shop(cx,cz+10,11,5,rnd.choice(WALLS),rnd.choice(['yellow','cyan','purple']))
        if k=='park': park(cx,cz,16)
        if k=='parking': parking(cx,cz,16)
        if k in('tower','slab','mushroom'):
            box(cx-1,-1,cz+3,cx+1,-1,cz+16,'smooth_stone') if False else None
            for z in range(cz,cz+17):
                for x in(-1,0,1):
                    if (cx+x,-1,z) not in C: put(cx+x,-1,z,'smooth_stone')
            for sx in(-1,1):
                for sz in(-1,1): tree(cx+sx*15,cz+sz*15)
# ---- the tube road that runs around the middle, over the streets ----
T=12; r0,r1=6+2*G,6+7*G
for v in range(r0-2,r1+3):
    for q in(r0,r1):
        for w in range(-2,3):
            for x,z in((v,q+w),(q+w,v)): put(x,T,z,W if abs(w)==2 else LAMP if w==0 and v%8==0 else LG)
for v in range(r0+3,r1-2):
    for q in(r0,r1):
        for w,h in((-2,1),(2,1),(-2,2),(2,2),(-1,3),(0,3),(1,3)):
            for x,z in((v,q+w),(q+w,v)): put(x,T+h,z,W if v%10==0 else GLASS)
for q in(r0,r1):
    for p in(r0,r1):
        for x in range(-2,3):
            for z in range(-2,3): put(p+x,T+4,q+z,W); [put(p+x,T+h,q+z,W) for h in(1,2,3) if abs(x)==2 and abs(z)==2]
        for h in(1,2,3):
            for w in(-1,0,1):
                put(p+(-2 if p==r0 else 2),T+h,q+w,GLASS); put(p+w,T+h,q+(-2 if q==r0 else 2),GLASS)
    for k in range(2,8):
        for x,z in((q,6+G*k),(6+G*k,q)): box(x,0,z,x,T-1,z,W); [put(x+a,T-1,z+b,W) for a,b in((1,0),(-1,0),(0,1),(0,-1))]
# stairs up to it, by the plaza in the south
sx0,sz0=MID+12,r1+3
for i in range(T+1):
    for w in(0,1): put(sx0+T-i,i,sz0+w,'quartz_stairs[facing=west]'); [put(sx0+T-i,y,sz0+w,W) for y in range(max(0,i-1),i)]
for w in(0,1): put(sx0-1,T,sz0+w,W); put(sx0-2,T,sz0+w,W); put(sx0-1,T-1,sz0+w,W)
for x in(sx0-1,sx0-2):
    for h in(1,2): C.pop((x,T+h,r1+2),0)
# ---- Capsule Corp ----
cx,cz=MID,MID-6; R=36; WALL,H=6,27
box(PL0,0,PL0,PL1,1,PL0,W); box(PL0,0,PL1,PL1,1,PL1,W); box(PL0,0,PL0,PL0,1,PL1,W); box(PL1,0,PL0,PL1,1,PL1,W)
for v in range(PL0,PL1+1):
    for x,z in((v,PL0),(v,PL1),(PL0,v),(PL1,v)): put(x,2,z,'yellow_concrete' if (v-PL0)%12 else LAMP)
for x in range(-4,5):
    for y in(0,1,2): C.pop((cx+x,y,PL1),0)
for s in(-5,5): box(cx+s,0,PL1,cx+s,4,PL1,W); put(cx+s,5,PL1,LAMP)
rad=lambda y:R if y<=WALL else R*math.sqrt(max(0,1-((y-WALL)/H)**2))
def skin(y,a,x,z):
    d=lambda t:abs(math.remainder(a-t,2*math.pi))*R
    if 2<=y<=5:
        for t in range(24):
            e=d(t*math.pi/12)
            if math.hypot(e,(y-3.5)*1.0)<2.1: return GLASS
    if 10<=y<=14:
        for t in range(16):
            if math.hypot(d(t*math.pi/8+math.pi/16)*rad(y)/R,y-12)<2.4 and not(z>0 and abs(x)<20): return GLASS
    if y>=28: return GLASS if (int((a+math.pi)*6)%6 and y<33) else W
    return 'yellow_concrete' if y in(7,) else W if y<7 or y in(16,24) else CREAM
for y in range(0,WALL+H+1): ring(cx,y,cz,rad(y),lambda a,x,z:skin(y,a,x,z),rad(y+1) if y<WALL+H else 0)
inside=lambda x,y,z,e=1.5:math.hypot(x,z)<rad(y)-e
disc(cx,-1,cz,R-1,'smooth_quartz')
for y,f in((7,'birch_planks'),(15,'grass_block')):
    disc(cx,y,cz,rad(y)-1,f if y==7 else 'dirt'); y==15 and disc(cx,15,cz,rad(15)-1,'grass_block'); y==15 and disc(cx,14,cz,rad(14)-1,W)
# the side domes: gravity room in the west, medical room in the east
for s in(-1,1):
    ax=cx+s*46
    dome(ax,0,cz,13,11,lambda i,a,x,z:None if math.hypot(ax+x-cx,z)<rad(i)-.5 else ('red_stained_glass' if s<0 else GLASS) if 3<=i<=4 and int((a+math.pi)*13)%7<4 else 'yellow_concrete' if i==6 else W)
    disc(ax,-1,cz,13,GR if s<0 else 'smooth_quartz',lambda x,z:math.hypot(ax+x-cx,z)>R-1)
    for x in range(30,40):
        for z in range(-2,3):
            put(cx+s*x,-1,cz+z,'yellow_concrete' if abs(z)==2 else 'smooth_quartz')
            for y in range(0,5): put(cx+s*x,y,cz+z,(W if abs(z)==2 or y==4 else AIR)) if x in(34,35,36,37) or (cx+s*x,y,cz+z) in C and abs(z)<2 and y<4 else None
gx=cx-46
for x in range(-11,12):
    for z in range(-11,12):
        if math.hypot(x,z)<11.5 and math.hypot(gx+x-cx,z)>R+2: put(gx+x,-1,cz+z,LAMP if x%5==0 and z%5==0 else 'red_concrete' if 8.5<math.hypot(x,z)<9.6 else GR if (x+z)%2 else LG)
put(gx,0,cz,'iron_block'); put(gx,1,cz,'dbcport:gravity_device')
for d in((2,0),(-2,0),(0,2),(0,-2)): put(gx+d[0],-1,cz+d[1],'redstone_block')
mx=cx+46
for i,(x,z) in enumerate(((-3,-8),(2,-9),(-3,8),(2,9),(7,-6),(7,6))):   # healing tanks
    f=1 if z<0 else -1; box(mx+x-1,0,cz+z-1,mx+x+1,2,cz+z+1,GLASS); box(mx+x-1,3,cz+z-1,mx+x+1,3,cz+z+1,W); put(mx+x,3,cz+z,LAMP)
    for y in(0,1): put(mx+x,y,cz+z,'dbcport:medical_liquid'); put(mx+x,y,cz+z+f,'dbcport:medical_pod_door[facing=%s,open=false]'%('south' if f>0 else 'north'))
    put(mx+x,2,cz+z,'dbcport:medical_liquid')
for x,z in((9,0),(4,0)): put(mx+x,-1,cz+z,LAMP)
box(mx+9,0,cz-1,mx+9,0,cz+1,'quartz_block'); put(mx+9,1,cz,'potted_fern')
# ground floor: a hall like a cross and four rooms
for t in range(6,R):
    for y in range(0,7):
        for a,b in((t,5),(t,-5),(-t,5),(-t,-5),(5,t),(5,-t),(-5,t),(-5,-t)):
            if inside(a,y,b,.9): put(cx+a,y,cz+b,W if y in(0,6) or not 16<=t<=20 or y>3 else AIR)
for x in range(-R,R+1):
    for z in range(-R,R+1):
        if not inside(x,0,z): continue
        hall=abs(x)<5 or abs(z)<5
        if hall: put(cx+x,-1,cz+z,'yellow_concrete' if abs(x)==4 and abs(z)>4 or abs(z)==4 and abs(x)>4 else LG if (x//2+z//2)%2 else 'smooth_quartz')
        else: put(cx+x,-1,cz+z,'light_blue_concrete' if x>0 and z<0 else GR if z<0 else 'oak_planks' if x>0 else 'smooth_stone')
        if x%6==0 and z%6==0 and inside(x,6,z,3): put(cx+x,7,cz+z,LAMP)
        if x%7==3 and z%7==3 and inside(x,14,z,3): put(cx+x,14,cz+z,LAMP)
def P_(x,y,z,b): put(cx+x,y,cz+z,b)
# living room, south-east
for i in range(9,17): P_(i,0,22,'birch_stairs[facing=south]'); P_(i,0,14,'birch_stairs[facing=north]')
box(cx+11,0,cz+17,cx+14,0,cz+19,'quartz_slab[type=top]'); box(cx+10,-1,cz+15,cx+15,-1,cz+21,'red_wool'); box(cx+25,1,cz+12,cx+25,3,cz+17,BK); box(cx+25,0,cz+11,cx+25,0,cz+18,'quartz_block')
for z in range(8,11): P_(10,0,z,'bookshelf'); P_(10,1,z,'bookshelf'); P_(10,2,z,'bookshelf')
P_(28,0,8,'potted_fern'); P_(7,0,28,'potted_fern')
# kitchen, south-west
for i in range(8,18): P_(-i,0,8,'quartz_block' if i%4 else 'furnace[facing=south]'); P_(-i,3,8,W)
P_(-19,0,8,'water_cauldron[level=3]'); P_(-20,0,8,'crafting_table'); box(cx-20,0,cz+15,cx-11,0,cz+17,'birch_slab[type=top]')
for i in range(11,21,2): P_(-i,0,14,'birch_stairs[facing=north]'); P_(-i,0,18,'birch_stairs[facing=south]')
P_(-14,1,16,'cake'); P_(-17,1,16,'potted_fern')
# Bulma's laboratory, north-east: consoles, a big screen, a dragon ball stand
box(cx+9,0,cz-24,cx+20,0,cz-24,LG); box(cx+10,1,cz-25,cx+19,4,cz-25,BK)
for x,y in((12,2),(13,3),(15,3),(16,2),(18,3),(11,3)): P_(x,y,-25,'orange_concrete' if x!=15 else 'lime_concrete')
for i in range(3): box(cx+10+i*6,0,cz-15,cx+12+i*6,0,cz-14,'quartz_block'); P_(11+i*6,1,-15,'light_blue_stained_glass'); P_(11+i*6,0,-13,'birch_stairs[facing=south]')
for z in(-9,-8): P_(28,0,z,'iron_block'); P_(28,1,z,'redstone_lamp'); 
P_(9,0,-8,'brewing_stand'); P_(10,0,-8,'enchanting_table')
# Dr. Brief's workshop, north-west: a hover car on a lift and shelves of capsules
box(cx-20,0,cz-20,cx-14,0,cz-14,LG)
for a in range(-1,2):
    for b in range(-2,3): P_(-17+a,1,-17+b,'yellow_concrete')
    for b in(-1,0,1): P_(-17+a,2,-17+b,'black_stained_glass')
for i in range(8,20): P_(-i,0,-7,'barrel[facing=up]' if i%3 else 'anvil[facing=west]' if i==9 else 'crafting_table'); P_(-i,2,-7,('red','blue','yellow','white')[i%4]+'_concrete') if i%2 else None
# doors: front and back
for s,w in((1,3),(-1,1)):
    for x in range(-w-1,w+2):
        for y in range(0,6 if w>1 else 5):
            for k in range(R-3,R+3):
                q=(cx+x,y,cz+s*k)
                if q in C: C[q]=AIR if abs(x)<=w and y<(5 if w>1 else 4) else M+'yellow_concrete'
for x in range(-5,6):
    for k in range(R,R+5): put(cx+x,6,cz+k,W); abs(x)==5 and k==R+4 and box(cx+x,0,cz+k,cx+x,5,cz+k,'quartz_pillar[axis=y]')
# stairs: up on the east side of the hall, then on the west side
for s,y0,z0 in((1,0,22),(-1,8,22)):
    for i in range(8):
        for x in(3,4):
            P_(s*x,y0+i,z0-i,'quartz_stairs[facing=north]'); [P_(s*x,y,z0-i,W) for y in range(y0,y0+i)]
            if i<7: P_(s*x,y0+7,z0-i,AIR); y0 and P_(s*x,y0+6,z0-i,AIR if i<6 else 'quartz_stairs[facing=north]') 
    for i in range(-1,7): P_(s*2,y0+8,z0-i,'glass_pane'); P_(s*5,y0+8,z0-i,'glass_pane') if y0 else None
    for x in(2,3,4): P_(s*x,y0+8,z0+1,'glass_pane')
# first floor: bedrooms all around a gallery
for x in range(-R,R+1):
    for z in range(-R,R+1):
        for y in range(8,14):
            if inside(x,y,z,.9):
                d=math.hypot(x,z); a=math.atan2(z,x)
                if 15.5<d<16.6 and not(z>14 and abs(x)<7): P_(x,y,z,W if not(y<11 and min(abs(math.remainder(a-t*math.pi/4-math.pi/8,2*math.pi)) for t in range(8))*16<1.3) else AIR)
                elif d>16.5:
                    for t in range(8):
                        if t!=2 and abs(math.remainder(a-t*math.pi/4,2*math.pi))*d<.75: P_(x,y,z,W)
for t in(-3,-2,-1,0,3,4):
    a=t*math.pi/4+math.pi/8; x,z=round(math.cos(a)*25),round(math.sin(a)*25); col=['red','blue','pink','yellow','lime','purple'][t%6]
    P_(x,8,z,col+'_bed[facing=north,part=foot]'); P_(x,8,z-1,col+'_bed[facing=north,part=head]'); P_(x+1,8,z-1,'bookshelf'); P_(x+1,9,z-1,'potted_fern'); P_(x-2,8,z,'chest[facing=south]'); P_(x-3,8,z,'crafting_table')
    for i in(-1,0,1):
        for k in(-1,0,1): P_(x+i-1,7,z+k+2,col+'_wool')
P_(0,8,-6,'potted_fern'); box(cx-2,8,cz-2,cx+2,8,cz+2,'red_carpet')
# top floor: the garden under glass
for x,z,k in((14,-12,'oak'),(-14,-14,'cherry'),(18,8,'palm'),(-19,3,'birch'),(3,-21,'oak'),(-10,20,'cherry')): tree(cx+x,cz+z,k,16)
disc(cx+4,15,cz-5,5,'water'); disc(cx+4,14,cz-5,5,'smooth_sandstone')   # not sand: it would fall into the hall and the pond after it
for i in range(70):
    a,d=rnd.random()*6.3,rnd.uniform(4,24); x,z=round(math.cos(a)*d),round(math.sin(a)*d)
    if C.get((cx+x,15,cz+z))==M+'grass_block' and (cx+x,16,cz+z) not in C: P_(x,16,z,rnd.choice(['poppy','dandelion','blue_orchid','allium','pink_tulip','orange_tulip','short_grass','fern']))
for x,z in((10,0),(-10,-4),(0,12),(-6,-18),(20,-3),(-20,-8),(12,14)):
    if C.get((cx+x,15,cz+z))==M+'grass_block': C[(cx+x,15,cz+z)]=M+LAMP; C.pop((cx+x,16,cz+z),0)
# the letters, laid on the round front
FONT={'C':'0111 1000 1000 1000 0111','A':'0110 1001 1111 1001 1001','P':'1110 1001 1110 1000 1000','S':'0111 1000 0110 0001 1110','U':'1001 1001 1001 1001 0110','L':'1000 1000 1000 1000 1111','E':'1111 1000 1110 1000 1111','O':'0110 1001 1001 1001 0110','R':'1110 1001 1110 1010 1001','.':'0 0 0 0 1'}
def write(t,y):
    w=sum(len(FONT[c].split()[0])+1 for c in t)-1; u=-(w//2)
    for c in t:
        g=FONT[c].split()
        for r,row in enumerate(g):
            for i,v in enumerate(row):
                if v=='1':
                    x,yy=u+i,y-r; z=int(math.sqrt(max(0,(rad(yy)+.3)**2-x*x)))
                    for k in(z,z-1): put(cx+x,yy,cz+k,BK)
        u+=len(g[0])+1
write('CAPSULE',21); write('CORP.',15)
for i in range(1,9): put(cx,WALL+H+i,cz,W if i<8 else 'red_concrete')
# ---- the garden ----
for z in range(cz+R,PL1+4):
    for x in range(-4,5): put(cx+x,-1,z,'yellow_concrete' if abs(x)==4 else 'smooth_quartz')
fz=cz+R+13; disc(cx,-1,fz,9,'smooth_quartz'); fountain(cx,fz,5)
for x in range(-60,61):
    for w in(-1,0,1):
        if (cx+x,-1,cz-R-6+w) not in C: put(cx+x,-1,cz-R-6+w,'smooth_sandstone')
for z in range(-R-6,-R+2): box(cx-1,-1,cz+z,cx+1,-1,cz+z,'smooth_sandstone')
px,pz=cx+40,cz+42   # pool
box(px-14,-1,pz-8,px+14,-1,pz+8,'smooth_quartz'); box(px-11,-4,pz-5,px+11,-4,pz+5,'light_blue_concrete'); box(px-11,-3,pz-5,px+11,-1,pz+5,'water')
for a in(-12,12): box(px+a,-4,pz-6,px+a,-1,pz+6,'smooth_quartz')
for b in(-6,6): box(px-12,-4,pz+b,px+12,-1,pz+b,'smooth_quartz')
for x,z in((-6,0),(0,0),(6,0)): put(px+x,-4,pz+z,LAMP)
for x in(-9,-5,5,9): put(px+x,0,pz-7,'birch_stairs[facing=north]'); put(px+x+1,0,pz-7,'birch_fence') ; put(px+x+1,1,pz-7,'birch_fence'); [put(px+x+1+a,2,pz-7+b,rnd.choice(['red_wool','white_wool'])) for a in(-1,0,1) for b in(-1,0,1)]
# the round training ship on its legs, with a gravity machine of its own
qx,qz=cx-42,cz+42; Q=9; cy=12
for y in range(-Q,Q+1):
    r=math.sqrt(max(0,Q*Q-y*y)); nxt=math.sqrt(max(0,Q*Q-(abs(y)+1)**2)) if abs(y)<Q else 0
    ring(qx,cy+y,qz,r,lambda a,x,z:'red_stained_glass' if abs(y-1)<=1 and int((a+math.pi)*Q)%9<3 and not(z>0 and abs(x)<4) else 'light_gray_concrete' if y in(-3,4) else W,nxt)
disc(qx,cy-4,qz,7.6,LG); lights(qx,cy-4,qz,8,4); put(qx,cy-3,qz,'iron_block'); put(qx,cy-2,qz,'dbcport:gravity_device'); disc(qx,-1,qz,11,LG); ring(qx,-1,qz,11,lambda a,x,z:'yellow_concrete')
for a,b in((7,7),(-7,7),(7,-7),(-7,-7)):
    for i in range(8): put(qx+a*(1-i*.045),i,qz+b*(1-i*.045),LG)
    for x in(-1,0,1):
        for z in(-1,0,1): put(qx+a+x,0,qz+b+z,GR)
for x in(-1,0,1):
    for y in range(cy-3,cy+1): [C.__setitem__((qx+x,y,qz+k),AIR) for k in range(Q-2,Q+2) if (qx+x,y,qz+k) in C]
    for i in range(cy-3): put(qx+x,i,qz+Q+cy-4-i,'quartz_stairs[facing=north]'); [put(qx+x,y,qz+Q+cy-4-i,LG) for y in range(max(0,i-1),i)]
    put(qx+x,cy-4,qz+Q-1,LG)
for x,z in((-60,-58),(-48,-60),(-30,-58),(30,-58),(46,-60),(60,-56),(-60,-34),(60,-34),(-61,20),(61,20),(-20,58),(20,58),(-61,61),(61,61),(-14,52),(14,52)): tree(cx+x,min(PL1-3,max(PL0+3,cz+z)))
for x,z in((-10,44),(10,44),(-10,60),(10,60),(-30,-46),(30,-46),(-55,-20),(55,-20),(-24,40),(24,40),(-60,40),(60,56)): lamp(cx+x,cz+z)
car(cx+16,cz+66-6,'x','yellow'); car(cx-18,cz-52,'x','white')
for i in range(260):
    x,z=rnd.randint(PL0+2,PL1-2),rnd.randint(PL0+2,PL1-2)
    if (x,-1,z) not in C and (x,0,z) not in C: put(x,0,z,rnd.choice(['poppy','dandelion','short_grass','short_grass','oxeye_daisy','cornflower']))
# ---- write ----
C={k:v for k,v in C.items() if 0<=k[0]<=L and 0<=k[2]<=L}
solid=lambda k:C.get(k,AIR if k[1]>=0 else 'ground')!=AIR
for k,v in list(C.items()):   # nothing that needs ground hangs in the air
    if v[10:].split('[')[0] in('poppy','dandelion','azure_bluet','oxeye_daisy','pink_tulip','short_grass','cornflower','blue_orchid','allium','orange_tulip','fern') and C.get((k[0],k[1]-1,k[2]),M+'grass_block')!=M+'grass_block': del C[k]
if __name__=='__main__':
    pal=sorted(set(C.values())); ix={t:i for i,t in enumerate(pal)}; e=lambda s:struct.pack('>h',len(s.encode()))+s.encode()
    body=b''.join(struct.pack('>hhhh',*k,ix[t]) for k,t in sorted(C.items(),key=lambda q:(q[0][1],q[0][0],q[0][2])))
    f=gzip.GzipFile(F,'wb',mtime=0); f.write(struct.pack('>h',len(pal))+b''.join(map(e,pal))+struct.pack('>h',1)+e('west_city')+struct.pack('>i',len(C))+body); f.close()
    print(len(C),'blocks',len(pal),'states',os.path.getsize(F)//1024,'KB; size',L+1,'height',max(k[1] for k in C),kinds)

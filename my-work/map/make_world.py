"""Designs the land of the "Dragon Block C" world type: python tools/make_world.py [PREVIEW.png]
One drawing for both games. Writes dbcport/world/map.gz (read by WorldMap.java): a point every 4 blocks with height, land kind, wildness and how much the drawing counts
(255 inside, falling to 0 at the edge, where Minecraft's own land goes on). North is up, x grows to the east. The places are where the Bedrock version has them."""
import sys,gzip,struct,json,os,math
import numpy as np
from PIL import Image,ImageDraw
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SC=20; STEP=20; HALF=23040; N=2*HALF//STEP+1   # the places are laid out on a sheet of 1152 each way, drawn twenty times as large
c=np.arange(N)*STEP-HALF; X,Z=np.meshgrid(c.astype(float),c.astype(float)); U,Q=X/SC,Z/SC   # rows are z; X, Z blocks, U, Q the sheet
def noise(size,seed,oct=4,gain=.5):
    """Smooth random hills; size in blocks."""
    out=np.zeros((N,N)); a=1.; t=0.
    for o in range(oct):
        s=size/2**o
        if s<2.5*STEP: break
        n=int(2*HALF/s)+4; g=np.random.default_rng(seed*101+o).random((n,n)); fx=(X+HALF)/s; fz=(Z+HALF)/s; ix=fx.astype(int); iz=fz.astype(int); u=fx-ix; v=fz-iz; u=u*u*u*(u*(u*6-15)+10); v=v*v*v*(v*(v*6-15)+10)
        out+=a*((g[iz,ix]*(1-u)+g[iz,ix+1]*u)*(1-v)+(g[iz+1,ix]*(1-u)+g[iz+1,ix+1]*u)*v); t+=a; a*=gain
    return out/t*2-1
def smooth(a,b,x): q=np.clip((x-a)/(b-a),0,1); return q*q*(3-2*q)
def blob(x,z,rx,rz=None,soft=.45,wob=.35,seed=1): rz=rz or rx; d=np.hypot((U-x)/rx,(Q-z)/rz)+W[seed%3]*wob; return 1-smooth(1-soft,1+soft,d)
def ridge(size,seed): return np.clip(1-np.abs(noise(size,seed,5,.5))*2.1,0,1)
BU=X/SC+noise(2300,31,6)*24; BQ=Z/SC+noise(2300,32,6)*24   # the sheet, bent, so that rivers wind
def path(pts):
    d=np.full((N,N),1e9); U,Q=BU,BQ
    for (ax,az),(bx,bz) in zip(pts,pts[1:]):
        dx,dz=bx-ax,bz-az; t=np.clip(((U-ax)*dx+(Q-az)*dz)/(dx*dx+dz*dz),0,1); d=np.minimum(d,np.hypot(U-ax-t*dx,Q-az-t*dz))
    return d*SC
W=[noise(5000,1,8,.55),noise(3750,2,8,.55),noise(5750,3,8,.55)]
KINDS=['deep_ocean','ocean','warm_ocean','beach','plains','sunflower_plains','flower_forest','forest','birch_forest','old_growth_birch_forest','meadow','cherry_grove','stony_peaks','jagged_peaks','frozen_peaks','snowy_slopes','grove','snowy_plains','ice_spikes','snowy_taiga','taiga','old_growth_pine_taiga','old_growth_spruce_taiga','windswept_hills','windswept_forest','badlands','wooded_badlands','eroded_badlands','desert','savanna','savanna_plateau','windswept_savanna','jungle','bamboo_jungle','sparse_jungle','dark_forest','pale_garden','swamp','mangrove_swamp','mushroom_fields','river','frozen_river','stony_shore','snowy_beach','lukewarm_ocean','cold_ocean','frozen_ocean','deep_lukewarm_ocean','deep_cold_ocean']
K={k:i for i,k in enumerate(KINDS)}
# ---- the coast: one great island, with Master Roshi's sea cut into its north-west ----
r=np.hypot(U/1.04,Q)/860+W[0]*.10+noise(1500,9,6)*.03
land=1-smooth(.92,1.03,r); bay=np.maximum.reduce([blob(-430,-330,215,190,.25,.12,1),blob(-640,-470,230,200,.3,.2,2),blob(-840,-600,300,240,.3,.2,0)]); land=np.maximum(land,blob(-790,-205,150,130,.25,.15,1)); land*=1-smooth(.3,.7,bay)
n1,n2,n3=noise(1100,4,6),noise(300,5,4),noise(600,6,4); h=30+land*38+land*(n1*9+n2*4); wild=np.zeros((N,N))
hills=smooth(.15,.55,noise(2400,7,6))*land; h+=hills*(10+ridge(500,8)*26)                                   # rolling hills between the lands
def raise_(mask,top,rough,size,seed,w):
    global h,wild
    h=h+smooth(.05,.95,mask)*land*(top*(1-rough)+top*rough*(ridge(size,seed)*.65+ridge(size/2.7,seed+40)*.35)); wild=np.maximum(wild,mask*w)
# ---- the lands ----
paozu=np.maximum(blob(-520,210,230,250,.5,.25,0),blob(-330,390,170,130,.5,.25,1)); raise_(paozu,162,.8,1250,11,.9)   # Mount Paozu, west of Goku's house
snow=np.maximum(blob(60,-640,330,190,.45,.25,2),blob(330,-590,180,150,.5,.25,1)); raise_(snow,178,.8,1350,12,1.)       # Yunzabit Heights in the north
cold=blob(60,-560,560,290,.35,.25,2); waste=blob(470,-270,300,240,.3,.25,1); desert=blob(690,120,270,260,.3,.3,0); jungle=blob(-430,640,270,200,.35,.3,2); savanna=blob(470,560,240,190,.35,.35,0)
karin=blob(77,30,190,170,.35,.3,1); darkw=blob(-560,-70,170,130,.3,.3,1); marsh=blob(250,250,90,75,.4,.4,2)*0+blob(60,790,120,90,.4,.4,2); pines=blob(-150,-330,170,120,.35,.35,0)
m=noise(640,21,5); mesa=smooth(.06,.13,m)*24+smooth(.24,.30,m)*22+smooth(.42,.47,m)*18; m2=noise(170,22,3); mesa=np.maximum(mesa,smooth(.44,.52,m2)*52); h+=smooth(.35,.8,waste)*land*mesa; wild=np.maximum(wild,waste*.12)   # the rocky wasteland: flat-topped mesas and pillars
h+=desert*land*(np.abs(np.sin(X/75+Z/140+W[1]*9))*7); h+=jungle*land*np.clip(noise(240,23,4),0,1)*46; h+=savanna*land*smooth(.25,.4,noise(500,24,3))*34; h=h*(1-marsh*land)+(63.2+n2*2.2)*marsh*land
# ---- water inside the land ----
def lake(x,z,a,b,deep,seed=0):
    global h
    q=smooth(.2,.8,blob(x,z,a,b,.3,.3,seed)); h=h*(1-q)+(62-deep)*q
lake(-150,-130,95,70,16,1); lake(190,470,85,60,13,2); lake(-70,350,45,36,10,0); lake(330,-60,55,40,12,1); lake(-620,60,26,20,9,2); lake(600,430,40,30,9,0); lake(120,-330,45,30,9,1); lake(-250,560,34,28,8,2)
d=np.minimum.reduce([path([(-430,300),(-330,215),(-255,195),(-225,60),(-150,-90)]),path([(-150,-150),(-215,-235),(-330,-300)]),path([(-70,350),(-125,235),(-255,195)]),path([(-70,360),(-20,520),(-90,690),(-60,900)]),path([(190,470),(110,400),(-60,350)]),path([(330,-60),(215,-70),(60,-150),(-120,-130)]),path([(120,-330),(60,-230),(-120,-150)]),path([(120,-330),(200,-470),(130,-600)]),path([(190,470),(330,480),(600,430),(820,420)]),path([(-250,560),(-330,660),(-420,860)]),path([(-250,560),(-150,480),(-70,360)])])
river=(1-smooth(30,72,d))*(1-smooth(.35,.8,bay)); valley=1-smooth(66,500,d)
h=np.where(h>66,66+(h-66)*(1-valley*.93),h); h=np.where(h>57,h*(1-river)+np.minimum(h,56)*river,h)
# ---- level ground for the buildings: middle x, z in blocks, half size, height of the ground, width of the slope ----
SITES={'korin':(77,42,62,64,110),'goku_house':(-3910,2500,34,68,110),'cell_arena':(6110,6110,62,68,200),'babidi_ship':(8470,-5090,48,74,130),'spawn':(42,190,26,67,90),'west_city':(-15600,-4100,256,68,420)}
for n,(x,z,s,y,e) in SITES.items():
    q=1-smooth(0,e,np.maximum(np.maximum(np.abs(X-x)-s,np.abs(Z-z)-s),0)); h=h*(1-q)+y*q; wild*=1-q
q=1-smooth(90,330,np.hypot(X+8260,Z+5865)); h=np.minimum(h,h*(1-q)+42*q)   # deep water around Kame House
def isle(x,z,a,b,top,seed): 
    global h
    q=blob(x,z,a,b,.35,.45,seed); h=np.maximum(h,30+q*(37+(top-67)*smooth(.6,1,q)*(.4+.6*ridge(300,seed+60)))); return q
papaya=isle(760,-800,105,85,74,1); shroom=isle(-900,560,60,46,80,2); south=isle(560,900,90,50,86,0); west=isle(-960,-120,48,60,90,1)
for i,(x,z,a) in enumerate([(-760,-330,34),(-330,-590,30),(-560,-520,22),(-700,-640,40),(-480,-430,14),(-860,-760,36),(-900,-430,26),(960,380,40),(1010,120,30),(-1040,300,34),(-1020,-560,30),(700,1000,34),(60,1030,36),(-420,1020,28),(480,-1000,36),(120,-1000,30),(-560,-1010,34),(1040,-520,26),(980,-260,34),(300,960,30),(-600,930,38),(-250,-900,40),(930,760,52),(-960,860,60)]): isle(x,z,a,a*.8,72+i%4*5,i%3)
h=np.where((desert>.4)&(land>.97)&(river<.01),np.maximum(h,67),h); h=np.clip(h+noise(64,61,1)*smooth(62,70,h)*1.2,18,248)
for n in SITES:
    x,z,s,y,e=SITES[n]; h=np.where((np.abs(X-x)<=s)&(np.abs(Z-z)<=s),y,h)
# ---- what grows where ----
g=noise(1700,41,6,.55); f=noise(1300,42,6,.55); t=noise(2100,43,6,.55); k=np.full((N,N),K['plains'])
def on(mask,*rules):
    for cond,kind in rules: k[mask&cond]=K[kind]
A=np.ones((N,N),bool)
on(A,(g>.12,'forest'),(g>.36,'birch_forest'),(g>.52,'old_growth_birch_forest'),(g<-.34,'sunflower_plains'),((f>.34)&(g<.12),'flower_forest'),((t>.42)&(g>0),'dark_forest'),((hills>.55)&(h>92),'windswept_hills'),((hills>.55)&(h>92)&(f>.1),'windswept_forest'),((t<-.45)&(g<.1),'meadow'))
on(karin>.5,(A,'forest'),(f<-.12,'flower_forest'),(g>.3,'birch_forest')); on(darkw>.5,(A,'dark_forest'),(t>.33,'pale_garden')); on(pines>.45,(A,'old_growth_pine_taiga'),(f>.05,'taiga'))
on(savanna>.5,(A,'savanna'),(h>88,'savanna_plateau'),((h>88)&(f>.2),'windswept_savanna')); on(jungle>.18,(A,'sparse_jungle')); on(jungle>.5,(A,'jungle'),(f>.18,'bamboo_jungle')); on(marsh>.45,(A,'swamp'),(f>.05,'mangrove_swamp'))
on(paozu>.25,(A,'meadow'),((h>98)&(f>-.08),'cherry_grove'),((h>98)&(f<-.3),'windswept_forest'),(h>150,'stony_peaks'),(h>196,'jagged_peaks'))
on(cold>.18,(A,'taiga'),(f>.2,'old_growth_spruce_taiga')); on(cold>.5,(A,'snowy_plains'),(f>.02,'snowy_taiga'),((f<-.42)&(h<96),'ice_spikes'),((h>108)&(f>.1),'grove'),((h>108)&(f<=.1),'snowy_slopes'),(h>160,'jagged_peaks'),((h>160)&(g>.1),'frozen_peaks'))
on(desert>.5,(A,'desert')); on(waste>.45,(A,'badlands'),((h>104)&(g>0),'wooded_badlands'),((m2>.34)&(g<.1),'eroded_badlands')); on(papaya>.2,(A,'sparse_jungle')); on(shroom>.2,(A,'mushroom_fields')); on(south>.2,(A,'savanna')); on(west>.2,(A,'cherry_grove'))
def box(n,kind,more):   # no villages grow on sunflower plains
    x,z,s,_,_=SITES[n]; k[np.hypot(X-x,Z-z)+n2*60<s*1.4+more]=K[kind]
box('cell_arena','sunflower_plains',130); box('goku_house','sunflower_plains',90); box('spawn','sunflower_plains',40); box('west_city','sunflower_plains',160)
low=h<62.4; inland=low&(land>.8)&(bay<.3); sea=low&~inland; ZS=Z+W[1]*4500+n1*500; k[inland]=K['river']; k[inland&(cold>.5)]=K['frozen_river']; deep=h<44
on(sea,(A,'ocean'),(deep,'deep_ocean'),(ZS>5500,'lukewarm_ocean'),((ZS>5500)&deep,'deep_lukewarm_ocean'),(ZS<-11500,'cold_ocean'),((ZS<-11500)&deep,'deep_cold_ocean'),((cold>.12)&(ZS<-11500),'frozen_ocean'),(bay>.2,'warm_ocean'))
def near(a,n):
    b=a.copy()
    for _ in range(n): c_=b.copy(); c_[1:]|=b[:-1]; c_[:-1]|=b[1:]; c_[:,1:]|=b[:,:-1]; c_[:,:-1]|=b[:,1:]; b=c_
    return b
shore=(~low)&near(sea,3)&(shroom<=.2); on(shore,(h<67.5,'beach'),((h<67.5)&(cold>.5),'snowy_beach'),(h>=67.5,'stony_shore'))
edge=np.maximum(np.hypot(X,Z)*.92,np.maximum(np.abs(X),np.abs(Z)))+np.clip(noise(1500,71,5),-.6,.6)*400; w=1-smooth(21700,22050,edge); full=(w*255).round().astype(np.uint8)
raw=struct.pack('>4h',N,STEP,-HALF,len(KINDS))+b''.join(struct.pack('>h',len(q))+q.encode() for q in KINDS)+(h*64).round().astype('>i2').tobytes()+k.astype(np.uint8).tobytes()+(np.clip(wild,0,1)*255).astype(np.uint8).tobytes()+full.tobytes()
o=R+'/src/main/resources/dbcport/world'; os.makedirs(o,exist_ok=True); open(o+'/map.gz','wb').write(gzip.compress(raw,9,mtime=0))
print(N,'points a side',os.path.getsize(o+'/map.gz')//1024,'KB; land',round(float((h>62.5).mean()),2),'highest',round(float(h.max())),{q:int((k==i).sum()) for i,q in enumerate(KINDS)})
if len(sys.argv)>1:
    C=dict(deep_ocean='1b3f7a',ocean='2a5ca8',warm_ocean='3fb6c9',lukewarm_ocean='3586bd',deep_lukewarm_ocean='22548f',cold_ocean='2f5a96',deep_cold_ocean='1f3f72',frozen_ocean='a9c6e2',beach='e9dca0',plains='8dc255',sunflower_plains='b5cf4b',flower_forest='8fc27a',forest='4f9440',birch_forest='74ad5c',old_growth_birch_forest='5f9c55',meadow='79c98a',cherry_grove='f0a8c8',stony_peaks='a5a29a',jagged_peaks='f4f8fc',frozen_peaks='d5e6f5',snowy_slopes='dfeaf2',grove='b9d0cc',snowy_plains='eef4f7',ice_spikes='bfe3f7',snowy_taiga='a9c4bd',taiga='4e8068',old_growth_pine_taiga='5d7a4c',old_growth_spruce_taiga='44704f',windswept_hills='8a9a80',windswept_forest='64855f',badlands='c8632d',wooded_badlands='9c6b35',eroded_badlands='e08443',desert='ecd38a',savanna='b7ab52',savanna_plateau='a39a50',windswept_savanna='c4b56a',jungle='2f8f1f',bamboo_jungle='5cae22',sparse_jungle='6aa83a',dark_forest='2f5a26',pale_garden='b4b9ae',swamp='5a6b3a',mangrove_swamp='4a7046',mushroom_fields='9a6f8f',river='3f7fd0',stony_shore='8d8d88',snowy_beach='f3efdc',frozen_river='9fc4ea'); pal=np.array([[int(C[q][i:i+2],16) for i in(0,2,4)] for q in KINDS],float); im=pal[k]; gx=np.gradient(h,axis=1); gz=np.gradient(h,axis=0); sh=np.clip(1+(-gx-gz)*.045,.5,1.4); sh=np.where(low,1,sh); im=np.clip(im*sh[...,None],0,255).astype(np.uint8)
    KP=1; p=Image.fromarray(im).resize((N*KP,N*KP),Image.LANCZOS); dr=ImageDraw.Draw(p)
    from PIL import ImageFont
    ft=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',30)
    for t,x,z in[("Kami's Lookout and Korin Tower",77,42),("Goku's House",-3910,2500),("Cell Arena",6110,6110),("Babidi's Ship",8470,-5090),("Kame House",-8260,-5865),("Start",42,190),("West City and Capsule Corp",-15600,-4100)]:
        a,b=(x+HALF)/STEP*KP,(z+HALF)/STEP*KP; dr.ellipse((a-9,b-9,a+9,b+9),fill='#e02020',outline='white',width=3); dr.text((a+14,b-17),t,font=ft,fill='white',stroke_width=4,stroke_fill='black')
    for t,x,z in[("Mount Paozu",-12500,4250),("Yunzabit Heights",-1250,-13500),("Wasteland",9000,-7500),("Diablo Desert",12500,2250),("Papaya Island",13500,-17500),("Jungle",-9750,12500),("Village plains",1250,11500),("Savanna",8750,11250),("Roshi's Sea",-16500,-10500),("Dark forest",-13000,-1500),("Mushroom island",-19750,10100),("Swamp",300,16150)]:
        dr.text(((x+HALF)/STEP*KP,(z+HALF)/STEP*KP),t,font=ft,fill='#ffe9a0',stroke_width=4,stroke_fill='#222')
    p.save(sys.argv[1])
# ---- the world type: Minecraft's own land rules, with the three numbers that shape it taken from the drawing ----
import zipfile,glob,re
J=[p for p in glob.glob(os.path.expanduser('~/.gradle/caches/fabric-loom/minecraftMaven/net/minecraft/minecraft-merged-deobf/*/*.jar')) if 'sources' not in p]; V=re.search(r'minecraft_version=(\S+)',open(R+'/gradle.properties').read())[1]; Zp=zipfile.ZipFile(next(p for p in J if '/%s/'%V in p.replace(os.sep,'/'))); G='data/minecraft/worldgen/'
D={q[len(G+'density_function/'):-5]:json.loads(Zp.read(q)) for q in Zp.namelist() if q.startswith(G+'density_function/') and q.endswith('.json')}
def names(o): return {o[10:]} if isinstance(o,str) and o.startswith('minecraft:') else set().union(*map(names,o.values())) if isinstance(o,dict) else set().union(set(),*map(names,o)) if isinstance(o,list) else set()
DRAWN={'overworld/offset':'offset','overworld/factor':'factor','overworld/jaggedness':'jagged'}; own=set(DRAWN)
while True:
    more={q for q,o in D.items() if q.startswith('overworld/') and q not in own and names(o)&own}
    if not more: break
    own|=more
def mine(o):
    if isinstance(o,str) and o[:10]=='minecraft:' and o[10:] in own: return 'dbcport:dragon_world/'+o[10+len('overworld/'):]
    return {k_:mine(v) for k_,v in o.items()} if isinstance(o,dict) else [mine(v) for v in o] if isinstance(o,list) else o
def put(p,o): p=R+'/src/main/resources/data/'+p+'.json'; os.makedirs(os.path.dirname(p),exist_ok=True); json.dump(o,open(p,'w',newline='\n'),indent=1)
for q in own: put('dbcport/worldgen/density_function/dragon_world/'+q[len('overworld/'):],{'type':'minecraft:cache','input':{'type':'dbcport:map','what':DRAWN[q],'outside':'minecraft:'+q}} if q in DRAWN else mine(D[q]))
put('dbcport/worldgen/noise_settings/dragon_world',mine(json.loads(Zp.read(G+'noise_settings/overworld.json'))))
P=json.loads(Zp.read(G+'world_preset/normal.json')); g_=P['dimensions']['minecraft:overworld']['generator']; g_['settings']='dbcport:dragon_world'; g_['biome_source']={'type':'dbcport:map','lands':['minecraft:'+q for q in KINDS],'outside':g_['biome_source']}
put('dbcport/worldgen/world_preset/dragon_world',P); put('minecraft/tags/worldgen/world_preset/normal',{'values':['dbcport:dragon_world']})
print('own rules',sorted(own))

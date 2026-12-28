"""Draws a building of buildings.gz from any side, and checks that a material hangs together. Usage: preview_building.py out.png NAME yaw,yaw.. [pitch] [block for the check]"""
import gzip,struct,sys,os,math,collections
import numpy as np
from PIL import Image
raw=gzip.open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../src/main/resources/dbcport/buildings.gz')).read(); pos=0
def sh():
    global pos; v=struct.unpack_from('>h',raw,pos)[0]; pos+=2; return v
def st():
    global pos; n=sh(); s=raw[pos:pos+n].decode(); pos+=n; return s
pal=[st() for _ in range(sh())]; C={}
for _ in range(sh()):
    n=st(); c=struct.unpack_from('>i',raw,pos)[0]; pos+=4
    if n==sys.argv[2]: a=np.frombuffer(raw,'>i2',c*4,pos).reshape(-1,4); C={tuple(int(v) for v in r[:3]):pal[r[3]] for r in a}
    pos+=8*c
COL=[('prismarine',(99,170,165)),('dirt',(95,85,105)),('blue_terracotta',(74,60,91)),('gray_terracotta',(58,42,36)),('purple_terracotta',(118,70,86)),('magenta_terracotta',(149,88,108)),('obsidian',(20,15,32)),('purple_wool',(122,42,172)),('blue_wool',(53,57,157)),('cyan',(21,137,145)),('amethyst',(133,97,191)),('pink_terra',(161,78,78)),('smooth_sandstone',(224,214,170)),('namek_grass',(70,170,160)),('nylium',(45,120,110)),('namek_dirt',(95,85,105)),('purple_concrete',(100,40,150)),('purple_terra',(82,48,92)),('light_gray',(150,150,150)),('gray_concrete',(60,62,68)),('stripped_pale_oak',(228,220,214)),('pale_oak',(105,95,95)),('white_concrete',(215,220,222)),('wart_block',(30,132,127)),('warped_stem',(50,100,100)),('quartz',(240,236,230)),('water',(50,90,200)),('orange_terra',(162,84,38)),('orange',(224,110,30)),('shroom',(250,165,90)),('purpur',(170,125,170)),('glow',(255,220,130)),('glass',(170,120,200)),('smooth_stone',(165,165,168)),('azalea',(90,130,50))]
col=lambda t:next((c for k,c in COL if k in t),(200,170,120))
if len(sys.argv)>5:
    W={k for k,v in C.items() if k[1]>=130 and any(q in v for q in sys.argv[5].split(','))}; sizes=[]
    while W:
        q=[W.pop()]; n=1
        while q:
            x,y,z=q.pop()
            for d in((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)):
                k=(x+d[0],y+d[1],z+d[2])
                if k in W: W.remove(k); q.append(k); n+=1
        sizes.append(n)
    print('separate pieces of',sys.argv[5],':',len(sizes),sorted(sizes)[::-1][:12])
S=900; pitch=math.radians(float(sys.argv[4]) if len(sys.argv)>4 else 20); out=[]; mid=np.array([float(v) for v in os.environ.get('MID','0,132,0').split(',')])
P=[];K=[];N=[]
for (x,y,z),t in C.items():
    for n in((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)):
        if (x+n[0],y+n[1],z+n[2]) not in C:
            for u in(-.33,0,.33):
                for v in(-.33,0,.33):
                    o=[x+.5+n[0]*.5,y+.5+n[1]*.5,z+.5+n[2]*.5]; ax=[i for i in range(3) if n[i]==0]; o[ax[0]]+=u; o[ax[1]]+=v; P.append(o); K.append(col(t)); N.append(n)
P=np.array(P)-mid; K=np.array(K,float); N=np.array(N,float); sh_=.72+.28*N[:,1]-.12*np.abs(N[:,0]); K=K*np.clip(sh_,.45,1)[:,None]
for yaw in sys.argv[3].split(','):
    a=math.radians(float(yaw)); X=P[:,0]*math.cos(a)+P[:,2]*math.sin(a); Z=-P[:,0]*math.sin(a)+P[:,2]*math.cos(a); Y=P[:,1]*math.cos(pitch)-Z*math.sin(pitch); D=Z*math.cos(pitch)+P[:,1]*math.sin(pitch)
    s=float(os.environ.get('SCALE','5.2')); u=(X*s+S/2).astype(int); v=(S/2-Y*s).astype(int); im=np.zeros((S,S,3),np.uint8)+np.array([222,120,110],np.uint8); o=np.argsort(D); 
    for du in(0,1):
        for dv in(0,1): pass
    zb=np.full((S,S),-1e9)
    for du in(0,1):
        for dv in(0,1):
            uu,vv=u+du,v+dv; ok=(uu>=0)&(uu<S)&(vv>=0)&(vv<S); np.maximum.at(zb,(vv[ok],uu[ok]),D[ok])
    for du in(0,1):
        for dv in(0,1):
            uu,vv=u+du,v+dv; ok=(uu>=0)&(uu<S)&(vv>=0)&(vv<S); q=ok.copy(); q[ok]=D[ok]>=zb[vv[ok],uu[ok]]-1e-6; im[vv[q],uu[q]]=K[q]
    out.append(Image.fromarray(im))
o=Image.new('RGB',(S*len(out),S)); [o.paste(i,(k*S,0)) for k,i in enumerate(out)]; o.save(sys.argv[1])

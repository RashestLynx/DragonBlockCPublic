"""A picture of a building without the game: view_blocks.py FILE.gz OUT.png EYE_X,Y,Z LOOK_X,Y,Z [fov] [WIDTHxHEIGHT]  Rays through the blocks, with sun and shadow."""
import gzip,struct,sys,math,numpy as np
from PIL import Image
raw=gzip.open(sys.argv[1]).read(); pos=0
def sh():
    global pos; v=struct.unpack_from('>h',raw,pos)[0]; pos+=2; return v
def st():
    global pos; n=sh(); s=raw[pos:pos+n].decode(); pos+=n; return s
pal=[st() for _ in range(sh())]; sh(); st(); c=struct.unpack_from('>i',raw,pos)[0]; a=np.frombuffer(raw,'>i2',c*4,pos+4).reshape(-1,4).astype(int)
DY={'white':(207,213,214),'light_gray':(125,125,115),'gray':(55,58,62),'black':(12,14,18),'yellow':(240,175,21),'orange':(224,97,1),'light_blue':(36,137,199),'pink':(214,101,143),'lime':(94,169,24),'red':(142,33,33),'cyan':(21,119,136),'blue':(45,47,143),'purple':(100,32,156),'green':(73,91,36)}
TER={'white':(210,178,161),'light_blue':(113,109,138),'yellow':(186,133,35),'pink':(162,78,79)}
def col(t):
    n=t.split(':')[1].split('[')[0]
    for k in sorted(DY,key=len,reverse=True):
        if n.startswith(k+'_'): return TER.get(k,DY[k]) if 'terracotta' in n else tuple(min(255,int(v*.6+90)) for v in DY[k]) if 'glass' in n else DY[k]
    for k,v in(('water',(60,110,220)),('cherry_leaves',(235,170,205)),('birch_leaves',(110,150,75)),('leaves',(70,130,45)),('log',(100,78,48)),('grass_block',(105,165,70)),('dirt',(134,96,67)),('sea_lantern',(225,240,232)),('sandstone',(224,214,170)),('sand',(219,207,163)),('quartz',(236,232,226)),('smooth_stone',(160,160,160)),('birch',(196,179,123)),('oak',(162,130,78)),('bookshelf',(120,90,55)),('barrel',(120,90,55)),('ladder',(150,120,70)),('gravity',(200,60,60)),('medical_liquid',(90,230,160)),('medical_pod',(120,140,150)),('iron',(220,220,220)),('redstone',(170,25,10)),('glass',(200,225,230)),('grass',(105,165,70)),('fern',(105,165,70)),('poppy',(220,40,40)),('dandelion',(250,220,60)),('tulip',(235,140,180)),('cornflower',(80,110,230))):
        if k in n: return v
    return (180,170,160)
CO=np.array([(105,165,70),(0,0,0)]+[col(t) for t in pal],float); LIT=np.array([False,False]+['sea_lantern' in t or 'medical_liquid' in t for t in pal])
D=int(a[:,0].max())+61; O=30; HI=int(a[:,1].max())+3; V=np.full((D,HI+6,D),-1,np.int16); V[:,:5,:]=0; idx=a[:,3]+2; air=np.array([t.endswith(':air') for t in pal]); idx=np.where(air[a[:,3]],-1,idx); V[a[:,0]+O,a[:,1]+5,a[:,2]+O]=idx
w,h=map(int,(sys.argv[6] if len(sys.argv)>6 else '1100x700').split('x')); fov=math.radians(float(sys.argv[5]) if len(sys.argv)>5 else 70); e=np.array([float(v) for v in sys.argv[3].split(',')])+[O,5,O]; l=np.array([float(v) for v in sys.argv[4].split(',')])+[O,5,O]
f=l-e; f/=np.linalg.norm(f); r=np.cross(f,[0,1,0]); r/=np.linalg.norm(r); u=np.cross(r,f); X,Y=np.meshgrid((np.arange(w)+.5)/w*2-1,1-(np.arange(h)+.5)/h*2); t=math.tan(fov/2); d=(f+X[...,None]*r*t+Y[...,None]*u*t*h/w).reshape(-1,3); d/=np.linalg.norm(d,axis=1)[:,None]
def cast(p,d,far):
    n=len(p); hit=np.full(n,-1); face=np.zeros(n,int); dist=np.full(n,far); d=np.where(np.abs(d)<1e-9,1e-9,d); c=np.floor(p).astype(int); s=np.sign(d).astype(int); dl=1/np.abs(d); tm=(c+(s>0)-p)/d; al=np.arange(n)
    while len(al):
        ax=np.argmin(tm[al],1); T=tm[al,ax]; c[al,ax]+=s[al,ax]; tm[al,ax]+=dl[al,ax]; q=c[al]; off=(q<0).any(1)|(q[:,0]>=D)|(q[:,2]>=D)|(q[:,1]>=HI+6); out=(T>far)|((q<0)&(s[al]<0)).any(1)|((q>=[D,HI+6,D])&(s[al]>0)).any(1); q2=np.where(off[:,None],0,q); v=np.where(off,-1,V[q2[:,0],q2[:,1],q2[:,2]]); g=v>=0; hit[al[g]]=v[g]; face[al[g]]=ax[g]; dist[al[g]]=T[g]; al=al[~(g|out)]
    return hit,face,dist,s
hit,face,dist,s=cast(np.repeat(e[None],len(d),0),d,900.); sky=np.array([125,175,235])*(1-.35*np.clip(d[:,1:2],0,1))+np.array([60,40,15])*np.clip(1-abs(d[:,1:2])*3,0,1); im=sky.copy(); g=hit>=0; p=e+d*dist[:,None]; n=np.zeros_like(d); n[np.arange(len(d)),face]=-s[np.arange(len(d)),face]
sun=np.array([.45,.75,.48]); sun/=np.linalg.norm(sun); lam=np.clip((n*sun).sum(1),0,1); k=np.where(g&(lam>0))[0]; sh_=np.zeros(len(d)); hh,_,_,_=cast(p[k]+n[k]*.01,np.repeat(sun[None],len(k),0),160.); sh_[k]=(hh<0)*lam[k]
lig=np.where(LIT[np.where(g,hit,0)],1.15,.55+.12*n[:,1]+.06*n[:,0]+.55*sh_); edge=np.abs(p-np.round(p)); edge[np.arange(len(d)),face]=1; lig*=np.where((edge.min(1)<.04)&(dist<70),.9,1); cc=CO[np.where(g,hit,0)]*lig[:,None]; fog=np.clip((dist-150)/900,0,.5)[:,None]; cc=cc*(1-fog)+sky*fog; im[g]=cc[g]; Image.fromarray(np.clip(im,0,255).astype(np.uint8).reshape(h,w,3)).save(sys.argv[2])

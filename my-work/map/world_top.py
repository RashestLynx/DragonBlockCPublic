"""A picture from above of generated chunks: python tools/world_top.py WORLD_FOLDER OUT.png X0 Z0 X1 Z1 (blocks)"""
import sys,os,glob,struct,zlib; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from world_look import *
from multiprocessing import Pool
COL=dict(water='3f66c8',grass_block='7fb050',stone='8a8a8a',snow='f6fafc',snow_block='f6fafc',powder_snow='eef4f8',packed_ice='a8c4ee',ice='a6c8f5',blue_ice='80aef0',sand='e6dba4',red_sand='c4682a',terracotta='a05a3c',gravel='8b8482',dirt='8a6040',coarse_dirt='7a5638',podzol='6b4a26',mud='4a4448',mycelium='7c6a70',calcite='e4e4e0',sandstone='dccf96',short_grass='7fb050',bamboo='6fa02a',moss_block='6a8a30',lava='f07818',andesite='8c8c90',granite='9a6e5c',diorite='c0c0c4',lily_pad='4a7a30',kelp='3f66c8',seagrass='3f66c8')
def col(n):
    n=n.split(':')[1]
    if n in COL: c=COL[n]
    elif 'cherry_leaves' in n or 'pink_petals' in n: c='f4b4d2'
    elif 'leaves' in n: c={'spruce':'3c5e40','birch':'6e9a4c','jungle':'3a8a1a','dark_oak':'2f5a1e','acacia':'7f9434','mangrove':'5a8a2c','pale_oak':'9aa090'}.get(n.replace('_leaves',''),'4a8030')
    elif 'mushroom_block' in n: c='a83a30' if 'red' in n else '8c6a50'
    elif 'terracotta' in n: c={'orange':'a8582a','yellow':'ba8a2c','white':'d4b8a6','light_gray':'8a6e64','brown':'5a3a28','red':'963e30'}.get(n.replace('_terracotta',''),'a05a3c')
    elif any(q in n for q in('grass','fern','flower','tulip','poppy','dandelion','azure','allium','oxeye','lily','cornflower','bush','leaf','clover')): c='86b452'
    elif any(q in n for q in('planks','log','stairs','slab','fence','door','wood')): c='a07a48'
    else: c='8a8a8a'
    return tuple(int(c[i:i+2],16) for i in(0,2,4))
SKIP=('minecraft:air','minecraft:cave_air','minecraft:void_air')
def name(p): return p if isinstance(p,str) else p.get('') or p.get('id')
def unpack(s):
    P=[name(q) for q in s['palette']]; d=s.get('data')
    if d is None: return P,None
    b=max(4,(len(P)-1).bit_length()); per=64//b; a=np.asarray(d).astype(np.uint64); return P,((a[:,None]>>(np.arange(per,dtype=np.uint64)*np.uint64(b)))&np.uint64((1<<b)-1)).reshape(-1)[:4096].reshape(16,16,16).astype(np.int32)
def one(a):
    f,box=a; out=[]; d=open(f,'rb').read(); rx,rz=map(int,os.path.basename(f)[2:-4].split('.'))
    for i in range(1024):
        x,z=rx*32+i%32,rz*32+i//32
        if len(d)<8192 or not(box[0]<=x*16<box[2] and box[1]<=z*16<box[3]): continue
        o=struct.unpack_from('>I',d,i*4)[0]>>8
        if not o: continue
        n,c=struct.unpack_from('>IB',d,o*4096); q=nbt(zlib.decompress(d[o*4096+5:o*4096+4+n]))
        if q['status']!='minecraft:full': continue
        img=np.zeros((16,16,3),np.uint8); H=np.full((16,16),-64); todo=np.ones((16,16),bool)
        for s in sorted(q['sections'],key=lambda s:-s['Y']):
            if 'block_states' not in s: continue
            P,v=unpack(s['block_states']); ok=np.array([p not in SKIP for p in P])
            if v is None: v=np.zeros((16,16,16),np.int32)
            m=ok[v]; hit=m.any(0)&todo
            if not hit.any(): continue
            t=15-m[::-1].argmax(0); C=np.array([col(p) for p in P],np.uint8); zz,xx=np.nonzero(hit); y=t[zz,xx]; img[zz,xx]=C[v[y,zz,xx]]; H[zz,xx]=y+s['Y']*16; todo&=~hit
            if not todo.any(): break
        out.append((x,z,img,H))
    return out
if __name__=='__main__':
    from PIL import Image
    box=tuple(map(int,sys.argv[3:7])); W,Hh=box[2]-box[0],box[3]-box[1]; I=np.zeros((Hh,W,3),float); T=np.zeros((Hh,W)); fs=[f for f in glob.glob(sys.argv[1]+'/**/overworld/region/*.mca',recursive=True) if (lambda r:r[0]*512<box[2] and r[0]*512+512>box[0] and r[1]*512<box[3] and r[1]*512+512>box[1])(list(map(int,os.path.basename(f)[2:-4].split('.'))))]
    with Pool(8) as p:
        for r in p.imap_unordered(one,[(f,box) for f in fs]):
            for x,z,i,h in r: a,b=x*16-box[0],z*16-box[1]; I[b:b+16,a:a+16]=i; T[b:b+16,a:a+16]=h
    gz,gx=np.gradient(T); I*=np.clip(1+(gx+gz)*.10,.6,1.35)[...,None]; Image.fromarray(np.clip(I,0,255).astype(np.uint8)).save(sys.argv[2])

"""Reads the ground height and top blocks of generated chunks: python tools/world_look.py WORLD_FOLDER ; compares them with the drawing."""
import sys,glob,struct,zlib,gzip,io,os,re
import numpy as np
def nbt(b):
    p=[0]
    def rd(f): n=struct.calcsize(f); v=struct.unpack_from(f,b,p[0]); p[0]+=n; return v[0]
    def st(): n=rd('>H'); v=b[p[0]:p[0]+n].decode('utf8','replace'); p[0]+=n; return v
    def v(t):
        if t in(1,2,3,4,5,6): return rd('>'+'bhiqfd'[t-1])
        if t==7: n=rd('>i'); q=b[p[0]:p[0]+n]; p[0]+=n; return q
        if t==8: return st()
        if t==9: e=rd('>b'); return [v(e) for _ in range(rd('>i'))]
        if t==10:
            o={}
            while True:
                e=rd('>b')
                if e==0: return o
                k=st(); o[k]=v(e)
        if t in(11,12): n=rd('>i'); q=np.frombuffer(b,'>i%d'%(4 if t==11 else 8),n,p[0]); p[0]+=n*(4 if t==11 else 8); return q
    rd('>b'); st(); return v(10)
def chunks(w):
    for f in glob.glob(w+'/**/region/*.mca',recursive=True):
        if 'dimensions' in f.replace(os.sep,'/') and 'overworld' not in f: continue
        d=open(f,'rb').read()
        for i in range(1024):
            if len(d)<8192: break
            o=struct.unpack_from('>I',d,i*4)[0]>>8
            if o: n,c=struct.unpack_from('>IB',d,o*4096); r=d[o*4096+5:o*4096+4+n]; yield nbt(zlib.decompress(r) if c==2 else gzip.decompress(r) if c==1 else r)
def heights(a): a=np.asarray(a).astype(np.uint64); return np.array([(int(a[i//7])>>(i%7*9))&511 for i in range(256)]).reshape(16,16)-64
if __name__=='__main__':
    R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); b=gzip.open(R+'/src/main/resources/dbcport/world/map.gz').read(); n,step,fr,k=struct.unpack_from('>4h',b); p=8; K=[]
    for _ in range(k): l=struct.unpack_from('>h',b,p)[0]; K.append(b[p+2:p+2+l].decode()); p+=2+l
    H=np.frombuffer(b,'>i2',n*n,p).reshape(n,n)/64; D={}; full=0
    for c in chunks(sys.argv[1]):
        if c.get('status')!='minecraft:full': continue
        full+=1; h=heights(c['Heightmaps']['OCEAN_FLOOR']); x=c['xPos']*16+8; z=c['zPos']*16+8; D.setdefault((x//512,z//512),[]).append((h.mean(),H[(z-fr)//step,(x-fr)//step],h.min(),h.max()))
    print('full chunks',full)
    for q,v in sorted(D.items()): v=np.array(v); print(q[0]*512,q[1]*512,'chunks',len(v),'real %.1f drawn %.1f diff %.1f +- %.1f low %d high %d'%(v[:,0].mean(),v[:,1].mean(),(v[:,0]-v[:,1]).mean(),(v[:,0]-v[:,1]).std(),v[:,2].min(),v[:,3].max()))

"""Reads a Bedrock world's database (tables only): python tools/ldb.py DB_FOLDER  -> prints one finished chunk in full."""
import sys,glob,struct,zlib,collections
def varint(b,p):
    r=s=0
    while True:
        c=b[p]; p+=1; r|=(c&127)<<s; s+=7
        if c<128: return r,p
def block(d,o,n):
    r=d[o:o+n]; t=d[o+n]; return zlib.decompress(r,-15) if t==4 else zlib.decompress(r) if t==2 else r
def entries(b):
    n=struct.unpack_from('<I',b,len(b)-4)[0]; end=len(b)-4-4*n; p=0; k=b''
    while p<end: a,p=varint(b,p); c,p=varint(b,p); l,p=varint(b,p); k=k[:a]+b[p:p+c]; p+=c; yield k,b[p:p+l]; p+=l
def table(f):
    d=open(f,'rb').read(); q=d[-48:]; p=0; _,p=varint(q,p); _,p=varint(q,p); o,p=varint(q,p); n,p=varint(q,p)
    for k,h in entries(block(d,o,n)): a,p=varint(h,0); c,p=varint(h,p); yield from((x[:-8],struct.unpack('<Q',x[-8:])[0],v) for x,v in entries(block(d,a,c)))
def all_(db):
    o={}
    for f in glob.glob(db+'/*.ldb'):
        for k,s,v in table(f):
            if k not in o or o[k][0]<s: o[k]=(s,v)
    return {k:v for k,(s,v) in o.items() if s&255}
if __name__=='__main__':
    D=all_(sys.argv[1]); C=collections.defaultdict(dict); other=[]
    for k,v in D.items():
        if len(k) in(9,10): C[k[:8]][k[8:]]=v
        elif len(k) not in(13,14): other.append((k[:60],len(v)))
    print(len(C),'chunks', sum(len(v) for c in C.values() for v in c.values())//max(1,len(C)),'bytes a chunk raw'); print(collections.Counter(k[:1].hex() for c in C.values() for k in c)); print(other[:40])
    for c,t in C.items():
        if b'\x36' in t and len(t)>20:
            print(struct.unpack('<2i',c)); [print(k.hex(),len(v),v[:200].hex() if k[0]!=0x2f else v[:3].hex()+' '+repr(v[-160:])) for k,v in sorted(t.items())]; break

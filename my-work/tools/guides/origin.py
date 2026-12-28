"""Does a file of ours hold anything of JinRyuu's or Minecraft's files? python guides/origin.py FILE...   Compares with the original jars and the decompiled reference: whole files, pictures (any part of 8x8 with detail), and texts.
Prints one line for each file: OK or the reason. Used by publish.sh, so that nothing of theirs gets into the public repository."""
import sys,os,io,re,zipfile,hashlib,glob,pickle
import numpy as np
from PIL import Image
P=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); CACHE=P+'/guides/out/origin.pickle'
def tiles(im):
    """all 8x8 pieces on the 8-grid that show some detail, in the three sizes a picture may have been drawn in"""
    a=np.array(im.convert('RGBA')); a[a[...,3]==0]=0; out=set()
    for k in(1,2,4):
        b=a[::k,::k]
        if k>1 and not np.array_equal(np.repeat(np.repeat(b,k,0),k,1)[:a.shape[0],:a.shape[1]],a): continue
        for y in range(0,b.shape[0]-7,8):
            for x in range(0,b.shape[1]-7,8):
                t=b[y:y+8,x:x+8]
                if len(np.unique(t.reshape(-1,4),axis=0))>=6: out.add(hashlib.md5(t.tobytes()).digest())
    return out
LIT=re.compile(r'"((?:[^"\\\n]|\\.){14,})"')
def theirs():
    if os.path.exists(CACHE): return pickle.load(open(CACHE,'rb'))
    H,T,S=set(),set(),set()
    for j in glob.glob(P+'/original-jars/*.jar'):
        z=zipfile.ZipFile(j)
        for n in z.namelist():
            b=z.read(n)
            if not b or n.endswith('/'): continue
            H.add(hashlib.md5(b).digest())
            if n.lower().endswith('.png'):
                try: T|=tiles(Image.open(io.BytesIO(b)))
                except Exception: pass
            if n.endswith('.lang'): S|={x.split('=',1)[1].strip() for x in b.decode('utf8','replace').splitlines() if '=' in x and len(x.split('=',1)[1].strip())>=14}
    for f in glob.glob(P+'/reference/**/*.java',recursive=True): S|=set(LIT.findall(open(f,encoding='utf8',errors='replace').read()))
    os.makedirs(P+'/guides/out',exist_ok=True); pickle.dump((H,T,S),open(CACHE,'wb')); return H,T,S
def look(f,H,T,S):
    b=open(f,'rb').read(); r=[]
    if hashlib.md5(b).digest() in H: r.append('same file as in the original')
    if f.endswith('.png'):
        t=tiles(Image.open(f)); n=len(t&T)
        if n: r.append('%d of %d picture pieces from the original'%(n,len(t)))
    elif f.endswith(('.ogg','.jar','.gz','.schem')): pass
    else:
        s=b.decode('utf8','replace'); q=[x for x in S if ' ' in x and x in s]
        if q: r.append('%d texts of the original, such as "%s"'%(len(q),q[0][:50]))
        if re.search(r'JinRyuu[./]|jinryuu(mods|dragon)|func_\d|field_\d',s): r.append('names original classes')
    return r
if __name__=='__main__':
    A=theirs(); bad=0
    for f in sys.argv[1:]:
        for g in (glob.glob(f+'/**/*',recursive=True) if os.path.isdir(f) else [f]):
            if os.path.isfile(g):
                r=look(g,*A); bad+=bool(r)
                if r: print('HOLD',g.replace('\\','/'),'|','; '.join(r))
    print(bad,'files hold something of the original')

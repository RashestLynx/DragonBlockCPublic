"""Draws characters from models.json from two sides, without starting the game. Usage: python tools/preview_npc.py out.png KIND ..."""
import sys,json,os,math
import numpy as np
from PIL import Image
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import superhero_models as M
m=json.load(open(M.A+'fighters/models.json',encoding='utf8'))
def rot(r):
    x,y,z=r; X=np.array([[1,0,0],[0,math.cos(x),-math.sin(x)],[0,math.sin(x),math.cos(x)]]); Y=np.array([[math.cos(y),0,math.sin(y)],[0,1,0],[-math.sin(y),0,math.cos(y)]]); Z=np.array([[math.cos(z),-math.sin(z),0],[math.sin(z),math.cos(z),0],[0,0,1]]); return Z@Y@X
def quads(ps):
    W=[]
    for p in ps:
        at=np.array(p['at'],float); s=1.
        if 'm' in p: g=p['m']; s=g[0]; at=at*s+np.array([g[3],g[7],g[11]])*16
        T=np.eye(4); T[:3,:3]=rot(p['rot'])*s; T[:3,3]=at; T=(W[p['p']] if p['p']>=0 else np.eye(4))@T; W.append(T)
        for b in p['b']:
            u,v,x,y,z,w,h,d,g,mi=b[:10]; x0,y0,z0,x1,y1,z1=x-g,y-g,z-g,x+w+g,y+h+g,z+d+g; uv={'f':(u+d,v+d,w,h),'b':(u+2*d+w,v+d,w,h),'r':(u,v+d,d,h),'l':(u+d+w,v+d,d,h),'u':(u+d,v,w,d),'d':(u+d+w,v,w,d)}
            if mi: uv['r'],uv['l']=uv['l'],uv['r']; uv={k:(a+c,e,-c,f) for k,(a,e,c,f) in uv.items()}
            C={'f':[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0)],'b':[(x1,y0,z1),(x0,y0,z1),(x0,y1,z1),(x1,y1,z1)],'r':[(x0,y0,z1),(x0,y0,z0),(x0,y1,z0),(x0,y1,z1)],'l':[(x1,y0,z0),(x1,y0,z1),(x1,y1,z1),(x1,y1,z0)],'u':[(x0,y0,z1),(x1,y0,z1),(x1,y0,z0),(x0,y0,z0)],'d':[(x0,y1,z1),(x1,y1,z1),(x1,y1,z0),(x0,y1,z0)]}
            for k in C:
                if uv[k][2] and uv[k][3]: yield [(T@np.array([*c,1]))[:3] for c in C[k]],uv[k],b[10],b[11]
def draw(k,yaw,S=420):
    o=m[k]; T=np.array(Image.open(M.A+'textures/entity/npc/%s.png'%o['tex']).convert('RGBA')); Q=list(quads(o['parts'])); P=np.array([p for q in Q for p in q[0]]); c=(P.max(0)+P.min(0))/2; s=S*.9/max(P.max(0)-P.min(0)); y=math.radians(yaw); a=math.radians(8)
    R=np.array([[1,0,0],[0,math.cos(a),math.sin(a)],[0,-math.sin(a),math.cos(a)]])@np.array([[math.cos(y),0,math.sin(y)],[0,1,0],[-math.sin(y),0,math.cos(y)]]); img=np.zeros((S,S,3),np.uint8)+np.array([112,140,165],np.uint8); Zb=np.full((S,S),1e9)
    for q,(u,v,du,dv),tw,th in Q:
        A=np.array([R@(p-c) for p in q]); X,Y,D=A[:,0]*s+S/2,A[:,1]*s+S/2,A[:,2]; e1=(X[1]-X[0],Y[1]-Y[0]); e2=(X[3]-X[0],Y[3]-Y[0]); det=e1[0]*e2[1]-e1[1]*e2[0]
        if abs(det)<1e-6: continue
        n=np.cross(A[1]-A[0],A[3]-A[0]); sh=.66+.34*abs(n[1]*.75+n[2]*.66)/(np.linalg.norm(n)+1e-9); xa,xb,ya,yb=max(0,int(X.min())),min(S-1,int(X.max())+1),max(0,int(Y.min())),min(S-1,int(Y.max())+1)
        gx,gy=np.meshgrid(np.arange(xa,xb+1)+.5-X[0],np.arange(ya,yb+1)+.5-Y[0]); f=(gx*e2[1]-gy*e2[0])/det; g=(gy*e1[0]-gx*e1[1])/det; ok=(f>=0)&(f<1)&(g>=0)&(g<1); z=D[0]+f*(D[1]-D[0])+g*(D[3]-D[0])
        tx=np.clip(((u+f*du)*T.shape[1]/tw).astype(int),0,T.shape[1]-1); ty=np.clip(((v+g*dv)*T.shape[0]/th).astype(int),0,T.shape[0]-1); px=T[ty,tx]; ok&=(px[...,3]>100)&(z<Zb[ya:yb+1,xa:xb+1]); img[ya:yb+1,xa:xb+1][ok]=(px[...,:3][ok]*sh).astype(np.uint8); Zb[ya:yb+1,xa:xb+1][ok]=z[ok]
    return Image.fromarray(img)
V=[int(v) for v in os.environ.get('VIEWS','22,205').split(',')]; N=len(V); K=sys.argv[2:]; S=420; n=len(K); c=min(4 if N<3 else 1,n); out=Image.new('RGB',(c*N*S,-(-n//c)*S))
for i,k in enumerate(K):
    for j,y in enumerate(V): out.paste(draw(k,y),((i%c*N+j)*S,i//c*S))
out.save(sys.argv[1])

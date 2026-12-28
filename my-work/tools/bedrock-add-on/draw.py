"""Draws converted shapes the way Bedrock puts them together. Usage: python test/draw.py out.png NAME[:texture] ...   (hair: hair_0_1_1:blue)"""
import json,sys,math,glob,os
import numpy as np
from PIL import Image
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/dist/dbc_rp/'
def rot(r):
    x,y,z=[math.radians(a) for a in r]; X=np.array([[1,0,0],[0,math.cos(x),-math.sin(x)],[0,math.sin(x),math.cos(x)]]); Y=np.array([[math.cos(y),0,math.sin(y)],[0,1,0],[-math.sin(y),0,math.cos(y)]]); Z=np.array([[math.cos(z),-math.sin(z),0],[math.sin(z),math.cos(z),0],[0,0,1]]); F=np.diag([1,-1,1]); return F@Z@Y@X@F   # same turn as in Java's y-down space
def quads(g):
    w={}
    for b in g['bones']:
        p=np.array(b['pivot'],float); M=np.eye(4); Q=rot(b.get('rotation',[0,0,0])); M[:3,:3]=Q; M[:3,3]=p-Q@p; w[b['name']]=(w[b['parent']] if 'parent' in b else np.eye(4))@M
        for c in b.get('cubes',[]):
            i=c.get('inflate',0); o=np.array(c['origin'],float)-i; e=np.array(c['origin'],float)+np.array(c['size'],float)+i; x0,y0,z0=o; x1,y1,z1=e; a,h,d=c['size']; u=c['uv']
            if isinstance(u,list):
                U,V=u; a,h,d=map(int,(a,h,d)); u={'up':(U+d,V,a,d),'down':(U+d+a,V+d,a,-d),'east':(U,V+d,d,h),'north':(U+d,V+d,a,h),'west':(U+d+a,V+d,d,h),'south':(U+d+a+d,V+d,a,h)}
                if c.get('mirror'): u['east'],u['west']=u['west'],u['east']; u={k:(q[0]+q[2],q[1],-q[2],q[3]) for k,q in u.items()}
            else: u={k:(*q['uv'],*q['uv_size']) for k,q in u.items()}
            # corners: top left, top right, bottom right, bottom left as seen from outside (north looks at the front, x to the left there)
            C={'north':[(x0,y1,z0),(x1,y1,z0),(x1,y0,z0),(x0,y0,z0)],'south':[(x1,y1,z1),(x0,y1,z1),(x0,y0,z1),(x1,y0,z1)],'east':[(x0,y1,z1),(x0,y1,z0),(x0,y0,z0),(x0,y0,z1)],'west':[(x1,y1,z0),(x1,y1,z1),(x1,y0,z1),(x1,y0,z0)],'up':[(x0,y1,z1),(x1,y1,z1),(x1,y1,z0),(x0,y1,z0)],'down':[(x0,y0,z1),(x1,y0,z1),(x1,y0,z0),(x0,y0,z0)]}
            for k,q in u.items(): yield [(w[b['name']]@np.array([*p,1]))[:3] for p in C[k]],q
def draw(g,t,yaw,S=300):
    T=np.array(t.convert('RGBA')); th,tw=g['description']['texture_height'],g['description']['texture_width']; Q=list(quads(g)); P=np.array([p for q,_ in Q for p in q]); c=(P.max(0)+P.min(0))/2; s=S*.92/max(P.max(0)-P.min(0)); y=math.radians(yaw); a=math.radians(12)
    R=np.array([[1,0,0],[0,math.cos(a),-math.sin(a)],[0,math.sin(a),math.cos(a)]])@np.array([[math.cos(y),0,math.sin(y)],[0,1,0],[-math.sin(y),0,math.cos(y)]]); img=np.zeros((S,S,3),np.uint8)+np.array([70,80,95],np.uint8); Z=np.full((S,S),1e9)
    for q,(u,v,du,dv) in Q:
        A=np.array([R@(p-c) for p in q]); X=A[:,0]*s+S/2; Y=S/2-A[:,1]*s; D=A[:,2]; e1=np.array([X[1]-X[0],Y[1]-Y[0]]); e2=np.array([X[3]-X[0],Y[3]-Y[0]]); det=e1[0]*e2[1]-e1[1]*e2[0]
        if abs(det)<1e-6: continue
        nrm=np.cross(A[1]-A[0],A[3]-A[0]); sh=.62+.38*abs(nrm[1]*.8+nrm[2]*.6)/(np.linalg.norm(nrm)+1e-9)
        xa,xb,ya,yb=max(0,int(X.min())),min(S-1,int(X.max())+1),max(0,int(Y.min())),min(S-1,int(Y.max())+1)
        if xa>xb or ya>yb: continue
        gx,gy=np.meshgrid(np.arange(xa,xb+1)+.5-X[0],np.arange(ya,yb+1)+.5-Y[0]); f=(gx*e2[1]-gy*e2[0])/det; k=(gy*e1[0]-gx*e1[1])/det; m=(f>=0)&(f<1)&(k>=0)&(k<1); z=D[0]+f*(D[1]-D[0])+k*(D[3]-D[0]); tx=np.clip(((u+f*du)*T.shape[1]/tw).astype(int),0,T.shape[1]-1); ty=np.clip(((v+k*dv)*T.shape[0]/th).astype(int),0,T.shape[0]-1); px=T[ty,tx]; m&=(px[...,3]>100)&(z<Z[ya:yb+1,xa:xb+1]); img[ya:yb+1,xa:xb+1][m]=(px[...,:3][m]*sh).astype(np.uint8); Z[ya:yb+1,xa:xb+1][m]=z[m]
    return Image.fromarray(img)
if __name__=='__main__':
    geo={}
    for p in glob.glob(H+'models/**/*.json',recursive=True):
        for g in json.load(open(p))['minecraft:geometry']: geo[g['description']['identifier'][13:]]=g
    A=sys.argv[2:]; out=Image.new('RGB',(300*min(8,len(A)*2),300*math.ceil(len(A)/4)))
    for i,a in enumerate(A):
        n,_,t=a.partition(':'); g=geo[n]; t=H+'textures/dbc/hair/%s.png'%t if n.startswith('hair_') else H+json.load(open(H+'entity/dbc/%s.json'%n))['minecraft:client_entity']['description']['textures']['default']+'.png'
        for k,yw in enumerate((25,205)): out.paste(draw(g,Image.open(t),yw),((i%4*2+k)*300,i//4*300))
    out.save(sys.argv[1])

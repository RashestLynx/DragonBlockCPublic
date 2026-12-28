"""The small pictures in the character menu: every hairstyle in every colour and every body, drawn from the shapes and textures of the pack itself. Run by build.py; what has not changed comes from the cache."""
import sys,os,json,math,hashlib,io,tempfile
import numpy as np
from PIL import Image
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H+'/test'); from draw import quads
N=128; CACHE=tempfile.gettempdir()+'/dbc-looks/'
def doll():
    """head and body of a plain figure for the hair to sit on"""
    t=Image.new('RGBA',(64,64),(0,0,0,0)); a=np.array(t); skin=(236,184,146,255); a[0:16,0:32]=skin; a[8:16,8:16]=skin
    a[16:32,16:40]=(224,112,38,255); a[20:23,22:26]=skin; a[20:22,21:27]=(36,72,160,255); a[20:22,22:26]=skin; a[16:32,40:56]=skin; a[16:25,40:56]=(224,112,38,255); a[24:26,40:56]=(36,72,160,255)
    for x in(9,13): a[12,x:x+2]=(255,255,255,255)
    a[12,10]=a[12,13]=(24,24,30,255); a[11,9:11]=a[11,13:15]=(40,30,28,255); a[14,11:13]=(196,138,108,255)
    b=lambda n,o,s,u:{'name':n,'pivot':[0,24,0],'cubes':[{'origin':o,'size':s,'uv':u}]}
    return {'description':{'texture_width':64,'texture_height':64},'bones':[b('head',[-4,24,-4],[8,8,8],[0,0]),b('body',[-4,12,-2],[8,12,4],[16,16]),b('ra',[-8,12,-2],[4,12,4],[40,16]),b('la',[4,12,-2],[4,12,4],[40,16])]},Image.fromarray(a)
def picture(layers,yaw=28,pitch=6,mid=(0,25.5,0),high=24):
    y,a=math.radians(yaw),math.radians(pitch); S=N*2; s=S/high; img=np.zeros((S,S,4),np.uint8); Z=np.full((S,S),1e9)
    R=np.array([[1,0,0],[0,math.cos(a),-math.sin(a)],[0,math.sin(a),math.cos(a)]])@np.array([[math.cos(y),0,math.sin(y)],[0,1,0],[-math.sin(y),0,math.cos(y)]]); c=np.array(mid,float)
    for g,tex in layers:
        T=np.array(tex.convert('RGBA')); th,tw=g['description']['texture_height'],g['description']['texture_width']
        for q,(u,v,du,dv) in quads(g):
            A=np.array([R@(np.array(p)-c) for p in q]); X=A[:,0]*s+S/2; Y=S/2-A[:,1]*s; D=A[:,2]; e1=(X[1]-X[0],Y[1]-Y[0]); e2=(X[3]-X[0],Y[3]-Y[0]); det=e1[0]*e2[1]-e1[1]*e2[0]
            if abs(det)<1e-6: continue
            n=np.cross(A[1]-A[0],A[3]-A[0]); sh=.62+.38*abs(n[1]*.8+n[2]*.6)/(np.linalg.norm(n)+1e-9); xa,xb,ya,yb=max(0,int(X.min())),min(S-1,int(X.max())+1),max(0,int(Y.min())),min(S-1,int(Y.max())+1)
            if xa>xb or ya>yb: continue
            gx,gy=np.meshgrid(np.arange(xa,xb+1)+.5-X[0],np.arange(ya,yb+1)+.5-Y[0]); f=(gx*e2[1]-gy*e2[0])/det; k=(gy*e1[0]-gx*e1[1])/det; m=(f>=0)&(f<1)&(k>=0)&(k<1); z=D[0]+f*(D[1]-D[0])+k*(D[3]-D[0])
            px=T[np.clip(((v+k*dv)*T.shape[0]/th).astype(int),0,T.shape[0]-1),np.clip(((u+f*du)*T.shape[1]/tw).astype(int),0,T.shape[1]-1)]; w=Z[ya:yb+1,xa:xb+1]; m&=(px[...,3]>100)&(z<w); w[m]=z[m]; o=img[ya:yb+1,xa:xb+1]; o[m]=np.concatenate([(px[m][:,:3]*sh).astype(np.uint8),np.full((m.sum(),1),255,np.uint8)],1)
    return Image.fromarray(img).resize((N,N),Image.LANCZOS)
def make(rp,w,read,colors,styles):
    """writes textures/dbc/look/NAME.png through w"""
    os.makedirs(CACHE,exist_ok=True); geo={}
    def shape(n):
        t=json.loads(read(rp+'/attachables/hair/%s.json'%n))['minecraft:attachable']['description']; k=t['geometry']['default'][len('geometry.dbc.hair_'):]
        if k not in geo: geo[k]=json.loads(read(rp+'/models/entity/dbc_hair/%s.geo.json'%k))['minecraft:geometry'][0]
        return geo[k],rp+'/'+t['textures']['default']+'.png'
    code=open(__file__,'rb').read(); body=doll(); made=0
    def one(name,item,whole=False):
        nonlocal made
        l=[] if whole else [body]; key=code+name.encode()
        if item: g,t=shape(item); key+=json.dumps(g).encode()+read(t); l.append((g,Image.open(io.BytesIO(read(t)))))
        f=CACHE+hashlib.md5(key).hexdigest()+'.png'
        if not os.path.exists(f): picture(l).save(f); made+=1
        w(rp+'/textures/dbc/look/%s.png'%name,open(f,'rb').read())
    one('none',None)
    for i in range(styles):
        for c in colors: one('%d_%s'%(i,c),'%d_base_%s_0'%(i,c))
    for f in range(3):
        for c in range(3): one('nam_%d_%d'%(c,f),'nam_%d_%d'%(c,f),True); one('arc_%d_%d'%(c,f),'arc_%d_%d_0'%(c,f),True)
        for c in range(7):
            for x in(0,1): one('maj%d_%d_%d'%(x,c,f),'maj%d_%d_%d'%(x,c,f),True)
    return made

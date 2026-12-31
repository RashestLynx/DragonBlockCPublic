"""The wind in the hair (Hair.blow and Looks.air of the Java version), as animations: every lock turns about its root, further out more, away from the wind."""
import math
import numpy as np
F=np.diag([1.,-1.,1.]); NECK=np.array([0.,24.,0.])
def euler(r):
    x,y,z=[math.radians(a) for a in r]; cx,sx,cy,sy,cz,sz=math.cos(x),math.sin(x),math.cos(y),math.sin(y),math.cos(z),math.sin(z)
    return F@np.array([[cz*cy,cz*sy*sx-sz*cx,cz*sy*cx+sz*sx],[sz*cy,sz*sy*sx+cz*cx,sz*sy*cx-cz*sx],[-sy,cy*sx,cy*cx]])@F
def degrees(R):
    M=F@R@F; return np.degrees([math.atan2(M[2,1],M[2,2]),math.asin(max(-1,min(1,-M[2,0]))),math.atan2(M[1,0],M[0,0])])
def turn(w):
    a=math.sqrt(w@w)
    if a<1e-9: return np.eye(3)
    k=w/a; K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); return np.eye(3)+math.sin(a)*K+(1-math.cos(a))*K@K
def corners(c):
    i=c.get('inflate',0); o=np.array(c['origin'],float); s=np.array(c['size'],float); return [np.array([o[0]-i if a else o[0]+s[0]+i,o[1]-i if b else o[1]+s[1]+i,o[2]-i if d else o[2]+s[2]+i]) for a in(0,1) for b in(0,1) for d in(0,1)]
def off(p):
    """How far a point is from the head, in pixels."""
    q=np.array([max(-4,min(4,p[0])),max(24,min(32,p[1])),max(-4,min(4,p[2]))]); return math.sqrt((p-q)@(p-q))
free=lambda l: max(0,l-.35)/(l+1.45)
inside=lambda p: abs(p[0])<4.1 and 23.9<p[1]<32.1 and abs(p[2])<4.1
DIRS=[('xp',(1,0,0)),('xn',(-1,0,0)),('yp',(0,1,0)),('yn',(0,-1,0)),('zp',(0,0,1)),('zn',(0,0,-1))]
def prepare(bones):
    """Boxes that only turn about the neck get a root of their own, so that they can bend there. Changes no corner at rest."""
    out=[]; kids={}
    for b in bones: kids.setdefault(b.get('parent'),[]).append(b)
    def under(b):
        while b is not None and b['name']!='head': b=by.get(b.get('parent'))
        return b is not None
    by={b['name']:b for b in bones}|{'head':{'name':'head'}}
    for b in bones:
        out.append(b); c=b.get('cubes')
        if not c or not any(b.get('rotation',(0,0,0))) or np.abs(np.array(b['pivot'])-NECK).max()>.01 or not under(b) or max(c[0]['size'])>=8.5: continue
        R=euler(b['rotation']); P=[p for q in c for p in corners(q)]; W=[NECK+R@(p-NECK) for p in P]; mid=sum(W)/len(W); near=np.array([max(-3.4,min(3.4,mid[0])),max(24.6,min(31.4,mid[1])),max(-3.4,min(3.4,mid[2]))]); piv=NECK+R.T@(near-NECK)
        del b['cubes']; out.append({'name':b['name']+'w','parent':b['name'],'pivot':[round(float(v),4) for v in piv],'cubes':c})
    return out
def loosen(bones):
    """For smooth haircuts made of boxes that sit straight on the head (bobs, long straight hair, buns, mohawks): what hangs below the head or stands out from it gets a root of its own, so that the wind can move it. Changes no corner at rest."""
    by={b['name']:b for b in bones}|{'head':{'name':'head'}}; out=[]
    def plain(b):
        # is it on the head, with nothing above it that turns or moves it?
        b=by.get(b.get('parent'))
        while b is not None and b['name']!='head':
            if any(b.get('rotation',(0,0,0))) or np.abs(np.array(b['pivot'])-NECK).max()>.01: return False
            b=by.get(b.get('parent'))
        return b is not None
    for b in bones:
        out.append(b); c=b.get('cubes')
        if not c or np.abs(np.array(b['pivot'])-NECK).max()>.01 or not plain(b): continue
        R=euler(b.get('rotation',(0,0,0))); turned=any(b.get('rotation',(0,0,0))); stay=[]
        def loose(cube,p,top=''):
            out.append({'name':'%s_%d%sw'%(b['name'],len(out),top),'parent':b['name'],'pivot':[round(float(v),4) for v in NECK+R.T@(np.array(p,float)-NECK)],'cubes':[cube]})
        for q in c:
            P=[NECK+R@(p-NECK) for p in corners(q)]; lo,hi=np.min(P,0),np.max(P,0); mid=(lo+hi)/2
            if max(off(p) for p in P)<.9: stay.append(q); continue
            x,z=[max(-3.4,min(3.4,mid[i])) for i in(0,2)]
            if not turned and lo[1]<23.2 and hi[1]>25 and isinstance(q['uv'],list):
                # the part on the head stays, the part below it hangs loose
                g=q.get('inflate',0); y,h=q['origin'][1],q['size'][1]; cut=h-(24-y)  # rows above the lower edge of the head
                if cut>=1 and h-cut>=.4:
                    u,v=q['uv']; low={**q,'size':[q['size'][0],h-cut,q['size'][2]],'uv':[u,v+cut]}; stay.append({**q,'origin':[q['origin'][0],y+h-cut,q['origin'][2]],'size':[q['size'][0],cut,q['size'][2]]}); loose(low,(x,24.4,z)); continue
            if lo[1]>31: loose(q,(x,31.4,z),'top')
            else: loose(q,(x,max(24.6,min(31.4,hi[1]-.8)),z))
        if stay: b['cubes']=stay
        else: del b['cubes']
    return out
def sway(bones,hold=1.):
    """@return the bones of an animation"""
    by={b['name']:b for b in bones}; T={'head':(np.eye(3),np.zeros(3))}; kids={}; anim={}
    for b in bones: kids.setdefault(b.get('parent'),[]).append(b['name'])
    def tr(n):
        if n not in T:
            b=by[n]; R,t=tr(b['parent']); Q=euler(b.get('rotation',(0,0,0))); p=np.array(b['pivot'],float); T[n]=(R@Q,R@(p-Q@p)+t)
        return T[n]
    def pts(n):
        R,t=tr(n); o=[R@p+t for c in by[n].get('cubes',[]) for p in corners(c)]
        for k in kids.get(n,[]): o+=pts(k)
        return o
    def root(n): R,t=tr(n); return R@np.array(by[n]['pivot'],float)+t
    def walk(n,scale,before):
        b=by[n]; piv=np.array(b['pivot'],float); body=n!='head' and np.abs(piv-NECK).max()>.01
        still=n!='head' and not kids.get(n) and not any(b.get('rotation',(0,0,0))) and not n.endswith('w') and np.abs(piv-np.array(by[b['parent']].get('pivot',(0,0,0)))).max()<.01
        if body and not still:
            P=pts(n)
            if P:
                r=root(n); far=max(P,key=lambda p:off(p)*1+.3*math.sqrt((p-r)@(p-r))); l=off(far); d=far-r
                near=[p for p in P if (p-r)@d>.75*(d@d)]; tip=sum(near)/len(near); d=tip-r; ln=math.sqrt(d@d)
                if l>.9 and ln>.8:
                    d/=ln; ends=[k for k in kids.get(n,[]) if kids.get(k) or any(by[k].get('rotation',(0,0,0)))]; end=off(root(ends[0])) if ends else l
                    now=free(l)*.8 if not ends and before==0 else max(0,free(end)-before) if ends else max(0,free(l)-before)
                    back=max((r-p)@d for p in P) # a strand that turns about its middle would swing its upper end out of the head
                    if back>.45*ln and back>2: now*=.2
                    if n.endswith('topw'): now*=.3 # a mohawk or a bun only leans a little, or it would lift off the head
                    if scale is None:
                        scale={}
                        for k,w in DIRS:
                            ax=np.cross(d,np.array(w,float)); s=0
                            if inside(tip): scale[k]=.3; continue
                            for i in range(1,11):
                                if inside(r+turn(ax*free(l)*1.3*i/10)@(tip-r)): break
                                s=i/10
                            scale[k]=s
                    PR,_=tr(b['parent']); R0=euler(b.get('rotation',(0,0,0))); base=degrees(R0); co=[]
                    for k,w in DIRS:
                        o=PR.T@np.cross(d,np.array(w,float))*now*hold*scale[k]; e=degrees(turn(o)@R0)-base; co.append((e+180)%360-180)
                    ph=int(l*.9+r[0]*.6+40)%8; ex=[]
                    for a in range(3):
                        s=''.join('%+.1f*v.%s'%(c[a],k) for (k,_),c in zip(DIRS,co) if abs(c[a])>=.6); ex.append('(%s)*v.s%d'%(s.lstrip('+'),ph) if s else 0)
                    if any(ex): anim[n]={'rotation':ex}
                    before+=now
        for k in kids.get(n,[]): walk(k,scale,before)
    for k in kids.get('head',[]): walk(k,None,0)
    return anim
# World directions: x east, z south, yaw 0 looks south. In the head: x to its left, y up, z to the back. dbc:air comes from the script: 0 open sky, 1 indoors or under water, 2 rain, 3 storm
PRE=['v.dx = -q.position_delta(0); v.dy = -q.position_delta(1); v.dz = -q.position_delta(2); v.sp = math.sqrt(v.dx*v.dx + v.dy*v.dy + v.dz*v.dz);',
 'v.pw = v.sp < 0.06 ? 0.0 : 1.7 * (1.0 - math.exp(-1.3 * (math.min(v.sp, 6.0) - 0.05))) / v.sp;',
 "v.air = q.property('dbc:air'); v.lt = q.life_time * 20.0; v.br = v.air == 1 ? 0.0 : 0.08 + 0.16 * (0.5 + 0.5 * math.sin(v.lt * 2.46) * math.sin(v.lt * 1.09 + 57.3)) + (v.air == 2 ? 0.3 : 0.0) + (v.air == 3 ? 0.65 : 0.0);",
 'v.fr = v.lt * 0.023 + 57.3 * math.sin(v.lt * 0.12);',
 'v.k = math.min(1.0, q.delta_time * 6.0); v.ax = (v.ax ?? 0.0); v.ay = (v.ay ?? 0.0); v.az = (v.az ?? 0.0);',
 'v.ax = v.ax + (v.dx * v.pw + math.sin(v.fr) * v.br - v.ax) * v.k; v.ay = v.ay + (v.dy * v.pw - v.ay) * v.k; v.az = v.az + (v.dz * v.pw + math.cos(v.fr) * v.br - v.az) * v.k;',
 "v.on = q.property('dbc:face') > 0; v.yw = v.on ? q.property('dbc:face') - 1.0 : q.body_y_rotation + q.target_y_rotation; v.pt = v.on ? q.property('dbc:nod') : q.target_x_rotation;" '  v.wp = math.sqrt(v.ax*v.ax + v.ay*v.ay + v.az*v.az); v.g = 2.2 / (1.0 + 0.9 * v.wp); v.am = 0.2 + 0.12 * math.min(v.wp, 1.6);',
 'v.fw = v.az * math.cos(v.yw) - v.ax * math.sin(v.yw); v.lx = v.g * (v.ax * math.cos(v.yw) + v.az * math.sin(v.yw)); v.ly = v.g * (v.fw * math.sin(v.pt) + v.ay * math.cos(v.pt)); v.lz = v.g * (v.ay * math.sin(v.pt) - v.fw * math.cos(v.pt));',
 'v.xp = math.max(v.lx, 0.0); v.xn = math.max(-v.lx, 0.0); v.yp = math.max(v.ly, 0.0); v.yn = math.max(-v.ly, 0.0); v.zp = math.max(v.lz, 0.0); v.zn = math.max(-v.lz, 0.0);',
 'v.ph = (v.ph ?? 0.0) + q.delta_time * 20.0 * (20.0 + 14.3 * math.min(v.wp, 1.6)); v.ph = v.ph > 36000.0 ? v.ph - 36000.0 : v.ph;']+[' '.join('v.s%d = 1.0 + v.am * math.sin(v.ph - %d.0);'%(i,i*45) for i in range(8))]

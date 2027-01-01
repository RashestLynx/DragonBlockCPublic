"""RashestLynx's Hair: black, wavy, thick on top, a loose fringe, curls over the ears and in the neck, and what it does as a Super Saiyan, Super Saiyan 3 and 4.
Every function gives the locks as boxes that hang on one another."""
import math
LONG=[1.]   # how much longer every lock is drawn than its points say
def _strand(P,W):
    """a lock through the points P; W: half width and half thickness at every point but the last"""
    import numpy as np
    P=[np.array(p,float) for p in P]; P=[P[0]+(p-P[0])*(1+(LONG[0]-1)*i/(len(P)-1)) for i,p in enumerate(P)]; mid=np.array([0,-4,0.]); up=None; last=np.eye(3); at=P[0]; root=now=None
    for i in range(len(P)-1):
        d=P[i+1]-P[i]; n=math.sqrt(d@d); y=d/n; out=P[i]-mid; z=out-y*(out@y)
        if math.sqrt(z@z)<.05: z=np.array([0,0,1.])-y*y[2]
        z/=math.sqrt(z@z); R=np.stack([np.cross(y,z),y,z],1); L=last.T@R; b=math.asin(max(-1,min(1,-L[2,0]))); r=(math.atan2(L[2,1],L[2,2]),b,math.atan2(L[1,0],L[0,0])); w,t=W[i]
        o={'at':[round(float(v),3) for v in at],'rot':[round(v,4) for v in r],'boxes':[(round(-w,3),-.25,round(-t,3),round(2*w,3),round(n+.45,3),round(2*t,3),0)],'kids':[]}
        if now: now['kids'].append(o)
        else: root=o
        now=o; at=(0,n,0); last=R
    return root
def _around(a):
    x,z=math.sin(a),-math.cos(a); return x,z,(abs(x)**4+abs(z)**4)**-.25
def curls():
    rnd=__import__('random').Random(7); out=[]
    def end(a):
        # how far down it hangs: the fringe to the brows, open over the right eye; the sides over the ears; the neck
        g=abs((math.degrees(a)+180)%360-180); s=(math.degrees(a)+180)%360-180
        if g<48: return -8.2 if -40<s<0 else -4.9+.5*math.sin(s*.35)
        return -3.4 if g<78 else -2.7 if g<112 else .5
    def lock(a,t0,t1,n,w,amp,low=None):
        x,z,k=_around(a); ph=rnd.random()*6.3; P=[]; side=rnd.choice((-1,1)); tall=rnd.uniform(-.4,.9)
        for i in range(n+1):
            f=i/n; t=math.radians(t0+(t1-t0)*f); r=(4.55+.2*f)*k*math.sin(min(t,math.pi/2))**.75; y=-5.5-(3.9+tall)*math.cos(min(t,math.pi/2))
            if low is not None and t>math.pi/2: y+=(low-y)*(t-math.pi/2)/(math.radians(t1)-math.pi/2); r-=.25*(t-math.pi/2)
            q=amp*math.sin(ph+f*5.2)*(.35+f)+(side*.75 if i==n else 0); bump=.25*math.sin(ph*2+f*6)+(.75 if i==n and low is not None else 0); r+=bump
            P.append((x*r-z*q,y-(.35 if i==n and low is not None else 0),z*r+x*q))
        out.append(_strand(P,[(w*(1-.62*(i/n)**1.6),.72*w*(1-.6*(i/n)**1.4)) for i in range(n)]))
    for i in range(18): a=math.radians(i*20+rnd.uniform(-4,4)); lock(a,58,135,5,1.12,.45,end(a))
    for i in range(13): a=math.radians(i*360/13+9+rnd.uniform(-6,6)); e=end(a); lock(a,30,118,5,1.15,.75,min(e-.6,-3.8))
    for i in range(9): a=math.radians(i*40+rnd.uniform(-8,8)); lock(a,8,72,4,1.2,.95)
    # loose curls: thin rings that lift off the mop
    for i in range(26):
        a=math.radians(i*137.5+20); t=math.radians((22,48,70,84)[i%4]+rnd.uniform(-7,7)); s=(math.degrees(a)+180)%360-180
        if abs(s)<40 and t>1.1: continue
        x,z,k=_around(a); r=4.75*k*math.sin(t)**.75; y=-5.5-4.2*math.cos(t); turn=rnd.choice((-1,1)); R=rnd.uniform(.9,1.3); P=[]
        for j in range(6): b=j*.95; q=turn*R*(1-math.cos(b)); h=R*math.sin(b); o=.15+.3*j*.5; P.append((x*(r+o*math.sin(t))-z*q,y+h*math.sin(t)-o*math.cos(t)-.1,z*(r+o*math.sin(t))+x*q))
        out.append(_strand(P,[(w,w*.8) for w in(.62,.58,.52,.42,.3)]))
    # two curls that fall into the forehead
    out.append(_strand([(.4,-7.6,-4.6),(-.1,-6.6,-5.1),(-.4,-5.7,-5),(-1,-5.2,-5),(-1.5,-5.6,-5.1)],[(.6,.4),(.45,.35),(.35,.3),(.25,.25)])); out.append(_strand([(1.9,-7,-4.8),(2.2,-5.8,-5.2),(1.6,-4.7,-5),(1.9,-4,-5.1)],[(.75,.4),(.6,.35),(.4,.3)]))
    out.append({'at':[0,0,0],'rot':[0,0,0],'boxes':[(-4,-9,-4,8,1.9,8,.1),(-4,-7.2,-2.6,8,3.8,6.6,.15),(-4,-4,1.2,8,3.4,2.8,.2)],'kids':[]}); return out
def curls_up(brush=0,flat=0,front=0):
    """the same curls as a Super Saiyan: they stand up and wave, one still falls into the forehead; brush: how far the spikes lean from the forehead to the back, flat: how much they are slicked down in front, front: how far they swing forward over the forehead first"""
    rnd=__import__('random').Random(11); out=[]
    def tuft(a,t,length,w,n=6):
        x,z,k=_around(a); t=math.radians(t); r=3.7*k*math.sin(t)**.8; y=-4.6-3.3*math.cos(t); ph=rnd.random()*6.3; P=[]
        for i in range(n+1):
            f=i/n; g=length*f; lean=math.sin(t)*(.95-.45*f); h=math.sqrt(max(.05,1-lean*lean)); q=.75*math.sin(ph+f*5.5)*f; b=1.4*max(0,z)*f*f+.5*f
            u=max(0,-z)*flat; P.append((x*(r+g*lean)-z*q,y-1.6*u-g*h*(1-.45*u),z*(r+g*lean)+x*q+b+brush*(.55+.75*max(0,-z))*f**1.25-front*max(0,-z)**2*math.sin(math.pi*min(1,f*1.25))))
        out.append(_strand(P,[(w*(1-1.02*(i/n)**1.5),.8*w*(1-1.0*(i/n)**1.5)) for i in range(n)]))
    for i in range(16): tuft(math.radians(i*22.5+rnd.uniform(-4,4)),86,4.6+rnd.uniform(-.5,.8),1.15)
    for i in range(12): tuft(math.radians(i*30+11+rnd.uniform(-5,5)),56,6.2+rnd.uniform(-.6,1),1.3)
    for i in range(7): tuft(math.radians(i*360/7+rnd.uniform(-6,6)),24,7.6+rnd.uniform(-.7,1.2),1.35)
    for i in range(7): a=math.radians(105+i*25); x,z,k=_around(a); out.append(_strand([(x*4*k,-4.2,z*4*k),(x*4.6*k,-2.9,z*4.6*k),(x*4.5*k+.3,-1.6,z*4.5*k),(x*5.3*k,-.9,z*5.3*k)],[(1.1,.6),(.95,.5),(.6,.4)]))
    out.append(_strand([(1.1,-8.2,-3.9),(1.5,-7.6,-5.2),(.9,-6.3,-5.3),(1.4,-5.2,-4.9),(1,-4.6,-5.2)],[(.7,.5),(.65,.45),(.5,.35),(.3,.25)]))
    out.append({'at':[0,0,0],'rot':[0,0,0],'boxes':[(-4,-8.6,-4,8,2.6,8,.1),(-4,-6,-1.6,8,2.6,5.6,.12),(-4,-4,1.2,8,2.6,2.8,.15)],'kids':[]}); return out
def curls_ssj():
    """Super Saiyan and Super Saiyan 2: the longest spike stands out exactly 2 times as far as in the base hair (my wish)"""
    LONG[0]=.805; out=curls_up(); LONG[0]=1.; return out
def curls_long():
    """the same curls as a Super Saiyan 3 (connected all the way through): every lock grows from the head, rises between the spikes on top and falls to the neck in one piece"""
    rnd=__import__('random').Random(5); out=[]; LONG[0]=.965   # its longest point stands out 3 times as far as in the base hair: my wish
    def fall(a,t,lift,back,wide,low,w,n=9,amp=.7):
        x,z,k=_around(math.radians(a)); q=math.radians(t); r=3.7*k*math.sin(q)**.8; y=-4.8-3.1*math.cos(q); ph=rnd.random()*6.3; low=.5-(15.5-low)*.11   # it ends at the bottom of the head
        B=[(x*r,y,z*r),(x*(r+lift*math.sin(q)*.8),y-lift,z*(r+lift*math.sin(q)*.5)+.8),(wide*.95,min(y-lift*.2,-4),back+1.2),(wide,low-2.6,back+.4),(wide*.85,low,back-.4)]; P=[]
        for i in range(n+1):
            f=i/n; c=[math.comb(4,j)*(1-f)**(4-j)*f**j for j in range(5)]; p=[sum(c[j]*B[j][m] for j in range(5)) for m in range(3)]; s=math.sin(ph+f*7.5)*amp*(.3+f)
            P.append((p[0]+s,p[1]-.2*math.cos(ph+f*7),p[2]+.45*math.cos(ph+f*7.5)*(.3+f)))
        out.append(_strand(P,[(w*(1-.88*(i/n)**2.6),.8*w*(1-.85*(i/n)**2.4)) for i in range(n)]))
    j=lambda v:rnd.uniform(-v,v)
    # the spikes of the Super Saiyan stay on top; the locks of the mane rise among them and fall from there, so there is no seam
    spikes=[p for p in curls_up(4.6,.6,4.1)[:35]]; out+=spikes
    # spikes further back lean over more and more, until they are the mane
    for a,t,lift,back,wide,low in((180,30,7.4,7.6,0,6),(150,34,7,7.4,1.8,6.5),(-150,34,7,7.4,-1.8,6.5),(120,40,6.4,7,3.4,6),(-120,40,6.4,7,-3.4,6),(165,52,5.6,7.4,1,9),(-165,52,5.6,7.4,-1,9),(135,56,5,7,3,9),(-135,56,5,7,-3,9),(105,60,4.6,6.4,4.6,8),(-105,60,4.6,6.4,-4.6,8)): fall(a+j(3),t,lift+j(.5),back+j(.4),wide,low+j(1),1.4,10)
    # the sides go back over the ears
    for s in(-1,1):
        for a,t,wide,low in((78,84,5.4,6),(94,86,5.6,9.5),(110,88,4.7,13),(98,68,5.2,8.5),(116,66,4.3,12)): fall(s*(a+j(3)),t,2.6+j(.4),4.8+j(.5),s*wide,low+j(1),1.3)
    # the back, longest in the middle
    for i in range(7): a=126+i*18; fall(a+j(3),86,1.8+j(.3),4.6+j(.4),(3-i)*1.35,15.5-abs(i-3)*1.2+j(.7),1.4,10)
    for i in range(6): a=135+i*18; fall(a+j(3),66,3.4+j(.4),6+j(.4),(2.5-i)*1.5,13.5-abs(i-2.5)*1.2+j(.7),1.45,10)
    # points on top of the front: low at the forehead, highest over the middle
    for z,top,w in((-4.4,-13.7,.8),(-3.1,-14.3,.95),(-1.3,-16.1,1.15),(.4,-14.9,1),(1.9,-14.8,.95)):
        for x in(-2.9,-.9,1.1,3):
            h=top+abs(x)*.55+j(.35); u=x+j(.35); y0=-8.2; P=[(u+u*.16*g*g+.3*math.sin(g*5+u),y0+(h-y0)*g,z-1.1+1.1*g**1.4) for g in(0,.25,.5,.75,1)]; out.append(_strand(P,[(w*(1-(m/4)**1.9),.85*w*(1-(m/4)**1.9)) for m in range(4)]))
    # the back of the head spikes up a little too (my wish): points that curve out of the mane, up and back, shorter further down
    def flick(a,y0,far,up,w):
        x,z,k=_around(math.radians(a)); P=[]
        for i in range(6): f=i/5; P.append((x*(3.4*k+far*f**.8)+.35*math.sin(f*6+a),y0-up*f**1.7+.5*f*(1-f),z*(3.4*k+far*f**.8)))
        out.append(_strand(P,[(w*(1-1.02*(i/5)**1.5),.8*w*(1-(i/5)**1.5)) for i in range(5)]))
    for a,y0,far,up,w in((180,-7.4,5.6,6.6,1.5),(152,-7.3,5.4,6.2,1.45),(-152,-7.3,5.4,6.4,1.45),(125,-7.1,4.6,5.6,1.35),(-125,-7.1,4.6,5.4,1.35),(166,-5.6,6.2,5,1.45),(-166,-5.6,6.2,5.2,1.45),(138,-5.5,5.6,4.7,1.4),(-138,-5.5,5.6,4.5,1.4),(112,-5.3,4.4,4,1.25),(-112,-5.3,4.4,4.2,1.25),(180,-3.6,6.2,3.6,1.35),(153,-3.6,5.9,3.3,1.3),(-153,-3.6,5.9,3.4,1.3),(128,-3.4,5,2.9,1.2),(-128,-3.4,5,2.8,1.2)): flick(a+j(3),y0,far*1.12+j(.4),up*1.3+j(.5),w)
    # and points that lift off the upper mane, so the back is spiky and not smooth
    for x,y,up,w in((0,-1.6,2.6,1.25),(2.6,-1.2,2.3,1.2),(-2.6,-1.4,2.4,1.2),(4.6,-1.8,2.2,1.1),(-4.6,-1.7,2.1,1.1)):
        o=x*.16; P=[(x+o*g*2.6,y-up*g**2+.5*g*(1-g),3.6+6.6*g) for g in(0,.25,.5,.75,1)]; out.append(_strand(P,[(w*(1-(m/4)**1.6),.8*w*(1-(m/4)**1.6)) for m in range(4)]))
    out.append({'at':[0,0,0],'rot':[0,0,0],'boxes':[(-4,-8.6,-4,8,2.2,8,.1),(-4,-7,-3.6,8,3,6,.3),(-4,-6.6,-2,8,3.2,6,.12),(-4,-4,1.2,8,4,2.8,.15)],'kids':[]}); LONG[0]=1.; return out
def curls_wild():
    """the same curls as a Super Saiyan 4: black, big and loose, spiked up and back, down to the shoulder blades, one long lock over each shoulder in front"""
    rnd=__import__('random').Random(23); j=lambda v:rnd.uniform(-v,v); out=list(curls_up(3)[:35])
    def fall(a,t,lift,back,wide,low,w,n=8,amp=.8):
        x,z,k=_around(math.radians(a)); q=math.radians(t); r=3.7*k*math.sin(q)**.8; y=-4.8-3.1*math.cos(q); ph=rnd.random()*6.3
        B=[(x*r,y,z*r),(x*(r+lift*math.sin(q)*.9),y-lift,z*(r+lift*math.sin(q)*.6)+.6),(wide*1.1,min(y-lift*.2,-4),back+.8),(wide*1.15,low*.3,back),(wide*1.05,low,back+.9)]; P=[]
        for i in range(n+1):
            f=i/n; c=[math.comb(4,m)*(1-f)**(4-m)*f**m for m in range(5)]; p=[sum(c[m]*B[m][d] for m in range(5)) for d in range(3)]; s=math.sin(ph+f*7.5)*amp*(.3+f)
            P.append((p[0]+s,p[1],p[2]+.4*math.cos(ph+f*7.5)*(.3+f)))
        out.append(_strand(P,[(w*(1-.95*(i/n)**1.9),.8*w*(1-.93*(i/n)**1.8)) for i in range(n)]))
    for i in range(7): a=126+i*18; fall(a+j(3),86,1.8+j(.4),4.6+j(.4),(3-i)*1.5,7.5-abs(i-3)*.9+j(.8),1.45)
    for i in range(6): a=135+i*18; fall(a+j(3),64,3.4+j(.4),5.8+j(.4),(2.5-i)*1.6,5.5-abs(i-2.5)*.9+j(.8),1.5)
    for s in(-1,1):
        for a,t,wide,low in((92,84,5.8,3),(108,86,5.4,6),(112,64,5.2,3.5)): fall(s*(a+j(3)),t,2.6+j(.4),3.8+j(.4),s*wide,low+j(.8),1.35)
        # the lock in front of the shoulder
        out.append(_strand([(s*3.9,-6.2,-1.6),(s*5,-4.6,-2.2),(s*5.2,-2.4,-2.7),(s*4.7,-.2,-3.3),(s*5,1.9,-3.7),(s*4.4,3.9,-3.5),(s*4.6,5.4,-3.6)],[(1,1.2),(1.1,1.1),(1.05,1),(.9,.8),(.7,.6),(.4,.35)]))
        out.append(_strand([(s*4,-5.8,-.2),(s*5.4,-4.2,-.6),(s*5.7,-2,-1.2),(s*5.3,0,-2),(s*5.7,1.8,-2.4)],[(1.1,1.1),(1.1,1),(.85,.8),(.5,.45)]))
    # points that stand out of it at the back and the sides
    for a,y0,far,up,w in((180,-7.2,5.6,5.6,1.5),(150,-7,5.6,5.2,1.45),(-150,-7,5.6,5.4,1.45),(122,-6.8,5,4.8,1.4),(-122,-6.8,5,4.6,1.4),(165,-5,6.4,3.8,1.4),(-165,-5,6.4,4,1.4),(135,-4.8,6,3.4,1.35),(-135,-4.8,6,3.3,1.35),(100,-5.4,4.6,3.8,1.25),(-100,-5.4,4.6,3.6,1.25),(150,-2.6,5.8,1.6,1.2),(-150,-2.6,5.8,1.5,1.2),(180,-2.8,6,1.8,1.25)):
        x,z,k=_around(math.radians(a+j(3))); u=up+j(.4); P=[(x*(3.4*k+far*f**.8)+.35*math.sin(f*6+a),y0-u*f**1.7,z*(3.4*k+far*f**.8)) for f in(0,.2,.4,.6,.8,1)]; out.append(_strand(P,[(w*(1-(i/5)**1.5),.8*w*(1-(i/5)**1.5)) for i in range(5)]))
    out.append(_strand([(1.1,-8.2,-3.9),(1.5,-7.6,-5.2),(.9,-6.3,-5.3),(1.4,-5.2,-4.9),(1,-4.6,-5.2)],[(.7,.5),(.65,.45),(.5,.35),(.3,.25)]))
    out.append({'at':[0,0,0],'rot':[0,0,0],'boxes':[(-4,-8.6,-4,8,2.2,8,.1),(-4,-6.6,-2,8,3.2,6,.12),(-4,-4,1.2,8,4,2.8,.15)],'kids':[]}); return out

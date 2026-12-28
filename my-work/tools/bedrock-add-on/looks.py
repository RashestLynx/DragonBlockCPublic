"""Second half of the builder, run by build.py with its names: race bodies, vehicles, poses, Ki blades, wooden blocks, plants.
Block shapes: in a geometry file and in origin/size boxes +X is WEST; in min/max boxes it is east (Bedrock Wiki, custom fences)."""
from PIL import Image as _I
R3=A+'race/'; _raw={}
from PIL import ImageChops as _C
def raw(n):
    if n not in _raw: _raw[n]=_I.open(R3+n+'.png').convert('RGBA').crop((0,0,64,32))
    return _raw[n]
def stamp(o,s,rgb,at):
    """Tints a layer and lays it over the picture; where nothing was yet, it counts as solid. Alpha under 26 is skipped, as in Java."""
    c=_C.multiply(s.convert('RGB'),_I.new('RGB',s.size,(rgb>>16&255,rgb>>8&255,rgb&255))); al=s.getchannel('A').point(lambda v:0 if v<26 else v); box=(*at,at[0]+s.width,at[1]+s.height); old=o.crop(box)
    empty=old.getchannel('A').point(lambda v:255 if v==0 else 0); m=_I.composite(al.point(lambda v:255 if v else 0),al,empty); new=_I.composite(c,old.convert('RGB'),m).convert('RGBA'); new.putalpha(_C.lighter(old.getchannel('A'),al.point(lambda v:255 if v else 0))); o.paste(new,box)
def layer(o,n,rgb,dy=0): stamp(o,raw(n),rgb,(0,dy))
def face(o,n,rgb): stamp(o,raw(n).crop((0,0,8,8)),rgb,(8,8))
NAM=[(5095183,13796998,12854822),(4566029,14191242,14363435),(4896782,12875121,12920870)]
ARC=[(15460342,16111595,8533141,16550015),(15460342,15188457,287340,16550015),(15460342,10442657,3625381,13125463)]
MAJ=[16757199,16752073,16483508,14383492,11433702,7907292,7916929]
# race bodies hang on the head slot like the hair, a little larger than the player, so that they cover any skin with its outer layer
SK=[{'name':'waist','pivot':[0,12,0]},{'name':'body','parent':'waist','pivot':[0,24,0],'cubes':[{'origin':[-4,12,-2],'size':[8,12,4],'uv':[16,16],'inflate':.3}]},
 {'name':'head','parent':'body','pivot':[0,24,0],'cubes':[{'origin':[-4,24,-4],'size':[8,8,8],'uv':[0,0],'inflate':.55}]},
 {'name':'rightArm','parent':'body','pivot':[-5,22,0],'cubes':[{'origin':[-8,12,-2],'size':[4,12,4],'uv':[40,16],'inflate':.3}]},
 {'name':'leftArm','parent':'body','pivot':[5,22,0],'cubes':[{'origin':[4,12,-2],'size':[4,12,4],'uv':[40,16],'inflate':.3,'mirror':True}]},
 {'name':'rightLeg','pivot':[-1.9,12,0],'cubes':[{'origin':[-3.9,0,-2],'size':[4,12,4],'uv':[0,16],'inflate':.28}]},
 {'name':'leftLeg','pivot':[1.9,12,0],'cubes':[{'origin':[-.1,0,-2],'size':[4,12,4],'uv':[0,16],'inflate':.27,'mirror':True}]}]
PIVOT={'head':(0,24,0),'body':(0,24,0),'rightArm':(-5,22,0),'leftArm':(5,22,0)}; _n=0
def ex(on,u,v,x,y,z,a,h,d,rx,ry,rz):
    global _n; _n+=1; p=PIVOT[on]
    return {'name':'x%d'%_n,'parent':on,'pivot':list(p),'rotation':deg([rx,ry,rz]),'cubes':[{'origin':[r4(p[0]+x),r4(p[1]-y-h),r4(p[2]+z)],'size':[a,h,d],'uv':[u,v+64]}]}
P4=math.pi/4
ANT=[ex('head',24,4,x,y,z,1,1,2,rx,ry,0) for x,ry in((0,-.4363323),(-1,.4363323)) for y,z,rx in((-5,-8,-.3490659),(-8.533,-6.2,.2094395))]
def horns(s):
    l=[ex('head',12,0,-5,-5,-3,1,3,2,-.4014257,0,0),ex('head',12,0,4,-5,-3,1,3,2,-.4014257,0,0)]
    if s<3: l+=[ex('head',8,6,1.5,-11,-3.5,2,4,2,0,0,-P4),ex('head',8,6,-3.5,-11,-3.5,2,4,2,0,0,P4)]
    if s in(1,2): l+=[ex('head',8,6,2.5,-14,-3.5,2,4,2,0,0,.2094395),ex('head',8,6,-4.5,-14,-3.5,2,4,2,0,0,-.2094395)]
    if s==2: l+=[ex('head',0,16,-4,-8,4,8,8,8,0,0,0),ex('head',16,6,-3.5,-11,6.5,2,4,2,0,0,P4),ex('head',16,6,1.5,-11,6.5,2,4,2,0,0,-P4)]
    if s==4:
        t=-2*math.pi/9; l+=[ex('head',8,6,-4.5,-8,-6.5,2,6,2,t,0,math.pi/3),ex('head',8,6,2.5,-8,-6.5,2,6,2,t,0,-math.pi/3),ex('head',8,6,-.5,-10,-8,2,6,2,t,0,.2094395),ex('head',8,6,-1.5,-10,-8,2,6,2,t,0,-.2094395),ex('head',8,6,-2.5,-7,-7.2,5,2,2,-math.pi/6,0,0),
         ex('rightArm',0,6,-6,1,-1,1,5,2,0,0,-math.pi/6),ex('leftArm',0,6,5,1,-1,1,5,2,0,0,math.pi/6),ex('body',8,6,2,-4,3,2,6,2,-.9773844,0,.2094395),ex('body',8,6,-4,-4,3,2,6,2,-.9773844,0,-.2094395)]
    return l
def thicktail():
    l=[]; par='body'; piv=[0,24,0]
    for i,rx in enumerate((-.3,.4,.9,.1,-.5,-.3)):
        piv=[0,piv[1]-(10 if i==0 else 0),piv[2]+(2 if i==0 else 5)]; n='tail%d'%(i+1); l.append({'name':n,'parent':par,'pivot':list(piv),'rotation':deg([rx,0,0]),'cubes':[{'origin':[-2,piv[1]-2,piv[2]],'size':[4,4,6],'uv':[38,86]}]}); par=n
    return l
def bodygeo(n,extra):
    w(RP+'/models/entity/dbc_hair/%s.geo.json'%n,{'format_version':'1.12.0','minecraft:geometry':[{'description':{'identifier':'geometry.dbc.hair_'+n,'texture_width':64,'texture_height':96,'visible_bounds_width':6,'visible_bounds_height':6,'visible_bounds_offset':[0,1,0]},'bones':[dict(b) for b in SK]+extra}]})
def lower(bones):   # the lock texture lies under the skin in one picture
    for b in bones:
        for c in b.get('cubes',[]):
            if isinstance(c['uv'],dict):
                for f in c['uv'].values(): f['uv']=[f['uv'][0],f['uv'][1]+64]
            else: c['uv']=[c['uv'][0],c['uv'][1]+64]
    return bones
bodygeo('nam',ANT)
for i in range(5): bodygeo('arc%d'%i,horns(i)+thicktail())
for i,c in enumerate(hair['majin']): bodygeo('maj%d'%i,lower(locks(c,0,0)))
serial=900; bodygeo('ape',[ex('head',0,8,-2,-3,-8,4,3,4,0,0,0)]+lower(tree(hair['tail'],'body',[0,24,0],0)))
def body_item(n,geo,paint):
    global nh; im=_I.new('RGBA',(64,96),(0,0,0,0)); paint(im,im); w(RP+'/textures/dbc/hair/%s.png'%n,png(im)); hairitem(n,geo,n); nh+=1
def eyes(o,k,f,rgb): face(o,k+'b%d'%f,0xFFFFFF); face(o,k+'l%d'%f,rgb); face(o,k+'r%d'%f,rgb)
FACES=3
for b in list(range(3))+['god','orange']:
    for f in range(FACES):
        def paint(o,im,b=b,f=f):
            c=(16744999,15524763,12854822) if b=='god' else (0xF2952E,0xF4E0B8,0xC8362A) if b=='orange' else NAM[b]; k='nam_%dnam'+str(f)
            for i in range(3): layer(o,k%i,c[i])
            layer(o,k%3,0xFFFFFF); face(o,'nam_4namn%d'%f,c[0]); face(o,'nam_4namm%d'%f,c[0]); eyes(o,'nam_4nam',f,13636110 if b=='god' else 0xD0241C if b=='orange' else 1); face(o,'nam_4namw%d'%f,c[0]); im.paste(_I.new('RGBA',(16,16),(c[0]>>16&255,c[0]>>8&255,c[0]&255,255)),(24,64))
        body_item('nam_%s_%d'%(b,f),'nam',paint)
HORN=[0,0,1,2,3,4,3,3]; SHAPE=[0,0,0,0,1,2,3,1]; SHAPE2=[0,0,0,2,1,3,1,1]
for b in range(3):
    for f in range(FACES):
        for st_ in range(8):
            def paint(o,im,b=b,f=f,s=st_):
                body,c1,c2,c3=ARC[b]; eye=[14617612,14551628,1][f]
                if s==7: body,c1,c2,c3,eye=5526612,12829635,1513239,1513239,13636110
                if s==6: body,c1=0xF6CF52,0xE0A83A
                k='a%d%d'%(SHAPE[s],f); q='b%d%d'%(SHAPE2[s],f)
                for i,c in((1,c1),(2,c2),(3,c3),(0,body),(4,0xFFFFFF)): layer(o,'arc_%d'%i+k,c)
                face(o,'arc_4'+k+'n%d'%f,c1); face(o,'arc_4'+k+'m%d'%f,c1); eyes(o,'arc_4'+k,f%2,eye)
                if s==5: layer(o,'arc_0'+k+'a',body)
                for i,c in((0,body),(1,c1),(2,c2),(3,c3),(4,0xFFFFFF)): layer(o,'arc_%d'%i+q,c,64)
            body_item('arc_%d_%d_%d'%(b,f,st_),'arc%d'%HORN[st_],paint)
msheet=Image.open(A+'textures/entity/hair_majin.png').convert('RGBA').resize((64,32),0)
for g,k in((0,'majin_majin'),(1,'fmajin')):
    for b in list(range(7))+['evil','pure','god']:
        for f in range(FACES):
            def paint(o,im,b=b,f=f,k=k,g=g):
                c={'evil':12561588,'pure':16757199,'god':16744999}[b] if isinstance(b,str) else MAJ[b]; layer(o,k,c); face(o,k+'n%d'%f,c); face(o,k+'m%d'%f,c); eyes(o,k,f,13636110 if b=='god' else 14617612)
                if g:
                    for y in range(20,27):
                        for x in range(16,40): o.putpixel((x,y),(36,36,44,255) if (x+y)%3==0 else (42,42,52,255))
                    for y in range(16,20):
                        for x in range(20,28): o.putpixel((x,y),(42,42,52,255))
                im.paste(tint(msheet,c),(0,64))
            body_item('maj%d_%s_%d'%(g,b,f),'maj%d'%min(g,len(hair['majin'])-1),paint)
for n,fur in(('0',TAIL),('1',16574610),('2',10092390)):
    def paint(o,im,fur=fur):
        layer(o,'oozaru2',fur); layer(o,'oozaru1',11374471); face(o,'oozaru0',0xFFFFFF); t=(fur>>16&255,fur>>8&255,fur&255,255); im.paste(_I.new('RGBA',(64,32),t),(0,64)); im.paste(_I.new('RGBA',(16,8),(174,143,71,255)),(0,72))
    body_item('ape_'+n,'ape',paint)

# ---- vehicles and furniture: shapes from rides.json, drawn as the Java port draws them ----
rides=rd(A+'rides.json')
def ridebones(k,shift,s=1.0,parent=None):
    m=rides[k]; out=[]
    def go(n,par,b):
        p=m['parts'][n]; piv=[b[0]+p['at'][0]*s,b[1]-p['at'][1]*s,b[2]+p['at'][2]*s]; cubes=[]
        for x,y,z,a,h,d,g in p['boxes']:
            if a*h*d==0 and a+h+d==0: continue
            c={'origin':[r4(piv[0]+x*s),r4(piv[1]-(y+h)*s),r4(piv[2]+z*s)],'size':[r4(a*s),r4(h*s),r4(d*s)],'uv':face_uv(p['uv'][0],p['uv'][1],a,h,d,p['mirror'])}
            if g: c['inflate']=r4(g*s)
            cubes.append(c)
        o={'name':'r_'+n.lower(),'pivot':[r4(t) for t in piv],'rotation':deg(p['rot'])}
        if par: o['parent']=par
        if cubes: o['cubes']=cubes
        out.append(o)
        for q in p['kids']: go(q,o['name'],piv)
    for n in m['roots']: go(n,parent,shift)
    return out,m['size']
def geofile(n,bones,size,fmt='1.12.0'): w(RP+'/models/entity/dbc/%s.geo.json'%n,{'format_version':fmt,'minecraft:geometry':[{'description':{'identifier':'geometry.dbc.'+n,'texture_width':size[0],'texture_height':size[1],'visible_bounds_width':8,'visible_bounds_height':8,'visible_bounds_offset':[0,2,0]},'bones':bones}]})
SEAT={'nimbus':.55,'pod':.45,'throne':.75}
for e,k,shift,wd,ht in(('flying_nimbus','nimbus',[3.2,-3.68,0],1.5,.6),('dark_nimbus','nimbus',[3.2,-3.68,0],1.5,.6),('space_pod','pod',[6.4,25.92,0],1.5,1.9),('namekian_throne','throne',[0,24,0],1.2,.8),('saibai_hatched','hatched',[0,24,0],1,1)):
    b,size=ridebones(k,shift); geofile('ride_'+e,b,size); tx={'namekian_throne':'throne','saibai_hatched':'hatched'}.get(e,e); cp(A+'textures/entity/ride/%s.png'%tx,RP+'/textures/dbc/ride/%s.png'%e)
    w(RP+'/entity/dbc/%s.json'%e,{'format_version':'1.10.0','minecraft:client_entity':{'description':{'identifier':'dbc:'+e,'materials':{'default':'entity_alphatest'},'textures':{'default':'textures/dbc/ride/'+e},'geometry':{'default':'geometry.dbc.ride_'+e},'render_controllers':['controller.render.dbc']}}})
    comp={'minecraft:type_family':{'family':['dbc_ride','inanimate']},'minecraft:health':{'value':1000,'max':1000},'minecraft:collision_box':{'width':wd,'height':ht},'minecraft:physics':{'has_gravity':False,'has_collision':True},'minecraft:knockback_resistance':{'value':1.0},'minecraft:pushable':{'is_pushable':False,'is_pushable_by_piston':False},'minecraft:persistent':{},'minecraft:damage_sensor':{'triggers':[{'cause':'all','deals_damage':'no'}]}}
    if k in SEAT: comp['minecraft:rideable']={'seat_count':1,'family_types':['player'],'interact_text':'action.interact.ride.horse','seats':[{'position':[0,SEAT[k],0]}]}
    w(BP+'/entities/%s.json'%e,{'format_version':'1.21.0','minecraft:entity':{'description':{'identifier':'dbc:'+e,'is_summonable':True,'is_spawnable':False},'components':comp}})
    name=L.get('item.dbcport.'+e) or L.get('block.dbcport.'+e) or e.replace('_',' ').title(); lang.append('entity.dbc:%s.name=%s'%(e,name))
    if not icon(e):
        im=_I.open(A+'textures/entity/ride/%s.png'%tx).convert('RGBA').crop((0,0,32,32)).resize((16,16)); w(RP+'/textures/dbc/item/%s.png'%e,png(im)); itemtex[e]='textures/dbc/item/'+e
    item(e,{'minecraft:icon':'dbc:'+e,'minecraft:max_stack_size':1 if k in('nimbus','pod') else 64},name)

# ---- worn in the off hand: halos, the Potara earring. A dead fighter wears the first halo ----
def offhand(n,geo,size,tex_):
    p=BP+'/items/%s.json'%n; o=rd(p); o['minecraft:item']['components']['minecraft:allow_off_hand']=True; w(p,o)
    w(RP+'/attachables/gear/%s.json'%n,{'format_version':'1.10.0','minecraft:attachable':{'description':{'identifier':'dbc:'+n,'materials':{'default':'entity_alphatest'},'textures':{'default':'textures/dbc/gear/'+tex_},'geometry':{'default':'geometry.dbc.'+geo},'render_controllers':['controller.render.dbc']}}})
    b=[{'name':q['name'],'pivot':q['pivot'],**({'parent':q['parent']} if 'parent' in q else {})} for q in SK]; return b
for i in range(3):
    n='vanity_d_%d'%(5+i); cp(A+'textures/entity/gear/halo%d.png'%i,RP+'/textures/dbc/gear/halo%d.png'%i); b=offhand(n,'halo%d'%i,None,'halo%d'%i); on='head' if i==0 else 'body'; q,size=ridebones('halo%d'%i,[0,24,0],1.0,on); geofile('halo%d'%i,b+q,size)
w(RP+'/textures/dbc/gear/potara.png',png(_I.new('RGBA',(16,16),(224,168,24,255)))); b=offhand('potara','potara',None,'potara')
geofile('potara',b+[{'name':'ear','parent':'head','pivot':[0,24,0],'cubes':[{'origin':[x,y,z],'size':s,'uv':[0,0]} for x,y,z,s in((-5.2,26.6,-.6,[1,1,1]),(-5.8,24.6,-1.1,[1,2,2]),(4.2,26.6,-.6,[1,1,1]),(4.8,24.6,-1.1,[1,2,2]))]}],[16,16])

# ---- Ki blade and scythe: held things that glow in the colour of the aura ----
for k,src,s,shift in((1,'blade1',1.3,[-6,12,0]),(2,'blade2',1.0,[-6,12,0])):
    q,size=ridebones(src,[0,0,0],s,'grip'); 
    # both grow away from the hand: the blade down along the arm, the scythe turned across it
    b=[{'name':z['name'],'pivot':z['pivot'],**({'parent':z['parent']} if 'parent' in z else {})} for z in SK]+[{'name':'grip','parent':'rightArm','pivot':[0,0,0]}]
    for z in q:
        z['pivot']=[r4(z['pivot'][i]+(shift[i] if i!=1 else shift[1]+(8 if k==1 else 0))) for i in range(3)]
        for c in z.get('cubes',[]): c['origin']=[r4(c['origin'][i]+(shift[i] if i!=1 else shift[1]+(8 if k==1 else 0))) for i in range(3)]
    b[-1]['pivot']=shift
    if k==2: b[-1]['rotation']=[90,0,0]
    geofile('blade%d'%k,b+q,size)
    for c,rgb in COL.items():
        n='ki_blade%d_%s'%(k,c); w(RP+'/textures/dbc/ki/blade_%s.png'%c,png(_I.new('RGBA',(8,8),(rgb>>16&255,rgb>>8&255,rgb&255,150))))
        itemtex['ki_blade_'+c]='textures/dbc/ki/blade_'+c
        item(n,{'minecraft:icon':'dbc:ki_blade_'+c,'minecraft:max_stack_size':1,'minecraft:hand_equipped':True},'Ki Blade' if k==1 else 'Ki Scythe','none')
        w(RP+'/attachables/gear/%s.json'%n,{'format_version':'1.10.0','minecraft:attachable':{'description':{'identifier':'dbc:'+n,'materials':{'default':'entity_emissive_alpha'},'textures':{'default':'textures/dbc/ki/blade_'+c},'geometry':{'default':'geometry.dbc.blade%d'%k},'render_controllers':['controller.render.dbc_glow']}}})

# ---- the Gammas' ray gun, the same boxes as HairLayer.GUN: white with blue trim (0, Gamma Blaster) or red trim (1, Super Gamma Blast). Worn in the off hand but drawn in the right one, whose item is the Ki control ----
GUN=[(0,-2.5,7,-5,3,7,3),(1,-2,6,-4.5,2,1,2),(1,-1.5,7.5,-6,1,5,1),(1,-3,9,-4,4,3,1),(2,-2,14,-4.5,2,3,2),(1,-2.5,16,-5,3,1,3),(3,-1.5,17,-4,1,1,1),(4,-2,8,-2,2,2,6),(0,-1.5,10,-2,1,2,1)]
def gun_cubes(px,py): return [{'origin':[r4(px+x),r4(py-(y+h)),z],'size':[a,h,d],'uv':{f:{'uv':[c*2+.5,.5],'uv_size':[1,1]} for f in('north','south','east','west','up','down')}} for c,x,y,z,a,h,d in GUN]
for k_,trim in((0,0x2050C8),(1,0xC8202C)):
    im=_I.new('RGBA',(16,2)); im2=[0xF2F2F6,trim,0xC4C6D0,0xFFF2A0,0x26262C]
    for i,c in enumerate(im2): im.paste((c>>16&255,c>>8&255,c&255,255),(i*2,0,i*2+2,2))
    n='gamma_gun_%d'%k_; w(RP+'/textures/dbc/gear/%s.png'%n,png(im)); ic=_I.new('RGBA',(16,16))
    for c,x0,y0,x1,y1 in((im2[0],3,5,10,9),(im2[1],4,4,9,5),(im2[2],10,6,13,8),(im2[1],13,5,14,9),(im2[4],4,9,6,13)): ic.paste((c>>16&255,c>>8&255,c&255,255),(x0,y0,x1,y1))
    w(RP+'/textures/dbc/item/%s.png'%n,png(ic)); itemtex[n]='textures/dbc/item/'+n
    item(n,{'minecraft:icon':'dbc:'+n,'minecraft:max_stack_size':1},'Gamma Ray Gun','none'); b=offhand(n,'gamma_gun',None,n)
    at=RP+'/attachables/gear/%s.json'%n; o=rd(at); o['minecraft:attachable']['description'].update({'animations':{'straight':'animation.dbc.gun_first_person'},'scripts':{'animate':[{'straight':'c.is_first_person'}]}}); w(at,o)
# With something in the hand the arm of the first-person view hangs straight down and only the body turns with the eyes: the gun is swung forward from the shoulder, upright, and a little lower so that it does not cover the crosshair
w(RP+'/animations/dbc_gun.json',{'format_version':'1.8.0','animations':{'animation.dbc.gun_first_person':{'loop':True,'bones':{'gun':{'rotation':[-90,0,0],'position':[0,-3.5,0]}}}}})
geofile('gamma_gun',b+[{'name':'gun','parent':'rightArm','pivot':[-5,22,0],'cubes':gun_cubes(-5,22)}],[16,2])
# Gamma 1 and Gamma 2 themselves: the gun is a second shape on the same arm, shown while dbc:gun is on
for i_,k_ in(('gamma1',1),('gamma2',0)):
    g=rd(RP+'/models/entity/dbc/%s.geo.json'%i_)['minecraft:geometry'][0]; arm=next(q for q in g['bones'] if q['name']=='p2'); assert arm['pivot'][:2]==[-5,22],arm['pivot']
    geofile('gun_'+i_,[{x:v for x,v in q.items() if x!='cubes'} for q in g['bones']]+[{'name':'gun','parent':'p2','pivot':[-5,22,0],'cubes':gun_cubes(-5,22)}],[16,2])
    q=RP+'/entity/dbc/%s.json'%i_; o=rd(q); d_=o['minecraft:client_entity']['description']; d_['geometry']['gun']='geometry.dbc.gun_'+i_; d_['textures']['gun']='textures/dbc/gear/gamma_gun_%d'%k_; d_['render_controllers'].append({'controller.render.dbc_gun':"q.property('dbc:gun')"}); w(q,o)
    q=BP+'/entities/%s.json'%i_; o=rd(q); o['minecraft:entity']['description']['properties']={'dbc:gun':{'type':'bool','default':False,'client_sync':True}}; w(q,o)
w(RP+'/render_controllers/dbc_gun.json',{'format_version':'1.8.0','render_controllers':{'controller.render.dbc_gun':{'geometry':'geometry.gun','materials':[{'*':'material.default'}],'textures':['texture.gun']}}})

# ---- poses: the same angles as in the Java port ----
G=lambda *a:[r4(math.degrees(v)) for v in a]
HX,HY='query.target_x_rotation','query.target_y_rotation'
def toward(x,y): return ['%s+%s'%(r4(math.degrees(x)),HX),'%s+%s'%(r4(math.degrees(y)),HY),0]
POSE={'charge':{'rightArm':G(.35,0,.12),'leftArm':G(-.75,.95,0),'rightLeg':G(.35,0,0),'leftLeg':G(-.35,0,0)},
 'fire':{'rightArm':toward(-1.5708,-.32),'leftArm':toward(-1.5708,.32),'rightLeg':G(.45,0,0),'leftLeg':G(-.35,0,0)},
 'raise':{'rightArm':G(-2.95,0,.2),'leftArm':G(-2.95,0,-.2)},'ready':{'rightArm':toward(-1.2,-.45),'leftArm':toward(-1.2,.45),'rightLeg':G(.3,0,0),'leftLeg':G(-.3,0,0)},
 'guard':{'rightArm':G(-1.75,-.75,0),'leftArm':G(-1.55,.75,0)},'fly':{'rightArm':G(.25,0,.3),'leftArm':G(.25,0,-.3),'rightLeg':G(.12,0,0),'leftLeg':G(.35,0,0)},'power':{'rightArm':G(-.2,0,.55),'leftArm':G(-.2,0,-.55),'rightLeg':G(0,0,.12),'leftLeg':G(0,0,-.12)}}
POSE.update({'gun0':{'rightArm':toward(-1.5708,0),'rightLeg':G(.35,0,0),'leftLeg':G(-.3,0,0)},'gun1':{'rightArm':toward(-1.5708,-.3),'leftArm':toward(-1.5,.55),'rightLeg':G(.35,0,0),'leftLeg':G(-.3,0,0)},'gun_npc':{'p2':toward(-1.5708,0)}})
for side,m in(('a',1),('b',-1)):
    near,far=('leftArm','rightArm') if m>0 else ('rightArm','leftArm'); inn,out_=('leftLeg','rightLeg') if m>0 else ('rightLeg','leftLeg')
    POSE['dance0'+side]={near:G(0,0,m*1.55),far:G(0,0,-m*1.55),inn:G(0,0,m*.25),out_:G(0,0,-m*.25)}
    POSE['dance1'+side]={near:G(-.9,0,-m*.9),far:G(0,0,-m*1.5),inn:G(-1.1,0,-m*.2),'head':G(0,0,-m*.25)}
    POSE['dance2'+side]={near:G(0,0,-m*2.0),far:G(0,0,m*3.5),inn:G(0,0,-m*.05),out_:G(0,0,m*.55),'body':G(0,0,-m*.12),'head':G(0,0,m*.3)}
# a: the partner is on the left-hand side. The masters who fuse stand on the right, so they take a; their parts have other names
for k_ in('gokumaster','mastervegeta','gohanmaster','trunksfuturemaster','masterpiccolo'):
    ps=models[k_]['parts']; nm={(-5,2):'rightArm',(5,2):'leftArm',(-2,12):'rightLeg',(2,12):'leftLeg'}
    for s_ in range(3):
        q=POSE['dance%da'%s_]; o_={}
        for i,x in enumerate(ps):
            b=nm.get((x['at'][0],x['at'][1])) if x['p']<0 else None
            if b in q: o_['p%d'%i]=q[b]
        assert len(o_)>=2,k_; POSE['dance%d_%s'%(s_,k_)]=o_
# what opponents do with their arms during their own attacks (Fighter.ARMS_*, FighterRenderer.arms): 1 is the left arm, -1 the right
from arms import arms_of
ARMS={}; ARMS_SEEN={}
for n_,m_ in models.items():
    a_=arms_of(m_['parts'])
    if not a_: continue
    if a_ not in ARMS_SEEN:
        z_=ARMS_SEEN[a_]=len(ARMS_SEEN)
        POSE['arms1_%d'%z_]={'p%d'%i:G(-.75,.95,0) if s>0 else G(.35,0,.12) for i,s in a_}
        POSE['arms2_%d'%z_]={'p%d'%i:G(-2.95,0,-.2*s) for i,s in a_}
        POSE['arms3_%d'%z_]={'p%d'%i:toward(-1.5708,.32*s) for i,s in a_}
        POSE['arms5_%d'%z_]={'p%d'%i:G(-2.3,.75*s,0) for i,s in a_}
        POSE['arms4_%d'%z_]={'p%d'%i:toward(-1.5708,0) for i,s in a_ if s<0}
    ARMS[ids[n_]]=ARMS_SEEN[a_]
w(BP+'/scripts/arms.js','export const ARMS='+json.dumps(ARMS,separators=(',',':'))+';\n')
w(RP+'/animations/dbc_poses.json',{'format_version':'1.8.0','animations':{'animation.dbc.pose_'+k:{'animation_length':.6,'override_previous_animation':True,'bones':{b:{'rotation':v} for b,v in q.items()}} for k,q in POSE.items()}})

# ---- body size: Minecraft's own player with size steps of a twentieth added ----
pl=rd(HERE+'/src/player.json'); pe=pl['minecraft:entity']; SIZES=range(10,64)
pe.setdefault('component_groups',{}).update({'dbc:size_%d'%i:{'minecraft:scale':{'value':r4(i/20)}} for i in SIZES}); ev=pe.setdefault('events',{})
for i in SIZES: ev['dbc:size_%d'%i]={'add':{'component_groups':['dbc:size_%d'%i]}}; ev['dbc:unsize_%d'%i]={'remove':{'component_groups':['dbc:size_%d'%i]}}
w(BP+'/entities/player.json',pl)

# ---- shaped blocks ----
F='1.26.70'
def shape(n,mats,geo,hard=2,extra=None,desc=None,perms=None,col=None,sel=None,light=0,cat='construction',loot=False,name=None):
    if n in made: MEM.pop(BP+'/blocks/%s.json'%n,None)
    else: lang.append('tile.dbc:%s.name=%s'%(n,name or L.get('block.dbcport.'+n,n.replace('_',' ').title())))
    one=next((m for m in('blend','alpha_test') if any(v[1]==m for v in mats.values())),'opaque'); mats={k:(v[0],one) for k,v in mats.items()} # the game allows one way of drawing per block
    made.add(n); c={'minecraft:geometry':geo,'minecraft:material_instances':{k:{'texture':v[0],'render_method':v[1]} for k,v in mats.items()},'minecraft:destructible_by_mining':{'base_time_to_destroy':hard} if hard>=0 else False,'minecraft:destructible_by_explosion':{'explosion_resistance':max(0,hard)*3} if hard>=0 else False,'minecraft:light_dampening':0}
    if col is not None: c['minecraft:collision_box']=col
    if sel is not None: c['minecraft:selection_box']=sel
    if light: c['minecraft:light_emission']=light
    if loot: c['minecraft:loot']='loot_tables/dbc_empty.json'
    c.update(extra or {}); b={'description':{'identifier':'dbc:'+n,'menu_category':{'category':cat},**(desc or {})},'components':c}
    if perms: b['permutations']=perms
    w(BP+'/blocks/%s.json'%n,{'format_version':F,'minecraft:block':b})
w(BP+'/loot_tables/dbc_empty.json',{'pools':[]})
bgeo=[]
def geo_block(n,bones,tw=16,th=16):   # bones: name -> boxes in world sixteenths [x0,y0,z0,x1,y1,z1], optionally {face: material}
    out=[]
    for k,bs in bones.items():
        cubes=[]
        for q in bs:
            x0,y0,z0,x1,y1,z1=q[:6]; mt=q[6] if len(q)>6 else {}; u={}
            for f in('north','south','east','west','up','down'):
                a,h=(z1-z0,y1-y0) if f in('east','west') else (x1-x0,z1-z0) if f in('up','down') else (x1-x0,y1-y0)
                us=z0 if f in('east','west') else x0; vs=z0 if f in('up','down') else 16-y1
                u[f]={'uv':[r4(max(0,min(us,16-a))),r4(max(0,min(vs,16-h)))],'uv_size':[r4(a),r4(h)]}
                if f in mt: u[f]['material_instance']=mt[f]
            cubes.append({'origin':[r4(8-x1),r4(y0),r4(z0-8)],'size':[r4(x1-x0),r4(y1-y0),r4(z1-z0)],'uv':u})
        out.append({'name':k,'pivot':[0,0,0],'cubes':cubes})
    bgeo.append({'description':{'identifier':'geometry.dbc.block_'+n,'texture_width':tw,'texture_height':th,'visible_bounds_width':2,'visible_bounds_height':2.5,'visible_bounds_offset':[0,.75,0]},'bones':out}); return 'geometry.dbc.block_'+n
mm=lambda bs:[{'min':[r4(v) for v in b[:3]],'max':[r4(v) for v in b[3:6]]} for b in bs]
def os_(b): return {'origin':[r4(8-b[3]),b[1],r4(b[2]-8)],'size':[r4(b[3]-b[0]),b[4]-b[1],r4(b[5]-b[2])]}
DN=['south','west','north','east']; Q="q.block_state('%s')"; is_=lambda s,v:(Q%s+("=='%s'"%v if isinstance(v,str) else '==%s'%str(v).lower()))
plank=lambda t:{'*':(tex('dbcport:block/'+t),'opaque')}
WOOD=[(x+'_',x+'_planks') for x in('sakura','mahogany','maple')]+[('colored_stone_','colored_stone_0')]
# slabs
LOW=[0,0,0,16,8,16]; HIGH=[0,8,0,16,16,16]; sl=geo_block('slab_low',{'b':[LOW]}); sh_=geo_block('slab_high',{'b':[HIGH]})
# stairs: eighths of a block. Direction = the high side; left and right as seen by whoever climbs
def oct_(d,corner,up):
    fx,fz={'south':(0,1),'west':(-1,0),'north':(0,-1),'east':(1,0)}[d]; lx,lz=fz,-fx; cells=set()
    for a in(1,-1):
        for b in(1,-1):   # a: forward, b: left
            on={'none':a>0,'inner_left':a>0 or b>0,'inner_right':a>0 or b<0,'outer_left':a>0 and b>0,'outer_right':a>0 and b<0}[corner]
            if on: cells.add((a*fx+b*lx,a*fz+b*lz))
    y0,y1=(0,8) if up else (8,16); bs=[HIGH if up else LOW]
    if len(cells)>=2:   # whole halves first, so that few boxes are needed
        for h in([(-1,-1),(1,-1)],[(-1,1),(1,1)],[(-1,-1),(-1,1)],[(1,-1),(1,1)]):
            if set(h)<=cells: xs=[c[0] for c in h]; zs=[c[1] for c in h]; bs.append([0 if -1 in xs else 8,y0,0 if -1 in zs else 8,16 if 1 in xs else 8,y1,16 if 1 in zs else 8]); cells-=set(h); break
    for x,z in sorted(cells): bs.append([0 if x<0 else 8,y0,0 if z<0 else 8,8 if x<0 else 16,y1,8 if z<0 else 16])
    return bs
CORN=['none','inner_left','inner_right','outer_left','outer_right']; ST={}; seen_={}
for up in(0,1):
    for d in DN:
        for c in CORN:
            b=oct_(d,c,up); k=json.dumps(sorted(b)); 
            if k not in seen_: seen_[k]=geo_block('stairs_%d'%len(seen_),{'b':b})
            ST[(up,d,c)]=(seen_[k],b)
stairs_all=[{'name':'dbc:'+p+'stairs'} for p,_ in WOOD]+['minecraft:oak_stairs']
RAIL={'north':[(7,0,9,7)],'south':[(7,9,9,16)],'west':[(0,7,7,9)],'east':[(9,7,16,9)]}
fence=geo_block('fence_full',{'post':[[6,0,6,10,16,10]],**{k+'_rails':[[x0,y,z0,x1,y+3,z1] for x0,z0,x1,z1 in v for y in(6,12)] for k,v in RAIL.items()}})
SIDE4=('north','south','west','east')
def joined(h,lo,hi):
    out=[]
    for i in range(1,16):
        on=[s for j,s in enumerate(SIDE4) if i>>j&1]; b=[[0 if 'west' in on else lo,0,lo,16 if 'east' in on else hi,h,hi]] if 'west' in on or 'east' in on else []
        if 'north' in on or 'south' in on: b.append([lo,0,0 if 'north' in on else lo,hi,h,16 if 'south' in on else hi])
        out.append({'condition':' && '.join(is_('minecraft:connection_'+s,s in on) for s in SIDE4),'components':{'minecraft:collision_box':mm(b),'minecraft:selection_box':os_([min(q[0] for q in b),0,min(q[2] for q in b),max(q[3] for q in b),16,max(q[5] for q in b)])}})
    return out
CONN={'traits':{'minecraft:connection':{'enabled_states':['minecraft:cardinal_connections']}}}
def linked(g,suffix): return {'identifier':g,'bone_visibility':{s+suffix:Q%('minecraft:connection_'+s) for s in SIDE4}}
def gate(axis,op):
    b=[[0,5,7,2,16,9],[14,5,7,16,16,9]]
    if not op: b+=[[6,6,7,8,15,9],[8,6,7,10,15,9]]+[[x,y,7,x+4,y+3,9] for x in(2,10) for y in(6,12)]
    else:
        for x in(0,14): b+=[[x,6,13,x+2,15,15],[x,6,9,x+2,9,13],[x,12,9,x+2,15,13]]
    if axis=='west': b=[[16-z1,y0,x0,16-z0,y1,x1] for x0,y0,z0,x1,y1,z1 in b]
    if axis=='north': b=[[16-x1,y0,16-z1,16-x0,y1,16-z0] for x0,y0,z0,x1,y1,z1 in b]
    if axis=='east': b=[[z0,y0,16-x1,z1,y1,16-x0] for x0,y0,z0,x1,y1,z1 in b]
    return b
GT={(d,o):geo_block('gate_%s_%d'%(d,o),{'b':gate(d,o)}) for d in DN for o in(0,1)}
FACE={'traits':{'minecraft:placement_direction':{'enabled_states':['minecraft:cardinal_direction']}}}
OPEN={**FACE,'states':{'dbc:open':[False,True]}}
for pre,t in WOOD:
    m=plank(t); hard=1.5 if 'stone' in pre else 2
    shape(pre+'slab',m,sl,hard,desc={'traits':{'minecraft:placement_position':{'enabled_states':['minecraft:vertical_half']}}},col=mm([LOW]),sel=os_(LOW),perms=[{'condition':is_('minecraft:vertical_half','top'),'components':{'minecraft:geometry':sh_,'minecraft:collision_box':mm([HIGH]),'minecraft:selection_box':os_(HIGH)}}])
    g,b=ST[(0,'south','none')]
    shape(pre+'stairs',m,g,hard,col=mm(b),desc={'traits':{'minecraft:placement_direction':{'enabled_states':['minecraft:corner_and_cardinal_direction'],'blocks_to_corner_with':stairs_all},'minecraft:placement_position':{'enabled_states':['minecraft:vertical_half']}}},
     perms=[{'condition':' && '.join((is_('minecraft:cardinal_direction',d),is_('minecraft:corner',c),is_('minecraft:vertical_half','top' if up else 'bottom'))),'components':{'minecraft:geometry':x[0],'minecraft:collision_box':mm(x[1])}} for (up,d,c),x in ST.items()])
    shape(pre+'fence',m,linked(fence,'_rails'),hard+1,desc=CONN,col=mm([[6,0,6,10,24,10]]),sel=os_([6,0,6,10,16,10]),perms=joined(24,6,10),extra={'tag:minecraft:has_fence_connections':{}} if False else None)
    if 'stone' in pre: continue
    shape(pre+'fence_gate',m,GT[('south',0)],2,desc=OPEN,extra={'dbc:gate':{}},col=mm([[0,0,6,16,24,10]]),perms=[{'condition':is_('minecraft:cardinal_direction',d)+' && '+is_('dbc:open',bool(o)),'components':{'minecraft:geometry':GT[(d,o)],'minecraft:collision_box':False if o else mm([[0,0,6,16,24,10] if d in('south','north') else [6,0,0,10,24,16]]),'minecraft:selection_box':os_([0,0,6,16,16,10] if d in('south','north') else [6,0,0,10,16,16])}} for d in DN for o in(0,1)])
made-={'colored_stone_stairs_'+d for d in('east','north','south')}
for d in('east','north','south'):
    MEM.pop(BP+'/blocks/colored_stone_stairs_%s.json'%d,None)
lang[:]=[l for l in lang if not l.startswith('tile.dbc:colored_stone_stairs_')]
# paper walls
pane=geo_block('pane',{'post':[[7,0,7,9,16,9,{f:'edge' for f in('north','south','east','west','up','down')}]],'north_side':[[7,0,0,9,16,7,{f:'edge' for f in('north','south','up','down')}]],'south_side':[[7,0,9,9,16,16,{f:'edge' for f in('north','south','up','down')}]],'west_side':[[0,0,7,7,16,9,{f:'edge' for f in('east','west','up','down')}]],'east_side':[[9,0,7,16,16,9,{f:'edge' for f in('east','west','up','down')}]]})
for wd_ in('sakura','mahogany'):
    for n in bs:
        if n.startswith(wd_+'_paper_wall_'): shape(n,{'*':(tex('dbcport:block/'+n),'alpha_test'),'edge':(tex('dbcport:block/%s_planks'%wd_),'opaque')},linked(pane,'_side'),.5,desc=CONN,col=mm([[7,0,7,9,16,9]]),sel=os_([7,0,7,9,16,9]),perms=joined(16,7,9))
# plants
SOIL=['minecraft:grass_block','minecraft:dirt','minecraft:coarse_dirt','minecraft:podzol','minecraft:mycelium','minecraft:farmland','minecraft:moss_block','dbc:namek_grass','dbc:namek_dirt']
on=lambda l:{'minecraft:placement_filter':{'conditions':[{'allowed_faces':['up'],'block_filter':l}]}}
def croptex(n): return tex('dbcport:block/'+n)
for x in('sakura','mahogany','maple','namek'):
    m=model(x+'_sapling')['textures']; t=m.get('cross') or m.get('all'); t=t if isinstance(t,str) else t['sprite']; shape(x+'_sapling',{'*':(tex(t),'alpha_test')},'minecraft:geometry.cross',0,col=False,sel=os_([2,0,2,14,12,14]),extra={**on(SOIL),'dbc:sapling':{'wood':x}},cat='nature')
shape('wild_medical_moss',{'*':(croptex('medical_moss_3'),'alpha_test')},'minecraft:geometry.cross',0,col=False,sel=os_([2,0,2,14,10,14]),extra={**on(SOIL),'dbc:moss':{}},cat='nature',loot=True)
AGE=[0,0,1,1,2,2,2,3]; shape('medical_moss_crop',{'*':(croptex('medical_moss_0'),'alpha_test')},'minecraft:geometry.cross',0,col=False,sel=os_([0,0,0,16,6,16]),desc={'states':{'dbc:age':list(range(8))}},extra={**on(['minecraft:farmland']),'dbc:crop':{}},cat='none',loot=True,perms=[{'condition':is_('dbc:age',i),'components':{'minecraft:material_instances':{'*':{'texture':croptex('medical_moss_%d'%a),'render_method':'alpha_test'}}}} for i,a in enumerate(AGE)])
# Power Pole, Medical Pod door, gravity machine that lights up
def elems(n,turn=0):   # a Java model with its own texture places
    im=16; bs_=[]
    for e in model(n)['elements']:
        a,b=e['from'],e['to']; c={'origin':[r4(8-b[0]),r4(a[1]),r4(a[2]-8)],'size':[r4(b[i]-a[i]) for i in range(3)],'uv':{}}
        for f,q in e['faces'].items(): u=q['uv']; c['uv'][f]={'uv':[r4(u[0]),r4(u[1])],'uv_size':[r4(u[2]-u[0]),r4(u[3]-u[1])]}
        bs_.append(c)
    k='%s_%d'%(n,turn); bgeo.append({'description':{'identifier':'geometry.dbc.block_'+k,'texture_width':16,'texture_height':16,'visible_bounds_width':2,'visible_bounds_height':2.5,'visible_bounds_offset':[0,.75,0]},'bones':[{'name':'b','pivot':[0,8,0],'rotation':[0,turn,0],'cubes':bs_}]}); return 'geometry.dbc.block_'+k
shape('power_pole_block',{'*':(tex('dbcport:block/power_pole'),'alpha_test')},elems('power_pole'),-1,sel=os_([7,0,7,9,16,9]),col=mm([[7.5,0,7.5,8.5,16,8.5]]),cat='none',loot=True,extra={'dbc:pole':{}})
PD={}
for d,t in(('south',0),('west',90),('north',180),('east',270)):
    for o in(0,1): PD[(d,o)]=elems('medical_pod_door_open' if o else 'medical_pod_door',t)
bx=lambda d:[0,0,6,16,16,10] if d in('south','north') else [6,0,0,10,16,16]
shape('medical_pod_door',{'*':(tex('dbcport:block/medical_pod_door'),'alpha_test')},PD[('south',0)],1.5,desc=OPEN,extra={'dbc:gate':{'sound':'pod_door'}},perms=[{'condition':is_('minecraft:cardinal_direction',d)+' && '+is_('dbc:open',bool(o)),'components':{'minecraft:geometry':PD[(d,o)],'minecraft:collision_box':False if o else mm([bx(d)]),'minecraft:selection_box':os_(bx(d))}} for d in DN for o in(0,1)])
gm=lambda k:{f:(tex('dbcport:block/gravity_device%s_%s'%(k,f)),'opaque') for f in('up','down','west','north','east','south')}
mats={'*':gm('')['north'],**gm('')}; lit={'*':gm('_on')['north'],**gm('_on')}
shape('gravity_device',mats,'minecraft:geometry.full_block',2,desc={'states':{'dbc:lit':[False,True]}},perms=[{'condition':is_('dbc:lit',True),'components':{'minecraft:light_emission':10,'minecraft:material_instances':{k:{'texture':v[0],'render_method':v[1]} for k,v in lit.items()}}}])
w(RP+'/models/blocks/dbc_shapes.geo.json',{'format_version':'1.21.0','minecraft:geometry':bgeo})
# the original's own tree shapes, for the saplings
TREES={}
for l in open(J+'/dbcport/trees.txt',encoding='utf-8'):
    if '|' not in l: continue
    k,q=l.strip().split('|')[:2]; t=[]
    for s in q.split():
        if s.endswith('air'): continue
        x,y,z=map(int,s[:-1].split(',')); t.append([x,y-1,z,1 if s[-1]=='W' else 0])
    TREES.setdefault(k,[]).append(sorted(t,key=lambda c:-c[3]))

# ---- the bucket of medical liquid and the five music discs (played by the script: a jukebox takes no foreign discs) ----
SONGS=rd(A+'lang/en_us.json')
for e in ['medical_liquid_bucket']+['music_disc_%d'%i for i in range(1,6)]:
    cp(A+'textures/item/%s.png'%e,RP+'/textures/dbc/item/%s.png'%e); itemtex[e]='textures/dbc/item/'+e; disc=e[-1] if 'disc' in e else ''
    item(e,{'minecraft:icon':'dbc:'+e,'minecraft:max_stack_size':1,**({'minecraft:rarity':'rare'} if disc else {})},'Bucket of Medical Liquid' if not disc else 'Music Disc\n§7'+SONGS['jukebox_song.dbcport.dbc'+disc])

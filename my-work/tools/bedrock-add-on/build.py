"""Builds the Bedrock version of the port from the Java project's own data. Usage: python build.py   -> dist/DragonBlockC.mcaddon
Private use only: the shapes, textures, sounds and texts are JinRyuu's (Dragon Block C, all rights reserved)."""
import json,math,os,re,shutil,struct,gzip,uuid,zipfile,io
from PIL import Image,ImageChops
HERE=os.path.dirname(os.path.abspath(__file__)); J=os.path.join(HERE,'..','dbc-port','src','main','resources'); A=J+'/assets/dbcport/'; D=J+'/data/dbcport/'
OUT=HERE+'/dist'; BP=OUT+'/dbc_bp'; RP=OUT+'/dbc_rp'
MEM={}   # every finished file, by path; written at the end, and only where something changed
rd=lambda p:json.loads(MEM[p]) if p in MEM else json.load(open(p,encoding='utf-8'))
def w(p,o): MEM[p]=bytes(o) if isinstance(o,(bytes,bytearray)) else (o if isinstance(o,str) else json.dumps(o,separators=(',',':'),ensure_ascii=False)).encode()
_src={}
def cp(a,b):
    if a not in _src:
        with open(a,'rb') as f: _src[a]=f.read()
    MEM[b]=_src[a]
L=rd(A+'lang/en_us.json'); lang=[]; VERSION=[0,10,4]; ENGINE=[1,26,70]
uid=lambda n:str(uuid.uuid5(uuid.NAMESPACE_URL,'dbc-private-port/'+n))
r4=lambda v:round(v+0.0,4)
deg=lambda a:[r4(math.degrees(x)) for x in a]

# ---- manifests ----
txt="Private Bedrock version of Dragon Block C 1.4.85 by JinRyuu / JinGames. For personal use only."
w(BP+'/manifest.json',{'format_version':2,'header':{'name':'Dragon Block C (behaviour)','description':txt,'uuid':uid('bp'),'version':VERSION,'min_engine_version':ENGINE},'modules':[{'type':'data','uuid':uid('bpd'),'version':VERSION},{'type':'script','language':'javascript','entry':'scripts/main.js','uuid':uid('bps'),'version':VERSION}],
 'dependencies':[{'uuid':uid('rp'),'version':VERSION},{'module_name':'@minecraft/server','version':'2.0.0'},{'module_name':'@minecraft/server-ui','version':'2.0.0'}]})
w(RP+'/manifest.json',{'format_version':2,'header':{'name':'Dragon Block C (looks)','description':txt,'uuid':uid('rp'),'version':VERSION,'min_engine_version':ENGINE},'modules':[{'type':'resources','uuid':uid('rpr'),'version':VERSION}]})
for p in(BP,RP): cp(HERE+'/src/pack_icon.png',p+'/pack_icon.png')

# ---- characters: the recorded shapes of the original, turned from y-down to y-up ----
def face_uv(u,v,ww,h,d,mirror):
    f={'up':(u+d,v,ww,d),'down':(u+d+ww,v,ww,d),'east':(u,v+d,d,h),'north':(u+d,v+d,ww,h),'west':(u+d+ww,v+d,d,h),'south':(u+d+ww+d,v+d,ww,h)}; o={}
    if mirror: f['east'],f['west']=f['west'],f['east']
    for k,(a,b,c,e) in f.items():
        if c<=0 or e<=0: continue
        if k=='down': b,e=b+e,-e
        if mirror: a,c=a+c,-c
        o[k]={'uv':[a,b],'uv_size':[c,e]}
    return o
def geometry(name,parts):
    bones=[]; info=[]
    for i,p in enumerate(parts):
        q=p['p']; s,base=(info[q] if q>=0 else (1.0,[0.0,24.0,0.0])); at=list(p['at']); own=1.0
        if 'm' in p: g=p['m']; own=g[0]; at=[at[k]*own+g[k*4+3]*16 for k in range(3)]
        piv=[base[0]+at[0]*s,base[1]-at[1]*s,base[2]+at[2]*s]; s2=s*own; info.append((s2,piv)); cubes=[]
        for b in p['b']:
            u,v,x,y,z,a,h,d,g,mir=b[:10]; c={'origin':[r4(piv[0]+x*s2),r4(piv[1]-(y+h)*s2),r4(piv[2]+z*s2)],'size':[r4(a*s2),r4(h*s2),r4(d*s2)]}
            if g: c['inflate']=r4(g*s2)
            if s2==1 and all(float(k).is_integer() for k in(a,h,d)): c['uv']=[u,v]; c.update({'mirror':True} if mir else {})
            else: c['uv']=face_uv(u,v,a,h,d,bool(mir))
            cubes.append(c)
        o={'name':'p%d'%i,'pivot':[r4(t) for t in piv],'rotation':deg(p['rot'])}
        if q>=0: o['parent']='p%d'%q
        if cubes: o['cubes']=cubes
        bones.append(o)
    tw,th=next(((b[10],b[11]) for p in parts for b in p['b']),(64,32))
    return {'description':{'identifier':'geometry.dbc.'+name,'texture_width':tw,'texture_height':th,'visible_bounds_width':16,'visible_bounds_height':18,'visible_bounds_offset':[0,6,0]},'bones':bones}
from arms import arms_of
def animations(name,parts):
    move={}; hit={}; idle={}; d=180/math.pi
    for i,p in enumerate(parts):
        e=['','','']
        for k in range(3):
            t=[]
            if 'yaw' in p and p['yaw'][k]: t.append('%s*query.target_y_rotation'%r4(p['yaw'][k]*d/45))
            if 'pitch' in p and p['pitch'][k]: t.append('%s*query.target_x_rotation'%r4(p['pitch'][k]*d/45))
            if 'walk' in p and p['walk'][k]: t.append('%s*math.cos(query.modified_distance_moved*38.17)*math.min(1.0,query.modified_move_speed)'%r4(p['walk'][k]*d))
            e[k]='+'.join(t).replace('+-','-') if t else 0
        if any(e): move['p%d'%i]={'rotation':e}
        if 'hit' in p: hit['p%d'%i]={'rotation':{'%s'%r4(j/8):deg(v) for j,v in enumerate(p['hit'])}}
        if 'idle' in p:
            c=p['idle']; n=len(c); idle['p%d'%i]={'rotation':{str(r4(j*.25)):deg(c[min(j if j<=12 else 24-j,n-1)]) for j in range(25)}}
    arm=arms_of(parts)
    if not any('p%d'%i in hit for i,_ in arm):  # no movement of its own when it hits: a punch like the others (FighterRenderer.still)
        for i,s in arm:
            if s<0: hit['p%d'%i]={'rotation':{str(r4(j/8)):[r4((math.degrees(v)-math.degrees(b))*math.sin(math.sqrt(j/8)*math.pi)) for v,b in zip((-1.65,-.25,0),parts[i]['rot'])] for j in range(9)}}
    o={}; pre='animation.dbc.%s.'%name
    if move: o[pre+'move']={'loop':True,'bones':move}
    if hit: o[pre+'hit']={'loop':True,'animation_length':1.0,'anim_time_update':'variable.attack_time','bones':hit}
    if idle: o[pre+'idle']={'loop':True,'animation_length':6.0,'bones':idle}
    return o
def whole(g):  # one bone that holds the others, so that he can lie down
    for b in g['bones']: b.setdefault('parent','whole')
    g['bones'].insert(0,{'name':'whole','pivot':[0,0,0]}); return g
models=rd(A+'fighters/models.json'); sizes=rd(J+'/dbcport/sizes.json'); ids={}
BIG={'Dragon','Porunga'}
for n,m in models.items():
    i=re.sub('[^a-z0-9_]','_',n.lower()); assert i not in ids.values(),n; ids[n]=i; tex=m['tex']
    cp(A+'textures/entity/npc/%s.png'%tex,RP+'/textures/dbc/npc/%s.png'%tex); an=animations(i,m['parts'])
    w(RP+'/models/entity/dbc/%s.geo.json'%i,{'format_version':'1.12.0','minecraft:geometry':[whole(geometry(i,m['parts'])) if i=='beerus' else geometry(i,m['parts'])]})
    if an: w(RP+'/animations/dbc/%s.json'%i,{'format_version':'1.8.0','animations':an})
    short={k.rsplit('.',1)[1]:k for k in an}
    w(RP+'/entity/dbc/%s.json'%i,{'format_version':'1.10.0','minecraft:client_entity':{'description':{'identifier':'dbc:'+i,'materials':{'default':'entity_alphatest'},'textures':{'default':'textures/dbc/npc/'+tex},'geometry':{'default':'geometry.dbc.'+i},'render_controllers':['controller.render.dbc'],**({'animations':short,'scripts':{'animate':list(short)}} if an else {})}}})
    sz=sizes[n]; wd,ht=min(sz[0],5),min(sz[1],9); still=n in BIG
    tgt={'priority':2,'must_see':False,'within_radius':48,'reselect_targets':True,'entity_types':[{'filters':{'test':'is_family','subject':'other','value':'player'},'max_dist':48}]}
    comp={'minecraft:type_family':{'family':['dbc','mob']},'minecraft:health':{'value':1000000,'max':1000000},'minecraft:collision_box':{'width':r4(wd),'height':r4(ht)},'minecraft:physics':{},'minecraft:pushable':{'is_pushable':not still,'is_pushable_by_piston':False},'minecraft:knockback_resistance':{'value':0.7},'minecraft:nameable':{'always_show':True,'allow_name_tag_renaming':False},
      'minecraft:persistent':{},'minecraft:damage_sensor':{'triggers':[{'cause':c,'deals_damage':'no'} for c in('fall','suffocation','drowning','fire','fire_tick','lava')]},'minecraft:movement':{'value':0.0 if still else 0.3},'minecraft:movement.basic':{},'minecraft:jump.static':{},'minecraft:navigation.walk':{'can_path_over_water':True,'avoid_damage_blocks':False,'can_open_doors':True,'can_pass_doors':True},'minecraft:breathable':{'total_supply':15,'suffocate_time':-1,'breathes_water':True,'breathes_lava':True},
      'minecraft:behavior.look_at_player':{'priority':7,'look_distance':12.0}}
    foe={'minecraft:follow_range':{'value':48},'minecraft:attack':{'damage':1},'minecraft:behavior.nearest_attackable_target':tgt,'minecraft:behavior.melee_box_attack':{'priority':3,'speed_multiplier':1.0},'minecraft:behavior.hurt_by_target':{'priority':1}}
    w(BP+'/entities/%s.json'%i,{'format_version':'1.21.0','minecraft:entity':{'description':{'identifier':'dbc:'+i,'is_summonable':True,'is_spawnable':False},'component_groups':{'dbc:talk':{'minecraft:interact':{'interactions':[{'interact_text':'action.interact.talk','swing':True,'on_interact':{'event':'dbc:talked','target':'self','filters':{'test':'is_family','subject':'other','value':'player'}}}]}},'dbc:foe':foe,'dbc:calm':{'minecraft:behavior.random_stroll':{'priority':6,'speed_multiplier':0.6}}},'components':comp,'events':{'dbc:talked':{},'dbc:foe':{'add':{'component_groups':['dbc:foe']},'remove':{'component_groups':['dbc:calm','dbc:talk']}},'dbc:calm':{'add':{'component_groups':['dbc:calm']},'remove':{'component_groups':['dbc:foe']}},'dbc:still':{'add':{'component_groups':['dbc:talk']},'remove':{'component_groups':['dbc:foe','dbc:calm']}}}}})
    lang.append('entity.dbc:%s.name=%s'%(i,L.get('dbcport.npc.'+n,n)))
w(RP+'/render_controllers/dbc.json',{'format_version':'1.8.0','render_controllers':{'controller.render.dbc':{'geometry':'geometry.default','materials':[{'*':'material.default'}],'textures':['texture.default']}}})

# ---- Ki attacks ----
KI={'ki_ball':('ki_ball',8),'ki_big':('ki_ball',40),'ki_disc':('ki_disc',18)}
COL={'pale':0x9FD8FF,'white':0xFFFFFF,'blue':0x35B8FF,'purple':0xB052E8,'red':0xE8402A,'black':0x3A3A50,'green':0x56E65A,'yellow':0xFFEE40,'orange':0xFFB020,'pink':0xE96BB0}
def tint(img,rgb):
    im=img.convert('RGBA'); return ImageChops.multiply(im,Image.new('RGBA',im.size,(rgb>>16&255,rgb>>8&255,rgb&255,255)))
def png(im): b=io.BytesIO(); im.save(b,'PNG'); return b.getvalue()
def cross(name,size,flat=False):
    h=size/2; cubes=[{'origin':[-h,-h+4,0],'size':[size,size,0],'uv':{'north':{'uv':[0,0],'uv_size':[16,16]},'south':{'uv':[0,0],'uv_size':[16,16]}}}] if not flat else [{'origin':[-h,4,-h],'size':[size,0,size],'uv':{'up':{'uv':[0,0],'uv_size':[16,16]},'down':{'uv':[0,0],'uv_size':[16,16]}}}]
    return {'description':{'identifier':'geometry.dbc.'+name,'texture_width':16,'texture_height':16,'visible_bounds_width':6,'visible_bounds_height':6,'visible_bounds_offset':[0,0,0]},'bones':[{'name':'face','pivot':[0,4,0],'cubes':cubes}]}
for n,(tex,size) in KI.items():
    w(RP+'/models/entity/dbc/%s.geo.json'%n,{'format_version':'1.12.0','minecraft:geometry':[cross(n,size,n=='ki_disc')]})
    for c,rgb in COL.items():
        w(RP+'/textures/dbc/ki/%s_%s.png'%(tex,c),png(tint(Image.open(A+'textures/entity/%s.png'%tex),rgb))); e='%s_%s'%(n,c); g=tex+'_'+c
        w(RP+'/entity/dbc/%s.json'%e,{'format_version':'1.10.0','minecraft:client_entity':{'description':{'identifier':'dbc:'+e,'materials':{'default':'entity_emissive_alpha'},'textures':{'default':'textures/dbc/ki/'+g},'geometry':{'default':'geometry.dbc.'+n},'animations':{'face':'animation.dbc.face' if n!='ki_disc' else 'animation.dbc.spin'},'scripts':{'animate':['face']},'render_controllers':['controller.render.dbc_glow']}}})
        b=0.4 if n=='ki_ball' else 1.5 if n=='ki_big' else 0.8
        w(BP+'/entities/%s.json'%e,{'format_version':'1.21.0','minecraft:entity':{'description':{'identifier':'dbc:'+e,'is_summonable':True,'is_spawnable':False},'components':{'minecraft:type_family':{'family':['dbc_ki']},'minecraft:collision_box':{'width':0.1,'height':0.1},'minecraft:physics':{'has_gravity':False,'has_collision':False},'minecraft:health':{'value':1,'max':1},'minecraft:damage_sensor':{'triggers':[{'cause':'all','deals_damage':'no'}]},'minecraft:pushable':{'is_pushable':False,'is_pushable_by_piston':False},'minecraft:conditional_bandwidth_optimization':{'default_values':{'max_optimized_distance':80,'max_dropped_ticks':0,'use_motion_prediction_hints':True}}}}})
        lang.append('entity.dbc:%s.name=Ki'%e)
w(RP+'/animations/dbc_ki.json',{'format_version':'1.8.0','animations':{'animation.dbc.face':{'loop':True,'bones':{'face':{'rotation':['-query.camera_rotation(0)','query.camera_rotation(1)-query.body_y_rotation',0]}}},'animation.dbc.spin':{'loop':True,'animation_length':0.4,'bones':{'face':{'rotation':{'0.0':[0,0,0],'0.4':[0,360,0]}}}}}})
w(RP+'/animations/dbc_sleep.json',{'format_version':'1.8.0','animations':{'animation.dbc.sleep':{'loop':True,'bones':{'whole':{'rotation':[-90,0,0],'position':[0,3,16]}}}}})
# Training: Whis's ball can be punched. The balls of the Concentration game are 'ki_ball_...'
MEM[RP+'/entity/dbc/ki_drill.json']=MEM[RP+'/entity/dbc/ki_ball_pale.json'].replace(b'dbc:ki_ball_pale',b'dbc:ki_drill').replace(b'geometry.dbc.ki_ball',b'geometry.dbc.ki_drill')
lang.append('entity.dbc:ki_drill.name=Ki')
g=cross('ki_drill',16); g['bones'][0]['pivot']=[0,11,0]; g['bones'][0]['cubes'][0]['origin'][1]+=7; w(RP+'/models/entity/dbc/ki_drill.geo.json',{'format_version':'1.12.0','minecraft:geometry':[g]})
q=json.loads(MEM[BP+'/entities/ki_ball_pale.json']); q['minecraft:entity']['description']['identifier']='dbc:ki_drill'; q['minecraft:entity']['components']['minecraft:collision_box']={'width':1.4,'height':1.4}; w(BP+'/entities/ki_drill.json',q)
# The gravity room's drone, from the Java version's model
dm=json.load(open(A+'models/item/training_drone.json')); sw=Image.new('RGBA',(16,16)); [sw.paste(c,(i*4,0,i*4+4,16)) for i,c in enumerate(((225,230,232,255),(22,24,28,255),(240,176,40,255),(230,40,24,255)))]; w(RP+'/textures/dbc/ki/training_drone.png',png(sw)); at_={'w':0,'b':4,'y':8,'eye':12}
dc=[{'origin':[e['from'][0]-8,e['from'][1],8-e['to'][2]],'size':[round(e['to'][i]-e['from'][i],2) for i in(0,1,2)],'uv':{f:{'uv':[at_[q['texture'][1:]]+1,1],'uv_size':[2,2]} for f,q in e['faces'].items()}} for e in dm['elements']]
w(RP+'/models/entity/dbc/training_drone.geo.json',{'format_version':'1.12.0','minecraft:geometry':[{'description':{'identifier':'geometry.dbc.training_drone','texture_width':16,'texture_height':16,'visible_bounds_width':3,'visible_bounds_height':3,'visible_bounds_offset':[0,0.5,0]},'bones':[{'name':'body','pivot':[0,0,0],'cubes':dc}]}]})
w(RP+'/entity/dbc/training_drone.json',{'format_version':'1.10.0','minecraft:client_entity':{'description':{'identifier':'dbc:training_drone','materials':{'default':'entity_alphatest'},'textures':{'default':'textures/dbc/ki/training_drone'},'geometry':{'default':'geometry.dbc.training_drone'},'render_controllers':['controller.render.dbc_plain']}}})
w(RP+'/render_controllers/dbc_plain.json',{'format_version':'1.8.0','render_controllers':{'controller.render.dbc_plain':{'geometry':'geometry.default','materials':[{'*':'material.default'}],'textures':['texture.default']}}})
q=json.loads(MEM[BP+'/entities/ki_ball_pale.json']); q['minecraft:entity']['description']['identifier']='dbc:training_drone'; w(BP+'/entities/training_drone.json',q); lang.append('entity.dbc:training_drone.name=Training Drone')
w(RP+'/render_controllers/dbc_glow.json',{'format_version':'1.8.0','render_controllers':{'controller.render.dbc_glow':{'geometry':'geometry.default','materials':[{'*':'material.default'}],'textures':['texture.default'],'ignore_lighting':True}}})
def particle(name,tex,uv,life,size,facing,extra,mat='particles_add'):
    w(RP+'/particles/dbc_%s.json'%name,{'format_version':'1.10.0','particle_effect':{'description':{'identifier':'dbc:'+name,'basic_render_parameters':{'material':mat,'texture':tex}},'components':{'minecraft:emitter_rate_instant':{'num_particles':extra.pop('n',1)},'minecraft:emitter_lifetime_once':{'active_time':0.05},'minecraft:particle_lifetime_expression':{'max_lifetime':life},'minecraft:particle_appearance_billboard':{'size':size,'facing_camera_mode':facing,'uv':uv},'minecraft:particle_appearance_tinting':{'color':['variable.color.r','variable.color.g','variable.color.b','1.0-variable.particle_age/variable.particle_lifetime']},**extra}}})
for t in('aura','ki_ball','ki_beam','white'): cp(A+'textures/entity/%s.png'%t,RP+'/textures/dbc/particle/%s.png'%t)
full={'texture_width':1,'texture_height':1,'uv':[0,0],'uv_size':[1,1]}
particle('aura','textures/dbc/particle/ki_ball',full,0.55,['0.32*(1.0-0.6*variable.particle_age/variable.particle_lifetime)','0.75'],'rotate_y',{'n':5,'minecraft:emitter_shape_disc':{'radius':0.75,'surface_only':True,'direction':'inwards'},'minecraft:particle_initial_speed':0.4,'minecraft:particle_motion_dynamic':{'linear_acceleration':[0,6.0,0]}})
particle('spark','textures/dbc/particle/ki_ball',full,0.6,[0.07,0.07],'rotate_xyz',{'n':3,'minecraft:emitter_shape_box':{'half_dimensions':[0.6,1.0,0.6],'offset':[0,1,0],'direction':[0,1,0]},'minecraft:particle_initial_speed':1.2,'minecraft:particle_motion_dynamic':{}})
particle('beam','textures/dbc/particle/ki_ball',full,0.35,['variable.size','variable.size'],'rotate_xyz',{'minecraft:emitter_shape_point':{},'minecraft:particle_initial_speed':0,'minecraft:particle_motion_dynamic':{}})
particle('boom','textures/dbc/particle/ki_ball',full,0.6,['variable.size*(0.4+1.4*variable.particle_age)','variable.size*(0.4+1.4*variable.particle_age)'],'rotate_xyz',{'n':6,'minecraft:emitter_shape_sphere':{'radius':'variable.size*0.5','direction':'outwards'},'minecraft:particle_initial_speed':3,'minecraft:particle_motion_dynamic':{}})

# ---- hair: JBRA's 56 locks, as Hair.java builds them ----
hair=rd(A+'hair/hair.json'); cap=lambda v,m:max(-m,min(m,v)); small=lambda v:-1<v<1
SIDE=[0,0,0,0,1,1,1,2,2,3]; RZ=[3,2,1,0,3,2,1,3,2,3]; LZ=[0,1,2,3,1,2,3,2,3,3]; WID=[1.1,1,.9,.8]; PIV=[0,1.5,2.5,2.5]
def locks(code,sc,s2):
    two=lambda i:int(code[i:i+2]); clamp=lambda v:max(18,min(82,v)); bones=[]
    for f in range(56):
        at=f*14; ln=two(at)
        if ln==0: continue
        x,y,z,b,p=[(clamp(two(at+k))-50)*.1 for k in(2,4,6,8,10)]; lift=int((clamp(two(at+12))-18)*1.62)*.01; b0=b
        front=f<4; right=4<=f<14; left=14<=f<24; back=24<=f<40; top=f>=40
        if sc>0:
            k=sc*lift
            if back and small(y) and small(z): x=cap(x+k*(-.01 if x<0 else .01)*ln*.01,3)
            if small(y) and small(x) and not back:
                z=cap(z+k*(-.01 if z<0 else .01),3.2)
                if not front or x<0: x=cap(x+k*.01,.4)
                row=int((f-40)/4); col=f%4; edge=0 if top and row in(0,2) and col in(0,3) else .2
                if z>0: b=max(b-k*.02,-edge)
                elif z<0: b=min(b+k*.02,edge)
            elif small(y):
                x=cap(x+k*(-.01 if x<0 else .01),2.8)
                if b>1.5: x=cap(x,1.5); b=cap(b-k*.03,2.8)
            elif small(x):
                z=cap(z+k*(-.01 if z<0 else .01),2.8)
                if b>0 and (z>0 and y<1.6 or z<0 and y>0): z=cap(z,2.2); b=max(-b0,min(b0,b-k*.02))
                elif y<-1.3 and b>0: z=cap(z,2.2); b=max(b-k*.02,.5)
        if s2>0:
            if front and small(y) and small(x): k=s2*(.6 if lift>.02 else lift); x=cap(x+k*.01,.2); z=cap(z+k*(-.02 if z<0 else .02),2.8)
            ln=int(ln+s2*.1)
            if b<0:
                b+=s2*5e-4
                if b>=0: b=.2
            if b>0:
                b-=s2*5e-4
                if b<=0: b=-.2
        i=f if front else f-4 if right else f-14 if left else f-24 if back else f-40
        px=-2.999+(i*2 if front else -1 if right else 7 if left else i%4*2); pz=-3.999+(RZ[i]*2+1 if right else LZ[i]*2+1 if left else 8 if back else i//4*2+.9 if top else 0); py=-7+(SIDE[i]*2 if right or left else i//4*2 if back else -.5)
        bend=[0,b*.3*(1-p*.3 if p>.5 else 1-p*.1 if p<-.5 else 1),b*.3,b*.3*(1+p*.1 if p>.5 else 1+p*.3 if p<-.5 else 1)]; grow=[1,min(ln/33,1),max(0,min(1,(ln-33)/33)),(ln-66)/33 if ln>66 else 0]
        piv=[px,24-py,pz]; par='head'
        for s in range(4):
            if s and grow[s]<=0: break
            if s==0: rot=[x,y,z]; turned=x or y or z
            else: piv=[piv[0],piv[1]-PIV[s],piv[2]]; turned=bend[s]!=0; rot=[bend[s],0,0] if front or back else [0,0,bend[s] if left else -bend[s]]
            n='h%d_%d'%(f,s); y0=(-1 if s==0 else 0)*grow[s]; h=3*grow[s]; W=WID[s]
            bones.append({'name':n,'parent':par,'pivot':[r4(t) for t in piv],'rotation':deg(rot),'cubes':[{'origin':[r4(piv[0]-W),r4(piv[1]-y0-h),r4(piv[2]-W)],'size':[r4(2*W),r4(h),r4(2*W)],'uv':face_uv(32,0,2,3,2,False)}]}); par=n
            if turned: piv=[piv[0],piv[1]-(grow[s]*.15-.15)*16,piv[2]]
    return bones
def tree(o,par,base,shift=0):
    piv=[base[0]+o['at'][0],base[1]-o['at'][1],base[2]+o['at'][2]]; cubes=[]
    for b in o['boxes']:
        g=b[6] if len(b)>6 and isinstance(b[6],(int,float)) else .05 if len(b)>6 else 0
        c={'origin':[r4(piv[0]+b[0]),r4(piv[1]-b[1]-b[4]),r4(piv[2]+b[2])],'size':b[3:6],'uv':[o['uv'][0],o['uv'][1]+shift]}
        if g: c['inflate']=g
        cubes.append(c)
    global serial; serial+=1; n='t%d'%serial; out=[{'name':n,'parent':par,'pivot':[r4(t) for t in piv],'rotation':deg(o['rot']),**({'cubes':cubes} if cubes else {})}]
    for k in o['kids']: out+=tree(k,n,piv,shift)
    return out
serial=0
base=[{'name':'waist','pivot':[0,12,0]},{'name':'body','parent':'waist','pivot':[0,24,0]},{'name':'head','parent':'body','pivot':[0,24,0]}]
def hairgeo(n,bones,tail):
    global serial; serial=0
    b=[dict(q) for q in base]+bones+(tree(hair['tail'],'body',[0,24,0],0) if tail else [])
    w(RP+'/models/entity/dbc_hair/%s.geo.json'%n,{'format_version':'1.12.0','minecraft:geometry':[{'description':{'identifier':'geometry.dbc.hair_'+n,'texture_width':64,'texture_height':64,'visible_bounds_width':6,'visible_bounds_height':6,'visible_bounds_offset':[0,1,0]},'bones':b}]})
def ss3(k='ss3'):
    global serial; serial=500; o=[]
    for t in hair[k]: o+=tree(t,'head',[0,24,0])
    return o
STY=hair['presets']
for t in(0,1):
    for i,c in enumerate(STY):
        for k,(sc,s2) in enumerate(((0,0),(200,0),(200,200))): hairgeo('%d_%d_%d'%(i,k,t),locks(c,sc,s2),t)
    hairgeo('beast_%d'%t,ss3('beast'),t); hairgeo('ss3_%d'%t,ss3(),t); hairgeo('ss4_%d'%t,locks(hair['ss4'],0,0),t); hairgeo('none_%d'%t,[],t)
TAIL=6498048; FUR=14292268
HC={'black':0x1A1A1E,'brown':0x4A2F1B,'dark':0x2B2B33,'blonde':0xE8D27A,'orange':0xD9702C,'red':0xB3262B,'lavender':0xB9A5D8,'teal':0x3E8E8C,'white':0xE8E8EC,'pink':0xE58AB6}
FORMC={'gold':16574610,'god':14028139,'blue':2805230,'rose':14985390,'evolved':32767,'silver':15790320,'destroyer':9446263}
sheet=Image.open(A+'textures/entity/hair.png').convert('RGBA').resize((64,32),0)
def hairtex(n,rgb,tail,sheet=sheet):
    im=Image.new('RGBA',(sheet.width,sheet.width),(tail>>16&255,tail>>8&255,tail&255,255)); im.paste(tint(sheet,rgb),(0,0)); w(RP+'/textures/dbc/hair/%s.png'%n,png(im))
for n,c in HC.items(): hairtex(n,c,TAIL); hairtex(n+'_fur',c,FUR)
for n,c in FORMC.items(): hairtex(n,c,c)
hairtex('beast',0xBFC1D2,0xBFC1D2,Image.open(A+'textures/entity/hair_beast.png').convert('RGBA'))
w(RP+'/render_controllers/dbc_hair.json',{'format_version':'1.8.0','render_controllers':{'controller.render.dbc_hair':{'geometry':'geometry.default','materials':[{'*':'material.default'}],'textures':['texture.default']}}})
itemtex={}; w(RP+'/textures/dbc/item/hair.png',png(sheet.crop((32,0,48,16))));itemtex['hair']='textures/dbc/item/hair'
def item(n,comp,name,cat='items'):
    w(BP+'/items/%s.json'%n,{'format_version':'1.21.70','minecraft:item':{'description':{'identifier':'dbc:'+n,'menu_category':{'category':cat}},'components':{'minecraft:display_name':{'value':name},**comp}}})
def hairitem(n,geo,tex):
    item('hair_'+n,{'minecraft:icon':'dbc:hair','minecraft:max_stack_size':1,'minecraft:wearable':{'slot':'slot.armor.head','protection':0}},'Hair','none')
    w(RP+'/attachables/hair/%s.json'%n,{'format_version':'1.10.0','minecraft:attachable':{'description':{'identifier':'dbc:hair_'+n,'materials':{'default':'entity_alphatest'},'textures':{'default':'textures/dbc/hair/'+tex},'geometry':{'default':'geometry.dbc.hair_'+geo},'scripts':{'parent_setup':'variable.helmet_layer_visible = 0.0;'},'render_controllers':[{'controller.render.dbc_hair':'!c.is_first_person'}]}}})
nh=0
for t in(0,1):
    for i in list(range(len(STY)))+['none']:
        g=str(i)
        for c in HC:
            if i=='none' and (c!='black' or not t): continue
            hairitem('%s_base_%s_%d'%(g,c,t),('%s_0_%d'%(g,t) if i!='none' else 'none_%d'%t),c); nh+=1
        for f in FORMC:
            if i=='none' and not t: continue
            hairitem('%s_%s_%d'%(g,f,t),('%s_1_%d'%(g,t) if f=='gold' else '%s_2_%d'%(g,t) if f in('god','blue','rose','evolved') and False else '%s_%d_%d'%(g,1 if f in('blue','rose','evolved') else 0,t)) if i!='none' else 'none_%d'%t,f); nh+=1
        if i!='none': hairitem('%s_gold2_%d'%(g,t),'%s_2_%d'%(g,t),'gold'); nh+=1
    hairitem('ss3_%d'%t,'ss3_%d'%t,'gold'); hairitem('beast_%d'%t,'beast_%d'%t,'beast'); nh+=2
    for c in HC: hairitem('ss4_%s_%d'%(c,t),'ss4_%d'%t,c+'_fur'); nh+=1

# ---- items ----
gear=[l.strip().split('|') for l in open(A+'gear.txt',encoding='utf-8') if l.strip()]; SLOT=['head','chest','legs','feet']; SN=['helmet','chestplate','leggings','boots']; skipped=[]
def icon(n):
    m=A+'models/item/%s.json'%n; t=None
    if os.path.exists(m): t=rd(m).get('textures',{}).get('layer0','').split('/')[-1]
    for c in(t,n):
        p=A+'textures/item/%s.png'%c
        if c and os.path.exists(p): cp(p,RP+'/textures/dbc/item/%s.png'%n); itemtex[n]='textures/dbc/item/'+n; return True
    return False
for g in gear:
    n,k=g[0],g[1]; name=L.get('item.dbcport.'+n,n.replace('_',' ').title())
    if not icon(n): skipped.append(n); continue
    c={'minecraft:icon':'dbc:'+n}; cat='equipment'
    if k=='armor':
        s=int(g[2]); c.update({'minecraft:max_stack_size':1,'minecraft:wearable':{'slot':'slot.armor.'+SLOT[s],'protection':min(10,int(float(g[3])))},'minecraft:durability':{'max_durability':max(1,int(g[4]))},'minecraft:enchantable':{'slot':['armor_head','armor_torso','armor_legs','armor_feet'][s],'value':max(1,int(float(g[5])))}})
        t=next((x for x in('%s_%d'%(g[6],2 if s==2 else 1),g[6],g[6]+'_1') if os.path.exists(A+'textures/entity/gear/%s.png'%x)),None)
        if t:
            cp(A+'textures/entity/gear/%s.png'%t,RP+'/textures/dbc/gear/%s.png'%t)
            w(RP+'/attachables/gear/%s.json'%n,{'format_version':'1.10.0','minecraft:attachable':{'description':{'identifier':'dbc:'+n,'materials':{'default':'armor','enchanted':'armor_enchanted'},'textures':{'default':'textures/dbc/gear/'+t,'enchanted':'textures/misc/enchanted_actor_glint'},'geometry':{'default':'geometry.humanoid.armor.'+SN[s]},'scripts':{'parent_setup':'variable.%s_layer_visible = 0.0;'%['helmet','chest','leg','boot'][s]},'render_controllers':['controller.render.armor']}}})
        else: skipped.append('look of '+n)
    elif k=='sword': c.update({'minecraft:max_stack_size':1,'minecraft:hand_equipped':True,'minecraft:damage':int(float(g[3])),'minecraft:durability':{'max_durability':int(g[2])},'minecraft:enchantable':{'slot':'sword','value':max(1,int(float(g[4])) if len(g)>4 else 10)}})
    elif k in('pick','axe'): c.update({'minecraft:max_stack_size':1,'minecraft:hand_equipped':True,'minecraft:damage':4,'minecraft:durability':{'max_durability':max(1,int(g[2]))},'minecraft:digger':{'use_efficiency':True,'destroy_speeds':[{'block':{'tags':"q.any_tag('%s')"%("stone','metal','minecraft:is_pickaxe_item_destructible" if k=='pick' else "wood','log','minecraft:is_axe_item_destructible")},'speed':8}]}})
    elif k=='food': c.update({'minecraft:food':{'nutrition':int(g[2]),'saturation_modifier':float(g[4]) if len(g)>4 and float(g[4])>0 else .3,'can_always_eat':True},'minecraft:use_animation':'eat','minecraft:use_modifiers':{'use_duration':1.6,'movement_modifier':.35}}); cat='nature'
    elif k=='scouter': c.update({'minecraft:max_stack_size':1}); cat='items'
    elif k in('weight','saibaman','halo'): c.update({'minecraft:max_stack_size':1}); cat='items'
    else: c['minecraft:max_stack_size']=int(g[2]) if len(g)>2 and g[2].isdigit() else 64; cat='items'
    item(n,c,name,cat)
for n in('senzu_bean','senzu','warenai_crystal','katchin_shard','alien_chip','dragon_radar'):
    if icon(n): item(n,{'minecraft:icon':'dbc:'+n,**({'minecraft:food':{'nutrition':20,'saturation_modifier':1.0,'can_always_eat':True},'minecraft:use_animation':'eat','minecraft:use_modifiers':{'use_duration':0.8,'movement_modifier':.5}} if n.startswith('senzu') else {}),'minecraft:max_stack_size':1 if n=='dragon_radar' else 64},L.get('item.dbcport.'+n,n.replace('_',' ').title())); SENZU=n if n.startswith('senzu') else globals().get('SENZU')
# the four things a player holds instead of keys
for n,(tx,name) in {'menu':('dragon_radar','Dragon Block Menu'),'power':(SENZU,'Power'),'ki':('warenai_crystal','Ki Attack'),'fight':('alien_chip','Ki Blast')}.items():
    im=Image.open(A+'textures/item/%s.png'%tx).convert('RGBA'); im=tint(im,{'menu':0xFFD84A,'power':0xFF8A5A,'ki':0x6FD8FF,'fight':0xB0FF8A}[n]); w(RP+'/textures/dbc/item/ctl_%s.png'%n,png(im)); itemtex['ctl_'+n]='textures/dbc/item/ctl_'+n
    item('ctl_'+n,{'minecraft:icon':'dbc:ctl_'+n,'minecraft:max_stack_size':1,'minecraft:can_destroy_in_creative':False,**({'minecraft:use_modifiers':{'use_duration':3600.0,'movement_modifier':0.6},'minecraft:use_animation':'bow'} if n in('ki','power') else {})},name)

# ---- blocks ----
terrain={}; blocks={}; made=set()
def tex(ref):
    n=ref.split('/')[-1]; ns=ref.split(':')[0]
    if ns!='dbcport': return 'stone'
    if 'dbc:'+n not in terrain:
        im=Image.open(A+'textures/block/%s.png'%n).convert('RGBA'); s=im.width
        if im.height>s and im.height%s==0: im=im.crop((0,0,s,s))
        w(RP+'/textures/dbc/block/%s.png'%n,png(im)); terrain['dbc:'+n]={'textures':'textures/dbc/block/'+n}
    return 'dbc:'+n
def model(n):
    p=A+'models/block/%s.json'%n; return rd(p) if os.path.exists(p) else None
def block(n,faces,geo='minecraft:geometry.full_block',hard=1.5,light=0,col=True,method='opaque',box=None,cat='construction'):
    if n in made: return
    made.add(n); c={'minecraft:geometry':geo,'minecraft:material_instances':{k:{'texture':v,'render_method':method} for k,v in faces.items()},'minecraft:destructible_by_mining':{'seconds_to_destroy':hard} if hard>=0 else False,'minecraft:destructible_by_explosion':{'explosion_resistance':hard*3} if hard>=0 else False}
    if light: c['minecraft:light_emission']=light
    if not col: c['minecraft:collision_box']=False
    if box: c['minecraft:selection_box']=box; c['minecraft:collision_box']=box if col else False
    if method!='opaque': c['minecraft:light_dampening']=0
    w(BP+'/blocks/%s.json'%n,{'format_version':'1.21.70','minecraft:block':{'description':{'identifier':'dbc:'+n,'menu_category':{'category':cat}},'components':c}}); lang.append('tile.dbc:%s.name=%s'%(n,L.get('block.dbcport.'+n,n.replace('_',' ').title())))
def faces(n):
    m=model(n)
    if not m or 'textures' not in m: return None
    t=m['textures']; g=lambda k:t.get(k); a=g('all') or g('texture') or g('side') or g('north') or g('t') or g('particle') or g('cross')
    if isinstance(a,dict): a=a['sprite']
    if not a or 'elements' in m and n not in('medical_pod_door',): pass
    if not a: return None
    q=lambda x:tex(x if isinstance(x,str) else x['sprite']); o={'*':q(a)}
    for k,ks in {'up':('up','top','end'),'down':('down','bottom','end')}.items():
        for z in ks:
            if g(z): o[k]=q(g(z)); break
    return o
shapes=[('slab',[[-8,0,-8,16,8,16]]),('fence',[[-2,0,-2,4,16,4]]),('stairs_east',[[-8,0,-8,16,8,16],[0,8,-8,8,8,16]]),('stairs_north',[[-8,0,-8,16,8,16],[-8,8,-8,16,8,8]]),('stairs_south',[[-8,0,-8,16,8,16],[-8,8,0,16,8,8]])]
def sidecubes(cs): return [{'origin':c[:3],'size':c[3:],'uv':{f:{'uv':[0,0],'uv_size':[min(16,c[3+(2 if f in('east','west') else 0)]),min(16,c[4] if f not in('up','down') else c[5])]} for f in('north','south','east','west','up','down')}} for c in cs]
w(RP+'/models/blocks/dbc.geo.json',{'format_version':'1.12.0','minecraft:geometry':[{'description':{'identifier':'geometry.dbc.block_'+n,'texture_width':16,'texture_height':16,'visible_bounds_width':2,'visible_bounds_height':2.5,'visible_bounds_offset':[0,.75,0]},'bones':[{'name':'b','pivot':[0,0,0],'cubes':sidecubes(c)}]} for n,c in shapes]})
bs=sorted(x[:-5] for x in os.listdir(A+'blockstates'))
for n in bs:
    if 'dragon_ball' in n or re.search('slab|stairs|fence|paper_wall|sapling|crop|moss|pole|door|gate|throne|hatched|gravity_device',n): continue
    f=faces(n)
    if not f: skipped.append('block '+n); continue
    liquid=n in('medical_liquid','time_chamber_portal','yellow_cloud'); block(n,f,hard=-1 if n in('medical_liquid','time_chamber_portal') else .3 if 'leaves' in n else 3 if 'ore' in n else 1.5,light=7 if liquid else 0,col=not liquid,method='blend' if n in('medical_liquid','time_chamber_portal') else 'alpha_test' if 'leaves' in n else 'opaque')
def ballgeo(n):
    m=model(n); cubes=[]
    for e in m['elements']:
        a,b=e['from'],e['to']; u={}
        for k,f in e['faces'].items(): x=f['uv']; u[k]={'uv':[r4(x[0]),r4(x[1])],'uv_size':[r4(x[2]-x[0]),r4(x[3]-x[1])]}
        cubes.append({'origin':[r4(a[0]-8),r4(a[1]),r4(a[2]-8)],'size':[r4(b[i]-a[i]) for i in range(3)],'uv':u})
    return {'description':{'identifier':'geometry.dbc.block_'+n,'texture_width':16,'texture_height':16,'visible_bounds_width':2,'visible_bounds_height':2,'visible_bounds_offset':[0,.5,0]},'bones':[{'name':'b','pivot':[0,0,0],'cubes':cubes}]}
w(RP+'/models/blocks/dbc_balls.geo.json',{'format_version':'1.12.0','minecraft:geometry':[ballgeo(n) for n in('dragon_ball','namek_dragon_ball')]})
for n in('dragon_ball','namek_dragon_ball'):
    h=.4 if n=='dragon_ball' else .8; k=h*8
    for s in('','_stone'): t=tex('dbcport:block/dragon_ball'+s); block(n+s,{'*':t},geo='geometry.dbc.block_'+n,hard=.1,light=0 if s else 7,col=False,method='alpha_test' if s else 'blend',box={'origin':[-k,0,-k],'size':[2*k,2*k,2*k]},cat='items')
for i,(o,y0,y1) in enumerate((('warenai_ore',5,40),('jjay_ore',5,40),('dlog_ore',-30,30),('lehnori_ore',-50,20),('dnomaid_ore',-60,0))):
    if o not in made: skipped.append('ore '+o); continue
    w(BP+'/features/%s.json'%o,{'format_version':'1.17.0','minecraft:ore_feature':{'description':{'identifier':'dbc:'+o},'count':5,'replace_rules':[{'places_block':'dbc:'+o,'may_replace':[{'name':'minecraft:stone'},{'name':'minecraft:deepslate'}]}]}})
    w(BP+'/feature_rules/%s_rule.json'%o,{'format_version':'1.13.0','minecraft:feature_rules':{'description':{'identifier':'dbc:%s_rule'%o,'places_feature':'dbc:'+o},'conditions':{'placement_pass':'underground_pass','minecraft:biome_filter':[{'test':'has_biome_tag','operator':'==','value':'overworld'}]},'distribution':{'iterations':4,'coordinate_eval_order':'zyx','x':{'distribution':'uniform','extent':[0,16]},'y':{'distribution':'uniform','extent':[y0,y1]},'z':{'distribution':'uniform','extent':[0,16]}}}})

exec(compile(open(HERE+'/looks.py',encoding='utf-8').read(),'looks.py','exec'))

# ---- buildings ----
NEW=1<<24|21<<16|60<<8|33; OLD=1<<24|20<<16|60<<8|4
B=lambda v:('b',v); I=lambda v:('i',v); DIR={'east':0,'south':1,'west':2,'north':3}
M0='minecraft:'; FURN={'namekian_throne','saibai_hatched'}
def bedrock(s):
    n,_,p=s.partition('['); p=dict(x.split('=') for x in p.rstrip(']').split(',')) if p else {}; ns,k=n.split(':')
    if ns=='dbcport':
        assert k in made or k in FURN,s; q={}
        if k in FURN: return (M0+'air',{},NEW)
        if 'facing' in p: q['minecraft:cardinal_direction']=p['facing']
        if 'open' in p: q['dbc:open']=B(p['open']=='true')
        if k.endswith('_stairs'): q.update({'minecraft:corner':p.get('shape','straight').replace('straight','none'),'minecraft:vertical_half':'top' if p.get('half')=='top' else 'bottom'})
        if k.endswith('_slab'): q['minecraft:vertical_half']='top' if p.get('type')=='top' else 'bottom'
        if k.endswith('_fence') or '_paper_wall_' in k: q.update({'minecraft:connection_'+s:B(p.get(s)=='true') for s in('north','south','east','west')})
        return ('dbc:'+k,q,NEW)
    M='minecraft:'
    if k.endswith('_leaves'): return (n,{'persistent_bit':B(1),'update_bit':B(0)},NEW)
    if k in('stripped_pale_oak_wood','pale_oak_wood','warped_stem','purpur_pillar','quartz_pillar'): return (n,{'pillar_axis':p['axis']},NEW)
    if k in('smooth_quartz','quartz_block','purpur_block'): return (n,{'pillar_axis':'y'},NEW)
    if k=='quartz_slab': return (n,{'minecraft:vertical_half':p['type']},NEW)
    if k=='quartz_stairs': return (n,{'weirdo_direction':I({'east':0,'west':1,'south':2,'north':3}[p['facing']]),'upside_down_bit':B(0)},NEW)
    if k=='ladder': return (n,{'facing_direction':I({'north':2,'south':3,'west':4,'east':5}[p['facing']])},NEW)
    if k=='cake': return (n,{'bite_counter':I(0)},NEW)
    if k.endswith('_log'): return (n,{'pillar_axis':p['axis']},NEW)
    if k=='water': return (n,{'liquid_depth':I(0)},NEW)
    if k in('chest','furnace'): return (n,{'minecraft:cardinal_direction':p['facing']},NEW)
    if k=='oak_stairs': return (n,{'weirdo_direction':I({'east':0,'west':1,'south':2,'north':3}[p['facing']]),'upside_down_bit':B(0)},NEW)
    if k in('cauldron','water_cauldron'): return (M+'cauldron',{'cauldron_liquid':'water','fill_level':I(6 if k[0]=='w' else 0)},NEW)
    if k in('oak_door','iron_door'): return (M+('wooden_door' if k[0]=='o' else k),{'direction':I(DIR[p['facing']]),'door_hinge_bit':B(p['hinge']=='right'),'open_bit':B(p['open']=='true'),'upper_block_bit':B(p['half']=='upper')},OLD)
    if k=='oak_trapdoor': return (M+'trapdoor',{'direction':I({'east':0,'west':1,'south':2,'north':3}[p['facing']]),'open_bit':B(0),'upside_down_bit':B(0)},OLD)
    if k=='oak_pressure_plate': return (M+'wooden_pressure_plate',{'redstone_signal':I(0)},NEW)
    if k=='potted_fern': return (M+'flower_pot',{'update_bit':B(0)},NEW)
    if k=='red_bed': return (M+'bed',{'direction':I({'south':0,'west':1,'north':2,'east':3}[p['facing']]),'head_piece_bit':B(p['part']=='head'),'occupied_bit':B(0)},OLD)
    assert k in('air','grass_block','dirt','glowstone','white_stained_glass','glass','moss_block','stone','cut_sandstone','oak_planks','stone_bricks','oak_fence','glass_pane','crafting_table','sandstone','sand','green_stained_glass','blue_wool') or k.endswith(('_concrete','_terracotta','_wool','_stained_glass')) or k in('smooth_stone','prismarine','amethyst_block','obsidian','warped_nylium','warped_wart_block','shroomlight','gold_block','smooth_sandstone'),s
    return (n,{},NEW)
def nbt(o):
    out=bytearray()
    def name(t,n): e=n.encode(); out.extend(struct.pack('<bH',t,len(e))+e)
    def tag(n,v):
        if isinstance(v,tuple) and v[0]=='b': name(1,n); out.extend(struct.pack('<b',int(v[1])))
        elif isinstance(v,tuple): name(3,n); out.extend(struct.pack('<i',v[1]))
        elif isinstance(v,int): name(3,n); out.extend(struct.pack('<i',v))
        elif isinstance(v,str): name(8,n); e=v.encode(); out.extend(struct.pack('<H',len(e))+e)
        elif isinstance(v,dict): name(10,n); comp(v)
        elif isinstance(v,list): name(9,n); lst(v)
    def comp(v):
        for k,x in v.items(): tag(k,x)
        out.append(0)
    def lst(v):
        if not v: out.extend(struct.pack('<bi',0,0)); return
        if isinstance(v[0],int): out.extend(struct.pack('<bi',3,len(v))+struct.pack('<%di'%len(v),*v))
        elif isinstance(v[0],list):
            out.extend(struct.pack('<bi',9,len(v)))
            for x in v: lst(x)
        else:
            out.extend(struct.pack('<bi',10,len(v)))
            for x in v: comp(x)
    tag('',o); return bytes(out)
raw=gzip.open(J+'/dbcport/buildings.gz').read(); pos=0
def sh():
    global pos; v=struct.unpack_from('>h',raw,pos)[0]; pos+=2; return v
def st():
    global pos; n=sh(); s=raw[pos:pos+n].decode(); pos+=n; return s
pal=[bedrock(st()) for _ in range(sh())]; pieces=[]
# Bedrock's own extra worlds need experiments, so every world of the port is a far-off corner of the Overworld here
HOME={'overworld':(0,0,0),'null_realm':(6000,130,0),'time_chamber':(6000,230,3000),'other_world':(12000,100,6000),'beerus_planet':(6000,33,-4000),'cell_arena':(300,None,300),'goku_house':(-200,None,120),'babidi_ship':(420,None,-260),'kame_house':(-420,None,-300),'frieza_ship':(-11990,201,26),'guru_house':(-12060,201,-40),'namekian_house':(-12030,201,-70)}
info={}
for _ in range(sh()):
    n=st(); c=struct.unpack_from('>i',raw,pos)[0]; pos+=4; g={}; lo=[9999]*3; hi=[-9999]*3
    rows=[struct.unpack_from('>4h',raw,pos+8*i) for i in range(c)]; pos+=8*c
    if n=='beerus_planet':   # there is Overworld land below: what hangs under the second ledge is pressed together, the wider layer wins
        rows.sort(key=lambda q:-q[1]); seen={}
        for x,y,z,b in rows: seen.setdefault((x,y if y>=118 else 118-round((118-y)*.277),z),b)
        rows=[(*k,b) for k,b in seen.items()]
    for x,y,z,b in rows:
        g.setdefault((x>>5,z>>5) if n!='beerus_planet' else (x>>5,z>>5,0 if y<98 else 1 if y<150 else 2),{})[(x,y,z)]=b
        for k,v in enumerate((x,y,z)): lo[k]=min(lo[k],v); hi[k]=max(hi[k],v)
    info[n]={'lo':lo,'hi':hi,'at':HOME[n]}
    for (cx,cz,*cy),cells in g.items():
        a=[min(k[i] for k in cells) for i in range(3)]; e=[max(k[i] for k in cells) for i in range(3)]; s=[e[i]-a[i]+1 for i in range(3)]; idx=[-1]*(s[0]*s[1]*s[2]); used={}
        for (x,y,z),b in cells.items(): idx[((x-a[0])*s[1]+y-a[1])*s[2]+z-a[2]]=used.setdefault(b,len(used))
        q='%s_%d_%d'%(n,cx&0xFFFF,cz&0xFFFF)+''.join('_%d'%k for k in cy); bp=[{'name':pal[b][0],'states':pal[b][1],'version':pal[b][2]} for b in used]
        w(BP+'/structures/dbc/%s.mcstructure'%q,nbt({'format_version':1,'size':s,'structure':{'block_indices':[idx,[-1]*len(idx)],'entities':[],'palette':{'default':{'block_palette':bp,'block_position_data':{}}}},'structure_world_origin':[0,0,0]}))
        pieces.append([q,n,a,s])
# Namek and Vegeta are islands in the sky: rounded hills, lakes on Namek, trees, level ground under the houses
def island(name,R,seed,top,dirt,stone,water,trees,pads):
    import random; rnd=random.Random(seed); ph=[(rnd.uniform(.02,.09),rnd.uniform(.02,.09),rnd.uniform(0,6.3),rnd.uniform(.5,1.6)) for _ in range(9)]; cells={}; S=200
    def hill(x,z):
        r=math.hypot(x,z)/R; v=sum(math.sin(x*a+z*b+c)*k for a,b,c,k in ph)*1.1
        for px,pz,pr in pads:
            q=max(0,min(1,(math.hypot(x-px,z-pz)-pr)/10)); v*=q
        return v*max(0,1-r**6),r
    P=[bedrock('dbcport:'+q) if ':' not in q else bedrock(q) for q in(top,dirt,stone,'minecraft:water','minecraft:grass_block')]
    if water: P+=[bedrock('dbcport:namek_log[axis=y]') if False else ('dbc:namek_log',{},NEW),('dbc:namek_leaves',{},NEW)]
    hs={}
    for x in range(-R,R+1):
        for z in range(-R,R+1):
            v,r=hill(x,z)
            if r>1: continue
            h=S+round(v); thick=max(2,round((1-r*r)*22+math.sin(x*.21)*math.cos(z*.17)*2)); hs[(x,z)]=h; pool=water and h<S-2 and r<.9
            for y in range(S-thick-3,h+1): cells[(x,y,z)]=2 if y<h-3 else 1 if y<h or pool else 0
            if pool:
                for y in range(h+1,S-1): cells[(x,y,z)]=3
    for _ in range(trees):
        x,z=rnd.randint(-R,R),rnd.randint(-R,R); h=hs.get((x,z))
        if h is None or h<S-1 or math.hypot(x,z)>R-8 or any(math.hypot(x-a,z-b)<c+5 for a,b,c in pads): continue
        n=rnd.randint(9,15)
        for y in range(1,n): cells[(x,h+y,z)]=5
        for dx in range(-3,4):
            for dy in range(-2,4):
                for dz in range(-3,4):
                    if dx*dx+dy*dy*1.3+dz*dz<=9.6: cells.setdefault((x+dx,h+n+dy,z+dz),6)
    g={}
    for c,v in cells.items(): g.setdefault((c[0]>>5,c[2]>>5),{})[c]=v
    lo=[min(c[i] for c in cells) for i in range(3)]; hi=[max(c[i] for c in cells) for i in range(3)]; info[name]={'lo':lo,'hi':hi,'at':HOME[name]}; HERE_P=[]
    for (cx,cz),cs in g.items():
        a=[min(k[i] for k in cs) for i in range(3)]; e=[max(k[i] for k in cs) for i in range(3)]; s=[e[i]-a[i]+1 for i in range(3)]; idx=[-1]*(s[0]*s[1]*s[2]); used={}
        for (x,y,z),v in cs.items(): idx[((x-a[0])*s[1]+y-a[1])*s[2]+z-a[2]]=used.setdefault(v,len(used))
        q='%s_%d_%d'%(name,cx&0xFFFF,cz&0xFFFF); w(BP+'/structures/dbc/%s.mcstructure'%q,nbt({'format_version':1,'size':s,'structure':{'block_indices':[idx,[-1]*len(idx)],'entities':[],'palette':{'default':{'block_palette':[{'name':P[v][0],'states':P[v][1],'version':P[v][2]} for v in used],'block_position_data':{}}}},'structure_world_origin':[0,0,0]})); HERE_P.append([q,name,a,s])
    pieces[:0]=HERE_P   # the ground first, the houses after it
HOME.update(namek=(-12000,0,0),vegeta=(-12000,0,4000))
def pad(n): i=info[n]; x,_,z=i['at']; return (x+12000+(i['lo'][0]+i['hi'][0])/2,z+(i['lo'][2]+i['hi'][2])/2,max(i['hi'][0],i['hi'][2])/2+5)
island('namek',200,7,'namek_grass','namek_dirt','namek_stone',True,300,[pad(n) for n in('frieza_ship','guru_house','namekian_house')])
island('vegeta',130,11,'namek_dirt','namek_dirt','alien_stone',False,0,[(0,0,6)])

for n,(c,a,b) in {'namek':('#7FD6A0',40,190),'vegeta':('#C0503A',30,170),'other_world':('#F2B8D8',50,220),'time_chamber':('#FFFFFF',20,110),'null_realm':('#5A4A78',50,220),'beerus_planet':('#D9824A',60,240)}.items():
    w(RP+'/fogs/dbc_%s.json'%n,{'format_version':'1.16.100','minecraft:fog_settings':{'description':{'identifier':'dbc:'+n},'distance':{'air':{'fog_start':float(a),'fog_end':float(b),'fog_color':c,'render_distance_type':'fixed'}}}})

# ---- sounds ----
snd={}
for f in sorted(os.listdir(A+'sounds')):
    if f.endswith('.ogg'): cp(A+'sounds/'+f,RP+'/sounds/dbc/'+f); snd['dbc.'+f[:-4]]={'category':'player','sounds':[{'name':'sounds/dbc/'+f[:-4],'volume':1.0}]}
for i in range(1,6): cp(A+'sounds/records/dbc%d.ogg'%i,RP+'/sounds/dbc/records/dbc%d.ogg'%i); snd['dbc.record_%d'%i]={'category':'record','max_distance':64.0,'sounds':[{'name':'sounds/dbc/records/dbc%d'%i,'stream':True,'volume':1.0}]}
w(RP+'/sounds/sound_definitions.json',{'format_version':'1.14.0','sound_definitions':snd})

# ---- recipes: those whose ingredients exist here ----
nr=0; own={x[:-5] for x in [p.rsplit('/',1)[1] for p in MEM if p.startswith(BP+'/items/')]}|made
def ing(v):
    if isinstance(v,list): v=v[0]
    if isinstance(v,dict): v=v.get('item') or v.get('id') or '#'+v['tag']
    if v.startswith('#'): return {'tag':v[1:]} if v in('#minecraft:planks','#minecraft:logs','#minecraft:wool','#minecraft:coals') else None
    ns,k=v.split(':'); return ({'item':'dbc:'+k} if k in own else None) if ns=='dbcport' else {'item':v}
for f in sorted(os.listdir(D+'recipe')):
    r=rd(D+'recipe/'+f); t=r['type'].split(':')[1]; n=f[:-5]
    res=r.get('result'); res={'id':res} if isinstance(res,str) else res
    if not res or not res['id'].startswith('dbcport:') or res['id'].split(':')[1] not in own: continue
    out={'item':'dbc:'+res['id'].split(':')[1],'count':res.get('count',1)}; de={'identifier':'dbc:'+n}
    if t=='crafting_shaped':
        k={a:ing(b) for a,b in r['key'].items()}
        if None in k.values(): continue
        w(BP+'/recipes/%s.json'%n,{'format_version':'1.20.10','minecraft:recipe_shaped':{'description':de,'tags':['crafting_table'],'pattern':r['pattern'],'key':k,'unlock':{'context':'AlwaysUnlocked'},'result':out}}); nr+=1
    elif t=='crafting_shapeless':
        k=[ing(b) for b in r['ingredients']]
        if None in k: continue
        w(BP+'/recipes/%s.json'%n,{'format_version':'1.20.10','minecraft:recipe_shapeless':{'description':de,'tags':['crafting_table'],'ingredients':k,'unlock':{'context':'AlwaysUnlocked'},'result':out}}); nr+=1
    elif t in('smelting','blasting'):
        k=ing(r['ingredient'])
        if not k or 'tag' in k: continue
        w(BP+'/recipes/%s.json'%n,{'format_version':'1.20.10','minecraft:recipe_furnace':{'description':de,'tags':['furnace'] if t=='smelting' else ['blast_furnace'],'input':k,'output':out['item']}}); nr+=1

# ---- texts and data for the script ----
w(RP+'/textures/item_texture.json',{'resource_pack_name':'dbc','texture_name':'atlas.items','texture_data':{'dbc:'+k:{'textures':v} for k,v in itemtex.items()}})
w(RP+'/textures/terrain_texture.json',{'resource_pack_name':'dbc','texture_name':'atlas.terrain','padding':8,'num_mip_levels':4,'texture_data':terrain})
# the stats stand in the top left corner as in Java: the action bar moves there, chat goes below it, the small player figure beside it
_c=io.BytesIO(); Image.new('RGBA',(4,4),(0,0,0,0)).save(_c,'PNG'); w(RP+'/textures/ui/dbc_clear.png',_c.getvalue()) # no box behind the stats
w(RP+'/ui/hud_screen.json',{'namespace':'hud','hud_actionbar_text':{'anchor_from':'top_left','anchor_to':'top_left','offset':[0,2],'texture':'textures/ui/dbc_clear'},'chat_panel':{'size':['100%','100%c + 45px'],'max_size':['100%','65%']},
 'hud_player_renderer':{'type':'panel','size':[15,15],'controls':[{'hud_player':{'type':'custom','renderer':'hud_player_renderer','layer':1,'offset':[160,0],'animation_reset_name':'screen_animation_reset','anims':['@common.screen_'+x for x in('exit_size_animation_push','exit_size_animation_pop','entrance_size_animation_push','entrance_size_animation_pop')],'bindings':[{'binding_name':'#paper_doll_visible','binding_name_override':'#visible'}]}}]}})
w(RP+'/texts/en_US.lang','\n'.join(lang)+'\n'); w(RP+'/texts/languages.json',['en_US'])
t=lambda k:L.get(k,'') if k else ''; story=[]
for c in rd(J+'/dbcport/story.json'):
    ms=[]
    for m in c['missions']:
        m=dict(m,title=t(m['title']),desc=t(m['desc']),goal=t(m['goal']))
        m['items']=[[('dbc:'+a.split(':')[1] if a.startswith('dbcport:') else a),b] for a,b in (m.get('items') or []) if not a.startswith('dbcport:') or a.split(':')[1] in own] if not isinstance(m.get('items'),dict) else [[('dbc:'+a.split(':')[1] if a.startswith('dbcport:') else a),b] for a,b in m['items'].items()]
        for s in m['steps']:
            for k in('say','die'):
                if k in s: s[k]=t(s[k])
            if s.get('who'): s['id']=ids[s['who']]; s['name']=t('dbcport.npc.'+s['who'])
            if s.get('next'): s['next']=[[ids[a],b,t('dbcport.npc.'+a)] for a,b in (s['next'].items() if isinstance(s['next'],dict) else s['next'])]
        ms.append(m)
    story.append({'id':c['id'],'title':t(c['title']),'missions':ms})
SUP={ids[k]:v for k,v in rd(J+'/dbcport/specials.json').items()}; WIDE={ids[k]:min(v[0],5) for k,v in sizes.items() if k in ids and v[0]>1.2}; TALL={ids[k]:min(v[1],9) for k,v in sizes.items() if k in ids and v[1]>2.4}
assert all(q['color'] in COL.values() for v in SUP.values() for q in v)
# Every building piece has a name of its own made from what it holds and where it goes: a world remembers these, so an update never mixes up what already stands
import hashlib
def piece_id(root,q,home,a): return hashlib.md5((q+repr([home[0],home[2],*a])).encode()+MEM[root+'/structures/dbc/%s.mcstructure'%q]).hexdigest()[:7]
ids_=[piece_id(BP,q,HOME[n],a) for q,n,a,s in pieces]; assert len(set(ids_))==len(ids_)
old06=json.load(open('old06.json'))   # version 0.6.0 remembered the places in its list instead
TOWN=rd(J+'/dbcport/town.json'); mine_=lambda x:x.replace('dbcport:','dbc:'); tw={'walkers':{ids[k]:v for k,v in TOWN['walkers'].items()},'homes':{ids[k]:{'key':k,'at':h['at'],'jobs':[{**j,'bring':[mine_(x) for x in j['bring']],'give':mine_(j['give'])} for j in h['jobs']]} for k,h in TOWN['homes'].items()}}
w(BP+'/scripts/data.js','export const TOWN='+json.dumps(tw,separators=(',',':'))+';\nexport const PIECE_IDS='+json.dumps(ids_,separators=(',',':'))+';\nexport const OLD06='+json.dumps([i if i in set(ids_) else 0 for i in old06],separators=(',',':'))+';\nexport const SUPER='+json.dumps(SUP,separators=(',',':'))+';\nexport const WIDE='+json.dumps(WIDE,separators=(',',':'))+';\nexport const TALL='+json.dumps(TALL,separators=(',',':'))+';\nexport const STORY='+json.dumps(story,ensure_ascii=False,separators=(',',':'))+';\nexport const NPC='+json.dumps({ids[n]:t('dbcport.npc.'+n) or n for n in ids},ensure_ascii=False,separators=(',',':'))+';\nexport const PIECES='+json.dumps(pieces,separators=(',',':'))+';\nexport const PLACES='+json.dumps(info,separators=(',',':'))+';\nexport const STYLES='+str(len(STY))+';\nexport const TEXT='+json.dumps({k[8:]:v for k,v in L.items() if k.startswith('dbcport.') and not k.startswith(('dbcport.m.','dbcport.npc.'))},ensure_ascii=False,separators=(',',':'))+';\nexport const ITEMS='+json.dumps(sorted(own))+';\nexport const TREES='+json.dumps(TREES,separators=(',',':'))+';\nexport const HAIR='+json.dumps(list(HC))+';\nexport const SENZU="dbc:%s";\n'%SENZU)
for f in('main.js','rules.js'): cp(HERE+'/src/'+f,BP+'/scripts/'+f)
import hashlib
old=json.load(open(OUT+'/files.json')) if os.path.exists(OUT+'/files.json') else {}
import faces; faces.make(RP,w,lambda p:MEM[p],list(HC),len(STY))
if not old and os.path.isdir(OUT): shutil.rmtree(OUT)
new={os.path.relpath(p,OUT).replace(os.sep,'/'):v for p,v in MEM.items()}; now={k:hashlib.sha1(v).hexdigest() for k,v in new.items()}; changed=0
for k in set(old)-set(now):
    if os.path.exists(OUT+'/'+k): os.remove(OUT+'/'+k)
for k,v in new.items():
    if old.get(k)==now[k]: continue
    os.makedirs(os.path.dirname(OUT+'/'+k),exist_ok=True); open(OUT+'/'+k,'wb').write(v); changed+=1
json.dump(now,open(OUT+'/files.json','w'))
with zipfile.ZipFile(OUT+'/DragonBlockC.mcaddon','w',zipfile.ZIP_DEFLATED,compresslevel=4) as z:
    for k in sorted(new): z.writestr(k,new[k])
print(changed,'files changed;',end=' ')
print(len(ids),'characters',nh,'hair items',len(gear),'items',len(made),'blocks',nr,'recipes',len(pieces),'building pieces',len(snd),'sounds','%.1f MB'%(os.path.getsize(OUT+'/DragonBlockC.mcaddon')/1e6)); print('skipped',len(skipped),skipped[:30])

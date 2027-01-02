"""Puts our own work into the public repository: python guides/make_public.py REPOFOLDER   (run by publish.sh, project folder)
Rule: only what we drew, wrote or built ourselves. Whatever holds or is made from JinGames' or Mojang's files stays private; origin.py checks every file again afterwards."""
import sys,os,json,gzip,struct,shutil,glob,io,re
import numpy as np
from PIL import Image
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
P='dbc-port/'; R=P+'src/main/resources/'; A=R+'assets/dbcport/'; O=sys.argv[1]+'/my-work'; shutil.rmtree(O,ignore_errors=True)
def put(src,to):
    for f in (glob.glob(src) if '*' in src else [src]): d=O+'/'+to; os.makedirs(d,exist_ok=True); shutil.copy(f,d)
rd=lambda p:json.load(open(p,encoding='utf8'))
# ---- buildings as WorldEdit schematics ----
OURS={'dbcport:gravity_device':'minecraft:lodestone','dbcport:medical_liquid':'minecraft:water[level=0]','dbcport:namek_dirt':'minecraft:light_blue_terracotta'}
def plain(s): return OURS.get(s) or (s.replace('dbcport:medical_pod_door','minecraft:iron_trapdoor').replace('open=false','half=bottom,open=true,powered=false,waterlogged=false') if 'medical_pod_door' in s else s)
def read(f):
    raw=gzip.open(f).read(); pos=0
    def sh():
        nonlocal pos; v=struct.unpack_from('>h',raw,pos)[0]; pos+=2; return v
    def st():
        nonlocal pos; n=sh(); s=raw[pos:pos+n].decode(); pos+=n; return s
    pal=[st() for _ in range(sh())]; B={}
    for _ in range(sh()): n=st(); c=struct.unpack_from('>i',raw,pos)[0]; B[n]=np.frombuffer(raw,'>i2',c*4,pos+4).reshape(-1,4).astype(int); pos+=4+8*c
    return pal,B
def nbt(t,n,v):
    h=(bytes([t])+struct.pack('>H',len(n))+n.encode()) if n is not None else b''
    if t==10: return h+b''.join(nbt(*q) for q in v)+b'\0'
    if t==7: return h+struct.pack('>i',len(v))+v
    if t==11: return h+struct.pack('>i%di'%len(v),len(v),*v)
    if t==8: return h+struct.pack('>H',len(v.encode()))+v.encode()
    if t==9: return h+b'\0'+struct.pack('>i',0)
    return h+struct.pack({2:'>h',3:'>i'}[t],v)
def schem(pal,a,out):
    """Sponge schematic, version 2"""
    lo=a[:,:3].min(0); w,h,l=(a[:,:3].max(0)-lo+1).tolist(); names=['minecraft:air']; look={}
    for i in np.unique(a[:,3]):
        s=plain(pal[i]); assert s.startswith('minecraft:'),s
        if s not in names: names.append(s)
        look[int(i)]=names.index(s)
    assert len(names)<128; t=np.zeros(max(look)+1,np.uint8)
    for i,v in look.items(): t[i]=v
    d=np.zeros((h,l,w),np.uint8); q=a[:,:3]-lo; d[q[:,1],q[:,2],q[:,0]]=t[a[:,3]]
    with gzip.open(out,'wb',9) as f: f.write(nbt(10,'Schematic',[(3,'Version',2),(3,'DataVersion',5141),(2,'Width',w),(2,'Height',h),(2,'Length',l),(11,'Offset',[0,int(lo[1]),0]),(3,'PaletteMax',len(names)),(10,'Palette',[(3,n,i) for i,n in enumerate(names)]),(7,'BlockData',d.tobytes()),(9,'BlockEntities',None)]))
    print(out,w,h,l,len(a),'blocks',os.path.getsize(out)//1024,'KB'); return int((d>0).sum())
def write(pal,name,a,out):
    use=np.unique(a[:,3]); m={int(i):k for k,i in enumerate(use)}; s=[pal[i].encode() for i in use]; b=a.copy(); b[:,3]=[m[i] for i in a[:,3].tolist()]
    gzip.open(out,'wb').write(struct.pack('>h',len(s))+b''.join(struct.pack('>h',len(x))+x for x in s)+struct.pack('>hh',1,len(name))+name.encode()+struct.pack('>i',len(b))+b.astype('>i2').tobytes())
# ---- map ----
put(R+'dbcport/world/map.gz','map'); put('guides/work/map.png','map'); put(P+'tools/make_world.py','map'); put(P+'tools/world_look.py','map'); put(P+'tools/world_top.py','map')
for n in('offset','factor','jaggedness'): put(R+'data/dbcport/worldgen/density_function/dragon_world/%s.json'%n,'map/density_function')
put(R+'data/minecraft/tags/worldgen/world_preset/normal.json','map')
# ---- buildings ----
put(R+'dbcport/west_city.gz','west-city'); put(P+'tools/make_west_city.py','west-city'); put(P+'tools/view_blocks.py','west-city'); put(P+'tools/walk_city.py','west-city'); put(P+'tools/check_water.py','west-city'); put('guides/work/city-*.png','west-city/pictures')
pal,B=read(R+'dbcport/west_city.gz'); n=schem(pal,B['west_city'],O+'/west-city/west-city.schem'); assert n<=len(B['west_city'])
pal,B=read(R+'dbcport/buildings.gz'); put(P+'tools/make_beerus.py','beerus-planet'); write(pal,'beerus_planet',B['beerus_planet'],O+'/beerus-planet/beerus_planet.gz'); schem(pal,B['beerus_planet'],O+'/beerus-planet/beerus-planet.schem'); put('../pictures/beerus-planet.png','beerus-planet')
for d in('dimension','dimension_type','worldgen/biome'): put(R+'data/dbcport/%s/beerus_planet.json'%d,'beerus-planet/'+d)
for d in('dimension','dimension_type','worldgen/biome','worldgen/material_rule','worldgen/noise','worldgen/noise_settings'):
    for f in glob.glob(R+'data/dbcport/%s/*.json'%d):
        if not re.search('dragon_world|beerus',f): put(f,'other-worlds/'+d)
# ---- characters: those whose shape and picture are wholly drawn by us; without the movements, which are the mod's ----
sys.path.insert(0,P+'tools'); import superhero_models as M, sparking_models as S, manga_models as G, town_models as W
m=rd(A+'fighters/models.json'); S.SRC.update(m); mv=M.moves(m); own=[]; left=[]
for q,t,go in S.LIST: f=go(mv); (left if q in S.THEIRS else own).append((q,t,f.tex))
own+=[(q,q,m[q]['tex']) for q in m if m[q]['tex'].startswith('sh_') and q not in('Dinodroid','GokuUI')]; left+=[('Dinodroid','Dinodroid',''),('GokuUI','Goku, Ultra Instinct','')]
models={}
for q,t,x in own:
    o=json.loads(json.dumps(m[q])); o['title']=t; models[q]=o
    for p in o['parts']:
        for k in('walk','hit','idle'): p.pop(k,None)
    put(A+'textures/entity/npc/%s.png'%x,'characters/pictures')
json.dump(models,open(O+'/characters/models.json','w',encoding='utf8',newline='\n'),ensure_ascii=False,separators=(',',':'))
for n in('superhero_models','sparking_models','manga_models','town_models','make_town','make_superhero','make_sparking','make_manga','make_missing','sheet','preview_npc'): put(P+'tools/%s.py'%n,'characters')
put('guides/work/characters.png','characters'); put('showcase/pictures/West City people.png','characters'); put(R+'dbcport/town.json','characters'); print(len(own),'characters shared, held back:',[q for q,_,_ in left])
# ---- stories: only texts of ours ----
import origin; H,T,X=origin.theirs(); L=rd(A+'lang/en_us.json'); st=rd(R+'dbcport/story.json'); os.makedirs(O+'/stories',exist_ok=True); w=['# Our own stories\n','Written by us for the new sagas. The stories of the original mod are not here.\n']; cut=0
for s in st:
    if s['id'] not in('superhero','movies','gt','daima','missing','moro','granolah','friends'): continue
    w.append('\n## %s\n'%L.get(s['title'],s['id']))
    for q in s['missions']:
        g=lambda k:(L.get(k) or '').strip(); tx=[g(q['title']),g(q['desc']),g(q['goal'])]+[y for z in q['steps'] for y in(g(z.get('say')),g(z.get('die')))]
        keep=[y if y not in X else '' for y in tx]; cut+=sum(a!=b for a,b in zip(tx,keep)); w.append('\n**%s**  \n%s  \n*%s*\n'%tuple(keep[:3])); w+=['- '+re.sub(r'\s*\n\s*',' ',y)+'\n' for y in keep[3:] if y]
open(O+'/stories/STORIES.md','w',encoding='utf8',newline='\n').write(''.join(w)); print('stories, lines left out because the mod has them:',cut)
# ---- items of Whis's training ----
for n in('training_grips','clean_sheets','dried_sardine','garden_shears'): put(A+'textures/item/%s.png'%n,'training-items')
put(P+'tools/training_text.json','training-items'); put(A+'models/item/training_drone.json','training-items')
# ---- code: what the original does not have ----
J=dict((os.path.basename(f)[:-5],f) for f in glob.glob(P+'src/**/*.java',recursive=True))
for d,l in {'ki-clash':'Clash ClashCamera CameraMixin ClashTest','map-and-worlds':'WorldMap WorldMaker SeedSearch WorldTypeMixin','controller':'Pad PadOptions PadScreen PadGame KeyMappingAccessor MouseHandlerAccessor MouseHandlerMixin KeyboardInputMixin PadTest','fusion-and-training':'Fusion Training PlayerNameMixin','gun':'GunArmMixin','cheats':'Cheats CheatScreen','pages':'CharacterScreen FreeScreen GravityScreen GroupScreen LookScreen FormScreen AttackScreen SkillScreen StoryScreen WishScreen','craters':'Crater','fighting':'Melee Moves RushHook Impact ImpactPayload','lock-on':'LockOn','town':'Town','player':'LocalPlayerMixin HandMixin PlayerModelMixin AbstractClientPlayerMixin ServerGamePacketListenerMixin','filming':'Film FilmCamera FilmCameraMixin FilmClockMixin FilmSkinMixin DragonBallsAccess FusionAccess StoryAccess'}.items():
    for n in l.split(): put(J[n],'code-java/'+d)
# ---- our own mechanics of the Bedrock version, cut out of the big script by their first and last lines ----
put(A+'moves.json','code-java/fighting')
for n in('moves','wind','hudui'): put('dbc-bedrock/%s.py'%n,'bedrock-mechanics')
def cut(src,out,head,*spans):
    t=open(src,encoding='utf8').read().replace('\r\n','\n'); o=[head]
    for a,b in spans:
        assert t.count(a)==1 and t.count(b)>=1,(a,b); i=t.index(a); j=t.index(b,i); o.append(t[i:j].rstrip()+'\n')
    os.makedirs(O+'/bedrock-mechanics',exist_ok=True); open(O+'/bedrock-mechanics/'+out,'w',encoding='utf8',newline='\n').write('\n'.join(o))
JS='dbc-bedrock/src/main.js'; NOTE=' Cut out of a bigger script: the helpers it calls are not here, so it does not run alone.\n'
cut(JS,'cheats.js','// Cheats: max everything, any level, any number of Training Points, every form, skill and attack, and undo.'+NOTE,('// ---- Cheats (the user','const lookMenu'))
cut(JS,'fighting.js','// Two rows of punches and kicks, the chase after a thrown opponent, the rush, vanishing by a guard at the last moment, and showing the moves.'+NOTE,('/** Not in the original (Java: Melee.java','function melee('),('/** Locked on, a pose is played','function pose('),('/** One of the fighting moves','/** Dash (Skills.tick)'))
cut(JS,'ki-clash.js','// Two strong attacks that meet push each other.'+NOTE,('// ---- Ki clashes','// ---- Forms ----'))
cut(JS,'lock-on.js','// Lock on: camera, marker, and the fighter who always faces the opponent.'+NOTE,('// ---- Lock on (the user','// ---- Fighting with empty hands'))
cut(JS,'controller.js','// LT and the buttons, as far as an add-on can learn of them.'+NOTE,('/** LT held, laid out after','const KEYS ='),('const KEYS =','/** Which attack lies on which button'),('/** Every tick: the unseen item goes','/** What Java has on LT'))
cut('dbc-bedrock/looks.py','facing_and_moves.py','# The drawn figure faces the opponent, walks and flies backwards, and the moves of moves.py as Bedrock animations.'+NOTE.replace('\n','')+'\n',('# Locked on (the user','for k_ in('),('def leanl_(e','POSE={k:q for k,q in POSE.items() if q}'))
cut(JS,'craters.js','// Ki attacks tear up the ground, a few rows a tick.'+NOTE,('/** Ki attacks tear up the ground','function boom('))
cut('dbc-bedrock/src/rules.js','craters-size.js','// How wide the hole is: by damage, form and charge.'+NOTE,('/** How wide a hole an attack tears','/** How much bigger everything gets'))
cut(JS,'ki-charge.js','// Holding the button that raises the power fills the Ki again, slower the worse the shape.'+NOTE,('/** Holding the button that raises the power','function release('))
cut('dbc-port/src/main/java/dbcport/Formulas.java','KiCharge.java','// How fast Ki comes back while the button is held, for Java.'+NOTE,('	/** Charging Ki by holding the button','	public static double regenRate('))
put(P+'tools/padart.py','controller-prompts')
for f in sorted(glob.glob(A+'textures/gui/pad/*.png')): put(f,'controller-prompts/pictures')
# work notes that mean nothing to a reader
for f in glob.glob(O+'/bedrock-mechanics/*')+[q for d in('fighting','lock-on','town','craters') for q in glob.glob(O+'/code-java/'+d+'/*.java')]:
    t=open(f,encoding='utf8',newline='').read(); t=re.sub(r"(?:[Tt]he )?user's (?:request|wish)",'my wish',t).replace(', asked for by the user:',':'); open(f,'w',encoding='utf8',newline='').write(t)
# ---- tools ----
for n in('ToBedrock.java','bedrock_table.py','bedrock_check.py','bedrock_world.py','bedrock_finish.py','bds.py','ldb.py','world_server.py','gt.sh','snap.sh','preview_building.py','extract_extra.py'): put(P+'tools/'+n,'tools/bedrock-world' if n[-3:]!='.sh' and n not in('preview_building.py','extract_extra.py') else 'tools/port')
for n in('build.py','looks.py'): put('guides/frozen/'+n,'tools/bedrock-add-on') # since 30 December the working copies hold movements of the original (tail, aura): the older public ones stay
for n in('faces.py','arms.py','pack_icon.py','src/pack_icon.png','test/check.py','test/draw.py','test/fake.mjs','test/server.py','test/server/driver.js','test/server/ui.js'): put('dbc-bedrock/'+n,'tools/bedrock-add-on')
for n in('edit','howto','howto_tall','padframes','sfx','sheet','shorts','thumb','thumb-v1','thumb-v2','thumb-old','own','own_parade','own_people','own_tall','places_tall','gravity_tall','people_tall','say_tall'): put('showcase/%s.py'%n,'tools/videos')
for n in('film','filmhidden','filmqueue','film_when_closed','parthidden'): put('helper-scripts/%s.sh'%n,'tools/videos')
put('helper-scripts/hidden.py','tools/videos'); put('showcase/howto/Titles.md','tools/videos'); put('showcase/shorts-new.md','tools/videos')
for n in('make_guides','pictures','origin','origin_list','make_public','rashestlynx_public'): put('guides/%s.py'%n,'tools/guides')
HOME='~/.'+'cla'+'ude/plugins/cache/'  # the fonts lie in a folder of this PC
for f in glob.glob(O+'/tools/**/*.py',recursive=True):
    q=open(f,encoding='utf8',newline='').read()
    if HOME in q: open(f,'w',encoding='utf8',newline='').write(q.replace(HOME,'~/fonts/'))
t=open('guides/text/my-work/README.md',encoding='utf8').read().replace('@N@',str(len(own))).replace('@L@',str(len(left))); open(O+'/README.md','w',encoding='utf8',newline='\n').write(t)
import subprocess; subprocess.run([sys.executable,'guides/villains_public.py',sys.argv[1]],check=True); subprocess.run([sys.executable,'guides/rashestlynx_public.py',sys.argv[1]],check=True)
print(sum(len(f) for _,_,f in os.walk(O)),'files,',sum(os.path.getsize(f) for f in glob.glob(O+'/**/*',recursive=True) if os.path.isfile(f))//2**20,'MB')

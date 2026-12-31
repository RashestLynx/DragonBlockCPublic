"""Checks the finished packs: every file is valid, everything one file names exists in another. Usage: python test/check.py"""
import json,os,re,struct,sys
from PIL import Image
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\','/')+'/dist/'; B,R=H+'dbc_bp/',H+'dbc_rp/'; bad=[]; n=0
def ok(c,t):
    global n; n+=1
    if not c: bad.append(t)
J={}
for root in(B,R):
    for d,_,fs in os.walk(root):
        for f in fs:
            p=os.path.join(d,f).replace('\\','/'); rel=p[len(H):]; ok(len(rel)<100,'path too long '+rel); ok(rel==rel.lower() or 'en_US' in rel or 'texts' in rel,'capital letters '+rel)
            if f.endswith('.json'): J[p]=json.load(open(p,encoding='utf-8'))
            if f.endswith('.png'): im=Image.open(p); ok(im.width<=512 and im.height<=512,'huge '+rel)
sub=lambda r,k:{p:v for p,v in J.items() if p.startswith(r+k)}
geo={g['description']['identifier']:g for v in sub(R,'models/').values() for g in v['minecraft:geometry']}; an={a for v in sub(R,'animations/').values() for a in v['animations']}; rc={c for v in sub(R,'render_controllers/').values() for c in v['render_controllers']}|{'controller.render.armor'}
for p,d in sub(R,'animations/').items():
    for k,a in d['animations'].items(): ok('bones' not in a or a['bones'] and all(a['bones'].values()),p+' '+k+' is empty: the game throws the file out')
tex=lambda t:os.path.exists(R+t+'.png') or t=='textures/misc/enchanted_actor_glint'
MAT={'breeze_wind','entity_alphatest','entity_emissive_alpha','armor','armor_enchanted'}
def client(p,d):
    for t in d['textures'].values(): ok(tex(t),p+' texture '+t)
    for g in d['geometry'].values(): ok(g in geo or g.startswith('geometry.humanoid.armor.'),p+' geometry '+g)
    for a in d.get('animations',{}).values(): ok(a in an,p+' animation '+a)
    for a in d.get('scripts',{}).get('animate',[]): [ok(k in d.get('animations',{}),p+' animate '+str(k)) for k in (a if isinstance(a,dict) else [a])]   # an entry can carry a condition: {name: when}
    for m in d['materials'].values(): ok(m in MAT,p+' material '+m)
    for c in d['render_controllers']: ok((c if isinstance(c,str) else list(c)[0]) in rc,p+' controller '+str(c))
E=set()
for p,v in sub(R,'entity/').items(): d=v['minecraft:client_entity']['description']; client(p,d); E.add(d['identifier'])
for t in re.findall(r'"texture": "(textures/ui/dbc_[^"]+)"',json.dumps(J[R+'ui/hud_screen.json'])): ok(os.path.exists(R+t+'.png'),'the stats name a missing picture '+t)
for p,v in sub(R,'attachables/').items(): client(p,v['minecraft:attachable']['description']); ok('variable.is_first_person' not in json.dumps(v),p+' asks for the view the wrong way: the game knows c.is_first_person, and draws nothing otherwise')
S={v['minecraft:entity']['description']['identifier'] for v in sub(B,'entities/').values()}; S.discard('minecraft:player'); ok(S==E,'server and client characters differ '+str(S^E)[:200])
icons=J[R+'textures/item_texture.json']['texture_data']; terrain=J[R+'textures/terrain_texture.json']['texture_data']
for k,v in list(icons.items())+list(terrain.items()): ok(tex(v['textures']),k+' picture')
items=set(); blocks=set()
for p,v in sub(B,'items/').items(): i=v['minecraft:item']; items.add(i['description']['identifier']); ic=i['components']['minecraft:icon']; ok(ic in icons,p+' icon '+ic); ok(i['components'].get('minecraft:display_name',{}).get('value'),p+' name')
for p,v in sub(B,'blocks/').items():
    b=v['minecraft:block']; blocks.add(b['description']['identifier']); c=b['components']; ok(all(m['texture'] in terrain or m['texture']=='stone' for m in c['minecraft:material_instances'].values()),p+' picture'); g=c['minecraft:geometry']; g=g['identifier'] if isinstance(g,dict) else g; ok(g in('minecraft:geometry.full_block','minecraft:geometry.cross') or g in geo,p+' shape '+str(g)); ok('*' in c['minecraft:material_instances'],p+' *')
ok(not items&blocks,'same name twice '+str(items&blocks))
for p in sub(R,'attachables/').values(): ok(p['minecraft:attachable']['description']['identifier'] in items,'worn thing without item')
for p,v in sub(B,'recipes/').items():
    t=json.dumps(v)
    for q in set(re.findall(r'"(dbc:[a-z0-9_]+)"',t)): ok(q in items|blocks or q==list(v.values())[1]['description']['identifier'],p+' unknown '+q)
    r=v.get('minecraft:recipe_shaped')
    if r: ok(len({len(x) for x in r['pattern']})==1 and set(''.join(r['pattern']))-{' '}<=set(r['key']) and set(r['key'])<=set(''.join(r['pattern'])),p+' pattern')
for g in geo.values():
    names=[b['name'] for b in g['bones']]; ok(len(names)==len(set(names)),'bones '+g['description']['identifier']); seen=set()
    for b in g['bones']: ok('parent' not in b or b['parent'] in seen,'parent '+b['name']); seen.add(b['name'])
class N:
    def __init__(s,d): s.d=d; s.i=0
    def f(s,t): v=struct.unpack_from('<'+t,s.d,s.i)[0]; s.i+=struct.calcsize(t); return v
    def s(s): l=s.f('H'); v=s.d[s.i:s.i+l].decode(); s.i+=l; return v
    def v(s,t):
        if t==1: return s.f('b')
        if t==3: return s.f('i')
        if t==8: return s.s()
        if t==9:
            e=s.f('b'); c=s.f('i')
            if e==3: v=struct.unpack_from('<%di'%c,s.d,s.i); s.i+=4*c; return v
            return [s.v(e) for _ in range(c)]
        if t==10:
            o={}
            while (k:=s.f('b')): name=s.s(); o[name]=s.v(k)
            return o
        raise ValueError(t)
sd=B+'structures/dbc/'; count=0; used=set()
for f in os.listdir(sd):
    r=N(open(sd+f,'rb').read()); assert r.f('b')==10; r.s(); o=r.v(10); ok(r.i==len(r.d),f+' ends early'); x,y,z=o['size']; idx,two=o['structure']['block_indices']; pal=o['structure']['palette']['default']['block_palette']; ok(len(idx)==len(two)==x*y*z and max(idx)<len(pal) and max(x,z)<=64 and y<=384,f+' size'); count+=len(idx)-idx.count(-1); used|={b['name'] for b in pal}
ok(all(u.startswith('minecraft:') or u in blocks for u in used),'unknown building block'); js=open(B+'scripts/data.js',encoding='utf-8').read(); pieces=re.findall(r'\["([a-z_]+_\d+_\d+(?:_\d+)?)"',js); ok(len(pieces)==len(os.listdir(sd)) and all(os.path.exists(sd+q+'.mcstructure') for q in pieces),'pieces'); ok('dbcport.' not in js.replace('dbcport.m.',''),'raw text key '+str(re.findall(r'.{20}dbcport\..{20}',js)[:3]))
print(n,'checks,',len(bad),'bad;',len(S),'entities,',len(items),'items,',len(blocks),'blocks,',count,'building blocks'); [print('  ',b) for b in bad[:25]]; sys.exit(bool(bad))

"""Puts the ready Bedrock world together: python tools/bedrock_finish.py STORE OUTFOLDER [WORLD_TO_TAKE_THE_SETTINGS_FROM]   STORE is what bedrock_world.py left in build/final. Writes the database, the settings (seed, start,
name), the packs of the newest add-on and the add-on's note that this is the drawn land (scriptevent dbc:land does the same). Nothing of the world that lends its settings is changed."""
import sys,os,struct,json,shutil,subprocess,glob
H=os.path.dirname(os.path.abspath(__file__)); STORE,OUT=sys.argv[1:3]; FROM=sys.argv[3] if len(sys.argv)>3 else next(d for d in sorted(glob.glob(os.environ['APPDATA']+'/Minecraft Bedrock/Users/*/games/com.mojang/minecraftWorlds/*'),key=os.path.getmtime,reverse=True) if open(d+'/levelname.txt',encoding='utf-8').read().strip()=='My Dragon Block C')
BP=os.path.join(H,'../../dbc-bedrock/dist/dbc_bp/manifest.json') if os.path.exists(os.path.join(H,'../../dbc-bedrock/dist')) else os.environ['DBC_BP']; m=json.load(open(BP,encoding='utf-8')); ID,VER=m['header']['uuid'],m['header']['version']; RP=next(d['uuid'] for d in m['dependencies'] if 'uuid' in d)
s=lambda t:struct.pack('<H',len(t.encode()))+t.encode(); note=b'\n'+s('')+b'\n'+s(ID)+b'\x08'+s('dbc:land')+s('1')+b'\0\0'; k=b'DynamicProperties'
for e in('bin','idx'): open(STORE+'/zz_note.'+e,'wb').close()
open(STORE+'/zz_note.ext','wb').write(struct.pack('>i',len(k))+k+struct.pack('>i',len(note))+note)
assert not os.path.exists(OUT),OUT+' is there already'; os.makedirs(OUT)
r=subprocess.run(['C:/Program Files/Eclipse Adoptium/jdk-25.0.4.101-hotspot/bin/java','-Xmx4G','-cp',H+'/../build/tob','ToBedrock','db',STORE,OUT+'/db'],capture_output=True,text=True,creationflags=0x4000); print(r.stdout,r.stderr[-800:]); assert r.returncode==0
b=bytearray(open(FROM+'/level.dat','rb').read())
def put(n,t,v):
    q=bytes([t])+s(n); i=b.find(q); assert i>0 and b.find(q,i+1)<0,n; i+=len(q)
    if t==8: l=struct.unpack_from('<H',b,i)[0]; b[i:i+2+l]=s(v)
    else: f={1:'<b',3:'<i',4:'<q',5:'<f'}[t]; b[i:i+struct.calcsize(f)]=struct.pack(f,v)
NAME='Dragon Block C World'
for q in(('LevelName',8,NAME),('RandomSeed',4,3083510),('SpawnX',3,42),('SpawnY',3,67),('SpawnZ',3,190),('LimitedWorldOriginX',3,42),('LimitedWorldOriginZ',3,190),('Time',4,0),('currentTick',4,1),('GameType',3,0),('hasBeenLoadedInCreative',1,0),('rainLevel',5,0.),('showcoordinates',1,1)): put(*q)
b[4:8]=struct.pack('<i',len(b)-8)
for f in('level.dat','level.dat_old'): open(OUT+'/'+f,'wb').write(b)
open(OUT+'/levelname.txt','w',encoding='utf-8').write(NAME)
for f,i in(('behavior',ID),('resource',RP)): json.dump([{'pack_id':i,'version':VER}],open(OUT+'/world_%s_packs.json'%f,'w'))
print(OUT,'%.2f GB'%(sum(os.path.getsize(f) for f in glob.glob(OUT+'/**/*',recursive=True) if os.path.isfile(f))/2**30),'add-on',VER)

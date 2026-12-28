"""Plays the add-on on Mojang's Bedrock server in a test world of its own. Usage: python test/server.py SERVERFOLDER PORT PART...
PART: things blocks entities forms attacks real fly worlds masters story death fusion groups rides plants gear | plain (only start the add-on as the user gets it)"""
import subprocess,sys,threading,time,os,re,json,shutil,collections
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); S=sys.argv[1]; PORT=int(sys.argv[2]); parts=sys.argv[3:]; W=S+'/worlds/'+os.environ.get('WORLD','dbctest'); plain=parts==['plain']; LIM=float(os.environ.get('LIM','150'))
def rd(p): return json.load(open(p,encoding='utf-8'))
def nbt():
    p=W+'/level.dat'; b=bytearray(open(p,'rb').read()); k=b'\n\x0b\x00experiments'; i=b.find(k); assert i>0
    for n in(b'experiments_ever_used',b'saved_with_toggled_experiments'):
        j=b.find(n,i); b[j+len(n)]=1
    if b.find(b'gametest',i,i+200)<0: b[i+len(k):i+len(k)]=b'\x01\x08\x00gametest\x01'; b[4:8]=(len(b)-8).to_bytes(4,'little')
    open(p,'wb').write(b)
def pack():
    shutil.rmtree(S+'/behavior_packs/test_bp',ignore_errors=True); new=rd(H+'/dist/files.json'); p=S+'/copied.json'; old=rd(p) if os.path.exists(p) else {}
    f=lambda q: S+('/behavior_packs/' if q.startswith('dbc_bp') else '/resource_packs/')+q
    for q,h in new.items():
        if old.get(q)!=h: os.makedirs(os.path.dirname(f(q)),exist_ok=True); shutil.copyfile(H+'/dist/'+q,f(q))
    for q in old:
        if q not in new and os.path.exists(f(q)): os.remove(f(q))
    json.dump({q:h for q,h in new.items() if not q.startswith(('dbc_bp/scripts','dbc_bp/manifest'))},open(p,'w'))
    l=[]
    if not plain:
        q=S+'/behavior_packs/dbc_bp'; T=H+'/test/server/'
        for f in('ui.js','real.js'): shutil.copy(T+f,q+'/scripts/'+f)
        t=open(q+'/scripts/main.js',encoding='utf-8').read(); assert t.count('"@minecraft/server-ui"')==1; open(q+'/scripts/main.js','w',encoding='utf-8').write(t.replace('"@minecraft/server-ui"','"./ui.js"'))
        bl=[x[:-5] for x in os.listdir(q+'/blocks')]; open(q+'/scripts/part.js','w').write('export const PART = %s;'%json.dumps(parts)); t=open(q+'/scripts/real.js',encoding='utf-8').read().replace('BLOCKS = D.BLOCKS ?? []','BLOCKS = %s'%json.dumps(bl)); open(q+'/scripts/real.js','w',encoding='utf-8').write(t)
        m=rd(q+'/manifest.json'); m['modules'][-1]['entry']='scripts/real.js'; json.dump(m,open(q+'/manifest.json','w'))
        q=S+'/behavior_packs/test_bp'; os.makedirs(q+'/scripts'); shutil.copy(T+'driver.js',q+'/scripts/driver.js'); u='7a1d0c52-6f0b-4c53-9d59-0c1f6b7e1a0'
        json.dump({'format_version':2,'header':{'name':'driver','description':'test only','uuid':u+'1','version':[1,0,0],'min_engine_version':[1,26,70]},'modules':[{'type':'script','language':'javascript','entry':'scripts/driver.js','uuid':u+'2','version':[1,0,0]}],'dependencies':[{'module_name':'@minecraft/server','version':'beta'},{'module_name':'@minecraft/server-gametest','version':'beta'}]},open(q+'/manifest.json','w')); l=[{'pack_id':u+'1','version':[1,0,0]}]
    os.makedirs(W,exist_ok=True)
    for k,n in(('behavior_packs','dbc_bp'),('resource_packs','dbc_rp')):
        h=rd(S+'/'+k+'/'+n+'/manifest.json')['header']; json.dump([{'pack_id':h['uuid'],'version':h['version']}]+(l if k[0]=='b' else []),open(W+'/world_'+k+'.json','w'))
def run(lim,stop):
    t0=time.time(); p=subprocess.Popen([S+'/bedrock_server.exe'],cwd=S,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf-8',errors='replace'); ev=threading.Event(); out=[]
    def rdr():
        for x in p.stdout:
            out.append('%5.1f %s'%(time.time()-t0,x.rstrip()))
            if 'DBC ' in x: print(x[x.index('DBC '):].rstrip()[:int(os.environ.get('W','700'))],flush=True)
            if stop in x or 'ran with error' in x: ev.set()
        ev.set()
    threading.Thread(target=rdr,daemon=True).start()
    if os.environ.get('PROFILE') and stop=='DBC-DONE':   # Mojang's own profiler: a .cpuprofile of everything the scripts did
        while not any('Server started' in x for x in out) and p.poll() is None: time.sleep(0.2)
        time.sleep(6); p.stdin.write('script profiler start\n'); p.stdin.flush()
        hit=ev.wait(min(lim,float(os.environ['PROFILE']))); p.stdin.write('script profiler stop\n'); p.stdin.flush(); time.sleep(4); hit=ev.wait(lim)
    else: hit=ev.wait(lim)
    if plain: time.sleep(5)
    try: p.stdin.write('stop\n'); p.stdin.flush(); p.wait(20)
    except Exception: p.kill(); out.append('      KILLED')
    return out,hit
pr=S+'/server.properties'; t=open(pr,encoding='utf-8').read(); t=re.sub(r'(?m)^server-port=.*$','server-port=%d'%PORT,t); t=re.sub(r'(?m)^server-portv6=.*$','server-portv6=%d'%(PORT+1),t); t=re.sub(r'(?m)^level-name=.*$','level-name='+os.path.basename(W),t); open(pr,'w',encoding='utf-8').write(t)
if not os.path.exists(W+'/level.dat'): sys.argv; pack(); run(60,'Server started')
elif os.environ.get('FRESH'): shutil.rmtree(W); pack(); run(60,'Server started')
if not plain: nbt()
pack(); out,hit=run(LIM,'Server started' if plain else 'DBC-DONE'); open(S+'/last.log','w',encoding='utf-8').write('\n'.join(out))
c=collections.OrderedDict()
for x in out:
    y=re.sub(r'^\s*[\d.]+ (\[[\d: -]+(\w+)\])? ?',lambda m:(m.group(2) or '')+' ',x).strip()
    if 'DBC' in y: continue
    if not re.search(r'ERROR|WARN|DBC|driver|KILLED|rror:',y) or 'Vanilla Block' in y or 'llow' in y and 'list' in y or '=====' in y: continue
    k=re.sub(r"\d+|[\w./-]*\.json|dbc:\w+",'#',y) if 'DBC' not in y else y; c.setdefault(k,[0,y]); c[k][0]+=1
for n,y in list(c.values())[:60]: print((str(n)+'x ' if n>1 else '')+y[:int(os.environ.get('W','420'))])
if not hit: print('NOT FINISHED in',LIM,'s; last:',*out[-3:],sep='\n')

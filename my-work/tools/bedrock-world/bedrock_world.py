"""Makes the ready Bedrock world out of the Java version's land: python tools/bedrock_world.py [FIRST LAST]  (rows of squares, -95 to 95). Works only while nobody plays Minecraft on this computer. Works in strips of four rows: the Java server without a window
generates a strip, ToBedrock turns it into Bedrock's form, and the strip's Java files are taken away again. Can be stopped at any time: it goes on where it was. Everything lies in build/."""
import subprocess,sys,os,shutil,time,json,glob
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); JD='C:/Program Files/Eclipse Adoptium/jdk-25.0.4.101-hotspot/bin/'; MAP='src/main/resources/dbcport/world/map.gz'; CPUS=os.environ.get('DBC_CPUS','10'); LOW=0x4000
note='build/world_done.json'; done=json.load(open(note)) if os.path.exists(note) else []; a,b=(int(sys.argv[1]),int(sys.argv[2])) if len(sys.argv)>2 else (-95,95)
def java(*q): r=subprocess.run([JD+'java','-Dcpus='+str(min(3,max(2,int(CPUS)-2))),'-Xmx3G','-cp','build/tob','ToBedrock',*map(str,q)],capture_output=True,text=True,creationflags=LOW); assert r.returncode==0,r.stderr[-1500:]; return r.stdout
def say(*q): print(time.strftime('%H:%M:%S'),*q,flush=True)
subprocess.run([JD+'javac','-d','build/tob','tools/ToBedrock.java'],check=True); os.makedirs('build/final',exist_ok=True)
def quiet():
    """waits until Minecraft has been closed for two minutes"""
    n=0; told=False
    while n<4:
        t=subprocess.run(['tasklist','/NH','/FO','CSV'],capture_output=True,text=True,errors='replace').stdout; n=0 if '"Minecraft.Windows.exe"' in t or '"javaw.exe"' in t else n+1
        if n==0 and not told: say('waiting: somebody plays Minecraft'); told=True
        if n and not told: break
        if n<4: time.sleep(30)
    if told: say('going on')
strips=[(r,min(b,r+3)) for r in range(a,b+1,4)]; strips.sort(key=lambda q:abs(q[0]+2))   # from the middle outwards
for r,e in strips:
    if r in done: continue
    if shutil.disk_usage('C:/').free<14<<30: say('less than 14 GB free: stopped'); sys.exit(1)
    W='build/strip'; F=W+'/world/dimensions/minecraft/overworld'; t=time.time()
    if not os.path.exists(W+'/row.txt') or open(W+'/row.txt').read()!=str(r): shutil.rmtree(W,ignore_errors=True); os.makedirs(W); open(W+'/row.txt','w').write(str(r))
    go=0
    while True:
        quiet(); out=subprocess.run([sys.executable,'tools/world_server.py','strip','7200','wait 7200'],env=dict(os.environ,DBC_BARE='1',DBC_POLITE='1',DBC_MAKE='%d:%d:%s'%(r,e,'5'),DBC_CPUS=CPUS),capture_output=True,text=True,encoding='utf-8',errors='replace').stdout
        if 'MAKE finished' in out: break
        if 'PAUSED' in out: say('stopped for a game'); continue
        go+=1; say('server ended early, once more:',out[-600:])
        if go>5: sys.exit('strip %d failed'%r)
    say('rows',r,e,'made in %.0f s'%(time.time()-t),[x for x in out.splitlines() if 'MAKE' in x][-2][-90:]); java('states',F+'/region','build/states_strip.txt')
    al=set(open('build/states.txt',encoding='utf8').read().splitlines())|set(open('build/states_strip.txt',encoding='utf8').read().splitlines()); open('build/states.txt','w',encoding='utf8',newline='\n').write('\n'.join(sorted(al))+'\n'); say(subprocess.run([sys.executable,'tools/bedrock_table.py','build/states.txt','build/table.txt'],capture_output=True,text=True,check=True).stdout.replace('\n',' '))
    for f in glob.glob('build/final/b%d_*'%r): os.remove(f)
    say(java('chunks',F+'/region',F+'/entities','build/table.txt','build/final',MAP,256+r,r,e).replace('\n',' | ')); say(java('sea',MAP,'build/table.txt','build/final',r,e).strip()); done.append(r); json.dump(done,open(note,'w')); shutil.rmtree(W,ignore_errors=True); say(len(done),'strips done, %.1f GB so far, %.0f s'%(sum(os.path.getsize(f) for f in glob.glob('build/final/*'))/2**30,time.time()-t))
say('ALL DONE')

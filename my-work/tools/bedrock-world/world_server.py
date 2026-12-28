"""Runs the game's server without a window in build/FOLDER and types commands: python tools/world_server.py FOLDER SECONDS CMD... ; "wait N" waits N seconds, DBC_BARE=1 leaves the mod's buildings out, DBC_POLITE=1 stops as soon as somebody starts playing Minecraft."""
import subprocess,sys,time,threading,os,shutil
def playing(): t=subprocess.run(['tasklist','/NH','/FO','CSV'],capture_output=True,text=True,errors='replace').stdout; return '"Minecraft.Windows.exe"' in t or '"javaw.exe"' in t
POLITE=os.environ.get('DBC_POLITE')
f,lim=sys.argv[1],float(sys.argv[2]); e=dict(os.environ,DBC_SERVER='build/'+f,JAVA_HOME='C:/Program Files/Eclipse Adoptium/jdk-25.0.4.101-hotspot'); os.makedirs('build/'+f,exist_ok=True)
if f!='world':
    for q in('eula.txt','server.properties'): os.path.exists('build/%s/%s'%(f,q)) or shutil.copy('build/world/'+q,'build/%s/%s'%(f,q))
p=subprocess.Popen(['cmd','/c','.\\gradlew.bat','runServer','--console=plain'],env=e,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf-8',errors='replace',creationflags=0x4000); up=threading.Event(); done=threading.Event(); t0=time.time(); log=open('build/%s.log'%f,'w',encoding='utf-8')
def rd():
    for x in p.stdout:
        log.write(x); log.flush()
        if 'Done (' in x: up.set()
        if any(q in x for q in('Done (','ERROR','stands at','No fitting','Exception','Caused','rror:','commands.','located','nearest','MAKE')) : print('%5.1f'%(time.time()-t0),x.rstrip()[:260],flush=True)
    up.set(); done.set()
threading.Thread(target=rd,daemon=True).start(); up.wait(lim)
def say(c):
    try: p.stdin.write(c+'\n'); p.stdin.flush()
    except OSError: pass
for c in sys.argv[3:]:
    if time.time()-t0>lim or done.is_set(): break
    if c.startswith('wait '):
        if POLITE: subprocess.run(['powershell','-NoProfile','-Command',"Get-CimInstance Win32_Process -Filter \"Name='java.exe'\" | ? { $_.CommandLine -match 'dbcport.make' } | % { (Get-Process -Id $_.ProcessId).PriorityClass='Idle' }"],capture_output=True)
        end=time.time()+float(c[5:])
        while time.time()<end and not done.wait(min(8,max(0,end-time.time()))):
            if POLITE and playing(): print('PAUSED: somebody plays',flush=True); break
    else: say(c)
say('stop'); done.wait(40) or subprocess.run(['taskkill','/T','/F','/PID',str(p.pid)]); print('%.0f s'%(time.time()-t0))

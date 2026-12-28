"""Runs Mojang's Bedrock server without a window on one of its worlds: python tools/bds.py SERVER_FOLDER WORLD PORT SECONDS STOPWORD ; prints its output."""
import sys,subprocess,re,threading,time
S,W,PORT,LIM,STOP=sys.argv[1],sys.argv[2],int(sys.argv[3]),float(sys.argv[4]),sys.argv[5]; pr=S+'/server.properties'; old=t=open(pr,encoding='utf-8').read()
for k,v in(('server-port',PORT),('server-portv6',PORT+1),('level-name',W)): t=re.sub(r'(?m)^%s=.*$'%k,'%s=%s'%(k,v),t)
open(pr,'w',encoding='utf-8').write(t); p=subprocess.Popen([S+'/bedrock_server.exe'],cwd=S,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf-8',errors='replace',creationflags=0x4000); ev=threading.Event()
def rd():
    for x in p.stdout:
        print(x.rstrip(),flush=True)
        if STOP in x: ev.set()
    ev.set()
threading.Thread(target=rd,daemon=True).start(); ev.wait(LIM)
try: p.stdin.write('stop\n'); p.stdin.flush(); p.wait(int(__import__("os").environ.get("WAITEND","60")))
except Exception: p.kill()
open(pr,'w',encoding='utf-8').write(old)

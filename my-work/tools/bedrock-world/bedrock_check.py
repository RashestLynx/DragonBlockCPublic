"""Opens a converted database in Mojang's Bedrock server and asks it for one of each block and for ground heights: python tools/bedrock_check.py SERVER DB JAVAWORLD PORT [every]"""
import sys,os,json,shutil,subprocess,struct,collections; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
from ldb import *; from world_look import chunks,heights
B,DB,J,PORT=sys.argv[1:5]; W=B+'/worlds/drawn'; SEED=3083510
def lnbt(b,p):
    def st(p): n=struct.unpack_from('<H',b,p)[0]; return b[p+2:p+2+n].decode(),p+2+n
    def v(t,p):
        if t in(1,2,3,4,5,6): f='<'+'bhiqfd'[t-1]; return struct.unpack_from(f,b,p)[0],p+struct.calcsize(f)
        if t==8: return st(p)
        o={}
        while b[p]: e=b[p]; k,p=st(p+1); o[k],p=v(e,p)
        return o,p+1
    t=b[p]; k,p=st(p+1); return v(t,p)
if not os.path.exists(W+'/level.dat'):
    pr=B+'/server.properties'; old=open(pr,encoding='utf-8').read(); import re; open(pr,'w',encoding='utf-8').write(re.sub(r'(?m)^level-seed=.*$','level-seed=%d'%SEED,old)); subprocess.run([sys.executable,H+'/bds.py',B,'drawn',PORT,'40','Server started'],stdout=subprocess.DEVNULL); open(pr,'w',encoding='utf-8').write(old)
    b=bytearray(open(W+'/level.dat','rb').read()); k=b'\n\x0b\x00experiments'; i=b.find(k)
    for n in(b'experiments_ever_used',b'saved_with_toggled_experiments'): j=b.find(n,i); b[j+len(n)]=1
    if b.find(b'gametest',i,i+200)<0: b[i+len(k):i+len(k)]=b'\x01\x08\x00gametest\x01'; b[4:8]=(len(b)-8).to_bytes(4,'little')
    open(W+'/level.dat','wb').write(b)
shutil.rmtree(W+'/db'); shutil.copytree(DB,W+'/db'); shutil.copy(B+'/worlds/probe/world_behavior_packs.json',W)
seen={}; tops=[]
for f in glob.glob(DB+'/*.ldb'):
    for k,_,v in table(f):
        if len(k)!=10 or k[8]!=0x2f: continue
        cx,cz=struct.unpack('<2i',k[:8]); y=k[9]-256*(k[9]>127); p=3; bits=v[p]>>1; per=32//bits; nw=(4096+per-1)//per; w=v[p+1:p+1+4*nw]; p+=1+4*nw; n=struct.unpack_from('<i',v,p)[0]; p+=4; new={}
        for i in range(n):
            a=p; q,p=lnbt(v,p)
            if v[a:p] not in seen: seen[v[a:p]]=None; new[i]=(v[a:p],q)
        if new:
            for i in range(4096):
                x=struct.unpack_from('<I',w,i//per*4)[0]>>i%per*bits&(1<<bits)-1
                if x in new: a,q=new.pop(x); seen[a]=[cx*16+(i>>8),y*16+(i&15),cz*16+(i>>4&15),q['name'],q['states']]
                if not new: break
for c in chunks(J):
    if c['status']=='minecraft:full' and (c['xPos']*7+c['zPos']*3)%11==0: h=heights(c['Heightmaps']['MOTION_BLOCKING_NO_LEAVES']); tops.append([c['xPos']*16+5,c['zPos']*16+9,int(h[9,5])-1])
ok={k[:8] for f in glob.glob(DB+'/*.ldb') for k,_,_ in table(f) if len(k)==9}; tops=[t for t in tops if struct.pack('<2i',t[0]>>4,t[1]>>4) in ok]; S=[v for v in seen.values() if v]; cells=collections.defaultdict(lambda:[[],[]])
for s in S: cells[(s[0]//160,s[2]//160)][0].append(s)
for t in tops: cells[(t[0]//160,t[1]//160)][1].append(t)
cells=dict(sorted(cells.items(),key=lambda c:-len(c[1][0]))[:int(sys.argv[5]) if len(sys.argv)>5 else 24]); P=B+'/behavior_packs/probe_bp/scripts/p.js'; keep=open(P).read()
open(P,'w').write('const C=%s;'%json.dumps([[k,v] for k,v in cells.items()])+'''
import {world,system} from "@minecraft/server"; const say=s=>console.warn("CHECK "+s);
system.runInterval(()=>say("beat "+system.currentTick),20); world.afterEvents.worldLoad.subscribe(()=>system.run(async()=>{ say("go"); const d=world.getDimension("overworld"); const m={},ids=new Set(); let good=0,bad=0,h=0,hb=0,off=0; try {
 for (const [[cx,cz],[S,T]] of C) { const x=cx*160,z=cz*160; try{d.runCommand("tickingarea remove_all");}catch{} await system.waitTicks(4); d.runCommand(`tickingarea add ${x} 0 ${z} ${x+159} 0 ${z+159} t true`); const up=(a,b)=>{try{return !!d.getBlock({x:a,y:60,z:b});}catch{return false;}}; for (let i=0;i<40&&!(up(x,z)&&up(x+159,z+159)&&up(x+80,z+80)&&up(x+159,z)&&up(x,z+159));i++) await system.waitTicks(2);
  say(`area ${cx} ${cz} `+[up(x,z),up(x+159,z+159),up(x+80,z+80),up(x+159,z),up(x,z+159)]);
  for (const [a,y,b,n,s] of S) { let q; try{q=d.getBlock({x:a,y,z:b});}catch{} if(!q){off++;continue;} const r=q.permutation.getAllStates(); let why=q.typeId!==n?"is "+q.typeId:""; for (const k in s) if (r[k]!==undefined && Number(r[k])!==Number(s[k]) && String(r[k])!==String(s[k])) why+=" "+k+"="+r[k]+" not "+s[k]; if (why) {bad++; if(bad<70) say("BAD "+n+" "+why+" at "+[a,y,b]);} else good++; }
  for (const [a,b,y] of T) { let q; try{q=d.getTopmostBlock({x:a,z:b},319);}catch{} if(!q){off++;continue;} try { if (Math.abs(q.location.y-y)>1){hb++; if(hb<12) say("HEIGHT "+[a,b]+" "+q.typeId+" "+q.location.y+" java "+y);} else h++; } catch { off++; } }
  await system.waitTicks(6); for (const e of d.getEntities()) if (!ids.has(e.id)) { ids.add(e.id); m[e.typeId]=(m[e.typeId]??0)+1; } }
 say("creatures "+JSON.stringify(m)); } catch(e){say("ERR "+e+e.stack);} say(`blocks good ${good} bad ${bad}, heights good ${h} bad ${hb}, not loaded ${off}`); say("END"); }));''')
r=subprocess.run([sys.executable,H+'/bds.py',B,'drawn',PORT,os.environ.get('LIM','85'),'CHECK END'],capture_output=True,text=True,encoding='utf-8',errors='replace').stdout; open(P,'w').write(keep); open('build/check.log','w',encoding='utf-8').write(r)
for x in r.splitlines():
    if 'CHECK' in x and 'beat' not in x and ' area ' not in x or 'ERROR' in x: print(x[x.find('CHECK') if 'CHECK' in x else 0:][:260])

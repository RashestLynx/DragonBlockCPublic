"""Walks through West City from Capsule Corp's gate (steps of one block, ladders, doors) and says which spots can be reached: python tools/walk_city.py"""
import sys,os,collections; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from make_west_city import C,L,MID,PL1,AIR
SOFT=('air','ladder','poppy','dandelion','azure_bluet','oxeye_daisy','pink_tulip','short_grass','cornflower','blue_orchid','allium','orange_tulip','fern','red_carpet','medical_liquid','medical_pod_door','water')
name=lambda k:C.get(k,'x:air' if k[1]>=0 else 'x:ground').split(':')[1].split('[')[0]; free=lambda x,y,z:name((x,y,z)) in SOFT; lad=lambda k:name(k) in('ladder','water')
stand=lambda x,y,z:free(x,y,z) and free(x,y+1,z) and (not free(x,y-1,z) or lad((x,y,z)) or lad((x,y-1,z)))
S=(MID,0,PL1+2); seen={S}; q=collections.deque([S])
while q:
    x,y,z=q.popleft()
    if lad((x,y,z)):
        for k in((x,y+1,z),(x,y-1,z)):
            if free(*k) and k not in seen: seen.add(k); q.append(k)
    for a,b in((1,0),(-1,0),(0,1),(0,-1)):
        X,Z=x+a,z+b
        if not(0<=X<=L and 0<=Z<=L): continue
        for Y in(y+1,y,y-1,y-2,y-3):
            if Y==y+1 and not free(x,y+2,z): continue
            if not free(X,Y,Z) or not free(X,Y+1,Z): 
                if Y<=y: break
                continue
            if stand(X,Y,Z):
                if (X,Y,Z) not in seen: seen.add((X,Y,Z)); q.append((X,Y,Z))
                break
near=lambda x,y,z,r=2:any((x+a,y+b,z+c) in seen for a in range(-r,r+1) for b in(-1,0,1) for c in range(-r,r+1))
c,d=MID,MID-6; T=dict(hall=(c,0,d),living=(c+20,0,d+20),kitchen=(c-15,0,d+12),lab=(c+15,0,d-17),workshop=(c-12,0,d-12),gravity=(c-46,1,d),medical=(c+46,0,d),bedrooms=(c+23,8,d+9),garden=(c+10,16,d+3),back_yard=(c,0,d-45),pool=(c+40,0,d+33),ship=(c-42,10,d+42),tube_road=(6+350,13,MID))
T.update({'tank%d'%i:k for i,k in enumerate(k for k,v in C.items() if 'medical_liquid' in v and k[1]==0)}); r={n:near(*k,r=1 if n[:4]=='tank' else 2) for n,k in T.items()}; print(len(seen),'spots; reached:',[n for n in r if r[n]],'NOT:',[n for n in r if not r[n]])
tops=collections.defaultdict(list)
for (x,y,z),v in C.items():
    if 'ladder' in v: tops[x,z].append(y)
bad=[(k,max(v)) for k,v in tops.items() if (k[0],max(v),k[1]) not in seen]; print(len(tops),'ladders, not climbable to the top:',bad[:8])
doors=[k for k,v in C.items() if '_bed[' in v and 'foot' in v]; print(len(doors),'beds, not reached:',[k for k in doors if not near(*k)][:8])

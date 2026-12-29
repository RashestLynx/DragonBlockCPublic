"""Looks for water that would run out and sand that would fall in a building file. python tools/check_water.py FILE.gz [NAME ...]   Ends with 1 if something is wrong."""
import gzip,struct,sys,collections
raw=gzip.open(sys.argv[1]).read(); pos=0
def sh():
    global pos; v=struct.unpack_from('>h',raw,pos)[0]; pos+=2; return v
def st():
    global pos; n=sh(); s=raw[pos:pos+n].decode(); pos+=n; return s
seen=0; pal=[st().replace('minecraft:','') for _ in range(sh())]; bad=0
name=lambda t:t.split('[')[0]
FALL=('sand','red_sand','gravel','anvil','dragon_egg'); SOFT=('air','cave_air','poppy','dandelion','short_grass','fern','lever','torch','wall_torch','redstone_wire','rail','snow')   # water washes these away
soft=lambda t:t is None or name(t) in SOFT or name(t).endswith(('_carpet','_tulip','_button','_sapling')) or name(t) in('oxeye_daisy','cornflower','blue_orchid','allium','azure_bluet')
for _ in range(sh()):
    who=st(); n=struct.unpack_from('>i',raw,pos)[0]; pos+=4; V=struct.unpack_from('>%dh'%(4*n),raw,pos); pos+=8*n
    if sys.argv[2:] and who not in sys.argv[2:]: continue
    seen+=n; C={V[i:i+3]:pal[V[i+3]] for i in range(0,4*n,4)}; low=min(k[1] for k in C); out=collections.defaultdict(list)
    ground=(0 if who=='west_city' else low)
    at=lambda k:C.get(k,'ground' if k[1]<ground else None)
    for k,t in C.items():
        x,y,z=k; b=name(t)
        if (b in FALL or b.endswith('concrete_powder')) and (at((x,y-1,z)) is None or name(at((x,y-1,z))) in('air','water')): out['falls: '+b].append(k)
        if b=='water' and 'level' not in t or t.startswith('water[level=0'):
            for d in((0,-1,0),(1,0,0),(-1,0,0),(0,0,1),(0,0,-1)):
                if soft(at((x+d[0],y+d[1],z+d[2]))): out['runs out'].append(k); break
    for w,l in out.items(): bad+=len(l); print(who,w,len(l),'x %d..%d y %d..%d z %d..%d'%tuple(f(q[i] for q in l) for i in range(3) for f in(min,max)),l[:3])
print('blocks looked at:',seen,'wrong places:',bad); sys.exit(bad>0)

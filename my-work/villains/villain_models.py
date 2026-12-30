"""Ten villains of our own, drawn from scratch: new names, new faces, nobody from any show. They roam the Overworld in bands (Wild.java, RAIDERS). Run by make_villains.py."""
import sparking_models as S, superhero_models as M
from sparking_models import plate,robe,suit,coat,bare,gloves,hat,dk
from superhero_models import both
from town_models import hp,bp,hand,onhead
OLD=len(S.LIST); who=S.who
def slab(at,rot,*b): return lambda f,p:f.part(p[1],at,rot,[f.box(*x[:7],**(x[7] if len(x)>7 else {})) for x in b])
fists=lambda c,n=2,grow=.5:lambda f,p:[f.part(p[k],(0,0,0),(0,0,0),[f.box(-n-.5 if k==2 else -n+.5,8,-n,2*n,4,2*n,c,grow=grow)]) for k in(2,3)]
def glow(c,y=4,h=2): return lambda q:[q.put(x,y,1.75,h,c) for x in(1.25,5)]+[q.put(x,y-.5,2.5,.5,0x0C0A10) for x in(.75,4.75)]
cape=lambda c,t,h=20:slab((0,.5,2.6),(.16,0,0),(-5,0,0,10,h,1,c),(-5,h,0,3,2,1,t),(-1,h,0,2,3,1,t),(3,h,0,2,1,1,t))
# Vexa: a quick thief under a violet hood, no face but two yellow eyes; two curved knives
who('VillainVexa','Vexa',coat(0x3A1E5A,0x15101E,0x241436,0x15101E,belt=0xC8A030),[
 hp((-4.5,-9,-4.5,9,4,9,0x4A2872),(-4.5,-5,-3.5,1,5,8,0x4A2872),(3.5,-5,-3.5,1,5,8,0x4A2872),(-4.5,-5,3.5,9,6,1,0x4A2872),(-1.5,-10,1,3,2,5,0x3A1E5A),(-1,-9.5,5,2,2,3,0x2C1646)),
 hp((-4,-2.5,-4.4,8,3,1,0x15101E)),cape(0x3A1E5A,0x2C1646,14),
 lambda f,p:[f.part(p[k],(0,0,0),(0,0,0),[f.box(-1.5 if k==2 else .5,9,-6,1,2,5,0xD8DCE8),f.box(-1.5 if k==2 else .5,8,-8,1,2,3,0xAEB6C8),f.box(-1.5 if k==2 else .5,9.5,-1,1,1,3,0x6A4424)]) for k in(2,3)]],
 skin=0x6A5A86,eye=0xFFE040,brow=0x15101E,mark=glow(0xFFE040),scale=.84,size=(.52,1.6))
# Korvane: a sword for hire behind a cracked bone mask, one red slit to see through
def slit(q):
    q.put(0,0,8,8,0xE4DCC8); q.put(1,3.25,6,2,0x1A0A0A); q.put(1.5,3.75,5,1,0xFF2A20)
    for x,y in((5.5,0),(5.75,.75),(5.25,1.5),(5.5,2.25)): q.put(x,y,.5,.75,0x6A6050)
    for x in(2.25,3.75,5.25): q.put(x,5.5,.5,1.5,0x8A8068)
who('VillainKorvane','Korvane',coat(0x1E2430,0x5A1620,0x14161E,0x0E0E14,belt=0x8A8F9C),[
 hp((-4,-8.5,-3.5,8,4,8,0x14161E,{'grow':.4}),(-4,-5,1,8,5,3,0x14161E,{'grow':.4})),bp((-4.5,-1,-3,9,3,6,0x8A1C28)),
 slab((-2,1,3),(.2,0,.25),(-1,0,0,2,14,1,0x8A1C28),(2,0,0,2,11,1,0x6A1420)),
 lambda f,p:f.part(p[2],(-1,10,0),(1.35,0,0),[f.box(-.5,-3,-.5,1,5,1,0x3A2A20),f.box(-2,-4,-1,4,1,2,0x8A8F9C),f.box(-1,-23,-.5,2,19,1,0xC4CAD8),f.box(-.5,-25,-.5,1,2,1,0xC4CAD8)]),gloves(0x14161E)],
 skin=0xB89878,eye=0xFF2A20,brow=0x1A0A0A,mark=slit,scale=1.04,size=(.62,1.95))
# Morrok: something out of a swamp, antlers of dead wood, moss and bones
def bog(q):
    glow(0xB8FF50,3.5)(q); q.put(1,6,6,.5,0x1A2A18)
    for x in(1.5,3,4.5,6): q.put(x,6.25,.5,.75,0xE8E4C8)
    for x,y in((0,0),(6.5,1),(.5,5),(3.5,.5),(7,5.5)): q.put(x,y,1,.75,0x3A5A2A)
who('VillainMorrok','Morrok',bare(0x3A3222,0x5A4A2A,0xD8D0B0,0x2A3A24),[
 onhead(3,-7.5,0,.35,(-.5,-6,-.5,1,7,1,0x5A4630),(-.5,-4,-3.5,1,1,3,0x5A4630),(.5,-6,-.5,3,1,1,0x5A4630),(3,-9,-.5,1,4,1,0x6A5640),(-1,-9,-.5,1,4,1,0x6A5640)),
 bp((-7,-2,-3,5,3,6,0x4A6A30),(2,-2,-3,5,3,6,0x4A6A30),(-6,-3,-1,1,1,2,0xD8D0B0),(5,-3,-1,1,1,2,0xD8D0B0)),
 bp(*[(-3.5,3+i*2,-3.1,7,1,1,0xD8D0B0) for i in range(3)]),bp(*[(-.5,i*3,2.5,1,2,3-(i>2),0x5A4630) for i in range(4)]),
 S.tail(0x4A6438,4,3),fists(0x3A5030,2,.4)],skin=0x5A7A48,eye=0xB8FF50,brow=0x2A3A20,mark=bog,scale=1.12,aw=5,torso=(10,12,5),size=(.78,2.2))
# Brugg: a walking rock with fire in the cracks
def cracks(q):
    glow(0xFF9A20,3.5)(q)
    for x,y,w,h in((3.75,0,.5,2.5),(4.25,2,.5,1),(0,5.5,2,.5),(1.75,5.5,.5,2),(6,6,2,.5),(2.5,6.5,3,.5)): q.put(x,y,w,h,0xFF6A10)
who('VillainBrugg','Brugg',bare(0x3A3430,0xFF6A10,0x2A2624,0x4A4642),[
 hp((-5,-9.5,-4,4,3,5,0x6A6660),(0,-10.5,-2,4,4,5,0x5A5650),(-3,-9.5,1,6,3,4,0x76726C),(-4.5,-1.5,-4.8,9,3,2,0x5A5650)),
 bp((-10,-4,-4,7,6,8,0x6A6660,{'grow':.6}),(3,-4,-4,7,6,8,0x5A5650,{'grow':.6}),(-8,-6,-2,3,3,4,0x76726C),(5,-7,-1,3,4,3,0x6A6660)),
 bp((-.5,1,-4.1,1,4,1,0xFF6A10),(.5,4,-4.1,2,1,1,0xFF6A10),(-3,5,-4.1,3,1,1,0xFF6A10),(-3,6,-4.1,1,3,1,0xFF9A20),(2,5,-4.1,1,4,1,0xFF9A20)),
 fists(0x5A5650,3,.8)],skin=0x7A766E,eye=0xFF9A20,brow=0x3A3632,mark=cracks,scale=1.16,aw=6,torso=(13,12,8),size=(1.0,2.35))
# Zarkhul: their lord, black iron and dull gold, a crown grown out of the helmet
def lord(q):
    q.put(0,0,8,8,0x1A1820); glow(0xFF2030,3.5,1)(q); q.put(3.5,1,1,5,0x9A7A28)
    for x in(1.5,2.75,4.75,6): q.put(x,5.75,.5,2,0x050508)
who('VillainZarkhul','Zarkhul',plate(0x1E1C26,0x14121A,0x9A7A28,0x14121A,0x2A2834),[
 hp((-4.5,-8.5,-4.5,9,3,9,0x1E1C26),(-4.5,-6,-3.5,1,6,8,0x1E1C26),(3.5,-6,-3.5,1,6,8,0x1E1C26),(-4.5,-9,-4.8,9,1,1,0x9A7A28),(-.5,-13,-4.8,1,4,1,0x9A7A28),(-.5,-9,-5.2,1,1,1,0xFF2030)),
 onhead(4,-8,-1,.45,(-1,-4,-1,2,5,2,0x2A2834),(-.5,-8,-.5,1,4,1,0x9A7A28)),onhead(2.4,-9,-4,.1,(-.5,-3,-.5,1,3,1,0x9A7A28)),onhead(3.6,-7,3,.6,(-1,-4,-1,2,4,2,0x2A2834),(-.5,-7,-.5,1,3,1,0x9A7A28)),
 bp((-9,-3,-3.5,6,4,7,0x2A2834),(3,-3,-3.5,6,4,7,0x2A2834),(-9,-4,-3.5,6,1,7,0x9A7A28),(3,-4,-3.5,6,1,7,0x9A7A28),(-8,-8,-.5,1,4,1,0x9A7A28),(7,-8,-.5,1,4,1,0x9A7A28),(-1,2,-3.4,2,2,1,0xFF2030)),
 cape(0x5A0E18,0x3A0810,20),fists(0x2A2834,2,.7)],skin=0x3A3444,eye=0xFF2030,brow=0x0A0810,mark=lord,scale=1.22,aw=5,torso=(10,12,5),size=(.8,2.45))
# ---- Five older bodies of this mod. They carried names from a show but never looked like anybody in it, so they are villains of our own now (the user's wish).
# Their ids stay, or saved battles would lose them; make_sparking.py draws the old versions, so run make_villains.py after it.
bob,ears,hairdo,horns,robe=S.bob,S.ears,S.hairdo,S.horns,S.robe
# Sable (was "Panzy"): an assassin, black coat with spikes on the shoulders, dark paint around red eyes, claws
def paint(q):
    for x in(1,4.75): q.put(x,3.25,2.25,2.25,0x2A0A1E)
    glow(0xFF2A50,3.75,1)(q); q.put(1.5,5.25,.5,1.75,0x2A0A1E); q.put(6,5.25,.5,1.75,0x2A0A1E); q.put(2.75,6.25,2.5,.75,0x5A0A20)
who('Panzy','Sable',coat(0x1C1620,0x7A1028,0x14101A,0x0C0A10,belt=0xA01830),[
 bob(0xA82060,5),ears(0xD8B0B0,3),hp((-4.6,-6,-4.6,2,7,1,0x7A1448),(-1,-8.8,-4.8,4,2,1,0x7A1448)),
 bp((-4.5,-2.5,1.5,9,3,2,0x7A1028),(-4.8,-2,-2.5,1,3,5,0x7A1028),(3.8,-2,-2.5,1,3,5,0x7A1028)),
 bp((-8.5,-2,-2.5,4,2,5,0x2C2432),(4.5,-2,-2.5,4,2,5,0x2C2432),(-7.5,-5,-.5,1,3,1,0xC8CCD8),(6.5,-5,-.5,1,3,1,0xC8CCD8),(-5.5,-4,-.5,1,2,1,0xC8CCD8),(4.5,-4,-.5,1,2,1,0xC8CCD8)),
 slab((0,10,2.2),(.12,0,0),(-4,0,0,3,9,1,0x1C1620),(1,0,0,3,10,1,0x1C1620)),
 lambda f,p:[f.part(p[k],(0,0,0),(0,0,0),[f.box((-3 if k==2 else -1)+i*1.5,9.5,-3,1,3,1,0xC8CCD8,grow=-.2) for i in range(3)]) for k in(2,3)]],
 skin=0xD8B0B0,eye=0xFF2A50,brow=0x2A0A1E,mark=paint,scale=.92,size=(.56,1.72))
# Skarn: green, quick and mean, two short horns and a jaw full of teeth
def jaw(q):
    q.put(1.5,5.75,5,1.25,0x1A2A18)
    for x in(1.75,3,4.25,5.5): q.put(x,5.75,.5,.6,0xF0ECD8)
who('MajinKuu','Skarn',bare(0x3A3A44,0x5A4630,0x2A2A34,0x2A2A34),[horns(0xD8D0B0,2.6,3,.45),bp(*[(-.5,1+i*3,2.4,1,2,2,0x3A6A3A) for i in range(3)])],skin=0x7AB87A,eye=0xE8201C,brow=0x3A6A3A,mark=jaw,scale=.9,size=(.55,1.7))
# Corvin: a duellist in a long blue coat with wild violet hair
who('Glorio','Corvin',coat(0x3A3A5A,0xE8E0C8,0x2A2A34,0x8A5A2C),[hairdo(M.short_hair(),0x5A3A6A),ears(0xE8B8A0,3)],skin=0xE8B8A0,mark=lambda q:q.put(5.5,3,.5,3.5,0x9A4A44),scale=.98)
# Muldrak: a pink wall of a man with one broken horn
who('MajinDuu','Muldrak',bare(0x4A3A5A,0x3A3A44,0x2A2A34,0x2A2A34),[onhead(3,-7,0,.5,(-1,-4,-1,2,5,2,0xD8D0B0),(-.5,-7,-.5,1,3,1,0xD8D0B0)),cape(0x6A4A9A,0x4A2A7A,12),bp((-8,-2,-3,4,3,6,0x3A3A44),(4,-2,-3,4,3,6,0x3A3A44))],skin=0xE89AB0,eye=0x8A1A30,brow=0x8A3A50,scale=1.05,size=(1,2),aw=5,torso=(13,12,9))
# Ozrath: an old sorcerer king
OZ=robe(0x7A2A5A,0xE8B936,0x2A2A34); rune=lambda q:(q.put(3.75,.5,.5,2,0xE8B936),q.put(3.25,1.25,1.5,.5,0xE8B936))
who('Gomah','Ozrath',OZ,[bob(0xE8E8F0,6,False),ears(0x9A8AC8,4),S.cape(0x3A1A3A)],skin=0x9A8AC8,brow=0xE8E8F0,eye=0x8A10C0,mark=rune,scale=1.12)
who('GomahGiant','Ozrath (giant)',OZ,[bob(0xE8E8F0,6,False),ears(0x9A8AC8,4),S.cape(0x3A1A3A),horns(0xE8D8B0,3,5,.5)],skin=0x9A8AC8,brow=0xE8E8F0,eye=0xE8201C,mark=rune,scale=3.6,size=(2.4,6.8),aw=5,torso=(10,12,6),glow=True)
# ---- The two leaders change at the last blow (the user's idea) and stand up again with three quarters of their health.
def chain(at,first,steps):
    """A horn or claw that curls: every piece stands on the end of the one before, on both sides of the head."""
    def go(f,p):
        import math
        for k in(-1,1):
            x,y,z=at; a=0
            for w,l,turn,c in steps:
                a+=turn; f.part(p[0],(k*x,y,z),(0,0,k*(first+a)),[f.box(-w/2,-l,-w/2,w,l,w,c)]); x+=math.sin(first+a)*(l-.6); y-=math.cos(first+a)*(l-.6)
    return go
def batwings(bone,skin,edge):
    def go(f,p):
        for k in(-1,1):
            for i,(a,l,w) in enumerate(((.5,25,5),(.85,23,6),(1.2,20,6),(1.55,16,6),(1.9,12,5))):
                f.part(p[1],(k*2,2,2.6+i*.25),(-.18,-k*.35,k*a),[f.box(-w/2 if k<0 else -w/2,-l+3,0,w,l-3,1,dk(skin,1-.07*i)),f.box(-.5,-l,-.3,1,l,1,bone,grow=.1),f.box(-.5,-l-2,-.3,1,2,1,edge)])
            f.part(p[1],(k*2,2,2.4),(-.18,-k*.35,k*.32),[f.box(-1,-20,-.5,2,20,2,bone),f.box(-1,-23,-.5,2,3,2,edge)])
    return go
# Zarkhul lets go of the armour: a demon of black stone with ram's horns, wings and a molten heart
def skull(q):
    q.put(0,0,8,8,0x17131A); glow(0xFF7A18,3,2)(q); q.put(3.25,4.5,1.5,1,0x050308); q.put(1,5.75,6,1.75,0x2A0806)
    for x in(1.25,2.75,4.25,5.75): q.put(x,5.75,.6,.75,0xF4E8D0); q.put(x+.5,6.9,.6,.6,0xF4E8D0)
    q.put(3.75,0,.5,2,0xFF7A18)
who('VillainZarkhul2','Zarkhul the Burning',bare(0x17131A,0x17131A,0x7A1A0C,0x9A7A28),[
 chain((3.4,-6.5,0),1.15,((4,5,0,0x2A2430),(3,5,-.55,0x3A2E34),(3,4,-.6,0x5A4238),(2,4,-.55,0x9A7A48),(1,3,-.4,0xE8D0A0))),
 hp((-4.4,-8.6,-4.4,9,2,3,0x2A2430),(-1,-10,-3,2,2,8,0x3A2E34)),
 batwings(0x2A2430,0x7A1A0C,0xE8D0A0),S.tail(0x17131A,4,2),
 bp((-1.5,2,-3.3,3,3,1,0xFFE08A),(-2.5,1,-3.05,5,5,1,0xFF7A18),(-4,3,-3,2,1,1,0xFF5010),(2,3,-3,2,1,1,0xFF5010),(-.5,6,-3.05,1,4,1,0xFF5010),(-3.5,0,-3,1,2,1,0xFF5010),(2.5,0,-3,1,2,1,0xFF5010)),
 bp((-9,-3,-3,5,3,6,0x2A2430),(4,-3,-3,5,3,6,0x2A2430),(-9.5,-6,-1,2,4,2,0xE8D0A0),(7.5,-6,-1,2,4,2,0xE8D0A0)),
 lambda f,p:[f.part(p[k],(0,0,0),(0,0,0),[f.box((-3.4 if k==2 else -1)+i*1.6,11,-2.5,1,4,1,0xE8D0A0) for i in range(3)]) for k in(2,3)],fists(0x7A1A0C,2,.4)],
 skin=0x17131A,eye=0xFF7A18,brow=0x050308,mark=skull,scale=1.5,aw=5,torso=(10,12,5),size=(1.0,3.0))
# Ozrath without his mortal shape: a fallen god, black as night in white and gold, with a halo and hair down to the knees
def mask(q):
    q.put(0,0,8,8,0x0E0C18); glow(0xFFFFFF,3,1)(q); q.put(3.5,.75,1,1.5,0xFFD860)
    for x in(1.75,5.75): q.put(x,4.5,.5,3,0xFFD860)
    q.put(3,6.25,2,.5,0xFFD860)
def halo(f,p):
    import math
    for i in range(16):
        a=i*math.pi/8; r=9.5; f.part(p[0],(math.sin(a)*r,-5-math.cos(a)*r,5),(0,0,a),[f.box(-2,-.5,-.5,4,1,1,0xFFD860)]+([f.box(-.5,-4 if i%4 else -7,-.5,1,3 if i%4 else 6,1,0xFFF4C0)] if i%2==0 else []))
def mane(f,p):
    f.part(p[0],(0,0,0),(0,0,0),[f.box(-4.5,-9,-4.4,9,3,9,0xF4F4FF),f.box(-4.6,-6.5,-3,1,9,3,0xE4E4F4),f.box(3.6,-6.5,-3,1,9,3,0xE4E4F4),f.box(-4.5,-6.5,0,9,7,5,0xF4F4FF)])
    for i,(x,l,a) in enumerate(((-4.5,17,.12),(-2.2,21,.04),(0,23,0),(2.2,21,-.04),(4.5,17,-.12))): f.part(p[1],(x,-1,3.2+(i%2)*.4),(.14,0,a),[f.box(-1.5,0,0,3,l,2,0xF4F4FF if i%2 else 0xDCDCF0),f.box(-1,l,.2,2,2,1,0xC8C0FF)])
who('VillainOzrath2','Ozrath Unsealed',robe(0xF0ECE4,0xFFD860,0x0E0C18),[mane,halo,
 bp((-9,-2.5,-3.5,6,2,7,0xFFD860),(3,-2.5,-3.5,6,2,7,0xFFD860),(-10,-3.5,-2.5,3,1,5,0xFFF4C0),(7,-3.5,-2.5,3,1,5,0xFFF4C0),(-1.5,1.5,-3.2,3,3,1,0xFFD860),(-.5,2.5,-3.7,1,1,1,0x9A50FF)),
 lambda f,p:[f.part(p[1],(k*(11+i),4+i*6,2-i),(0,k*.5,k*(.25+i*.2)),[f.box(-1,-3,-1,2,5,2,0x9A50FF),f.box(-.5,-5,-.5,1,2,1,0xD8B0FF),f.box(-.5,2,-.5,1,2,1,0xD8B0FF)]) for k in(-1,1) for i in(0,1)],fists(0x0E0C18,2,.2)],
 skin=0x0E0C18,eye=0xFFFFFF,brow=0x0E0C18,mark=mask,scale=1.4,size=(.85,2.75))
def build(models,sizes):
    mv=M.moves(models); out={}
    for n,t,go in S.LIST[OLD:]: go(mv).save(models,sizes); out[n]=t
    return out

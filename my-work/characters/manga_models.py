"""Characters of the manga sagas after the Tournament of Power (Moro, Granolah) and well-known faces the mod did not have, drawn from scratch in the style of sparking_models.py. Run by make_manga.py.
Colours of Saganbo, Yunba, Shimorekka, Zauyogi, Elec, Oil and Maki are our own choice: the manga is black and white and no official colours were found."""
import sparking_models as S, superhero_models as M
from superhero_models import SKIN,lock,spike,rows,both,spots,HEAD,Fig
from sparking_models import gi,plate,robe,suit,bare,coat,cape,band,horns,ears,feelers,tail,puffs,gloves,collar,sword,hat,hairdo,bob,buns,flame,mane,wild,boyish,dome,crest,GOLD,BLACK,dk,trim_
OLD=len(S.LIST); who=S.who
NAM=0x4DBF5F; KAI=0xC79AD8; HEET=0x5FC4BE; W_=0xF2F2EE
hp=lambda *b:lambda f,p:f.part(p[0],(0,0,0),(0,0,0),[f.box(*x[:7],**(x[7] if len(x)>7 else {})) for x in b])      # boxes on the head
bp=lambda *b:lambda f,p:f.part(p[1],(0,0,0),(0,0,0),[f.box(*x[:7],**(x[7] if len(x)>7 else {})) for x in b])      # boxes on the body
beard=lambda c,l=6,w=6:lambda f,p:[f.part(p[0],(0,-1.5,-3.6),(-.12,0,0),[f.box(-w/2,0,-1,w,l,2,c),f.box(-w/2+1,l,-.5,w-2,2,1,c)])]
gems=lambda c:lambda q:[q.put(x,y,1,1,c) for x,y in((3.5,.5),(2,1.25),(5,1.25))]
black=lambda iris=0xFFFFFF:lambda q:[(q.put(x,3.5,2,1.5,0x141418),q.put(x+.75,4,.5,.5,iris)) for x in(1,5)]
tash=lambda c:lambda q:(q.put(2,5.5,4,1,c),)
specs=lambda c=0x3A3A44:lambda q:[q.put(*r,c) for r in((.75,3.25,2.5,.5),(4.75,3.25,2.5,.5),(.75,5,2.5,.5),(4.75,5,2.5,.5),(.75,3.5,.5,1.5),(2.75,3.5,.5,1.5),(4.75,3.5,.5,1.5),(6.75,3.5,.5,1.5),(3.25,4,1.5,.5))]
halo=lambda c=0xBFE8FF,y=-11,r=5:lambda f,p:f.part(p[0],(0,y,0),(.15,0,0),[f.box(-r,0,-r,2*r,1,1,c),f.box(-r,0,r-1,2*r,1,1,c),f.box(-r,0,-r+1,1,1,2*r-2,c),f.box(r-1,0,-r+1,1,1,2*r-2,c)])
def curl(c):
    """goat horns: out at the side, round behind the ear, the tip forward at the cheek"""
    def go(f,p):
        for s in(-1,1):
            a=f.part(p[0],(s*3.6,-6.4,0),(0,0,s*1.15),[f.box(-1.5,-4,-1.5,3,5,3,c)]); b=f.part(a,(0,-3.6,0),(-.35,0,s*1.05),[f.box(-1.5,-3.4,-1.5,3,4,3,dk(c,.92))]); d=f.part(b,(0,-3,0),(.7,0,s*.8),[f.box(-1,-3.4,-1,2,4,2,dk(c,.84))]); f.part(d,(0,-3,0),(.8,0,-s*.2),[f.box(-.5,-3,-.5,1,3,1,dk(c,.76))])
    return go
dreads=lambda c,l=10:lambda f,p:[f.part(p[0],(0,0,0),(0,0,0),[f.box(-4,-8,-4,8,2,8,c,grow=.35),f.box(-4,-6,1,8,6,3,dk(c),grow=.3)])]+[f.part(p[0],(x,-6.5,z),(-.12 if z>0 else 0,0,-x*.03),[f.box(-.75,0,-.75,1,l,1,c),f.box(-1,l-1,-1,2,2,2,dk(c))]) for x,z in((-4.3,-1),(-4.3,1),(-3.6,3.6),(-1.8,4.2),(0,4.2),(1.8,4.2),(3.6,3.6),(4.3,1),(4.3,-1))]
def smock(c,trim,legs,feet): return robe(c,trim,feet)
# ---- the escaped prisoner (chapters 42 to 67) ----
MO=0x6E93C8
who('MoroOld','Moro',robe(0x2C2A3C,0x4A4668,0x3A2A20),[curl(0xD8CDB0),beard(0xF0F0F0,9,7),cape(0x2C2A3C,20),bp((-5,-1.5,-3,10,4,6,0x3A3750)),ears(MO,3),bob(0xE8E8EC,5,False)],skin=MO,eye=0xE8C030,brow=0xE8E8EC,scale=1.12)
who('MoroYoung','Moro (restored)',bare(0x2A2A3A,0x3A2A20,0xC8A850,0xC8A850),[curl(0xD8CDB0),hairdo(M.short_hair(lock=False),0xE8E8EC),ears(MO,3),beard(0xF0F0F0,2,3)],skin=MO,eye=0xE8C030,brow=0xC8C8D0,scale=1.22,aw=5,torso=(10,12,5))
who('MoroSeven','Moro (with Seven-Three\'s power)',bare(0x2A2A3A,0x3A2A20,0x3FA8B0,0xC8A850),[horns(0xD8CDB0,2.6,5,.5),ears(0x7FAFC0,3),collar(0x2A2A3A,0xC8A850)],skin=0x7FAFC0,eye=0xE8C030,brow=0x3A5A70,scale=1.18,aw=5,torso=(10,12,5),mark=gems(0x35B8FF))
def planet(mv):
    f=Fig('MoroEarth','sz_moroearth',W=256,H=512,scale=3.6,size=(3.4,6.6),seed=71); R,G,C=0x7A6A58,0x4A7A46,0x35D8F0; r={'*':both(spots(f.rnd,G,2.2,3),spots(f.rnd,dk(R,.75),2,2))}
    bd=f.part(-1,(0,0,0),(.08,0,0),[f.box(-8,-3,-4,16,11,8,R,{**r,'f':lambda q:(r['*'](q),q.put(6.5,3,3,3,0x2A5A70),q.put(7,3.5,2,2,C))}),f.box(-6,8,-3,12,5,6,dk(R,.85),r)],walk=[0,0,0])
    hd=f.part(-1,(0,-3,-1),(0,0,0),[f.box(-4,-8,-4,8,8,8,MO,{'f':lambda q:(M.face(q,MO,0xE8C030,brow=0x2A3A5A,glow=True),q.put(3,.75,2,2,0x2A5A70),q.put(3.5,1.25,1,1,C))})],**HEAD); curl(0xD8CDB0)(f,[hd])
    for k,s in(('ra',-1),('la',1)): f.part(-1,(s*10,-1,0),(0,0,-s*.2),[f.box(-3,-3,-3,6,6,6,G,{'*':spots(f.rnd,R,2.5,3)}),f.box(-2,3,-2,4,7,4,R,r),f.box(-3,10,-3,6,5,6,MO)],**mv[k])
    f.part(-1,(0,12,0),(0,0,0),[f.box(-9,0,-7,18,6,14,R,r),f.box(-11,6,-9,22,6,18,dk(R,.8),r)],walk=[0,0,0])
    for x,z,h in((-7,4,6),(6,5,8),(0,6,10),(-9,-3,4),(9,-2,5)): f.part(-1,(x,13,z),(z*.03,0,x*.04),[f.box(-1.5,-h,-1.5,3,h,3,dk(R,.9),r)])
    return trim_(f)
S.LIST.append(('MoroEarth','Moro (one with the Earth)',planet))
who('SevenThree','Seven-Three',suit(0x3FA8B0,0x2A6A78,0x2A3A4A),[horns(0x3FA8B0,2.4,2,.3)],skin=0x3FA8B0,mark=both(gems(0x35B8FF),black()),brow=0x1E5A64,scale=1.1,aw=5,torso=(9,12,4))
who('Saganbo','Saganbo',plate(0x3A3A46,0x6A5A3A,0xC8A850,0x3A2A20,None,bare=True,legs=0x3A3A46,flaps=False),[horns(0xE8E0C8,3,3,.8),gloves(0x3A2A20),beard(0x5A2A20,3,5)],skin=0xB8607A,eye=0xE8D020,brow=0x5A2A20,scale=1.45,size=(1.1,2.8),aw=6,torso=(13,12,7))
who('Yunba','Yunba',bare(0x4A3A6A,0x2A2A34,0xC8A850,0xC23028),[hairdo(boyish(),0xC8482A),ears(0xC8A070,2)],skin=0xC8A070,eye=0x3A8A4A,brow=0x8A3018,scale=.95)
who('Shimorekka','Shimorekka',suit(0x8FB0C8,0x3A4A6A,0x3A4A6A),[crest(0xD8E8F0,4),gloves(0x3A4A6A),tail(0x8FB0C8,3,2)],skin=0x8FB0C8,eye=0xE8402A,brow=0x3A4A6A,scale=1.08)
who('Zauyogi','Zauyogi',plate(0x2A3A34,0x7A7A5A,0x4A4A38,0x2A2A20,0x4A4A38),[feelers(0x8AA04A),hp((-3,-3,-6,6,3,3,0xA8BE62))],skin=0x8AA04A,eye=0xE8E020,brow=0x4A5A20,scale=1.2,aw=5,torso=(10,12,5))
PAT=plate(0x3A4A8A,W_,0xC8CCD6,0xC8CCD6,0xC8CCD6,flaps=False); SILV=0xDDE2EC; ANG=0xA8D8F0
patrol=bp((1,2,-2.6,2,2,1,0xE8C040))
who('Merus','Merus',PAT,[bob(SILV,5),patrol,sword(0xC8CCD6,0x3A4A8A)],skin=ANG,eye=0x7A5AB8,brow=0x8A9AB8,calm=True)
who('MerusAngel','Merus (angel)',robe(0x4A3A7A,0xE8C040,0x2A2A34,chest=0x6A5AA0),[bob(SILV,5),halo()],skin=ANG,eye=0x7A5AB8,brow=0x8A9AB8,glow=True)
who('GrandSupremeKai','Grand Supreme Kai',robe(0x8A3A7A,0xE8B936,0xE8EAF0,chest=0x3A5AA8),[lambda f,p:S.straight(f,p[0],W_,3,False),beard(W_,3,5),cape(0x8A3A7A,16)],skin=0xE8A0B8,calm=True,brow=W_,scale=1.3,aw=6,torso=(13,12,9),size=(1.1,2.5))
UI=gi(0xE8782A,0x2A54A8,0x2A54A8,0x2A54A8,0x2A54A8)
who('GokuUIOmen','Goku (Ultra Instinct, omen)',bare(0xE8782A,0x2A54A8,0x2A54A8,0x2A54A8),[hairdo('Goku_enemy',0x24242E)],eye=0xC8CCD8,glow=True,calm=True)
# ---- the survivor (chapters 67 to 87) ----
UE=0x9A3AC8
who('VegetaUE','Vegeta (Ultra Ego)',bare(0x24306A,W_,W_,None),[hairdo('Vegeta_enemy2',UE,None)],eye=0xE070F0,brow=0xE8B890,glow=True,scale=1.12,aw=5,torso=(10,12,5))
CER=0xF0D8C0; GRH=0x4FA07A
VIS=hp((3,-5,-4.8,2,3,2,0x4A4A56),(4,-6,-3,1,4,5,0x6A6A78),(3.5,-4.5,-5.2,1,1,1,0xE8402A))
GRA=lambda c=0x2A3A3A:coat(c,0xD8CDB0,0x4A4038,0x5A3A24,sleeve=12,hands=0x3A2A20)
who('Granolah','Granolah',GRA(),[hairdo(boyish(),GRH),VIS,cape(0x3A4A46,15),collar(0x3A4A46,0xC8A850)],skin=CER,eye=0xE8402A,brow=0x2A5A44)
who('GranolahWish','Granolah (strongest in the universe)',GRA(),[hairdo(mane(5),GRH),cape(0x3A4A46,15)],skin=CER,eye=0xE8402A,brow=0x2A5A44,glow=True)
who('GranolahFull','Granolah (both eyes awake)',GRA(0x3A4A46),[hairdo(flame()+mane(5,False),0x9AE0B0,0xE0FFE8)],skin=CER,eye=0xFF3018,brow=0x4A8A64,glow=True,scale=1.05)
GAS=0x7A4AA8; GO=lambda:coat(0xC23A34,W_,W_,0x3A6AB0,belt=0xE8B936,sleeve=9,hands=W_); rings=lambda q:[q.put(x,5,2,.5,0x2A6A6A) for x in(1,5)]
who('Gas','Gas',GO(),[dreads(GAS,9),ears(HEET,2)],skin=HEET,eye=0x141414,brow=HEET,mark=rings,scale=.86,calm=True)
who('GasInstinct','Gas (instincts released)',GO(),[dreads(0xC23A6A,10),ears(HEET,3),horns(0xE8E0C8,2.6,5,.4)],skin=HEET,eye=0xE8201C,brow=HEET,mark=rings,scale=1.15,aw=5,torso=(10,12,5),glow=True)
who('GasOld','Gas (life spent)',GO(),[dreads(0xD8D8DE,9),ears(0x8AB0AC,3),horns(0xC8C0A8,2.6,4,.4)],skin=0x8AB0AC,eye=0xE8201C,brow=0xD8D8DE,mark=both(rings,lambda q:[q.put(x,y,1.5,.25,0x4A6A68) for x,y in((1,6),(5.5,6),(1.5,1.5),(5,2))]),scale=1.12,glow=True)
who('Elec','Elec',coat(0x2A2A3A,0xE8E0C8,0x2A2A3A,0x1C1C24,belt=0xE8B936,hands=HEET),[lambda f,p:S.straight(f,p[0],0x3A2A5A,9,False),ears(HEET,3),bp((-5,-1,-2.8,3,11,1,0x7A2A3A),(2,-1,-2.8,3,11,1,0x7A2A3A))],skin=HEET,eye=0xE8C030,brow=0x3A2A5A,scale=1.14,size=(.65,2.1))
who('Oil','Oil',coat(0xD88A34,W_,0x3A3A46,0x5A3A24,belt=0xE8B936,sleeve=4),[hp((-3,-10,-3,6,2,6,0x7A4AA8)),ears(HEET,2)],skin=HEET,eye=0x141414,brow=0x4A2A7A,scale=1.4,size=(1.2,2.7),aw=6,torso=(14,12,9))
who('Maki','Maki',coat(0xD85A8A,W_,0x3A3A5A,0x5A3A24,belt=0xE8B936,sleeve=3),[bob(0xE8A030,8),buns(0xE8A030,3.4,-7,3),ears(HEET,2)],skin=HEET,eye=0x7A3AB8,brow=0x9A6018,scale=.9)
who('Monaito','Monaito',robe(0xD8CDB0,0x8A5A2C,0x5A3A24),[ears(0x6AAE6A,3),feelers(0x6AAE6A),lambda f,p:f.part(p[2],(-1,9,-1),(0,0,0),[f.box(-.5,-12,-.5,1,16,1,0x7A5A34)])],skin=0x6AAE6A,brow=0x4A7A4A,scale=.82,calm=True,mark=lambda q:[q.put(x,y,1.5,.25,0x3A6A3A) for x,y in((1,5.75),(5.5,5.75),(2,1.5),(4.5,1.5))])
FB=0x24222E
who('FriezaBlack','Black Frieza',suit(FB,0x3A3848,0x6A6A7C),[dome(0x8A6AB8),tail(FB,4,2)],skin=0xD8D4E0,eye=0xE02838,brow=0x3A2A4A,glow=True)
MANGA=[x[0] for x in S.LIST[OLD:]]
# ---- faces from the whole series ----
who('Bulma','Bulma',coat(0xC8322A,W_,0x3A5A9A,0x8A5A2C,sleeve=6),[bob(0x4FB8C8,4),band(0xE8B936)],eye=0x2A7AB8,brow=0x2A7A8A,scale=.92,calm=True)
who('OxKing','Ox-King',plate(0x6A3A2A,0x8A5A34,0xE8B936,0x3A2A20,None,bare=True,legs=0x3A5A9A),[hat(0x9A9AA8,3),lambda f,p:[f.part(p[0],(s*4.4,-7.5,0),(0,0,s*.9),[f.box(-1,-4,-1,2,5,2,0xF0E8D0),f.box(-.5,-6,-.5,1,2,1,0xF0E8D0)]) for s in(-1,1)],beard(0x2A2420,5,7),cape(0x7A2A2A,17)],mark=specs(0x2A2A34),scale=1.7,size=(1.3,3.3),aw=6,torso=(14,12,8),calm=True)
who('Ranfan','Ranfan',gi(0xE070A0,0x7A3C9C,0x2A2A34,None,0xF2F2EE,sleeve=False),[bob(0x7A3C9C,8)],eye=0x7A3AB8,brow=0x5A2A7A,scale=.94,calm=True)
who('Arale','Arale',gi(0xD84A3A,0xE8B936,0x8A4A2C,W_,None,pants=0x3A5AA8),[bob(0x7A5AB0,8),hat(0x3A6AB8,2),hp((-4,-9,-7,8,1,3,0x3A6AB8)),lambda f,p:[f.part(p[0],(s*4,-9,0),(0,0,s*.7),[f.box(-1,-2,-.5,2,2,1,W_),f.box(-.5,-4,-.5,2,2,1,W_)]) for s in(-1,1)]],mark=specs(0x2A2A34),scale=.68,calm=True)
who('MrPopo','Mr. Popo',bare(0xF2F2EE,0xE8B936,0xE8B936,0xC23028,vest=0xC23028),[hat(0xF2F2EE,3),hp((-1,-9.5,-5,2,2,1,0xE8402A)),ears(0x4A4A5A,2),lambda f,p:[f.part(p[0],(s*4.6,-2,0),(0,0,0),[f.box(-.5,0,-.5,1,2,1,0xE8B936)]) for s in(-1,1)]],skin=0x4A4A5A,eye=0x141414,brow=0x2A2A34,scale=.95,aw=5,torso=(12,12,8),calm=True,size=(.85,1.8))
who('Dende','Dende',robe(W_,0x3A5AA8,0x8A5A2C,chest=0x3A5AA8),[ears(NAM,3),feelers(NAM)],skin=NAM,brow=0x2A6E38,scale=.78,calm=True)
FUR=0x7A4A2C
who('Bubbles','Bubbles',suit(FUR,0xC89868,FUR),[ears(0xC89868,1),hp((-2.5,-3.5,-5.5,5,3,2,0xD8AC80)),tail(FUR,4,1)],skin=0xC89868,scale=.55,calm=True,head={'b':rows((0,8,FUR)),'l':rows((0,8,FUR)),'r':rows((0,8,FUR)),'u':rows((0,8,FUR))})
def cricket(mv):
    f=Fig('Gregory','sz_gregory',W=128,H=256,scale=.42,size=(.45,.8),seed=72); G,L=0x5A9A5A,0xA8D080
    bd=f.part(-1,(0,4,0),(.5,0,0),[f.box(-3,0,-3,6,9,6,L,{'f':rows(*[(y,.5,G) for y in(2,4,6,8)])}),f.box(-3.5,-1,2,7,9,2,G)],walk=[0,0,0]); hd=f.part(-1,(0,3,-2),(0,0,0),[f.box(-4,-7,-4,8,7,8,G,{'f':lambda q:(q.put(1,2,2,2.5,0xFFFFFF),q.put(5,2,2,2.5,0xFFFFFF),q.put(2,3,.75,1,0x141414),q.put(5.25,3,.75,1,0x141414),q.put(3,5.5,2,.5,0x2A4A2A))})],**HEAD); feelers(0x2A4A2A)(f,[hd])
    for s in(-1,1): f.part(bd,(s*2,0,4),(.6,s*.4,0),[f.box(-3,0,0,6,10,1,0xD8F0E8)])
    for k,s in(('ra',-1),('la',1)): f.part(-1,(s*3.5,6,-1),(0,0,-s*.3),[f.box(-.5,0,-.5,1,6,1,G)],**mv[k])
    for k,s in(('rl',-1),('ll',1)): f.part(-1,(s*2,13,1),(0,0,0),[f.box(-.5,0,-.5,1,11,1,G),f.box(-1,10,-3,2,1,4,0x2A4A2A)],**mv[k])
    return trim_(f)
S.LIST.append(('Gregory','Gregory',cricket))
KB=dict(skin=0xE06A5A,brow=0xF0F0F4)
who('Kibito','Kibito',robe(0xC23A4A,0xE8B936,0xE8EAF0,chest=0x3A5AA8),[lambda f,p:S.straight(f,p[0],0xF0F0F4,8,False),ears(0xE06A5A,3)],scale=1.2,aw=5,torso=(10,12,5),**KB)
who('KibitoKai','Kibito Kai',robe(0x3A5AA8,0xE8B936,0xE8EAF0,chest=0xE05048),[lambda f,p:S.straight(f,p[0],0xF0F0F4,9,False),hairdo(boyish(),0xF0F0F4,capped=False),ears(0xE09AA0,2),S.PO],skin=0xE09AA0,brow=0xF0F0F4,calm=True,scale=1.02)
who('OldKai','Old Kai',robe(0x3A3A5A,0xE8B936,0xE8EAF0,chest=0xE8B936),[lambda f,p:S.straight(f,p[0],0xF0F0F4,2,False),ears(KAI,3),S.PO],skin=KAI,brow=0xF0F0F4,calm=True,scale=.86,mark=both(tash(0xF0F0F4),lambda q:[q.put(x,1.5,2,.25,dk(KAI)) for x in(1.5,4.5)]))
who('Yamu','Yamu',bare(0x2A2A34,0xE8B936,0xE8B936,0xC23028,band=0xE8B936),[hp((-1,-10,-4,2,3,8,0xE8C85A))],skin=0xE8C8A8,scale=1.05,eye=0xE0E0E0,mark=lambda q:(q.text(3.25,.75,['M.M','MMM','M.M'],0x2A1A4A),))
def fish(mv):
    f=Fig('OracleFish','sz_oraclefish',W=128,H=256,scale=.6,size=(.6,1.0),seed=73); O,P=0xE8A070,0xE8E0F0
    hd=f.part(-1,(0,12,0),(0,0,0),[f.box(-5,-6,-5,10,9,10,0xB8E8F0),f.box(-6,-7,-6,12,1,12,0x8A9AB8)],walk=[0,0,0])
    f.part(hd,(0,-7,0),(0,0,0),[f.box(-3,-7,-4,6,7,8,O,{'f':lambda q:(q.put(.5,1.5,2,2.5,0xFFFFFF),q.put(3.5,1.5,2,2.5,0xFFFFFF),q.put(1.25,2.5,.75,1,0x141414),q.put(4.25,2.5,.75,1,0x141414),q.put(2,5,2,1,0xC23A5A))}),f.box(-.5,-10,-2,1,3,5,0xF0C8A0),f.box(-.5,-6,4,1,5,4,0xF0C8A0)])
    f.part(-1,(0,15,0),(0,0,0),[f.box(-4,0,-4,8,9,8,P,{'*':rows((0,1,0x8A6AB8),(8,1,0x8A6AB8))})],walk=[0,0,0]); return trim_(f)
S.LIST.append(('OracleFish','Oracle Fish',fish))
who('GrandPriest','Grand Priest',robe(0x3A3A6A,0xE8E8F0,0x2A2A34,chest=0xE8E8F0),[hairdo(boyish(),0xF4F4FA),hp((-1,-13,-1,2,5,2,0xF4F4FA)),halo(0xBFE8FF,-8,7)],skin=ANG,eye=0x7A5AB8,brow=0xD0D4E0,scale=.74,calm=True)
who('DrBrief','Dr. Brief',coat(W_,0x6A8AB8,0x4A4A5A,0x3A2A20),[lambda f,p:S.straight(f,p[0],0xB8A8C8,3,False),lambda f,p:f.part(p[1],(4,-2,0),(0,0,0),[f.box(-1.5,-2,-1.5,3,2,4,0x24242C),f.box(-1.5,-4,-3,3,2,2,0x24242C)])],mark=both(specs(),tash(0xB8A8C8)),calm=True,scale=.94)
who('Marron','Marron',robe(0xE8909A,W_,0xC23A4A),[bob(0xF0D870,2),buns(0xF0D870,4.4,-6,3)],scale=.5,calm=True,brow=0xC8A840)
who('Bulla','Bulla',gi(0xC8322A,0xC8322A,0xC8322A,None,0xC8322A,sleeve=False,pants=0xE8B890),[bob(0x4FB8C8,8),band(0xC8322A)],eye=0x2A7AB8,brow=0x2A7A8A,scale=.88,calm=True)
METL=0x9AA4B8
who('Rildo','General Rilldo',plate(0x3A4A6A,0x7A8AA8,0xE8B936,0x3A4A6A,0x3A4A6A),[hp((-4,-8,-4,8,3,8,0x3A4A6A,{'grow':.4}),(-1,-11,-1,2,3,2,0xE84030)),cape(0x2A3A5A,14)],skin=METL,eye=0xE8402A,brow=0x3A4A6A,scale=1.3,aw=6,torso=(12,12,6),size=(1,2.5),glow=True)
who('Ledgic','Ledgic',robe(0x4A6A5A,0xE8B936,0x3A2A20),[hairdo(M.short_hair(),0xE8E8F0),ears(0xA8B88A,2),sword(0xC8CCD6,0x7A2A2A)],skin=0xA8B88A,eye=0xE8C030,brow=0xC8C8D0,scale=1.12)
ball=lambda n,x=0,y=2,z=-3.5:lambda f,p:f.part(p[1],(0,0,0),(0,0,0),[f.box(x-1.5,y,z,3,3,1,0xF0A020,{'f':lambda q:[q.put(.25+i%3*.9,.25+i//3*.9,.5,.5,0xC23028) for i in range(n)]})])
who('HazeShenron','Haze Shenron',suit(0x7A8A4A,0xB8B878,0x4A5A2A),[horns(0xD8D0A0,2.8,3,.7),crest(0x4A5A2A,4),tail(0x7A8A4A,4,3),ball(2,z=-4.7)],skin=0x7A8A4A,eye=0xE8D020,brow=0x3A4A1A,aw=5,torso=(11,12,8),scale=1.05,size=(.8,1.95))
who('RageShenron','Rage Shenron',suit(0x9A6AC8,0xE8D8F0,0xE8D020),[horns(0xE8D020,2.8,3,.4),tail(0x9A6AC8,3,2),ball(5,z=-3.7)],skin=0x9A6AC8,eye=0xE8F070,brow=0x4A2A7A,scale=.72,aw=5,torso=(9,12,6))
who('OceanusShenron','Oceanus Shenron',suit(0x4A9AC8,0xC8E8F0,0x2A5A9A),[horns(0xE8E0C8,2.6,4,.5),lambda f,p:S.straight(f,p[0],0x2A5A9A,10,False),tail(0x4A9AC8,5,2),ball(6)],skin=0x7ABEDC,eye=0xE8D020,brow=0x2A5A9A,scale=1.02)
who('NaturonShenron','Naturon Shenron',suit(0x8A5A34,0xD8B080,0x5A3A20),[hp((-2,-4,-7,4,3,4,0xE8A8A0)),gloves(0xE8E0C8),crest(0x5A3A20,4),tail(0x8A5A34,3,3),ball(7,z=-5.2)],skin=0x8A5A34,eye=0x141414,brow=0x3A2414,aw=6,torso=(13,12,9),scale=1.12,size=(1,2.1))
who('EisShenron','Eis Shenron',suit(0x8AC8E8,0xE8F4FA,0x3A7AB0),[horns(0xE8F4FA,2.6,5,.5),crest(0xE8F4FA,3),collar(0xE8F4FA,0x3A7AB0),tail(0x8AC8E8,5,2),ball(3)],skin=0x8AC8E8,eye=0xE8201C,brow=0x2A5A8A)
FACES=[x[0] for x in S.LIST[OLD+len(MANGA):]]
def build(models,sizes):
    S.SRC.update(models); mv=M.moves(models); out={}
    for n,t,go in S.LIST[OLD:]: go(mv).save(models,sizes); out[n]=t
    return out

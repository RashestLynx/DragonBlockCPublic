"""Writes SKILLS.md and SUPER-ATTACKS.md from the mod's own numbers, and the controller pictures. python make_guides.py OUTFOLDER"""
import json,re,os,sys
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); J=H+'/dbc-port/src/main/java/dbcport/'; O=sys.argv[1]; os.makedirs(O,exist_ok=True)
rd=lambda p:open(p,encoding='utf-8').read(); tech=rd(J+'Tech.java'); skill=rd(J+'Skills.java')
WAVE,BLAST,DISK,LASER,SPIRAL,BIG,BARRAGE,_,EXPLOSION=range(9); K=dict(WAVE=0,BLAST=1,DISK=2,LASER=3,SPIRAL=4,BIG=5,BARRAGE=6,EXPLOSION=8); KN=['beam','ball','disc','thin ray','drill beam','giant ball','barrage','','close attack']
arr=lambda n,s:[float(x) for x in re.search(n+r' = \{([^}]*)\}',s)[1].split(',')]
TC,SC,CAST,COOL=arr('TYPE_COST',tech),arr('SPEED_COST',tech),arr(' CAST',tech),arr('COOL',tech)
T=[(n,int(o),K[t],int(sp),int(dm),int(ef),int(c)) for n,o,t,sp,dm,ef,c in re.findall(r'new Tech\("([^"]+)", (\d+), (\w+), (\d), (\d+), (\d), (\d+),',tech)]
film,table=T[:48],T[48:]; assert len(T)==60 and len(table)==12 and table[0][0]=='Kamehameha',len(T)
price=lambda t:int(int(t[4]*10*TC[t[2]]*SC[t[3]]*(t[5]+1)+(100 if t[6]>0 else 0))*.9)
WHO={'kami':("Kami","Kami's Lookout"),'northkaio':("King Kai","his planet"),'karin':("Korin","Korin Tower"),'roshi':("Master Roshi","Kame House"),'cellmaster':("Cell","Cell Arena"),'gokumaster':("Goku","Goku's House"),'Freezamaster':("Frieza","his ship on Namek"),'masterbabidi':("Babidi","his ship"),'masterpiccolo':("Piccolo","Kami's Lookout"),'mastervegeta':("Vegeta","Kami's Lookout"),'gohanmaster':("Gohan","Goku's House"),'trunksfuturemaster':("Future Trunks","the Time Chamber"),'jin':("Jin Ryuu","King Kai's planet"),'gurumaster':("Guru","his house on Namek"),'whismaster':("Whis","Beerus's planet"),'enma':("King Yemma","Check-In Station")}
M=[(k,[int(x) for x in a.split(',') if x.strip()],[int(x) for x in b.split(',') if x.strip()],int(h)) for k,a,b,h in re.findall(r'm\("(\w+)", l\(([\d, ]*)\), l\(([\d, ]*)\), (\d)',skill)]
assert len(M)==16; HEART={1:' (not if you are evil)',2:' (only if you are evil)',3:' (not if you are good)'}
sec=lambda v:('%g'%v)+' s'
story=json.loads(rd(H+'/dbc-port/src/main/resources/dbcport/story.json')); L=json.loads(rd(H+'/dbc-port/src/main/resources/assets/dbcport/lang/en_us.json')); MIS={}
def walk(o,saga=None):
    if isinstance(o,dict):
        if 'missions' in o: saga=o
        for t in o.get('techs',[]): MIS[t]=(saga,o)
        for v in o.values(): walk(v,saga)
    elif isinstance(o,list): [walk(v,saga) for v in o]
walk(story)
FREE={22:"Frieza (5th or full form), Master Frieza or Cooler",23:"Chiaotzu, Mercenary Tao or Master Shen",24:"Tien",25:"Krillin or Cell (first form)",26:"Yamcha",27:"Piccolo",28:"Goku (Super Saiyan 3, GT or Super Saiyan 4)",29:"Vegito (Super Saiyan or Blue)",30:"Gogeta (Super Saiyan)",31:"Beerus or Champa"}
TIP={'Kamehameha':'Everyone knows it from the start. A steady beam: keep looking at the target.','Spirit Bomb':'Eight seconds to charge, so start while the enemy is far away. Explodes.','Destructo Disc':'Leaves from above your head and flies to the point you look at.','Special Beam Cannon':'A thin, very strong drill. Aim carefully.','Masenko':'Like the Kamehameha, in Gohan\'s colour.','Big Bang Attack':'Explodes, so it also hits enemies standing close together.','Final Flash':'The strongest beam a master teaches.','Galick Gun':'Vegeta\'s purple beam.','Burning Attack':'Fast and explodes.','Supernova':'Eight seconds to charge, then a huge explosion.','Power Ball':'Look almost straight up and fire: it becomes a false moon. Saiyans turn into a Great Ape under a full moon.','Gamma Blaster':'The fastest kind of ball: good against dodging enemies.','Super Gamma Blast':'A strong, fast beam.','Light Grenade':'Explodes. Piccolo\'s attack from Super Hero.','Core Breaker':'You dash up to 16 blocks to what you look at, and the blast goes off there.','Beast Special Beam Cannon':'The thicker drill of Gohan Beast.','Max Energy Burst':'A giant ball that explodes. Eight seconds to charge.','Death Beam':'Charges in one second and is almost instant.','Dodon Ray':'A quick, cheap ray.','Tri-Beam':'Hits everything around you, a little further than the others.','Solar Flare':'Blinds every enemy that can see you within 12 blocks. They stand still for 4 seconds.','Wolf Fang Fist':'You dash up to 16 blocks to the target and hit everything next to you.','Hellzone Grenade':'Look at an enemy: balls surround them and close in. Needs a target.','Dragon Fist':'You dash up to 16 blocks to the target, with a big blast at the end.','Final Kamehameha':'Vegito\'s beam, the strongest one.','Stardust Breaker':'Very fast and explodes.','Sphere of Destruction':'A giant ball of destruction. Eight seconds to charge.','Ki Blast':'Quick shots without charging. Everyone has it from the start.'}
_t=rd(J+'Fighter.java'); _l=re.findall(r'(\d+), "([^"]+)"',_t[_t.index('32, "Goku_enemy2'):_t.index('63, "Ginyu"')+12]); assert len(_l)==32,len(_l)
for i,k in _l: n=list(dict.fromkeys(L['dbcport.npc.'+x] for x in k.split())); FREE[int(i)]=', '.join(n[:-1])+(' or ' if n[1:] else '')+n[-1]
NEWTIP=['Flies on until it hits something.','Aim well, it flies on until it hits something.','Flies to the point you look at.','Very fast and hard to dodge.','A drill beam: aim carefully.','Big and slow, and it hits everybody near the impact.','Many small shots, good against a moving enemy.','','Hits everybody around you, so get close first.']
def how(i,t):
    if i in(0,1): return 'You start with it'
    if i in MIS: s,m=MIS[i]; return (('Beat %s in a Free Battle. Or: '%FREE[i]) if i in FREE else '')+'Story: %s, mission "%s"'%(L.get(s.get('title',''),s.get('name') or s.get('title') or s.get('id')),L.get(m['title'],m['title']))
    if i in FREE: return 'Beat %s in a Free Battle'%FREE[i]
    w=[WHO[k][0]+HEART.get(h,'') for k,_,o,h in M if t[1] in o]; return 'Buy it for %d TP from %s'%(price(t),', '.join(w))
def row(i,t): return '| **%s** | %s | %s | %s | %d%% | %s | %s |'%(t[0],KN[t[2]],'none' if i==1 else sec(CAST[t[2]]),'almost none' if i==1 else sec(COOL[t[2]]),t[4],how(i,t),TIP.get(t[0]) or NEWTIP[t[2]])
a=['# Every super attack','','There are 60 attacks. You use them all the same way.','','*The keys below are those of my version for new Minecraft.*','','## How to fire one','',
'| | Keyboard | Controller (Xbox / PlayStation / Switch) | Bedrock |','|---|---|---|---|',
'| Choose the attack | **Y** goes to the next one | nothing to do: each has its own button | **Attack bar** in the Dragon Block Menu, then LB / RB |',
'| Charge | hold **X** | hold **RT / R2 / ZR**, then hold a face button | hold *use* with the attack in your hand |','| Fire | let go of X | let go of the face button | let go |',
'| Second set (Ultimate) | | hold **LT + RT**, then a face button. D-pad left and right: more sets | |','| Quick Ki Blast | **Z** | **B / ○ / A** | the *Ki Blast* item |','',
'**You need** at least 5% release (hold **C** first, or **LT + RB** on the controller) and enough Ki. The longer you charge, up to the time in the list, the more it hurts and the more Ki it costs.','',
'**Nothing happens?** Raise your release, wait for your Ki to fill up, or wait for the pause to end. Letting go very early gives a weak attack.','',
'**How to learn one:** stand next to a master and right-click them, or beat the fighter in a **Free Battle** (Java: story screen **B**, or the controller menu; Bedrock: Dragon Block Menu), or play the story.','',
'You can also make up to **four attacks of your own** in the skills menu (**N**): kind, speed, strength, explosion and colour.','',
'## From the original mod','','| Attack | Kind | Full charge | Pause after | Strength | How to get it | Tip |','|---|---|---|---|---|---|---|']
a+=[row(i,t) for i,t in enumerate(table)]
a+=['','*Strength* is the share of your Ki Power at full charge and 100% release.','','## Added in my version','','| Attack | Kind | Full charge | Pause after | Strength | How to get it | Tip |','|---|---|---|---|---|---|---|']+[row(i+16,t) for i,t in enumerate(film)]
open(O+'/SUPER-ATTACKS.md','w',encoding='utf-8',newline='\n').write('\n'.join(a)+'\n')
N=re.findall(r'"([^"]+)"',re.search(r'NAMES = \{([^}]*)\}',skill)[1]); P=[int(x) for x in re.search(r'PRICE = \{([^}]*)\}',skill)[1].split(',')]; MIND=[tuple(map(int,x)) for x in re.findall(r'\{(\d+), (\d+)\}',re.search(r'MIND = \{(.*?)\}\};',skill)[1]+'}')]
MAX=lambda i:3 if i in(9,16) else 1 if i in(10,18) else 10
USE={0:('Stand next to another player, or Goku, Vegeta, Gohan, Trunks or Piccolo, look at them and press **[**','LT + D-pad left','*Fusion* in the menu','The Fusion Dance. Both need about the same power. It lasts 30 minutes, then you rest an hour. A higher level makes the dance succeed more often. Potara earrings (King Kai) work at once and last an hour.'),
1:('Hold **Space** when you jump','Hold A','Hold jump','A much higher jump. Also softens falls.'),
2:('**Ctrl** to sprint. Sidestep: hold **Left Alt** and press A, S or D','LB to sprint. Sidestep: hold RB and push the stick','Sprint. Sidestep: tap sneak twice','Faster running and a quick dodge. The dodge costs Stamina.'),
3:('Press **R** (or Space twice from 0.8.0 on)','A twice','Jump twice','Flying. See [FLYING.md](FLYING.md).'),
4:('Always on','Always on','Always on','You take 3% less damage per level.'),
5:('Always on; hold **C** to use it','LT + RB','Hold the *Power* item','Your release can go above 50%: 5% more per level, up to 100% at level 10. The best first buy.'),
6:('Look at someone; **`** locks on','Press the right stick','Look at someone','Shows health and strength, and lets you lock on. Range grows with the level.'),
7:('Hold **Shift** and stand still for 2 seconds','Press the left stick and stand still','Sneak and stand still','Fills your Ki and uses some Stamina. You must not be hungry.'),
8:('Hold **K**','LT + X (hold)','Sneak + hold the *Power* item','Much stronger and faster, on top of any form. It drains your Body, so end it with **H** (LT + A) in time.'),
9:('Hold **G**','LT + Y (hold)','Tap the *Power* item','Super Saiyan God and Blue. In my version Whis gives these through his training, not for TP.'),
10:('**J** to choose the path, then hold **G**','LT + D-pad up, then LT + Y','*Transformation* in the menu, then *Power*','Opens the Mystic form. Your heart must be completely good.'),
11:('Always on; switch it in **N**','Attacks & skills','*Skills* in the menu','Ki softens every hit and costs a little Ki each time.'),
12:('Always on; switch it in **N**','Attacks & skills','*Skills* in the menu','Your punches do extra Ki damage.'),
13:('Always on','Always on','Always on','1% more Ki per level.'),
14:('Always on','Always on','Always on','Your punches ignore part of another player\'s defence.'),
15:('Always on; with Ki Fist, **M** changes the weapon','LT + D-pad right','*Skills* in the menu','Arrows do Ki damage. Together with Ki Fist and an empty hand you get the **Ki Blade** and the **Ki Scythe**.'),
16:('**J** to choose the path, then fight','LT + D-pad up','*Transformation* in the menu','Dodges by itself. It wakes up only when you are almost beaten, and overheats after a while.'),
17:('Look at someone and press **I**','LT + B','Sneak + use *Ki Blast*','You appear behind the target, up to 50 blocks away and 5 more per level. Needs Ki Sense, some release and at least 500 Ki.'),
18:('**J** to choose the path, then hold **G**','LT + D-pad up, then LT + Y','*Transformation* in the menu, then *Power*','The God of Destruction form. Needs God Form first. Uses a lot of Ki.')}
s=['# Every skill','','*The keys below are those of my version for new Minecraft. In the original mod: fly **F**, transform **G**, raise power **C**, lock on **Z**, data sheet **V**.*','','## How to learn and use skills','','1. Earn **Training Points (TP)** by hitting things, training and doing missions.','2. Stand next to a master and right-click them (controller: **Y**). Their page lists what they teach.','3. Buy the skill. Each level costs the price times the new level, so level 3 costs three times as much as level 1.','4. Each level also takes room in your **Mind**. If the game says your mind has no room, raise Mind on the character sheet (**V**).','','Every new fighter already has **Fly 1**. Always raise your release first (hold **C**, **LT + RB**, or hold the *Power* item): at 0% release most skills do nothing.','',
'Controller buttons use Xbox names. PlayStation: A = ✕, B = ○, X = □, Y = △, LB/RB = L1/R1, LT/RT = L2/R2. Switch: the same places, so A = B, B = A, X = Y, Y = X.','']
for i,n in enumerate(N):
    k,c,b,t=USE[i]; w=['%s at %s%s'%(WHO[q][0],WHO[q][1],HEART.get(h,'')) for q,l,_,h in M if i in l]
    pay={9:'Whis\'s training (free)',16:'50000 TP, then 25000 for each more'}.get(i,'%d TP for level 1'%P[i])
    s+=['### '+n,'',t,'','| Keyboard | Controller | Bedrock |','|---|---|---|','| %s | %s | %s |'%(k,c,b),'','**Price:** %s. **Levels:** %d. **Mind:** %d for the first level, %d for each more.  '%(pay,MAX(i),*MIND[i]),'**Teachers:** %s.'%('; '.join(w) or 'nobody'),'']
open(O+'/SKILLS.md','w',encoding='utf-8',newline='\n').write('\n'.join(s))
print(len(table)+len(film),'attacks',len(N),'skills'); print('\n'.join(x[:260] for x in a[31:36]+a[-16:-8]))

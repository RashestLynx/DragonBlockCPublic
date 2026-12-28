"""Adds Dragon Ball Super: Super Hero (film and manga) to the port's data. Can be run again: it replaces what it made before.
Plot after the film's summary and the manga's chapters 88 to 103; every line of text here is written for this port."""
import json,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import superhero_models as M
def rd(p): return json.load(open(p,encoding='utf8'))
def wr(p,o,**k): open(p,'w',encoding='utf8',newline='\n').write(json.dumps(o,ensure_ascii=False,**k))
mp=M.A+'fighters/models.json'; sp=M.RES+'/dbcport/sizes.json'; models=rd(mp); sizes=rd(sp); names=M.build(models,sizes); wr(mp,models,separators=(',',':')); wr(sp,sizes); print(len(names),'characters')

# ---- Gohan Beast's hair for the player: the same spikes, on the hair picture ----
hp=M.A+'hair/hair.json'; hair=rd(hp); cap=next(k for k in hair['ss3'][0]['kids'] if k['name']=='bipedHeadAll'); num=[0]
def part(o,u=None):
    num[0]+=1; n=num[0]; u=u or ([32+n*5%13,n*3%16] if n%2 else [n*7%44,16+n%5])  # each spike takes another piece of the strand picture, beside the cap's own corner
    return {'name':'beast%d'%num[0],'uv':u,'boxes':[[round(float(v),3) for v in b] for b in o['boxes']],'at':[float(v) for v in o['at']],'rot':[round(float(v),4) for v in o['rot']],'kids':[part(k,u) for k in o['kids']]}
hair['beast']=[{'pitch':1,'name':'beast','uv':[0,0],'boxes':[],'at':[0.,0.,0.],'rot':[0,0,0],'kids':[cap]+[part(o) for o in M.beast_hair()]}]; wr(hp,hair)
# Silver strands: fine dark lines along every spike like the film's shading, twice as fine as the other hair; the hair colour is laid over it
from PIL import Image; import random
g=random.Random(7); im=Image.new('RGBA',(128,64)); old=Image.open(M.A+'textures/entity/hair.png').convert('RGBA').resize((128,64),0); col=[]
while len(col)<128: col+=[g.choice((200,186,208)),g.choice((236,244)),255,255][:g.choice((3,4,4))]
for x in range(128):
    for y in range(64): v=col[x]; im.putpixel((x,y),(v,v,min(255,v+4),255 if x>63 or y>31 else old.getpixel((x,y))[3]))
im.save(M.A+'textures/entity/hair_beast.png')

# ---- super attacks of the characters. t: beam, spiral, ball, barrage, burst (around the fighter), dive (at the target), combo (blows). k: share of the fighter's attack ----
Y,B,R,P,O,W,PU=0xFFEE40,0x35B8FF,0xE8402A,0xB052E8,0xFFB020,0xFFFFFF,0xB052E8
SA=lambda n,t,c,k,s=.5,v=1.6:{'name':n,'t':t,'color':c,'k':k,'size':s,'speed':v}
SUPER={
 'Gamma1':[SA('Super Gamma Blast','beam',Y,1.9,.6,2.2),SA('Shooting Strike','beam',Y,1.5,.2,2.6),SA('Heroic Assault','combo',Y,1.5)],
 'Gamma2':[SA('Gamma Blaster','beam',B,1.5,.2,2.6),SA('Gamma Impact','combo',B,1.6),SA('Core Breaker','dive',B,2.1,4)],
 'CellMax':[SA('Energy Wave','beam',R,1.8,1.4,1.8),SA('Shock Wave','burst',PU,1.5,9),SA('Crushing Fist','combo',R,1.7)],
 'PiccoloSH':[SA('Special Beam Cannon','spiral',Y,1.9,.3,1.8),SA('Light Grenade','ball',O,1.6,.7,1.4)],
 'PiccoloOrange':[SA('Light Grenade','ball',O,1.9,.8,1.6),SA('Special Beam Cannon','spiral',O,2,.4,2)],
 'PiccoloGiant':[SA('Giant Fist','combo',O,1.8),SA('Light Grenade','ball',O,1.9,1.4,1.4)],
 'GohanSH':[SA('Kamehameha','beam',B,1.8,.7,1.8),SA('Masenko','beam',O,1.6,.5,2)],
 'GohanBeast':[SA('Special Beam Cannon','spiral',B,2.3,.45,2.6),SA('Kamehameha','beam',B,1.9,.9,2)],
 'GokuUI':[SA('Kamehameha','beam',0x9FD8FF,2.1,.9,2.2),SA('Ultra Instinct Rush','combo',W,1.8)],
 'SaiyamanX1':[SA('Galick Gun','beam',P,1.6,.5,1.8)],'SaiyamanX2':[SA('Kamehameha','beam',B,1.6,.5,1.8)],
 'Beta7':[SA('Hero Punch','combo',R,1.4)],'Dinodroid':[SA('Fire Breath','barrage',O,.45,.4,1.4)],'Carmine':[SA('Quick Draw','barrage',Y,.4,.15,2.6)]}
for a,b in(('CellMax2','CellMax'),('SaiyamanX1SSJ','SaiyamanX1'),('SaiyamanX2SSJ','SaiyamanX2')): SUPER[a]=SUPER[b]
for l in SUPER.values():
    for a in l: a['wind']={'Special Beam Cannon':90,'Galick Gun':65}.get(a['name'],30)  # ticks: the fighter finishes the attack's quote before letting go
wr(M.RES+'/dbcport/specials.json',SUPER,indent=1)

# ---- the story. god forms: unlock 128 Beast, 256 Orange (Forms.java). techs: numbers in Tech.java ----
K=lambda who,n,hp,atk,say,die,next=None:{'t':'kill','who':who,'n':n,'hp':hp,'atk':atk,'say':say,'die':die,**({'next':next} if next else {})}
T=lambda who,say,die:{'t':'talk','who':who,'say':say,'die':die}
N={'t':'null'}
ST=[
 ('School of Heroes','Goten and Trunks have become masked heroes: Saiyaman X-1 and Saiyaman X-2. Someone in the city is building strange androids out of the dead.','Read on',[],0,{}),
 ('Beta 7','A masked strongman attacked the school bus. He is no man at all, but one of the first androids of a certain Dr. Hedo.','Defeat two androids of the Beta series',[K('Beta7',2,190000,19000,'Beta 7: Hero found. Orders: test him.','Saiyaman X-2: He is made of spare parts!')],2300,{}),
 ('The Dinodroid','Krillin followed the trail to Dr. Hedo\'s hideout. The doctor has one more creature behind the door, and it has very big teeth.','Defeat the Dinodroid',[K('Dinodroid',1,300000,24000,'Dr. Hedo: Dinodroid! Show them what science can do!','Dr. Hedo: My switch! You are not supposed to hit the switch!')],2350,{}),
 ('Saiyaman X-1 and X-2','The doctor is off to prison, and the two young heroes would like to know who is stronger: you or them.','Spar with Saiyaman X-1 and Saiyaman X-2',[K('SaiyamanX1',1,220000,21000,'Saiyaman X-1: No holding back!','Trunks: All right, all right. You win.',[['SaiyamanX1SSJ',1.3]]),K('SaiyamanX2',1,220000,21000,'Saiyaman X-2: This will look great in slow motion!','Goten: My helmet! Mum is going to kill me.',[['SaiyamanX2SSJ',1.3]])],2400,{'items':[['dbcport:senzu_bean',3]]}),
 ('The Red Ribbon returns','Years later a rich man named Magenta fetches Dr. Hedo out of prison. The Red Ribbon Army lives on, and its soldiers guard a base under a false lake.','Defeat six Red Ribbon soldiers and three heavy soldiers',[K('RedRibbonSoldier',6,30000,6000,'Soldier: Intruder at the gate!',None),K('RedRibbonSoldierB',3,60000,9000,'Soldier: Bring the big one!','Soldier: Call the superheroes!')],2450,{}),
 ('Gamma 2','A stranger in a blue cape attacked Piccolo in his own valley. He strikes a pose before every blow, and every blow comes with its own thunder.','Defeat Gamma 2',[K('Gamma2',1,520000,56000,'Gamma 2: I am Gamma 2! Remember the name, villain!','Gamma 2: Impossible... The script said I win!')],2600,{'techs':[16]}),
 ('A pupil and a plan','Piccolo followed Gamma 2 to the base and heard everything: two Gammas, and something much worse asleep in a tank. First he needs Pan, and then he needs Gohan to wake up.','Talk to Pan and to Piccolo',[T('Pan','Pan: Mr. Piccolo says I get to be kidnapped today! I am going to be so good at it.','Pan: Do not tell Papa it was a trick, okay?'),T('PiccoloSH','Piccolo: I asked Shenron to bring out my hidden strength. He gave me a little extra. I have not found out yet what it is.','Piccolo: Get to the base. Gohan will need someone at his side.')],1200,{}),
 ('Gamma 1','Rain falls on the base. The android in the red cape is calmer than his brother, and he does not miss.','Defeat Gamma 1',[K('Gamma1',1,560000,60000,'Gamma 1: I have no quarrel with you. But you stand on the wrong side.','Gamma 1: You fight... with honour. That was not in my data.')],2700,{'techs':[17]}),
 ('Orange Piccolo','Piccolo is on the ground and both Gammas stand over him. Then Shenron\'s little extra wakes up: his skin turns orange, and the floor begins to crack.','Defeat both Gammas side by side',[K('Gamma1',1,420000,50000,'Piccolo: So this is what the dragon meant...','Piccolo: Listen, both of you! Magenta has lied to you!'),K('Gamma2',1,420000,50000,'Gamma 2: Two heroes at once! Finally a real scene!','Gamma 2: He lied? Then... are WE the bad guys?')],2800,{'unlock':256,'techs':[18]}),
 ('Magenta and Carmine','The lie is out. Dr. Hedo wants no part of it any more, but Magenta runs for the big red button, and Carmine reaches for his pistol.','Stop Carmine and talk to Dr. Hedo',[K('Carmine',1,90000,12000,'Carmine: Nobody touches the commander. Or my hair.','Magenta: Too late! Wake up, Cell Max!'),T('DrHedo','Dr. Hedo: Cell Max is not finished! He has the strength, but nobody is home up there.','Dr. Hedo: I built in one weak spot: the top of his head!')],2850,{}),
 ('Cell Max','Taller than a house, mad with rage and stronger than anything Dr. Gero ever drew. Gamma 2 dives out of the sky with everything he has and takes one of the monster\'s arms with him. The rest is up to you.','Defeat Cell Max. Watch for his Energy Wave and stay away from the Shock Wave!',[K('CellMax',1,900000,95000,'Cell Max: GRAAAAAAH!','Gohan: Mr. Piccolo... You will NOT take him from me! HAAAAAA!',[['CellMax2',.75]])],3500,{'unlock':128,'techs':[19,20,21],'items':[['dbcport:senzu_bean',5]]}),
 ('Real heroes','The smoke clears. Gamma 2 is gone, the base is a hole in the ground, and a small scientist asks very quietly whether Capsule Corporation is hiring.','Talk to Gamma 1 and Dr. Hedo',[T('Gamma1','Gamma 1: My brother chose for himself who the villain was. I would like to become a hero like that.','Gamma 1: Thank you. If you ever need cover, call me.'),T('DrHedo','Dr. Hedo: Bulma gave me a laboratory! With biscuits!','Dr. Hedo: My next androids will only ever do good. And have better capes.')],1500,{}),
 ('Orange Piccolo, up close','Piccolo wants to learn what the new form can take. He asks you, because Gohan would hold back. One warning: he can also grow.','Spar with Orange Piccolo',[K('PiccoloOrange',1,800000,85000,'Piccolo: Do not go easy on me.','Piccolo: That is enough. The house is shaking.',[['PiccoloGiant',1.1]])],3600,{}),
 ('Gohan Beast','On Lord Beerus\'s planet Gohan is asked to show the form that ended Cell Max. He is a little embarrassed. Then his hair turns silver and nobody laughs. Whis offers the Null Realm, where nothing can break.','Go to the Null Realm and spar with Gohan',[N,K('GohanSH',1,700000,80000,'Gohan: I have not trained much lately. Please be patient with me!','Gohan: Phew... I should really do this more often.',[['GohanBeast',1.3]])],3800,{}),
 ('Father of the Beast','Goku has watched the whole time, and he cannot stand still any longer. No warm-up: he goes straight to his strongest Ultra Instinct.','Go to the Null Realm and fight Ultra Instinct Goku',[N,K('GokuUI',1,1000000,110000,'Goku: Aw, I want a turn too! Ready?','Goku: Ha ha! That was amazing! Again tomorrow?')],4200,{'items':[['dbcport:senzu_bean',7]]}),
 ('An inheritance to the future','Pan has learned to fly, Piccolo has a new colour, and Gohan has promised to train twice a week. The Earth is in good hands. Some of them are yours.','The end of the saga',[],0,{})]
sy=M.RES+'/dbcport/story.json'; lp=M.A+'lang/en_us.json'; story=[s for s in rd(sy) if s['id']!='superhero']; L={k:v for k,v in rd(lp).items() if not k.startswith('dbcport.m.sh')}
ms=[]
for i,(title,desc,goal,steps,tp,more) in enumerate(ST):
    k='dbcport.m.sh%d.'%i; L[k+'title'],L[k+'desc'],L[k+'goal']=title,desc,goal; st=[]
    for j,q in enumerate(steps):
        q=dict(q)
        for f in('say','die'):
            v=q.pop(f,None)
            if v: L[k+f+str(j+1)]=v; q[f]=k+f+str(j+1)
        st.append(q)
    ms.append({'id':'sh%d'%i,'title':k+'title','desc':k+'desc','goal':k+'goal','steps':st,'tp':tp,'items':more.get('items',[]),**{f:more[f] for f in('unlock','techs') if f in more}})
story.append({'id':'superhero','title':'dbcport.saga.superhero','missions':ms}); wr(sy,story,indent=1)
L.update({'dbcport.saga.superhero':'Dragon Ball Super: Super Hero','dbcport.super':'%s: %s!',
 'dbcport.unlock128':'A rage you have never known breaks open. Gohan\'s Beast form is unlocked! Choose the path "Beast".','dbcport.unlock256':'Shenron\'s little extra has woken up in you too. The Orange form is unlocked! Choose the path "Orange".',
 'dbcport.unlock128_other':'You have seen the Beast awaken. Only Saiyans and Half-Saiyans can follow Gohan there.','dbcport.unlock256_other':'You have seen the Orange form. Only Namekians can follow Piccolo there.','dbcport.new_attack':'New Ki attack: %s'})
L.update({'dbcport.npc.'+k:v for k,v in {'Gamma1':'Gamma 1','Gamma2':'Gamma 2','CellMax':'Cell Max','CellMax2':'Cell Max (one arm)','PiccoloSH':'Piccolo','PiccoloOrange':'Orange Piccolo','PiccoloGiant':'Giant Orange Piccolo','GohanSH':'Gohan','GohanBeast':'Gohan Beast','SaiyamanX1':'Saiyaman X-1','SaiyamanX1SSJ':'Saiyaman X-1 (Super Saiyan)','SaiyamanX2':'Saiyaman X-2','SaiyamanX2SSJ':'Saiyaman X-2 (Super Saiyan)','Beta7':'Beta 7','DrHedo':'Dr. Hedo','Magenta':'Magenta','Carmine':'Carmine','Pan':'Pan','Dinodroid':'Dinodroid','GokuUI':'Goku (Ultra Instinct)'}.items()})
wr(lp,L,indent=1); print(len(ms),'missions')

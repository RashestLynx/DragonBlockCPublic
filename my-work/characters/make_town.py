"""People to live with: the walkers of West City (town_models.py), and Bulma, Dr. Brief, Chi-Chi and the Ox-King at home, who talk and have small jobs. Every word is our own. Run after make_manga.py; can be run again.
Writes the models, their names and lines, and town.json, which both versions read."""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import town_models as T, make_sparking as Z
RES,A=Z.RES,Z.A; rd,wr=Z.rd,Z.wr
SAYS={
'TownClerk':['Late again! My hover car would not come out of its capsule.','Thirty floors, and the lift is out. Can you fly me up? No? Everybody else seems to.','Another crater downtown? That is my third new office this year.'],
'TownLady':['The sale at the mall ends today. Please do not blow anything up before that.','Is that hair real? What do you put in it?','My house fits in my handbag. Capsule Corp. thinks of everything.'],
'TownStudent':['Do you know the Great Saiyaman? He is so embarrassing. I love him.','I have an exam on the history of the World Tournament. Who won the 23rd again?','My teacher says ki is a trick with lights.'],
'TownWorker':['I only paint the logo on the capsules. Important work, that.','The boss\'s daughter once built a radar over breakfast. I burnt the toast.','Never press the button twice. Trust me on this one.'],
'TownOfficer':['No flying below the third floor, please.','Keep your energy blasts inside the training room, citizen.','A man with a tail ate a whole restaurant empty. I let him go. What would I write down?'],
'TownPunk':['What are you looking at? ...Oh. Those are big arms. Have a nice day.','My bike comes out of a capsule. So does my other bike.','I nearly entered the World Tournament. Nearly.'],
'TownReporter':['We are live from West City, where nothing has exploded for two days!','One question: was that a trick, or did you really just fly?','Mr. Satan saved us all from Cell! I was there. Well, nearby.'],
'TownGrandpa':['In my day we climbed the stairs. Now everything comes out of a capsule.','I saw a boy on a yellow cloud once. Nobody believes me.','King Piccolo, now that was a bad day. You youngsters have it easy.'],
'TownGrandma':['You are far too thin, dear. Do you eat properly?','That nice man from Capsule Corp. feeds every stray in the city.','If you break my window with one of those light balls, I know where your mother lives.'],
'TownBoy':['Can you do the Kamehameha? Do it! Do it!','I am going to be as strong as Mr. Satan!','I found an orange ball with stars on it. I swapped it for a comic book.'],
'TownGirl':['My balloon can fly too. But it does not come back.','There is a dinosaur at Capsule Corp.! It only eats leaves. I asked.','Are you a good one or a bad one?'],
'TownDog':['Woof... excuse me. Lovely day for a walk, isn\'t it?','His Majesty the King is a dog as well, you know. We are very proud.','You smell of battle. And of noodles.'],
'TownCat':['That little black cat at Capsule Corp. has the best job in the city.','I always land on my feet. You would not believe how often that is needed here.','Please do not stare. It is only a tail.'],
'TownBear':['People see a bear and run. I sell flowers!','I am looking for honey. All the shops have is capsules.','You are strong? Let us arm-wrestle some time. Gently.'],
'TownPig':['No, I cannot change my shape. That is somebody else. Everyone asks.','The new restaurant by the park is wonderful. Please do not send any Saiyans there.','I am in business. What kind? The kind with lunch.'],
'TownRabbit':['Sorry, no time! I am late, I am always late!','Somebody told me about a rabbit who lives on the moon. That poor fellow.','If the ground shakes, I am under the table before you can blink.'],
'TownChef':['The Saiyans are back in town. I have ordered a second fridge.','Fresh dumplings! Two for you, or two hundred if your hair stands up.','Never fight before dessert.'],
'TownNurse':['You should not be walking around with that many bruises!','We have healing tanks at Capsule Corp. now. I may soon be out of work.','Broken arm, broken arm, broken roof. A quiet Monday.'],
'TownTourist':['Excuse me, is that the Capsule Corp. dome? It is bigger than on the postcard!','I took a picture of a flying man. It is only a blur, but look how fast!','They told me the beaches near Kame House are lovely. The old man there is not.'],
'TownJogger':['Ten times round the city before breakfast! And you?','Someone ran past me this morning. I only felt the wind.','Flying is cheating.'],
'TownMechanic':['Hover cars, capsule bikes, spaceships. I fix it if it has a screw.','This one came in with a dent in the shape of a fist.','Somebody parked a space pod on my roof. No note.'],
'TownSinger':['This song is about a dragon who grants wishes. Nobody claps, but it is a good song.','La la... sorry, the explosion last week took one of my strings.','Any requests? No, I do not know the Great Saiyaman song.'],
'TownFarmer':['My power level? Five. And proud of it.','A round metal ball fell in my field once. I sold the field.','Fresh from the country! Radishes as big as your head.'],
'TownWaiter':['A table for one? Or are you eating like twelve?','The last man who said he was only a little hungry cost us the kitchen.','The tip is the best part. And when nobody flies through the window.'],
'TownFan':['Mr. Satan is the champ! Say it with me!','Cell? One punch from Mr. Satan and he was gone. I have it on tape.','You do tricks too? Mr. Satan says it is all done with mirrors.'],
'TownGuard':['Keep walking.','I guard Mr. Satan on Tuesdays. The rest of the week he guards himself.','I was a Red Ribbon cadet once. The food was good.'],
'TownDoctor':['By my numbers you cannot fly. Please stop flying.','I am trying to build a capsule that holds a smaller capsule. Do not ask why.','Fascinating! Your hair broke my measuring device.'],
'TownMonk':['Be calm, and the fist finds its own way.','I trained at Orin Temple. It was mostly sweeping.','A strong body is a full bowl. An empty mind is a clean one.'],
'TownPilot':['I had a green man overtake me at ten thousand metres. He waved.','Some clouds are yellow. Do not fly through those.','Where can I land? The streets here are all full of parked cars.'],
'TownBoss':['I have a meeting in two minutes, on a planet I cannot pronounce.','Buy Capsule Corp. shares. Whenever the city falls down, they go up.','You break it, you pay for it. That goes for buildings too.'],
'TownPainter':['Hold still! That light around you is wonderful!','I painted the sky green once. A man told me he had been there.','I call this one Crater With Sunset.'],
'TownFox':['I could sell you this street. Only joking. Unless you want it?','A pig once told me he could turn into anything for five minutes. What a bore.','Clever is better than strong. Strong and clever would be better still.'],
'TownTiger':['Do not worry, I have had lunch.','A little boy with a tail pulled mine once. I moved to the city.','I teach yoga. Why does everybody laugh?'],
'TownMouse':['Shh! I am hiding from my big sister!','I can run through the whole mall and nobody sees me!','Do you have cheese? A friend is asking.'],
'TownWolf':['No moon tonight, I hope. Men with tails get strange then.','I used to be a bandit in the desert. The pay was bad.','The night bus is late again. I could howl.'],
'TownFrog':['Do not call me Captain. That was a different frog.','The fountain in the park is quite warm in the evening.','One day I was in a jar. I would rather not talk about it.'],
'TownElephant':['I never forget a face. Yours was in the news, next to a hole.','Lifts and I do not get along.','Would you mind walking on the other side? The pavement is only so wide.'],
'TownDuck':['Lovely weather! It is raining? Exactly.','I live by the pond. Rents are terrible, even there.','I tried to fly south. Then you people came past, showing off.'],
'TownDino':['My uncle still lives in the mountains. A wild boy keeps cutting slices off his tail.','People think I am old-fashioned. A hundred million years, that is all.','I would love to visit Capsule Corp.\'s garden. They let dinosaurs in for free.'],
'TownSheep':['My wool? No, it is not for sale. Well, how much?','I count people to fall asleep. In this city that takes a while.','It is so noisy here. At home there was only grass.'],
'TownMonkey':['A monkey on a tiny planet outran three grown fighters, I heard. Good for him!','I am not a Saiyan! I simply have a tail!','Bananas are two for one at the corner shop. Do not tell the others.'],
'TownPanda':['I teach the bamboo style. You lie down until the other one gives up.','Black and white goes with everything.','I walked all the way from the east. Slowly.'],
'TownLion':['The king is a dog. I have said nothing. Nothing at all.','I roar at the opera house, Fridays and Saturdays.','That hair of yours when you shout... it is almost a mane. Almost.']}
M_='minecraft:'; MEAT=[M_+'cooked_'+x for x in('beef','porkchop','mutton','chicken','rabbit','cod','salmon')]; LOGS=[M_+x+'_log' for x in('oak','spruce','birch','jungle','acacia','dark_oak','mangrove','cherry','pale_oak')]
# where they live (building, blocks from its corner), hello, what else can be asked, the jobs: title, text, what to bring, how many, share of the points of a lesson, present, how many, given once only
HOME={
'Bulma':dict(at=['west_city',243,0,207],hi='Oh, a visitor! Do not touch the red button. Or the blue one. Are you here to help?',ask='Where is the gravity room?',tell='Go down the hall to the west, into the dome with the red windows. Press the machine in the middle and choose how heavy it should be. The healing tanks are in the dome on the other side. You will want to know that.',thanks='You are a treasure! That is all for today. Come by again tomorrow.',jobs=[
 ('Parts for the radar','I have a new Dragon Radar half built. I only need metal for the case. Bring me 8 iron ingots, and the first radar is yours.',[M_+'iron_ingot'],8,1.0,'dbcport:dragon_radar',1,True),
 ('Power for the lab','Somebody turned the gravity up again, and now half my lab is dark. Bring me 16 redstone.',[M_+'redstone'],16,1.0,'',0,False)]),
'DrBrief':dict(at=['west_city',192,0,231],hi='Hm? Ah, good day. Mind the cat. I am only listening to the machine. It hums in B flat when it is happy.',ask='How does the machine work?',tell='Press it and choose the gravity, then a round: laps, drones or shadow boxing. The heavier it is, the more you learn. Start low, please. Vegeta did not, and we had to rebuild the roof.',thanks='Splendid, splendid. The machine and the cat thank you. Until tomorrow!',jobs=[
 ('Test the gravity machine','I have changed a screw or two. Would you finish one training round in here, at any gravity, and tell me if anything falls off?',[],1,1.5,'dbcport:senzu_bean',1,False),
 ('A treat for the cat','He sits on my shoulder all day and works very hard. Bring him 5 raw cod, would you?',[M_+'cod'],5,1.0,'',0,False)]),
'ChiChi':dict(at=['goku_house',17,1,21],hi='Wipe your feet! Oh, you are a friend of Goku\'s. Then you are hungry too, I suppose.',ask='Where is Goku?',tell='Next door, talking about training. When is he not? Gohan is by the entrance, and he had better have a book in his hand.',thanks='Finally somebody in this house who helps! Dinner is saved. See you tomorrow.',jobs=[
 ('Dinner for three Saiyans','They eat for thirty and nobody goes shopping. Bring me 12 pieces of cooked meat or fish.',MEAT,12,1.0,M_+'golden_carrot',4,False),
 ('Wood for the stove','Goku pulls whole trees out of the ground and then forgets them there. Bring me 16 logs, any kind.',LOGS,16,1.0,M_+'pumpkin_pie',3,False)]),
'OxKing':dict(at=['goku_house',8,1,20],hi='Ha ha ha! A guest! I am the Ox-King, Chi-Chi\'s father. Do not mind the axe, it is for the firewood.',ask='Tell me a story',tell='My castle once stood on a burning mountain. Old Master Roshi came to put the fire out with one Kamehameha. He did! The castle was gone as well, but the fire was out. Ha ha ha!',thanks='Ha ha! You are all right! Come back tomorrow, there is always something to lift.',jobs=[
 ('Something for the big pot','My daughter cooks, and I peel. But the sack is empty! Bring me 16 potatoes.',[M_+'potato'],16,1.0,M_+'emerald',3,False),
 ('Mending the garden wall','Goku sneezed, and the garden wall is gone. Bring me 32 cobblestone.',[M_+'cobblestone'],32,1.0,M_+'emerald',3,False)])}
def main():
    p,q=A+'fighters/models.json',RES+'/dbcport/sizes.json'; M,S=rd(p),rd(q); names=T.build(M,S); wr(p,M,separators=(',',':')); wr(q,S); base=lambda k:k if k in SAYS else k[:-1]; assert set(map(base,names))==set(SAYS)
    lp=A+'lang/en_us.json'; L={k:v for k,v in rd(lp).items() if not k.startswith(('dbcport.town.','dbcport.home.'))}; L.update({'dbcport.npc.'+k:v for k,v in names.items()}); assert all('%' not in x for l in SAYS.values() for x in l)
    for k,l in SAYS.items(): assert len(l)==3; L.update({'dbcport.town.%s%d'%(k,i):x for i,x in enumerate(l)})
    out={}
    for k,h in HOME.items():
        assert k in M; L.update({'dbcport.home.%s.%s'%(k,x):h[x] for x in('hi','ask','tell','thanks')}); jobs=[]
        for i,(t,d,bring,n,share,give,much,once) in enumerate(h['jobs']): L['dbcport.home.%s.%d'%(k,i)]=t; L['dbcport.home.%s.%d.text'%(k,i)]=d; jobs.append({'bring':bring,'n':n,'share':share,'give':give,'much':much,'once':once})
        out[k]={'at':h['at'],'jobs':jobs}
    L.update({'dbcport.home.give':'Hand it over','dbcport.home.report':'Tell him how it went','dbcport.home.have':'You have %s of %s','dbcport.home.round':'One round in the gravity room: %s','dbcport.home.pay':'For it: %s Training Points','dbcport.home.back':'Back','dbcport.home.paid':'+%s Training Points'})
    wr(lp,L,indent=1); wr(RES+'/dbcport/town.json',{'walkers':{k:base(k) for k in names},'homes':out},indent=1); print(len(names),'walkers,',sum(map(len,SAYS.values())),'lines,',sum(len(h['jobs']) for h in HOME.values()),'jobs')
if __name__=='__main__': main()

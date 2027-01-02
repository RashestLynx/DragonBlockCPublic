"""The fighting moves of both versions (my wish: new punches, rushes and a new block). This is the only place where they are written down: "python moves.py" puts them where the Java version reads them, looks.py turns them into Bedrock animations.
A key is [tick, right arm, left arm, twist of the chest, right leg, left leg, head, lean of the whole body]; degrees, x y z. An arm's y here is where the arm points seen from the hips; the twist is taken off when written."""
import json,os
A=lambda x,y=0,z=0:[x,y,z]
# to: how long the move is shown in full, len: when it has faded back into the ordinary movement
MOVES={
 # the row: quick left, straight right, wide left, right from below, and the blow that throws the opponent
 'punch1':dict(to=5,len=8,keys=[[0,A(-46,-34),A(-8,16,-4),-6,A(12),A(-12),0,0],[.8,A(-54,-36),A(46,6,-8),-34,A(8),A(-16),0,-5],[1.3,A(-54,-36),A(50,6,-8),-36,A(8),A(-16),0,-5],[2.1,A(-34,-40),A(-96,-4),40,A(28),A(-28),0,11],[3.3,A(-32,-40),A(-94,-4),42,A(28),A(-28),0,11],[5,A(-44,-34),A(-46,22),12,A(18),A(-16),0,2]]),
 'punch2':dict(to=5,len=8,keys=[[0,A(-8,-12,4),A(-50,26),10,A(14),A(-14),0,0],[.8,A(50,-6,10),A(-56,30),38,A(10),A(-20),0,-6],[1.3,A(54,-6,10),A(-56,30),40,A(10),A(-20),0,-6],[2.1,A(-97,4),A(-34,40),-50,A(38),A(-30),0,14],[3.3,A(-95,4),A(-32,40),-53,A(38),A(-30),0,14],[5,A(-42,-32),A(-50,26),0,A(18),A(-16),0,3]]),
 'punch3':dict(to=6,len=9,keys=[[0,A(-46,-34),A(-20,0,-30),-14,A(12),A(-12),0,0],[.9,A(-54,-38),A(18,0,-78),-46,A(6),A(-16),0,-4],[1.4,A(-54,-38),A(16,0,-82),-48,A(6),A(-16),0,-4],[1.9,A(-44,-40),A(-84,-44),4,A(18),A(-20),0,4],[2.5,A(-34,-42),A(-92,34),54,A(30),A(-24),0,10],[3.8,A(-32,-42),A(-88,58),62,A(30),A(-24),0,10],[6,A(-44,-34),A(-46,22),12,A(18),A(-16),0,2]]),
 'punch4':dict(to=6,len=9,keys=[[0,A(10,0,6),A(-50,26),14,A(20),A(-20),4,6],[.9,A(56,0,12),A(-54,30),38,A(32),A(-36),10,15],[1.4,A(58,0,12),A(-54,30),40,A(32),A(-36),10,15],[1.9,A(-70,-6),A(-44,36),-18,A(20),A(-24),0,2],[2.5,A(-160,-10),A(-32,40),-44,A(8),A(-8),-16,-11],[4,A(-166,-10),A(-30,40),-46,A(8),A(-8),-18,-12],[6,A(-48,-32),A(-50,26),0,A(18),A(-16),0,0]]),
 'punch5':dict(to=9,len=13,keys=[[0,A(10,0,16),A(-50,20),24,A(24),A(-26),0,-2],[.9,A(62,0,26),A(-62,10),58,A(16),A(-42),0,-13],[1.5,A(66,0,28),A(-62,10),62,A(16),A(-42),0,-14],[2.4,A(-97,4),A(38,0,-22),-62,A(52),A(-46),0,24],[7,A(-95,4),A(42,0,-24),-66,A(54),A(-46),0,26],[9,A(-48,-26),A(-20,18),-10,A(24),A(-20),0,8]]),
 # the rush to whoever is locked on: the fist drawn back behind an open hand, or low with both arms swept back
 'rush1':dict(to=14,len=17,keys=[[0,A(-20,-20),A(-60,20),0,A(16),A(-30),0,8],[1.5,A(38,0,18),A(-134,4),42,A(30),A(-104),-40,46],[14,A(42,0,20),A(-138,4),46,A(36),A(-110),-42,50]]),
 'rush2':dict(to=14,len=17,keys=[[0,A(-20,0,10),A(-20,0,-10),0,A(20),A(-24),0,14],[1.5,A(30,0,22),A(30,0,-22),0,A(8),A(26),-60,68],[14,A(34,0,18),A(34,0,-18),0,A(4),A(18),-62,72]]),
 # the block: forearms crossed before the face, knees bent, the head tucked in; a hit pushes the arms back
 'guard':dict(to=0,len=0,keys=[[0,A(-60,-20),A(-55,20),0,A(6),A(-6),0,0],[1.5,A(-122,-52),A(-104,50),0,A(20,0,5),A(-24,0,-5),16,7],[3,A(-116,-48),A(-98,46),0,A(18,0,5),A(-22,0,-5),13,6]]),
 'guardhit':dict(to=5,len=7,keys=[[0,A(-116,-48),A(-98,46),0,A(18,0,5),A(-22,0,-5),13,6],[1,A(-136,-40),A(-118,38),10,A(6,0,6),A(-34,0,-6),24,-9],[2.4,A(-130,-42),A(-112,40),6,A(10,0,6),A(-30,0,-6),20,-5],[5,A(-116,-48),A(-98,46),0,A(18,0,5),A(-22,0,-5),13,6]]),
 # every other row goes on with kicks: a straight one to the belly, one that comes round from the side, and one that throws the opponent
 'kick1':dict(to=6,len=9,keys=[[0,A(-44,-32),A(-50,26),12,A(26),A(-14),0,2],[1.4,A(-30,-34,14),A(-56,40),-26,A(-98,-4),A(10),4,-14],[3.4,A(-26,-34,16),A(-54,40),-30,A(-102,-4),A(12),4,-16],[6,A(-44,-32),A(-50,26),-4,A(-8),A(-10),0,0]]),
 'kick2':dict(to=7,len=10,keys=[[0,A(-44,-32),A(-52,34),34,A(20,0,10),A(-10),0,0],[1.4,A(-20,10,40),A(-58,26),8,A(-72,62,0),A(6),0,-12],[2.8,A(24,0,46),A(-50,46),-48,A(-96,-26,0),A(10),0,-16],[4.4,A(28,0,46),A(-46,50),-58,A(-90,-44,0),A(10),0,-14],[7,A(-44,-32),A(-50,26),-8,A(6),A(-8),0,0]]),
 'kick3':dict(to=9,len=13,keys=[[0,A(-50,-30),A(-70,40),30,A(40),A(-20),0,10],[1.4,A(-40,-40),A(-60,44),40,A(-46,10),A(4),12,2],[2.6,A(18,0,44),A(10,0,-52),-40,A(-112,-6),A(20),14,-32],[7,A(22,0,46),A(14,0,-54),-44,A(-116,-6),A(22),14,-35],[9,A(-50,-26),A(-50,28),-10,A(-30),A(0),4,-8]]),
 # the last blow of a chase: both fists together over the head and down
 'smash':dict(to=9,len=13,keys=[[0,A(-168,-16),A(-168,16),0,A(-20),A(24),-16,-16],[1.2,A(-188,-16),A(-188,16),0,A(-26),A(34),-22,-22],[2.6,A(-52,-20),A(-52,20),0,A(24),A(-30),14,34],[7,A(-46,-20),A(-46,20),0,A(28),A(-32),16,38],[9,A(-62,-26),A(-62,28),0,A(18),A(-16),0,8]]),
 # ready to fight, held: the left side ahead, both fists low and close, so that a punch has a way to go
 'stance':dict(to=0,len=0,keys=[[0,A(-26,-14),A(-30,14),8,A(8),A(-8),0,0],[3,A(-42,-36,2),A(-54,24,-2),24,A(24,0,7),A(-20,0,-7),0,3]]),
 # more ways to be hit: the head to the other side, doubled over, and thrown through the air with arms and legs trailing
 'hurt2':dict(to=4,len=7,keys=[[0,A(-20,0,14),A(-20,0,-14),0,A(-6),A(6),0,0],[1,A(-34,0,36),A(-52,0,-44),26,A(18),A(-24),-12,-9],[2.6,A(-28,0,30),A(-42,0,-36),20,A(14),A(-20),-9,-7],[4,A(-18,0,14),A(-22,0,-14),4,A(6),A(-6),-2,-2]]),
 'hurt3':dict(to=5,len=8,keys=[[0,A(-20,0,10),A(-20,0,-10),0,A(4),A(-4),0,0],[1,A(-62,-24,6),A(-58,26,-6),6,A(-26),A(-18),32,30],[3.2,A(-58,-26,6),A(-54,28,-6),5,A(-22),A(-14),28,26],[5,A(-30,-8,8),A(-28,8,-8),0,A(-6),A(-4),8,8]]),
 'flung':dict(to=15,len=19,keys=[[0,A(-30,0,20),A(-30,0,-20),0,A(-10),A(-6),10,-6],[1.5,A(-88,0,26),A(-80,0,-22),10,A(-58,0,8),A(-44,0,-8),24,-46],[13,A(-100,0,34),A(-94,0,-30),-8,A(-50,0,10),A(-62,0,-10),26,-58],[15,A(-50,0,20),A(-50,0,-20),0,A(-16),A(-16),8,-16]]),
 # a Ki blast from the open palm, right and left in turn, the other hand back at the hip
 'blast1':dict(to=6,len=9,keys=[[0,A(-35,-25,8),A(-60,26),22,A(18),A(-18),0,-2],[1.2,A(-92,3),A(24,14,-10),-34,A(30),A(-28),0,8],[4,A(-90,3),A(26,14,-10),-32,A(30),A(-28),0,7],[6,A(-64,-20),A(-48,24),-6,A(18),A(-18),0,2]]),
 'blast2':dict(to=6,len=9,keys=[[0,A(-60,-26),A(-35,25,-8),-22,A(-18),A(18),0,-2],[1.2,A(24,-14,10),A(-92,-3),34,A(-28),A(30),0,8],[4,A(26,-14,10),A(-90,-3),32,A(-28),A(30),0,7],[6,A(-48,-24),A(-64,20),6,A(-18),A(18),0,2]]),
 # a quick step out of the way: low, one shoulder turned in, the arms close
 'dodge':dict(to=7,len=10,keys=[[0,A(-50,-24),A(-50,24),10,A(-10),A(14),0,2],[1.4,A(-84,-38),A(-58,40),42,A(-38,0,6),A(36,0,-6),8,16],[5,A(-80,-38),A(-56,40),38,A(-34,0,6),A(32,0,-6),8,13],[7,A(-60,-28),A(-50,28),10,A(-12),A(12),2,4]]),
 # arriving from an Instant Transmission: two fingers still at the forehead, the other arm down
 'instant':dict(to=9,len=14,keys=[[0,A(-132,-42),A(4,0,-8),0,A(4),A(-4),6,0],[6,A(-132,-42),A(4,0,-8),0,A(4),A(-4),6,0],[9,A(-80,-30,6),A(2,0,-8),0,A(4),A(-4),0,0]]),
 # a blow that got through: the head thrown back, the arms flung out
 'hurt':dict(to=4,len=7,keys=[[0,A(-20,0,14),A(-20,0,-14),0,A(6),A(-6),0,0],[1,A(-46,0,42),A(-34,0,-38),-16,A(-22),A(20),-24,-12],[2.6,A(-38,0,34),A(-28,0,-32),-12,A(-18),A(16),-18,-9],[4,A(-22,0,14),A(-18,0,-14),-3,A(-6),A(6),-4,-2]]),
 # meditation, held: floating with crossed legs, the hands on the knees, the head a little down
 'meditate':dict(to=0,len=0,keys=[[0,A(-10,0,6),A(-10,0,-6),0,A(-10),A(-10),0,0],[6,A(-40,-10,10),A(-40,10,-10),0,A(-80,-24),A(-87,24),12,0]]),
}
ORDER=['','punch1','punch2','punch3','punch4','punch5','rush1','rush2','guard','guardhit','blast1','blast2','dodge','instant','hurt','meditate','kick1','kick2','kick3','smash','stance','hurt2','hurt3','flung']; assert len(ORDER)<=32 and set(ORDER[1:])==set(MOVES)
for m in MOVES.values():
    for k in m['keys']:
        for a in(k[1],k[2]): a[1]-=k[3]
        assert len(k)==8 and all(len(k[i])==3 for i in(1,2,4,5))
if __name__=='__main__':
    p=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../dbc-port/src/main/resources/assets/dbcport/moves.json')
    flat=lambda k:[k[0],*k[1],*k[2],k[3],*k[4],*k[5],k[6],k[7]]
    from arms import human; M=json.load(open(os.path.join(os.path.dirname(p),'fighters/models.json'))); H={n:h for n,m in M.items() if (h:=human(n,m['parts']))}; json.dump(H,open(os.path.join(os.path.dirname(p),'fighters/human.json'),'w'),separators=(',',':')); print('fight like people:',len(H),'not:',' '.join(n for n in M if n not in H))
    json.dump([dict(to=0,len=0,keys=[]) if not n else dict(to=MOVES[n]['to'],len=MOVES[n]['len'],keys=[flat(k) for k in MOVES[n]['keys']]) for n in ORDER],open(p,'w')); print('written',os.path.getsize(p))

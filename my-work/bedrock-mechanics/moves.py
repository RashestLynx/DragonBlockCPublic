"""The fighting moves of both versions (my wish: new punches, rushes and a new block). This is the only place where they are written down: "python moves.py" puts them where the Java version reads them, looks.py turns them into Bedrock animations.
A key is [tick, right arm, left arm, twist of the chest, right leg, left leg, head, lean of the whole body]; degrees, x y z. An arm's y here is where the arm points seen from the hips; the twist is taken off when written."""
import json,os
A=lambda x,y=0,z=0:[x,y,z]
# to: how long the move is shown in full, len: when it has faded back into the ordinary movement
MOVES={
 # the row: quick left, straight right, wide left, right from below, and the blow that throws the opponent
 'punch1':dict(to=5,len=8,keys=[[0,A(-68,-32),A(-45,28),-14,A(16),A(-14),0,0],[1.2,A(-72,-40),A(-93,-6),34,A(24),A(-26),0,6],[3.2,A(-72,-40),A(-93,-6),34,A(24),A(-26),0,6],[5,A(-70,-34),A(-70,30),4,A(18),A(-18),0,2]]),
 'punch2':dict(to=5,len=8,keys=[[0,A(-40,-24),A(-70,34),16,A(18),A(-18),0,2],[1.2,A(-93,5),A(-76,44),-44,A(34),A(-26),0,10],[3.2,A(-93,5),A(-76,44),-44,A(34),A(-26),0,10],[5,A(-70,-30),A(-72,34),-6,A(20),A(-18),0,3]]),
 'punch3':dict(to=6,len=9,keys=[[0,A(-70,-32),A(-78,-78),-22,A(14),A(-14),0,0],[1.5,A(-74,-40),A(-88,-30),18,A(22),A(-20),0,5],[2.6,A(-74,-44),A(-90,38),52,A(28),A(-22),0,7],[4,A(-74,-44),A(-88,48),56,A(28),A(-22),0,7],[6,A(-70,-34),A(-70,32),6,A(18),A(-18),0,2]]),
 'punch4':dict(to=6,len=9,keys=[[0,A(38,0,10),A(-74,34),30,A(26),A(-30),8,10],[1.6,A(-70,-6),A(-72,38),-20,A(20),A(-24),0,2],[2.6,A(-158,-10),A(-66,42),-42,A(12),A(-12),-14,-8],[4,A(-164,-10),A(-66,42),-44,A(12),A(-12),-16,-9],[6,A(-90,-30),A(-70,34),-6,A(18),A(-16),0,0]]),
 'punch5':dict(to=9,len=13,keys=[[0,A(30,0,24),A(-88,-4),40,A(30),A(-34),0,-4],[1.4,A(48,0,30),A(-92,-2),54,A(36),A(-40),0,-8],[2.8,A(-94,4),A(34,0,-20),-58,A(48),A(-46),0,20],[7,A(-94,4),A(38,0,-22),-62,A(50),A(-46),0,22],[9,A(-72,-24),A(-30,20),-14,A(26),A(-24),0,8]]),
 # the rush to whoever is locked on: the fist drawn back behind an open hand, or low with both arms swept back
 'rush1':dict(to=14,len=17,keys=[[0,A(-20,-20),A(-60,20),0,A(16),A(-30),0,8],[1.5,A(38,0,18),A(-134,4),42,A(30),A(-104),-40,46],[14,A(42,0,20),A(-138,4),46,A(36),A(-110),-42,50]]),
 'rush2':dict(to=14,len=17,keys=[[0,A(-20,0,10),A(-20,0,-10),0,A(20),A(-24),0,14],[1.5,A(30,0,22),A(30,0,-22),0,A(8),A(26),-60,68],[14,A(34,0,18),A(34,0,-18),0,A(4),A(18),-62,72]]),
 # the block: forearms crossed before the face, knees bent, the head tucked in; a hit pushes the arms back
 'guard':dict(to=0,len=0,keys=[[0,A(-60,-20),A(-55,20),0,A(6),A(-6),0,0],[1.5,A(-122,-52),A(-104,50),0,A(20,0,5),A(-24,0,-5),16,7],[3,A(-116,-48),A(-98,46),0,A(18,0,5),A(-22,0,-5),13,6]]),
 'guardhit':dict(to=5,len=7,keys=[[0,A(-116,-48),A(-98,46),0,A(18,0,5),A(-22,0,-5),13,6],[1,A(-136,-40),A(-118,38),10,A(6,0,6),A(-34,0,-6),24,-9],[2.4,A(-130,-42),A(-112,40),6,A(10,0,6),A(-30,0,-6),20,-5],[5,A(-116,-48),A(-98,46),0,A(18,0,5),A(-22,0,-5),13,6]]),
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
ORDER=['','punch1','punch2','punch3','punch4','punch5','rush1','rush2','guard','guardhit','blast1','blast2','dodge','instant','hurt','meditate']; assert set(ORDER[1:])==set(MOVES)
for m in MOVES.values():
    for k in m['keys']:
        for a in(k[1],k[2]): a[1]-=k[3]
        assert len(k)==8 and all(len(k[i])==3 for i in(1,2,4,5))
if __name__=='__main__':
    p=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../dbc-port/src/main/resources/assets/dbcport/moves.json')
    flat=lambda k:[k[0],*k[1],*k[2],k[3],*k[4],*k[5],k[6],k[7]]
    json.dump([dict(to=0,len=0,keys=[]) if not n else dict(to=MOVES[n]['to'],len=MOVES[n]['len'],keys=[flat(k) for k in MOVES[n]['keys']]) for n in ORDER],open(p,'w')); print('written',os.path.getsize(p))

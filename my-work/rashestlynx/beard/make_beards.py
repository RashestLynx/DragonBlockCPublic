"""Facial hair of both versions: python make_beards.py [out.png]. A grey picture (every hair colour is laid over it) with all styles, each in the layout of a skin's head
(32x16 units, two across), and in the last place plain strands for the hanging part of the long beard. All shapes are our own."""
import random,os
from PIL import Image
OUT='beard.png'
R=random.Random(9); im=Image.new('RGBA',(128,256),(0,0,0,0)) # two pixels to the unit
rows=lambda *a: {(x,y) for ys,xs in a for y in ys for x in xs}; r=range
# front: 16x16, the mouth is x 6-9, y 12-13; cheek: x counts from the face backwards; chin: x across, y from the face backwards
MOUST=rows((r(11,12),r(4,12)),(r(12,13),(4,5,10,11))); FULL=rows((r(10,12),(0,1,14,15)),(r(12,14),(0,1,2,3,4,5,10,11,12,13,14,15)),(r(14,16),r(16))); CHEEK=rows((r(10,12),r(6)),(r(12,16),r(8))); CHIN=rows((r(8),r(16)))
# RashestLynx's Beard: sideburns out of the hair, the whole jaw, a thin moustache that meets it at the corners of the mouth, a patch under the lip, and a chin that stands out (a small block in both versions)
MINE=(rows((r(9,12),(0,15)),(r(11,12),r(5,11)),(r(12,13),(0,1,4,5,10,11,14,15)),(r(13,14),(0,1,2,3,4,5,10,11,12,13,14,15)),(r(14,15),(0,1,2,3,4,6,7,8,9,11,12,13,14,15)),(r(15,16),r(16))),
 rows((r(4,8),r(4,8)),(r(8,10),r(3,8)),(r(10,12),r(1,8)),(r(12,16),r(9))),CHIN)
S=[("RashestLynx's Beard",*MINE),('Full beard',FULL|MOUST,CHEEK,CHIN),
 ('Short beard',rows((r(11,14),(0,15)),(r(13,14),(1,2,3,12,13,14)),(r(14,16),r(16))),rows((r(8,13),r(3)),(r(13,16),r(7))),rows((r(4),r(16)))),
 ('Stubble',FULL|MOUST,CHEEK,CHIN),
 ('Goatee',MOUST|rows((r(12,14),(4,5,10,11)),(r(14,16),r(4,12))),set(),rows((r(3),r(4,12)))),
 ('Moustache',MOUST,set(),set()),
 ('Long moustache',MOUST|rows((r(12,16),(3,4,11,12))),set(),set()),
 ('Chin beard',rows((r(14,15),r(5,11)),(r(15,16),r(4,12))),set(),rows((r(4),r(4,12)))),
 ('Sideburns',rows((r(9,13),(0,15))),rows((r(5,11),r(4)),(r(11,14),r(6))),set()),
 ('Mutton chops',MOUST|rows((r(10,14),(0,1,2,13,14,15)),(r(12,14),(3,12)),(r(14,15),(0,1,2,3,12,13,14,15))),rows((r(5,10),r(5)),(r(10,16),r(8))),set()),
 ('Long beard',FULL|MOUST,CHEEK,CHIN)]
def dot(x,y): g=R.randint(196,255); im.putpixel((x,y),(g,g,g,255))
for i,(n,front,cheek,chin) in enumerate(S):
    X,Y=i%2*64,i//2*32
    for x,y in sorted(front): dot(X+16+x,Y+16+y)
    for x,y in sorted(cheek): dot(X+15-x,Y+16+y); dot(X+32+x,Y+16+y)
    for x,y in sorted(chin): dot(X+32+x,Y+15-y)
for y in range(32):
    for x in range(64): dot(64+x,224+y)
im=im.resize((256,512),0)
# stubble: short hairs of a quarter of a unit, spread evenly instead of in lumps
n=[s[0] for s in S].index('Stubble'); X,Y=n%2*128,n//2*64
for y in range(64):
    for x in range(128):
        if im.getpixel((X+x,Y+y))[3] and ((x+y)%2 or R.random()<.25): im.putpixel((X+x,Y+y),(0,0,0,0))
if __name__=='__main__': im.save(OUT); print([s[0] for s in S])

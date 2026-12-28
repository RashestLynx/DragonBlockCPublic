"""Draws src/pack_icon.png: the four star Dragon Ball as Minecraft pixel art, 32x32 made 8 times bigger. Usage: python pack_icon.py"""
import math
from PIL import Image
N=32; im=Image.new('RGBA',(N,N)); P=im.load()
SHADE=[(255,226,110),(255,198,66),(252,166,36),(240,136,20),(214,104,10),(178,76,6)]
R=15.2; c=15.5
inside=lambda x,y:math.hypot(x-c,y-c)<=R
for y in range(N):
    for x in range(N):
        if not inside(x,y): continue
        if not all(inside(x+a,y+b) for a,b in((1,0),(-1,0),(0,1),(0,-1))): P[x,y]=(98,36,6,255); continue
        l=math.hypot((x-c)/R+.38,(y-c)/R+.42); P[x,y]=SHADE[min(5,sum(l>t for t in(.34,.66,.98,1.22,1.4)))]+(255,)
STAR=["...#...","...#...","#######",".#####.","..###..",".##.##.",".#...#."]
for sx,sy in((12,4),(19,11),(5,12),(13,19)):
    for j,row in enumerate(STAR):
        for i,ch in enumerate(row):
            if ch=='#': P[sx+i,sy+j]=(236,52,36,255) if j<3 else (196,22,22,255) if j<5 else (150,12,16,255)
for x,y in((7,6),(8,6),(9,6),(6,7),(7,7),(8,7),(6,8),(7,8),(9,5),(10,5)): P[x,y]=(255,255,240,255)
im.resize((256,256),Image.NEAREST).save('src/pack_icon.png')

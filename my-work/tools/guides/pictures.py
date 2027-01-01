"""Draws the controller pictures. python pictures.py OUTFOLDER"""
import sys,os,glob; from PIL import Image,ImageDraw,ImageFont
O=sys.argv[1]; os.makedirs(O,exist_ok=True); F=glob.glob(os.path.expanduser('~/fonts/universal-modder/universal-modder/*/um/fonts'))[0]
B=lambda s:ImageFont.truetype(F+'/SpaceGrotesk-Bold.ttf',s); M=lambda s:ImageFont.truetype(F+'/SpaceGrotesk-Medium.ttf',s)
OR,YE,WH,SO,BG,PA=(255,138,31),(255,221,64),(255,255,255),(176,188,206),(13,18,32),(28,37,60)
TINT={'xbox':[(108,194,74),(229,72,60),(60,140,229),(242,194,48)],'ps':[(127,168,240),(240,112,112),(229,138,200),(80,208,168)],'switch':[(232,232,232)]*4}
N={'xbox':dict(A='A',B='B',X='X',Y='Y',LB='LB',RB='RB',LT='LT',RT='RT',L='LS',R='RS',K='View',S='Menu'),'ps':dict(A='×',B='○',X='□',Y='△',LB='L1',RB='R1',LT='L2',RT='R2',L='L3',R='R3',K='Create',S='Options'),'switch':dict(A='B',B='A',X='Y',Y='X',LB='L',RB='R',LT='ZL',RT='ZR',L='LS',R='RS',K='–',S='+')}
def shape(g,cx,cy,k,c):
    if k=='○': g.ellipse((cx-15,cy-15,cx+15,cy+15),outline=c,width=5)
    elif k=='□': g.rectangle((cx-13,cy-13,cx+13,cy+13),outline=c,width=5)
    elif k=='△': g.line([(cx,cy-16),(cx+16,cy+12),(cx-16,cy+12),(cx,cy-16),(cx+16,cy+12)],fill=c,width=5,joint='curve')
    elif k=='×': g.line((cx-13,cy-13,cx+13,cy+13),fill=c,width=6); g.line((cx-13,cy+13,cx+13,cy-13),fill=c,width=6)
    else: g.text((cx,cy),k,font=B(34),fill=c,anchor='mm')
def pad(style,title,sub,lab,hot=()):
    n,t=N[style],TINT[style]; im=Image.new('RGB',(1920,1080),BG); g=ImageDraw.Draw(im); g.rectangle((0,0,1920,10),fill=OR); g.text((960,72),title,font=B(62),fill=WH,anchor='mm'); g.text((960,136),sub,font=M(34),fill=SO,anchor='mm')
    X,Y=960,590
    for s in(-1,1): g.rounded_rectangle((X+s*300-150,Y-250,X+s*300+150,Y-120),40,fill=(40,52,82))
    g.rounded_rectangle((X-430,Y-190,X+430,Y+130),150,fill=(46,60,94)); g.ellipse((X-500,Y-120,X-190,Y+330),fill=(46,60,94)); g.ellipse((X+190,Y-120,X+500,Y+330),fill=(46,60,94)); g.rounded_rectangle((X-300,Y-100,X+300,Y+120),60,fill=(46,60,94))
    P={'LT':(X-300,Y-272),'RT':(X+300,Y-272),'LB':(X-300,Y-208),'RB':(X+300,Y-208),'L':(X-300,Y-70),'R':(X+150,Y+75),'D':(X-150,Y+75),'Y':(X+300,Y-142),'A':(X+300,Y+2),'X':(X+228,Y-70),'B':(X+372,Y-70),'K':(X-75,Y-95),'S':(X+75,Y-95)}
    for k in('LT','RT','LB','RB'):
        x,y=P[k]; h=k in hot; g.rounded_rectangle((x-85,y-27,x+85,y+27),16,fill=OR if h else (70,88,130)); g.text((x,y),n[k],font=B(30),fill=BG if h else WH,anchor='mm')
    for k in 'LR': x,y=P[k]; g.ellipse((x-62,y-62,x+62,y+62),fill=(24,31,52)); g.ellipse((x-42,y-42,x+42,y+42),fill=(84,102,146)); g.text((x,y),n[k],font=B(26),fill=WH,anchor='mm')
    x,y=P['D']; g.rounded_rectangle((x-60,y-20,x+60,y+20),8,fill=(24,31,52)); g.rounded_rectangle((x-20,y-60,x+20,y+60),8,fill=(24,31,52))
    for i,k in enumerate('ABXY'): x,y=P[k]; g.ellipse((x-36,y-36,x+36,y+36),fill=(24,31,52)); shape(g,x,y,n[k],t[i])
    for k in 'KS': x,y=P[k]; g.rounded_rectangle((x-30,y-14,x+30,y+14),14,fill=(84,102,146))
    # words beside it: (button, side, height)
    rows={-1:[],1:[]}
    for k,s in lab: rows[-1 if k in('LT','LB','L','D','K') or k[0]=='D' else 1].append((k,s))
    for side,r in rows.items():
        y=230; x0=60 if side<0 else 1470; step=min(118,760//max(1,len(r)))
        for k,s in r:
            name={'D<':'D-pad < >','D^':'D-pad up','Dv':'D-pad down','D-':'D-pad left','D+':'D-pad right'}.get(k,n.get(k,k)); c=t['ABXY'.index(k)] if k in 'ABXY' and len(k)==1 else YE
            g.rounded_rectangle((x0,y,x0+390,y+step-14),14,fill=PA)
            if name in '○□△×': shape(g,x0+34,y+27,name,c)
            else: g.text((x0+18,y+8),name+(' (press)' if k in('L','R') else ''),font=B(28),fill=c)
            yy=y+8 if name in '○□△×' or len(name)<3 and k in 'ABXY' else y+42; xx=x0+70 if yy==y+8 else x0+18
            f=M(28)
            while g.textlength(s,font=f)>372-(xx-x0): f=M(f.size-1)
            g.text((xx,yy),s,font=f,fill=WH); y+=step
    g.text((960,1040),'Dragon Block C is by JinRyuu and JinGames. This is an unofficial layout.',font=M(24),fill=SO,anchor='mm'); return im
JAVA=[('1-buttons','Playing without a trigger','Left stick: walk    Right stick: look',[('LT','With the stick: boost'),('LB','Guard. With stick: dodge'),('L','Hold: meditate. Flying: down'),('D^','Inventory'),('Dv','Drop the item'),('D<','Choose the item'),('K','Dragon Block C menu'),('S','Pause'),('RB','Sprint, fast flight'),('Y','Use, place, talk'),('X','Punch, dig (hold)'),('B','Ki blast'),('A','Jump. Twice: FLY'),('R','Lock on')],()),
 ('2-power','Hold %(LT)s: power','Transform and control your Ki. With the left stick: boost',[('LT','Hold this first'),('LB','Lower your Ki'),('D^','Next form path'),('D-','Fuse'),('D+','Ki blade, scythe'),('Dv','Absorb (Majin)'),('RB','Raise your Ki (hold)'),('Y','Transform (hold)'),('X','Kaioken (hold)'),('B','Instant Transmission'),('A','Back to normal')],('LT',)),
 ('3-attacks','Hold %(RT)s: Super Attacks','Hold %(LT)s and %(RT)s for four Ultimate Attacks',[('LT','Also hold: Ultimate Attacks'),('D<','Next set of attacks'),('RT','Hold this first'),('Y','Attack 4'),('X','Attack 3'),('B','Attack 2'),('A','Attack 1 (Kamehameha)'),('Hold the button','to charge'),('Let go','to fire')],('RT',))]
if __name__=='__main__':
    for st in N:
        for f,a,b,l,h in JAVA: pad(st,a%N[st],b%N[st],l,h).save('%s/%s-%s.png'%(O,st,f))
        pad(st,'Bedrock Edition','The game\'s own buttons',[('LT','Use the item: hold, let go'),('LB','Item to the left'),('L','Sprint, fly faster'),('RT','Punch'),('RB','Item to the right'),('B' if st!='switch' else 'A','Sneak, down, guard'),('A' if st!='switch' else 'B','Jump. Twice: FLY')],()).save('%s/%s-4-bedrock.png'%(O,st))

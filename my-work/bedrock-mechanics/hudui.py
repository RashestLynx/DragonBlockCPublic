# The screen display of the Java version (DbcPortClient.hud, SkillControl.hud, Pad.hud) for Bedrock. An add-on can only send one line of text, so the script (main.js, hud) packs all of it into the action bar,
# every field with a fixed width in plain letters, and this interface file cuts it into its pieces again. A bar is a picture chosen by its number. Other messages of the action bar look as always.
import io,json,re
from PIL import Image,ImageDraw
STEPS=130 # as wide as Java's bars
FIELDS=[('mark',5),('b1',3),('b2',3),('b3',3),('foe',3),('cl',3),('pad',1),('on',1),('cs',1),('hot',1),('sf',1),('sc',1),('t1',34),('t2',34),('t3',34),('fn',42),('fd',30),('kn',46),('h1',44),('h2',44),('h3',44),('dt',30),('i0',2),('i1',2),('i2',2),('i3',2),('j1',2),('j2',2),('j3',2),('v1',1),('v2',1),('v3',1),('n0',20),('n1',20),('n2',20),('n3',20),('cn',40),('cm',40),('cb',24),('msg',92)] # the switches first, then the texts. The game turns "not" of a cut piece around, so what shows a panel is always "= 'y'"
MARK='dbc1|'
COLOR={'fn':'fc','kn':'kc','n0':'c0','n1':'c1','n2':'c2','n3':'c3','msg':'mc'} # these begin with a colour code; the layout itself cannot add one
SIGN=2 # Bedrock counts the sign of a colour code as so many letters when it cuts
def name(i): return 'a'+chr(97+i//26)+chr(97+i%26) # the game takes 078 for a number and drops the 0, so the pictures are counted in letters
def make(w,RP,BP):
    def png(im): b=io.BytesIO(); im.save(b,'PNG'); return b.getvalue()
    for i in range(STEPS+1):
        a=Image.new('RGBA',(STEPS,1),(255,255,255,0)); a.paste((255,255,255,255),(0,0,i,1)); w(RP+'/textures/ui/dbc/b%s.png'%name(i),png(a))
        m=Image.new('RGBA',(STEPS,1),(255,255,255,0)); x=min(STEPS-1,max(0,i-1)); m.putpixel((x,0),(255,255,255,255)); w(RP+'/textures/ui/dbc/m%s.png'%name(i),png(m))
    import os; A=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../dbc-port/src/main/resources/assets/dbcport/textures/gui/pad/') # drawn by dbc-port/tools/padart.py
    for f in sorted(os.listdir(A)):
        if f.endswith('.png'): w(RP+'/textures/ui/dbc/pad/'+f,open(A+f,'rb').read())
    w(RP+'/textures/ui/dbc/white.png',png(Image.new('RGBA',(4,4),(255,255,255,255)))); at=0; cut={}
    for n,l in FIELDS:
        l+=(SIGN-1)*(n in COLOR); cut[n]="('%%.%ds' * #dbc)"%(at+l) if at==0 else "(('%%.%ds' * #dbc) - ('%%.%ds' * #dbc))"%(at+l,at); at+=l
    cut['rest']="(#dbc - ('%%.%ds' * #dbc))"%at
    def bound(c):
        """Bedrock cuts texts only in bindings, not in variables (tried in the real game): the line lies in the bag dbc_line, and every property that needs a piece of it is bound to that."""
        b=[]
        for k in('text','texture','visible'):
            v=c.get(k)
            if not isinstance(v,str) or not re.search(r'\$(%s)\b'%'|'.join(cut),v): continue
            v=re.sub(r'\$(\w+)',lambda m:cut[m[1]],v); b.append({'binding_type':'view','source_control_name':'dbc_line','source_property_name':v,'target_property_name':'#'+k})
            if k=='visible': del c[k]
            else: c[k]='#'+k
        if b: c['bindings']=b
        for kid in c.get('controls',[]):
            for q in kid.values(): bound(q)
        return c
    rgb=lambda c: [round((c>>s&255)/255,3) for s in(16,8,0)]
    place=lambda a,x,y: {'anchor_from':a,'anchor_to':a,'offset':[x,y]}
    def box(a,x,y,sx,sy,c,alpha=1.0,layer=32,tex='textures/ui/dbc/white',**k): return {'type':'image','texture':tex,'size':[sx,sy],'keep_ratio':False,'color':rgb(c),'alpha':alpha,'layer':layer,**place(a,x,y),**k}
    def text(a,x,y,t,c=0xFFFFFF,layer=36,**k): return {'type':'label','text':t,'color':rgb(c),'shadow':True,'localize':False,'layer':layer,**place(a,x,y),**k}
    def panel(kids,**k): return {'type':'panel','size':['100%','100%'],'controls':[{n:v} for n,v in kids],**k}
    left=[]
    for i,(y,c) in enumerate(((6,0xD23B3B),(19,0x3BA7F0),(32,0x4CB85A)),1): left+=[('track%d'%i,box('top_left',5,y-1,132,12,0,.69)),('fill%d'%i,box('top_left',6,y,130,10,c,1.0,33,"('textures/ui/dbc/b' + $b%d)"%i)),('text%d'%i,text('top_left',9,y+1,'$t%d'%i))]
    left.append(('lines',text('top_left',6,46,'$rest',size=[190,'default'],line_padding=1)))
    foe=[('back',box('top_middle',0,22,124,22,0,.69)),('name',text('top_middle',0,24,'$fn')),('bar',box('top_middle',0,35,120,7,0xD23B3B,1.0,33,"('textures/ui/dbc/b' + $foe)")),('left',text('top_middle',0,46,'$fd',0xFFD84A))]
    right=[('attack',text('top_right',-6,6,'$kn'))]
    # Pad.prompt: a grey bar that fades out at both ends, the name, the button at its right end
    def prompt(n,right,up,w_,h,icon,word,**k):
        p=lambda q,x,sx,tex,l: box('bottom_right',x,up,sx,h,0xFFFFFF,1.0,l,tex,bilinear=True,**k); iw=h*3//2
        return [(n+'bar',p(n,right,w_,'textures/ui/dbc/pad/bar',32)),(n+'key',p(n,right-2,iw,"('textures/ui/dbc/pad/' + %s)"%icon,35)),(n+'word',text('bottom_right',right-iw-5,up-(h-9)//2,word,0xECEEF0,**k))]
    for i in(1,2,3): right+=prompt('h%d'%i,-1,-1-(3-i)*14,122,12,'$j%d'%i,'$h%d'%i,visible="($v%d = 'y')"%i)
    # Pad.diamond: 0 bottom, 1 right, 2 left, 3 top; two boxes of 101 side by side, the outer ones half covered in height
    D=[]
    for i,(x,y) in enumerate(((-15,-49),(-1,-69),(-29,-89),(-15,-109))): # bottom, right, left, top: shifted to the side like the buttons on the controller
        D+=prompt('p%d'%i,x,y,146,15,'$i%d'%i,'$n%d'%i)+[('lit%d'%i,box('bottom_right',x,y,146,15,0xFFFFFF,1.0,33,'textures/ui/dbc/pad/bar_hot',bilinear=True,visible="($on = '%s')"%'abcd'[i]))]
    B=lambda c,v,y=-52: box('bottom_middle',0,y,260,8,c,1.0,33,visible=v)
    clash=[('edge',box('bottom_middle',0,-50,264,12,0,.88)),('foe',B(0xE8402A,"($cs = 'l')")),('foe_',B(0x35B8FF,"($cs = 'r')")),('me',{**B(0x35B8FF,"($cs = 'l')"),'layer':34,'texture':"('textures/ui/dbc/b' + $cl)"}),('me_',{**B(0xE8402A,"($cs = 'r')"),'layer':34,'texture':"('textures/ui/dbc/b' + $cl)"}),
        ('line',{**box('bottom_middle',0,-48,260,16,0xFFFFFF,1.0,35),'texture':"('textures/ui/dbc/m' + $cl)"}),('names',text('bottom_middle',0,-65,'$cn')),('word',text('bottom_middle',0,-77,'$cm',0xFFD84A)),
        ('frame',box('bottom_middle',0,-92,130,20,0xFFFFFF)),('key',box('bottom_middle',0,-93,128,18,0x20242C,1.0,33,visible="($hot = 'n')")),('hit',box('bottom_middle',0,-93,128,18,0xFFB020,1.0,33,visible="($hot = 'y')")),('press',text('bottom_middle',0,-98,'$cb'))]
    ours="($mark = '%s')"%MARK; other='(not %s)'%ours
    parts=[('left',panel(left)),('right',panel(right)),('foe_panel',panel(foe,visible="($sf = 'y')")),('diamond',panel(D,visible="(($pad = 'p') or ($pad = 'k'))")),('clash',panel(clash,visible="($sc = 'y')")),('message',text('bottom_middle',0,-60,'$msg'))]
    bar={'size':['100%','100%'],'anchor_from':'center','anchor_to':'center','offset':[0,0],'controls':[{'dbc_line':{'type':'panel','size':[0,0],'property_bag':{'#dbc':'$actionbar_text'}}},{'dbc_hud':panel(parts,visible=ours)},
        # the game's own look for every other message
        {'plain':{'type':'image','size':['100%c + 12px','100%c + 5px'],'offset':[0,'50%-68px'],'texture':'textures/ui/hud_tip_text_background','alpha':'@hud.anim_actionbar_text_background_alpha_out','visible':other,'controls':[{'actionbar_message':{'type':'label','anchor_from':'center','anchor_to':'center','color':'$tool_tip_text','layer':31,'text':'$actionbar_text','shadow':True,'localize':False,'alpha':'@hud.anim_actionbar_text_alpha_out'}}]}},
        {'clock':{'type':'image','size':[1,1],'texture':'textures/ui/dbc_clear','alpha':'@hud.anim_actionbar_text_background_alpha_out'}}]} # takes the whole display away three seconds after the last line
    w(RP+'/ui/hud_screen.json',{'namespace':'hud','hud_actionbar_text':bound(bar),
        'chat_panel':{'size':['100%','100% - 110px'],'max_size':['100%','100%']}, # at the bottom left, growing upwards, as in Java
        'hud_player_renderer':{'type':'panel','size':[15,15],'controls':[{'hud_player':{'type':'custom','renderer':'hud_player_renderer','layer':1,'offset':[160,0],'animation_reset_name':'screen_animation_reset','anims':['@common.screen_'+x for x in('exit_size_animation_push','exit_size_animation_pop','entrance_size_animation_push','entrance_size_animation_pop')],'bindings':[{'binding_name':'#paper_doll_visible','binding_name_override':'#visible'}]}}]}})
    w(BP+'/scripts/hudfields.js','export const HUD='+json.dumps(FIELDS,separators=(',',':'))+', COLOR='+json.dumps(COLOR)+', MARK='+json.dumps(MARK)+', STEPS=%d;\n'%STEPS)
def lock(RP,particle,w):
    """The four corners round whoever is locked on, and how far away it is (LockOn.hud). The script draws them in the world, for that player alone."""
    im=Image.new('RGBA',(64,64)); d=ImageDraw.Draw(im); n=20
    for c,g in(((0,0,0,160),2),((255,255,255,255),0)):
        for sx in(0,1):
            for sy in(0,1):
                x=4 if sx==0 else 59; y=4 if sy==0 else 59; ex=x+(n if sx==0 else -n); ey=y+(n if sy==0 else -n)
                for q in((min(x,ex),y-1,max(x,ex),y+1),(x-1,min(y,ey),x+1,max(y,ey))): d.rectangle((q[0]-g,q[1]-g,q[2]+g,q[3]+g),fill=c)
    b=io.BytesIO(); im.save(b,'PNG'); w(RP+'/textures/dbc/particle/lock.png',b.getvalue())
    F={'0':'111101101101111','1':'010110010010111','2':'111001111100111','3':'111001111001111','4':'101101111001001','5':'111100111001111','6':'111100111101111','7':'111001001001001','8':'111101111101111','9':'111101111001111'}
    im=Image.new('RGBA',(8*32,16*16)) # 128 cells of 32 x 16, "0 m" to "127 m"
    for i in range(128):
        s=str(i); x0=(i%8)*32+(32-(len(s)*8+12))//2; y0=(i//8)*16+3
        def dots(x,rows,wide): 
            for g,c in((1,(0,0,0,170)),(0,(255,255,255,255))):
                for k,v in enumerate(rows):
                    if v=='1': px=x+(k%wide)*2; py=y0+(k//wide)*2; im.paste(c,(px+g,py+g,px+2+g,py+2+g))
        for k,ch in enumerate(s): dots(x0+k*8,F[ch],3)
        dots(x0+len(s)*8+2,'00000'+'00000'+'11110'+'10101'+'10101',5)
    b=io.BytesIO(); im.save(b,'PNG'); w(RP+'/textures/dbc/particle/meters.png',b.getvalue())
    solid={'minecraft:particle_appearance_tinting':{'color':['variable.color.r','variable.color.g','variable.color.b',1.0]}}
    particle('lock','textures/dbc/particle/lock',{'texture_width':1,'texture_height':1,'uv':[0,0],'uv_size':[1,1]},0.1,['variable.size','variable.size'],'lookat_xyz',dict(solid),'particles_blend')
    particle('meters','textures/dbc/particle/meters',{'texture_width':256,'texture_height':256,'uv':['math.mod(variable.far,8)*32','math.floor(variable.far/8)*16'],'uv_size':[32,16]},0.1,['variable.size*2.0','variable.size'],'lookat_xyz',dict(solid),'particles_blend')

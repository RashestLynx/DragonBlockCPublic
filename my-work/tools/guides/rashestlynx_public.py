"""Puts RashestLynx's own hair, beards, eye finder and skins into the public repository: python guides/rashestlynx_public.py REPOFOLDER   (project folder; make_public.py runs it too)
Only what we drew or wrote. Never the video, photos, or the hoodie skin (RashestLynx made it in the Bedrock character creator, whose parts are drawn by Mojang)."""
import sys,os,json,shutil,re
P='dbc-port/'; A=P+'src/main/resources/assets/dbcport/'; J=P+'src/client/java/dbcport/client/'; O=sys.argv[1]+'/my-work/rashestlynx'; shutil.rmtree(O,ignore_errors=True)
for d in('hair','beard','eyes','skins'): os.makedirs(O+'/'+d)
def write(f,t): open(O+'/'+f,'w',encoding='utf8',newline='\n').write(t)
# the hair: its shapes and the script that draws them
j=json.load(open(A+'hair/styles.json',encoding='utf8')); s=next(q for q in j['styles'] if q['name']=="RashestLynx's Hair"); u=s['up']
write('hair/hair.json',json.dumps({'name':s['name'],'base':s['parts'],'super_saiyan':j['forms'][u[0]]['parts'],'super_saiyan_3':j['forms'][u[2]]['parts'],'super_saiyan_4':j['forms'][u[3]]['parts']},separators=(',',':'))+'\n')
t=open(P+'tools/sparking_models.py',encoding='utf8').read().replace('\r\n','\n'); a=t.index("# ---- the user's own hair"); b=re.compile(r'\n(?! |def (?:curls|_)|LONG|import|#)').search(t,t.index('def curls_wild')); c=t[a:b.start() if b else len(t)]
c=c.replace(c[:c.index('\n')],'"""RashestLynx\'s Hair: black, wavy, thick on top, a loose fringe, curls over the ears and in the neck, and what it does as a Super Saiyan, Super Saiyan 3 and 4.\nEvery function gives the locks as boxes that hang on one another."""'); c=re.sub(r" \((?:the )?user's wish: ([^)]*)\)",r' (\1)',c).replace("the user's wish",'my wish'); c=c.replace(': the user crossed out everything below','').replace(', where the user drew them in red',''); assert 'the user' not in c; write('hair/hair.py',c+'\n')
# the beards
shutil.copy(A+'textures/entity/beard.png',O+'/beard'); shutil.copy('showcase/facial-hair/facial-hair.png',O+'/beard')
t=open('helper-scripts/make_beards.py',encoding='utf8').read().replace('\r\n','\n'); l=next(x for x in t.split('\n') if x.startswith('OUT=')); write('beard/make_beards.py',t.replace(l,"OUT='beard.png'"))
# the eyes
shutil.copy(J+'Eyes.java',O+'/eyes'); shutil.copy(J+'mixin/SkinTextureDownloaderMixin.java',O+'/eyes')
m=open('dbc-bedrock/src/main.js',encoding='utf8').read().replace('\r\n','\n'); cut=lambda a,b: m[m.index(a):m.index(b,m.index(a))].rstrip()+'\n'
write('eyes/bedrock.js','// The same for Bedrock: beard and eyes are layers over the player, chosen by two numbers. An add-on cannot see a skin, so the player says where the eyes are.\n// Cut out of a bigger script: the helpers it calls are not here, so it does not run alone.\n'+cut('/** What the form does to the hair. */','function hairItem(')+cut('export function eyeColor(','function auraTick('))
# the skins
shutil.copy('my-skin/my-skin-java.png',O+"/skins/RashestLynx's Skin.png"); shutil.copy('my-skin/dragon-block-c-java.png',O+"/skins/RashestLynx's Skin (bald).png"); shutil.copy('guides/work/rashestlynx-skins.png',O+'/skins/skins.png')
write('README.md','''# RashestLynx's hair, beard and skins

My own looks for my private Dragon Block C version.

## RashestLynx's Hair

[hair.json](hair/hair.json) holds the shapes: normal, Super Saiyan (Super Saiyan 2 wears the same one), Super Saiyan 3 and Super Saiyan 4. [hair.py](hair/hair.py) draws them.

## RashestLynx's Beard, and ten more

![All eleven](beard/facial-hair.png)

[beard.png](beard/beard.png) is one grey picture with every style, so a game can lay the hair's colour over it. In my version the beard always changes colour together with the hair. [make_beards.py](beard/make_beards.py) draws it: run `python make_beards.py` (needs Python with Pillow).

## Eyes that change with the form

[Eyes.java](eyes/Eyes.java) finds the eyes on any player's skin by the white beside them, so only the irises change colour. [bedrock.js](eyes/bedrock.js) is the Bedrock version, where the player picks the place.

| Form | Eyes |
|---|---|
| Super Saiyan 1, 2 and 3 | teal |
| Super Saiyan God | red |
| Super Saiyan Blue | blue |
| Super Saiyan 4 | gold |
| Ultra Instinct | silver |
| God of Destruction | purple |

## RashestLynx's Skins

![Front and back](skins/skins.png)

Two Minecraft skins for the wide (classic) arms: [RashestLynx's Skin](<skins/RashestLynx's Skin.png>) and [RashestLynx's Skin (bald)](<skins/RashestLynx's Skin (bald).png>). The bald one is for wearing the hair and a beard of a mod over it.
''')

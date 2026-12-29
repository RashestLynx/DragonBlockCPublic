"""Cuts the video that shows the shareable work: own map, city, planet, characters, stories, training things, controller mod and tools.
Only our own pictures and our own drum bed; nothing of the original mod in picture or sound. python own.py [preview]"""
import sys, os, glob, subprocess, json
SMALL = 'preview' in sys.argv; sys.argv = ['howto.py', 'fly']
import howto as H, edit as E
from PIL import Image, ImageDraw
R = E.R; W, O, T_, S = E.WHITE, E.ORANGE, E.TEAL, E.SOFT; TMP = f'{R}/showcase/work/own'; os.makedirs(TMP, exist_ok=True)
PUB = R.replace('/project', '') + '/repos/public'; RUN = f'{R}/dbc-port/build/run'; BG = (16, 22, 38)
SZ = (960, 540) if SMALL else (1920, 1080); ENC = ['-c:v', 'libx264', '-preset', 'veryfast' if SMALL else 'medium', '-crf', '26' if SMALL else '19', '-pix_fmt', 'yuv420p', '-r', '30', '-threads', '4']
def where(s): return max(glob.glob(f'{RUN}/gt-film12-*/film/{s}'), key=os.path.getmtime)
def film(s, a, n, title, sub, badge=None): return ('F', where(s) + '/%05d.png', a, n, 30, H.overlay(title, sub, (), badge))
def still(name, im, n): p = f'{TMP}/{name}.png'; im.convert('RGB').save(p); return ('I', p, n)
def text(lines, bg=None):
    im = bg or Image.new('RGB', (1920, 1080), BG); g = ImageDraw.Draw(im); h = sum(int(z * 1.25) + gap for _, z, _, gap in lines); y = (1080 - h) // 2
    for t, z, c, gap in lines:
        y += gap; f = E.B(z) if z >= 44 else E.M(z)
        assert g.textlength(t, font=f) < 1840, t
        g.text((960, y), t, font=f, fill=c, anchor='ma'); y += int(z * 1.25)
    return im
def grid(files, names, cols, size, title, sub):
    """pictures in rows with a name under each"""
    im = Image.new('RGB', (1920, 1080), BG); g = ImageDraw.Draw(im); g.text((90, 60), title, font=E.B(62), fill=W); g.text((92, 142), sub, font=E.M(36), fill=S); rows = -(-len(files) // cols); cw = 1740 // cols; ch = (1080 - 250) // rows
    for i, (f, n) in enumerate(zip(files, names)):
        p = Image.open(f).convert('RGBA'); k = min(size[0] / p.width, size[1] / p.height); p = p.resize((int(p.width * k), int(p.height * k)), 0 if p.width < 200 else 3); x = 90 + i % cols * cw + (cw - p.width) // 2; y = 220 + i // cols * ch + (ch - 50 - p.height) // 2; im.paste(p, (x, y), p); g.text((90 + i % cols * cw + cw // 2, 220 + i // cols * ch + ch - 30), n, font=E.M(28), fill=S, anchor='mm')
    return im
def mapzoom(n):
    """slowly into the drawn map"""
    m = Image.open(f'{PUB}/my-work/map/map.png').convert('RGB'); d = f'{TMP}/map'; os.makedirs(d, exist_ok=True); ov = H.overlay('The map', 'A whole Dragon Ball world, 46,080 blocks across. Every sea, mountain and desert is drawn by us.', (), ('MAP', O))
    for i in range(n):
        q = i / (n - 1); w = m.width * (1 - .38 * q); h = w * 9 / 16; cx, cy = m.width * (.5 - .12 * q), m.height * (.5 - .02 * q); f = m.resize((1920, 1080), 2, box=(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)); f.paste(ov, (0, 0), ov); f.save(f'{d}/{i:05d}.png', compress_level=1)
    return ('F', d + '/%05d.png', 0, n, 30, None)
def parade():
    p = sorted(glob.glob(f'{R}/showcase/work/parade/*-00.png')); k = len(json.load(open(f'{PUB}/my-work/characters/models.json', encoding='utf8'))); l = []
    for i in range(len(p)):
        ov = Image.new('RGBA', (1920, 1080)); g = ImageDraw.Draw(ov); g.text((90, 940), f'{k} new characters', font=E.B(54), fill=W); g.text((92, 1008), 'Drawn from scratch: models, pictures and the scripts that make them.', font=E.M(32), fill=S); l.append(('F', f'{R}/showcase/work/parade/{i}-%02d.png', 0, 62, 15, ov))
    return l
def cut():
    t = PUB + '/my-work/training-items/'; q = PUB + '/guides/pictures/'
    L = [film('ct1', 0, 105, 'Everything I built for Dragon Block C', 'A map, a city, a planet, characters, stories and tools. Free to download.'),
         still('c1', text([('Made by us for the mod', 84, W, 0), ('and now you can download it', 58, O, 10), ('Only our own work. Nothing from the original mod is in here.', 38, S, 50)]), 80), 'cue', mapzoom(120)]
    L += [film(s, a, 66, n, 'One of the places on the map', ('MAP', O)) for s, a, n in PLACES]
    L += [film('ct0', 60, 64, 'West City', '473,777 blocks. Streets, towers, houses, shops and parks.', ('BUILDINGS', T_)), film('ct2', 6, 80, 'West City', 'Walk through it: the towers and houses have rooms inside.', ('BUILDINGS', T_)), film('ct3', 0, 72, 'Capsule Corp', 'Right in the middle of the city.', ('BUILDINGS', T_))] + ([] if os.environ.get('NOHALL') else [film('ct4', *INSIDE, 'Capsule Corp from inside', 'Laboratory, gravity machine, healing tanks and bedrooms.', ('BUILDINGS', T_))])   # NOHALL=1: without the hall
    L += [film('bp0', 0, 100, "Beerus's planet", '1,349,456 blocks, built after the anime.', ('BUILDINGS', T_)), film('bp2', 0, 84, "Beerus's planet", 'The city and the planet also come as .schem building files.', ('BUILDINGS', T_)), film('bp3', 0, 84, "Beerus's planet", 'Training with Whis happens here.', ('BUILDINGS', T_))]
    L += parade()
    L += [still('c2', text([('Eight new story sagas', 84, W, 0), ('Super Hero, the movies, GT, Daima, The Missing Fights,', 42, S, 30), ('Moro, Granolah and Old Friends', 42, S, 6), ('Every mission and every line of text is in the folder "stories"', 38, O, 44)]), 105), 'cue']
    L += [still('items', grid([t + n for n in ('clean_sheets.png', 'dried_sardine.png', 'garden_shears.png', 'training_grips.png')], ['Clean Sheets', 'Dried Sardine', 'Garden Shears', 'Training Grips'], 4, (320, 320), 'Training items', 'Pictures for the training games on Beerus\'s planet'), 80)]
    L += [still('pad1', Image.open(q + 'xbox-1-buttons.png'), 85), still('pad2', Image.open(q + 'ps-1-buttons.png'), 65), still('pad3', Image.open(q + 'switch-1-buttons.png'), 65)]
    L += [still('c3', text([('Fighter Pad', 84, W, 0), ('My controller mod for Minecraft Java', 48, O, 10), ('Xbox, PlayStation and Switch controllers. You may use and change it freely (MIT).', 36, S, 44)]), 95), 'cue']
    L += [still('c4', text([('Code and tools', 84, W, 0), ('Ki clashes, fusion and training, the ray gun, menus for controllers,', 40, S, 34), ('the scripts that draw the map, the city and the characters,', 40, S, 6), ('and the tool that turns a Java world into a Bedrock world', 40, S, 6)]), 115), 'cue']
    L += [still('c5', text([('How to get it', 84, W, 0), ('1.  Open  github.com/RashestLynx/DragonBlockCPublic', 46, O, 46), ('2.  Press the green "Code" button, then "Download ZIP"', 46, W, 16), ('3.  Open the folder  my-work  and read  README', 46, W, 16)]), 170), 'cue']
    return L + [still('end', text([('github.com/RashestLynx/DragonBlockCPublic', 60, O, 0), ('The mod itself is not in there.', 40, W, 44), ('Dragon Block C is made by JinRyuu and JinGames: jingames.net', 40, W, 8), ('Unofficial fan project. Dragon Ball belongs to its owners.', 34, S, 40)]), 150), 'cue']
PLACES = [('ld0', 20, 'Mount Paozu'), ('ld1', 20, 'Yunzabit Heights'), ('ld2', 20, 'The Wasteland'), ('ld3', 20, 'Diablo Desert'), ('ld4', 20, 'The Jungle')]; INSIDE = (0, 84)
def main():
    at, parts, cues, i = 0, [], [], 0
    for e in cut():
        if e == 'cue': cues.append((at - last, 'card')); continue
        out = f'{TMP}/s{i:02d}.mp4'; i += 1
        if e[0] == 'F':
            _, src, a, n, fps, ov = e; have = len(glob.glob(src.split('%')[0] + '*.png')) - a; assert have > 5, src; cmd = ['-framerate', str(fps), '-start_number', str(a), '-i', src]; f = f'[0:v]fps=30,tpad=stop_mode=clone:stop=300,scale={SZ[0]}:{SZ[1]},setsar=1'
            if ov: p = f'{TMP}/o{i:02d}.png'; ov.resize(SZ).save(p); cmd += ['-i', p]; f += '[v];[v][1:v]overlay=format=auto'
        else: _, src, n = e; cmd = ['-loop', '1', '-framerate', '30', '-i', src]; f = f'[0:v]scale={SZ[0]}:{SZ[1]},setsar=1,fade=in:0:8,fade=out:{n - 7}:7'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', *cmd, '-filter_complex', f, '-frames:v', str(n), *ENC, out], check=True); print(f'{at // 1800}:{at // 30 % 60:02d}', os.path.basename(src) if e[0] == 'I' else src[-34:], n); parts.append(out); at += n; last = n
    open(f'{TMP}/list.txt', 'w').write(''.join(f"file '{p}'\n" for p in parts)); E.sound(at / 30, cues); name = f"{R}/showcase/My-shareable-work{'-preview' if SMALL else ''}.mp4"
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{TMP}/list.txt', '-i', f'{E.T}/sound.wav', '-c:v', 'copy', '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-movflags', '+faststart', '-shortest', name], check=True); print(name, round(at / 30), 's', os.path.getsize(name) >> 20, 'MB')
if __name__ == '__main__': main()

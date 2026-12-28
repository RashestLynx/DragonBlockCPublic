"""Cuts the phone-format shorts from showcase/tall. python shorts.py [name ...]"""
import os, sys, glob, subprocess
src = open(os.path.dirname(os.path.abspath(__file__)) + '/edit.py', encoding='utf-8').read(); __file__ = os.path.abspath(__file__)
exec(src[:src.index('def caption(')]); exec(src[src.index('def sound('):src.index("if __name__")])
FILM = f'{R}/showcase/tall'; OUT = f'{R}/showcase/shorts'; os.makedirs(OUT, exist_ok=True); YEL = (255, 221, 64); BASE = T; OLDSND = SND
EXTRA = {'bp0': ('fly', .7), 'bp1': ('swoop', .7), 'bp3': ('swoop', .7), 'bp2': ('swoop', .7), 'bp4': ('aura_god', .6), 'form0': ('ascend_saiyan', .8), 'form1': ('ascend_saiyan', .8), 'form2': ('ascend_saiyan', .8), 'form3': ('ascend_saiyan', .8), 'form4': ('aura_god', .8), 'form5': ('aura_god', .8), 'kaio0': ('kaioken', .9), 'kaio1': ('kaioken', .9), 'kaio2': ('kaioken_blue', .9), 'fused': ('ascend_saiyan', .8), 'shenron': ('shenron_call', .9), 'fly': ('fly', .9)}
NEWFILM = sorted(glob.glob(f'{R}/dbc-port/build/run/gt-films*/film'))   # vertical films of 2026-12-27 on: gt-films<name>
def home(s): return next((d for d in NEWFILM if os.path.isdir(f'{d}/{s}')), FILM)
n = lambda s: len(glob.glob(f'{home(s)}/{s}/*.png'))
ATK = {0: 'Kamehameha', 1: 'Ki Blast'}
try:   # the attacks' names, from the same tables the written guide uses
    import importlib.util; os.makedirs(f'{R}/guides/out/x', exist_ok=True); sys.path.insert(0, f'{R}/guides'); q = sys.argv; sys.argv = ['x', f'{R}/guides/out']; sp = importlib.util.spec_from_file_location('g', f'{R}/guides/make_guides.py'); G = importlib.util.module_from_spec(sp); sp.loader.exec_module(G); sys.argv = q
except Exception as e: G = None; print('no guide', e)
# name: hook lines, then scenes (scene, first frame, last frame or None, caption lines by time)
SHORTS = {
 '01 Kamehameha': (['A REAL', 'KAMEHAMEHA', 'IN MINECRAFT'], [('wave', 12, 122, ['Hold it to charge...', '...then let go!']), ('wave2', 14, 132, ['Now aim at Cell...', 'HAAAA!'])]),
 '02 Super Saiyan forms': (['6 SUPER SAIYAN', 'FORMS', 'IN MINECRAFT'], [(f'form{i}', 0, None, [x]) for i, x in enumerate(['Super Saiyan', 'Super Saiyan 2', 'Super Saiyan 3', 'Super Saiyan 4', 'Super Saiyan God', 'Super Saiyan Blue'])]),
 '03 Kaioken': (['KAIOKEN ON TOP', 'OF SUPER SAIYAN', 'BLUE'], [('kaio0', 0, None, ['Kaioken']), ('kaio1', 0, None, ['Super Saiyan + Kaioken']), ('kaio2', 0, None, ['Blue + Kaioken', 'But it drains your body'])]),
 '04 Fusion': (['THE FUSION', 'DANCE WORKS', 'IN MINECRAFT'], [('fuse', 0, None, ['Do the dance with Goku...', 'FU... SION... HA!']), ('fused', 0, None, ['...and become one fighter', 'It lasts 30 minutes'])]),
 '05 King Kais planet': (["I BUILT", "KING KAI'S PLANET", 'IN MINECRAFT'], [('king_kai', 0, None, ['120 blocks wide']), ('king_kai2', 0, 50, ['10 times the gravity']), ('king_kai2', 100, None, ['Learn Kaioken here'])]),
 '06 Shenron': (['SUMMONING SHENRON', 'IN MINECRAFT'], [('shenron', 0, None, ['Find all 7 Dragon Balls...', '...and make a wish', 'What would you wish for?'])]),
 '07 Whis and Beerus': (['TRAIN WITH WHIS', 'IN MINECRAFT'], [('gods1', 0, None, ['Beerus comes to test you']), ('gods0', 0, None, ['Whis trains you', 'Unlock God and Blue']), ('gods2', 0, None, ['Then face Golden Frieza'])]),
 '08 Places': (['DRAGON BALL Z', 'PLACES IN', 'MINECRAFT'], [('goku_house', 0, None, ["Goku's House"]), ('kame_house', 0, None, ['Kame House']), ('guru_house', 0, None, ["Guru's House on Namek"]), ('frieza_ship', 0, None, ["Frieza's Ship"]), ('lookout', 0, None, ["Kami's Lookout"])]),
 '09 Flying': (['FLY LIKE GOKU', 'IN MINECRAFT'], [('fly', 0, None, ['Flying costs Ki', 'Hold sprint to dash', 'No Elytra needed'])]),
 '11 Beerus planet': (["BEERUS'S PLANET", 'IN MINECRAFT'], [('bp0', 0, None, ['300 blocks wide']), ('bp1', 0, None, ['The tree is one solid piece']), ('bp3', 35, None, ["Beerus's palace"]), ('bp2', 0, None, ['Even the bottom is built']), ('bp4', 0, None, ['Whis trains you here'])]),
 '12 Super Hero forms': (['GOHAN BEAST AND', 'ORANGE PICCOLO', 'IN MINECRAFT'], [('beast0', 0, None, ['Hold to transform...', 'GOHAN BEAST!']), ('beast1', 0, None, ['Just like in Super Hero']), ('orange0', 0, None, ['Now Piccolo...', 'ORANGE PICCOLO!']), ('orange1', 0, None, ['Which one is stronger?'])]),
 '13 Cell Max': (['CELL MAX', 'IN MINECRAFT'], [('max0', 8, None, ['He is HUGE']), ('max1', 0, None, ['Watch out for his beam!']), ('max2', 0, 100, ['Special Beam Cannon...', '...as Gohan Beast!'])]),
 '14 Ultra Instinct': (['ULTRA INSTINCT', 'IN MINECRAFT'], [('instinct0', 0, None, ['Omen']), ('instinct1', 0, None, ['Sign']), ('instinct2', 0, None, ['Mastered Ultra Instinct']), ('instinct3', 0, None, ['It only wakes up...', '...when you are almost beaten'])]),
 '15 New super attacks': (['8 NEW', 'SUPER ATTACKS', 'IN MINECRAFT'], [(f'super{k}', 22, 94, [x]) for k, x in ((22, 'Death Beam'), (24, 'Tri-Beam'), (25, 'Solar Flare'), (27, 'Hellzone Grenade'), (28, 'Dragon Fist'), (29, 'Final Kamehameha'), (30, 'Stardust Breaker'), (31, 'Sphere of Destruction'))]),
 '16 Giants': (['WHO IS THE BIGGEST?'], [(f'big{i}', 12, None, [x]) for i, x in enumerate(['Lord Slug', 'Great Ape Vegeta', 'Golden Great Ape Baby', 'Janemba', 'Hirudegarn', 'Cell Max'])]),
 '17 Frieza forms': (["FRIEZA'S FORMS", 'IN MINECRAFT'], [(f'ice{i}', 6, None, [x]) for i, x in ((0, 'First form'), (1, 'Second form'), (2, 'Third form'), (3, 'Final form'), (5, 'Full power'), (6, 'Mecha Frieza'), (7, 'Golden Frieza'))]),
 '18 Controller': (['DRAGON BLOCK C', 'WITH A CONTROLLER'], [('pad0', 0, None, ['Move and look']), ('pad1', 0, None, ['Hold RT, then A: KAMEHAMEHA']), ('pad2', 0, None, ['Hold LT, then Y: transform']), ('pad3', 0, None, ['Jump twice to fly', 'LB to boost']), ('pad4', 0, None, ['Every menu works too'])]),
 # What came after the first 18: training, all attacks and skills, easier flying
 '19 Every super attack': (['EVERY SUPER', 'ATTACK IN', 'UNDER A MINUTE'], [(f'atk{i}', 1, min(53, n(f'atk{i}')) or 53, [x[0]]) for i, x in [*enumerate(G.table), *((i + 16, x) for i, x in enumerate(G.film))]]),
 '20 How to fly': (['CAN YOU FLY', 'IN DRAGON', 'BLOCK C?'], [('hf0', 0, 120, ['First raise your power']), ('hf1', 10, None, ['Now jump twice!']), ('hf2', 0, None, ['Jump = up, sneak = down']), ('hf3', 0, None, ['Sprint to go FAST']), ('hf4', 0, 45, ['No Ki? You fall!'])]),
 '21 Whis lessons': (["WHIS'S NEW", 'TRAINING', 'IN MINECRAFT'], [('deflect', 20, 200, ['Punch his ki back']), ('bed', 0, 150, ["Now make Beerus's bed..."]), ('sleeper', 0, None, ['...and do NOT wake him!']), ('lap', 0, None, ['Then run with heavy hands'])]),
 '22 Training games': (['3 WAYS TO', 'GET STRONGER', 'IN MINECRAFT'], [('boxing', 0, 240, ['Air Boxing: hit the right key']), ('focus', 0, 170, ['Concentration: take the good ki']), ('shadow', 0, 190, ['Fight your own shadow'])]),
 '23 Skills': (['8 DRAGON BALL', 'SKILLS', 'IN MINECRAFT'], [('sk1', 0, None, ['Super jump']), ('sk2', 0, 24, ['Dash']), ('sk6', 0, 46, ['Lock on']), ('sk17', 0, None, ['Instant Transmission']), ('sk7', 0, None, ['Meditation fills your Ki']), ('sk15a', 0, None, ['Ki blade']), ('sk15b', 0, None, ['Ki scythe']), ('skform0', 0, None, ['Mystic form'])]),
 '10 Name them all': (['HOW MANY', 'CAN YOU NAME?'], [('cast', 12, 235, ['Dragon Ball fighters in Minecraft', 'Write your number in the comments!'])]),
}
def text(g, y, t, size, col, st): 
    f = B(size)
    while g.textlength(t, font=f) > 900: size -= 2; f = B(size)
    g.text((540, y), t, font=f, fill=col, anchor='mm', stroke_width=st, stroke_fill=(12, 14, 24))
def overlay(hook, cap, low=0):
    im = Image.new('RGBA', (1080, 1920)); g = ImageDraw.Draw(im); y = 215 if not low else 150
    for i, l in enumerate(hook): text(g, y, l, 104, YEL if i == len(hook) // 2 else WHITE, 11); y += 118
    if cap: text(g, 1395 if not low else 385, cap, 68 if not low else 62, WHITE, 9)
    text(g, 1478 if not low else 1876, 'Original mod: Dragon Block C by JinGames', 32, SOFT, 5); return im
ZOOM = {'boxing': 756, 'focus': 936}   # the mini-games, closer for a phone
def cut(name):
    global T, SND
    SND = f'{R}/showcase/sfx' if int(name[:2]) > 10 else OLDSND   # from 11 on only our own sound effects
    hook, sc = SHORTS[name]; T = f'{BASE}/s{name[:2]}'; os.makedirs(T, exist_ok=True); at, parts, cues = 0, [], []
    total = sum((b or n(s)) - a for s, a, b, _ in sc); rate = int(min(9000, 8.5e6 * 8 / 1000 / (total / 30) - 170))
    for i, (s, a, b, caps) in enumerate(sc):
        ln = (b or n(s)) - a; k = len(caps); inp, fc, last = [], [], '0:v'
        split = 66 * 1.5 - a if s == 'wave' else 66 * 1.5 - a if s == 'wave2' else 103 if s == 'fuse' else 62 if s in ('beast0', 'orange0') else 60 if s in ('max2', 'instinct3') else 51 if s == 'pad3' else None   # words change when the beam leaves, or at the finger touch
        edge = [0, split, ln] if split and k == 2 else [ln * j / k for j in range(k + 1)]
        for j, c in enumerate(caps):
            overlay(hook, c, s.startswith('pad')).save(f'{T}/{i}_{j}.png'); inp += ['-i', f'{T}/{i}_{j}.png']; (fc.append(f"[0:v]crop={ZOOM[s]}:{ZOOM[s] * 16 // 9}:{(1080 - ZOOM[s]) // 2}:{int(960 - ZOOM[s] * 8 / 9)},scale=1080:1920:flags=neighbor[z]"), last := 'z') if s in ZOOM and j == 0 else None; fc.append(f"[{last}][{j+1}:v]overlay=0:0:enable='between(n,{int(edge[j])},{int(edge[j+1])-1})'[v{j}]"); last = f'v{j}'
        out = f'{T}/{i}.mp4'; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '30', '-start_number', str(a), '-i', f'{home(s)}/{s}/%05d.png', *inp, '-filter_complex', ';'.join(fc), '-map', f'[{last}]', '-frames:v', str(ln), '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-maxrate', f'{rate}k', '-bufsize', f'{rate}k', '-pix_fmt', 'yuv420p', '-r', '30', '-threads', '4', out], check=True)
        if s in EXTRA: cues.append((at, 'dbcport:' + EXTRA[s][0], EXTRA[s][1], 1.0))
        elif i: cues.append((at, 'card'))
        for f in glob.glob(f'{home(s)}/sounds-*.tsv'):
            for l in open(f):
                q = l.rstrip('\n').split('\t')
                if q[0] == s and a <= int(q[1]) * 1.5 < a + ln: cues.append((at + int(q[1]) * 1.5 - a, q[2], float(q[3]), float(q[4])))
        parts.append(out); at += ln
    open(f'{T}/list.txt', 'w').write(''.join(f"file '{p}'\n" for p in parts)); sound(at / 30, cues); o = f'{OUT}/{name}.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{T}/list.txt', '-i', f'{T}/sound.wav', '-c:v', 'copy', '-af', 'loudnorm=I=-15:TP=-1.5:LRA=11', '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-movflags', '+faststart', '-shortest', o], check=True)
    print(name, round(at / 30, 1), 's', round(os.path.getsize(o) / 1e6, 1), 'MB', len([c for c in cues if len(c) > 2]), 'sounds', flush=True)
for k in SHORTS:
    if len(sys.argv) < 2 or k[:2] in sys.argv[1:]: cut(k)

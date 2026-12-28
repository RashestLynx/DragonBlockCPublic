"""Cuts the four how-to videos from the filmed scenes (parts film8, film9, film7 and film1). python howto.py fly|attacks|skills|pad [preview]
Only our own sound effects (showcase/sfx) are used."""
import sys, os, glob, subprocess, re
sys.argv, ARGS = sys.argv[:1], sys.argv[1:]
import edit as E
from PIL import Image, ImageDraw
R = E.R; E.SND = f'{R}/showcase/sfx'; E.FILM = sorted(glob.glob(f'{R}/dbc-port/build/run/gt-film*/film') + glob.glob(f'{R}/dbc-test/build/run/gt-film*/film')) + [f'{R}/showcase/film']
sys.path.insert(0, f'{R}/guides'); os.makedirs(f'{R}/guides/out/x', exist_ok=True); import importlib.util
a = sys.argv; sys.argv = ['x', f'{R}/guides/out']; spec = importlib.util.spec_from_file_location('g', f'{R}/guides/make_guides.py'); G = importlib.util.module_from_spec(spec); spec.loader.exec_module(G); import pictures as P; sys.argv = a
O, T, W, S = E.ORANGE, E.TEAL, E.WHITE, E.SOFT; B, M = E.B, E.M
OUT = f'{R}/showcase/howto'; os.makedirs(OUT, exist_ok=True)
def wrap(g, t, f, w):
    r, l = [], ''
    for q in t.split():
        if g.textlength((l + ' ' + q).strip(), font=f) > w: r.append(l); l = q
        else: l = (l + ' ' + q).strip()
    return r + [l]
def overlay(title, sub, keys=(), badge=None):
    im = E.caption(badge, title, None); g = ImageDraw.Draw(im); y0 = 880
    im = Image.new('RGBA', (1920, 1080)); g = ImageDraw.Draw(im); lines = wrap(g, sub, M(36), 1700) if sub else []; top = 1080 - 150 - 48 * len(lines) - (50 if badge else 0)
    sh = Image.new('L', (1, 1080)); [sh.putpixel((0, y), int(max(0, min(1, (y - top + 120) / 220)) * 215)) for y in range(1080)]; im.paste((6, 9, 16, 255), (0, 0, 1920, 1080), sh.resize((1920, 1080))); g = ImageDraw.Draw(im); y = top
    if badge: w = g.textlength(badge[0], font=B(26)); g.rounded_rectangle((90, y, 126 + w, y + 42), 8, fill=badge[1]); g.text((108, y + 21), badge[0], font=B(26), fill=(8, 10, 16), anchor='lm'); y += 50
    g.text((88, y), title, font=B(62), fill=W); y += 82
    for l in lines: g.text((90, y), l, font=M(36), fill=S); y += 48
    if keys:
        f = B(32); w = max(g.textlength(v, font=f) for _, v in keys) + 250; x = 1920 - 60 - w; h = 58 * len(keys) + 24; g.rounded_rectangle((x, 50, 1860, 50 + h), 16, fill=(10, 15, 28, 225), outline=(*O, 255), width=3)
        for i, (k, v) in enumerate(keys): g.text((x + 24, 50 + 41 + 58 * i), k, font=M(28), fill=S, anchor='lm'); g.text((x + 215, 50 + 41 + 58 * i), v, font=f, fill=W, anchor='lm')
        assert w < 1300, keys
    return im
def shot(s, title, sub, keys=(), badge=None, a=0, n=None): return ('S', s, a, n, overlay(title, sub, keys, badge))
def card(bg, n, lines): return ('C', bg, n, lines)
END = lambda: card(None, 135, [('Written guides and my controller setup', 58, W, 0), ('github.com/RashestLynx/DragonBlockCPublic', 48, O, 14), ('Original mod: Dragon Block C by JinRyuu and JinGames (jingames.net)', 36, S, 46), ('Unofficial. This is my private version, it is not a download.', 36, S, 4)])
def fly():
    return [shot('hf3', 'How to fly in Dragon Block C', 'What you need, and which buttons', n=100),
     card('hf1', 150, [('YOU NEED', 46, O, 0), ('1.  Your character', 60, W, 10), ('2.  The Fly skill, level 1 or more', 60, W, 6), ('3.  Some Ki', 60, W, 6), ('4.  Power release above 0%', 60, W, 6)]),
     shot('hf0', '1.  Raise your power', 'Watch "Release" at the top left. 20% or more is good. At 0% you crawl.', [('Keyboard', 'hold C'), ('Xbox', 'hold LT + RB'), ('PlayStation', 'hold L2 + R1'), ('Bedrock', 'hold the Power item')]),
     shot('hf1', '2.  Take off', 'Do the same again to land.', [('My version', 'R, or Space twice'), ('Original mod', 'F'), ('Controller', 'jump button twice'), ('Bedrock', 'jump twice')]),
     shot('hf2', '3.  Up and down', 'Let go of both and you stay where you are.', [('Up', 'jump'), ('Down', 'sneak')]),
     shot('hf3', '4.  Go fast', 'Fast flight uses more Ki.', [('Keyboard', 'W + Ctrl'), ('Xbox', 'hold LB'), ('PlayStation', 'hold L1')]),
     shot('hf4', 'Out of Ki? You fall', 'Rest and let the blue bar fill, or eat a Senzu Bean.', n=24),
     card('hf0', 200, [('IT DOES NOT WORK?', 46, O, 0), ('Release at 0%:  raise your power first', 48, W, 14), ('No Ki:  wait, or eat a Senzu Bean', 48, W, 8), ('No Fly skill:  learn it from Kami, Korin or Roshi', 48, W, 8), ('Wrong key:  look in Options, Controls', 48, W, 8)]), END()]
def attacks():
    r = [shot('atk29', 'Every super attack', 'How to get it, and how to use it', n=100),
     card('atk0', 230, [('ALL OF THEM WORK THE SAME WAY', 44, O, 0), ('Raise your power to 5% or more', 52, W, 12), ('Hold to charge, let go to fire', 52, W, 8), ('Keyboard:  Y chooses, hold X', 42, S, 26), ('Controller:  hold RT, then hold a face button', 42, S, 4), ('Bedrock:  hold "use" with the attack in your hand', 42, S, 4)])]
    al = list(enumerate(G.table)) + [(i + 16, t) for i, t in enumerate(G.film)]
    for i, t in al:
        if i == 0: r.append(card('atk0', 66, [('PART 1', 46, O, 0), ('From the original mod', 84, W, 6)]))
        if i == 16: r.append(card('atk16', 66, [('PART 2', 46, T, 0), ('Added in my version', 84, W, 6)]))
        how = G.how(i, t).replace('Story: ', '').replace('Dragon Ball Super: ', '').replace('Dragon Ball Z: ', ''); r.append(shot(f'atk{i}', t[0], how + '. ' + G.TIP[t[0]], [('Full charge', 'none' if i == 1 else G.sec(G.CAST[t[2]])), ('Strength', f'{t[4]}%')], E.OLD if i < 12 else E.NEW))
    return r + [END()]
SK = {1: 'sk1', 2: 'sk2', 3: 'hf3', 6: 'sk6', 7: 'sk7', 8: 'kaio1', 0: 'fuse', 9: 'form5', 10: 'skform0', 15: 'sk15a', 12: 'sk15b', 16: 'skform2', 17: 'sk17', 18: 'skform1', 5: 'hf0'}
def skills():
    r = [shot('sk17', 'Every skill', 'What it does, how to use it, who teaches it'), card('skform0', 210, [('HOW TO LEARN A SKILL', 46, O, 0), ('1.  Earn TP: fight, train, do missions', 52, W, 12), ('2.  Talk to a master', 52, W, 8), ('3.  Buy it. Each level costs more', 52, W, 8), ('4.  No room? Raise Mind on the character sheet', 52, W, 8)]), shot('skmenu', 'Your skills', 'Keyboard: N.  Controller: View, then Attacks & skills.  Bedrock: Skills in the menu.')]
    clean = lambda x: re.sub(r'\*\*|\*', '', x)
    order = [3, 1, 2, 5, 6, 7, 17, 8, 0, 15, 12, 10, 9, 18, 16]
    for i in order:
        k, c, b, t = G.USE[i]; w = [G.WHO[q][0] for q, l, _, h in G.M if i in l]; t = clean(re.sub(r'See \[.*', '', t)).replace('In my version Whis gives', 'Whis gives'); pay = {9: "Whis's training", 16: '50000 TP'}.get(i, f'{G.P[i]} TP'); short = {0: 'press [ next to a partner', 2: 'Ctrl. Dodge: Left Alt + A, S, D', 7: 'hold Shift, stand still', 5: 'hold C', 6: 'look. Lock on: `', 10: 'J for the path, hold G', 18: 'J for the path, hold G', 16: 'J for the path, then fight', 15: 'M changes the weapon', 12: 'always on', 3: 'R, or Space twice', 1: 'hold Space', 17: 'look, press I'}.get(i, clean(k)); pad = {2: 'LB. Dodge: RB + stick', 7: 'press the left stick', 10: 'LT + D-pad up, LT + Y', 18: 'LT + D-pad up, LT + Y', 6: 'press the right stick', 12: 'always on'}.get(i, clean(c))
        r.append(shot(SK[i], G.N[i], ' '.join(t.split('. ')[:2]).strip() if False else '. '.join(t.strip().split('. ')[:2]).rstrip('. ') + '. ' + 'Teachers: ' + ', '.join(w[:5]) + '.', [('Keyboard', short), ('Controller', pad), ('Level 1', pay)], n=130))
    r.append(card('sk6', 230, [('ALWAYS ON', 46, O, 0), ('Endurance:  3% less damage per level', 46, W, 12), ('Ki Protection:  Ki softens every hit', 46, W, 8), ('Ki Boost:  1% more Ki per level', 46, W, 8), ('Defense Penetration:  punches ignore defence of players', 46, W, 8)]))
    return r + [END()]
def pad():
    pic = lambda st, i, n: ('P', P.pad(st, P.JAVA[i][1] % P.N[st], P.JAVA[i][2] % P.N[st], P.JAVA[i][3], P.JAVA[i][4]), n)
    return [shot('pad1', 'Dragon Block C on a controller', 'Xbox, PlayStation and Switch', n=100), card('pad0', 170, [('MY VERSION: NOTHING TO SET UP', 46, O, 0), ('Plug it in or pair it, then press a button', 56, W, 12), ('The game shows the names of your own buttons', 44, S, 16)]),
     pic('xbox', 0, 240), shot('pad0', 'Walk and look', 'Left stick and right stick'), shot('pad3', 'Jump twice to fly', 'Then hold the shoulder button to go fast', [('Xbox', 'A twice, LB'), ('PlayStation', 'cross twice, L1'), ('Switch', 'B twice, L')]),
     pic('ps', 1, 240), shot('pad2', 'Transform', 'Hold the left trigger, then hold the top button', [('Xbox', 'LT + Y'), ('PlayStation', 'L2 + triangle'), ('Switch', 'ZL + X')]),
     pic('switch', 2, 240), shot('pad1', 'Super Attacks', 'Hold the right trigger, hold a button to charge, let go to fire', [('Xbox', 'RT + A'), ('PlayStation', 'R2 + cross'), ('Switch', 'ZR + B')]), shot('pad4', 'The menu', 'Press View on Xbox, Create on PlayStation, minus on Switch. Every page of the mod is here, with a pointer and a keyboard.'),
     card('pad0', 200, [('WANT THIS LAYOUT WITH OTHER MODS?', 44, O, 0), ('Fighter Pad, my own small mod', 60, W, 12), ('Free and open, for Minecraft 26.4.1 with Fabric', 42, S, 14), ('github.com/RashestLynx/DragonBlockCPublic', 46, W, 24)]), END()]
LOOP = {'skform1': 35}   # scenes whose aura ends early: only these first frames, forwards and backwards
def main():
    what = ARGS[0]; small = 'preview' in ARGS; L = globals()[what](); at, parts, cues = 0, [], []; tmp = f'{R}/showcase/work'; enc = ['-c:v', 'libx264', '-preset', 'veryfast' if small else 'medium', '-crf', '26' if small else '22', '-pix_fmt', 'yuv420p', '-r', '30', '-threads', '4']; size = ',scale=960:540' if small else ''
    for i, e in enumerate(L):
        out, png = f'{tmp}/{what}{i:02d}.mp4', f'{tmp}/{what}{i:02d}.png'
        if e[0] == 'S':
            _, s, a, n, ov = e; n = min(LOOP.get(s, n or 9999), E.frames(s) - a); real = n; n = max(n, dict(fly=165, attacks=140, skills=170, pad=130)[what]) if i else n; ov.save(png); d = E.d(s); move = f'trim=end_frame={real},split[x][y];[y]reverse[z];[x][z]concat=n=2,loop=-1:{2 * real}' if s in LOOP else f'trim=end_frame={real},tpad=stop_mode=clone:stop=600'; cmd = ['-framerate', '30', '-start_number', str(a), '-i', f'{d}/%05d.png', '-loop', '1', '-framerate', '30', '-i', png, '-filter_complex', f'[1]format=rgba,fade=in:3:8:alpha=1[c];[0]{move}[v];[v][c]overlay=0:0:shortest=1{size}']
            for f in glob.glob(os.path.dirname(d) + '/sounds-*.tsv'):
                for l in open(f):
                    q = l.rstrip('\n').split('\t')
                    if q[0] == s and a <= int(q[1]) * 1.5 < a + real: cues.append((at + int(q[1]) * 1.5 - a, q[2], float(q[3]), float(q[4])))
        else:
            if e[0] == 'P': n = e[2]; e[1].save(png)
            else: n = e[2]; bg = e[1] or L[0][1]; E.card((bg, min(20, E.frames(bg) - 1)), e[3], None).save(png)
            cues.append((at, 'card')); cmd = ['-loop', '1', '-framerate', '30', '-i', png, '-vf', f'fade=in:0:8,fade=out:{n-7}:7{size}']
        subprocess.run(['ffmpeg', '-v', 'error', '-y', *cmd, '-frames:v', str(n), *enc, out], check=True); print(f'{at // 1800}:{at // 30 % 60:02d}', e[1] if e[0] == 'S' else e[0]); parts.append(out); at += n
    open(f'{tmp}/{what}.txt', 'w').write(''.join(f"file '{p}'\n" for p in parts)); E.sound(at / 30, cues); name = f"{OUT}/{dict(fly='How-to-fly', attacks='Every-super-attack', skills='Every-skill', pad='Controller-setup')[what]}{'-preview' if small else ''}.mp4"
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{tmp}/{what}.txt', '-i', f'{tmp}/sound.wav', '-c:v', 'copy', '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-movflags', '+faststart', '-shortest', name], check=True); print(name, round(at / 30), 's', os.path.getsize(name) >> 20, 'MB')
if __name__ == '__main__': main()

"""Cuts the showcase from the filmed scenes. python edit.py [preview]"""
import subprocess, sys, os, glob, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\', '/')
FILM = [f'{R}/showcase/film']
SND = f'{R}/dbc-port/src/main/resources/assets/dbcport/sounds'; T = f'{R}/showcase/work'; os.makedirs(T, exist_ok=True)
FONTS = glob.glob(os.path.expanduser('~/.claude/plugins/cache/universal-modder/universal-modder/*/um/fonts'))[0]
B = lambda s: ImageFont.truetype(f'{FONTS}/SpaceGrotesk-Bold.ttf', s); M = lambda s: ImageFont.truetype(f'{FONTS}/SpaceGrotesk-Medium.ttf', s)
ORANGE, TEAL, WHITE, SOFT = (255, 138, 31), (40, 214, 214), (255, 255, 255), (214, 222, 232)
OLD, NEW = ('FROM THE ORIGINAL MOD', ORANGE), ('ADDED IN MY VERSION', TEAL)
def d(s):
    for f in FILM:
        if os.path.isdir(f'{f}/{s}'): return f'{f}/{s}'
    raise SystemExit('missing scene ' + s)
def frames(s): return len(glob.glob(d(s) + '/*.png'))

def caption(badge, title, sub):
    im = Image.new('RGBA', (1920, 1080)); g = ImageDraw.Draw(im); y0 = 1080 - (250 if sub else 200)
    shade = Image.new('L', (1, 1080)); [shade.putpixel((0, y), int(max(0, min(1, (y - y0 + 130) / 260)) * 205)) for y in range(1080)]
    im.paste((6, 9, 16, 255), (0, 0, 1920, 1080), shade.resize((1920, 1080))); g = ImageDraw.Draw(im); y = y0
    if badge: w = g.textlength(badge[0], font=B(26)); g.rounded_rectangle((90, y, 90 + w + 36, y + 44), 8, fill=badge[1]); g.text((108, y + 22), badge[0], font=B(26), fill=(8, 10, 16), anchor='lm')
    g.text((88, y + 58), title, font=B(62), fill=WHITE)
    if sub: g.text((90, y + 138), sub, font=M(36), fill=SOFT)
    assert g.textlength(title, font=B(62)) < 1740 and (not sub or g.textlength(sub, font=M(36)) < 1740), title
    return im
def card(bg, lines, accent):
    s, n = bg; im = Image.open(f'{d(s)}/{n:05d}.png').convert('RGB').filter(ImageFilter.GaussianBlur(26)); im = ImageEnhance.Brightness(im).enhance(0.30); g = ImageDraw.Draw(im)
    h = sum(l[1] * 1.34 + l[3] for l in lines); y = (1080 - h) / 2
    for text, size, col, gap in lines:
        y += gap; f = (B if size > 44 or col != SOFT else M)(size); assert g.textlength(text, font=f) < 1760, text; g.text((960, y), text, font=f, fill=col, anchor='ma'); y += size * 1.34
    return im
# scene, first frame, frames, badge, title, line below
S = [
 ('wave', 14, 110, None, 'Dragon Block C on the newest Minecraft', 'A showcase of my private version'),
 ('CARD', 105, ('lookout', 40), [('DRAGON BLOCK C', 118, WHITE, 0), ('on Minecraft 26.4.1', 62, ORANGE, 0), ('The original mod is by JinRyuu and JinGames_Ben (JinGames.net)', 38, SOFT, 46), ('This is an unofficial version, made for private use', 38, SOFT, 4)]),
 ('CARD', 66, ('goku_house', 40), [('PART 1', 46, ORANGE, 0), ('What comes from the original mod', 84, WHITE, 6)]),
 ('form0', 0, 46, OLD, 'Super Saiyan', 'Each form has its own hair, aura and strength'), ('form1', 0, 42, OLD, 'Super Saiyan 2', 'Each form has its own hair, aura and strength'), ('form2', 0, 42, OLD, 'Super Saiyan 3', 'Each form has its own hair, aura and strength'), ('form3', 0, 42, OLD, 'Super Saiyan 4', 'Each form has its own hair, aura and strength'), ('form4', 0, 42, OLD, 'Super Saiyan God', 'Each form has its own hair, aura and strength'), ('form5', 0, 46, OLD, 'Super Saiyan Blue', 'Each form has its own hair, aura and strength'),
 ('fly', 0, 96, OLD, 'Flying', 'Costs Ki, and you can dash'),
 ('goku_house', 0, 80, OLD, "Goku's House", None), ('kame_house', 0, 80, OLD, 'Kame House', None), ('guru_house', 0, 75, OLD, "Planet Namek: Guru's House", None), ('frieza_ship', 0, 75, OLD, "Planet Namek: Frieza's Ship", None), ('lookout', 0, 100, OLD, "Kami's Lookout", None),
 ('cast', 0, 144, OLD, 'Hundreds of characters and a long story', 'All 160 original story missions'),
 ('shenron', 0, 130, OLD, 'Dragon Balls and Shenron', 'Find all seven, then make a wish'),
 ('CARD', 66, ('king_kai', 40), [('PART 2', 46, TEAL, 0), ('What I added and changed', 84, WHITE, 6)]),
 ('wave', 6, 118, NEW, 'A new Kamehameha', 'Hands at the hip, a big glowing circle, then the beam'),
 ('kaio0', 0, 60, NEW, 'A new Kaioken aura', 'On top of every transformation, and it drains your body'), ('kaio1', 0, 60, NEW, 'Super Saiyan + Kaioken', 'On top of every transformation, and it drains your body'), ('kaio2', 0, 66, NEW, 'Super Saiyan Blue + Kaioken', 'On top of every transformation, and it drains your body'),
 ('gods1', 0, 75, NEW, 'Battle of Gods', 'Beerus comes to visit first'), ('gods0', 0, 75, NEW, 'Train with Whis', '5 tasks unlock God, 3 more unlock Blue'), ('gods2', 0, 75, NEW, 'Resurrection F', 'New missions with Golden Frieza'), ('story', 0, 100, NEW, '13 new story missions', 'Battle of Gods, Whis, Blue and Resurrection F'),
 ('fuse', 0, 135, NEW, 'Fusion works like in the anime and manga', 'Dance with a friend, or alone with Goku, Vegeta, Gohan, Trunks or Piccolo'), ('fused', 0, 84, NEW, 'Two fighters become one', 'The dance lasts 30 minutes, the Potara earrings an hour'),
 ('king_kai', 0, 105, NEW, "King Kai's planet is now a real planet", '120 blocks wide, with 10 times the gravity'), ('king_kai2', 0, 100, NEW, "King Kai's planet is now a real planet", 'He teaches you Kaioken here'),
 ('CARD', 135, ('fused', 30), [('ALSO NEW', 46, TEAL, 0), ('Rebuilt for Minecraft 26.4.1', 74, WHITE, 4), ('The original is for Minecraft 1.7.10', 38, SOFT, 0), ('A separate Bedrock version', 74, WHITE, 34), ('Tested on a Bedrock server, not filmed here', 38, SOFT, 0)]),
 ('CARD', 66, ('kame_house', 40), [('PART 3', 46, ORANGE, 0), ('What you need from JinGames', 84, WHITE, 6)]),
 ('CARD', 270, ('goku_house', 60), [('Get the original mod at dl.jingames.net', 64, ORANGE, 0), ('1.  Minecraft Forge 1.7.10-10.13.4.1558', 46, WHITE, 38), ('2.  JRMCore 1.3.51', 46, WHITE, 10), ('3.  JBRA Client 1.6.52', 46, WHITE, 10), ('4.  Dragon Block C 1.4.85', 46, WHITE, 10), ('You need all of them, and Minecraft 1.7.10.', 38, SOFT, 34), ('These files do not work on Minecraft 26.4.1.', 38, SOFT, 0), ('JinGames marks this build as "Stability Unconfirmed".', 38, SOFT, 0)]),
 ('CARD', 195, ('lookout', 60), [('My version is not a download', 74, WHITE, 0), ('JinGames allows videos of the mod,', 42, SOFT, 26), ('but not sharing a changed copy without written permission.', 42, SOFT, 0), ('My additions are only in my own version.', 42, SOFT, 22)]),
 ('CARD', 135, ('wave', 70), [('DRAGON BLOCK C', 104, WHITE, 0), ('by JinRyuu and JinGames_Ben', 50, ORANGE, 0), ('JinGames.net', 74, WHITE, 26), ('Unofficial fan project. Dragon Ball belongs to its owners.', 34, SOFT, 40)]),
]
# The mod's own sounds for scenes that were set up at once instead of played: scene -> sound, volume
EXTRA = {'form0': ('ascend_saiyan', .8), 'form1': ('ascend_saiyan', .8), 'form2': ('ascend_saiyan', .8), 'form3': ('ascend_saiyan', .8), 'form4': ('aura_god', .8), 'form5': ('aura_god', .8), 'kaio0': ('kaioken', .9), 'kaio1': ('kaioken', .9), 'kaio2': ('kaioken_blue', .9), 'fused': ('ascend_saiyan', .8), 'shenron': ('shenron_call', .9), 'fly': ('fly', .9)}
def main():
    small = 'preview' in sys.argv; enc = ['-c:v', 'libx264', '-preset', 'veryfast' if small else 'medium', '-crf', '24' if small else '21', '-pix_fmt', 'yuv420p', '-r', '30', '-threads', '4']; size = ',scale=960:540' if small else ''
    at, parts, cues = 0, [], []
    for i, e in enumerate(S):
        out = f'{T}/{i:02d}.mp4'; print(f'{at // 1800}:{at // 30 % 60:02d}', e[3][0][0] + ' ' + e[3][1][0] if e[0] == 'CARD' else e[4])
        if e[0] == 'CARD':
            n = e[1]; card(e[2], e[3], None).save(f'{T}/{i:02d}.png'); cmd = ['-loop', '1', '-framerate', '30', '-i', f'{T}/{i:02d}.png', '-vf', f"fade=in:0:9,fade=out:{n-7}:7{size}"]; cues.append((at, 'card'))
        else:
            s, a, n, badge, title, sub = e; assert a + n <= frames(s), (s, frames(s)); caption(badge, title, sub).save(f'{T}/{i:02d}.png'); same = i and S[i-1][0] != 'CARD' and S[i-1][3:] == e[3:] or i and e[0][:4] in ('form', 'kaio') and S[i-1][0][:4] == e[0][:4]
            fade = '' if same else 'fade=in:4:9:alpha=1,'
            pre = "[0]split[p][q];[p]crop=854:480:0:0,scale=1920:1080,boxblur=30:2,eq=brightness=-0.18[b];[q]crop=674:500:90:0,scale=1106:820:flags=neighbor[w];[b][w]overlay=407:0[v];" if s == 'story' else '[0]null[v];'
            cmd = ['-framerate', '30', '-start_number', str(a), '-i', f'{d(s)}/%05d.png', '-loop', '1', '-framerate', '30', '-i', f'{T}/{i:02d}.png', '-filter_complex', f"[1]format=rgba,{fade}null[c];{pre}[v][c]overlay=0:0:shortest=1{size}"]
            if s in EXTRA: cues.append((at, 'dbcport:' + EXTRA[s][0], EXTRA[s][1], 1.0))
            for f in glob.glob(os.path.dirname(d(s)) + '/sounds-*.tsv'):
                for l in open(f):
                    q = l.rstrip('\n').split('\t')
                    if q[0] == s and a <= int(q[1]) * 1.5 < a + n: cues.append((at + int(q[1]) * 1.5 - a, q[2], float(q[3]), float(q[4])))
        subprocess.run(['ffmpeg', '-v', 'error', '-y', *cmd, '-frames:v', str(n), *enc, out], check=True); parts.append(out); at += n
    open(f'{T}/list.txt', 'w').write(''.join(f"file '{p}'\n" for p in parts)); sound(at / 30, cues)
    name = f'{R}/showcase/' + ('preview.mp4' if small else 'DragonBlockC-showcase.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{T}/list.txt', '-i', f'{T}/sound.wav', '-c:v', 'copy', '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', '-shortest', name], check=True); print(name, at / 30, 's', len([c for c in cues if len(c) > 2]), 'sounds')
def sound(sec, cues):
    sr = 48000; mix = np.zeros((int(sec * sr) + sr * 12, 2), np.float32); cache = {}; rng = np.random.default_rng(4)
    def load(loc, pitch):
        k = (loc, round(pitch, 2))
        if k not in cache:
            ns, path = loc.split(':'); f = f'{SND}/{path}.ogg'
            cache[k] = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-af', f'aresample={sr},asetrate={int(sr * pitch)},aresample={sr}', '-ac', '2', '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2) if ns == 'dbcport' and os.path.exists(f) else None
        return cache[k]
    for c in cues:
        if len(c) == 4:
            x = load(c[1], c[3])
            if x is None: continue
            p = int(c[0] / 30 * sr); x = x[:len(mix) - p]; x = x * min(1, c[2]) * 0.8; tail = min(len(x), sr // 3); x = x.copy(); x[-tail:] *= np.linspace(1, 0, tail)[:, None]; mix[p:p + len(x)] += x
    # A quiet pulse of drums and a low note of our own, with a hit on every card
    t = np.arange(sr) / sr; drum = np.sin(2 * np.pi * (52 * t + 30 * (1 - np.exp(-t * 22)) / 22)) * np.exp(-t * 7); beat = 60 / 96; bed = np.zeros(len(mix), np.float32); roots = [55, 55, 65.41, 49]
    for k in range(int(sec / beat)):
        p = int(k * beat * sr)
        if k % 8 in (0, 3, 4, 6): bed[p:p + sr] += drum * (0.30 if k % 4 == 0 else 0.17)
    tt = np.arange(int(sec * sr)) / sr; bar = (tt / (beat * 16)).astype(int) % 4; f = np.array(roots)[bar]; ph = 2 * np.pi * np.cumsum(f) / sr; bed[:len(tt)] += (0.05 * np.sin(ph) + 0.03 * np.sin(2 * ph) + 0.018 * np.sin(3 * ph + np.sin(tt * 0.7))) * (0.7 + 0.3 * np.sin(2 * np.pi * tt / (beat * 16)))
    for c in cues:
        if c[1] == 'card': p = int(c[0] / 30 * sr); bed[p:p + sr] += drum * 0.5
    mix += bed[:, None]; mix = mix[:int(sec * sr)]; e = sr * 2; mix[-e:] *= np.linspace(1, 0, e)[:, None]; mix /= max(1, np.abs(mix).max())
    import wave
    w = wave.open(f'{T}/sound.wav', 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((mix * 32000).astype('<i2').tobytes()); w.close()
if __name__ == '__main__': main()

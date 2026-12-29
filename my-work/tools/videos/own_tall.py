"""Tall (1080x1920) shorts of the shareable work. python own_tall.py all|city|map
Same pictures as own.py: only our own work and our own drum bed. Words above the film: TikTok covers the bottom and the right side."""
import sys, os, glob, subprocess, json
WHAT = sys.argv[1]; sys.argv = ['own.py']
import own as N
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
H, E, B, M = N.H, N.E, N.E.B, N.E.M; W, O, T, S, BG = N.W, N.O, N.T_, N.S, N.BG
VY, VH, L0, R0 = 640, 900, 60, 1020; TMP = f'{N.R}/showcase/work/own-tall-{WHAT}'; os.makedirs(TMP, exist_ok=True)
COUNT = len(json.load(open(f'{N.PUB}/my-work/characters/models.json', encoding='utf8')))
def words(im, title, sub, badge):
    g = ImageDraw.Draw(im); tl = H.wrap(g, title, B(76), R0 - L0); sl = H.wrap(g, sub, M(42), R0 - L0); h = (60 if badge else 0) + 90 * len(tl) + 54 * len(sl); y = 150 + (VY - 180 - h) // 2; assert h < VY - 180, title
    if badge: w = g.textlength(badge[0], font=B(30)); g.rounded_rectangle((L0, y, L0 + 36 + w, y + 46), 8, fill=badge[1]); g.text((L0 + 18, y + 23), badge[0], font=B(30), fill=(8, 10, 16), anchor='lm'); y += 60
    for l in tl: g.text((L0 - 2, y), l, font=B(76), fill=W); y += 90
    for l in sl: g.text((L0, y), l, font=M(42), fill=S); y += 54
    g.text((L0, 1580), 'Unofficial. The mod Dragon Block C is by JinRyuu and JinGames', font=M(28), fill=S); return im
def film(s, a, n, title, sub, badge=None):
    src = s if '/' in s else N.where(s) + '/%05d.png'; f = Image.open(src % a).convert('RGB').crop((656, 0, 1264, 1080)).resize((1080, 1920)).filter(ImageFilter.GaussianBlur(40))
    return 'F', src, a, n, 30, words(ImageEnhance.Brightness(f).enhance(.28), title, sub, badge), '1296:1080:312:0'
def people(page, right): return 'F', f'{N.R}/showcase/work/parade/{page}-%02d.png', 0, 62, 15, words(Image.new('RGB', (1080, 1920), BG), f'{COUNT} new characters', 'Drawn from scratch. You get the models, the pictures and the scripts.', ('CHARACTERS', T)), f'1050:875:{792 if right else 90}:30'
def card(lines, n):
    im = Image.new('RGB', (1080, 1920), BG); g = ImageDraw.Draw(im); L = []
    for t, z, c, gap in lines:
        F = B if z >= 50 else M
        while ' ' not in t and g.textlength(t, font=F(z)) > 940: z -= 2
        for i, l in enumerate(H.wrap(g, t, F(z), 900)): L.append((l, F(z), c, z, gap if i == 0 else 4))
    y = (1750 - sum(z * 1.25 + q for *_, z, q in L)) / 2
    for l, f, c, z, q in L: y += q; g.text((540, y), l, font=f, fill=c, anchor='ma'); y += z * 1.25
    return 'I', im, n
def end(): return [card([('Get it for free', 84, W, 0), ('github.com/RashestLynx/DragonBlockCPublic', 60, O, 50), ('Green "Code" button, then "Download ZIP". Everything is in the folder my-work.', 46, W, 50), ('The mod itself is not in there. Dragon Block C is by JinRyuu and JinGames: jingames.net', 38, S, 70), ('Unofficial fan project', 34, S, 30)], 150), 'cue']
BU, MA = ('BUILDINGS', T), ('MAP', O)
def cut():
    if WHAT == 'map': return [film(f'{N.TMP}/map-tall/%05d.png', 0, 120, 'I made a whole Dragon Ball world', 'A Minecraft map, 46,080 blocks across.', MA)] + [film(s, a, 72, n, 'One of the places on the map', MA) for s, a, n in N.PLACES] + end()
    if WHAT == 'city': return [film('ct1', 0, 100, 'I built West City in Minecraft', 'With Capsule Corp in the middle.', BU), film('ct0', 60, 64, '473,777 blocks', 'Streets, towers, houses, shops and parks', BU), film('ct2', 6, 100, 'Walk through it', 'The towers and houses have rooms inside.', BU), film('ct3', 0, 72, 'Capsule Corp', 'You can go in.', BU), film('ct4', 0, 84, 'Inside', 'Laboratory, gravity machine, healing tanks and bedrooms', BU)] + end()
    return [film('ct1', 0, 90, 'Everything I built for Dragon Block C', 'Free to download'), film('ct0', 60, 60, 'West City', '473,777 blocks with rooms inside', BU), film('ld2', 20, 60, 'A whole world map', '46,080 blocks across', MA), film('bp3', 32, 66, "Beerus's planet", '1,349,456 blocks', BU), people(0, 0), people(2, 0), people(3, 1), people(4, 0), card([('Eight new story sagas', 84, W, 0), ('Super Hero, the movies, GT, Daima, The Missing Fights, Moro, Granolah and Old Friends', 46, S, 40)], 95), 'cue', card([('Fighter Pad', 84, W, 0), ('My controller mod for Minecraft Java', 52, O, 20), ('Xbox, PlayStation and Switch controllers', 42, S, 40)], 80), 'cue'] + end()
def main():
    if WHAT == 'map':
        m = Image.open(f'{N.PUB}/my-work/map/map.png').convert('RGB'); d = f'{N.TMP}/map-tall'; os.makedirs(d, exist_ok=True)
        for i in range(120): q = i / 119; w = m.width * (1 - .38 * q); h = w * 9 / 16; cx, cy = m.width * (.5 - .12 * q), m.height * (.5 - .02 * q); m.resize((1920, 1080), 2, box=(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)).save(f'{d}/{i:05d}.png', compress_level=1)
    at, last, parts, cues, i = 0, 0, [], [], 0; enc = ['-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p', '-r', '30', '-threads', '4']
    for e in cut():
        if e == 'cue': cues.append((at - last, 'card')); continue
        out, png = f'{TMP}/{i:02d}.mp4', f'{TMP}/{i:02d}.png'; i += 1
        if e[0] == 'F':
            _, src, a, n, fps, im, crop = e; im.save(png); have = len(glob.glob(src.split('%')[0] + '*.png')) - a; assert have > 5, src
            cmd = ['-loop', '1', '-framerate', '30', '-i', png, '-framerate', str(fps), '-start_number', str(a), '-i', src]; f = f'[1:v]fps=30,tpad=stop_mode=clone:stop=300,crop={crop},scale=1080:{VH},setsar=1[v];[0:v][v]overlay=0:{VY}'
        else: _, im, n = e; im.save(png); cmd = ['-loop', '1', '-framerate', '30', '-i', png]; f = f'[0:v]setsar=1,fade=in:0:8,fade=out:{n - 7}:7'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', *cmd, '-filter_complex', f, '-frames:v', str(n), *enc, out], check=True); parts.append(out); at += n; last = n
    open(f'{TMP}/list.txt', 'w').write(''.join(f"file '{p}'\n" for p in parts)); E.sound(at / 30, cues)
    name = N.R + '/showcase/shorts-shareable/' + dict(all='24 Everything I built.mp4', city='25 West City.mp4', map='26 A whole world map.mp4')[WHAT]; os.makedirs(os.path.dirname(name), exist_ok=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{TMP}/list.txt', '-i', f'{E.T}/sound.wav', '-c:v', 'copy', '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-movflags', '+faststart', '-shortest', name], check=True); print(name, round(at / 30, 1), 's', os.path.getsize(name) >> 20, 'MB')
main()

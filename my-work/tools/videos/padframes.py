"""Puts the controller films (1080x860) into a phone picture with a drawn controller that lights up the pressed buttons."""
import glob, os
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); IN = HERE + '/tall/padraw'; OUT = HERE + '/tall'
F = lambda s: ImageFont.truetype(glob.glob(os.path.expanduser('~/.claude/plugins/cache/universal-modder/universal-modder/*/um/fonts'))[0] + '/SpaceGrotesk-Bold.ttf', s)
A = 40 # ticks to transform
def pressed(s, t):
    if s == 'pad0': return {'LS': (0, -1)} | ({'RS': (-.6, 0)} if t >= 12 else {})
    if s == 'pad1': return {'RT': 1} | ({'A': 1} if 18 <= t < 84 else {})
    if s == 'pad2': return {'LT': 1} | ({'Y': 1} if 14 <= t < 20 + A else {})
    if s == 'pad3': return {'A': 1} if t < 2 or 4 <= t < 34 else {'LB': 1, 'LS': (0, -1)} if t >= 34 else {}
    return {'VIEW': 1} if t < 3 else {'DOWN': 1} if t >= 12 and (t - 12) % 9 < 3 else {}
def pad(on):
    k = 2; im = Image.new('RGBA', (1080 * k, 620 * k)); g = ImageDraw.Draw(im); body, edge, off, lit, ink = (38, 43, 60, 255), (92, 102, 134, 255), (62, 69, 94, 255), (255, 170, 40, 255), (235, 240, 250, 255)
    q = lambda *v: [x * k for x in v]; col = lambda n: lit if n in on else off; txt = lambda x, y, s, z, n=None: g.text((x * k, y * k), s, font=F(z * k), fill=(25, 20, 10, 255) if n in on else ink, anchor='mm')
    for x, n in ((235, 'LT'), (845, 'RT')): g.rounded_rectangle(q(x - 75, 8, x + 75, 74), 26 * k, fill=col(n), outline=edge, width=3 * k); txt(x, 40, n, 34, n)
    for x, n in ((235, 'LB'), (845, 'RB')): g.rounded_rectangle(q(x - 105, 84, x + 105, 134), 22 * k, fill=col(n), outline=edge, width=3 * k); txt(x, 109, n, 30, n)
    g.polygon([(x * k, y * k) for x, y in ((150, 330), (930, 330), (1000, 560), (930, 610), (760, 470), (320, 470), (150, 610), (80, 560))], fill=body); g.rounded_rectangle(q(110, 146, 970, 480), 130 * k, fill=body); 
    for x, y, n in ((270, 260, 'LS'), (670, 400, 'RS')):
        dx, dy = on.get(n, (0, 0)); g.ellipse(q(x - 70, y - 70, x + 70, y + 70), fill=(22, 25, 37, 255), outline=edge, width=4 * k); x += dx * 28; y += dy * 28; g.ellipse(q(x - 46, y - 46, x + 46, y + 46), fill=col(n), outline=edge, width=4 * k)
    for x, y, n in ((820, 338, 'A'), (892, 266, 'B'), (748, 266, 'X'), (820, 194, 'Y')): g.ellipse(q(x - 38, y - 38, x + 38, y + 38), fill=col(n), outline=edge, width=4 * k); txt(x, y, n, 38, n)
    g.rounded_rectangle(q(385, 322, 435, 478), 10 * k, fill=off); g.rounded_rectangle(q(332, 375, 488, 425), 10 * k, fill=off)
    if 'DOWN' in on: g.rounded_rectangle(q(385, 425, 435, 478), 10 * k, fill=lit)
    for x, n in ((480, 'VIEW'), (600, 'MENU')): g.ellipse(q(x - 20, 240, x + 20, 280), fill=col(n), outline=edge, width=3 * k)
    return im.resize((1080, 620), Image.LANCZOS)
back = Image.new('RGB', (1080, 1920)); d = ImageDraw.Draw(back)
for y in range(1920): d.line((0, y, 1080, y), fill=(int(16 + 14 * y / 1920), int(20 + 10 * y / 1920), int(44 + 30 * y / 1920)))
cache = {}
def one(j):
    s, f = j; i = int(os.path.basename(f)[:5]); on = pressed(s, i / 1.5); key = repr(on)
    if key not in cache: cache[key] = pad(on)
    im = back.copy(); im.paste(Image.open(f).convert('RGB'), (0, 440)); im.paste(cache[key], (0, 1300), cache[key]); im.save(f'{OUT}/{s}/{i:05d}.png', compress_level=1)
if __name__ == '__main__':
    jobs = []
    for s in ('pad0', 'pad1', 'pad2', 'pad3', 'pad4'):
        os.makedirs(f'{OUT}/{s}', exist_ok=True); [os.remove(x) for x in glob.glob(f'{OUT}/{s}/*.png')]; jobs += [(s, f) for f in sorted(glob.glob(f'{IN}/{s}/*.png'))]
    with ThreadPoolExecutor(6) as e: list(e.map(one, jobs))
    print(len(jobs), 'frames')

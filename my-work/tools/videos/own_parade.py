"""Draws the characters that may be shared, straight from the public files, turning slowly: 15 to a page. python own_parade.py [page ...]"""
import sys, os, json, math, re
import numpy as np
from PIL import Image, ImageDraw
import edit as E
P = E.R.replace('/project', '') + '/repos/public/my-work/characters/'; OUT = E.T + '/parade'; BG = (16, 22, 38); os.makedirs(OUT, exist_ok=True)
PIC = P
class M: A = ''
m = json.load(open(P + 'models.json', encoding='utf8')); src = open(P + 'preview_npc.py', encoding='utf8').read()
src = src[src.index('def rot('):src.index('V=[int(')].replace("M.A+'textures/entity/npc/%s.png'%o['tex']", "PIC+'pictures/%s.png'%o['tex']").replace('[112,140,165]', str(list(BG))); exec(src)
LANG = json.load(open(E.R + '/dbc-port/src/main/resources/assets/dbcport/lang/en_us.json', encoding='utf8'))
def nice(k): return LANG.get('dbcport.npc.' + k) or re.sub(r'(?<=[a-z])(?=[A-Z0-9])', ' ', k)
K = list(m); PAGES = [K[i:i + 15] for i in range(0, len(K), 15)]
if len(PAGES[-1]) < 8: PAGES[-2:] = [PAGES[-2][:-6], PAGES[-2][-6:] + PAGES[-1]]
N = 30
_q = quads; _c = {}
def quads(ps):
    if id(ps) not in _c: _c[id(ps)] = list(_q(ps))
    return _c[id(ps)]
def font(g, t, w):
    z = 24
    while g.textlength(t, font=E.M(z)) > w: z -= 1
    return E.M(z)
def page(i):
    ks = PAGES[i]; cols = 5; rows = -(-len(ks) // cols); S = 268; X = 90; W = (1920 - 2 * X) // cols; top = 40
    for f in range(N):
        im = Image.new('RGB', (1920, 1080), BG); g = ImageDraw.Draw(im); yaw = -28 + 56 * f / (N - 1)
        for j, k in enumerate(ks):
            x = X + j % cols * W; y = top + j // cols * 292; g.rounded_rectangle((x + 8, y, x + W - 8, y + 284), 14, outline=(44, 58, 88), width=2); im.paste(draw(k, yaw, S - 30), (x + (W - S + 30) // 2, y + 6)); g.text((x + W // 2, y + 262), nice(k), font=font(g, nice(k), W - 40), fill=E.SOFT, anchor='mm')
        im.save(f'{OUT}/{i}-{f:02d}.png')
if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'names': print(len(PAGES), [[nice(k) for k in p] for p in PAGES])
    else:
        for i in map(int, sys.argv[1:]): page(i); print('page', i)

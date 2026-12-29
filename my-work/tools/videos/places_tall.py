"""The tall (1080x1920) video of every building: a flight over the drawn map from place to place, and film of each one. python places_tall.py
MY BUILD = made by us. FROM THE MOD = made by JinRyuu and JinGames, shown on our map. Film: Film.java parts film12 and film13."""
import sys, os, glob, subprocess
OUTNAME = '33 Every building on my map.mp4'; sys.argv = ['own_tall.py', 'none']
import types
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'own_tall.py'), encoding='utf8').read(); assert src.rstrip().endswith('\nmain()')
T = types.ModuleType('tallbase'); T.__file__ = __file__; exec(compile(src.rstrip()[:-len('main()')], 'own_tall.py', 'exec'), T.__dict__)
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
N, H, E, B, M = T.N, T.H, T.E, T.B, T.M; W, O, TE, S, BG = T.W, T.O, T.T, T.S, T.BG; VY, VH = T.VY, T.VH
TMP = f'{N.R}/showcase/work/places-tall'; os.makedirs(TMP, exist_ok=True); T.TMP = TMP; T.WHAT = 'places'
MINE, MOD = ('MY BUILD', TE), ('FROM THE MOD', O)
MAP = Image.open(f'{N.PUB}/my-work/map/map.png').convert('RGB'); px = lambda x, z: ((x + 23040) / 20, (z + 23040) / 20)
def where(s):
    l = [d for d in glob.glob(f'{N.RUN}/gt-film1[23]*/film/{s}') if len(os.listdir(d)) > 40]; assert l, 'no film ' + s; return max(l, key=os.path.getmtime)
def film(s, a, n, title, sub, badge):
    d = where(s) + '/%05d.png'; f = Image.open(d % a).convert('RGB').crop((656, 0, 1264, 1080)).resize((1080, 1920)).filter(ImageFilter.GaussianBlur(40))
    return 'F', d, a, n, 30, T.words(ImageEnhance.Brightness(f).enhance(.28), title, sub, badge), '1296:1080:312:0'
seen = [0]
def fly(a, b, n, title, sub, wa=620, wb=300):
    """over the map from a to b (block positions); the pin of b grows at the end"""
    k = seen[0]; seen[0] += 1; d = f'{TMP}/map{k}'; os.makedirs(d, exist_ok=True); [os.remove(f) for f in glob.glob(d + '/*.png')]; (ax, ay), (bx, by) = px(*a), px(*b); dist = ((ax - bx) ** 2 + (ay - by) ** 2) ** .5
    for i in range(n):
        q = min(1, i / (n * .8)); q = q * q * (3 - 2 * q); w = wa + (wb - wa) * q + min(dist, 900) * .55 * 4 * q * (1 - q); h = w * VH / 1080; cx, cy = ax + (bx - ax) * q + w * .27 * q, ay + (by - ay) * q
        cx = min(max(cx, w / 2), MAP.width - w / 2); cy = min(max(cy, h / 2), MAP.height - h / 2); f = MAP.resize((1296, 1080), 2, box=(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)); g = ImageDraw.Draw(f)
        x, y = (bx - cx + w / 2) * 1296 / w, (by - cy + h / 2) * 1080 / h; r = 16 + 26 * max(0, (i / n - .62) / .38); g.ellipse((x - r, y - r, x + r, y + r), outline=(255, 255, 255), width=7); g.ellipse((x - r + 7, y - r + 7, x + r - 7, y + r - 7), outline=(224, 122, 31), width=8)
        f.save(f'{d}/{i:05d}.png', compress_level=1)
    return 'F', d + '/%05d.png', 0, n, 30, T.words(Image.new('RGB', (1080, 1920), BG), title, sub, ('MAP', O)), '1296:1080:0:0'
CITY, KAME, GOKU, LOOK, CELL, SHIP = (-15600, -4100), (-8260, -5864), (-3910, 2500), (78, 42), (6110, 6110), (8470, -5090)
def cut():
    F = film; L = [F('ct1', 0, 66, 'Every building on my Dragon Ball map', 'West City, Goku\'s House, Kame House, Beerus\'s planet and more', MINE)]
    def place(a, b, name, sub, badge, *clips, sub2=None): L.append(fly(a, b, 34, name, sub)); L.extend(F(s, at, n, 'Capsule Corp' if s in('ct3', 'cg', 'ch', 'cl', 'ck') else name, t, badge) for s, at, n, t in clips)
    place((0, 0), CITY, 'West City', 'In the west, by the sea', MINE, ('ct0', 60, 60, '473,777 blocks. Towers and houses have rooms inside.'), ('ct3', 0, 56, 'Right in the middle of West City'), ('cg', 0, 50, 'The gravity room, for training'), ('ch', 0, 50, 'The healing tanks'), ('cl', 0, 50, "Bulma's laboratory"), ('ck', 50, 50, 'The garden on the top floor'))
    place(CITY, KAME, 'Kame House', "On an island in Roshi's sea", MOD, ('kh', 0, 84, 'The house is from the original mod. I made the island bigger.'))
    place(KAME, GOKU, "Goku's House", 'At the foot of Mount Paozu', MOD, ('gh', 0, 84, 'The house and the garden are from the original mod.'))
    place(GOKU, LOOK, "Kami's Lookout", 'Right where you start', MOD, ('lk0', 10, 80, 'Up along Korin Tower ...'), ('lk1', 0, 74, '... to the top.'))
    place(LOOK, CELL, 'Cell Games Arena', 'South-east of the start', MOD, ('ca', 0, 72, 'The ring from the original mod'))
    place(CELL, SHIP, "Babidi's Ship", 'Buried in the Wasteland', MOD, ('bs', 0, 72, 'Only the top sticks out of the ground.'))
    L += [F('bp0', 0, 84, "Beerus's planet", '1,349,456 blocks, in a world of its own', MINE), F('bp3', 44, 54, "Beerus's planet", 'The palace under the great tree', MINE)]
    L += [F('kk0', 0, 70, "King Kai's planet", 'In Otherworld. I turned it into a real round planet.', ('MOD HOUSE, MY PLANET', TE)), F('kk1', 0, 54, "King Kai's planet", '10 times the gravity', ('MOD HOUSE, MY PLANET', TE)), F('ci', 0, 60, 'Check-In Station', 'In Otherworld, where Snake Way begins', MOD), F('gu', 0, 62, "Guru's House", 'On planet Namek', MOD), F('fs', 0, 62, "Frieza's Ship", 'Also on Namek', MOD)]
    return L + [T.card([('My map, West City and Beerus\'s planet are free', 74, W, 0), ('github.com/RashestLynx/DragonBlockCPublic', 60, O, 50), ('Everything of mine is in the folder my-work.', 46, W, 50), ('The other buildings belong to the mod Dragon Block C by JinRyuu and JinGames: jingames.net', 38, S, 70), ('Unofficial fan project', 34, S, 30)], 130), 'cue']
T.cut = cut
if __name__ == '__main__':
    if os.environ.get('MAPTEST'): print(fly(*eval(os.environ['MAPTEST']), 34, 'Test', 'x')[1]); sys.exit()
    code = src[src.index('def main():'):].rstrip()[:-len('main()')].replace("dict(all='24 Everything I built.mp4', city='25 West City.mp4', map='26 A whole world map.mp4')[WHAT]", repr(OUTNAME)); assert OUTNAME in code
    exec(compile(code, 'main', 'exec'), T.__dict__); T.main()

"""One picture with moments of several filmed scenes: python sheet.py OUT.png N scene ..."""
import sys, glob, math
from PIL import Image
R = __file__.replace('\\', '/').rsplit('/', 2)[0]; out, k, names = sys.argv[1], int(sys.argv[2]), sys.argv[3:]; f = []
for n in names:
    q = sorted(glob.glob(f'{R}/dbc-port/build/run/gt-films*/film/{n}/*.png'))[:-1]; f += [q[int((len(q) - 1) * (i + .5) / k)] for i in range(k)] if q else []
c = 8; o = Image.new('RGB', (c * 200, math.ceil(len(f) / c) * 356))
for i, p in enumerate(f): im = Image.open(p).convert('RGB'); im.thumbnail((200, 356)); o.paste(im, (i % c * 200, i // c * 356))
o.save(out)

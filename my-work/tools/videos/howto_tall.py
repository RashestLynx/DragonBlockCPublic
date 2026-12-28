"""Tall (1080x1920) versions of the how-to videos, for TikTok. python howto_tall.py fly|attacks|skills|pad [stills]
Same scenes, words and lengths as howto.py. Words and buttons are above the film: TikTok covers the bottom and the right side."""
import sys, os, glob, subprocess
ARGS = sys.argv[1:]; sys.argv = sys.argv[:1]
import howto as H
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
E, P, B, M, O, T, W, S = H.E, H.P, H.B, H.M, H.O, H.T, H.W, H.S
VY, VH, L0, R0 = 700, 900, 60, 1020            # film: y and height; text: left and right edge
LEFT = {'hf0', 'hf4'}; RIGHT = {'pad1', 'pad2'}; WIDE = {'skmenu', 'sksheet', 'pad4'}   # HUD at the top left; whole menus
def crop(s):
    if s in WIDE: return '1920:1080:0:0', 608
    return f"1296:1080:{0 if s in LEFT else 624 if s in RIGHT else 312}:0", VH
def back(s, n):
    im = Image.open(f'{E.d(s)}/{n:05d}.png').convert('RGB').crop((656, 0, 1264, 1080)).resize((1080, 1920)).filter(ImageFilter.GaussianBlur(40))
    return ImageEnhance.Brightness(im).enhance(0.28)
def fit(g, t, size, w, F):
    while g.textlength(t, font=F(size)) > w: size -= 2
    return F(size)
def credit(g): g.text((L0, 1640), 'Original mod: Dragon Block C by JinRyuu and JinGames', font=M(28), fill=S)
def page(s, title, sub, keys, badge):
    im = back(s, min(20, E.frames(s) - 1)); g = ImageDraw.Draw(im); lines = H.wrap(g, sub, M(38), R0 - L0) if sub else []
    ts = 72 if g.textlength(title, font=B(62)) > R0 - L0 else fit(g, title, 72, R0 - L0, B).size; tl = H.wrap(g, title, B(ts), R0 - L0); h = (54 if badge else 0) + 84 * len(tl) + 48 * len(lines) + (58 * len(keys) + 40 if keys else 0)
    assert h <= VY - 120 - 20, (title, h); y = 120 + (VY - 140 - h) // 2
    if badge: w = g.textlength(badge[0], font=B(28)); g.rounded_rectangle((L0, y, L0 + 36 + w, y + 44), 8, fill=badge[1]); g.text((L0 + 18, y + 22), badge[0], font=B(28), fill=(8, 10, 16), anchor='lm'); y += 54
    for l in tl: g.text((L0 - 2, y), l, font=B(ts), fill=W); y += 84
    for l in lines: g.text((L0, y), l, font=M(38), fill=S); y += 48
    if keys:
        y += 14; g.rounded_rectangle((L0, y, R0, y + 58 * len(keys) + 20), 16, fill=(10, 15, 28), outline=O, width=3)
        for i, (k, v) in enumerate(keys): yy = y + 39 + 58 * i; g.text((L0 + 24, yy), k, font=M(32), fill=S, anchor='lm'); g.text((L0 + 270, yy), v, font=fit(g, v, 36, R0 - L0 - 290, B), fill=W, anchor='lm')
    credit(g); return im
def tcard(bg, n, lines):
    im = back(bg, n); g = ImageDraw.Draw(im); out = []
    for t, size, col, gap in lines:
        size = max(42, min(size, 84)); F = B if size > 44 or col != S else M
        if ' ' not in t: out.append((t, fit(g, t, size, 900, F), col, gap + 14, size)); continue
        for i, l in enumerate(H.wrap(g, t, F(size), 900)): out.append((l, F(size), col, gap + 14 if i == 0 else 0, size))
    y = (1700 - sum(z * 1.3 + q for *_, q, z in out)) / 2
    for t, f, col, gap, size in out: y += gap; g.text((540, y), t, font=f, fill=col, anchor='ma'); y += size * 1.3
    return im
def tpad(st, i):
    f, title, sub, lab, hot = P.JAVA[i]; n = P.N[st]; src = P.pad(st, title % n, sub % n, lab, hot).crop((440, 280, 1480, 940)).resize((1080, 685))
    im = Image.new('RGB', (1080, 1920), P.BG); g = ImageDraw.Draw(im); g.rectangle((0, 0, 1080, 10), fill=P.OR); t = title % n; y = 130
    g.text((L0, y), t, font=fit(g, t, 66, R0 - L0, B), fill=W); y += 84
    for l in H.wrap(g, sub % n, M(36), R0 - L0): g.text((L0, y), l, font=M(36), fill=S); y += 46
    y += 16; col = P.TINT[st]; rows = (len(lab) + 1) // 2; cw = (R0 - L0 - 16) // 2
    for j, (k, s) in enumerate(lab):
        x, yy = L0 + (j // rows) * (cw + 16), y + (j % rows) * 94; g.rounded_rectangle((x, yy, x + cw, yy + 84), 14, fill=P.PA)
        name = {'D<': 'D-pad left, right', 'D^': 'D-pad up', 'Dv': 'D-pad down', 'D-': 'D-pad left', 'D+': 'D-pad right'}.get(k, n.get(k, k)); c = col['ABXY'.index(k)] if k in 'ABXY' and len(k) == 1 else P.YE
        if name in '○□△×': P.shape(g, x + 34, yy + 24, name, c)
        else: g.text((x + 18, yy + 6), name + (' (press)' if k in ('L', 'R') else ''), font=B(28), fill=c)
        g.text((x + 18, yy + 44), s, font=fit(g, s, 32, cw - 34, M), fill=W)
    end = y + rows * 94; assert end < 940, end; im.paste(src, (0, end + 10)); credit(g); return im
def main():
    what = ARGS[0]; L = getattr(H, what)(); at, jobs, cues = 0, [], []; tmp = f'{H.R}/showcase/work/tall-{what}'; os.makedirs(tmp, exist_ok=True); stills = 'stills' in ARGS
    enc = ['-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p', '-r', '30', '-threads', '4']
    for i, e in enumerate(L):
        out, png = f'{tmp}/{i:02d}.mp4', f'{tmp}/{i:02d}.png'
        if e[0] == 'S':
            _, s, a, n, ov = e; n = min(H.LOOP.get(s, n or 9999), E.frames(s) - a); real = n; n = max(n, dict(fly=165, attacks=140, skills=170, pad=130)[what]) if i else n
            im = page(s, *ov); c, h = crop(s); y = VY + (VH - h) // 2; d = E.d(s)
            if stills: im.paste(Image.open(f'{d}/{a + real // 2:05d}.png').convert('RGB').crop((int(c.split(':')[2]), 0, int(c.split(':')[2]) + int(c.split(':')[0]), 1080)).resize((1080, h)), (0, y))
            move = f'trim=end_frame={real},split[x][y];[y]reverse[z];[x][z]concat=n=2,loop=-1:{2 * real}' if s in H.LOOP else f'trim=end_frame={real},tpad=stop_mode=clone:stop=600'
            cmd = ['-framerate', '30', '-start_number', str(a), '-i', f'{d}/%05d.png', '-loop', '1', '-framerate', '30', '-i', png, '-filter_complex', f'[0]crop={c},scale=1080:{h},{move}[v];[1][v]overlay=0:{y}:shortest=1']
            for f in glob.glob(os.path.dirname(d) + '/sounds-*.tsv'):
                for l in open(f):
                    q = l.rstrip('\n').split('\t')
                    if q[0] == s and a <= int(q[1]) * 1.5 < a + real: cues.append((at + int(q[1]) * 1.5 - a, q[2], float(q[3]), float(q[4])))
        else:
            n = e[2]
            if e[0] == 'P': im = tpad(*e[1])
            else: bg = e[1] or L[0][1]; im = tcard(bg, min(20, E.frames(bg) - 1), e[3])
            cues.append((at, 'card')); cmd = ['-loop', '1', '-framerate', '30', '-i', png, '-vf', f'fade=in:0:8,fade=out:{n - 7}:7']
        im.save(png); jobs.append((['ffmpeg', '-v', 'error', '-y', *cmd, '-frames:v', str(n), *enc, out], out)); print(f'{i:02d} {at // 1800}:{at // 30 % 60:02d}', e[1] if e[0] == 'S' else e[0]); at += n
    if stills:
        c = 7; ims = [Image.open(f'{tmp}/{i:02d}.png').resize((270, 480)) for i in range(len(L))]
        for k in range(0, len(ims), 2 * c):
            sh = Image.new('RGB', (c * 276, 972)); [sh.paste(x, (j % c * 276, j // c * 486)) for j, x in enumerate(ims[k:k + 2 * c])]; sh.save(f'{tmp}/sheet{k // (2 * c)}.jpg')
        return
    for cmd, _ in jobs: subprocess.run(cmd, check=True)
    open(f'{tmp}/list.txt', 'w').write(''.join(f"file '{o}'\n" for _, o in jobs)); E.T = tmp; E.sound(at / 30, cues); os.makedirs(f'{H.OUT}/tall', exist_ok=True); name = f"{H.OUT}/tall/{dict(fly='1 How to fly', attacks='3 Every super attack', skills='4 Every skill', pad='2 Controller setup')[what]}.mp4"
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{tmp}/list.txt', '-i', f'{tmp}/sound.wav', '-c:v', 'copy', '-af', 'loudnorm=I=-15:TP=-1.5:LRA=11', '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-movflags', '+faststart', '-shortest', name], check=True); print(name, round(at / 30), 's', round(os.path.getsize(name) / 1e6, 1), 'MB')
# howto.py hands its words straight to the wide layout: keep the words instead
H.overlay = lambda title, sub, keys=(), badge=None: (title, sub, list(keys), badge)
H.P = type('Pic', (), dict(JAVA=[(j, 'x', 'x', j, ()) for j in range(len(P.JAVA))], N={k: {} for k in P.N}, pad=staticmethod(lambda st, a, b, j, h: (st, j))))
if __name__ == '__main__': main()

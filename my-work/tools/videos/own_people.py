"""Shorts with a group of the own characters, one after the other, big and turning. python own_people.py gohan|movies|dragons|daima|moro|granolah
Only our own models from the public files and our own drum bed."""
import sys, os, subprocess
from concurrent.futures import ProcessPoolExecutor
WHAT = sys.argv[1] if len(sys.argv) > 1 else ''; sys.argv = ['x']
import own_parade as P, edit as E
from PIL import Image, ImageDraw
G = dict(
 gohan=(27, 'Every Gohan I made', 'for Minecraft', 'GohanKid GohanBoy GohanSSJ2 GohanSH GohanBeast GohanFuture GohanFutureSSJ'),
 movies=(28, 'Dragon Ball movie villains', 'I made them for Minecraft', 'GarlicJr Wheelo Slug Cooler CoolerFinal MetalCooler Android13 Android13F BrolyLSSJ BojackFull Janemba JanembaSuper Hirudegarn'),
 dragons=(29, 'All the shadow dragons', 'of Dragon Ball GT, in Minecraft', 'HazeShenron RageShenron OceanusShenron NaturonShenron NuovaShenron EisShenron SynShenron OmegaShenron'),
 daima=(30, 'Dragon Ball Daima', 'in Minecraft', 'Glorio Panzy MajinKuu MajinDuu Gomah GomahGiant VegetaSSJ3'),
 moro=(31, 'The Moro saga', 'in Minecraft, after the manga', 'MoroOld MoroYoung MoroSeven MoroEarth SevenThree Saganbo Yunba Shimorekka Zauyogi Merus MerusAngel GrandSupremeKai'),
 granolah=(32, 'The Granolah saga', 'in Minecraft, after the manga', 'Granolah GranolahWish GranolahFull Elec Oil Maki Monaito Gas GasInstinct GasOld FriezaBlack'))
NAME = dict(gohan='Every Gohan', movies='Movie villains', dragons='Shadow dragons', daima='Daima', moro='Moro saga', granolah='Granolah saga')
F, S = 24, 900; BG = P.BG
def fit(g, t, z, w, f=E.B):
    while g.textlength(t, font=f(z)) > w: z -= 2
    return f(z)
def one(a):
    j, k, n, title, sub, tmp = a
    for f in range(F):
        im = Image.new('RGB', (1080, 1920), BG); g = ImageDraw.Draw(im); g.rounded_rectangle((60, 480, 1020, 1500), 30, outline=(44, 58, 88), width=3)
        g.text((60, 170), title, font=fit(g, title, 80, 960), fill=E.WHITE); g.text((60, 275), sub, font=E.M(44), fill=E.SOFT); g.text((60, 350), f'{j + 1} / {n}', font=E.B(50), fill=E.ORANGE)
        im.paste(P.draw(k, -40 + 80 * f / (F - 1), S), (90, 490)); g.text((540, 1435), P.nice(k), font=fit(g, P.nice(k), 64, 900), fill=E.WHITE, anchor='mm')
        g.text((60, 1580), 'Unofficial. The mod Dragon Block C is by JinRyuu and JinGames', font=E.M(28), fill=E.SOFT); im.save(f'{tmp}/{j * F + f:05d}.png', compress_level=1)
def main():
    num, title, sub, ks = G[WHAT]; ks = ks.split(); assert all(k in P.m for k in ks), [k for k in ks if k not in P.m]; tmp = f'{E.R}/showcase/work/people-{WHAT}'; os.makedirs(tmp, exist_ok=True)
    with ProcessPoolExecutor(3) as x: list(x.map(one, [(j, k, len(ks), title, sub, tmp) for j, k in enumerate(ks)]))
    sys.argv = ['own_tall.py', 'people']; end = E.R + '/showcase/work/own-tall-city/05.mp4'; assert os.path.exists(end)
    n = len(ks) * F / 15; E.sound(n + 5, [(round(j * F * 2), 'card') for j in range(1, len(ks) + 1)]); out = f'{E.R}/showcase/shorts-shareable/{num} {NAME[WHAT]}.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '15', '-i', tmp + '/%05d.png', '-i', end, '-i', E.T + '/sound.wav', '-filter_complex', f'[0:v]fps=30,format=yuv420p,setsar=1[a];[1:v]setsar=1[b];[a][b]concat=n=2:v=1[v];[2:a]loudnorm=I=-16:TP=-1.5:LRA=11[s]', '-map', '[v]', '-map', '[s]', '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p', '-threads', '4', '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-movflags', '+faststart', '-shortest', out], check=True); print(out, round(n + 5, 1), 's')
if __name__ == '__main__': main()

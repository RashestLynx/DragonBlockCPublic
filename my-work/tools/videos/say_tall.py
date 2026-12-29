"""Tall short of the things the townspeople of West City say (our own characters and lines). python say_tall.py    Film: Film.java part film18, scene say (gt-filmsay). Only our own sound effects (showcase/sfx)."""
import sys, os, glob, types
HERE = os.path.dirname(os.path.abspath(__file__)); OUTNAME = '36 Things they say.mp4'; sys.argv = ['own_tall.py', 'none']
src = open(f'{HERE}/own_tall.py', encoding='utf8').read(); assert src.rstrip().endswith('\nmain()')
for x, y in (('B(76)', 'B(58)'), ('90 * len(tl)', '70 * len(tl)'), ('y += 90', 'y += 70')): assert x in src; src = src.replace(x, y)
T = types.ModuleType('tallbase'); T.__file__ = __file__; exec(compile(src.rstrip()[:-len('main()')], 'own_tall.py', 'exec'), T.__dict__)
N, E = T.N, T.E; W, O, TE, S = T.W, T.O, T.T, T.S; E.SND = f'{HERE}/sfx'; FILM = f'{N.R}/dbc-port/build/run/gt-filmsay/film'
TMP = f'{N.R}/showcase/work/say-tall'; os.makedirs(TMP, exist_ok=True); T.TMP = TMP; T.WHAT = 'say'; G = ('TOWNSPEOPLE', TE)
SAY = [('TV reporter', 'We are live from West City, where nothing has exploded for two days!'), ('Tiger man', 'Do not worry, I have had lunch.'), ('Street rocker', 'What are you looking at? ...Oh. Those are big arms. Have a nice day.'),
       ('Old lady', 'If you break my window with one of those light balls, I know where your mother lives.'), ('Mouse boy', 'Do you have cheese? A friend is asking.'), ('Monkey man', 'I am not a Saiyan! I simply have a tail!'),
       ('Scientist', 'By my numbers you cannot fly. Please stop flying.'), ('Mechanic', 'Somebody parked a space pod on my roof. No note.'), ('Sheep lady', 'My wool? No, it is not for sale. Well, how much?')]
CUTS = [(f'say{i}', 0, 98 if len(l) > 60 else 80, l, w, ('THINGS PEOPLE SAY IN MY CITY', TE)) for i, (w, l) in enumerate(SAY)]
def cut():
    return [T.film(f'{FILM}/{s}/%05d.png', a, n, t, u, b) for s, a, n, t, u, b in CUTS] + [T.card([('Who is your favorite?', 84, W, 0), ('67 people live in my Minecraft city. Models, pictures and scripts are free:', 44, S, 60), ('github.com/RashestLynx/DragonBlockCPublic', 60, O, 20), ('The mod itself is not in there. Dragon Block C is by JinRyuu and JinGames.', 38, S, 60)], 90)]
T.cut = cut
sound = E.sound
def with_film(sec, cues):
    at = 0
    for s, a, n, *_ in CUTS:
        for f in glob.glob(f'{FILM}/sounds-*.tsv'):
            for l in open(f):
                q = l.rstrip('\n').split('\t')
                if q[0] == s and a <= int(q[1]) * 1.5 < a + n: cues.append((at + int(q[1]) * 1.5 - a, q[2], float(q[3]), float(q[4])))
        at += n
    print(len(cues), 'sounds'); sound(sec, cues)
E.sound = with_film
if __name__ == '__main__':
    code = src[src.index('def main():'):].rstrip()[:-len('main()')].replace("dict(all='24 Everything I built.mp4', city='25 West City.mp4', map='26 A whole world map.mp4')[WHAT]", repr(OUTNAME)); assert OUTNAME in code
    exec(compile(code, 'main', 'exec'), T.__dict__); T.main()

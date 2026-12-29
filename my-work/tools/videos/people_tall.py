"""The tall short about the townspeople of West City (our own characters only). python people_tall.py    Film: Film.java part film18 (gt-filmpeople). Only our own sound effects (showcase/sfx)."""
import sys, os, glob, types
HERE = os.path.dirname(os.path.abspath(__file__)); OUTNAME = '35 Townspeople.mp4'; sys.argv = ['own_tall.py', 'none']
src = open(f'{HERE}/own_tall.py', encoding='utf8').read(); assert src.rstrip().endswith('\nmain()')
T = types.ModuleType('tallbase'); T.__file__ = __file__; exec(compile(src.rstrip()[:-len('main()')], 'own_tall.py', 'exec'), T.__dict__)
N, E = T.N, T.E; W, O, TE, S = T.W, T.O, T.T, T.S; E.SND = f'{HERE}/sfx'; FILM = f'{N.R}/dbc-port/build/run/gt-filmpeople/film'
TMP = f'{N.R}/showcase/work/people-tall'; os.makedirs(TMP, exist_ok=True); T.TMP = TMP; T.WHAT = 'people'; G = ('TOWNSPEOPLE', TE)
CUTS = [('t2', 0, 70, 'My Minecraft city was empty', 'So I made people for it.', G),
        ('t1', 0, 250, '67 townspeople', 'All drawn by me, from shoppers and cooks to frog people.', G),
        ('t30', 0, 76, 'They walk the streets', 'Up to 14 around you by day.', G),
        ('t31', 0, 76, 'Never two of a kind', 'You always meet someone different.', G),
        ('t4', 0, 78, 'Talk to them', 'They stop, look at you and say something.', G),
        ('t5', 0, 90, 'Quiet at night', 'Then only a few are still out.', G)]
FILMS = {'t1': f'{N.R}/showcase/build/people-t1'}
def cut():
    return [T.film(f'{FILMS.get(s, FILM)}/{s}/%05d.png', a, n, t, u, b) for s, a, n, t, u, b in CUTS] + [T.card([('Who should move in next?', 84, W, 0), ('Models, pictures and scripts are free:', 44, S, 60), ('github.com/RashestLynx/DragonBlockCPublic', 60, O, 20), ('The mod itself is not in there. Dragon Block C is by JinRyuu and JinGames.', 38, S, 60)], 90)]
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

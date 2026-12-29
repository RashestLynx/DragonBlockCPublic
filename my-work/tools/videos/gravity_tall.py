"""The tall short of the gravity room training. python gravity_tall.py    Film: Film.java part film16 (gt-film16). Only our own sound effects (showcase/sfx)."""
import sys, os, glob, types
HERE = os.path.dirname(os.path.abspath(__file__)); OUTNAME = '34 Gravity room training.mp4'; sys.argv = ['own_tall.py', 'none']
src = open(f'{HERE}/own_tall.py', encoding='utf8').read(); assert src.rstrip().endswith('\nmain()')
T = types.ModuleType('tallbase'); T.__file__ = __file__; exec(compile(src.rstrip()[:-len('main()')], 'own_tall.py', 'exec'), T.__dict__)
N, E = T.N, T.E; W, O, TE, S = T.W, T.O, T.T, T.S; E.SND = f'{HERE}/sfx'; FILM = f'{N.R}/dbc-port/build/run/gt-film16/film'
TMP = f'{N.R}/showcase/work/gravity-tall'; os.makedirs(TMP, exist_ok=True); T.TMP = TMP; T.WHAT = 'gravity'; G = ('GRAVITY ROOM', TE)
CUTS = [('gr5', 286, 60, 'I made the gravity room trainable', 'Capsule Corp from Dragon Ball, in Minecraft', G),
        ('gr1', 6, 104, 'Turn up the gravity', '"Right for me" picks a pull that leaves you half your strength.', ('STEP 1', O)),
        ('gr2', 20, 100, 'Punches', 'Land 60. The heavier it is, the slower they count.', ('EXERCISE 1', O)),
        ('gr3', 10, 120, 'Laps', 'Run 120 blocks. No flying!', ('EXERCISE 2', O)),
        ('gr4', 95, 112, 'Training drone', 'It fires ki at you. Punch 12 shots back.', ('EXERCISE 3', O)),
        ('gr5', 346, 50, 'Training drone', 'Get hit and you lose one.', ('EXERCISE 3', O)),
        ('gr1', 80, 55, 'More gravity, more TP', 'But if it is too heavy for you, it hurts.', ('REWARD', TE))]
def cut():
    return [T.film(f'{FILM}/{s}/%05d.png', a, n, t, u, b) for s, a, n, t, u, b in CUTS] + [T.card([('Would you train at 200 times gravity?', 80, W, 0), ('My map, West City and Capsule Corp are free:', 44, S, 60), ('github.com/RashestLynx/DragonBlockCPublic', 60, O, 20), ('The mod itself is not in there. Dragon Block C is by JinRyuu and JinGames: jingames.net', 38, S, 70), ('Unofficial fan project', 34, S, 30)], 110), 'cue']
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

"""Own sound effects, made of noise and sine waves, one for each of the mod's sound names. No recording is used."""
import glob, os, subprocess, numpy as np
SR = 48000; H = os.path.dirname(os.path.abspath(__file__)); OUT = H + '/sfx'; os.makedirs(OUT, exist_ok=True); rng = np.random.default_rng(7)
T = lambda s: np.arange(int(s * SR)) / SR
def noise(n, lo, hi): f = np.fft.rfft(rng.standard_normal(n)); q = np.fft.rfftfreq(n, 1 / SR); f *= np.exp(-(np.maximum(0, lo - q) / (lo / 2)) ** 2 - (np.maximum(0, q - hi) / (hi / 2)) ** 2); x = np.fft.irfft(f, n); return x / np.abs(x).max()
def boom(s=1.6, f=70): t = T(s); return np.sin(2 * np.pi * (f * t - f * .35 * t * t / s)) * np.exp(-3.2 * t) + noise(len(t), 40, 900) * np.exp(-4.5 * t) * .8
def beam(s=1.5): t = T(s); e = np.minimum(1, t * 25) * np.exp(-1.6 * t); return (np.sign(np.sin(2 * np.pi * (180 - 60 * t / s) * t)) * .25 + noise(len(t), 200, 2500) * .7 + np.sin(2 * np.pi * 55 * t) * .6) * e
def charge(s=2.6): t = T(s); f = 110 * 2 ** (1.6 * t / s); p = 2 * np.pi * np.cumsum(f) / SR; return (np.sin(p) * .5 + np.sin(1.5 * p) * .25 + noise(len(t), 300, 1800) * .25) * (t / s) ** .7 * (1 + .3 * np.sin(2 * np.pi * 11 * t)) * np.minimum(1, (s - t) * 20)
def whoosh(s=.6, lo=300, hi=3000): t = T(s); return noise(len(t), lo, hi) * np.sin(np.pi * t / s) ** 2
def rise(s=1.8): a = charge(1.0); b = boom(1.4, 95); x = np.zeros(int(s * SR) + SR); x[:len(a)] += a * .8; x[int(.95 * SR):int(.95 * SR) + len(b)] += b; return x
def zap(s=.35): t = T(s); return np.sin(2 * np.pi * (1500 * np.exp(-9 * t)) * t) * np.exp(-9 * t) + noise(len(t), 800, 5000) * np.exp(-16 * t) * .4
for f in glob.glob(H + '/../dbc-port/src/main/resources/assets/dbcport/sounds/*.ogg'):
    n = os.path.basename(f)[:-4]
    x = rise() if n.startswith(('ascend', 'aura', 'kaioken')) else charge() if n.startswith(('cast', 'powerup', 'kamehame')) else boom() if n in ('boom', 'fire_bigbang', 'fire_death', 'fire_spirit', 'fire_burning') else beam() if n.startswith('fire') or n in ('beam', 'ha') else boom(.35, 130) if n.startswith(('punch', 'block')) else zap() if n in ('blast', 'teleport', 'instant', 'dodge') else whoosh(1.1, 150, 1600) if n in ('fly', 'swoop') else whoosh()
    x = np.asarray(x, np.float32); x = x / np.abs(x).max() * .8; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'libvorbis', f'{OUT}/{n}.ogg'], input=x.tobytes(), check=True)
print(len(os.listdir(OUT)), 'effects')

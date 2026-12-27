# Crumpet Squadron Beta. Produced by Jack Orville Rose Jr. Makes every bang, splash, squeak and honk from nothing: python3 tools/noise.py
import os, json, struct, subprocess
import numpy as np
from scipy.signal import butter, sosfilt, lfilter, fftconvolve
SR = 44100; HERE = os.path.dirname(os.path.abspath(__file__)); rng = np.random.default_rng(1909); r = lambda a, b: a + rng.random() * (b - a)
T = lambda s: np.arange(int(s * SR)) / SR
nz = lambda s: rng.standard_normal(int(s * SR))
def bp(x, lo=None, hi=None, o=2):
    if lo and hi: s = butter(o, [lo, min(hi, 20000)], 'band', fs=SR, output='sos')
    elif lo: s = butter(o, lo, 'high', fs=SR, output='sos')
    else: s = butter(o, min(hi, 20000), 'low', fs=SR, output='sos')
    return sosfilt(s, x)
def sweep(x, f0, f1, k=5, q=.7): # low-pass that closes as the sound dies
    n = len(x); y = np.zeros(n); B = 512; z = np.zeros(2); f = f1 + (f0 - f1) * np.exp(-np.linspace(0, k, n // B + 1))
    for i in range(0, n, B):
        w = 2 * np.pi * min(f[i // B], 18000) / SR; a = np.sin(w) / (2 * q); c = np.cos(w); b0 = (1 - c) / 2; A = np.array([1 + a, -2 * c, 1 - a]); Bq = np.array([b0, 2 * b0, b0]) / A[0]; y[i:i + B], z = lfilter(Bq, A / A[0], x[i:i + B], zi=z)
    return y
env = lambda s, a, d: np.minimum(1, T(s) / max(a, 1e-4)) * np.exp(-T(s) / d)
def tone(s, f0, f1, k=4): f = f1 + (f0 - f1) * np.exp(-T(s) * k); return np.sin(2 * np.pi * np.cumsum(f) / SR)
def mix(s, *L):
    y = np.zeros(int(s * SR))
    for at, g, x in L: i = int(at * SR); m = min(len(x), len(y) - i); y[i:i + m] += g * x[:m] if m > 0 else 0
    return y
sat = lambda x, k=1.6: np.tanh(x * k) / np.tanh(k)
ir = nz(1.6) * np.exp(-T(1.6) / .34); ir = bp(ir, 160, 4200); ir /= np.sqrt((ir ** 2).sum()); room = lambda x, w=.22: np.concatenate([x, np.zeros(int(.5 * SR))]) + w * fftconvolve(np.concatenate([x, np.zeros(int(.5 * SR))]), ir)[:len(x) + int(.5 * SR)]
def boom(L, size): # crack, body, chest, tail, then bits coming down
    crack = bp(nz(.06), 1500) * env(.06, .0005, .012); body = sweep(nz(L), 5200, 60 + 30 * (2 - size), 6 - size) * env(L, .003, .16 + .2 * size); sub = tone(L, r(120, 150), r(26, 34) - size * 3, 7 - size * 1.4) * env(L, .004, .22 + .24 * size); knock = tone(.2, 260, 60, 22) * env(.2, .001, .05); tail = bp(nz(L), 40, 420) * env(L, .12, .35 + .5 * size); ch = []
    for i in range(3 + int(size * 5)): d = r(.05, .16); ch.append((r(.12, L * .7), r(.05, .16), bp(nz(d), r(300, 900), r(1800, 5200)) * env(d, .001, d / 4)))
    for i in range(int(size * 4)): ch.append((r(.05, .5), r(.12, .3), sweep(nz(.5), r(1500, 3000), 90, 5) * env(.5, .004, .11)))
    return room(sat(mix(L, (0, .8, crack), (0, 1.1, body), (.004, 1.2, sub), (0, .6, knock), (.02, .5 + .25 * size, tail), *ch), 1.5), .16 + .1 * size)
def shot(foe): s = .16; return room(sat(mix(s, (0, .9, bp(nz(s), 700 if not foe else 400, 6500 if not foe else 3000) * env(s, .0004, .018)), (0, 1, tone(s, r(330, 380) if not foe else r(200, 230), 80, 40) * env(s, .0006, .026)), (.012, .3, bp(nz(.05), 2200, 7000) * env(.05, .001, .012))), 2.4), .1)[:int(.3 * SR)]
def felt(): s = .16; return mix(s, (0, 1, bp(nz(s), 180, 1500) * env(s, .001, .022)), (0, .7, tone(s, r(210, 260), 110, 30) * env(s, .001, .03)))
def splash(big): L = 1.3 + .8 * big; y = mix(L, (0, .9, sweep(nz(L), 6500, 700, 3) * env(L, .012, .2 + .16 * big)), (0, .6, tone(.3, 190, 60, 12) * env(.3, .004, .07))); 
def splash(big):
    L = 1.3 + .8 * big; P = [(0, .9, sweep(nz(L), 6500, 700, 3) * env(L, .012, .2 + .16 * big)), (0, .6 + .3 * big, tone(.4, 170, 50, 12) * env(.4, .004, .09))]
    for i in range(16 + 20 * big): f = r(500, 2200); P.append((r(.08, L * .8), r(.04, .12), tone(.06, f, f * 1.7, 30) * env(.06, .002, .014)))
    return room(mix(L, *P), .12)
def crumple(): # spars, canvas and a loose wheel
    L = 1.1; P = []
    for i in range(11): t = r(0, .5) ** 1.3; f = r(180, 900); P.append((t, r(.2, .6), (sum(np.sin(2 * np.pi * f * k * T(.12) + r(0, 6)) / k for k in (1, 2.31, 3.77)) * env(.12, .0008, r(.012, .035))))); P.append((t, r(.15, .4), bp(nz(.07), 800, r(3000, 6000)) * env(.07, .0005, .014)))
    P.append((0, .5, bp(nz(.5), 300, 1800) * env(.5, .02, .1) * (.6 + .4 * np.sign(np.sin(2 * np.pi * 31 * T(.5))))))
    for i in range(5): P.append((.5 + i * .1 * (1 - i * .08), .35 * (1 - i * .17), tone(.08, 240, 140, 20) * env(.08, .002, .02)))
    return room(mix(L, *P), .1)
def squeak(): s = .26; f = 900 + 500 * np.sin(np.pi * T(s) / s) + 30 * np.sin(2 * np.pi * 38 * T(s)); p = 2 * np.pi * np.cumsum(f) / SR; return mix(.32, (.03, .5, (np.sin(p) + .5 * np.sin(2 * p) + .25 * np.sin(3 * p)) * np.sin(np.pi * T(s) / s) ** .7), (0, 1, felt()), (.03, .12, bp(nz(s), 2500, 8000) * np.sin(np.pi * T(s) / s)))
def formant(p, F, s): x = np.zeros(len(p)); saw = 2 * (p / (2 * np.pi) % 1) - 1; return sum(g * bp(saw, f * .86, f * 1.16) for f, g in F)
def honk(lo=1.): P = []; t = 0; \
    n = rng.integers(2, 4); \
    [P.append((i * r(.17, .22), 1, (lambda s: formant(2 * np.pi * np.cumsum((330 * lo * (1 + .22 * np.sin(np.pi * T(s) / s)) + 14 * np.sin(2 * np.pi * 70 * T(s)))) / SR, [(760 * lo, 1.6), (1350 * lo, 1.2), (2600, .5)], s) * np.sin(np.pi * np.minimum(1, T(s) / s)) ** .5)(r(.12, .17)))) for i in range(n)]; return room(sat(mix(.9, *P), 2), .14)
def hens(): P = [(r(0, .8), r(.4, 1), (lambda s, f: formant(2 * np.pi * np.cumsum(f * (1 + .5 * np.sin(np.pi * T(s) / s) ** 2)) / SR, [(1100, 1), (2300, .7)], s) * np.sin(np.pi * T(s) / s))(r(.05, .13), r(420, 640))) for _ in range(11)]; return room(mix(1.1, *P), .1)
def thunder(): L = 3.4; P = [(0, 1.1, bp(nz(.18), 1800) * env(.18, .0005, .03))]; P += [(i * .045 + r(0, .03), r(.4, 1), sweep(nz(.5), r(4000, 9000), 200, 6) * env(.5, .001, .06)) for i in range(6)]; P.append((.08, 1.3, sweep(nz(L - .1), 900, 40, 3) * env(L - .1, .05, .8) * (.7 + .3 * bp(nz(L - .1), None, 9) * 6))); return room(sat(mix(L, *P), 1.6), .3)
def splat(): return room(mix(.5, (0, 1, sweep(nz(.4), 2600, 180, 6) * env(.4, .003, .06)), (.02, .8, tone(.2, 240, 70, 18) * env(.2, .003, .05)), *[(r(.05, .3), .25, tone(.05, r(300, 800), r(200, 400), 20) * env(.05, .002, .012)) for _ in range(7)]), .08)
def whistle(): s = 1.05; f = 1750 * np.exp(-T(s) * .95) + 12 * np.sin(2 * np.pi * 7 * T(s)); p = 2 * np.pi * np.cumsum(f) / SR; return (np.sin(p) + .12 * np.sin(2 * p) + .1 * bp(nz(s), 900, 2600)) * np.minimum(1, T(s) / .12) * np.minimum(1, (s - T(s)) / .1) * .5
def loopy(x, f=.25): n = int(f * SR); w = np.linspace(0, 1, n); y = x[:-n].copy(); y[:n] = x[:n] * np.sqrt(w) + x[-n:] * np.sqrt(1 - w); return y
def engine(): # nine cylinders, two turns each, none of them quite the same
    n = int(SR * 1.44); y = np.zeros(n); P = 36; amp = [r(.72, 1.1) for _ in range(9)]; fr = [r(58, 76) for _ in range(9)]
    for k in range(P): 
        s = int(k / P * n + r(-60, 60)); L = int(n / P * 2.6); t = np.arange(L) / SR; q = k % 9; x = amp[q] * ((np.sin(2 * np.pi * fr[q] * t * (1 - t * 1.6)) + .5 * np.sin(2 * np.pi * fr[q] * 2.02 * t) + .3 * np.sin(2 * np.pi * fr[q] * 3.1 * t)) * np.exp(-t * 30) + .5 * rng.standard_normal(L) * np.exp(-t * 120) + .16 * rng.standard_normal(L) * np.exp(-t * 34)); np.add.at(y, (s + np.arange(L)) % n, x)
    y3 = np.tile(y, 3); y3 = bp(y3, 45, 4200) + .35 * bp(y3, 240, 420) + .25 * bp(y3, 900, 1500); return sat(y3[n:2 * n] / np.abs(y3).max() * 1.4, 1.4)
def kettle(): s = 2.25; f = 2350 + 26 * np.sin(2 * np.pi * 8 * T(s)) + 9 * np.sin(2 * np.pi * 4 * T(s)); p = 2 * np.pi * np.cumsum(f) / SR; return loopy((np.sin(p) + .5 * np.sin(p * 1.334) + .2 * np.sin(2 * p)) * .4 * (.85 + .15 * np.sin(2 * np.pi * 8 * T(s))) + .16 * bp(nz(s), 1800, 6500))
def wind(): s = 6.4; return loopy(bp(nz(s), 180, 1100, 1) * (.7 + .3 * np.sin(2 * np.pi * T(s) / 3.07)), .4)
def surf(): s = 9.0; e = (.5 + .5 * np.sin(2 * np.pi * T(s) / 4.3 - 1)) ** 2; return loopy(bp(nz(s), 90, 900, 1) * (.35 + .65 * e) + .5 * bp(nz(s), 1500, 7000, 1) * e ** 2, .4)
def rain(): s = 5.0; y = bp(nz(s), 1200, 9000, 1) * .35; \
    [y.__setitem__(slice(i, i + 300), y[i:i + 300] + r(.3, 1.4) * np.sin(2 * np.pi * r(1500, 5200) * np.arange(300) / SR) * np.exp(-np.arange(300) / 45)) for i in rng.integers(0, int(s * SR) - 400, 700)]; return loopy(y, .3)
def works(): s = 6.4; y = bp(nz(s), 50, 190) * .8 + .2 * np.sin(2 * np.pi * 50 * T(s)); P = [(0, 1, y)]; \
    [P.append((b * .8, .8 if b % 2 else 1, (sum(np.sin(2 * np.pi * f * T(.5)) for f in ((310, 742, 1190) if b % 2 else (190, 455, 830))) * env(.5, .001, .07) + bp(nz(.5), 900, 3000) * env(.5, .001, .02)) * .3)) for b in range(8)]; [P.append((b * .8 + .4, .5, bp(nz(.35), 1500, 6000) * env(.35, .05, .1))) for b in range(0, 8, 2)]; return loopy(mix(s, *P), .02)
def crick(): s = 5.0; y = np.zeros(int(s * SR)); \
    [y.__iadd__(g * np.sin(2 * np.pi * f * T(s)) * (np.sin(2 * np.pi * m * T(s)) > .2) * (np.sin(2 * np.pi * T(s) / p + h) > .1)) for f, g, m, p, h in ((4300, .4, 31, .83, 0), (4720, .3, 27, 1.0, 2), (3900, .2, 35, 1.25, 4))]; return loopy(bp(y, 2500, 8000), .3)
idx = {}; blob = b''
def put(k, x, lv, loop=0, kb=64):
    global blob
    x = x - x.mean(); 
    if not loop: m = min(len(x) // 3, int(.05 * SR)); x[-m:] *= np.linspace(1, 0, m)
    x = x / np.abs(x).max(); e = np.sqrt(np.convolve(x ** 2, np.ones(2205) / 2205, 'same')).max(); x = x * min(.96, lv / e)
    if loop: pad = int(.1 * SR); x = np.concatenate([x[-pad:], x, x[:pad]]) # the ends are cut off again when it is loaded
    p = '/tmp/_n.mp3'; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'libmp3lame', '-b:a', f'{kb}k', '-compression_level', '0', p], input=x.astype('f4').tobytes()); d = open(p, 'rb').read(); idx.setdefault(k, []).append([len(blob), len(d), loop and (len(x) - 2 * pad) / SR or 0]); blob += d
for i in range(4): put('shot', shot(0), .3)
for i in range(3): put('foe', shot(1), .24)
for i in range(4): put('boom0', boom(1.1, 0), .32, kb=80)
for i in range(3): put('boom1', boom(2.3, 1), .36, kb=80)
for i in range(2): put('boom2', boom(4.6, 2), .4, kb=80)
for i in range(3): put('flak', room(sat(mix(.5, (0, 1, sweep(nz(.5), 3200, 160, 8) * env(.5, .001, .05)), (0, 1, tone(.4, 190, 60, 14) * env(.4, .001, .07))), 2), .2), .22)
for i in range(3): put('hit', felt(), .2)
for i in range(3): put('crumple', crumple(), .22)
for i in range(3): put('ouch', squeak(), .24)
for i in range(3): put('honk', honk(), .22)
put('gertie', honk(.72), .3)
for i in range(2): put('hens', hens(), .16)
put('splash0', splash(0), .2); put('splash1', splash(1), .26)
for i in range(2): put('zap', thunder(), .36, kb=80)
for i in range(2): put('splat', splat(), .24)
put('whistle', whistle(), .14); put('engine', engine(), .3, 1, 80); put('kettle', kettle(), .16, 1); put('wind', wind(), .16, 1); put('surf', surf(), .18, 1); put('rain', rain(), .16, 1); put('works', works(), .16, 1); put('crick', crick(), .1, 1)
h = json.dumps(idx, separators=(',', ':')).encode(); out = os.path.join(HERE, '../audio/noise.bin'); open(out, 'wb').write(struct.pack('<I', len(h)) + h + blob); print(len(idx), 'kinds', os.path.getsize(out) / 1e6, 'MB')

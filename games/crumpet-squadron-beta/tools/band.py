# Crumpet Squadron Beta. Produced by Jack Orville Rose Jr. Packs the band: picks notes out of VSCO 2 Community Edition (CC0), trims, tunes, evens out and squeezes them into one file.
# python3 tools/band.py <folder with a clone of github.com/sgossner/VSCO-2-CE>
import sys, os, json, subprocess, io, tempfile, wave, struct
import numpy as np
SRC = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); SR = 44100
V = 'VSCO 1 Percussion/'
P = { # instrument: (folder, pattern, names, seconds, loudness)
 'tpt': ('Brass/Trumpet/susvib', 'Sum_SHTrumpet_susvib_%s_v2_rr1', 'F2 A2 C3 D#3 G3 A#3 D4 F4 A4', 2.3), 'tps': ('Brass/Trumpet/stac', None, '', .5), 'mut': ('Brass/Trumpet/straightM-sus', 'Sum_SHTrumpet_straightM-sus_%s_v3_rr1', 'A#2 D3 G3 A#3 D4 F4', 1.7),
 'tba': ('Brass/Tuba/stac', 'Tuba3_stac_%s_v2_rr1_Sum', 'A#0 D#1 A#1 A#2', .9), 'tbs': ('Brass/Tuba/sus', 'Tuba3_sus_%s_v2_rr1_Mid', 'A#0 D#1 F1 A#1 D2 F2', 1.8), 'tbn': ('Brass/Tenor Trombone/sus', 'tenortbn_sus_%s_v3_1', 'A#1 D2 F2 C3 F3', 2.0), 'hrn': ('Brass/F Horn/sus', 'MOHorn_sus_%s_v2_1', 'D#1 G1 A#1 D2 F2 A2 C3', 2.6),
 'cla': ('Woodwinds/Clarinet/susLong', 'DCClar_susLong_%s_v2_rr1_sum', 'D2 A#2 D3 A#3 D4 A#4 D5', 2.2), 'flu': ('Woodwinds/Flute/susvib', 'LDFlute_susvib_%s_v1_1', 'C3 E3 A3 C4 E4 A4 C5 E5', 2.3), 'pic': ('Woodwinds/Piccolo/Sus', 'piccolo_%s_sustain1', 'G4 C5 G5 C6', 1.4), 'obo': ('Woodwinds/Oboe/Vib', 'Oboe_Vib_%s_v3_Main', 'A#2 D3 F3 A#3 D4 F4', 2.2), 'bsn': ('Woodwinds/Bassoon/stac', 'PSBassoon_%s_v2_rr1', 'A#0 D1 A1 D#2 A2 E3', .7),
 'vln': ('Strings/Solo Violin/Arco Vib', 'LLVln_ArcoVib_%s_f', 'G3 C4 E4 A4 C5 E5 A5 C6', 2.0), 'str': ('Strings/Violin Section/susVib', 'VlnEns_susVib_%s_v2', 'G2 B2 D3 F#3 A3 C4 E4 G4 B4', 2.8), 'pvn': ('Strings/Violin Section/Pizz', 'VlnEns_Pizz_%s_v2_rr1', 'A2 D3 A3 C4 B4', .9), 'pvc': ('Strings/Cello Section/pizzT', 'pizzT_%s_v2_RR1', 'C1 E1 B1 F2 C3', 1.1), 'pcb': ('Strings/Solo Contrabass/Pizz', 'BKCtbss_Pizz_%s_v1_rr1', 'E0 C1 E1 A1 E2', 1.3), 'vcs': ('Strings/Cello Section/susvib', None, '', 2.4),
 'hrp': ('Strings/Harp', 'KSHarp_%s_mf', 'D2 C3 G3 D4 A4 E5 B5', 2.0), 'pno': ('Keys/Upright Nr1', 'UR1_%s_mf_RR1', 'G1 C2 G2 C3 G3 C4 G4 C5 G5 C6', 1.9), 'glk': ('Percussion/Glock', 'glock_medium_%s', 'G4 C5 G5 C6', 1.8), 'xyl': ('Percussion/Xylo', 'Xylo_Medium_%s_ff_01_far', 'G3 C4 G4 C5 G5', .7), 'mba': ('Percussion/Marimba', 'Marimba_hit_Outrigger_%s_loud_01', 'C2 G2 F3 C4 G4', 1.2), 'org': ('Keys/Organ/Loud', 'Rode_Man3Open_%s', '13 19 25 31 37 43 49', 2.0),
 'tmp': ('Percussion/Timpani', 'Timpani%s_Hit_v3_rr1_Sum', '1 2 3 4', 1.8) }
D = { # drums and oddments: one recording each
 'sn1': V + 'drums/snare/drum3_marching/snare3_f_1', 'sn2': V + 'drums/snare/drum3_marching/snare3_mp_1', 'sn3': V + 'drums/snare/drum3_marching/snare3_p_2', 'sn4': V + 'drums/snare/drum3_marching/snare3_f_2', 'rim': V + 'drums/snare/drum3_marching/snare3_rimshot_f_1', 'clk': V + 'drums/snare/drum3_marching/snare3_click_1',
 'bd1': V + 'drums/bass/bdrum_f_1', 'bd2': V + 'drums/bass/bdrum_muted_mf_1', 'cr1': V + 'varMetal/Cymbals/clash/crash_hit_ff_tight', 'cr2': V + 'varMetal/Cymbals/clash/crash_hit_mp_loose', 'sus': V + 'varMetal/Cymbals/susp/susp_hit_softmall_roll2_cresc', 'hat': V + 'varMetal/Cymbals/clash/crash_hit_ff_verytight', 'tri': V + 'varMetal/triangle/1/triangle1_hit_mp', 'trm': V + 'varMetal/triangle/1/triangle1_hit_mp_muted1',
 'cow': V + 'varMetal/various/cowbell_mf_1', 'ag1': V + 'varMetal/various/agogoBell_mf1', 'ag2': V + 'varMetal/various/agogoBell2_mf_1', 'slg': V + 'varMetal/various/sleighbell1_hit_1', 'cab': V + 'varMetal/various/cabasa_2', 'brk': V + 'varMetal/various/brake_mf_1', 'flx': V + 'varMetal/various/flexatone_long', 'flf': V + 'varMetal/various/flexatone_fast', 'btr': V + 'varMetal/various/bell_tree_scrape1', 'fcy': V + 'varMetal/various/Fing_Cymb',
 'clv': V + 'varWood/claves_mf', 'gui': V + 'varWood/guiro_short', 'gul': V + 'varWood/guiro_long', 'sl0': V + 'varWood/slitdrum0_mp_1', 'sl1': V + 'varWood/slitdrum1_mp_1', 'sl2': V + 'varWood/slitdrum2_mp_1', 'shk': V + "varWood/Camo's Shaker/shake2", 'bg1': V + 'drums/other/Bongos/HighBongo1', 'bg2': V + 'drums/other/Bongos/LowBongo1', 'tom': V + 'drums/tenor/tenor_lower/' , 'gng': V + 'varMetal/Gong/gong/', 'tr1': 'Percussion/Timpani/Rolls/Timpani3_Roll_v3_rr1_Sum' }
ALL = subprocess.run(['git', '-C', SRC, 'ls-tree', '-r', '--name-only', 'HEAD'], capture_output=True, text=True).stdout.split('\n')
def find(p):
    if p + '.wav' in ALL: return p + '.wav'
    b = os.path.basename(p); d = p.split('/')[0]; L = [q for q in ALL if q.endswith('.wav') and (q.startswith(p) if p.endswith('/') else os.path.basename(q) == b + '.wav' and q.startswith(d))]
    return L[len(L) // 2] if L else None
def read(path):
    raw = subprocess.run(['git', '-C', SRC, 'show', 'HEAD:' + path], capture_output=True).stdout; t = tempfile.NamedTemporaryFile(suffix='.wav', delete=False); t.write(raw); t.close()
    o = subprocess.run(['ffmpeg', '-v', 'error', '-i', t.name, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout; os.unlink(t.name); return np.frombuffer(o, 'f4').copy()
def trim(x, sec):
    a = np.abs(x); pk = a.max(); i = max(0, int(np.argmax(a > pk * .035)) - int(.004 * SR)); x = x[i:i + int(sec * SR)]; n = min(len(x), int(.003 * SR)); x[:n] *= np.linspace(0, 1, n); m = min(len(x) // 2, int(min(.35, sec * .3) * SR)); x[-m:] *= np.linspace(1, 0, m) ** 1.5; return x
def pitch(x, guess, offs=(-24, -12, 0, 12, 24)):
    s = x[int(.12 * SR):int(.12 * SR) + 16384] if len(x) > .5 * SR else x[int(.03 * SR):]; s = s * np.hanning(len(s)); n = 1 << 17; S = np.abs(np.fft.rfft(s, n)) ** 2; ac = np.fft.irfft(S, n)[:n // 2]; best = (0, guess)
    for o in offs:
        f = 440 * 2 ** ((guess + o - 69) / 12); lo, hi = SR / (f * 1.06), SR / (f / 1.06)
        if hi >= len(ac) or lo < 8: continue
        k = int(lo) + int(np.argmax(ac[int(lo):int(hi) + 1])); 
        if k < 1: continue
        y0, y1, y2 = ac[k - 1], ac[k], ac[k + 1]; d = float(np.clip((y0 - y2) / (2 * (y0 - 2 * y1 + y2) + 1e-12), -1, 1)); h = sum(S[int(round(j * SR / (k + d) * n / SR)) - 2:int(round(j * SR / (k + d) * n / SR)) + 3].max() if j * SR / (k + d) < SR / 2.1 else 0 for j in (1, 2, 3)); sc = y1 / ac[0] * (1 + .35 * np.log10(h / S.max() + 1e-3)) - (0.04 if o < 0 else 0)
        if sc > best[0]: best = (sc, 69 + 12 * np.log2(SR / (k + d) / 440))
    return best[1]
N = {'C': 0, 'C#': 1, 'D': 2, 'D#': 3, 'E': 4, 'F': 5, 'F#': 6, 'G': 7, 'G#': 8, 'A': 9, 'A#': 10, 'B': 11}
OCT = {'pno': 12, 'glk': 12, 'xyl': 12, 'pic': 12, 'vln': 12, 'org': 0}
idx = {}; blob = b''
def put(name, x, root, kbps=72):
    global blob
    p = '/tmp/_b.mp3'; pr = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'libmp3lame', '-b:a', f'{kbps}k', '-compression_level', '0', p], input=x.astype('f4').tobytes(), capture_output=True); d = open(p, 'rb').read(); idx.setdefault(name, []).append([len(blob), len(d), None if root is None else round(root, 2)]); blob += d
def level(x, target=.16):
    e = np.sqrt(np.convolve(x ** 2, np.ones(4096) / 4096, 'same')).max(); x = x * (target / max(e, 1e-6)); p = np.abs(x).max(); return x * min(1, .94 / p)
for name, (d, pat, notes, sec) in P.items():
    if pat is None:
        if name == 'tps': files = [(n, f'{d}/{q}') for n in ('F2', 'A2', 'C3', 'D#3', 'G3', 'A#3', 'D4', 'F4') for q in [next((os.path.basename(z) for z in ALL if z.startswith(d + '/') and f'_{n}_' in z and 'v2' in z), None)] if q]
        else: files = [(n, f'{d}/{q}') for n in ('C1', 'E1', 'G1', 'B1', 'D2', 'F2', 'A2', 'C3', 'E3') for q in [next((os.path.basename(z) for z in ALL if z.startswith(d + '/') and f'_{n}_' in z and 'v2' in z), None)] if q]
    else: files = [(n, f'{d}/{pat % n}.wav') for n in notes.split()]
    got = []
    for n, f in files:
        if f not in ALL: q = find(f[:-4]); 
        else: q = f
        if not q: print('  no', f); continue
        x = trim(read(q), sec)
        if name == 'org': g = 24 + int(n) - 1
        elif name == 'tmp': g = 38 + int(n) * 3
        else: k = n[:-1]; g = N[k] + 12 * (int(n[-1]) + 1 + 1) - (12 if OCT.get(name) else 0)
        got.append([n, x, g, pitch(x, g)])
    if not got: continue
    vote = [int(round((r - g) / 12)) * 12 for _, _, g, r in got]; off = max(set(vote), key=vote.count) # the notes of one instrument agree on their octave
    for q in got: q[3] = pitch(q[1], q[2], (off,)); q[3] = q[3] if abs(q[3] - q[2] - off) < 1.2 and name != 'glk' else q[2] + off; put(name, level(q[1], .15 if sec > 1 else .2), q[3])
    got = [f'{n}>{r:.1f}' for n, _, _, r in got]
    print(name, len(got), ' '.join(got))
for name, p in D.items():
    q = find(p)
    if not q: print('  no', p); continue
    x = read(q); sec = {'sus': 3.2, 'cr1': 1.6, 'cr2': 2.2, 'gng': 3.4, 'btr': 2.2, 'tr1': 2.6, 'flx': 1.8, 'tri': 1.4}.get(name, .9); put(name, level(trim(x, sec), .2), None, 80)
print('drums', len([1 for k in D if k in idx])); h = json.dumps(idx, separators=(',', ':')).encode(); out = os.path.join(HERE, '../audio/band.bin'); open(out, 'wb').write(struct.pack('<I', len(h)) + h + blob); print(os.path.getsize(out) / 1e6, 'MB')

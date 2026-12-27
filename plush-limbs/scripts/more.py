"""Extra anatomy: insect legs, claws, fins, flukes, tails, shells, tentacle clusters, bat wings."""
from hands import *
def flatc(c): return c if callable(c) else flat(c)
def bands(a, b, n=4., ax=1, w=.5, e=.06, wob=.12, off=0.):
    a, b = C(a), C(b); return lambda P: mix(np.broadcast_to(a, P.shape), np.broadcast_to(b, P.shape), ss(w-e, w+e, .5+.5*np.sin(P[:, ax]*n*np.pi+off+wob*8*(fbm(P, 2, 3)-.5))))
def under(top, bot, u0=.36, u1=.44): 
    t, b = flatc(top), flatc(bot); return lambda P: mix(b(P), t(P), ss(u0, u1, P[:, 2]))
def edge(inner, rim, f0=.6, f1=.8, c=(0, -.4)):
    a, b = flatc(inner), flatc(rim); return lambda P: mix(a(P), b(P), ss(f0, f1, np.hypot(P[:, 0]-c[0], P[:, 1]-c[1])+.12*(fbm(P, 3, 5)-.5)))
def build(segs, parts, pose='stand', extra=None):
    """segs: (id, label, parent, a, b, ra, rb, part, group, kind[, flat]); parts: name -> (color, pile, blend, opts)"""
    F = Foot(pose); S = {}
    for s in segs:
        id, lab, par, a, b, ra, rb, pt, g, kind = s[:10]; fl = s[10] if len(s) > 10 else 1.; c = cone(a, b, ra, rb, fl); F.bone(id, lab, par, a, b, max(ra, rb), kind, c, g); S.setdefault(pt, []).append((id, c))
    for n, (col, pile, k, o) in parts.items():
        fs = [c for _, c in S.get(n, [])]+(extra or {}).get(n, []); ids = [i for i, _ in S.get(n, [])]; o = dict(o); bn = o.pop('bones', None); F.add(Part(U(*fs, k=k), col, pile, n, **o), bn or ids)
    return F

def bugleg(c, c2=None, foot='#3a2f2b', r=.15, femur=.21, jump=False, pile=.03, knee=2.0, long=1.0, basket=None, rough=.25, claws=True, pads=None, spikes=0):
    c2 = c2 or c; L = long; fr = .33 if jump else femur; kn = (0, .05, 2.5 if jump else knee)
    segs = [('coxa', 'Hip', None, (0, -.95, 1.05), (0, -.72, 1.12), r*1.7, r*1.35, 'Upper leg', 'Hip', 'joint'), ('fem', 'Thigh', 'coxa', (0, -.68, 1.14), kn, fr if jump else r*1.2, r*.8 if jump else fr*.8, 'Upper leg', 'Thigh', 'joint'),
            ('tib', 'Shin', 'fem', (0, .1, kn[2]-.06), (0, .52*L+.1, .62), r*.95, r*.8, 'Lower leg', 'Shin', 'joint'), ('ta1', 'Foot, base', 'tib', (0, .54*L+.1, .56), (0, .78*L+.1, .26), r*.85, r*.8, 'Lower leg', 'Foot', 'toe'), ('ta2', 'Foot, tip', 'ta1', (0, .80*L+.1, .24), (0, 1.16*L+.1, r*.85), r*.8, r*.72, 'Lower leg', 'Foot', 'toe')]
    ex = {}; parts = {'Upper leg': (c, pile, .05, dict(rough=rough)), 'Lower leg': (c2, pile, .035, dict(rough=rough))}
    if basket: ex['Pollen'] = [ell((.12, .38, 1.15), (.24, .26, .36))]; parts['Pollen'] = (basket, .06, .02, dict(bones=['tib']))
    if spikes: ex['Spines'] = [cone((0, .1+.42*L*t+.09, kn[2]-.06-(kn[2]-.7)*t), (0, .1+.42*L*t-.22, kn[2]-.16-(kn[2]-.7)*t), .05, .012) for t in np.linspace(.15, .9, spikes)]; parts['Spines'] = (foot, 0, .01, dict(bones=['tib'], res=.012))
    if pads: ex['Toe pad'] = [ell((0, 1.24*L+.1, r*.75), (r*1.25, r*1.25, r*.75))]; parts['Toe pad'] = (pads, .03, .01, dict(bones=['ta2']))
    F = build(segs, parts, extra=ex)
    if claws:
        cs = []
        for sg, g in ((-1, 'Inner hook'), (1, 'Outer hook')):
            p = (sg*r*.45, 1.2*L+.12, r*.9); ck = claw(p, (sg*.55, 1, .3), .3, r*.42, -1.5); F.bone('k'+str(sg), g, 'ta2', p, (sg*.2, 1.42*L+.1, r*.9), r*.5, 'claw', ck, g); cs.append(ck)
        F.add(Part(U(*cs, k=.004), foot, 0, 'Hooks', res=.012), ['k-1', 'k1'])
    return F
def mantis(c, spine='#6e5a2c'):
    segs = [('coxa', 'Shoulder', None, (0, -.75, .5), (0, -.35, 1.5), .19, .17, 'Arm', 'Shoulder', 'joint'), ('fem', 'Upper arm', 'coxa', (0, -.3, 1.6), (0, .75, 2.05), .2, .17, 'Arm', 'Upper arm', 'joint'), ('tib', 'Forearm', 'fem', (0, .82, 2.0), (0, .25, 1.15), .15, .09, 'Forearm', 'Forearm', 'toe'), ('hook', 'Hook', 'tib', (0, .22, 1.1), (0, -.02, .85), .08, .025, 'Spines', 'Hook', 'claw'), ('ta', 'Foot, base', 'tib', (0, .33, 1.08), (0, .6, .72), .07, .06, 'Forearm', 'Foot', 'toe'), ('tb', 'Foot, tip', 'ta', (0, .6, .72), (0, .74, .38), .06, .05, 'Forearm', 'Foot', 'toe')]
    F = build(segs, {'Arm': (c, .03, .05, {}), 'Forearm': (c, .025, .02, {}), 'Spines': (spine, 0, .01, dict(res=.013))}); sp1 = [cone((s*.07, -.1+.75*t, 1.52+.32*t), (s*.1, -.02+.75*t, 1.22+.32*t), .05, .012) for t in np.linspace(.1, .95, 6) for s in (-1, 1)]
    F.add(Part(U(*sp1, k=.004), spine, 0, 'Arm spines', res=.013), ['fem']); return F
def pincer(c, tip=None, r=.52, pile=.03, teeth='#f7ead6', fat=1., arm=None, slim=1.):
    arm = arm or c; a = .2*fat; tip = tip or c
    segs = [('sh', 'Shoulder', None, (.12, -1.75, .45), (.3, -1.25, .45), a, a*1.05, 'Arm', 'Shoulder', 'joint'), ('el', 'Elbow', 'sh', (.28, -1.12, .45), (.02, -.72, .45), a*.95, a*1.15, 'Arm', 'Elbow', 'joint'), ('palm', 'Wrist', 'el', (0, -.45, .45), (.03, .1, .45), r*.72*fat, r*.82*fat, 'Claw', 'Wrist', 'joint', .72),
            ('f1', 'Fixed finger, base', 'palm', (.22*fat, .25, .45), (.44*fat*slim, .72, .45), r*.5*fat*slim, r*.36*fat*slim, 'Claw', 'Fixed finger', 'toe', .8), ('f2', 'Fixed finger, tip', 'f1', (.44*fat*slim, .72, .45), (.26*fat*slim, 1.25, .45), r*.36*fat*slim, .05, 'Claw', 'Fixed finger', 'toe', .8),
            ('m1', 'Pincer, base', 'palm', (-.26*fat, .2, .45), (-.44*fat*slim, .66, .45), r*.36*fat*slim, r*.31*fat*slim, 'Pincer', 'Pincer', 'toe', .8), ('m2', 'Pincer, tip', 'm1', (-.44*fat*slim, .66, .45), (-.12*fat, 1.12, .45), r*.31*fat*slim, .045, 'Pincer', 'Pincer', 'toe', .8)]
    te = [ell(((.27-.0*t)*fat*slim-.02, .5+t*.55, .45), (.06, .07, .06)) for t in np.linspace(0, 1, 5)]; tm = [ell(((-.2+.03*t)*fat*slim, .5+t*.45, .45), (.05, .06, .05)) for t in np.linspace(0, 1, 4)]
    col = lambda b: (lambda P: mix(flatc(b)(P), flatc(tip)(P), ss(.75, .95, P[:, 1])))
    F = build(segs, {'Arm': (arm, pile, .06, {}), 'Claw': (col(c), pile, .1, {}), 'Pincer': (col(c), pile, .05, {})}, 'sole'); F.add(Part(U(*te, k=.01), teeth, 0, 'Teeth', res=.013), ['f1', 'f2']); F.add(Part(U(*tm, k=.01), teeth, 0, 'Pincer teeth', res=.013), ['m1', 'm2']); return F

def fluke(c, up=1., lo=1., span=1.35, sweep=.1, r=.26, stock=.42, pile=.035, round_=0, th=.38, tip=.05, name='Tail'):
    segs = [('leg', 'Tail base', None, (0, -1.7, .4), (0, -1.1, .4), stock*1.1, stock*.85, name, 'Tail base', 'joint', .85), ('t2', 'Tail middle', 'leg', (0, -1.1, .4), (0, -.5, .4), stock*.85, stock*.6, name, 'Tail middle', 'joint', .8), ('t3', 'Tail joint', 't2', (0, -.5, .4), (0, 0, .4), stock*.6, r*1.1, name, 'Tail joint', 'joint', .7)]
    for s, g, k in ((-1, 'Left lobe', up), (1, 'Right lobe', lo)):
        p = [(s*.06, -.02, .4), (s*.36*span*k, .3, .4), (s*.74*span*k, .46+.06*sweep, .4), (s*1.0*span*k, .38+sweep*k, .4)]; rr = [r*1.15, r*1.1, r*.8, tip]
        if round_: p = [(s*.1, 0, .4), (s*.3, .4, .4), (s*.32, .85, .4), (s*.14, 1.2, .4)]; rr = [r*1.3, r*1.7, r*1.6, r*1.1]
        for j in range(3): segs.append((f'{g[0]}{j}', f'{g}, {["base", "middle", "tip"][j]}', 't3' if j == 0 else f'{g[0]}{j-1}', p[j], p[j+1], rr[j], rr[j+1], name, g, 'toe', th))
    return build(segs, {name: (c, pile, .13, {})}, 'wing')
def fan(angs, lens, c, base=.3, r=.1, th=.1, pile=.025, web=.97, labels=None, claws=None, pose='wing', sc=1.45, rough=.18):
    lb = labels or [f'Ray {i+1}' for i in range(len(angs))]; F = flipper(list(zip(lb, angs, lens, [r]*len(angs))), c, claws, base, th, pile, web, pose=pose, rough=rough, sc=sc); return F
def fishtail(c, fork=.25, spread=44, ln=1.15, n=5, base=.3, r=.1, pile=.025, web=.96):
    a = np.linspace(-spread, spread, n); L = [ln*(1-fork+fork*abs(x)/spread*1.6) for x in a]; return fan(a, L, c, base, r, pile=pile, web=web, sc=2.2, labels=[f'Tail ray {i+1}' for i in range(n)])
def pecfin(c, ln=1.2, spread=(-14, 40), n=4, base=.24, r=.1, taper=.55, pile=.025, web=.97, th=.13):
    a = np.linspace(*spread, n); return fan(a, [ln*(1-taper*i/(n-1)) for i in range(n)], c, base, r*.8, th=th, pile=pile, web=max(web, .97)+.07, sc=6)
def bugwing(c, lens=(2.0, 2.05, 1.8, 1.35), spread=(-6, 62), r=.05, base=.13, th=.07, pile=.012, web=.985, lab='Wing vein'):
    n = len(lens); return fan(np.linspace(*spread, n), lens, c, base, r, th, pile, web, [f'{lab} {i+1}' for i in range(n)])
def batwing(c, arm, lens=(2.2, 2.25, 1.9, 1.5), spread=(-8, 82), claw_c='#2c2624', r=.075, pile=.03, base=.2):
    n = len(lens); F = flipper(list(zip([f'Finger {i+1}' for i in range(n)], np.linspace(*spread, n), lens, [r]*n)), c, None, base, .07, pile, .97, pose='wing')
    a, b = A(-.12, -.32, .4), A(-.42, -.02, .46); t = cone(a, b, .09, .075); F.bone('th', 'Thumb', 'ball', a, b, .1, 'toe', t, 'Thumb'); F.parts[0].sdf = U(F.parts[0].sdf, t, k=.05); ck = claw(b+A(-.03, .04, 0), (-.5, 1, .2), .24, .05, -.8); F.bone('thc', 'Thumb, claw', 'th', b, b+A(-.1, .2, 0), .06, 'claw', ck, 'Thumb'); F.add(Part(ck, claw_c, 0, 'Claw', res=.011), ['thc']); return F
def hooktoes(c, claws, cuff, n=5, r=.09): return longtoes([(NAMES[n][i], a, .62, r, .2) for i, a in enumerate(np.linspace(-42, 42, n))], c, claws, .13, 1.5, .3, body_r=.2, cuff=cuff, cuff_r=.34, cuffu=1.05, cuffp=.1, nseg=2)

COIL = [(-.15, 0, 2.25), (-.36, 0, 1.68), (-.36, .02, 1.16), (-.12, .05, .74), (.3, .08, .5), (.76, .1, .5), (1.13, .1, .76), (1.2, .1, 1.12), (.98, .1, 1.36), (.72, .1, 1.24)]
WAVE = [(-.9, 0, .35), (-.55, 0, .42), (-.3, 0, .75), (-.25, 0, 1.2), (-.02, 0, 1.55), (.35, 0, 1.55), (.6, 0, 1.25), (.62, 0, .85), (.85, 0, .55), (1.25, 0, .55)]
HANG = [(0, 0, 2.7), (.12, .04, 2.3), (-.1, .06, 1.9), (.12, .04, 1.5), (-.1, 0, 1.1), (.1, .02, .7), (-.02, .05, .3)]
RISE = [(0, -.2, .3), (-.25, -.1, .65), (-.3, 0, 1.1), (-.05, .05, 1.45), (.28, .08, 1.75), (.34, .08, 2.15), (.1, .08, 2.45)]
UP = [(0, 0, .2), (-.03, 0, .6), (0, .02, 1.0), (.06, .04, 1.4), (.14, .08, 1.78), (.26, .12, 2.1)]
def tail(c, path=None, r0=.4, end=None, end_c='#d9c49a', pile=.03, name='Tail', rend=None):
    F = tentacle(flatc(c), None, path or WAVE, r0, pile=pile, name=name); last = F.bones[-1]; p, d = last['tail'], last['tail']-last['head']; d = d/np.linalg.norm(d); r = last['r']*.55
    if end:
        if end == 'rattle': q = [ell(p+d*(.12+.17*i), (.17-.016*i,)*3) for i in range(5)]; tl = p+d*.85; lab = 'Rattle'
        elif end == 'ball': q = [ell(p+d*.2, (.28,)*3)]; tl = p+d*.4; lab = 'Lure'
        elif end == 'eye': q = [ell(p+d*.12, (.19,)*3)]; tl = p+d*.25; lab = 'Eye'
        elif end == 'stinger': q = [ell(p+d*.14, (.24, .2, .24)), claw(p+d*.28, d, .55, .12, 1.0)]; tl = p+d*.7; lab = 'Stinger'
        elif end == 'disc': q = [ell(p+d*.08, (.34, .34, .34)), ]; tl = p+d*.3; lab = 'Sucker'
        elif end == 'paddle': q = [ell(p+d*.3, (.3, .1, .3))]; tl = p+d*.6; lab = 'Paddle'
        elif end == 'spike': q = [claw(p-d*.05, d, .5, .09, .2)]; tl = p+d*.45; lab = 'Spike'
        elif end == 'pinch': q = [claw(p, d+A(.5, 0, .5), .4, .09, -.3, -.6), claw(p, d+A(-.5, 0, -.5), .4, .09, .3, .6)]; tl = p+d*.4; lab = 'Claw'
        s = U(*q, k=.03); s = inter(s, lambda P: -(np.linalg.norm(P-(p+d*.02), axis=-1)-.12), .05) if end == 'disc' else s
        F.bone('end', lab, F.bones[-1]['id'], p, tl, .2, 'claw' if end != 'eye' else 'toe', s, lab); F.add(Part(s, end_c, .03 if end in ('ball', 'eye', 'disc', 'paddle') else 0, lab, res=.016), ['end'])
        for q in F.parts[:1]: q.bones = [b['id'] for b in F.bones if b['id'] != 'end']
    return F
def ribbon(c, frill=None, n=8, w=.42, th=.3, pile=.03):
    segs = [(f's{i}', f'Tail joint {i+1}', f's{i-1}' if i else None, (.22*np.sin(i*1.0), -1.7+.4*i, .4), (.22*np.sin((i+1)*1.0), -1.7+.4*(i+1), .4), w*(1-.75*(i/n)**1.6), w*(1-.75*((i+1)/n)**1.6), 'Tail', f'Tail {"base" if i < 3 else "middle" if i < 6 else "tip"}', 'toe' if i else 'joint', th if not frill else .85) for i in range(n)]
    P = {'Tail': (c, pile, .1, {})}; ex = {}
    if frill: ex['Fin'] = [cone(A(*s[3]), A(*s[4]), s[5]*1.55, s[6]*1.7, .13) for s in segs]; P['Fin'] = (frill, .02, .08, dict(bones=[s[0] for s in segs]))
    return build(segs, P, 'wing', ex)
def cluster(n, ln, r, c, tip=None, base='#c9a27a', base_r=.62, spread=.75, curl=.35, pile=.03, tr=.7, joints=3, lab='Tentacle', baseh=.42, taper=.6, ball=0):
    F = Foot('stand'); b0 = ell((0, 0, baseh*.55), (base_r, base_r, baseh)); F.bone('base', 'Base', None, (0, 0, .05), (0, 0, baseh), base_r, 'joint', b0); T = []; tips = []
    m = 1 if n < 6 else n//3; k0 = 0
    for i in range(n):
        inner = i < m; cnt = m if inner else n-m; a = 2*np.pi*((i if inner else i-m)/cnt)+(.4 if inner else 0); rad = (.0 if cnt == 1 else .22) if inner else base_r*.72; tilt = spread*(.35 if inner else 1); d = A(np.sin(a)*tilt, np.cos(a)*tilt, 1.); d /= np.linalg.norm(d)
        p = A(np.sin(a)*rad, np.cos(a)*rad, baseh*(1.35 if inner else 1.05)); par = 'base'; g = f'{lab} {i+1}'; L = ln*(1.1 if inner else 1)
        for j in range(joints):
            e = d+A(np.sin(a), np.cos(a), .0)*curl*(j-.3); e /= np.linalg.norm(e); q = p+e*L/joints; ra, rb = r*(1-(1-tr)*j/joints), r*(1-(1-tr)*(j+1)/joints); s = cone(p, q, ra, rb); F.bone(f't{i}{"abcd"[j]}', f'{g}, {["base", "middle", "tip", "end"][j]}', par, p, q, ra, 'toe', s, g); par = f't{i}{"abcd"[j]}'; T.append(s); p = q; d = e
        if ball: T.append(ell(p, (r*ball,)*3))
        tips.append(p)
    tips = np.array(tips); body = U(U(*T, k=.05), k=.05); tc = tip and C(tip)
    F.add(Part(b0, base, .035, 'Base'), ['base']); F.add(Part(body, (lambda P: mix(flatc(c)(P), np.broadcast_to(tc, P.shape), ss(ln*.42, ln*.2, np.min(np.linalg.norm(P[:, None]-tips[None], axis=2), 1)))) if tip else c, pile, lab+'s'), [b['id'] for b in F.bones if b['id'] != 'base']); return F
def shell(c, inside, rib=9, pearl=None, ruffle=0, pile=.02, tongue='#f2c7b2'):
    F = Foot('stand'); 
    def valve(sg):
        o = ell((0, 0, .62), (1.12, .98, .58)); i = ell((0, .02, .62), (1.02, .88, .46))
        def f(P):
            a = np.arctan2(P[..., 0], P[..., 1]+.95); d = np.maximum(o(P)-.035*np.cos(a*rib*2)*ss(-.9, .2, P[..., 1]), -i(P)); return np.maximum(d, sg*(.62+.05*ruffle*np.sin(P[..., 0]*7)-P[..., 2])+.015)
        f.box = (A(-1.2, -1.05, 0), A(1.2, 1.1, 1.3)); return f
    lo, up = valve(-1), valve(1); fl = ell((0, .05, .58), (.95, .82, .17)); tg = cone((0, .3, .62), (0, .95, .62), .24, .14, .6)
    F.bone('lower', 'Lower shell', None, (0, -.85, .55), (0, .6, .2), .6, 'joint', lo); F.bone('upper', 'Upper shell', 'lower', (0, -.92, .64), (0, .5, 1.1), .6, 'toe', up); F.bone('body', 'Soft body', 'lower', (0, -.5, .55), (0, .4, .6), .5, 'pad', fl); F.bone('ta', 'Foot, base', 'body', (0, .3, .62), (0, .65, .62), .24, 'toe', cone((0, .3, .62), (0, .65, .62), .24, .19, .6), 'Foot'); F.bone('tb', 'Foot, tip', 'ta', (0, .65, .62), (0, .98, .62), .18, 'toe', cone((0, .65, .62), (0, .95, .62), .19, .14, .6), 'Foot')
    F.add(Part(lo, c, pile, 'Lower shell', res=.022), ['lower']); F.add(Part(up, c, pile, 'Upper shell', res=.022), ['upper']); F.add(Part(fl, inside, .02, 'Soft body'), ['body']); F.add(Part(tg, tongue, .02, 'Foot'), ['ta', 'tb'])
    if pearl: b = ell((-.42, .35, .8), (.17,)*3); F.bone('pearl', 'Pearl', 'body', (-.42, .35, .7), (-.42, .35, .95), .17, 'claw', b); F.add(Part(b, pearl, 0, 'Pearl', res=.015), ['pearl'])
    F.open = 1; return F
def slug(c, sole, stalk=True, eye='#2a2422', pile=.03, saddle=None):
    n = 7; r = [.24, .36, .43, .45, .43, .38, .33, .27]; f = np.linspace(-1.5, 1.0, n+1); u = [.12, .2, .27, .3, .3, .32, .42, .6]
    segs = [(f's{i}', f'Foot joint {i+1}', f's{i-1}' if i else None, (0, f[i], u[i]), (0, f[i+1], u[i+1]), r[i], r[i+1], 'Body', 'Foot back' if i < 3 else 'Foot middle' if i < 5 else 'Head', 'toe' if i else 'joint') for i in range(n)]
    if stalk:
        for s, g in ((-1, 'Inner eye stalk'), (1, 'Outer eye stalk')): segs += [(f'e{s}a', g+', base', 's6', (s*.13, 1.02, .8), (s*.24, 1.12, 1.15), .08, .065, 'Body', g, 'toe'), (f'e{s}b', g+', tip', f'e{s}a', (s*.24, 1.12, 1.15), (s*.34, 1.2, 1.5), .065, .06, 'Body', g, 'toe')]
    F = build(segs, {'Body': (c, pile, .1, {})}); b = F.parts[0]; b.sdf = inter(b.sdf, above(.06), .06); sk = ell((0, -.25, .06), (.56, 1.35, .075)); F.add(Part(sk, sole, .015, 'Sole'), [f's{i}' for i in range(n)])
    if stalk: F.add(Part(U(ell((-.35, 1.21, 1.56), (.12,)*3), ell((.35, 1.21, 1.56), (.12,)*3), k=.001), eye, 0, 'Eyes', res=.014), ['e-1b', 'e1b'])
    return F
def stararm(c, suck, n=5, r0=.5, bumps=None, pile=.05):
    r = [r0*(1-.72*(i/n)**1.2) for i in range(n+1)]; segs = [(f's{i}', f'Arm joint {i+1}', f's{i-1}' if i else None, (0, -1.1+.46*i, .45), (0, -1.1+.46*(i+1), .45), r[i], r[i+1], 'Arm', 'Arm base' if i < 2 else 'Arm middle' if i < 4 else 'Arm tip', 'toe' if i else 'joint', .75) for i in range(n)]
    F = build(segs, {'Arm': (c, pile, .1, {})}, 'sole'); su = []
    for t in np.linspace(.2, n-.25, 12):
        i = int(t); rr = r[i]+(r[i+1]-r[i])*(t-i)
        for w in (-1, 1): su.append(ell((w*rr*.36, -1.1+.46*t, .45-rr*.68), (rr*.17+.015,)*3))
    F.add(Part(U(*su, k=.003), suck, .015, 'Tube feet', res=.015), [f's{i}' for i in range(n)]); return F
def spiky(F, c, n=26, ln=.4, r=.07, seed=3, zone=lambda p: p[2] > .5):
    """rows of soft spikes on the first part, following the skeleton"""
    g = np.random.default_rng(seed); p = F.parts[0]; p.res = .03; p.build(); idx = g.permutation(len(p.v)); pts = []
    for i in idx:
        if len(pts) >= n: break
        if zone(p.v[i]) and all(np.linalg.norm(p.v[i]-q) > .24 for q, _ in pts): pts.append((p.v[i], p.n[i]))
    p.res = .024; del p.vol; F.add(Part(U(*[cone(a-b*.05, a+b*ln, r, .015) for a, b in pts], k=.001), c, 0, 'Spikes', res=.016)); return F

"""Heads with moving eyes, eyelids, jaws, ears, horns and trunks. Unit head: skull radius about 1, center at 0, facing +f."""
from bodies import *
Hs = {}
FAM = dict(
 cat=dict(mz=(.12, .42, .30, -.28), ear=('tri', .62, '#f2b3a6'), eye=(.24, .42, .16, '#8fbf4a', .2), nose=(.13, '#e88a86'), pads=1, wh=1), dog=dict(mz=(.55, .40, .34, -.24), ear=('tri', .6, '#d9a89a'), eye=(.19, .38, .2, '#5a3a24', .12), nose=(.19, '#231d1d')),
 bear=dict(mz=(.42, .44, .36, -.26), ear=('round', .36, None), eye=(.15, .4, .2, '#3a2a20', .1), nose=(.22, '#231d1d')), must=dict(mz=(.3, .38, .28, -.24), sk=(.95, 1.05, .82), ear=('round', .27, None), eye=(.17, .4, .16, '#241c1a', .08), nose=(.15, '#3a2a28'), wh=1),
 rod=dict(mz=(.32, .36, .30, -.26), ear=('round', .34, '#eab0a6'), eye=(.2, .5, .16, '#1f1819', .05), nose=(.11, '#d98a86'), wh=1, teeth='#fbf3df'), ung=dict(mz=(.75, .42, .40, -.3), sk=(.82, .95, .92), ear=('leaf', .62, '#e6b8a8'), eye=(.18, .6, .2, '#3a2418', .15), nostril=1),
 ape=dict(mz=(.2, .52, .42, -.36), sk=(.95, .95, .95), ear=('side', .32, None), eye=(.18, .3, .1, '#6a3f22', .15), nostril=1, skin=1), bird=dict(beak=(.55, .24, .2, 0, '#f0a63a'), eye=(.19, .52, .14, '#2a211c', .05), mz=None, sk=(.95, .98, .95)),
 liz=dict(mz=(.75, .58, .30, -.18), sk=(.88, .95, .66), eye=(.2, .55, .34, '#e0b03a', .2, 'slit'), nostril=1, pop=1), frog=dict(mz=(.12, .8, .34, -.2), sk=(1.12, .95, .72), eye=(.3, .58, .55, '#e0a02a', .2, 'bar'), nostril=1, pop=1, wide=1),
 fish=dict(mz=(.12, .5, .5, -.05), sk=(.92, 1., 1.), eye=(.26, .85, .22, '#e9d9a0', .0), side=1), shark=dict(mz=(.45, .55, .42, .02), sk=(.95, 1.05, .85), eye=(.13, .85, .16, '#1a191c', .1), side=1, teeth='#fbf8f0', wide=1, jawd=-.42), whale=dict(mz=(.45, .7, .55, -.2), sk=(1., 1.1, .95), eye=(.11, .92, -.02, '#1f1a1c', .15), side=1, wide=1),
 snake=dict(mz=(.55, .62, .34, -.12), sk=(.98, 1.05, .72), eye=(.17, .6, .32, '#e0b03a', .15, 'slit'), nostril=1, tongue='#d9405a', wide=1), bug=dict(mz=None, sk=(.95, .85, .9), eye=(.42, .72, .18, '#3a2a28', .0, 'solid'), ant=(1.3, .06, .1), side=1, mand='#3a2a22'), spid=dict(mz=None, sk=(.85, .7, .75), eye=(.22, .3, .25, '#1a1618', .0, 'solid'), spidey=1, mand='#2a2020'),
 crab=dict(mz=None, sk=(.8, .6, .55), stalk=(.7, .3), eye=(.24, .5, .9, '#1a1618', .0, 'solid')), dino=dict(mz=(.85, .55, .42, -.14), sk=(.85, 1., .85), eye=(.2, .55, .36, '#f0b83a', .25, 'slit'), nostril=1, teeth='#fbf3df', wide=1), blob=dict(mz=None, sk=(1., 1., 1.), eye=(.17, .36, .16, '#231d1d', .05)))
def h(name, fam, **k): d = dict(FAM[fam]); d.update(k); d['fam'] = fam; Hs[name] = d
def P2(name, pts, rad, col, **k): return ('pair', name, pts, rad, col, k)
def C1(name, pts, rad, col, **k): return ('one', name, pts, rad, col, k)
def EL(name, c, r, col, **k): return ('ell', name, c, r, col, k)
def eyecol(ctrs, iris, r, kind):
    """glass eye: dark outer ring, streaky iris that glows at the bottom, big pupil"""
    I = C(iris); K = C('#0c090b'); W_ = C('#fdf9f0'); dark = I.mean() < .06; I2 = np.clip(I*1.0+(.0 if not dark else 0), 0, 1); glow = np.clip(I*2.1+.10, 0, 1) if not dark else C('#a8672f') if I[0] >= I[2] else C('#5a7fc0'); deep = I*.32 if not dark else C('#1c0f0a')
    if dark and kind != 'solid': I2 = C('#5a3018')
    def f(P):
        D = np.stack([np.linalg.norm(P-c, axis=1) for c, _ in ctrs], 1); i = D.argmin(1); o = np.array([c for c, _ in ctrs])[i]; dr = np.array([d for _, d in ctrs])[i]; q = (P-o); q /= np.linalg.norm(q, axis=1, keepdims=True)+1e-9; a = np.degrees(np.arccos(np.clip((q*dr).sum(1), -1, 1)))
        sd = np.cross(dr, A(0, 0, 1)); sd /= np.linalg.norm(sd, axis=1, keepdims=True); u_ = np.cross(sd, dr); x, z = (q*sd).sum(1), (q*u_).sum(1); an = np.arctan2(z, x)
        if kind == 'solid':
            low = ss(.05, .75, -z)*ss(95, 40, a); return mix(np.broadcast_to(I, P.shape), np.broadcast_to(np.clip(I*2.6+.10, 0, 1), P.shape), low*.75)
        hx, hz = np.degrees(np.abs(x)), np.degrees(np.abs(z)); big = 36 if not dark else 40; R_ = 60 if not dark else 66
        pu = np.maximum(hx*2.5, hz*.8) if kind == 'slit' else np.maximum(hx*.8, hz*2.5) if kind == 'bar' else a*33/big
        streak = .5+.5*np.sin(an*23+3*np.sin(an*7)); t = np.clip((a-big*.8)/(R_-big*.8), 0, 1); c = mix(np.broadcast_to(I2, P.shape), np.broadcast_to(glow, P.shape), np.clip(.25*streak+.85*ss(-.1, .85, -z), 0, 1)*(1-.35*t)); c = mix(c, np.broadcast_to(deep, P.shape), ss(R_-13, R_-3, a)); c = mix(c, np.broadcast_to(W_, P.shape), ss(R_, R_+4, a)); return mix(c, np.broadcast_to(K, P.shape), ss(34, 29.5, pu))
    return f
MOOD = {}
def moods(kind, names): [MOOD.__setitem__(n.strip(), kind) for n in names.split(',')]
moods('cross', "Chihuahua,Honey badger,Wolverine,Canada goose,Tasmanian devil,Tiger,Bald eagle,Harpy eagle,Peregrine falcon,Secretary bird,Snowy owl,Rockhopper penguin,Emu,Cassowary,Kea,Alligator,Snapping turtle,Horned lizard,Piranha,Great white shark,Betta fish,Carnotaurus,Velociraptor,Tyrannosaurus rex,Terror bird,Swan,Rhinoceros,Warthog,Bullfrog,Gorilla,Ankylosaurus,Bison,Rooster,Shoebill,Komodo dragon")
moods('worried', "Hedgehog,Puffin,Blobfish,Star-nosed mole,Opossum,Pangolin,Goblin shark,Slow loris,White-tailed deer,Basilisk lizard,Horse,Potoo,Crocodile,Dodo,Mouse,Vampire bat,Aye-aye,Gazelle,Coyote,Thylacine,Therizinosaurus,Prairie dog,Goldfish,Great auk")
moods('flat', "House cat,Sphynx cat,Capybara,Donkey,Three-toed sloth,Koala,Grizzly bear,Llama,Camel,Giant tortoise,Cane toad,Octopus,Pelican,Seagull,Barn owl,Raven,Greenland shark,Giant ground sloth,Cow,Wombat")
moods('raised', "Meerkat,Red fox,Ferret,Weasel,Raccoon,Burrowing owl,Chimpanzee,Mandrill,Toucan,Peacock,Giraffe,Ostrich,Goat,Rat,Orangutan,Fennec fox,Lyrebird,Parasaurolophus,Oviraptor")
def mirror(p): return (-p[0], p[1], p[2])
def base_colors(F):
    """fur color at the top and underside of the neck"""
    b = next((x for x in reversed(F.bones) if x['id'].startswith('neck') or x['id'] in ('n2',)), None) or [x for x in F.bones if x['kind'] == 'joint'][-1]; g = np.random.default_rng(2); p = F.parts[0]; o = b['head'] if b['id'] != 'n2' else b['tail']; r = b['r']; d = g.normal(size=(500, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); Q_ = (o+d*r).astype(np.float32); c = p.color(Q_); up, dn = c[d[:, 2] > .2], c[(d[:, 2] < -.6)]; fr = c[(d[:, 1] > .6) & (np.abs(d[:, 2]) < .5)]; return np.median(up, 0), np.median(dn, 0), np.median(fr, 0), r, o, b
def head(name):
    k = Hs[name]; F = Foot('head'); F.sockets = []; B_ = body(name); up, dn, fr_, nr_, no, nb = base_colors(B_); toH = lambda c: '#%02x%02x%02x' % tuple(int(255*x+.5) for x in np.where(c <= .0031308, c*12.92, 1.055*np.maximum(c, 1e-9)**(1/2.4)-.055))
    c = k.get('c') or toH(up); m = k.get('m') or (toH(dn) if np.abs(up-dn).sum() > .05 else None); sx, sy, sz = k['sk'] if 'sk' in k else (1, 1, .95); pile = k.get('pile', min(B_.parts[0].pile, .075)); curl = B_.parts[0].curl; faceonly = k.get('face')
    skull = ell((0, 0, 0), (sx, sy, sz)); parts = [skull]; F.bone('head', 'Head', None, (0, 0, 0), (0, sy*.7, 0), .8, 'joint', skull)
    mz = k.get('mz'); lo = None
    if mz:
        ln, mw, mh, dr = mz; b0, b1 = A(0, sy*.55, dr), A(0, sy*.72+ln, dr*1.05); mu = wide(cone(b0, b1, mh*1.05, mh*(.82 if ln > .3 else 1.)), mw/mh); parts.append(mu)
        if k.get('pads'): parts += [ell((s*mw*.42, sy*.8+ln, dr-.05), (mw*.52, .26, mh*.72)) for s in (1, -1)]
        if k.get('jowl'): parts += [ell((s*mw*.8, sy*.62+ln*.6, dr-.22), (mw*.5, .34, mh*.95)) for s in (1, -1)]
    for e in k.get('ex', []):
        if e[0] == 'ell' and e[5].get('fur'): parts.append(ell(e[2], e[3])); 
        if e[0] == 'ell' and e[5].get('fur') == 2: parts.append(ell(mirror(e[2]), e[3]))
    fur = U(*parts, k=k.get('k', .22))
    # eyes
    er, ex, eu, iris, lid = k['eye'][:5]; kind = k['eye'][5] if len(k['eye']) > 5 else 'round'; E = []; noeye = er <= 0; fam = k['fam']; soft = fam in ('cat', 'dog', 'bear', 'must', 'rod', 'ung', 'ape', 'bird', 'dino', 'liz', 'snake', 'frog', 'blob', 'whale', 'shark', 'fish')
    if soft and not noeye and not k.get('stalk') and kind != 'solid':
        ex = max(ex, .34) if not k.get('side') else ex; lim = ex/np.sqrt(1+ex*ex+eu*eu)*.9 if not k.get('side') else 9; er = min(er*(1.55 if er < .2 else 1.3 if er < .28 else 1.08), max(lim, er)); lid = lid if lid >= .4 else lid*.35
    if k.get('stalk'):
        L_, sp = k['stalk']; st = []
        for s in (1, -1): a, b_ = A(s*sp, .25, sz*.5), A(s*(sp+.12), .35, sz*.5+L_); q = cone(a, b_, .12, .10); g = ('Left' if s > 0 else 'Right')+' eye stalk'; F.bone('st'+str(s), g, 'head', a, b_, .12, 'toe', q, g); st.append(q); E.append((b_+A(0, .06, er*.5), A(0, 1, .1), 'st'+str(s)))
        parts += st; fur = U(U(*parts[:-2], k=.2), *st, k=.06)
    elif not noeye:
        for s in (1, -1):
            d = A(s*ex, (.62 if k['fam'] in ('whale', 'shark', 'fish') else .35) if k.get('side') else 1.0, eu); d = d/np.linalg.norm(d); p, _ = outward(fur, (0, 0, 0), d); lk = d*A(1, 1, .4)+A(0, .9 if k.get('side') else .8, 0); lk /= np.linalg.norm(lk); E.append((p-d*er*(.15 if k.get('pop') else .45), lk, 'head'))
    if E:
        if k.get('pop'): fur = U(fur, *[ell(p-A(0, .04, .02), (er*1.12,)*3) for p, _, _ in E], k=.12); fur = sub(fur, U(*[ell(p+d*er*.75, (er*.92,)*3) for p, d, _ in E], k=.001), .04)
        eb, S_, H_, L2, lb = [], [], [], [], []
        for i, (p, d, par) in enumerate(E):
            g = ('Left' if i == 0 else 'Right')+' eye'; q = ell(p, (er,)*3); F.bone(f'eye{i}', g, par, p, p+d*er, er, 'claw', q, g); S_.append(q); eb.append(f'eye{i}'); hl = d+A(.28, 0, .42); hl /= np.linalg.norm(hl); H_ += [ell(p+hl*er*.86, (er*.27,)*3), ell(p+(d+A(-.34, 0, -.30))/np.linalg.norm(d+A(-.34, 0, -.30))*er*.92, (er*.14,)*3)]
            n = A(0, -.62+lid*1.7, .8); n /= np.linalg.norm(n); sdv = np.cross(d, A(0, 0, 1)); fwd = A(d[0], d[1], 0)/np.hypot(d[0], d[1]); nn = fwd*n[1]+A(0, 0, n[2]); o1 = ell(p, (er*1.17,)*3); lidf = inter(o1, lambda P, p=p, nn=nn: -((P-p)@nn.astype(np.float32)), .02)
            if not k.get('nolid') and kind != 'solid': g2 = ('Left' if i == 0 else 'Right')+' eyelid'; F.bone(f'lid{i}', g2, par, p, p+fwd*er*1.1, er*.8, 'toe', lidf, g2); L2.append(lidf); lb.append(f'lid{i}')
        rimc = '#1a1214'
        F.add(Part(U(*[ell(p-d*er*.13, (er*1.09,)*3) for p, d, _ in E], k=.001), rimc, 0, 'Eye rims', res=er/7), eb)
        F.add(Part(U(*S_, k=.001), eyecol([(p, d) for p, d, _ in E], iris, er, kind), 0, 'Eyes', res=er/16), eb); F.add(Part(U(*H_, k=.001), '#ffffff', 0, 'Eye shine', res=er*.045), eb)
        if L2: F.add(Part(U(*L2, k=.001), k.get('lidc') or c, .012, 'Eyelids', res=er/9), lb)
        if fam in ('cat', 'dog', 'bear', 'must', 'rod', 'ung', 'ape', 'dino', 'bird', 'frog', 'liz') and not k.get('stalk') and not k.get('nobrow') and not k.get('side'):
            md = MOOD.get(name, 'happy'); Bq, bi = [], []; cb = C(c); bc_ = cb*.38 if cb.mean() > .10 else cb*2.2+.06; tl_ = {'happy': (.0, .10, .08), 'cross': (-.22, .20, -.03), 'worried': (.24, -.10, .10), 'flat': (0, 0, 0), 'raised': (.05, .12, .10)}[md]
            for i, (p, d, _) in enumerate(E):
                s = 1 if i == 0 else -1; up_ = er*(1.42+tl_[2]) + (er*.35 if (md == 'raised' and i == 0) else 0); pts = []
                for u in (-.75, 0, .75): q0 = p+A(s*u*er, 0, up_+er*(tl_[0]*-u*1.6+tl_[1]*(1-abs(u))*1.0)); pts.append(outward(fur, (q0[0]*.2, -.1, q0[2]*.2), q0-A(q0[0]*.2, -.1, q0[2]*.2))[0]+A(0, er*.04, 0))
                g = ('Left' if s > 0 else 'Right')+' eyebrow'; q = chain(pts, [er*.13, er*.20, er*.11], k=.02); F.bone(f'brow{i}', g, 'head', pts[1]-A(0, er*.3, 0), pts[1]+A(0, er*.2, 0), er*.3, 'toe', q, g); Bq.append(q); bi.append(f'brow{i}')
            F.add(Part(U(*Bq, k=.001), (lambda P, v=np.clip(bc_, 0, 1).astype(np.float32): np.broadcast_to(v, P.shape).copy()), .045, 'Eyebrows', res=.022, groom=.3), bi)
    # color of the face
    C0, Cm = C(c), C(m) if m else None; pats = k.get('pat', []); pats = [pats] if pats and isinstance(pats[0], str) else pats
    def col(P):
        o = np.broadcast_to(C0, P.shape).copy()
        if Cm is not None: v = P[:, 1]/sy*.9-P[:, 2]/sz*1.35-np.abs(P[:, 0])*.35; o = mix(o, np.broadcast_to(Cm, P.shape), ss(.55, .75, v+.12*(fbm(P, 3, 4)-.5)))
        for q in pats:
            z = np.broadcast_to(C(q[1]), P.shape)
            if q[0] == 'patch': t = np.max([ss(q[2]*1.15, q[2]*.95, np.linalg.norm((P-p)*[1, .8, .85], axis=1)) for p, _, _ in E], 0)
            elif q[0] == 'mask': t = ss(q[2], q[2]*.8, np.abs(P[:, 2]-E[0][0][2]))*ss(.05, .25, P[:, 1])
            elif q[0] == 'blaze': t = ss(q[2], q[2]*.75, np.abs(P[:, 0]))*(ss(-.1, .1, P[:, 2]) if len(q) < 4 else 1)
            elif q[0] == 'cap': t = ss(q[2]-.06, q[2]+.06, P[:, 2]+.1*(fbm(P, 3, 2)-.5))
            elif q[0] == 'chin': t = ss(q[2]+.05, q[2]-.05, P[:, 2])
            elif q[0] == 'snout': t = ss(q[2]-.08, q[2]+.08, P[:, 1])
            elif q[0] == 'st': t = ss(.62, .72, .5+.5*np.sin(P[:, 2]*q[2]+np.abs(P[:, 0])*4+3*(fbm(P, 1.6, 3)-.5)))*ss(-.1, .25, P[:, 2]+np.abs(P[:, 0])*.7-.25)
            elif q[0] == 'vst': t = ss(.55, .65, .5+.5*np.cos(P[:, 0]*q[2]))*ss(.0, .3, P[:, 2])
            elif q[0] == 'cheek': t = np.max([ss(q[2]*1.1, q[2]*.9, np.linalg.norm(P-A(s*sx*.72, sy*.62, -.25), axis=1)) for s in (1, -1)], 0)
            elif q[0] == 'tear': t = np.max([ss(.09, .06, np.abs(P[:, 0]-s*(.2+.12*(P[:, 2]+.3))))*ss(.2, .1, P[:, 2])*ss(.3, .5, P[:, 1]) for s in (1, -1)], 0)
            elif q[0] == 'sp': d_ = cells(q[2], 5, 2).query(P)[0]; t = ss(q[3]+.02, q[3]-.02, d_)
            elif q[0] == 'pa': t = ss(q[3], q[3]+.03, fbm(P, q[2], 8))
            elif q[0] == 'side': t = ss(q[2]-.04, q[2]+.04, np.abs(P[:, 0]))
            o = mix(o, z, t)
        if fam in ('cat', 'dog', 'bear', 'must', 'rod', 'ung', 'ape', 'bird', 'frog', 'blob', 'fish') and C0.mean() > .12 and E and k.get('blush', 1):
            t = np.max([ss(.34, .05, np.linalg.norm((P-(p*A(1.38, 1, 1)+A(0, -.02, -er*1.45-.05)))*[1, .7, 1.25], axis=1)) for p, _, _ in E], 0); o = mix(o, np.broadcast_to(C('#f0707c'), P.shape), t*.42)
        return o
    if not faceonly: F.add(Part(fur, col, pile, 'Face', curl=curl, rough=.24, groom=.4)); face = F.parts[-1]
    # mouth
    front_ = lambda x, z: outward(fur, (0, .2, z), A(x, 1, 0))[0]
    if mz and k.get('mouth', 1):
        ln, mw, mh, dr = mz; w = mw*(.62 if not k.get('wide') else .98); zz = dr+k.get('jawd', -.2)*1. if 'jawd' in k else dr-mh*.32
        jl = sy*.72+ln*.92+(.17 if k.get('pads') else 0); jw = wide(cone((0, sy*.35, zz-mh*.42), (0, jl, zz-mh*.40), mh*.5, mh*(.46 if ln > .3 else .4)), mw*.86/mh); jaw = inter(jw, below(zz-.015), .04); F.bone('jaw', 'Jaw', 'head', (0, sy*.25, zz-.05), (0, jl+.1, zz-mh*.35), mh*.55, 'toe', jaw, 'Jaw')
        slot_ = ell((0, sy*.55+ln*.55, zz-.02), (w*1.05, sy*.5+ln*.55+(.25 if k.get('pads') else 0), .045)); face.sdf = sub(face.sdf, slot_, .05); F.add(Part(jaw, (lambda P: mix(np.broadcast_to(C(m or c), P.shape), np.broadcast_to(C('#8f2f38'), P.shape), ss(zz-.06, zz-.03, P[:, 2]))), min(pile, .05), 'Jaw', groom=.4), ['jaw'])
        if k.get('teeth'):
            up_ = [cone((s*w*f_, sy*.62+ln*(1-.42*f_)+.02, zz+.04), (s*w*f_, sy*.62+ln*(1-.42*f_)+.03, zz-.13), .055, .012) for s in (1, -1) for f_ in np.linspace(.18, .8, 4)] if k['fam'] in ('liz', 'dino', 'shark') else [ell((s*.055, sy*.72+ln+mh*.55, zz-.07), (.052, .045, .12)) for s in (1, -1)]; F.add(Part(U(*up_, k=.001), k['teeth'], 0, 'Teeth', res=.018), ['head'])
        if k.get('tongue'):
            L_ = k.get('tongl', .7); a = A(0, jl-.1, zz-.03); q = [cone(a, a+A(0, L_*.5, -.02), .09, .08, .4), cone(a+A(0, L_*.5, -.02), a+A(0, L_*.92, -.18), .08, .06, .4)]; 
            if k['fam'] in ('snake', 'liz'): t_ = a+A(0, L_*.92, -.18); q += [cone(t_, t_+A(s*.13, .16, .02), .035, .015) for s in (1, -1)]
            F.bone('ton1', 'Tongue, base', 'jaw', a, a+A(0, L_*.5, 0), .1, 'toe', q[0], 'Tongue'); F.bone('ton2', 'Tongue, tip', 'ton1', a+A(0, L_*.5, 0), a+A(0, L_, -.2), .08, 'toe', U(*q[1:], k=.01), 'Tongue'); F.add(Part(U(*q, k=.03), k['tongue'], .012, 'Tongue', res=.016), ['ton1', 'ton2'])
    elif k.get('smile'):   # stitched smile on faces without a muzzle
        w, zz = k['smile']; pts = [front_(x, zz+.35*x*x/max(w, .1)) for x in np.linspace(-w, w, 9)]; F.add(Part(chain([p+A(0, .015, 0) for p in pts], [.035]*9, k=.01), '#2a1f20', 0, 'Smile', res=.014), ['head'])
    if mz and k.get('mouth', 1) and fam in ('cat', 'dog', 'bear', 'must', 'rod', 'ape', 'ung'):
        ln, mw, mh, dr = mz; zz = dr-mh*.32; o0 = A(0, sy*.45, dr); W_ = min(mw*(.78 if fam in ('cat', 'must', 'rod', 'bear', 'dog') else .95), .5); on = lambda x, z: outward(fur, o0, (x, 1.0+ln*.3-abs(x)*.55, z-dr))[0]+A(x*.25, 1, 0)*(min(pile, .2)*.62); L_ = []
        for s in (1, -1): L_.append(chain([on(s*W_*t, zz+.015-.09*np.sin(np.pi*min(t*1.25, 1))+.17*max(0, t-.55)**1.4*2.2) for t in np.linspace(0, 1, 9)], [max(.017, min(.028, .064*mw))]*8+[max(.022, min(.036, .08*mw))], k=.01))
        if k.get('nose'): L_.append(chain([on(0, z) for z in np.linspace(zz+.015, dr+mh*.30, 4)], [max(.014, min(.022, .05*mw))]*4, k=.01))
        F.bone('smile', 'Smile', 'head', on(0, zz)-A(0, .1, 0), on(0, zz)+A(0, .1, 0), W_*.6, 'toe'); F.add(Part(U(*L_, k=.01), '#1c1214' if C0.mean() > .03 else '#b09a90', 0, 'Smile', res=.015), ['smile'])
        if k.get('wh'): F.add(Part(U(*[ell(on(s*mw*x, dr+z), (.024,)*3) for s in (1, -1) for x, z in ((.55, .06), (.72, -.02), (.52, -.08))], k=.001), '#2a1c1c', 0, 'Whisker dots', res=.012), ['head'])
    if k.get('nose') and mz: w, nc = k['nose']; w = w*1.18; ln, mw, mh, dr = mz; p = outward(fur, (0, sy*.6+ln*.72, dr*1.05+mh*.12), (0, 1, .42))[0] if ln > .28 else outward(fur, (0, .3, dr+mh*.42), (0, 1, .12))[0]; p = p+A(0, w*.34+min(pile, .2)*.7, 0); nz = U(ell(p, (w, w*.62, w*.66)), ell(p-A(0, .0, w*.45), (w*.5, w*.45, w*.45)), k=.05); F.bone('nose', 'Nose', 'head', p-A(0, .1, 0), p+A(0, .15, 0), w, 'toe', nz, 'Nose'); F.add(Part(nz, nc, 0, 'Nose', res=.018), ['nose']); F.add(Part(ell(p+A(w*.28, w*.42, w*.40), (w*.26, w*.14, w*.12)), '#ffffff' if C(nc).mean() < .2 else '#fff0ee', 0, 'Nose shine', res=.012), ['nose'])
    if k.get('nostril') and mz: ln, mw, mh, dr = mz; F.add(Part(U(*[ell(outward(fur, (0, .3, dr+mh*.3), (s*mw*.42/(1+ln), 1, .1))[0], (.055, .05, .075 if k['fam'] != 'liz' else .045)) for s in (1, -1)], k=.001), k.get('nosc', '#2a1f20'), 0, 'Nostrils', res=.014), ['head'])
    if k.get('wh') and mz: ln, mw, mh, dr = mz; W2 = [cone((s*mw*.62, sy*.85+ln, dr-.05+.06*j), (s*(mw+.75), sy*.75+ln, dr-.1+.2*j), .014, .006) for s in (1, -1) for j in (-1, 0, 1)]; F.add(Part(U(*W2, k=.001), k.get('whc', '#fbf6ec'), 0, 'Whiskers', res=.014), ['head'])
    if k.get('beak'):
        L_, bw, bh, hk, bc = k['beak'][:5]; tp = k['beak'][5] if len(k['beak']) > 5 else None; z0 = k.get('bz', -.1); y0 = sy*.72; n_ = 5; pu = [A(0, y0+L_*t, z0+bh*.35-(hk*L_*.55)*max(0, t-.45)**1.5*2.2+k.get('barc', 0)*np.sin(t*np.pi)) for t in np.linspace(0, 1, n_)]; ru = [bh*(1-.88*t**1.3)+.02 for t in np.linspace(0, 1, n_)]
        ub = wide(chain(pu, ru, k=.03), bw/bh); ub = inter(ub, lambda P: (z0-hk*L_*.5*np.clip((P[..., 1]-y0-L_*.45)/L_, 0, 1)*2-P[..., 2]), .03); Ll = L_*(.9 if hk < .3 else .72); lb_ = wide(cone((0, y0, z0-bh*.3), (0, y0+Ll, z0-bh*.12), bh*.68, bh*.14+.015), bw/bh); lb_ = inter(lb_, below(z0-.012), .03)
        bcol = (lambda P: mix(np.broadcast_to(C(bc), P.shape), np.broadcast_to(C(tp), P.shape), ss(y0+L_*.68, y0+L_*.78, P[:, 1]))) if tp else bc
        F.bone('beak', 'Upper beak', 'head', (0, y0-.1, z0+.05), (0, y0+L_, z0), bh, 'claw', ub, 'Beak'); F.bone('jaw', 'Lower beak', 'head', (0, y0-.1, z0-.08), (0, y0+Ll, z0-bh*.2), bh*.8, 'toe', lb_, 'Beak'); F.add(Part(ub, bcol, .012, 'Upper beak', res=.022), ['beak']); F.add(Part(lb_, bcol, .012, 'Lower beak', res=.022), ['jaw'])
    # ears
    if k.get('ear'):
        ty, s_, inn = k['ear'][:3]; oc = k['ear'][3] if len(k['ear']) > 3 else c; T = dict(tri=((.52, -.05, .72), (.30, 0, 1), .30, .06, .42), round=((.62, -.05, .7), (.45, 0, 1), .55, .5, .45), side=((.95, -.05, .08), (1, -.1, .2), .55, .5, .35), long=((.36, -.1, .82), (.16, -.22, 1), .24, .16, .45), flop=((.72, -.05, .55), (.95, .05, -.55), .32, .36, .4), leaf=((.72, -.15, .55), (1, -.15, .28), .26, .08, .5), big=((.75, -.1, .35), (1, -.35, .05), .75, .7, .16), bat=((.5, -.05, .7), (.32, .05, 1), .42, .16, .35), up=((.42, -.1, .8), (.2, 0, 1), .22, .1, .5))[ty]
        O, I_ = [], []
        for s in (1, -1):
            b_ = A(s*T[0][0]*sx, T[0][1], T[0][2]*sz); d = A(s*T[1][0], T[1][1], T[1][2]); d /= np.linalg.norm(d); L_ = s_; g = ('Left' if s > 0 else 'Right')+' ear'; q0, q1, q2 = b_-d*.08, b_+d*L_*.5, b_+d*L_; r0, r1 = T[2]*L_**(.3 if ty in ('long', 'up') else 1), T[3]*L_**(.3 if ty in ('long', 'up') else 1); r0, r1 = max(r0, .09), max(r1, .05); fl = T[4]
            fy = lambda f_, y=b_[1]: (lambda P: f_(np.stack([P[..., 0], (P[..., 1]-y)/fl+y, P[..., 2]], -1))*max(fl, .4)); mk = lambda a, b2, ra, rb: (lambda f_: (setattr(f_, 'box', (np.minimum(a, b2)-max(ra, rb), np.maximum(a, b2)+max(ra, rb))), f_)[1])(fy(cone(A(a[0], b_[1], a[2]), A(b2[0], b_[1], b2[2]), ra, rb)))
            sh = (lambda f_, sl=(d[1]/max(abs(d[2])+abs(d[0]), .2)): (lambda P: f_(np.stack([P[..., 0], P[..., 1]-sl*np.hypot(P[..., 0]-b_[0], P[..., 2]-b_[2]), P[..., 2]], -1)))); rm = (r0+r1)/2*1.08; e1, e2 = mk(q0, q1, r0, rm), mk(q1, q2, rm, r1); f1, f2 = e1, e2
            F.bone(f'ear{s}a', g+', base', 'head', q0, q1, r0, 'toe', f1, g); F.bone(f'ear{s}b', g+', tip', f'ear{s}a', q1, q2, rm, 'toe', f2, g); O.append(U(f1, f2, k=.08))
            if inn: i1 = mk(q0+d*.06, q1, r0*.62, rm*.62); i2 = mk(q1, q0+(q2-q0)*.86, rm*.62, r1*.55); w_ = U(i1, i2, k=.06); I_.append((lambda f_, o_: (lambda f3: (setattr(f3, 'box', f_.box), f3)[1])(lambda P: np.maximum(f_(P-A(0, .06, 0)), -(P[..., 1]-b_[1]-.0))))(w_, None))
        eb = [f'ear{s}{t}' for s in (1, -1) for t in 'ab']; F.add(Part(U(*O, k=.001), oc, min(pile, .12) if ty != 'big' else .04, 'Ears', groom=.6), eb)
        if inn: F.add(Part(U(*I_, k=.001), inn, .03, 'Inner ears'), eb)
    if k.get('ant'):
        L_, r_, cu = k['ant'][:3]; tipr = k['ant'][3] if len(k['ant']) > 3 else 0; T_ = []; ab = []
        for s in (1, -1):
            pts = [A(s*.28, .45, sz*.72)]; d = A(s*.35, .45, 1.); 
            for j in range(4): d = d/np.linalg.norm(d); pts.append(pts[-1]+d*L_/4); d = d+A(s*.12, cu*3.2, -cu*2.2)
            par = 'head'; g = ('Left' if s > 0 else 'Right')+' antenna'
            for j in range(0, 4, 2): q = chain(pts[j:j+3], [r_]*3, k=.01); id = f'ant{s}{j}'; F.bone(id, g+(', base' if j == 0 else ', tip'), par, pts[j], pts[j+2], r_*1.8, 'toe', q, g); par = id; ab.append(id); T_.append(q)
            if tipr: T_.append(ell(pts[-1], (tipr,)*3))
        F.add(Part(U(*T_, k=.02), k.get('antc', '#2a2120'), k.get('antp', .015), 'Antennae', res=.018), ab)
    if k.get('mand'):
        T_ = []; 
        for s in (1, -1): a = A(s*.28, sy*.75, -sz*.45); q = claw(a, (s*.35, 1, -.35), .42*k.get('mandl', 1), .10*k.get('mandl', 1)**.4, -.3, -s*1.3); g = ('Left' if s > 0 else 'Right')+' jaw'; F.bone(f'md{s}', g, 'head', a, a+A(0, .4, -.1), .12, 'toe', q, g); T_.append(q)
        F.add(Part(U(*T_, k=.001), k['mand'], 0, 'Jaws', res=.018), ['md1', 'md-1'])
    if k.get('spidey'): F.add(Part(U(*[ell(outward(fur, (0, 0, 0), (s*x, .8, z))[0], (r_,)*3) for s in (1, -1) for x, z, r_ in ((.75, .35, .11), (.5, .7, .1), (.95, .75, .08))], k=.001), '#1a1618', 0, 'Little eyes', res=.02), ['head'])
    if k.get('proj') is not None: pass
    for e in k.get('ex', []):
        if e[0] == 'ell':
            _, nm, p, r, cc, o = e
            if o.get('fur'): continue
            Lp = [(p, 1)]+([(mirror(p), -1)] if o.get('pair') else []); q = [ell(x, r, yaw=o.get('yaw', 0)*s, pitch=o.get('pitch', 0), roll=o.get('roll', 0)*s) for x, s in Lp]; ids = []
            for (x, s), qq in zip(Lp, q): id = slug_(nm)+str(len(F.bones)); lab = nm if len(Lp) == 1 else ('Left ' if s > 0 else 'Right ')+nm[0].lower()+nm[1:]; F.bone(id, lab, 'head' if not o.get('par') else o['par'], A(*x)*.8, A(*x)*1.0+A(0, .15, .0), max(r)*.8, 'toe', qq, lab); ids.append(id)
            sdf = U(*q, k=.004); sdf = o['cut'](sdf) if 'cut' in o else sdf; F.add(Part(sdf, cc, o.get('pile', .03), nm, res=o.get('res', None)), ids); continue
        _, nm, pts, rad, cc, o = e; Sd = [(1, 'Left '), (-1, 'Right ')] if e[0] == 'pair' else [(1, '')]; Q_, ids = [], []
        for s, pre in Sd:
            pp = [A(x*s, y, z) for x, y, z in pts]; par = o.get('par', 'head'); g = pre+(nm[0].lower()+nm[1:] if pre else nm); st = 1 if len(pp) < 7 else 2
            for j in range(0, len(pp)-1, st):
                q = chain(pp[j:j+st+1], rad[j:j+st+1], o.get('flat', 1.), k=.03); id = f'{slug_(nm)}{"L" if s > 0 else "R"}{j}'; F.bone(id, g if len(pp) == 2 else f'{g}, part {j//st+1}', par, pp[j], pp[min(j+st, len(pp)-1)], max(rad[j], .06), 'toe', q, g); par = id; ids.append(id); Q_.append(q)
            for t in o.get('tines', []): tp = [A(x*s, y, z) for x, y, z in t[0]]; Q_.append(chain(tp, t[1], k=.02))
        F.add(Part(U(*Q_, k=o.get('k', .04)), cc, o.get('pile', 0), nm, res=o.get('res', .026)), ids)
    lb_n = 1.25 if k['fam'] == 'bird' and nr_ < .27 else 1.
    F.hs = lb_n*k.get('s', 1.)*dict(cat=1.58, dog=1.54, bear=1.5, must=1.46, rod=1.5, ung=1.45, ape=1.7, bird=1.5, liz=1.22, frog=1.2, fish=1.12, shark=1.1, whale=1.1, snake=1.3, bug=1.95, spid=1.0, crab=1.2, dino=1.4, blob=1.3)[k['fam']]*nr_; F.off = k.get('off', (0, 0)); F.at = no; F.nb = nb; F.body = B_; return F
slug_ = lambda s: ''.join(ch for ch in s.lower() if ch.isalnum())
def place(name, F):
    """where the head goes on the body: position, scale"""
    B_ = F.body; s = F.hs; fam = Hs[name]['fam']; k = Hs[name]
    hsock = next((x for x in B_.sockets if x['slot'] == 'head'), None); p = A(*hsock['pos']) if hsock else A(*F.at)
    if 'at' in k: return tuple(float(x) for x in k['at']), k.get('hs', s)
    if fam in ('fish', 'shark', 'whale'): p = p*.9+F.at*.1
    elif fam in ('snake',): p = p*.7+F.at*.3
    elif fam in ('cat', 'dog', 'bear', 'must', 'rod', 'ung', 'ape', 'bird', 'dino', 'liz', 'frog', 'blob'): d = p-F.at; p = F.at+d*(.75 if fam not in ('ape', 'bird') else 1.0)+A(0, .06 if fam in ('bird', 'ape') else .12, .12 if fam not in ('liz', 'frog') else .05)*s
    return (float(p[0]), float(p[1]+F.off[0]), float(p[2]+F.off[1])), float(k.get('hs', s))
exec(open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), 'headlist.py')).read())
def far(f, c, d):
    c, d = A(*c), A(*d); d = d/np.linalg.norm(d); t = np.linspace(0, 2.4, 480)[:, None]; v = f(c+t*d); ix = np.where(v < 0)[0]; i = int(ix[-1]) if len(ix) else 0; return c+t[i]*d, d
def facebuild(name):
    """eyes and a smile placed straight on the body (animals with no separate head)"""
    k = Hs[name]; F = Foot('head'); F.sockets = []; B_ = body(name); T = None; r = k['eye']*1.3; k = {**k, 'lid': k['lid'] if k['lid'] >= .4 else k['lid']*.4}; add = {}
    if name in ('Giant clam', 'Oyster', 'Scallop', 'Garden snail', 'Banana slug'):
        s = next(x for x in B_.sockets if x['slot'] == 'part'); G = R[name]['part'][1](); o = A(0, 0, 0)-G.bones[0]['head']*s['scale']+A(*s['pos']); sc = s['scale']; pick = next((p for p in G.parts if p.name in ('Upper shell', 'Body')), G.parts[0]); f0 = pick.sdf; f = lambda P: f0((P-o)/sc)*sc
        if 'shell' in pick.name: k = {**k, 'z': float(o[2]+.98*sc)}
        else: k = {**k, 'z': float(o[2]+.62*sc)}
    else: fs = [p.sdf for p in B_.parts]; f = lambda P: np.min([g(P) for g in fs], 0)
    z = k['z']; ctr = A(0, k['y'], z-.02); 
    if name in ('Nautilus', 'Ammonite'): ctr = A(0, -.2, z); side = 1
    E = []; root = A(0, 0, z); F.bone('head', 'Face', None, root, root+A(0, .3, 0), .3, 'joint', ell(root, (.5, .5, .5)))
    for s in (1, -1):
        d = A(s*k['sp']*1.6, 1, k['dirz']*.0+.05) if name not in ('Nautilus', 'Ammonite') else A(s*1, .3, .15); d /= np.linalg.norm(d)
        if k['dirz'] > 1: p = A(s*k['sp'], .25, z+1.5); 
        if k['dirz'] > 1: p, _ = outward(lambda P: -f(P), p, (0, 0, -1)); d = A(0, .5, .85); d /= np.linalg.norm(d)
        elif name in ('Nautilus', 'Ammonite'): q0 = A(*next(x for x in B_.sockets if x['slot'] == 'part')['pos']); p = q0+A(s*.36, .22, .12); d = A(s*.7, .7, .1); d /= np.linalg.norm(d)
        else: p, _ = far(f, ctr, d)
        E.append((p-d*r*.3, d))
    if r > 0 and name not in ('Garden snail', 'Banana slug'):
        eb, lb, S_, H_, L2 = [], [], [], [], []
        for i, (p, d) in enumerate(E):
            g = ('Left' if i == 0 else 'Right')+' eye'; q = ell(p, (r,)*3); F.bone(f'eye{i}', g, 'head', p, p+d*r, r, 'claw', q, g); S_.append(q); eb.append(f'eye{i}'); hl = d+A(.28, 0, .42); hl /= np.linalg.norm(hl); H_.append(ell(p+hl*r*.86, (r*.27,)*3)); fw = A(d[0], d[1], 0)/np.hypot(d[0], d[1]); n = A(0, -.62+k['lid']*1.7, .8); nn = fw*n[1]+A(0, 0, n[2]); nn = nn/np.linalg.norm(nn); L_ = inter(ell(p, (r*1.17,)*3), lambda P, p=p, nn=nn: -((P-p)@nn.astype(np.float32)), .02); g2 = g+'lid'; F.bone(f'lid{i}', g2, 'head', p, p+fw*r*1.1, r*.8, 'toe', L_, g2); L2.append(L_); lb.append(f'lid{i}')
        c = tuple(float(x) for x in np.median(B_.parts[0].color(np.array([E[0][0]+A(0, .02*i, .1) for i in range(5)], np.float32)), 0)); cc = np.array(c, np.float32); F.add(Part(U(*[ell(p-d*r*.13, (r*1.09,)*3) for p, d in E], k=.001), '#1a1214', 0, 'Eye rims', res=r/7), eb); F.add(Part(U(*S_, k=.001), eyecol(E, k['iris'], r, k['kind']), 0, 'Eyes', res=r/16), eb); F.add(Part(U(*H_, k=.001), '#ffffff', 0, 'Eye shine', res=r*.05), eb); F.add(Part(U(*L2, k=.001), lambda P: np.broadcast_to(cc, P.shape).copy(), .012, 'Eyelids', res=r/9), lb)
    if k['smile']:
        w = k['smile']; pts = []
        for x in np.linspace(-w, w, 9):
            zz = z+k['dz']+.3*x*x/w
            if k['dirz'] > 1: p, _ = outward(lambda P: -f(P), A(x, .62-.3*x*x/w*-1, z+1.5), (0, 0, -1))
            elif name in ('Nautilus', 'Ammonite'): continue
            else: p, _ = far(f, A(0, k['y'], zz), (x*1.3, 1, 0))
            pts.append(p)
        if pts: F.bone('smile', 'Smile', 'head', pts[4]-A(0, .1, 0), pts[4]+A(0, .1, 0), w*.5, 'toe'); F.add(Part(chain(pts, [.03]*9, k=.01), '#2a1f20', 0, 'Smile', res=.013), ['smile'])
    F.hs = 1.; F.pos = tuple(float(x) for x in root); F.body = B_; return F
def make_head(name):
    """returns (head, position, scale) or None"""
    if name in NOFACE or name not in Hs: return None
    if Hs[name]['fam'] == 'face': F = facebuild(name); return F, F.pos, 1.
    F = head(name); p, s = place(name, F); return F, p, s

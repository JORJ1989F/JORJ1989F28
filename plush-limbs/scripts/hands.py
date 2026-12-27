"""LEFT hands / front paws / wings. x: + = outer side, inner(-) side = thumb side."""
from animals import *
HREG = {}
def h(id, note, name='Hand'):
    def d(fn): HREG[id] = dict(note=note, name=name, fn=fn); return fn
    return d
def dewclaw(F, W, color, pads, claws, pile=.095, cl=.15, cr=.045, rough=.25, u=.75, f=-.45, r=.15):
    """small raised thumb on the inner side with its own bones, and a wrist pad"""
    a, b = A(-W*.62, f, u), A(-W*1.08, f+.28, u-.12); c = cone(a, b, r*1.15, r); g = 'Dewclaw'
    F.bone('dw', g, 'foot', a, b, r, 'toe', c, g); fur = F.parts[0]; old = fur.sdf; fur.sdf = U(old, c, k=.09)
    d = (b-a)/np.linalg.norm(b-a); p = b+d*r*.6; ck = claw(p, d+A(0, .4, 0), cl, cr, -.9); F.bone('dwc', g+', claw', 'dw', p, p+d*cl, cr*1.6, 'claw', ck, g)
    for q in F.parts:
        if q.name == 'Claws': q.sdf = U(q.sdf, ck, k=.004); q.bones.append('dwc')
        if q.name == 'Pads': q.bones.append('dw')
    return F
def carpal(M, W): return u2(M, b2(W*.22, -.72, W*.15, .13), k=.001)
TRI = lambda W: u2(b2(0, .12, W*.40, .24), b2(-W*.34, -.10, W*.24, .20, 25), b2(W*.34, -.10, W*.24, .20, -25), k=.12)
SML = lambda W: u2(b2(0, .16, W*.34, .17), b2(-W*.33, .0, W*.17, .15), b2(W*.33, .0, W*.17, .15), k=.05)
def front(W, main=None, **k):
    M = carpal((main or TRI)(W), W); return dewclaw(paw(W=W, main=M, **k), W, k['color'], k['pads'], k['claws'], cl=k['cl']*.9, cr=k['cr']*.95)

h('cat', 'Front paw with a dewclaw and a wrist pad', 'Front paw')(lambda: front(.88, tr=.275, color=stripes('#e8923f', '#c2641f', '#fbe9cf', 5.6, .55), pads='#f39a9c', claws='#fbeee2', cl=.11, cr=.04))
h('lion', 'Heavier than the back paw', 'Front paw')(lambda: front(1.0, tr=.31, color=tipped('#d39a4c', '#e6b96d'), pads='#5b4038', claws='#efe2c8', cl=.17, cr=.055, legr=.7))
h('tiger', 'Wide striped front paw', 'Front paw')(lambda: front(1.02, tr=.315, color=stripes('#ee7d22', '#1f1a19', '#fff3df', 4.4, .5), pads='#e79a93', claws='#f2e8d6', cl=.17, cr=.055, legr=.72))
h('leopard', 'Rosettes and a dewclaw', 'Front paw')(lambda: front(.94, tr=.29, color=spots('#e3aa57', '#2a1f1b', 130, .085, True, '#c17f37', '#fbecd2'), pads='#6b4a42', claws='#efe2c8', cl=.15, cr=.05))
h('dog', 'Rounder than the back paw, with a dewclaw', 'Front paw')(lambda: front(.88, tr=.28, tip=1.14, arc=.26, color=tipped('#d9a35c', '#f0cf98'), pads='#4b3b3a', claws='#4a403c', cl=.17, cr=.065, pile=.12, rough=.32))
h('wolf', 'Big snowshoe front paw', 'Front paw')(lambda: front(.9, tr=.275, tip=1.24, arc=.34, color=upto('#e6e1d8', '#7f8288', .45, .8), pads='#3a3536', claws='#2d2928', cl=.22, cr=.06, pile=.13, rough=.36))
h('fox', 'Black glove with a small dewclaw', 'Front paw')(lambda: front(.74, SML, tr=.235, tip=1.12, arc=.27, color=upto('#2b2423', '#e0672a', 1.0, 1.15), pads='#6d5552', claws='#cfc3b4', cl=.15, cr=.045, legr=.5, pile=.11))
BR = dict(tr=.235, tip=1.05, arc=.15, lean=.03, legr=.74, pile=.12, rough=.32)
h('bear', 'Long digging claws', 'Front paw')(lambda: paw(5, W=1.04, color='#7a4a2a', pads='#d6a878', main='wide', claws='#3a2c26', cl=.42, cr=.055, sizes=[.8, .95, 1, 1.05, 1.1], **BR))
h('polar', 'Paddle paw for swimming', 'Front paw')(lambda: paw(5, W=1.14, tr=.255, tip=1.1, arc=.15, lean=.03, color='#f4efe4', pads='#48454a', main='wide', claws='#3b3738', cl=.2, cr=.055, sizes=[.85, .95, 1, 1.05, 1.08], legr=.8, pile=.13, rough=.34, beanr=.5))
def panda():
    W = 1.02; M = u2(b2(0, .12, W*.72, .25), b2(-W*.62, -.34, .17, .24, -20), b2(W*.45, -.45, .2, .22), k=.001)
    return paw(5, W=W, color='#231f22', pads='#b9a9ac', main=M, claws='#ded5c8', cl=.22, cr=.05, sizes=[.85, .95, 1, 1.05, 1.05], hal=dict(pts=[(-.6, -.45, .4), (-.86, -.3, .34), (-.98, -.12, .3)], r=.2), **BR)
h('panda', 'Five toes plus the famous false thumb', 'Front paw')(panda)
h('rabbit', 'Small round front paw', 'Front paw')(lambda: paw(5, W=.58, tr=.155, tip=.86, arc=.2, knuckle=.3, heel=-.8, color=upto('#fbf4ea', '#cdb196', .35, .8), pads='#f3a9b4', main='oval', beanr=.5, claws='#d9c8b4', cl=.11, cr=.035, legr=.46, pile=.11, thick=.36, rough=.3))
def hand(n, W, tr, tip, arc, color, pads, thumb, claws=None, cl=.12, cr=.035, main=None, lens=None, **k):
    M = main or u2(b2(0, .14, W*.66, .3), b2(0, -.3, W*.55, .4), k=.2)
    return paw(n, W=W, tr=tr, tip=tip, arc=arc, color=color, pads=pads, main=M, claws=claws, cl=cl, cr=cr, hal=thumb and dict(pts=thumb[0], r=thumb[1]), toelen=lens, **{**dict(knuckle=.4, heel=-.8, thick=.34, legr=.42, pile=.08, beanr=.8, padh=.055, sub_w=.76), **k})
h('raccoon', 'Clever little hand with long fingers')(lambda: paw(5, W=.76, tr=.14, tip=1.44, arc=.42, knuckle=.3, heel=-.8, color=upto('#5a524f', '#9a948c', .7, 1.0), pads='#231f1f', main='wide', claws='#d9cfc0', cl=.15, cr=.036, legr=.42, thick=.32, beanr=.78, pile=.07))
def redp():
    W = .82; M = u2(SML(W), b2(-W*.6, -.3, .12, .17, -20), k=.001); return paw(5, W=W, tr=.2, tip=1.08, arc=.2, color=lambda P: mix(np.broadcast_to(C('#f0dfc4'), P.shape), upto('#1f1918', '#b5451d', 1.15, 1.3)(P), ss(.12, .3, P[:, 2])), pads='#5d443c', main=M, beanr=.48, claws='#efe4d2', cl=.19, cr=.045, pile=.11, rough=.32, hal=dict(pts=[(-.48, -.4, .4), (-.7, -.26, .34), (-.8, -.1, .3)], r=.17))
h('redpanda', 'Five toes and a small false thumb', 'Front paw')(redp)
h('otter', 'Nimble mitten for holding shells')(lambda: paw(5, W=.68, tr=.165, tip=.98, arc=.2, knuckle=.35, heel=-.8, color=upto('#7a563d', '#8a6246'), pads='#3a2c29', main='wide', claws='#cbbba6', cl=.09, cr=.035, thick=.34, legr=.44, pile=.07))
h('mouse', 'Four tiny pink fingers')(lambda: paw(4, W=.52, tr=.125, tip=1.12, arc=.24, knuckle=.3, heel=-.7, color=upto('#f4b3ae', '#a59b98', .66, .8), pads='#ee8f90', main=u2(b2(-.18, .16, .14, .13), b2(.18, .16, .14, .13), b2(0, .3, .13, .11), b2(-.15, -.18, .13, .16), b2(.15, -.18, .13, .16), k=.004), claws='#fdf3ea', cl=.11, cr=.03, thick=.28, legr=.36, pile=.045, beanr=.75))
h('hedgehog', 'Short front paw for digging', 'Front paw')(lambda: paw(5, W=.76, tr=.175, tip=.92, arc=.2, heel=-.75, color='#a98463', pads='#e3a79a', main='wide', claws='#5b4639', cl=.22, cr=.044, pile=.075, legr=.5))
h('monkey', 'Four fingers and a real thumb')(lambda: hand(4, .64, .155, 1.5, .16, '#8a5a36', '#eab98f', ([(-.42, -.35, .33), (-.76, -.05, .31), (-.92, .3, .3)], .155), lens=[0, .06, .06, -.04]))
h('gorilla', 'Broad palm, thick fingers, short thumb')(lambda: hand(4, .82, .215, 1.4, .13, '#262325', '#5a5152', ([(-.55, -.35, .4), (-.92, -.05, .37), (-1.06, .28, .35)], .205), thick=.42, legr=.6, pile=.11, heel=-.95, lens=[0, .05, .04, -.05]))
def koalah():
    F = paw(3, W=.66, tr=.215, tip=1.1, arc=.1, knuckle=.42, color='#9b9ba0', pads='#4c4145', main=u2(b2(.04, .08, .46, .34), b2(0, -.35, .34, .34), k=.2), claws='#2c2729', cl=.28, cr=.05, pile=.13, rough=.36, beanr=.62, hal=dict(pts=[(-.48, -.3, .42), (-.86, -.08, .38), (-1.06, .2, .34)], r=.2))
    a, m, b = (-.45, .1, .42), (-.72, .4, .38), (-.86, .68, .34); r = .195; g = 'Second thumb'; c1, c2 = cone(a, m, r, r), cone(m, b, r, r*.9)
    F.bone('h2a', g+', base', 'foot', a, m, r, 'toe', c1, g); F.bone('h2b', g+', tip', 'h2a', m, b, r, 'toe', c2, g); fur = F.parts[0]; fur.sdf = U(fur.sdf, U(c1, c2, k=.04), k=.07); C2 = []
    pd = pad(fur.sdf, b2(-.85, .66, .12, .14), .07, .34); F.parts[1].sdf = U(F.parts[1].sdf, pd, k=.002)
    for i, (p0, p1, bn, gg) in enumerate([((-.86, -.08, .38), (-1.06, .2, .34), 'hb', 'Big toe'), (m, b, 'h2b', g)]):
        d = A(*p1)-A(*p0); d /= np.linalg.norm(d); p = A(*p1)+d*.14+A(0, 0, .05); ck = claw(p, d+A(0, 0, .2), .26, .048, -.9); F.bone(f'hc{i}', g+', claw' if i else 'Big toe, claw', bn, p, p+d*.26, .08, 'claw', ck, gg); C2.append(ck); F.parts[2].bones.append(f'hc{i}')
    F.parts[1].bones += ['h2a', 'h2b']; F.parts[2].sdf = U(F.parts[2].sdf, *C2, k=.004); return F
h('koala', 'Two thumbs and three fingers')(koalah)
h('kangaroo', 'Small five-fingered hand with claws')(lambda: paw(5, W=.6, tr=.135, tip=1.02, arc=.24, knuckle=.3, heel=-.75, color=upto('#6d4a34', '#c39a72', .5, 1.0), pads='#5a433b', main='wide', claws='#3b302b', cl=.24, cr=.042, legr=.4, thick=.32, pile=.075))
h('sloth', 'Three hooks for hanging', 'Front paw')(lambda: paw(3, W=.56, tr=.225, tip=1.0, arc=.05, heel=-1.05, color=patches('#a89274', '#8a7558', 2.2, .5, 5, .2), pads='#6b554a', main='oval', beans=False, claws='#e8d9b8', cl=1.0, cr=.105, pile=.17, rough=.42, legr=.55))
h('cow', 'Front hoof, a little wider', 'Front hoof')(lambda: hoofed(patches('#f7f1e8', '#2a2324', 1.0, .5, 21), '#6b5a50', .43, .52, hw=.36, hl=.6))
h('pig', 'Front trotter', 'Front hoof')(lambda: hoofed('#f3adab', '#c77f7c', .44, .5, 2.1, hw=.31, hl=.46, hh=.46, pile=.05))
h('sheep', 'Woolly front hoof', 'Front hoof')(lambda: hoofed('#f6eedd', '#3b3331', .48, .54, 2.2, hw=.28, hl=.46, pile=.12, curl=.035, rough=.2))
h('goat', 'Front hoof with a wide split', 'Front hoof')(lambda: hoofed(upto('#4b372c', '#c9a47c', 1.2, 1.4), '#2f2724', .34, .43, 2.35, hw=.27, hl=.47, splay=16, pile=.1, rough=.32))
h('deer', 'Slim front hoof', 'Front hoof')(lambda: hoofed(upto('#e8cfab', '#a9683a', .8, 1.5), '#2a2220', .28, .35, 2.6, hw=.225, hl=.51, hh=.48, splay=8, pile=.06))
h('giraffe', 'The larger front hoof', 'Front hoof')(REG['giraffe']['fn'])
h('camel', 'Broad front cushion', 'Front foot')(REG['camel']['fn'])
h('horse', 'Rounder front hoof', 'Front hoof')(REG['horse']['fn'])
h('zebra', 'Rounder front hoof', 'Front hoof')(REG['zebra']['fn'])
h('elephant', 'Front foot with five toenails', 'Front foot')(lambda: giant(5, '#9a9ba6', '#efe3d3', .9, .78, 2.25, .165, 72))
h('hippo', 'Four spread toes', 'Front foot')(lambda: giant(4, upto('#c08f98', '#8d7480', .3, 1.0), '#5a474c', .76, .68, 2.0, .135, 66, toe=.22))
h('rhino', 'Three toes, wider than the back', 'Front foot')(lambda: giant(3, '#8d8a88', '#4f4844', .82, .7, 2.1, .21, 56, toe=.12))

def wing(color, tip, n=6, ln=1.5, r=.17, spread=(-8, 78), arm=.3, pile=.06, length=1.0, short=.62):
    """plush wing: shoulder, elbow, wrist and separate flat feathers that overlap like a fan"""
    F = Foot('wing'); u = .4; sh, el, wr = (0, -1.45, u), (-.22, -.8, u), (-.12, -.05*length, u); W = r*1.55; th = .36
    c1, c2 = cone(sh, el, arm*1.1, arm*1.05, .62), cone(el, wr, arm*1.05, arm*.8, .62)
    F.bone('leg', 'Shoulder', None, sh, el, arm, sdf=c1); F.bone('foot', 'Elbow', 'leg', el, wr, arm, sdf=c2); F.bone('ball', 'Wrist', 'foot', wr, (-.08, .2, u), arm*.8, sdf=ell((-.1, .08, u), (arm, .24, .18)))
    T = []; cb_ = C(tip)
    for i in range(n):
        t = i/(n-1); ang = np.radians(spread[0]+(spread[1]-spread[0])*t**.9); d = A(np.sin(ang), np.cos(ang), 0); L = ln*(1-(1-short)*t); par = 'ball' if t < .5 else 'foot'
        w0, w1 = A(*wr), A(*el); p = w0+(w1-w0)*t*.95+d*arm*.25; p[2] = u+.10*(.5-t)+(.035 if i % 2 else -.035); q = p+d*L*.52; e = p+d*(L-W*.6); g = f'Feather {i+1}'
        a, b = cone(p, q, W*.8, W, th), cone(q, e, W, W*.55, th)
        F.bone(f't{i}a', g+', base', par, p, q, W, 'toe', a, g); F.bone(f't{i}b', g+', tip', f't{i}a', q, e, W, 'toe', b, g); T.append(U(a, b, k=.05))
    fe = U(*T, k=.02); cov = [c1, c2, ell((.0, -.02, u), (arm*1.15, .36, .19))]
    for s in np.linspace(0, .95, 5):   # a row of short covert feathers over the arm
        p = A(*wr)*(1-s)+A(*el)*s; a_ = np.radians(15+62*s); cov.append(cone(p, p+A(np.sin(a_), np.cos(a_), 0)*.42, arm*.85, arm*.5, .6))
    cov = U(*cov, k=.09); base = color if callable(color) else flat(color)
    def col(P):
        w = A(-.1, -.35, u); m = ss(.72, .86, np.hypot((P[:, 0]-w[0])*1.05, (P[:, 1]-w[1])*.8)+.14*(fbm(P, 3, 6)-.5))*ss(-1.2, -.95, P[:, 1]+.8*np.maximum(P[:, 0], 0)); return mix(base(P), np.broadcast_to(cb_, P.shape), m)
    F.add(Part(U(fe, cov, k=.04), col, pile, 'Feathers', rough=.2, groom=1.0)); return F
h('duck', 'Six feathers you can fan out', 'Wing')(lambda: wing('#fbf0d6', '#fffaf0'))
h('goose', 'Broad grey wing', 'Wing')(lambda: wing('#a39c94', '#e9e6e0', 7, 1.7))
def fin(color, tip, ln=1.75, w=.2):
    return flipper([('Front edge', -12, ln, w), ('Middle', 2, ln*.98, w), ('Back edge', 16, ln*.86, w)], lambda P: mix(np.broadcast_to(C(tip), P.shape), np.broadcast_to(C(color), P.shape), ss(.36, .44, P[:, 2])), th=.17, webw=1.06, sc=6, base_r=.34, pile=.04)
h('penguin', 'Stiff swimming flipper, white underneath', 'Flipper')(lambda: fin('#262a35', '#f8f4ec'))
h('flamingo', 'Pink wing with black flight feathers', 'Wing')(lambda: wing('#f79ab0', '#2b2529', 6, 1.7, .16))
h('chicken', 'Short round wing', 'Wing')(lambda: wing('#c4662f', '#8c3f1f', 6, 1.15, .18, short=.65))
h('eagle', 'Long fingered flight feathers', 'Wing')(lambda: wing('#5a3a26', '#38241a', 7, 1.95, .165, (-14, 80)))
h('owl', 'Soft barred wing', 'Wing')(lambda: wing(patches('#c9a880', '#a07c52', 4, .52, 6, .08), '#f2e6d0', 6, 1.45, .19, pile=.1))
h('parrot', 'Red, then blue feathers', 'Wing')(lambda: wing('#e0342f', '#2468c9', 6, 1.65, .17))
h('ostrich', 'Fluffy wing for balance', 'Wing')(lambda: wing('#2a2628', '#f4efe6', 6, 1.2, .2, (-10, 90), pile=.17))
h('frog', 'Four fingers with sticky discs')(lambda: longtoes([('Inner finger', -52, .72, .105, 0), ('Second finger', -16, .82, .105, 0), ('Third finger', 18, .95, .11, 0), ('Outer finger', 54, .78, .105, 0)], '#f0803c', None, .18, 1.7, .32, discs=1.4, body_r=.22, cuff='#6cc04a', cuff_r=.32, cuffp=.035, cuffu=1.25, cuffh=.5))
h('gecko', 'Five round grip pads')(lambda: longtoes([('Inner finger', -84, .6, .13, .06), ('Second finger', -44, .74, .14, .06), ('Middle finger', -2, .8, .14, .06), ('Fourth finger', 40, .74, .14, .06), ('Outer finger', 80, .62, .13, .06)], spots('#8fcf5a', '#f07a3a', 120, .07, umin=0, seed=19), '#5b4a3a', .22, 1.65, .36, discs=1.45, nseg=2, body_r=.28, pile=.03, leg_to=(.0, -.2)))
h('crocodile', 'Five separate fingers')(lambda: longtoes([('Inner finger', -66, .62, .15, .2), ('Second finger', -33, .8, .155, .22), ('Middle finger', 0, .86, .155, .2), ('Fourth finger', 32, .78, .145, 0), ('Outer finger', 64, .62, .135, 0)], patches('#6f8f45', '#557336', 3.5, .52, 4, .1), '#efe5cc', .33, 1.8, .45, scales=1, body_r=.36, pile=.035, legk=.25, leg_to=(0, -.25)))
h('iguana', 'Five slim clawed fingers')(lambda: longtoes([('Inner finger', -70, .58, .12, .2), ('Second finger', -36, .85, .12, .21), ('Middle finger', -4, 1.0, .125, .21), ('Fourth finger', 28, .98, .125, .21), ('Outer finger', 66, .68, .12, .2)], stripes('#5fbf6a', '#2f7f5a', None, 6, .6), '#3a332e', .25, 1.7, .38, body_r=.28, pile=.03, leg_to=(0, -.25), legk=.2))
h('tortoise', 'Flat digging foot with five nails', 'Front foot')(lambda: giant(5, spots('#a48a58', '#6e5a37', 110, .085, seed=14, umin=.1), '#e6d6b4', .66, .56, 1.7, .12, 62, pile=.035, toe=.16, sole='#7c6843'))
h('trex', 'Tiny hand with only two fingers')(lambda: longtoes([('Inner finger', -24, .78, .16, .32), ('Outer finger', 26, .68, .15, .28)], stripes('#5fa06a', '#3b7350', None, 6, .62), '#f4e9cf', .27, 1.7, .42, body_r=.27, pile=.045, k=.1, legk=.2, leg_to=(0, -.25), nseg=2))
h('seal', 'Front flipper with five nails', 'Flipper')(lambda: flipper(D5([-26, -11, 4, 19, 34], [1.6, 1.5, 1.3, 1.1, .88], [.17, .16, .15, .14, .14]), spots('#a9aeb8', '#6b717d', 90, .07, umin=0, seed=18), ('#2f2b2e', [.14]*5, .06), pile=.045, webw=.97))
def turt():
    g = np.random.default_rng(22); cs = np.stack([g.uniform(-1.4, 2, 120), g.uniform(-1.5, 2.6, 120)], 1).astype(np.float32); a, b = C('#e9dca6'), C('#4f8a5b')
    def col(P): D = np.sort([np.hypot(P[:, 0]-c[0], P[:, 1]-c[1]) for c in cs], 0); return mix(np.broadcast_to(a, P.shape), np.broadcast_to(b, P.shape), ss(.03, .055, D[1]-D[0]))
    return flipper(D5([-8, 3, 14, 26, 38], [2.45, 2.4, 2.0, 1.45, 1.0], [.17, .16, .16, .15, .15]), col, ('#3f3a2c', [.13, 0, 0, 0, 0], .55), th=.17, webw=1.05, sc=5, pile=.028)
h('turtle', 'Long wing-like swimming flipper', 'Flipper')(turt)
h('octopus', 'Another arm with its own curl', 'Front arm')(REG['octopus']['fn'])
if __name__ == '__main__': print(len(HREG), set(REG)-set(HREG))

"""One plush LEFT foot per animal, each with a full skeleton."""
from kit import *
REG = {}
def reg(id, title, group, note, bg):
    def d(fn): REG[id] = dict(id=id, title=title, group=group, note=note, bg=bg, fn=fn); return fn
    return d

class Foot:
    def __init__(s, pose='sole'): s.bones, s.parts, s.pose, s.ix = [], [], pose, {}
    def bone(s, id, label, parent, head, tail, r, kind='joint', sdf=None, group=None):
        s.ix[id] = len(s.bones)
        s.bones.append(dict(id=id, label=label, parent=None if parent is None else s.ix[parent], head=A(*head), tail=A(*tail), r=r, kind=kind,
                            sdf=sdf or cone(head, tail, r, r), group=group or label)); return id
    def add(s, part, bones=None): part.bones = bones; s.parts.append(part); return part
    def weights(s, part, P, tau=.05):
        ids = [s.ix[b] for b in part.bones] if part.bones else [i for i, b in enumerate(s.bones) if b['kind'] not in ('claw', 'pad')]
        D = np.stack([np.maximum(s.bones[i]['sdf'](P), -.12) for i in ids], 1)
        W = np.exp(-(D-D.min(1, keepdims=True))/tau); full = np.zeros((len(P), len(s.bones)), np.float32); full[:, ids] = W/W.sum(1, keepdims=True)
        o = np.argsort(-full, 1)[:, :4]; w = np.take_along_axis(full, o, 1); w = np.where(w < .01, 0, w)
        if o.shape[1] < 4: k = 4-o.shape[1]; o = np.pad(o, ((0, 0), (0, k))); w = np.pad(w, ((0, 0), (0, k)))
        return o, w/w.sum(1, keepdims=True)

NAMES = {1: ['Toe'], 2: ['Inner toe', 'Outer toe'], 3: ['Inner toe', 'Middle toe', 'Outer toe'], 4: ['Inner toe', 'Second toe', 'Third toe', 'Outer toe'],
         5: ['Inner toe', 'Second toe', 'Middle toe', 'Fourth toe', 'Outer toe']}
CREAM, WHITE, INK = hexc('#f3e6d0'), hexc('#fbf8f2'), hexc('#26211f')
def C(h): return hexc(h)
def flat(h): c = hexc(h); return lambda P: np.broadcast_to(c, P.shape).copy()

# ------------------------------------------------ soft paws
def paw(n=4, W=.82, tr=.25, tip=1.12, arc=.2, lean=0., knuckle=.42, heel=-1.0, thick=.46, legr=.6, color='#e08a3c', pads='#f2a7a0', main='tri',
        pile=.095, claws=None, cl=.2, cr=.05, sizes=None, beans=True, curl=0., rough=.25, padh=.08, beanr=.62, hal=None, toelen=None, sub_w=.72, web=None, mids=None, padpile=.012, groom=.55):
    F = Foot('sole'); th = thick
    leg = cone((0, heel*.45, .55), (0, heel*.5, 1.75), legr, legr*.94)
    main_b = ell((0, -.02, th), (W*.93, .82, th)); hl = ell((0, heel*.52, th), (W*.76, abs(heel)*.5, th*.98))
    ball = ell((0, .38, th*.98), (W*.98, .42, th*.9))
    F.bone('leg', 'Leg', None, (0, heel*.5, 1.75), (0, heel*.45, .8), legr, sdf=lambda P: leg(P)+.35*ss(.95, .6, P[:, 2]))
    F.bone('foot', 'Ankle', 'leg', (0, heel*.45, .82), (0, 0, th), W*.8, sdf=lambda P: main_b(P)+.02)
    F.bone('heel', 'Heel', 'foot', (0, heel*.4, th), (0, heel*.75, th*.8), W*.55, sdf=lambda P: hl(P)+.10*ss(heel*.62, heel*.3, P[:, 1])*3)
    F.bone('ball', 'Arch', 'foot', (0, .08, th), (0, .5, th), W*.8, sdf=lambda P: ball(P)+.25*ss(.3, 0, P[:, 1]))
    if main: F.bone('pad', 'Main pad', 'ball', (0, .0, .12), (0, .02, -.02), W*.5, kind='pad')
    toes, S, Cl, cb = [], [], [], []
    for i in range(n):
        s = 0 if n == 1 else -1+2*i/(n-1); k = (sizes[i] if sizes else 1.); r = tr*(.5+.5*k)
        ext = (toelen[i] if toelen else 0)
        x1, f1 = s*W*.95, tip-arc*s*s+lean*s-r+ext; x0, f0 = s*W*sub_w, knuckle-arc*.5*s*s
        mx, mf = x0*.45+x1*.55, f0*.45+f1*.55
        a, m, b = (x0, f0, th), (mx, mf, th*.98), (x1, f1, max(r*1.02, th*.72))
        c1, c2 = cone(a, m, r*.98, r), cone(m, b, r, r*.97)
        g = NAMES[n][i]
        F.bone(f't{i}a', g+', base', 'ball', a, m, r, 'toe', c1, g); F.bone(f't{i}b', g+', tip', f't{i}a', m, b, r, 'toe', c2, g)
        toes += [c1, c2]; S.append((x1, f1, r, s))
        if claws:
            d = np.array([x1-x0, f1-f0, 0]); d /= np.linalg.norm(d); p0 = A(*b)+d*r*.72+A(0, 0, r*.22)
            ck = claw(p0, (d[0], d[1], .25), cl, cr, curl=-.9); F.bone(f'c{i}', g+', claw', f't{i}b', p0, p0+d*cl, cr*1.6, 'claw', ck, g); Cl.append(ck); cb.append(f'c{i}')
    if hal:   # grasping big toe on the inner side
        p = [A(*q) for q in hal['pts']]; r = hal['r']; c1, c2 = cone(p[0], p[1], r, r*.98), cone(p[1], p[2], r*.98, r*.9); g = 'Big toe'
        F.bone('ha', g+', base', 'foot', p[0], p[1], r, 'toe', c1, g); F.bone('hb', g+', tip', 'ha', p[1], p[2], r, 'toe', c2, g); toes += [c1, c2]
        S.append((p[2][0], p[2][1], r*.95, 0))
    T = U(*toes, k=.045); body = U(U(main_b, hl, ball, k=.25), T, k=.13); 
    if web: body = U(body, webbing([(x*.8, f*.55) for x, f, r, s in S], [(x*web, f*web) for x, f, r, s in S], th*.8, .09), k=.08)
    body = U(body, leg, k=.3)
    F.add(Part(body, color, pile, 'Fur', curl=curl, rough=rough, groom=groom))
    names_b = [b['id'] for b in F.bones if b['kind'] not in ('claw',)]
    if main:
        M = {'tri': u2(b2(0, .12, W*.40, .24), b2(-W*.34, -.10, W*.24, .20, 25), b2(W*.34, -.10, W*.24, .20, -25), k=.12),
             'bear': u2(b2(0, .14, W*.74, .27), b2(-W*.05, -.32, W*.40, .46), k=.2), 'wide': u2(b2(0, .12, W*.72, .25), k=.1),
             'long': u2(b2(0, .16, W*.66, .30), b2(W*.08, -.35, W*.42, .58), k=.25), 'oval': b2(0, -.05, W*.55, .42),
             'round': b2(0, -.08, W*.60, .52), 'small': u2(b2(0, .16, W*.34, .17), b2(-W*.33, .0, W*.17, .15), b2(W*.33, .0, W*.17, .15), k=.05)}[main] if isinstance(main, str) else main
        sh = u2(M, *[b2(x, f-.01+r*.05, r*beanr, r*beanr*1.12) for x, f, r, s in S], k=.001) if beans else M
        P = pad(body, sh, padh, ucut=th*.8); F.bones[F.ix['pad']]['sdf'] = lambda P: M(P[..., 0], P[..., 1])
        F.add(Part(P, pads, padpile, 'Pads', dens=1.0), names_b)
    if claws: F.add(Part(U(*Cl, k=.004), claws, 0, 'Claws', res=.011), cb)
    return F

def webbing(roots, tips, u, t, sc=1.45):
    """thin sheet joining neighbouring toes; roots/tips = [(x,f)]"""
    def seg(P, a, b):
        a, b = np.array(a), np.array(b); e = b-a; return ((P[..., 0]-a[0])*e[1]-(P[..., 1]-a[1])*e[0])/np.linalg.norm(e)
    sh = []
    for i in range(len(tips)-1):
        q = [roots[i], tips[i], tips[i+1], roots[i+1]]; mid = (np.array(tips[i])+tips[i+1])/2; w = np.linalg.norm(np.array(tips[i+1])-tips[i])/2
        ctr = (np.array(roots[i])+roots[i+1])/2; o = (mid-ctr)/np.linalg.norm(mid-ctr)
        R = w*sc; cc = mid+o*(np.sqrt(max(R*R-w*w, .001)))
        sh.append((q, cc, R))
    def f(P):
        out = None
        for q, cc, R in sh:
            sgn = 1 if seg(np.array([[(q[0][0]+q[2][0])/2, (q[0][1]+q[2][1])/2, 0]]), q[0], q[1])[0] < 0 else -1
            es = [sgn*seg(P, q[j], q[(j+1) % 4]) for j in range(4) if np.linalg.norm(np.array(q[j])-q[(j+1) % 4]) > 1e-3]
            d = np.max(es, 0); d = np.maximum(d, R-np.hypot(P[..., 0]-cc[0], P[..., 1]-cc[1]))
            v = np.stack([np.maximum(d+t*.5, 0), np.maximum(np.abs(P[..., 2]-u)-t*.35, 0)]); e = np.sqrt((v**2).sum(0))-t*.5
            e = np.where(e < -t*.49, np.maximum(d, np.abs(P[..., 2]-u)-t*.85), e)
            out = e if out is None else np.minimum(out, e)
        return out
    pts = np.array(list(roots)+list(tips)); f.box = (A(*pts.min(0), u-t), A(*pts.max(0), u+t)); return f

# colour patterns
def stripes(base, dark, belly=None, s=5.2, w=.52, amp=1.6):
    b, d, w0 = C(base), C(dark), C(belly or base)
    def f(P):
        q = P[:, 1]*s+P[:, 2]*s*.9+amp*2.2*(fbm(P, 1.7, 4)-.5)*2+np.abs(P[:, 0])*1.6; v = .5+.5*np.sin(q*1.35)
        m = ss(w+.12, w+.2, v)*ss(.25, .42, P[:, 2]); c = mix(np.broadcast_to(w0, P.shape), np.broadcast_to(b, P.shape), ss(.02, .4, P[:, 2]+.25*np.abs(P[:, 0])))
        return mix(c, np.broadcast_to(d, P.shape), m)
    return f
def spots(base, dark, n=95, r=.085, ring=False, inner=None, belly=None, seed=3, umin=.3):
    g = np.random.default_rng(seed); cs = []
    while len(cs) < n:
        c = g.uniform([-1.1, -1.4, umin], [1.1, 1.4, 2.4])
        if all(np.linalg.norm(c-q) > r*2.7 for q in cs) or g.random() < .004: cs.append(c)
    cs = np.array(cs, np.float32); b, d, w0 = C(base), C(dark), C(belly or base); inn = C(inner or base)
    def f(P):
        Q = P+.09*np.stack([noise(P, 6, i)-.5 for i in (1, 2, 3)], 1); D = np.min([np.linalg.norm(Q-c, axis=1) for c in cs], 0)
        c = mix(np.broadcast_to(w0, P.shape), np.broadcast_to(b, P.shape), ss(.0, .4, P[:, 2]))
        if ring:
            gap = ss(.42, .5, noise(P, 7, 9)); m = ss(r*1.35, r*1.2, D); c = mix(c, np.broadcast_to(d, P.shape), m*gap); return mix(c, np.broadcast_to(inn, P.shape), ss(r*.85, r*.7, D))
        return mix(c, np.broadcast_to(d, P.shape), ss(r*1.1, r*.9, D))
    return f
def patches(a, b, s=1.1, t=.5, seed=2, e=.02):
    a, b = C(a), C(b); return lambda P: mix(np.broadcast_to(a, P.shape), np.broadcast_to(b, P.shape), ss(t-e, t+e, fbm(P, s, seed)))
def tipped(base, end, f0=.35, f1=.7):
    a, b = C(base), C(end); return lambda P: mix(np.broadcast_to(a, P.shape), np.broadcast_to(b, P.shape), ss(f0, f1, P[:, 1]+.12*(fbm(P, 3, 8)-.5)))
def upto(lo, hi, u0=.9, u1=1.1):
    a, b = C(lo), C(hi); return lambda P: mix(np.broadcast_to(a, P.shape), np.broadcast_to(b, P.shape), ss(u0, u1, P[:, 2]+.2*(fbm(P, 3, 8)-.5)))

Cats, Dogs, Bears, Small, Prim, Mars, Hoof, Big, Bird, Rept, Sea = 'Cats', 'Dogs and foxes', 'Bears', 'Small furry', 'Apes and monkeys', 'Marsupials and sloths', 'Hooves', 'Giants', 'Birds', 'Reptiles and frogs', 'Sea animals'

@reg('cat', 'Cat', Cats, 'Four toe beans and a three-lobed pad', '#bfe3df')
def f(): return paw(color=stripes('#e8923f', '#c2641f', '#fbe9cf', 5.6, .55), pads='#f39a9c', tr=.265)
@reg('lion', 'Lion', Cats, 'Broad golden paw with tucked claws', '#f6d58a')
def f(): return paw(W=.9, tr=.285, color=tipped('#d39a4c', '#e6b96d'), pads='#5b4038', claws='#efe2c8', cl=.15, cr=.05, legr=.66)
@reg('tiger', 'Tiger', Cats, 'Black stripes over orange, cream sole', '#cfe6c4')
def f(): return paw(W=.92, tr=.29, color=stripes('#ee7d22', '#1f1a19', '#fff3df', 4.4, .5), pads='#e79a93', claws='#f2e8d6', cl=.15, cr=.05, legr=.68)
@reg('leopard', 'Leopard', Cats, 'Rosettes that wrap round the ankle', '#f3c9a5')
def f(): return paw(W=.86, tr=.27, color=spots('#e3aa57', '#2a1f1b', 130, .085, True, '#c17f37', '#fbecd2'), pads='#6b4a42', claws='#efe2c8', cl=.13, cr=.045)

@reg('dog', 'Dog', Dogs, 'Retriever paw with rounded nails', '#bcd7ee')
def f(): return paw(W=.8, tr=.26, tip=1.16, arc=.27, color=tipped('#d9a35c', '#f0cf98'), pads='#4b3b3a', claws='#4a403c', cl=.17, cr=.065, pile=.12, rough=.32)
@reg('wolf', 'Wolf', Dogs, 'Long middle toes and dark nails', '#c9cfe6')
def f(): return paw(W=.8, tr=.25, tip=1.24, arc=.36, color=upto('#e6e1d8', '#7f8288', .45, .8), pads='#3a3536', claws='#2d2928', cl=.22, cr=.06, pile=.13, rough=.36)
@reg('fox', 'Fox', Dogs, 'Neat black sock, orange leg', '#fbd9b8')
def f(): return paw(W=.68, tr=.22, tip=1.14, arc=.28, color=upto('#2b2423', '#e0672a', 1.0, 1.15), pads='#6d5552', claws='#cfc3b4', cl=.15, cr=.045, legr=.5, main='small', pile=.11)

@reg('bear', 'Brown bear', Bears, 'Five toes: the big one is on the outside', '#d8c7ee')
def f(): return paw(5, W=.98, tr=.225, tip=1.12, arc=.13, lean=.05, color='#7a4a2a', pads='#d6a878', main='long', claws='#3a2c26', cl=.26, cr=.05, sizes=[.75, .9, 1, 1.05, 1.15], legr=.72, pile=.12, rough=.32)
@reg('polar', 'Polar bear', Bears, 'Wide snow paw with small dark pads', '#9fcbe8')
def f(): return paw(5, W=1.04, tr=.235, tip=1.12, arc=.14, lean=.04, color='#f4efe4', pads='#48454a', main='wide', claws='#3b3738', cl=.17, cr=.05, sizes=[.8, .95, 1, 1.05, 1.1], legr=.76, pile=.13, rough=.34, beanr=.5)
@reg('panda', 'Giant panda', Bears, 'All-black paw with soft grey pads', '#c5e6b9')
def f(): return paw(5, W=.98, tr=.23, tip=1.1, arc=.15, lean=.03, color=upto('#231f22', '#231f22'), pads='#b9a9ac', main='wide', claws='#ded5c8', cl=.17, cr=.05, sizes=[.8, .95, 1, 1.05, 1.08], legr=.74, pile=.12, rough=.32)

@reg('rabbit', 'Rabbit', Small, 'Long hind foot, fur all over the sole', '#f8c8d4')
def f(): return paw(4, W=.62, tr=.2, tip=1.42, arc=.16, knuckle=.72, heel=-1.35, color=upto('#fbf4ea', '#cdb196', .35, .8), pads='#f3a9b4', main=b2(0, -.35, .27, .46), beans=True, beanr=.55, claws='#d9c8b4', cl=.11, cr=.035, legr=.55, pile=.12, thick=.4, rough=.3)
@reg('raccoon', 'Raccoon', Small, 'Slim, hand-like toes', '#d5d9dc')
def f(): return paw(5, W=.74, tr=.155, tip=1.42, arc=.34, knuckle=.42, heel=-1.1, color=upto('#5a524f', '#9a948c', .8, 1.1), pads='#231f1f', main='long', claws='#d9cfc0', cl=.17, cr=.04, legr=.52, thick=.38, beanr=.7, pile=.085)
@reg('redpanda', 'Red panda', Small, 'Black velvet sock, cream furry sole', '#f7bfa0')
def f(): return paw(5, W=.8, tr=.19, tip=1.1, arc=.2, color=lambda P: mix(np.broadcast_to(C('#f0dfc4'), P.shape), upto('#1f1918', '#b5451d', 1.15, 1.3)(P), ss(.12, .3, P[:, 2])), pads='#5d443c', main='small', beanr=.48, claws='#efe4d2', cl=.17, cr=.045, pile=.12, rough=.32)
@reg('otter', 'Otter', Small, 'Webbed hind foot for paddling', '#a9dcd8')
def f(): return paw(5, W=.88, tr=.165, tip=1.38, arc=.28, knuckle=.35, color=upto('#7a563d', '#8a6246'), pads='#3a2c29', main='wide', beanr=.62, claws='#cbbba6', cl=.09, cr=.035, web=.93, thick=.36, legr=.52, pile=.07)
@reg('mouse', 'Mouse', Small, 'Tiny pink foot with skinny toes', '#dcd3f0')
def f(): return paw(5, W=.66, tr=.135, tip=1.46, arc=.42, knuckle=.42, heel=-1.25, color=upto('#f4b3ae', '#a59b98', .72, .85), pads='#ee8f90', main=u2(b2(-.2, .28, .15, .14), b2(.2, .28, .15, .14), b2(-.17, -.3, .14, .2), b2(.12, -.1, .14, .17), b2(0, .42, .13, .12), k=.005), claws='#fdf3ea', cl=.13, cr=.032, thick=.3, legr=.46, pile=.045, beanr=.72)
@reg('hedgehog', 'Hedgehog', Small, 'Short round foot with little nails', '#e8d7a8')
def f(): return paw(5, W=.78, tr=.18, tip=1.0, arc=.22, heel=-.85, color='#a98463', pads='#e3a79a', main='wide', claws='#5b4639', cl=.17, cr=.042, pile=.075, legr=.55)

@reg('monkey', 'Monkey', Prim, 'A gripping big toe, like a thumb', '#f9d98f')
def f(): return paw(4, W=.6, tr=.165, tip=1.5, arc=.22, lean=-.06, knuckle=.5, heel=-1.15, color='#8a5a36', pads='#eab98f', main=u2(b2(0, .1, .42, .42), b2(0, -.5, .33, .45), k=.25), beanr=.85, thick=.38, legr=.5, pile=.08, padh=.06,
    toelen=[0, .05, .04, -.02], hal=dict(pts=[(-.42, -.25, .36), (-.86, .12, .33), (-1.0, .5, .3)], r=.19))
@reg('gorilla', 'Gorilla', Prim, 'Heavy black foot, strong big toe', '#b8cfc9')
def f(): return paw(4, W=.72, tr=.2, tip=1.26, arc=.16, lean=-.08, knuckle=.45, heel=-1.15, color='#262325', pads='#5a5152', main=u2(b2(0, .1, .52, .42), b2(0, -.5, .42, .48), k=.25), beanr=.88, thick=.44, legr=.62, pile=.11, padh=.07,
    hal=dict(pts=[(-.5, -.2, .42), (-.95, .2, .38), (-1.08, .6, .34)], r=.25))

def koala():
    F = paw(4, W=.78, tr=.215, tip=1.12, arc=.16, knuckle=.42, color='#9b9ba0', pads='#4c4145', main=u2(b2(.02, .08, .5, .34), b2(0, -.35, .36, .36), k=.2), claws='#2c2729', cl=.26, cr=.05, sizes=[.62, .62, 1.1, 1.0], pile=.13, rough=.36, beanr=.6,
            hal=dict(pts=[(-.5, -.15, .42), (-.9, .08, .38), (-1.12, .3, .34)], r=.24)); return F
reg('koala', 'Koala', Mars, 'Clawless big toe and two slim grooming toes', '#cfe4b4')(koala)
@reg('kangaroo', 'Kangaroo', Mars, 'One huge toe does the jumping', '#f4c49a')
def f():
    F = Foot('sole'); th = .38; col = upto('#a2724b', '#c39a72', .5, 1.0)
    leg = cone((0, -1.0, .5), (0, -1.05, 1.8), .5, .52); sole = cone((0, -1.2, th), (0, .35, th), .42, .46)
    F.bone('leg', 'Leg', None, (0, -1.05, 1.8), (0, -1, .8), .5, sdf=lambda P: leg(P)+.35*ss(.95, .6, P[:, 2])); F.bone('foot', 'Ankle', 'leg', (0, -1.0, .75), (0, -.3, th), .45, sdf=lambda P: sole(P)+.2*ss(-.2, .1, P[:, 1])+.2*ss(-1.0, -1.2, P[:, 1]))
    F.bone('heel', 'Heel', 'foot', (0, -1.0, th), (0, -1.4, th), .4, sdf=lambda P: sole(P)+.4*ss(-1.2, -.95, P[:, 1])); F.bone('ball', 'Arch', 'foot', (0, -.15, th), (0, .35, th), .46, sdf=lambda P: sole(P)+.3*ss(.05, -.25, P[:, 1]))
    F.bone('pad', 'Main pad', 'foot', (0, -.4, .1), (0, -.4, -.02), .3, 'pad')
    toes, cl, cb, S = [], [], [], []
    for i, (g, x0, x1, f0, f1, r, c, cr) in enumerate([('Tiny toe', -.40, -.60, .2, .62, .10, .16, .035), ('Tiny twin toe', -.28, -.41, .3, .72, .10, .16, .035), ('Big jumping toe', .02, .03, .4, 1.36, .27, .34, .095), ('Outer toe', .40, .60, .2, .8, .185, .24, .06)]):
        a, b = A(x0, f0, th), A(x1, f1, max(r, th*.8)); m = (a+b)/2; c1, c2 = cone(a, m, r, r), cone(m, b, r, r*.95); toes += [c1, c2]; d = (b-a)/np.linalg.norm(b-a)
        F.bone(f't{i}a', g+', base', 'ball', a, m, r, 'toe', c1, g); F.bone(f't{i}b', g+', tip', f't{i}a', m, b, r, 'toe', c2, g)
        p = b+d*r*.7; ck = claw(p, d+A(0, 0, .15), c, cr, -.7); F.bone(f'c{i}', g+', claw', f't{i}b', p, p+d*c, cr*1.4, 'claw', ck, g); cl.append(ck); cb.append(f'c{i}'); S.append(b2(x1, f1-.02, r*.68, r*.85))
    body = U(U(sole, U(*toes, k=.04), k=.1), leg, k=.3); F.add(Part(body, col, .08, 'Fur'))
    M = u2(b2(0, .1, .27, .34), b2(0, -.75, .2, .55), k=.2); P = pad(body, u2(M, *S, k=.001), .07, th*.8); F.bones[F.ix['pad']]['sdf'] = lambda P: M(P[..., 0], P[..., 1])
    F.add(Part(P, '#5a433b', .012, 'Pads'), [b['id'] for b in F.bones if b['kind'] != 'claw']); F.add(Part(U(*cl, k=.004), '#3b302b', 0, 'Claws', res=.012), cb); return F
@reg('sloth', 'Sloth', Mars, 'Three long hooks and shaggy fur', '#bfe0c0')
def f(): return paw(3, W=.6, tr=.235, tip=.98, arc=.06, heel=-1.05, color=patches('#a89274', '#8a7558', 2.2, .5, 5, .2), pads='#6b554a', main='oval', beans=False, claws='#e8d9b8', cl=.85, cr=.105, pile=.17, rough=.42, legr=.58)

# ------------------------------------------------ hooves
def leg_bones(F, h=2.35, r=.4, ank=.95, f=-.1):
    F.bone('leg', 'Leg', None, (0, f-.1, h), (0, f-.08, 1.6), r); F.bone('shin', 'Upper joint', 'leg', (0, f-.08, 1.65), (0, f-.05, ank+.05), r); F.bone('foot', 'Ankle', 'shin', (0, f-.05, ank), (0, f, ank-.35), r*1.05)
def hoofed(color, hoof, legr=.36, fet=.46, h=2.4, hw=.30, hl=.52, hh=.5, gap=.035, splay=8, pile=.08, dew=True, curl=0., rough=.25, dewc=None, ank=1.0):
    F = Foot('stand'); leg_bones(F, h-.1, legr, ank)
    L = U(cone((0, -.18, h-legr), (0, -.14, 1.35), legr*1.05, legr), cone((0, -.14, 1.35), (0, -.08, ank), legr, fet), k=.15); H, hb, P2 = [], [], []
    for sgn, g in ((-1, 'Inner toe'), (1, 'Outer toe')):
        x = sgn*(hw+gap); i = 'a' if sgn < 0 else 'b'
        kn = cone((sgn*hw*.62, -.03, ank-.12), (x, .06, hh+.12), hw*1.12, hw*1.06); P2.append(kn)
        F.bone('p'+i, g+', knuckle', 'foot', (sgn*hw*.62, -.03, ank-.1), (x, .06, hh+.1), hw, 'toe', kn, g)
        b = ell((x, .12, hh*.42), (hw, hl, hh*.95), yaw=sgn*-splay); tipc = ell((x+sgn*.02, .34, hh*.24), (hw*.78, hl*.72, hh*.62), yaw=sgn*-splay)
        q = U(b, tipc, k=.12); q = inter(q, lambda P, s=sgn: gap*.6-P[..., 0]*s, .06); q = inter(inter(q, above(0.), .09), below(hh+.05), .05); H.append(q)
        F.bone('h'+i, g+', hoof', 'p'+i, (x, .08, hh+.05), (x, .4, .15), hw, 'toe', q, g); hb.append('h'+i)
    dc = []
    if dew:
        for sgn, g in ((-1, 'Inner dewclaw'), (1, 'Outer dewclaw')):
            p = A(sgn*.21, -.08-fet*.88, ank-.18); ck = cone(p, p+A(sgn*.03, -.06, -.17), .115, .075); i = 'dc'+str(sgn); F.bone(i, g, 'foot', p+A(0, .08, .05), p+A(0, -.06, -.17), .12, 'toe', ck, g); dc.append(ck); hb.append(i)
    body = U(U(L, k=.1) if False else L, U(*P2, k=.03), k=.16); body = groove(body, lambda P: P[..., 2]-(hh+.04), .03, .05); body = inter(body, above(hh-.02), .05)
    F.add(Part(body, color, pile, 'Fur', curl=curl, rough=rough), ['leg', 'shin', 'foot', 'pa', 'pb']); F.add(Part(U(*H, *dc, k=.004), hoof, .016, 'Hoof', res=.02, rough=.15), hb); return F

@reg('cow', 'Cow', Hoof, 'Split hoof with two dewclaws', '#bfe0a8')
def f(): return hoofed(patches('#f7f1e8', '#2a2324', 1.0, .5, 14), '#6b5a50', .4, .5, hw=.33, hl=.58)
@reg('pig', 'Pig', Hoof, 'Short pink trotter', '#f9e2a0')
def f(): return hoofed('#f3adab', '#c77f7c', .42, .47, 2.1, hw=.29, hl=.46, hh=.46, pile=.05)
@reg('sheep', 'Sheep', Hoof, 'Curly wool down to a small dark hoof', '#a8d5ea')
def f(): return hoofed('#f6eedd', '#3b3331', .46, .52, 2.2, hw=.27, hl=.45, pile=.12, curl=.035, rough=.2)
@reg('goat', 'Goat', Hoof, 'Nimble split hoof with a hidden grip', '#f3cfae')
def f(): return hoofed(upto('#4b372c', '#c9a47c', 1.2, 1.4), '#2f2724', .33, .42, 2.35, hw=.25, hl=.46, splay=12, pile=.1, rough=.32)
@reg('deer', 'Deer', Hoof, 'Slim leg on two pointed toes', '#d9e2b0')
def f(): return hoofed(upto('#e8cfab', '#a9683a', .8, 1.5), '#2a2220', .27, .34, 2.6, hw=.21, hl=.5, hh=.48, splay=5, pile=.06)
@reg('giraffe', 'Giraffe', Hoof, 'Dinner-plate hoof under a patched leg', '#f9d58c')
def f():
    g = np.random.default_rng(5); cs = np.stack([g.uniform(-.7, .7, 60), g.uniform(-.8, .7, 60), g.uniform(.9, 2.9, 60)], 1).astype(np.float32); a, b = C('#f7e3bd'), C('#b5662c')
    def col(P):
        D = np.sort([np.linalg.norm((P-c)*A(1, 1, .8), axis=1) for c in cs], 0); return mix(np.broadcast_to(a, P.shape), np.broadcast_to(b, P.shape), ss(.055, .085, D[1]-D[0])*ss(.95, 1.15, P[:, 2]))
    return hoofed(col, '#4a3a30', .38, .47, 2.75, hw=.35, hl=.62, hh=.52, dew=False, pile=.055, ank=1.05)
@reg('camel', 'Camel', Hoof, 'Two wide toes on one soft cushion', '#f7dba6')
def f():
    F = Foot('stand'); leg_bones(F, 2.3, .4, 1.0); L = U(cone((0, -.2, 2.0), (0, -.14, 1.3), .42, .38), cone((0, -.14, 1.3), (0, -.1, .8), .38, .47), k=.15); T, cl, cb = [], [], []
    for sgn, g in ((-1, 'Inner toe'), (1, 'Outer toe')):
        i = 'a' if sgn < 0 else 'b'; a, m, b = (sgn*.2, -.05, .5), (sgn*.36, .2, .36), (sgn*.42, .62, .27); c1, c2 = cone(a, m, .42, .37), cone(m, b, .37, .29); T.append(U(c1, c2, k=.1))
        F.bone('t'+i+'a', g+', base', 'foot', a, m, .4, 'toe', c1, g); F.bone('t'+i+'b', g+', tip', 't'+i+'a', m, b, .33, 'toe', c2, g)
        n = ell((sgn*.45, .84, .30), (.17, .15, .13), pitch=-30); F.bone('c'+i, g+', nail', 't'+i+'b', (sgn*.44, .7, .3), (sgn*.45, .95, .26), .15, 'claw', n, g); cl.append(n); cb.append('c'+i)
    cush = ell((0, .06, .15), (.86, .82, .2)); F.bone('pad', 'Sole cushion', 'foot', (0, .05, .16), (0, .05, 0), .6, 'pad', cush)
    body = inter(U(L, U(*T, k=.05), k=.2), above(.08), .06); F.add(Part(body, '#cf9f68', .1, 'Fur', rough=.3)); F.add(Part(inter(cush, above(0), .06), '#7d5b45', .014, 'Sole'), ['pad', 'taa', 'tab', 'tba', 'tbb', 'foot']); F.add(Part(U(*cl, k=.01), '#453528', 0, 'Nails', res=.014), cb); return F

def horse(color, hoof, feather=None, pile=.07):
    F = Foot('stand'); leg_bones(F, 2.35, .36, 1.12, f=-.15); L = U(cone((0, -.28, 2.15), (0, -.25, 1.4), .37, .33), cone((0, -.25, 1.4), (0, -.24, 1.12), .33, .43), cone((0, -.24, 1.1), (0, .0, .66), .40, .47), k=.12)
    F.bone('past', 'Pastern', 'foot', (0, -.2, 1.0), (0, 0, .62), .43, 'toe', cone((0, -.18, .92), (0, 0, .62), .4, .45), 'Pastern')
    hf = cone((0, .02, .62), (0, .14, .02), .50, .70); hf = inter(inter(hf, above(0), .07), below(.64), .06)
    F.bone('hoof', 'Hoof', 'past', (0, .02, .62), (0, .5, .2), .62, 'toe', hf, 'Hoof')
    fr = lambda P: hf(P)+.3*ss(-.1, .3, P[..., 1]); F.bone('hi', 'Inner heel bulb', 'hoof', (-.24, -.38, .3), (-.28, -.56, .18), .22, 'toe', ell((-.25, -.48, .26), (.24, .2, .24)), 'Heel bulbs'); F.bone('ho', 'Outer heel bulb', 'hoof', (.24, -.38, .3), (.28, -.56, .18), .22, 'toe', ell((.25, -.48, .26), (.24, .2, .24)), 'Heel bulbs')
    H = U(hf, ell((-.25, -.48, .24), (.24, .2, .24)), ell((.25, -.48, .24), (.24, .2, .24)), k=.06); H = inter(H, above(0), .06)
    F.add(Part(inter(L, above(.56), .06), color, pile, 'Fur'), ['leg', 'shin', 'foot', 'past']); F.add(Part(H, hoof, .016, 'Hoof', res=.021, rough=.15), ['hoof', 'hi', 'ho']); 
    if feather: 
        q = U(ell((0, -.42, .95), (.42, .30, .34), pitch=20), ell((0, -.1, .72), (.52, .5, .2)), k=.15); F.add(Part(q, feather, .3, 'Feathering', dens=1.4, groom=1.5, rough=.3), ['foot', 'past'])
    return F
@reg('horse', 'Horse', Hoof, 'One solid hoof under silky feathering', '#c4dcef')
def f(): return horse(upto('#fbf3e6', '#8a4f2b', 1.3, 1.42), '#574740', '#fbf4e8')
@reg('zebra', 'Zebra', Hoof, 'One narrow hoof, stripes to the ankle', '#f6b9a2')
def f():
    a, b = C('#faf6ee'), C('#1d1a1b'); return horse(lambda P: mix(np.broadcast_to(a, P.shape), np.broadcast_to(b, P.shape), ss(.46, .54, .5+.5*np.sin(P[:, 2]*17+2.4*(fbm(P, 1.8, 3)-.5)*2+P[:, 1]*1.8))), '#2f2a2a', pile=.055)

# ------------------------------------------------ giants
def giant(n, color, nail, r=.78, legr=.68, h=2.2, nr=.17, spread=62, wr=True, pile=.05, toe=0., sole='#8f8685'):
    F = Foot('stand'); leg_bones(F, h-.1, legr, 1.05, f=-.05); L = U(cone((0, -.12, h-legr), (0, -.05, 1.0), legr*1.04, legr*.98), cone((0, -.05, 1.0), (0, .03, .42), legr*.98, r), k=.2); T, N, nb = [], [], []
    names = NAMES[n]
    for i in range(n):
        a = np.radians(-spread+2*spread*i/(n-1)); d = A(np.sin(a), np.cos(a), 0); p0 = A(0, .03, .4)+d*(r*.45); p1 = A(0, .03, .30)+d*(r*(.78+toe)); tr = .24+toe*.12; c1 = cone(p0, p1, tr*1.1, tr); T.append(c1)
        F.bone(f't{i}', names[i], 'foot', p0, p1, tr, 'toe', c1, names[i]); q = p1+d*tr*.93; q[2] = .27
        nl = ell(q, (nr*1.05, nr*.42, nr*1.0), yaw=-np.degrees(a), pitch=0); F.bone(f'c{i}', names[i]+', nail', f't{i}', q-d*.08, q+d*.07, nr, 'claw', nl, names[i]); N.append(nl); nb.append(f'c{i}')
    body = U(L, U(*T, k=.07), k=.16); body = inter(body, above(.03), .1)
    if wr:
        b0 = body
        for z, dp in ((1.62, .03), (1.32, .04), (1.05, .045), (.82, .035)): body = groove(body, lambda P, z=z: P[..., 2]-z-.10*np.sin(P[..., 0]*2.1+z*5)-.06*P[..., 1], dp, .035)
    s = lambda P: np.maximum(np.maximum(body(P)-.02, P[..., 2]-.14), -P[..., 2]-.0); s.box = (body.box[0]-.05, A(*body.box[1][:2]+.05, .16)); s2 = ell((0, .06, .07), (r*.98, r*1.0, .09)); F.bone('pad', 'Sole cushion', 'foot', (0, .05, .15), (0, .05, 0), r*.7, 'pad', s2)
    F.add(Part(body, color, pile, 'Fur', rough=.2)); F.add(Part(s2, sole, .014, 'Sole'), ['pad']); F.add(Part(U(*N, k=.004), nail, 0, 'Nails', res=.014), nb); return F
@reg('elephant', 'Elephant', Big, 'Round pillar foot with four toenails', '#f7c6b4')
def f(): return giant(4, '#9a9ba6', '#efe3d3', .84, .74, 2.25, .185)
@reg('hippo', 'Hippo', Big, 'Four spread toes, slightly webbed', '#b7dfd6')
def f(): return giant(4, upto('#c08f98', '#8d7480', .3, 1.0), '#5a474c', .72, .66, 2.0, .13, 66, toe=.22)
@reg('rhino', 'Rhino', Big, 'Three toes, the middle one largest', '#d5dca6')
def f(): return giant(3, '#8d8a88', '#4f4844', .76, .66, 2.1, .2, 54, toe=.12)

# ------------------------------------------------ birds, reptiles, frogs: long toes
def longtoes(toes, color, claws=None, legr=.17, h=2.3, ank=.42, cuff=None, web=None, webc=None, pile=.022, body_r=.2, pose='stand', u=.0, extra=None, k=.07, leg_to=(0, -.12), cuff_r=.42, cuffp=.13, cuffu=1.75, nseg=3, discs=None, rough=.18, legk=.12, scales=0., cuffh=.4, pads=None):
    """toes: list of (label, angle deg from forward (+outer), length, radius, claw length, web weight)"""
    F = Foot(pose); c0 = A(0, 0, ank); lt = A(leg_to[0], leg_to[1], h-legr)
    mid = (c0*.5+lt*.5); L = U(cone(c0, mid, legr*1.08, legr), cone(mid, lt, legr, legr*1.08), k=.05)
    F.bone('leg', 'Leg', None, lt, mid, legr*1.2); F.bone('shin', 'Upper joint', 'leg', mid, c0*.75+mid*.25, legr*1.1); F.bone('foot', 'Ankle', 'shin', c0, c0+A(0, .02, -.2), body_r, sdf=ell(c0-A(0, 0, .1), (body_r*1.15, body_r*1.15, body_r)))
    T, Cl, cb, roots, tips, tb, wb = [], [], [], [], [], [], []; fork = []
    for i, (g, ang, ln, r, cl) in enumerate(toes):
        a = np.radians(ang); d = A(np.sin(a), np.cos(a), 0); p = A(0, 0, max(ank-.14, r))+d*body_r*.5; pts = [p]; par = 'foot'; seg = ln/nseg; segn = ['base', 'middle', 'tip'] if nseg == 3 else ['base', 'tip'] if nseg == 2 else ['base', 'lower', 'upper', 'tip']
        for j in range(nseg):
            q = A(0, 0, 0)+d*(body_r*.5+seg*(j+1)); q[2] = max(r*(1.03-.05*j), p[2]*(1-(j+1)/nseg)**1.6+r*.98)+(r*.35 if j < nseg-1 and not web else 0); r0, r1 = r*(1.1-.10*j), r*(1.1-.10*(j+1)); r1 = r1*(discs or 1) if j == nseg-1 else r1
            c = cone(pts[-1], q, r0, r1); pid = f't{i}{"abcd"[j]}'; F.bone(pid, f'{g}, {segn[j]}', par, pts[-1], q, r0, 'toe', c, g); T.append(c); pts.append(q); par = pid
            if scales and j < nseg: T.append(ell(q+A(0, 0, r*.12), (r1*1.18,)*3))
        if discs: T.append(ell(pts[-1]+d*r*.3, (r*discs*1.25, r*discs*1.25, r*.85), yaw=-ang))
        if cl:
            e = pts[-1]+d*r*.55+A(0, 0, r*.15); ck = claw(e, (d[0], d[1], .32), cl, r*.62, -1.25); F.bone(f'c{i}', g+', claw', par, e, e+d*cl*.9, r*.7, 'claw', ck, g); Cl.append(ck); cb.append(f'c{i}')
        roots.append(d[:2]*body_r*.4); tips.append((d*(body_r*.5+ln*(web or 0)))[:2]); tb.append([ang, ln])
    parts = [U(*T, k=.03), ell(c0-A(0, 0, .12), (body_r*1.1, body_r*1.1, body_r))]
    if web:
        w = [i for i, t in enumerate(tb) if abs(t[0]) < 90]; W = webbing([tuple(roots[i]) for i in w], [tuple(tips[i]) for i in w], toes[0][3]*.8, .085)
        if webc: F.add(Part(W, webc, .013, 'Web', res=.02))
        else: parts.append(W)
    foot = U(*parts, k=k); body = U(foot, L, k=legk)
    body = inter(body, above(0.0), .03); F.add(Part(body, color, pile, 'Foot', rough=rough, res=.019))
    if cuff:
        q = U(ell((leg_to[0]*.9, leg_to[1]*.9, cuffu+cuffh*.35), (cuff_r, cuff_r, cuffh)), ell((leg_to[0]*.7, leg_to[1]*.7, cuffu-cuffh*.35), (cuff_r*.8, cuff_r*.8, cuffh*.7)), cone(A(leg_to[0]*.9, leg_to[1]*.9, cuffu), A(leg_to[0], leg_to[1], max(h-legr+.03, cuffu+.05)), cuff_r*.85, max(legr*1.08+.14, cuff_r*.72)), k=.2)
        F.bone('cuff', 'Leg fluff', 'shin' if cuffu < 1.5 else 'leg', (leg_to[0]*.9, leg_to[1]*.9, cuffu+cuffh), (leg_to[0]*.8, leg_to[1]*.8, cuffu-cuffh), cuff_r, 'joint', q, 'Leg fluff'); F.add(Part(q, cuff, cuffp, 'Leg fluff', groom=.9, rough=.34), ['cuff'])
        F.bones[F.ix['cuff']]['kind'] = 'claw' if False else 'joint'
        for pt in F.parts:
            if pt.bones is None: pt.bones = [b['id'] for b in F.bones if b['kind'] != 'claw' and b['id'] != 'cuff']
    if Cl: F.add(Part(U(*Cl, k=.004), claws, 0, 'Claws', res=.011), cb)
    return F
B3 = lambda ln, r, cl, sp=34, back=.45, mid=1.12: [('Inner toe', -sp, ln, r, cl), ('Middle toe', 0, ln*mid, r, cl), ('Outer toe', sp, ln*1.0, r, cl)]+([('Back toe', 168, ln*back, r*.9, cl*.8)] if back else [])

@reg('duck', 'Duck', Bird, 'Three webbed toes and a small back toe', '#a5d8f0')
def f(): return longtoes(B3(1.12, .125, .1, 33, .32), '#f39a2b', '#d97f1a', .15, 2.2, .4, cuff='#fbf3df', web=.97, cuff_r=.44)
@reg('goose', 'Goose', Bird, 'Wide pink paddles', '#d2e7b8')
def f(): return longtoes(B3(1.2, .135, .09, 38, .28), '#ef8a76', '#c9604f', .17, 2.1, .4, cuff='#e9e6e0', web=.95, cuff_r=.5, cuffu=1.55)
@reg('penguin', 'Penguin', Bird, 'Stubby webbed foot with thick nails', '#a9d3f3')
def f(): return longtoes(B3(.86, .17, .24, 30, .24, 1.08), '#f2a33c', '#3a3130', .3, 1.75, .42, cuff='#f8f4ec', web=.86, cuff_r=.66, cuffu=1.12, cuffh=.46, body_r=.32, pile=.03)
@reg('flamingo', 'Flamingo', Bird, 'Pencil leg over a neat web', '#fbd3c4')
def f(): return longtoes(B3(.95, .10, .07, 34, .22), '#f2708a', '#5a3440', .115, 2.9, .36, cuff='#f79ab0', web=.9, cuff_r=.4, cuffu=2.35, body_r=.17)
@reg('chicken', 'Chicken', Bird, 'Three toes forward, one back', '#f7d774')
def f(): return longtoes(B3(1.0, .125, .22, 44, .55), '#f0b43c', '#8a6a3a', .15, 2.2, .42, cuff='#c4662f', scales=1, cuff_r=.46)
@reg('eagle', 'Eagle', Bird, 'Four toes with big curved talons', '#b9d2ea')
def f(): return longtoes([('Inner toe', -46, .85, .165, .5), ('Middle toe', 0, 1.0, .165, .48), ('Outer toe', 44, .85, .155, .42), ('Back toe', 180, .55, .17, .56)], '#f0b52e', '#2a2526', .22, 2.1, .5, cuff='#5a3a26', scales=1, cuff_r=.56, cuffu=1.45, cuffp=.17, body_r=.26)
@reg('owl', 'Owl', Bird, 'Feathered right down to the talons', '#cabfe6')
def f(): return longtoes([('Inner toe', -36, .72, .185, .36), ('Middle toe', 4, .82, .185, .36), ('Outer toe', 62, .7, .175, .33), ('Back toe', 178, .42, .17, .34)], patches('#f2e6d0', '#c9a880', 4, .56, 6, .08), '#2c2627', .3, 2.0, .5, pile=.1, cuff=patches('#f2e6d0', '#b48c62', 4, .52, 6, .08), cuff_r=.56, cuffu=1.4, body_r=.3, rough=.3, cuffp=.15)
@reg('parrot', 'Parrot', Bird, 'Two toes forward, two back, for climbing', '#f9b8a4')
def f(): return longtoes([('Inner front toe', -20, .78, .15, .24), ('Outer front toe', 20, 1.0, .155, .24), ('Outer back toe', 148, .85, .15, .24), ('Inner back toe', -150, .6, .14, .22)], '#8b8a92', '#2c2a2e', .2, 1.95, .45, cuff='#e0342f', scales=1, cuff_r=.52, cuffu=1.4, body_r=.24)
@reg('ostrich', 'Ostrich', Bird, 'Only two toes, built for running', '#f3dcae')
def f(): return longtoes([('Big inner toe', -8, 1.2, .24, .32), ('Small outer toe', 40, .8, .165, .0)], '#d9a99a', '#5a4640', .24, 2.7, .55, cuff='#2a2628', scales=0, cuff_r=.5, cuffu=2.15, body_r=.29, pile=.028)

@reg('frog', 'Tree frog', Rept, 'Sticky discs on five webbed toes', '#f9e08e')
def f(): return longtoes([('Inner toe', -66, .7, .105, 0), ('Second toe', -36, .9, .105, 0), ('Middle toe', -8, 1.08, .11, 0), ('Fourth toe', 20, 1.22, .11, 0), ('Outer toe', 50, .98, .105, 0)], '#f0803c', None, .2, 1.8, .34, web=.62, webc='#f6b05c', discs=1.35, body_r=.24, cuff='#6cc04a', cuff_r=.36, cuffp=.035, cuffu=1.35, cuffh=.5)
@reg('gecko', 'Gecko', Rept, 'Five wide grippy toe pads', '#bfe6da')
def f(): return longtoes([('Inner toe', -78, .66, .13, .06), ('Second toe', -40, .8, .14, .06), ('Middle toe', -4, .88, .14, .06), ('Fourth toe', 32, .84, .14, .06), ('Outer toe', 72, .7, .13, .06)], spots('#8fcf5a', '#f07a3a', 120, .07, umin=0, seed=9), '#5b4a3a', .24, 1.75, .36, discs=1.45, nseg=2, body_r=.3, pile=.03, leg_to=(.0, -.25))
@reg('crocodile', 'Crocodile', Rept, 'Four webbed toes, claws on three', '#f4d59a')
def f(): return longtoes([('Inner toe', -46, .82, .17, .24), ('Second toe', -15, 1.02, .175, .24), ('Third toe', 15, 1.05, .17, .22), ('Outer toe', 46, .86, .15, 0)], patches('#6f8f45', '#557336', 3.5, .52, 4, .1), '#efe5cc', .36, 1.85, .45, web=.6, scales=1, body_r=.4, pile=.035, legk=.25, leg_to=(0, -.3))
@reg('iguana', 'Iguana', Rept, 'Very long fourth toe', '#f7c3cb')
def f(): return longtoes([('Inner toe', -58, .6, .125, .2), ('Second toe', -30, .88, .125, .22), ('Middle toe', -6, 1.2, .13, .22), ('Fourth toe', 14, 1.42, .13, .22), ('Outer toe', 62, .85, .125, .2)], stripes('#5fbf6a', '#2f7f5a', None, 6, .6), '#3a332e', .27, 1.75, .38, body_r=.3, pile=.03, leg_to=(0, -.3), legk=.2)
@reg('tortoise', 'Tortoise', Rept, 'Stumpy scaled column with blunt nails', '#cfe3ae')
def f(): return giant(4, spots('#a48a58', '#6e5a37', 110, .085, seed=4, umin=.1), '#e6d6b4', .62, .56, 1.75, .13, 56, pile=.035, toe=.1, sole='#7c6843')
@reg('trex', 'T. rex', Rept, 'Three mighty toes and a tiny spur', '#f5b98c')
def f(): return longtoes([('Inner toe', -34, .92, .25, .36), ('Middle toe', 0, 1.15, .27, .38), ('Outer toe', 34, .92, .25, .36), ('Spur toe', -140, .38, .13, .2)], stripes('#5fa06a', '#3b7350', None, 4.5, .62), '#f4e9cf', .42, 2.15, .62, body_r=.46, pile=.045, k=.14, legk=.28, leg_to=(0, -.32), nseg=2)

# ------------------------------------------------ sea animals
def flipper(digs, color, claws=None, base_r=.42, th=.13, pile=.03, webw=.95, stem=1.0, pose='sole', rough=.2, sc=1.45, u=.4):
    F = Foot(pose); leg = cone((0, -1.0, u), (0, -1.35, u+.75), base_r*1.0, base_r*1.15, .85)
    F.bone('leg', 'Leg', None, (0, -1.35, u+.8), (0, -1.05, u+.1), base_r, sdf=leg); st = cone((0, -1.0, u), (0, -.35, u), base_r, base_r*.95, .62); F.bone('foot', 'Ankle', 'leg', (0, -1.0, u), (0, -.4, u), base_r, sdf=st); F.bone('ball', 'Arch', 'foot', (0, -.45, u), (0, -.15, u), base_r*.9, sdf=ell((0, -.2, u), (base_r*1.1, .3, .22)))
    T, R, E, Cl, cb = [], [], [], [], []
    for i, (g, ang, ln, r) in enumerate(digs):
        a = np.radians(ang); d = A(np.sin(a), np.cos(a), 0); p = A(np.sin(a)*base_r*.8, -.35, u); par = 'ball'; seg = ln/3; sn = ['base', 'middle', 'tip']
        for j in range(3):
            q = p+d*seg; c = cone(p, q, r*(1-.12*j), r*(.88-.12*j)); F.bone(f't{i}{"abc"[j]}', f'{g}, {sn[j]}', par, p, q, r, 'toe', c, g); par = f't{i}{"abc"[j]}'; T.append(c); p = q
        s0 = A(np.sin(a)*base_r*.8, -.35, u); R.append(tuple(s0[:2])); E.append(tuple((s0+d*ln*webw)[:2]))
        if claws and claws[1][i]: e = p-d*ln*claws[2]+A(0, 0, r*.7); ck = claw(e, (d[0], d[1], .3), claws[1][i], .04, -.8); F.bone(f'c{i}', g+', nail', par, e, e+d*claws[1][i], .06, 'claw', ck, g); Cl.append(ck); cb.append(f'c{i}')
    body = U(U(*T, k=.05), webbing(R, E, u, th, sc), st, ell((0, -.2, u), (base_r*1.15, .34, .24)), k=.12); body = U(body, leg, k=.2)
    F.add(Part(body, color, pile, 'Flipper', rough=rough, res=.021))
    if Cl: F.add(Part(U(*Cl, k=.004), claws[0], 0, 'Nails', res=.011), cb)
    return F
D5 = lambda a, l, r: list(zip(NAMES[5], a, l, r))
@reg('seal', 'Seal', Sea, 'Fan flipper, longest at both edges', '#bcd9ee')
def f(): return flipper(D5([-40, -20, 0, 20, 40], [1.75, 1.5, 1.38, 1.5, 1.75], [.17, .14, .13, .14, .17]), spots('#a9aeb8', '#6b717d', 90, .07, umin=0, seed=8), ('#2f2b2e', [.12]*5, .12), pile=.045)
@reg('turtle', 'Sea turtle', Sea, 'Smooth paddle with giraffe-like scales', '#9fdccb')
def f():
    g = np.random.default_rng(12); cs = np.stack([g.uniform(-1.4, 1.4, 90), g.uniform(-1.5, 1.6, 90), np.full(90, .4)], 1).astype(np.float32); a, b = C('#e9dca6'), C('#4f8a5b')
    def col(P): D = np.sort([np.hypot(P[:, 0]-c[0], P[:, 1]-c[1]) for c in cs], 0); return mix(np.broadcast_to(a, P.shape), np.broadcast_to(b, P.shape), ss(.03, .055, D[1]-D[0]))
    return flipper(D5([-30, -14, 2, 17, 32], [1.15, 1.45, 1.6, 1.5, 1.15], [.15, .15, .15, .15, .15]), col, ('#3f3a2c', [.12, 0, 0, 0, 0], .45), th=.17, webw=1.05, sc=5, pile=.028)
def tentacle(color, suck, path=None, r0=.46, n=None, suckers=23, pile=.035, name='Arm', rows=(-1, 1)):
    F = Foot('stand'); path = path or [(-.15, 0, 2.25), (-.36, 0, 1.68), (-.36, .02, 1.16), (-.12, .05, .74), (.3, .08, .5), (.76, .1, .5), (1.13, .1, .76), (1.2, .1, 1.12), (.98, .1, 1.36), (.72, .1, 1.24)]
    pts = [A(*q) for q in path]; n = len(pts)-1; r = [r0*(1-i/(n+.0))**.8+.075 for i in range(n+1)]; cs, par = [], None
    for i in range(n):
        c = cone(pts[i], pts[i+1], r[i], r[i+1]); cs.append(c); g = ('Base', 'Middle', 'Tip')[min(2, i*3//n)]
        par = F.bone(f's{i}', f'{name} joint {i+1}', par, pts[i], pts[i+1], r[i], 'joint' if i == 0 else 'toe', c, f'{name} {g.lower()}')
    body = U(*cs, k=.08); F.add(Part(body, color, pile, name, rough=.2))
    if suck:
        su, hole = [], []; P = np.array(pts)
        for t in np.linspace(.6, n-.2, suckers):
            i = min(int(t), n-1); s = t-i; q = P[i]*(1-s)+P[i+1]*s; rr = r[i]*(1-s)+r[i+1]*s; d = P[min(i+1, n)]-P[max(i-1, 0)] if s < .5 else P[min(i+2, n)]-P[i]; d = d/np.linalg.norm(d)
            nrm = A(-d[2], 0, d[0]); 
            for w in rows:
                o = nrm*(.62+.34*w)+A(0, .72-.42*w, 0); o = o/np.linalg.norm(o); c = q+o*rr*.97; su.append(ell(c, (rr*.24+.012,)*3)); hole.append(ell(c+o*(rr*.25), (rr*.14,)*3))
        F.add(Part(sub(U(*su, k=.004), U(*hole, k=.004), .02), suck, .01, 'Suckers', res=.015))
    return F
@reg('octopus', 'Octopus', Sea, 'One left arm, movable from base to tip', '#f8cf9a')
def f(): return tentacle(patches('#e2603f', '#c9472f', 3, .5, 3, .15), '#fbd9c0')
if __name__ == '__main__': print(len(REG), list(REG))

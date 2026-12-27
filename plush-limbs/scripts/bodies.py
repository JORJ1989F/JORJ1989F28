"""Bodies for all 326 animals, with joints and sockets for limbs, head and tail pieces.
A socket: slot, side, position, yaw/pitch/roll in degrees, scale. x = animal's left, f = forward, u = up."""
from roster import *
from scipy.spatial import cKDTree
def cells(sp, seed=1, ext=6):
    g = np.random.default_rng(seed); n = int((2*ext/sp)**3*.55); return cKDTree(g.uniform(-ext, ext, (min(n, 90000), 3)))
def paint(c, belly=None, pat=None, ax='u', b0=-.45, b1=-.1, ctr=1.6, h=.7):
    """base color, belly color and a pattern: ('st',col,freq,width) ('sp',col,spacing,r) ('ro',col,spacing,r,inner) ('pa',col,scale,cut) ('bd',col,freq,width) ('up',col,level) ('ma',col,spacing)"""
    a = C(c); b = C(belly) if belly else a; T = None
    if pat and pat[0] in ('sp', 'ro', 'ma'): T = cells(pat[2], 5)
    def f(P):
        q = (P[:, 2]-ctr)/h if ax == 'u' else -P[:, 1]/h; one = lambda k: np.broadcast_to(C(k), P.shape); up = ss(b0, b1, q+.25*(fbm(P, 2, 4)-.5)); o = np.broadcast_to(a, P.shape)
        if pat:
            k = pat[0]; N = fbm(P, 1.5, 3)-.5
            if k == 'st': m = ss(pat[3], pat[3]+.1, .5+.5*np.sin((P[:, 1] if ax == 'u' else P[:, 2])*pat[2]*2.6+5*N+np.abs(P[:, 0])))
            elif k == 'bd': m = ss(pat[3], pat[3]+.06, .5+.5*np.sin((P[:, 1] if ax == 'u' else P[:, 2])*pat[2]*3))
            elif k == 'pa': m = ss(pat[3], pat[3]+.03, fbm(P, pat[2], 8))
            elif k == 'up': m = ss(pat[2]-.08, pat[2]+.08, q+.3*N)
            elif k == 'rs': m = ss(.6, .7, np.cos(P[:, 0]*pat[2])*ss(.2, .5, q))
            else:
                d = T.query(P+.06*np.stack([noise(P, 6, i)-.5 for i in (1, 2, 3)], 1), k=2)[0]
                m = ss(pat[3]+.02, pat[3]-.02, d[:, 0]) if k == 'sp' else ss(.03, .055, d[:, 1]-d[:, 0]) if k == 'ma' else ss(pat[3]*1.3, pat[3]*1.15, d[:, 0])*ss(.42, .5, noise(P, 6, 9))
            o = mix(o, one(pat[1]), m)
            if k == 'ro': o = mix(o, one(pat[4]), ss(pat[3]*.8, pat[3]*.65, d[:, 0]))
        return mix(np.broadcast_to(b, P.shape), o, up) if belly else o
    return f
def wide(g, wx):
    s = A(1/wx, 1, 1); f = lambda P: g(P*s)*min(1, wx); w = A(wx, 1, 1); f.box = (np.minimum(g.box[0]*w, g.box[0]), np.maximum(g.box[1]*w, g.box[1])); f.box = (g.box[0]*w, g.box[1]*w); return f
def trunk(nodes, color, pile, wx=.95, k=.35, tail=None, tc=None, tp=None, name='Fur', extra=None, curl=0., rough=.28, groom=.6, neck=1):
    """nodes: [(id, label, point, radius)] from hips to neck end. tail: list of (point, radius)"""
    F = Foot('body'); cs = []; n = len(nodes)
    for i, (id, lb, p, r) in enumerate(nodes):
        q, r2 = (nodes[i+1][2], nodes[i+1][3]) if i < n-1 else (A(*p)+(A(*p)-A(*nodes[i-1][2]))*.25, r); c = cone((p[0]/wx, *p[1:]), (q[0]/wx, *q[1:]), r, r2); c = wide(c, wx); cs.append(c); F.bone(id, lb, F.bones[-1]['id'] if i else None, p, q, r, 'joint', c, lb)
    body = U(*cs, k=k)
    if extra: body = U(body, *extra, k=.18)
    if tail:
        ts = []; par = F.bones[0]['id']; m = len(tail)-1
        for i in range(m): c = cone(tail[i][0], tail[i+1][0], tail[i][1], tail[i+1][1]); par = F.bone(f'tail{i+1}', f'Tail joint {i+1}', par, tail[i][0], tail[i+1][0], tail[i][1]*1.1, 'toe', c, 'Tail'); ts.append(c)
        if tc or tp:
            t = U(*ts, k=.08); F.add(Part(body, color, pile, name, curl=curl, rough=rough, groom=groom), [b['id'] for b in F.bones if not b['id'].startswith('tail')]); F.add(Part(t, tc or color, tp or pile, 'Tail', rough=rough, groom=1.), [b['id'] for b in F.bones if b['id'].startswith('tail')])
        else: F.add(Part(U(body, U(*ts, k=.08), k=.14), color, pile, name, curl=curl, rough=rough, groom=groom))
    else: F.add(Part(body, color, pile, name, curl=curl, rough=rough, groom=groom))
    F.sockets = []; return F
def sock(F, slot, p, yaw=0, pitch=0, roll=0, s=.55, pair=True, label=None):
    for sd in ((1, -1) if pair else (0,)): m = sd or 1; F.sockets.append(dict(slot=slot, side={1: 'left', -1: 'right', 0: 'center'}[sd], label=label or slot, pos=(p[0]*m, p[1], p[2]), yaw=yaw*m, pitch=pitch, roll=roll*m, scale=s))
    return F
_h = {}
def top_of(name, slot):
    if (name, slot) not in _h: F = roster_R[name][slot][1](); _h[(name, slot)] = float(F.bones[0]['head'][2])
    return _h[(name, slot)]
roster_R = R
TAILS = {'long': lambda y, z, L, r: [((0, y, z), r), ((0, y-.5*L, z-.15), r*.9), ((0, y-1.0*L, z+.05), r*.85), ((0, y-1.35*L, z+.5*L), r*.8), ((.0, y-1.4*L, z+.95*L), r*.65)], 'down': lambda y, z, L, r: [((0, y, z), r), ((0, y-.3*L, z-.3*L), r*.95), ((0, y-.42*L, z-.75*L), r*.8), ((0, y-.46*L, z-1.1*L), r*.6)],
         'bush': lambda y, z, L, r: [((0, y, z), r*.6), ((0, y-.45*L, z+.05), r*1.1), ((0, y-.95*L, z+.3*L), r*1.25), ((0, y-1.3*L, z+.75*L), r*.85), ((0, y-1.35*L, z+1.05*L), r*.35)], 'stub': lambda y, z, L, r: [((0, y+.1, z), r), ((0, y-.22*L, z+.14*L), r*.9)], 'back': lambda y, z, L, r: [((0, y, z), r), ((0, y-.6*L, z-.15), r*.75), ((0, y-1.2*L, z-.32), r*.52), ((0, y-1.8*L, z-.38), r*.32), ((0, y-2.3*L, z-.3), r*.12)],
         'curl': lambda y, z, L, r: [((0, y, z), r), ((0, y-.3*L, z+.25*L), r), ((.05, y-.25*L, z+.6*L), r*.9), ((.12, y+.05, z+.65*L), r*.8)], 'up': lambda y, z, L, r: [((0, y, z), r*.7), ((0, y-.35*L, z+.45*L), r*1.2), ((0, y-.4*L, z+1.05*L), r*1.4), ((0, y-.65*L, z+1.5*L), r*1.1), ((0, y-1.0*L, z+1.55*L), r*.5)]}
def tl(t, y, z): return None if not t else TAILS[t[0]](y, z, t[1], t[2])
def Q(c, belly=None, pat=None, L=1., W=1., H=1., k=.52, neck=.45, nr=.52, tail=('long', .9, .16), tc=None, tp=None, pile=.09, hump=0, slope=0, top=None, curl=0., low=0, extra=None, rough=.28):
    """four legs"""
    def f(nm):
        lh = top_of(nm, 'front')*k; hh = top_of(nm, 'back' if 'back' in R[nm] else 'front')*k; r = .72*H; z = max(lh, hh)+r*(.52 if not low else .2); y = 1.05*L; col = paint(c, belly, pat, ctr=z, h=r)
        ex = [ell((0, y*.55, z+r*.75), (.5*W, .6, .5*hump))] if hump else []; 
        nd = [('hips', 'Hips', (0, -y, z-slope), r*.95), ('belly', 'Belly', (0, 0, z-.04), r*1.04), ('chest', 'Chest', (0, y, z+slope*.6), r), ('neck', 'Neck', (0, y+.35+.25*neck, z+.25+neck*.75), nr*H)]
        F = trunk(nd, col, pile, W, .4, tl(tail, -y-r*.72, z-slope+.12), tc and paint(tc), tp, extra=ex+(extra(y, z, r) if extra else []), curl=curl, rough=rough); w = .60*r*W+.12
        sock(F, 'front', (w+(.3 if low else 0), y+.05, lh), s=k, yaw=22 if low else 7); sock(F, 'back' if 'back' in R[nm] else 'front', (w+(.3 if low else 0), -y, hh), s=k, yaw=38 if low else 0); n = F.bones[3]['tail']; sock(F, 'head', n, s=1, pair=False)
        if top: top(F, y, z, r, W)
        return F
    return f
def B(c, belly=None, pat=None, H=1., W=1., k=.5, ka=None, tail=None, tc=None, tp=None, pile=.09, out=38, extra=None, nr=.42, hips=1., feet=0, curl=0.):
    """upright: arms at the shoulders, feet below"""
    def f(nm):
        ka_ = ka or k; hh = top_of(nm, 'back')*k; z = hh+.42*W; col = paint(c, belly, pat, ax='f', b0=-.75, b1=-.45, h=.8*W) if belly else paint(c, None, pat, ctr=z+H, h=.8)
        nd = [('hips', 'Hips', (0, 0, z), .74*W*hips), ('belly', 'Belly', (0, .05, z+.62*H), .78*W), ('chest', 'Chest', (0, .02, z+1.25*H), .62*W), ('neck', 'Neck', (0, 0, z+1.8*H), nr)]
        F = trunk(nd, col, pile, 1.05, .4, tl(tail, -.62*W, z-.1), tc and paint(tc), tp, curl=curl); sock(F, 'front', (.52*W+.06, .05, z+1.36*H), roll=out, pitch=-14, s=ka_); sock(F, 'back', (.42*W*hips, .12, hh), s=k, yaw=8); sock(F, 'head', F.bones[3]['tail'], s=1, pair=False)
        if extra: extra(F, z, H, W)
        return F
    return f
def plate(F, name, sdf, col, pile=.04, bones=None, label=None, tail=None, head=None, r=.3, res=None, par='belly'):
    if head is not None: id = name.lower().replace(' ', '')+str(len(F.bones)); F.bone(id, label or name, par, head, tail, r, 'toe', sdf, name); bones = (bones or [])+[id]
    F.add(Part(sdf, col if callable(col) else flat(col), pile, name, res=res), bones or [par]); return F
def vfin(y0, y1, z, h, th=.09, lean=.5):
    """upright fin on the back"""
    return U(cone((0, (y0+y1)/2, z-.1), (0, (y0+y1)/2-h*lean, z+h), .1, .05), ell((0, (y0+y1)/2, z), (th, (y1-y0)/2, .16)), ell((0, (y0+y1)/2-h*lean*.4, z+h*.4), (th, (y1-y0)*.34, h*.55), pitch=-20), k=.12)
def V(c, belly=None, pat=None, S=1., tilt=.45, neck=.4, nr=.34, tailc=None, tl_=.9, tn=5, k=.5, kw=.72, pile=.1, up=0, rump=1., trail=0, nc=None):
    """birds"""
    def f(nm):
        hh = top_of(nm, 'back')*k; r = .74*S; z = hh+r*.62; col = paint(c, belly, pat, ax='f', b0=-.55, b1=-.05, h=r) if belly else paint(c, None, pat, ctr=z, h=r)
        a = np.array([0, .52, tilt])*S; nd = [('hips', 'Hips', tuple(-a*.75+[0, 0, z]), r*.78*rump), ('belly', 'Belly', (0, 0, z), r), ('chest', 'Chest', tuple(a*.8+[0, 0, z]), r*.82), ('neck', 'Neck', tuple(a*.8+[0, .12+.1*neck, z+.42+neck*.4]), nr*S*1.15)]
        if neck > .9: nd += [('neck2', 'Upper neck', tuple(a*.8+[0, .3, z+.4+neck*.95]), nr*S*.75)]
        F = trunk(nd, col, pile, .95, .34); 
        if nc: base = F.parts[0].color; zz = z+.55+a[2]*.8; F.parts[0].color = lambda P: mix(base(P), np.broadcast_to(C(nc), P.shape), ss(zz-.08, zz+.08, P[:, 2]))
        if kw and 'front' in R[nm]: sock(F, 'front', (r*.72, a[1]*.45, z+a[2]*.5+.1), yaw=138, pitch=26, roll=52, s=kw*.62*S)
        sock(F, 'back', (.32*S, .02, hh), s=k); sock(F, 'head', F.bones[-1]['tail'], s=1, pair=False)
        if tn:
            T = []; b0 = A(0, -.75*a[1]-r*.45, z-a[2]*.75+.05); d0 = np.array([0, -1, -.25+up]); d0 /= np.linalg.norm(d0); ids = []
            for i in range(tn):
                s = (i-(tn-1)/2)/max(1, (tn-1)/2); d = d0+[s*.45*(1+up), 0, -.12*abs(s)*(1 if not up else 3*up)]; d /= np.linalg.norm(d); e = b0+d*tl_*S*(1-.12*abs(s))+A(0, 0, -trail*.4); c1 = cone(b0, e, .10*S, .15*S, .5 if not up else 1.); F.bone(f'tf{i}', f'Tail feather {i+1}', 'hips', b0, e, .15*S, 'toe', c1, 'Tail feathers'); T.append(c1); ids.append(f'tf{i}')
            F.add(Part(U(*T, k=.03), tailc if callable(tailc) else flat(tailc or c), .06, 'Tail feathers', groom=1.), ids)
        return F
    return f
def X(c, belly=None, pat=None, L=1., H=1., W=.6, k=.62, kt=.7, dors=.55, dc=None, pile=.045, vert=True, y0=0., pair2=None, extra=None, fin='front', back='tail', nose=1., pf=(112, 22)):
    """swimmers: fins on the sides, tail at the back"""
    def f(nm):
        r = .72*H; z = 1.3; col = paint(c, belly, pat, ctr=z, h=r, b0=-.35, b1=.05)
        nd = [('hips', 'Tail base', (0, -1.55*L, z), r*.38), ('belly', 'Belly', (0, -.55*L, z), r*.86), ('chest', 'Chest', (0, .45*L, z), r), ('neck', 'Neck', (0, 1.25*L, z), r*.8*nose)]; F = trunk(nd, col, pile, W, .4, name='Body')
        if dors: s = vfin(-.45*L, .45*L, z+r*.8, dors); plate(F, 'Top fin', s, dc or c, .025, head=(0, 0, z+r*.8), tail=(0, -.2, z+r*.8+dors), r=.3)
        if fin in R[nm]: sock(F, fin, (r*W*.82, .45*L, z-r*.28), yaw=pf[0], pitch=pf[1], s=k)
        if pair2: sock(F, pair2, (r*W*.6, -.75*L, z-r*.4), yaw=130, pitch=20, s=k*.8)
        if back in R[nm]: sock(F, back, (0, -1.62*L, z), yaw=180, roll=90 if vert else 0, s=kt, pair=False)
        sock(F, 'head', F.bones[3]['tail'], s=1, pair=False)
        if extra: extra(F, z, r, L)
        return F
    return f
def Sn(c, belly=None, pat=None, r=.42, k=.95, n=9, amp=.75, pile=.035, name='Body', slot='tail', yaw=90, taper=.0, extra=None):
    """long, legless: a winding body"""
    def f(nm):
        P = [(amp*np.sin(i*1.15), -2.2+i*4.4/n, r) for i in range(n+1)]; lab = ['Back coil']*3+['Middle coil']*3+['Front coil']*9
        nd = [(f'b{i}', f'Body joint {i+1}', P[i], r*(1-taper*(1-i/n))*(1 if i < n-1 else .92)) for i in range(n+1)]; F = trunk(nd, paint(c, belly, pat, ctr=r, h=r, b0=-.6, b1=-.35), pile, 1., .12, name=name); d = np.array(P[0])-P[1]; 
        if slot in R[nm]: sock(F, slot, P[0], yaw=yaw+np.degrees(np.arctan2(-P[0][0]+P[1][0], 1.6)), s=k, pair=False)
        sock(F, 'head', F.bones[-1]['tail'], s=1, pair=False)
        if extra: extra(F, P)
        return F
    return f
def Bug(c, thorax=None, ab=None, pat=None, S=1., abl=1., k=.42, legs=((38, .35), (85, .0), (140, -.35)), kb=None, wing=None, ws=.8, pile=.05, waist=.0, up=.0, shell=None, tpile=None, wy=132):
    """insects: thorax and abdomen, three pairs of legs, wings"""
    def f(nm):
        lh = top_of(nm, 'front')*k; r = .5*S; z = lh+.18; F = Foot('body'); t = ell((0, .1, z), (r*.95, r*1.05, r*.9)); y = -r*.7-waist; a1 = ell((0, y-.35*abl*S, z+.05+up), (r*1.0*abl**.3, .62*abl*S, r*.95)); a2 = ell((0, y-.85*abl*S, z+.02+up*1.8), (r*.72, .5*abl*S, r*.7)); w = cone((0, -.1, z), (0, y, z+up*.5), .2*S, .2*S); n_ = cone((0, r*.8, z), (0, r*1.35, z+.05), .22*S, .2*S)
        F.bone('chest', 'Chest', None, (0, -.05, z), (0, r, z), r, 'joint', U(t, w, k=.05)); F.bone('neck', 'Neck', 'chest', (0, r*.8, z), (0, r*1.4, z+.05), .22*S, 'joint', n_); F.bone('ab1', 'Tummy, front', 'chest', (0, y+.15, z+up*.4), (0, y-.45*abl*S, z+up), r, 'joint', a1, 'Tummy'); F.bone('ab2', 'Tummy, back', 'ab1', (0, y-.5*abl*S, z+up), (0, y-1.25*abl*S, z+up*1.8), r*.75, 'toe', a2, 'Tummy')
        F.add(Part(U(t, n_, w, k=.1), paint(thorax or c), tpile or pile, 'Chest'), ['chest', 'neck']); F.add(Part(U(a1, a2, k=.3), paint(ab or c, None, pat, ctr=z), pile, 'Tummy'), ['ab1', 'ab2']); F.sockets = []
        for i, (yw, yy) in enumerate(legs):
            sl = 'back' if (i == len(legs)-1 and not wing and 'back' in R[nm]) else 'front'; sock(F, sl, (r*.55, .1+yy*S, z-.05), yaw=yw, s=(kb or k) if sl == 'back' else k)
        if wing: 
            for j in range(wing): sock(F, 'back', (r*.32, .1-.22*j, z+r*.72), yaw=wy-28+38*j, pitch=-12, roll=0, s=ws*(1-.2*j))
        if shell:
            for sd, g in ((1, 'Left wing case'), (-1, 'Right wing case')):
                o = ell((0, y-.45*abl*S, z+.08), (r*1.28*abl**.3, .92*abl*S, r*1.12)); q = inter(inter(o, lambda P, s=sd: .015-P[..., 0]*s, .04), above(z+.02), .05); id = 'case'+str(sd); F.bone(id, g, 'chest', (sd*.15, y+.25, z+r*.8), (sd*.3, y-.9*abl*S, z+r*.7), .3, 'toe', q, g); F.add(Part(q, shell, .02, g), [id])
        if 'part' in R[nm]: sock(F, 'part', (0, y-1.0*abl*S, z+.1), yaw=180, pitch=-55, s=.45*S, pair=False)
        sock(F, 'head', (0, r*1.45, z+.06), s=1, pair=False); return F
    return f
def Spid(c, ab, pat=None, S=1., k=.45, pile=.1, abs_=1., n=4, sl='front', palp='back', rear=0):
    def f(nm):
        z = top_of(nm, sl)*k+.15; r = .5*S; a = ell((0, -.95*S*abs_**.5-.1, z+.2), (.62*S*abs_, .74*S*abs_, .58*S*abs_)); t = ell((0, .15, z), (r, r*1.15, r*.8)); w = cone((0, -.2, z), (0, -.5, z+.05), .18*S, .18*S); F = Foot('body'); F.bone('chest', 'Chest', None, (0, -.1, z), (0, .5, z), r, 'joint', U(t, w, k=.05)); F.bone('ab1', 'Tummy', 'chest', (0, -.4, z+.05), (0, -1.6*S, z+.25), .6*S*abs_, 'toe', a)
        F.add(Part(U(t, w, k=.08), paint(c), pile, 'Chest'), ['chest']); F.add(Part(a, paint(ab, None, pat, ctr=z), pile, 'Tummy'), ['ab1']); F.sockets = []
        for i, yw in enumerate(np.linspace(28, 150, n)): sock(F, 'back' if rear and i == n-1 else sl, (r*.62, .15+.32*S*np.cos(np.radians(yw)), z-.05), yaw=float(yw), s=k)
        if palp and palp in R[nm]: sock(F, palp, (.18*S, .15+r, z-.1), yaw=10, s=k*.55)
        sock(F, 'head', (0, .15+r*1.15, z), s=1, pair=False); return F
    return f
def Crab(c, belly=None, pat=None, W=1.35, D=.9, k=.36, kc=.5, n=4, long=0, tailp=None, claw_='front', leg='back', pile=.035, extra=None):
    def f(nm):
        z = top_of(nm, leg)*k+.12; F = Foot('body'); col = paint(c, belly, pat, ctr=z, h=.45)
        if long: nd = [('hips', 'Tail base', (0, -1.5, z), .34), ('belly', 'Belly', (0, -.75, z), .44), ('chest', 'Chest', (0, .1, z), .52), ('neck', 'Neck', (0, .75, z+.05), .42)]; F = trunk(nd, col, pile, .95, .2, name='Shell'); p = F.parts[0]; s0 = p.sdf; p.sdf = groove(s0, lambda P: np.where(P[..., 1] < -.35, np.sin((P[..., 1]+.35)*np.pi/.28)*.09, 1), .05, .03); W_ = .5; D_ = .75
        else: s = U(ell((0, 0, z), (W, D, .42)), ell((0, .1, z+.12), (W*.8, D*.75, .42)), k=.1); F.bone('chest', 'Shell', None, (0, -D*.6, z), (0, D*.8, z), .6, 'joint', s); F.add(Part(s, col, pile, 'Shell')); F.sockets = []; W_, D_ = W, D
        for i, yw in enumerate(np.linspace(62, 128, n)): sock(F, leg, (W_*.78, D_*.55*np.cos(np.radians(yw))*1.6, z-.05), yaw=float(yw), s=k)
        if claw_ in R[nm] and claw_ != leg: sock(F, claw_, (W_*.62, D_*.72, z), yaw=24, pitch=8, s=kc)
        if tailp: sock(F, 'tail', (0, -1.72, z), yaw=180, s=tailp, pair=False)
        if extra: extra(F, z)
        sock(F, 'head', (0, D_*(1.45 if long else 1.0), z+.12), s=1, pair=False); return F
    return f
def Many(c, belly=None, pat=None, n=9, r=.42, k=.3, L=4.2, leg='front', back=None, tailslot=None, ts=.6, pile=.04, w=1.15, ring=.06):
    """segmented crawlers"""
    def f(nm):
        z = top_of(nm, leg)*k+r*.35; st = L/n; nd = [(f'b{i}', f'Segment {i+1}', (0, -L/2+i*st, z), r*(1 if 0 < i < n-1 else .85)) for i in range(n)]; F = trunk(nd, paint(c, belly, pat, ctr=z, h=r), pile, w, .12, name='Body'); p = F.parts[0]; s0 = p.sdf; p.sdf = groove(s0, lambda P: np.sin((P[..., 1]+L/2+st/2)*np.pi/st)*.12, ring, .035)
        for i in range(n): sock(F, back if back and i < n-3 else leg, (r*w*.8, -L/2+i*st, z-.06), yaw=float(np.interp(i, [0, n-1], [118, 62])) if not back or i >= n-3 else 0, s=k)
        if tailslot: sock(F, tailslot, (0, -L/2-r*.4, z), yaw=90 if tailslot == 'tail' else 160, s=ts, pair=tailslot != 'tail')
        sock(F, 'head', F.bones[-1]['tail'], s=1, pair=False); return F
    return f
def Blob(parts_, sockets, pile=.05):
    """anything else: parts_ = [(id, label, parent, head, tail, r, sdf, color, partname, pile)]"""
    def f(nm):
        F = Foot('body'); G = {}
        for id, lb, par, a, b, r, s, col, pn, pl in parts_: F.bone(id, lb, par, a, b, r, 'joint' if par is None else 'toe', s, lb); G.setdefault(pn, []).append((id, s, col, pl))
        for pn, L in G.items(): F.add(Part(U(*[s for _, s, _, _ in L], k=.12), L[0][2], L[0][3], pn), [i for i, *_ in L])
        F.sockets = []
        for a in sockets: sock(F, *a[:1], *a[1:2], **a[2])
        return F
    return f
def shellback(col, pile=.03, h=.75, rim=None, over=1.12):
    def g(F, y, z, r, W):
        s = ell((0, 0, z+r*.05), (r*W*1.35, (y+r)*1.0, r*1.0*over+h*.25)); s = inter(s, above(z-r*.12), .1); plate(F, 'Shell', s, col, pile, ['belly'])
        if rim: q = ell((0, 0, z-r*.08), (r*W*1.45, (y+r)*1.05, .12)); plate(F, 'Shell rim', q, rim, .03, ['belly'])
    return g
def ridge(col, n=7, h=.35, w=.09, spread=.0, pile=.03, f0=1.1, f1=-1.1, name='Spikes', fat=.16):
    def g(F, y, z, r, W):
        ids = []; S_ = []
        for i, t in enumerate(np.linspace(f0, f1, n)):
            hh = h*(1-.45*abs(t)); b = (0, y*t, z+r*.86); e = (0, y*t-.08, z+r*.86+hh); s = U(cone(b, (0, y*t, z+r*.86+hh*.45), fat*.8, fat, 1), cone((0, y*t, z+r*.86+hh*.45), e, fat, .04), k=.05); s = wide(s, w/fat) if w != fat else s; id = f'ridge{i}'; F.bone(id, f'{name} {i+1}', 'chest' if t > .4 else 'belly' if t > -.4 else 'hips', b, e, fat, 'toe', s, name); S_.append(s); ids.append(id)
        F.add(Part(U(*S_, k=.004), col if callable(col) else flat(col), pile, name, res=.02), ids)
    return g
def sail(col, h=1.4):
    def g(F, y, z, r, W):
        ids, S_ = [], []
        for i, t in enumerate(np.linspace(1.0, -1.0, 6)):
            hh = h*np.cos(t*1.15); b = (0, y*t, z+r*.7); e = (0, y*t*1.15, z+r*.8+hh); s = cone(b, e, .11, .09); id = f'sail{i}'; F.bone(id, f'Sail ray {i+1}', 'belly', b, e, .2, 'toe', cone(b, e, .2, .2), 'Sail'); ids.append(id)
        o = wide(ell((0, 0, z+r*.55), (1, y*1.18, h+r*.3)), .085); o = inter(o, above(z+r*.5), .04); F.add(Part(o, col, .025, 'Sail'), ids)
    return g
def quills(col, n=90, ln=.4, r=.05):
    def g(F, y, z, r_, W): spiky(F, col, n, ln, r, 3, lambda p: p[2] > z and p[1] < y*1.05); F.parts[-1].bones = ['hips', 'belly', 'chest']
    return g
def multi(*g): return lambda *a: [h(*a) for h in g]
Bd = {}
def b(n, f): Bd[n] = f
T = ('long', 1., .17)
exec(open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), 'bodylist.py')).read())
def body(name): F = Bd[name](name); F.pose = 'body'; return F

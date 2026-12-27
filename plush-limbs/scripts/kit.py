"""Plush foot kit. Anatomical frame for a LEFT foot:
x = outer side (+), f = forward to toes, u = up. Sole near u=0."""
import numpy as np
from skimage.measure import marching_cubes
from scipy.ndimage import map_coordinates

A = lambda *v: np.array(v, dtype=np.float32)

def hexc(h):
    h = h.lstrip('#'); c = np.array([int(h[i:i+2], 16)/255 for i in (0, 2, 4)])
    return np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4).astype(np.float32)

# ---------- distance fields (P is (...,3)) ----------
def ell(c, r, yaw=0, pitch=0, roll=0):
    c, r = A(*c), A(*r)
    a, b, g = np.radians([yaw, pitch, roll])
    Ry = np.array([[np.cos(a), np.sin(a), 0], [-np.sin(a), np.cos(a), 0], [0, 0, 1]])
    Rp = np.array([[1, 0, 0], [0, np.cos(b), np.sin(b)], [0, -np.sin(b), np.cos(b)]])
    Rr = np.array([[np.cos(g), 0, np.sin(g)], [0, 1, 0], [-np.sin(g), 0, np.cos(g)]])
    M = (Rr@Rp@Ry).astype(np.float32)
    def f(P):
        q = (P-c)@M.T
        k0 = np.sqrt(((q/r)**2).sum(-1)); k1 = np.sqrt(((q/r**2)**2).sum(-1))+1e-6
        return k0*(k0-1)/k1
    f.box = (c-r.max(), c+r.max()); return f

def cone(a, b, r1, r2, flat=1.0):
    """capsule with changing radius; flat<1 squashes in u"""
    a, b = A(*a), A(*b); s = A(1, 1, 1/flat); a_, b_ = a*s, b*s; ba = b_-a_; L = float(ba@ba)+1e-9
    def f(P):
        q = P*s-a_; t = np.clip((q@ba)/L, 0, 1)
        d = np.sqrt(((q-t[..., None]*ba)**2).sum(-1))-(r1+(r2-r1)*t)
        return d*(1 if flat == 1 else (flat+1)/2)
    m = max(r1, r2); f.box = (np.minimum(a, b)-m, np.maximum(a, b)+m); return f

def chain(pts, radii, flat=1.0, k=0.02):
    return U(*[cone(pts[i], pts[i+1], radii[i], radii[i+1], flat) for i in range(len(pts)-1)], k=k)

def smin(a, b, k):
    h = np.clip(.5+.5*(b-a)/k, 0, 1); return b+(a-b)*h-k*h*(1-h)

def U(*fs, k=.1):
    def f(P):
        d = fs[0](P)
        for g in fs[1:]: d = smin(d, g(P), k)
        return d
    f.box = (np.min([g.box[0] for g in fs], 0), np.max([g.box[1] for g in fs], 0)); return f

def sub(a, b, k=.05):
    f = lambda P: -smin(-a(P), b(P), k)
    f.box = a.box; return f

def inter(a, b, k=.05):
    f = lambda P: -smin(-a(P), -b(P), k)
    f.box = a.box; return f

def groove(a, line, depth=.05, w=.035):
    """pinched seam where line(P)=0"""
    f = lambda P: a(P)+depth*np.exp(-(line(P)/w)**2)
    f.box = a.box; return f

def above(u0): return lambda P: u0-P[..., 2]     # keeps u>u0
def below(u0): return lambda P: P[..., 2]-u0

# 2D blobs (on the sole, x/f)
def b2(cx, cf, rx, rf, rot=0):
    a = np.radians(rot); ca, sa = np.cos(a), np.sin(a)
    def g(x, f):
        X, F = x-cx, f-cf; X, F = X*ca+F*sa, -X*sa+F*ca
        k0 = np.sqrt((X/rx)**2+(F/rf)**2); k1 = np.sqrt((X/rx**2)**2+(F/rf**2)**2)+1e-6
        return k0*(k0-1)/k1
    return g
def u2(*gs, k=.08):
    def g(x, f):
        d = gs[0](x, f)
        for h in gs[1:]: d = smin(d, h(x, f), k)
        return d
    return g

def pad(body, shape, h=.075, ucut=.45, w=.07):
    """puffy cushion following the sole of body"""
    def f(P):
        s = shape(P[..., 0], P[..., 1]); ins = -s
        H = np.where(ins > 0, h*(1-np.exp(-np.maximum(ins, 0)/w)), 1.6*ins)
        g = body(P)-H
        return np.maximum(np.maximum(g, P[..., 2]-ucut), -(body(P)+.12))
    f.box = (body.box[0]-h, A(body.box[1][0], body.box[1][1], ucut)+h); return f

def outward(body, c, d, n=60):
    """walk from c along d until leaving body: a point on its surface"""
    c, d = A(*c), A(*d); d = d/np.linalg.norm(d)
    t = np.linspace(0, 2, 400)[:, None]; v = body(c+t*d)
    i = int(np.argmax(v > 0)); return c+t[i]*d, d

def claw(p, d, length=.35, r=.1, curl=-.5, side=0):
    """curved soft claw starting at p in direction d, curling in u"""
    d = A(*d)/np.linalg.norm(d); pts, rad = [A(*p)], [r]
    n = 6
    for i in range(n):
        d = d+A(side/n, 0, curl/n); d = d/np.linalg.norm(d)
        pts.append(pts[-1]+d*length/n); rad.append(r*(1-((i+1)/n)**1.5*.86))
    return chain(pts, rad, k=.01)

# ---------- noise ----------
_rng = np.random.default_rng(7)
_N = _rng.random((32, 32, 32)).astype(np.float32)
def noise(P, s=1., seed=0):
    q = P*s+seed*7.31+100; return map_coordinates(_N, [q[..., i] % 32 for i in range(3)], order=1, mode='grid-wrap')
def fbm(P, s=1., seed=0): return (noise(P, s, seed)+.5*noise(P, 2.1*s, seed+1)+.25*noise(P, 4.3*s, seed+2))/1.75
def ss(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def mix(a, b, t): return a*(1-t[..., None])+b*t[..., None]

# ---------- parts ----------
class Part:
    def __init__(s, sdf, color, pile=.09, name='fur', dens=1., curl=0., groom=.55, res=None, mat='fabric', rough=.25):
        s.sdf, s.pile, s.name, s.dens, s.curl, s.groom, s.mat, s.rough = sdf, pile, name, dens, curl, groom, mat, rough
        if isinstance(color, str): c = hexc(color); s.color = lambda P: np.broadcast_to(c, P.shape)
        else: s.color = color
        s.res = res or (.024 if pile > .04 else .017)
    def build(s):
        mg = .32 if s.pile > .02 and s.res > .02 else .07; lo, hi = s.sdf.box[0]-mg, s.sdf.box[1]+mg
        n = np.ceil((hi-lo)/s.res).astype(int)+1
        ax = [lo[i]+np.arange(n[i], dtype=np.float32)*s.res for i in range(3)]
        G = np.stack(np.meshgrid(*ax, indexing='ij'), -1).astype(np.float32)
        s.vol = np.concatenate([s.sdf(c) for c in np.array_split(G, 6)], 0); s.lo = lo
        v, fc, nr, _ = marching_cubes(s.vol, 0)
        s.v = (v*s.res+lo).astype(np.float32); s.f = fc[:, ::-1]
        a, b, c = [s.v[s.f[:, i]] for i in range(3)]
        cr = np.cross(b-a, c-a);
        vn = np.zeros_like(s.v)
        for i in range(3): np.add.at(vn, s.f[:, i], cr)
        s.n = vn/(np.linalg.norm(vn, axis=1, keepdims=True)+1e-9)
        # make sure normals point out
        g = s.at(s.v[:2000]+.02*s.n[:2000])
        if g.mean() < 0: s.n = -s.n; s.f = s.f[:, ::-1]
        s.area = np.linalg.norm(cr, axis=1)/2; s.col = s.color(s.v).astype(np.float32)
    def at(s, P):
        q = (P-s.lo)/s.res
        return map_coordinates(s.vol, [q[..., i] for i in range(3)], order=1, mode='nearest')

def fibers(part, others, rng, scale=1.):
    """roots, points, radius and color for the pile of one part"""
    L = part.pile
    if L <= 0: return None
    rad = np.clip(L*.034, .0011, .0028)
    per = 9.0/(L*rad*2)*part.dens if L > .04 else 5.0/(L*rad*2)*part.dens
    n = int(min(part.area.sum()*per*scale, 520000))
    fi = rng.choice(len(part.f), n, p=part.area/part.area.sum())
    b = rng.random((n, 2)); m = b.sum(1) > 1; b[m] = 1-b[m]; w = np.c_[1-b.sum(1), b].astype(np.float32)
    tri = part.f[fi]
    P = (part.v[tri]*w[..., None]).sum(1); N = (part.n[tri]*w[..., None]).sum(1)
    keep = np.ones(n, bool)
    for o in others: keep &= o.at(P+N*.01) > (.004 if L > .04 else 0)
    P, N = P[keep], N[keep]; n = len(P)
    N /= np.linalg.norm(N, axis=1, keepdims=True)
    comb = np.zeros_like(P); t = ss(.5, 1.1, P[:, 2]); comb[:, 1] = .8*(1-t); comb[:, 2] = -.9*t-.15
    comb -= (comb*N).sum(1, keepdims=True)*N
    cl = np.stack([fbm(P, 5, i)-.5 for i in (3, 5, 9)], 1)*2.2*part.rough*4*.55
    cl2 = np.stack([noise(P, 17, i)-.5 for i in (2, 6, 8)], 1)*part.rough*2.6
    r = rng.normal(0, part.rough*.62, (n, 3)).astype(np.float32)
    D = N+part.groom*comb*.75+cl+cl2+r; D /= np.linalg.norm(D, axis=1, keepdims=True)
    bad = (D*N).sum(1) < .25; D[bad] += .5*N[bad]; D /= np.linalg.norm(D, axis=1, keepdims=True)
    ln = L*rng.uniform(.72, 1.1, n)*(0.86+.28*fbm(P, 4, 11))
    K = 6 if part.curl else 4
    T = np.linspace(0, 1, K)[None, :, None]
    bend = part.groom*comb*.45+rng.normal(0, .13, (n, 3))
    pts = P[:, None]-N[:, None]*.006+ln[:, None, None]*(T*D[:, None]+T**2*bend[:, None])
    if part.curl:
        ph = 25*fbm(P, 6, 21)+rng.random(n)*1.0; e1 = np.cross(N, A(.3, .8, .5)); e1 /= np.linalg.norm(e1, axis=1, keepdims=True); e2 = np.cross(N, e1)
        an = ph[:, None]+T[..., 0]*7
        pts = pts+part.curl*(T**.7)*(np.cos(an)[..., None]*e1[:, None]+np.sin(an)[..., None]*e2[:, None])
    R = rad*np.array([1, .95, .8, .45] if K == 4 else [1, 1, .95, .85, .7, .45])
    C = part.color(P)*(1+rng.normal(0, .09, (n, 1)))*(.9+.2*fbm(P, 9, 31)[:, None])
    return pts.astype(np.float32), np.broadcast_to(R, (n, K)).astype(np.float32), np.clip(C, 0, 1).astype(np.float32)

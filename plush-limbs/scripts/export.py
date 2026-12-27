"""Turn a limb into game files: rigged GLB (left + right), OBJ, JPG preview."""
import json, struct, sys, os, re, ctypes, subprocess, numpy as np, fast_simplification as fs
from kit import *; import roster
from render import pose_mats, skin, toG, rot
HERE = os.path.dirname(os.path.abspath(__file__))
slug = lambda s: re.sub(r'[^a-z0-9]+', '-', s.lower().replace("'", '')).strip('-')
_so = os.path.join(HERE, 'fast.so')
if not os.path.exists(_so): subprocess.check_call(['gcc', '-O3', '-march=native', '-ffast-math', '-shared', '-fPIC', '-o', _so, os.path.join(HERE, 'fast.c'), '-lm'])
LIB = ctypes.CDLL(_so)

def grad(part, P):
    e = part.res*.8; g = np.stack([part.at(P+A(*(e if i == j else 0 for j in range(3))))-part.at(P-A(*(e if i == j else 0 for j in range(3)))) for i in range(3)], 1); return g/(np.linalg.norm(g, axis=1, keepdims=True)+1e-9)
def bake(F, detail=1.):
    """decimate every part and collect game-ready arrays"""
    out = []
    for p in F.parts:
        if not hasattr(p, 'vol'): p.build()
        big = p.pile > .02; col = p.col; pat = big and (col.std(0).max() > .035)
        want = int((p.area.sum()*(1150 if pat else 520) if big else p.area.sum()*(650 if p.pile > 0 else 2200))*detail); want = int(np.clip(want, 260, 9500 if pat else 5200))
        v, f = p.v, p.f
        if len(f) > want: v, f = fs.simplify(v.astype(np.float32), f.astype(np.int32), target_count=want, agg=4)
        v = np.asarray(v, np.float32); f = np.asarray(f, np.int64); d = p.at(v); n = grad(p, v); v = v-n*np.clip(d, -.02, .02)[:, None]*.8
        fn = np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]]); L = np.linalg.norm(fn, axis=1); ok = L > 1e-10; f, fn = f[ok], fn[ok]
        flip = (fn*n[f].mean(1)).sum(1) < 0; f[flip] = f[flip][:, ::-1]
        # box UVs: split vertices where the projection axis changes
        ax = np.argmax(np.abs(fn), 1); key = f*3+ax[:, None]; u, inv = np.unique(key.ravel(), return_inverse=True); vi, va = u//3, u % 3; f2 = inv.reshape(-1, 3)
        P = v[vi]; uv = np.stack([np.choose(va, [P[:, 1], P[:, 0], P[:, 0]]), np.choose(va, [P[:, 2], P[:, 2], P[:, 1]])], 1)
        o, w = F.weights(p, P); c = np.clip(p.color(P.astype(np.float32)), 0, 1)
        out.append(dict(name=p.name, v=toG(P).astype(np.float32), n=toG(n[vi]).astype(np.float32), uv=uv.astype(np.float32), c=c.astype(np.float32), j=o.astype(np.uint8), w=w.astype(np.float32), f=f2[:, ::-1].astype(np.uint32), pile=p.pile, curl=p.curl, rough=p.rough, groom=p.groom))
    return out
def axes(b):
    h, t = toG(b['head']).astype(float), toG(b['tail']).astype(float); d = (t-h)/np.linalg.norm(t-h); ax = np.cross([0, 1., 0], d)
    if np.linalg.norm(ax) < .35 or b['kind'] == 'joint': ax = np.array([1., 0, 0])
    ax /= np.linalg.norm(ax); up = np.cross(d, ax); up /= np.linalg.norm(up); return ax, up, d
LIM = {'joint': (40, 40, 40), 'toe': (75, 28, 25), 'claw': (45, 25, 30), 'pad': (12, 12, 12)}
def quat(ax, a): return np.r_[np.sin(a/2)*np.asarray(ax), np.cos(a/2)]
def qmul(a, b): x1, y1, z1, w1 = a; x2, y2, z2, w2 = b; return np.array([w1*x2+x1*w2+y1*z2-z1*y2, w1*y2-x1*z2+y1*w2+z1*x2, w1*z2+x1*y2-y1*x2+z1*w2, w1*w2-x1*x2-y1*y2-z1*z2])

def glb(path, F, M, name, meta, side=1):
    """side=1 left, -1 right (mirrored)"""
    S = np.array([side, 1, 1], np.float32); buf = bytearray(); views, acc = [], []
    def add(a, target=None, ctype=None, typ=None, norm=False, mm=False):
        while len(buf) % 4: buf.append(0)
        views.append({k: v for k, v in dict(buffer=0, byteOffset=len(buf), byteLength=a.nbytes, target=target).items() if v is not None}); buf.extend(a.tobytes())
        d = dict(bufferView=len(views)-1, componentType=ctype, count=len(a), type=typ); 
        if norm: d['normalized'] = True
        if mm: d['min'], d['max'] = np.atleast_1d(a.min(0)).astype(float).tolist(), np.atleast_1d(a.max(0)).astype(float).tolist()
        acc.append(d); return len(acc)-1
    prims, mats = [], []
    for m in M:
        f = m['f'] if side > 0 else m['f'][:, ::-1]; small = len(m['v']) < 65536; w = np.round(m['w']*255).astype(int); w[:, 0] += 255-w.sum(1); uv = m['uv']
        at = dict(POSITION=add(np.ascontiguousarray(m['v']*S), 34962, 5126, 'VEC3', mm=True), NORMAL=add(np.ascontiguousarray(m['n']*S), 34962, 5126, 'VEC3'), TEXCOORD_0=add(uv, 34962, 5126, 'VEC2'),
                  COLOR_0=add(np.c_[np.round(m['c']*65535), np.full(len(uv), 65535)].astype(np.uint16), 34962, 5123, 'VEC4', True), JOINTS_0=add(m['j'], 34962, 5121, 'VEC4'), WEIGHTS_0=add(w.astype(np.uint8), 34962, 5121, 'VEC4', True))
        prims.append(dict(attributes=at, indices=add(f.ravel().astype(np.uint16 if small else np.uint32), 34963, 5123 if small else 5125, 'SCALAR', mm=True), material=len(mats)))
        kind = 'fur' if m['pile'] > .02 else 'velour' if m['pile'] > 0 else 'smooth'; mats.append(dict(name=m['name'], pbrMetallicRoughness=dict(baseColorFactor=[1, 1, 1, 1], metallicFactor=0, roughnessFactor=.95 if m['pile'] > 0 else .5), extras=dict(kind=kind, pile=round(float(m['pile']), 4), curl=float(m['curl']), groom=float(m['groom']))))
    nodes = [dict(name=name, children=[1, 2]), dict(name=name+'_mesh', mesh=0, skin=0), dict(name='Skeleton', children=[3])]; heads = []
    for i, b in enumerate(F.bones):
        h = toG(b['head'])*S; t = toG(b['tail'])*S; heads.append(h); ph = heads[b['parent']] if b['parent'] is not None else 0*h; ax, up, d = axes(b); mir = np.array([side, 1, 1]); ps = lambda a: np.round(a*mir*side, 4).tolist()
        nodes.append(dict(name=b['id'], translation=np.round(h-ph, 5).astype(float).tolist(), extras=dict(label=b['label'], group=b['group'], kind=b['kind'], curl=ps(ax), spread=ps(up), twist=ps(d), tail=np.round(t-h, 4).astype(float).tolist(), radius=round(float(b['r']), 4), limits=LIM[b['kind']])))
        if b['parent'] is not None: nodes[3+b['parent']].setdefault('children', []).append(3+i)
    ib = np.tile(np.eye(4, dtype=np.float32), (len(heads), 1, 1)); ib[:, 3, :3] = -np.array(heads); ibm = add(ib, None, 5126, 'MAT4')
    # three ready-made clips
    toes = [i for i, b in enumerate(F.bones) if b['kind'] in ('toe', 'claw') and b['parent'] is not None] or list(range(1, len(F.bones))); grp = {g: k for k, g in enumerate(dict.fromkeys(F.bones[i]['group'] for i in toes))}; anims = []; T = np.linspace(0, 2, 17, dtype=np.float32); ti = add(T, None, 5126, 'SCALAR', mm=True)
    for nm in ('Wiggle', 'Curl', 'Splay'):
        sm, ch = [], []
        for i in toes:
            b = F.bones[i]; e = nodes[3+i]['extras']; g = grp[b['group']]; c = LIM[b['kind']][0]*(.35 if b['kind'] == 'toe' else .3); mid = g-(len(grp)-1)/2
            an = {'Wiggle': np.sin(np.pi*T-g*.9)*np.sin(np.pi*T/2)*c, 'Curl': np.sin(np.pi*T/2)**2*c*1.9, 'Splay': np.sin(np.pi*T/2)**2*7*mid*(1 if len(grp) > 1 else 0)}[nm]
            if nm == 'Splay' and b['parent'] is not None and F.bones[b['parent']]['kind'] == 'toe': continue
            q = np.array([quat(np.array(e['spread' if nm == 'Splay' else 'curl'])*(side if nm == 'Splay' else 1)*(1 if nm != 'Splay' else side), np.radians(x)) for x in an], np.float32)
            sm.append(dict(input=ti, output=add(q, None, 5126, 'VEC4'), interpolation='LINEAR')); ch.append(dict(sampler=len(sm)-1, target=dict(node=3+i, path='rotation')))
        if ch: anims.append(dict(name=nm, samplers=sm, channels=ch))
    while len(buf) % 4: buf.append(0)
    J = dict(asset=dict(version='2.0', generator='Plush limb kit'), scene=0, scenes=[dict(nodes=[0], name=name)], nodes=nodes, meshes=[dict(name=name, primitives=prims)], materials=mats, skins=[dict(joints=list(range(3, 3+len(heads))), inverseBindMatrices=ibm, skeleton=3)], animations=anims, accessors=acc, bufferViews=views, buffers=[dict(byteLength=len(buf))])
    nodes[0]['extras'] = dict(meta, side='left' if side > 0 else 'right', socket=np.round(heads[0], 4).astype(float).tolist())
    js = json.dumps(J, separators=(',', ':')).encode(); js += b' '*(-len(js) % 4)
    with open(path, 'wb') as fh: fh.write(struct.pack('<III', 0x46546C67, 2, 12+8+len(js)+8+len(buf))+struct.pack('<II', len(js), 0x4E4F534A)+js+struct.pack('<II', len(buf), 0x004E4942)+bytes(buf))
srgb = lambda c: np.where(c <= .0031308, c*12.92, 1.055*np.maximum(c, 1e-9)**(1/2.4)-.055)
def obj(path, M, name, side=1):
    S = np.array([side, 1, 1]); L = [f'# {name}: plush limb, rest pose. Vertex colors follow x y z.', f'mtllib {os.path.basename(path)[:-4]}.mtl', f'o {name}']; ML = []; b = 1
    for m in M:
        c = srgb(m['c']); L += ['v %.4f %.4f %.4f %.3f %.3f %.3f' % (*p, *q) for p, q in zip(m['v']*S, c)]; L += ['vt %.4f %.4f' % tuple(u) for u in m['uv']]; L += ['vn %.3f %.3f %.3f' % tuple(n) for n in m['n']*S]
        k = m['name'].replace(' ', '_'); L += [f'g {k}', f'usemtl {k}']; f = (m['f'] if side > 0 else m['f'][:, ::-1])+b; L += ['f %d/%d/%d %d/%d/%d %d/%d/%d' % (x, x, x, y, y, y, z, z, z) for x, y, z in f.tolist()]; b += len(m['v']); a = c.mean(0); ML += [f'newmtl {k}', 'Kd %.3f %.3f %.3f' % tuple(a), 'Ks 0.02 0.02 0.02', 'Ns 8', 'd 1', '']
    open(path, 'w').write('\n'.join(L)+'\n'); open(path[:-4]+'.mtl', 'w').write('\n'.join(ML))

# ---------- fast furry preview (software renderer in fast.c)
def shot(F, M, path, W=1200, H=900, bg='#cfe3ee', pose={}, ss_=2, side=1, hair=.55, q=90, view=None):
    import cv2; w, h = W*ss_, H*ss_; rng = np.random.default_rng(1); PM = pose_mats(F, pose); sole = F.pose == 'sole'
    def W3(P):
        q = P.astype(np.float32).copy(); q[..., 0] *= side
        if sole: return np.stack([q[..., 0], q[..., 2], -q[..., 1]], -1)
        if F.pose == 'wing': return np.stack([-q[..., 0], q[..., 2], q[..., 1]], -1)
        return q
    geo = [(W3(skin(m['v'], m['j'].astype(int), m['w'], PM)) if pose else W3(m['v']), W3(m['n']), m) for m in M]; V = np.concatenate([g[0] for g in geo]); ctr = (V.min(0)+V.max(0))/2
    az, el = view or {'sole': (-24, 14), 'stand': (-30, 22), 'wing': (20, 12)}[F.pose]; a, e = np.radians([az*side, el]); d = np.array([np.sin(a)*np.cos(e), np.sin(e), np.cos(a)*np.cos(e)]); r = np.cross([0, 1., 0], d); r /= np.linalg.norm(r); up = np.cross(d, r); f = 3.2; dist = 7.; cx = cy = 0.; Q = V-ctr
    for _ in range(6):
        z = dist-Q@d; px, py = (Q@r-cx)/z, (Q@up-cy)/z; cx += (px.max()+px.min())/2*dist; cy += (py.max()+py.min())/2*dist; z = dist-Q@d; px, py = (Q@r-cx)/z, (Q@up-cy)/z; dist *= max((py.max()-py.min())/(.76/f*2*h/w), (px.max()-px.min())/(.84/f*2))
    def proj(P): q = P-ctr; z = dist-q@d; return np.stack([w/2+(q@r-cx)/z*f*w/2, h/2-(q@up-cy)/z*f*w/2, z], -1).astype(np.float32)
    img = np.zeros((h, w, 3), np.float32); zb = np.full((h, w), 1e9, np.float32); pt = lambda x: x.ctypes.data_as(ctypes.c_void_p)
    key = np.array([-.55*side, .72, .62]); key /= np.linalg.norm(key); rim = np.array([.7*side, .45, -.65]); rim /= np.linalg.norm(rim)
    def light(N): nl = N@key; return np.clip(.40+.62*np.clip(nl*.75+.25, 0, 1)+.12*N[:, 1]+.30*np.clip(N@rim, 0, 1)**2, .1, 1.5)
    sh = np.zeros((h//8, w//8), np.uint8); ymin = V[:, 1].min(); k = V[:, 1:2]-ymin; g = V.copy(); g[:, 1] = ymin-.02; g[:, [0, 2]] -= k*key[[0, 2]]/key[1]*.55; gp = proj(g)
    for _, _, m in [geo[0]]: 
        for t in (gp[:len(geo[0][0])][m['f']][..., :2]/8*16).astype(np.int32): cv2.fillConvexPoly(sh, t, 255, cv2.LINE_AA, 4)
    sh = cv2.GaussianBlur(sh, (0, 0), w/8*.022).astype(np.float32)/255; bgc = hexc(bg); yy = np.linspace(1.12, .86, h)[:, None, None]; img[:] = bgc*yy; img *= (1-.42*cv2.resize(sh, (w, h), interpolation=cv2.INTER_LINEAR))[..., None]
    for v, n, m in geo:
        p = proj(v); fur = m['pile'] > .02; c = (m['c']*light(n)[:, None]*(.62 if fur else 1)).astype(np.float32); spec = 0 if m['pile'] > 0 else .35; hv = key+d; hv /= np.linalg.norm(hv); c = (c+spec*np.clip(n@hv, 0, 1)[:, None]**30).astype(np.float32); fi = m['f'].astype(np.int32); LIB.tris(pt(p), pt(c), pt(np.ascontiguousarray(fi)), len(fi), pt(img), pt(zb), w, h)
    for part in F.parts:
        fb = fibers(part, [o for o in F.parts if o is not part], rng, hair*(.5 if part.pile < .02 else 1))
        if fb is None: continue
        pts, rad, col = fb; oi, ww = F.weights(part, pts[:, 0]); P = toG(pts); P = W3(skin(P, oi, ww, PM) if pose else P); n = P[:, 1]-P[:, 0]; n /= np.linalg.norm(n, axis=1, keepdims=True)+1e-9; c = (col*light(n)[:, None]).astype(np.float32); p = proj(P).astype(np.float32); pw = (rad.max(1)*(1.35 if hair < 1 else 1)*f*w/2/dist*2).astype(np.float32); LIB.hairs(pt(np.ascontiguousarray(p)), pt(c), pt(pw), len(p), p.shape[1], pt(img), pt(zb), w, h, ctypes.c_float(.70 if part.pile > .02 else .92), ctypes.c_float(1.22 if part.pile > .02 else 1.05))
    o = cv2.resize(img, (W, H), interpolation=cv2.INTER_AREA); o = srgb(np.clip(o, 0, 1)); cv2.imwrite(path, (o[..., ::-1]*255+.5).astype(np.uint8), [1, q])

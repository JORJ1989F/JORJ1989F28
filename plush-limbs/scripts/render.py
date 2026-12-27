import sys, time, numpy as np
try: import bpy  # only needed for the slow, high quality renders
except ImportError: bpy = None
from kit import *; from animals import REG; from hands import HREG
def rot(ax, a):
    ax = ax/np.linalg.norm(ax); K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
toG = lambda P: np.stack([P[..., 0], P[..., 2], P[..., 1]], -1)       # (x,f,u) -> game space (x, up, toward viewer)
def pose_mats(F, pose):
    """pose {bone:(curl,spread,twist) deg} -> per-bone 3x4 in game space"""
    M = []
    for b in F.bones:
        h = toG(b['head']).astype(float); t = toG(b['tail']); d = (t-h)/np.linalg.norm(t-h); Y = np.array([0, 1., 0])
        ax = np.cross(Y, d); ax = np.array([1., 0, 0]) if np.linalg.norm(ax) < .35 or b['kind'] == 'joint' else ax
        up = np.cross(d, ax/np.linalg.norm(ax))
        c, s, w = np.radians(pose.get(b['id'], (0, 0, 0))); R = rot(up, s)@rot(ax, c)@rot(d, w)
        L = np.eye(4); L[:3, :3] = R; L[:3, 3] = h-R@h
        M.append(L if b['parent'] is None else M[b['parent']]@L)
    return np.array(M)
def skin(P, o, w, M):
    out = np.zeros(P.shape); shp = (slice(None),)+(None,)*(P.ndim-2)
    for k in range(4):
        m = M[o[:, k]]; q = np.einsum('nij,n...j->n...i', m[:, :3, :3], P)+m[:, :3, 3][shp]; out += w[:, k][shp+(None,)]*q
    return out
def g2b(P): return np.stack([P[..., 0], -P[..., 2], P[..., 1]], -1)    # game -> blender
def scene_reset(W, H, spp):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; c = s.cycles; c.device = 'CPU'; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .04
    c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 4; c.diffuse_bounces = 3; c.glossy_bounces = 1; c.transmission_bounces = 0; c.caustics_reflective = c.caustics_refractive = False
    s.render.resolution_x, s.render.resolution_y = W, H; s.render.resolution_percentage = 100; s.view_settings.view_transform = 'Khronos PBR Neutral'; s.render.threads_mode = 'AUTO'; s.cycles_curves.shape = 'RIBBONS'; s.cycles.pixel_filter_type = 'BLACKMAN_HARRIS'
    s.render.use_persistent_data = False; return s
def mat(name, kind, bump=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'col'
    if kind == 'fur':
        a.attribute_type = 'GEOMETRY'; hi = nt.nodes.new('ShaderNodeHairInfo'); r = nt.nodes.new('ShaderNodeMapRange'); r.inputs[3].default_value = .86; r.inputs[4].default_value = 1.18; nt.links.new(hi.outputs['Intercept'], r.inputs[0])
        mu = nt.nodes.new('ShaderNodeVectorMath'); mu.operation = 'SCALE'; nt.links.new(a.outputs['Color'], mu.inputs[0]); nt.links.new(r.outputs[0], mu.inputs['Scale']); nt.links.new(mu.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .62; b.inputs['Specular IOR Level'].default_value = .25; b.inputs['Sheen Weight'].default_value = .25
    else:
        nt.links.new(a.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .85 if kind == 'base' else .5; b.inputs['Sheen Weight'].default_value = .5; b.inputs['Sheen Roughness'].default_value = .4; b.inputs['Specular IOR Level'].default_value = .3
    return m
def render(F, out, W, H, spp, bg, pose={}, mirror=False, hair=1., view=None, floor=True):
    t0 = time.time(); s = scene_reset(W, H, spp); rng = np.random.default_rng(1); M = pose_mats(F, pose); allv = []
    sole = F.pose == 'sole'; mats = {k: mat(k, k) for k in ('fur', 'base', 'claw')}
    def W3(P):
        q = P.copy()
        if mirror: q[..., 0] *= -1
        if sole: q = np.stack([q[..., 0], q[..., 2], -q[..., 1]], -1)      # toes up, sole to viewer
        elif F.pose == 'wing': q = np.stack([q[..., 0], q[..., 2], q[..., 1]*1.], -1); q[..., 2] *= 1
        return g2b(q)
    for p in F.parts:
        if not hasattr(p, 'vol'): p.build()
    for p in F.parts:
        o, w = F.weights(p, p.v); v = W3(skin(toG(p.v), o, w, M)); allv.append(v)
        me = bpy.data.meshes.new(p.name); me.from_pydata(v.tolist(), [], p.f.tolist()); me.shade_smooth(); at = me.attributes.new('col', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.c_[p.col*(.8 if p.pile > .04 else .9 if p.pile > 0 else 1), np.ones(len(v))].astype(np.float32).ravel())
        if (np.linalg.det(np.array([W3(np.eye(3)[i:i+1])[0] for i in range(3)])) > 0) == False: pass
        ob = bpy.data.objects.new(p.name, me); s.collection.objects.link(ob); me.materials.append(mats['claw' if p.pile <= 0 else 'base'])
        fb = fibers(p, [q for q in F.parts if q is not p], rng, hair)
        if fb is None: continue
        pts, rad, col = fb; o, w = F.weights(p, pts[:, 0]); q = W3(skin(toG(pts), o, w, M)).astype(np.float32); n, K = rad.shape
        hc = bpy.data.hair_curves.new(p.name+'_pile'); hc.add_curves([K]*n); hc.attributes['position'].data.foreach_set('vector', q.ravel()) if 'position' in hc.attributes else hc.points.foreach_set('position', q.ravel())
        ra = hc.attributes.get('radius') or hc.attributes.new('radius', 'FLOAT', 'POINT'); ra.data.foreach_set('value', rad.ravel().copy()); ca = hc.attributes.new('col', 'FLOAT_COLOR', 'CURVE'); ca.data.foreach_set('color', np.c_[col, np.ones(n)].astype(np.float32).ravel())
        ho = bpy.data.objects.new(p.name+'_pile', hc); s.collection.objects.link(ho); hc.materials.append(mats['fur'])
    V = np.concatenate(allv); lo, hi = V.min(0), V.max(0); ctr = (lo+hi)/2
    # camera: three-quarter view fitted to the shape
    az, el = view or {'sole': (-24, 14), 'stand': (-30, 24), 'wing': (-16, 10)}[F.pose]
    a, e = np.radians([az*(-1 if mirror else 1), el]); d = np.array([np.sin(a)*np.cos(e), -np.cos(a)*np.cos(e), np.sin(e)]); r = np.cross(-d, [0, 0, 1.]); r /= np.linalg.norm(r); up = np.cross(r, -d)
    f = 3.6; Q = V[::7]-ctr; dist = 6.; cx = cy = 0.
    for _ in range(6):
        z = dist-Q@d; px, py = (Q@r-cx)/z, (Q@up-cy)/z; cx += (px.max()+px.min())/2*dist; cy += (py.max()+py.min())/2*dist
        z = dist-Q@d; px, py = (Q@r-cx)/z, (Q@up-cy)/z; asp = W/H; k = max((py.max()-py.min())/(.80/f/asp), (px.max()-px.min())/(.86/f)); dist *= k
    cam = bpy.data.cameras.new('c'); cam.sensor_width = 1; cam.sensor_fit = 'HORIZONTAL'; cam.lens = f; co = bpy.data.objects.new('c', cam); s.collection.objects.link(co); s.camera = co
    import mathutils; pos = ctr+r*cx+up*cy+d*dist; R = mathutils.Matrix(np.stack([r, up, d], 1).tolist()); co.matrix_world = mathutils.Matrix.Translation(pos.tolist())@R.to_4x4(); cam.clip_start = .1
    # studio sweep
    z0 = lo[2]-.05; bgc = hexc(bg); n = 24; prof = [(-9, 0)]+[(3.2+2.5*np.sin(t), 2.5-2.5*np.cos(t)) for t in np.linspace(0, np.pi/2, n)]+[(5.7, 14)]
    vs = [(x, y+ctr[1], z+z0) for y, z in prof for x in (-26, 26)]; fs = [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(len(prof)-1)]; me = bpy.data.meshes.new('bg'); me.from_pydata(vs, [], fs); me.shade_smooth()
    bm = bpy.data.materials.new('bg'); bm.use_nodes = True; bb = bm.node_tree.nodes['Principled BSDF']; bb.inputs['Base Color'].default_value = (*(bgc*.86), 1); bb.inputs['Roughness'].default_value = .95; bb.inputs['Specular IOR Level'].default_value = .05; me.materials.append(bm); s.collection.objects.link(bpy.data.objects.new('bg', me))
    def area(p, size, pw, col=(1, 1, 1)):
        l = bpy.data.lights.new('l', 'AREA'); l.size = size; l.energy = pw; l.color = col; ob = bpy.data.objects.new('l', l); s.collection.objects.link(ob); p = np.array(p); ob.location = (ctr+p).tolist(); ob.rotation_euler = mathutils.Vector((-p).tolist()).to_track_quat('-Z', 'Y').to_euler()
    m = -1 if mirror else 1
    area((-3.4*m, -4.2, 4.6), 2.6, 560, (1, .96, .9)); area((4.6*m, -2.4, 1.6), 4, 130, (.88, .94, 1)); area((1.8*m, 3.0, 4.2), 1.8, 330)
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (*(.88+.12*bgc), 1); w.node_tree.nodes['Background'].inputs[1].default_value = .8
    s.render.image_settings.file_format = 'PNG'; s.render.image_settings.compression = 30; s.render.filepath = out; t1 = time.time(); bpy.ops.render.render(write_still=True); print(out, f'build {t1-t0:.1f}s render {time.time()-t1:.1f}s', flush=True)
def make(key):
    id, l = key.split('_'); R = REG[id]; return (HREG[id]['fn'] if l == 'hand' else R['fn'])(), R['bg']
if __name__ == '__main__':
    W, H, spp, hair = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4])
    for k in sys.argv[6:]:
        try: F, bg = make(k); render(F, f'{sys.argv[5]}/{k}.png', W, H, spp, bg, hair=hair)
        except Exception as e: import traceback; traceback.print_exc()

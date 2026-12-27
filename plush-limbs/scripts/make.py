"""Rebuild any limb from code.
  pip install numpy scipy scikit-image fast-simplification opencv-python-headless
  python make.py "House cat"            the body, face and every limb of one animal
  python make.py "House cat" "Crab"     several animals
  python make.py --list                 all names
Files land in ./made. A C compiler (gcc) is needed for the furry JPG previews.
Colors, toe counts, claw length and pile length are in roster.py, animals.py and hands.py. Body shapes are in bodylist.py and faces in headlist.py."""
import os, sys
from export import roster, bake, glb, obj, shot, slug, sockets_of
import bodies, heads
if '--list' in sys.argv or len(sys.argv) < 2: print('\n'.join(roster.R)); sys.exit()
os.makedirs('made', exist_ok=True)
for name in sys.argv[1:]:
    for slot, (label, fn) in roster.R[name].items():
        F = fn(); M = bake(F); key = slug(name)+'_'+slot; meta = dict(animal=name, part=label, slot=slot, pose=F.pose)
        for tag, side in ((('', 1),) if slot in ('tail', 'part') else (('_L', 1), ('_R', -1))):
            glb(f'made/{key}{tag}.glb', F, M, key+tag, meta, side); obj(f'made/{key}{tag}.obj', M, key+tag, side)
        shot(F, M, f'made/{key}.jpg'); print('made', key)
    H = heads.make_head(name); B = H[0].body if H else bodies.body(name)
    M = bake(B, .85); key = slug(name)+'_body'; glb(f'made/{key}.glb', B, M, key, dict(animal=name, part='Body', slot='body', pose='body', sockets=sockets_of(B))); obj(f'made/{key}.obj', M, key); print('made', key)
    if H: H = H[0]; H.pose = 'head'; M = bake(H); key = slug(name)+'_head'; glb(f'made/{key}.glb', H, M, key, dict(animal=name, part='Face', slot='head', pose='head')); obj(f'made/{key}.obj', M, key); print('made', key)

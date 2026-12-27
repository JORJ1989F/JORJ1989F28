# Crumpet Squadron Beta. Produced by Jack Orville Rose Jr. Turns the logo's letters into outlines the 3D logo can be cut from: python3 tools/letters.py
import json, os
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
here = os.path.dirname(os.path.abspath(__file__)); f = TTFont(os.path.join(here, '../fonts/shrikhand.woff2')); gs = f.getGlyphSet(); cm = f.getBestCmap(); up = f['head'].unitsPerEm; out = {}
for ch in 'CRUMPETSquadronBeta':
    p = DecomposingRecordingPen(gs); g = gs[cm[ord(ch)]]; g.draw(p); cs = []; c = []; last = None
    for op, a in p.value:
        if op == 'moveTo': c = [list(a[0])]; last = a[0]
        elif op == 'lineTo': c.append(list(a[0])); last = a[0]
        elif op == 'qCurveTo':
            pts = list(a); q = last
            for i in range(len(pts) - 1):
                b = pts[i]; e = pts[i + 1] if i == len(pts) - 2 else ((pts[i][0] + pts[i + 1][0]) / 2, (pts[i][1] + pts[i + 1][1]) / 2)
                for k in range(1, 6): t = k / 5; c.append([(1 - t) ** 2 * q[0] + 2 * t * (1 - t) * b[0] + t * t * e[0], (1 - t) ** 2 * q[1] + 2 * t * (1 - t) * b[1] + t * t * e[1]])
                q = e
            last = q
        elif op == 'curveTo':
            q, (b, d, e) = last, a
            for k in range(1, 9): t = k / 8; c.append([sum(w * z[i] for w, z in zip(((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3), (q, b, d, e))) for i in (0, 1)])
            last = e
        elif op in ('closePath', 'endPath'):
            if len(c) > 2: cs.append([[round(x / up, 4), round(y / up, 4)] for x, y in (c[:-1] if c[0] == c[-1] else c)])
    out[ch] = {'w': round(g.width / up, 4), 'c': cs}
json.dump(out, open(os.path.join(here, '../ui/letters.json'), 'w'), separators=(',', ':')); print(len(json.dumps(out)))

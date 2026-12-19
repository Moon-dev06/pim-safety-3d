# dev02 r6b: หาหน้าซ้อนระนาบเดียวกัน (ทิศเดียวกัน ห่าง < 2 มม. ทับกันจริง > 0.5 ตร.ซม.) ในฉาก Blender (ไม่รวม props glb)
import bpy, sys, json, math, collections
from mathutils import Vector
ARGS = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(a.split('=', 1) for a in ARGS)
bpy.ops.wm.open_mainfile(filepath=OPT['load'])
dg = bpy.context.evaluated_depsgraph_get()
def root(o):
    while o.parent: o = o.parent
    return o
F = []   # (objname, normal, d, pts3d)
for o in bpy.data.objects:
    if o.type not in ('MESH',) or o.hide_render: continue
    r = root(o)
    if r.type == 'EMPTY' and '.glb' in r.name: continue
    oe = o.evaluated_get(dg); me = oe.to_mesh(); mw = o.matrix_world
    vs = [mw @ v.co for v in me.vertices]
    for p in me.polygons:
        if p.area < 1e-5: continue
        n = (mw.to_3x3() @ p.normal).normalized(); P = [vs[i] for i in p.vertices]
        F.append((o.name, n, n.dot(P[0]), P))
    oe.to_mesh_clear()
print('faces', len(F))
B = collections.defaultdict(list)
for i, (nm, n, d, P) in enumerate(F):
    B[(round(n.x, 2), round(n.y, 2), round(n.z, 2), round(d / 0.002))].append(i)
def proj(n, P):
    a = max(range(3), key=lambda k: abs(n[k])); ax = [k for k in range(3) if k != a]
    Q = [(p[ax[0]], p[ax[1]]) for p in P]
    s = sum(Q[i][0] * Q[(i + 1) % len(Q)][1] - Q[(i + 1) % len(Q)][0] * Q[i][1] for i in range(len(Q)))
    return Q if s > 0 else Q[::-1]
CLIP_LAST = []
def clip(P, Q):   # P ∩ convex Q (ทวนเข็ม)
    out = P
    for i in range(len(Q)):
        a, b = Q[i], Q[(i + 1) % len(Q)]; inp = out; out = []
        if not inp: break
        def side(p): return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
        for j in range(len(inp)):
            p, q = inp[j], inp[(j + 1) % len(inp)]; sp, sq = side(p), side(q)
            if sp >= 0: out.append(p)
            if (sp >= 0) != (sq >= 0) and sp != sq:
                t = sp / (sp - sq); out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
    if len(out) < 3: return 0.0
    CLIP_LAST[:] = out
    return abs(sum(out[i][0] * out[(i + 1) % len(out)][1] - out[(i + 1) % len(out)][0] * out[i][1] for i in range(len(out)))) / 2
def convex(Q):
    s = None
    for i in range(len(Q)):
        a, b, c = Q[i - 1], Q[i], Q[(i + 1) % len(Q)]
        cr = (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])
        if abs(cr) < 1e-9: continue
        if s is None: s = cr > 0
        elif (cr > 0) != s: return False
    return True
hits = collections.defaultdict(lambda: [0, 0.0, None])
seen = set()
for key, idx in B.items():
    cand = list(idx)
    for dk in (-1, 1):
        cand += B.get(key[:3] + (key[3] + dk,), [])
    if len(cand) < 2: continue
    ent = []
    for i in cand:
        nm, n, d, P = F[i]; Q = proj(F[idx[0]][1], P)
        ent.append((min(q[0] for q in Q), max(q[0] for q in Q), min(q[1] for q in Q), max(q[1] for q in Q), i, Q))
    ent.sort()
    for a in range(len(ent)):
        for b in range(a + 1, len(ent)):
            if ent[b][0] >= ent[a][1] - 1e-4: break
            if ent[b][2] >= ent[a][3] - 1e-4 or ent[a][2] >= ent[b][3] - 1e-4: continue
            i, j = ent[a][4], ent[b][4]
            if (min(i, j), max(i, j)) in seen: continue
            seen.add((min(i, j), max(i, j)))
            if abs(F[i][2] - F[j][2]) > 0.002 or F[i][1].dot(F[j][1]) < 0.9998: continue
            Qa, Qb = ent[a][5], ent[b][5]
            ar = clip(Qa, Qb) if convex(Qb) else (clip(Qb, Qa) if convex(Qa) else 0.0)
            if ar > 5e-5:
                n0 = F[idx[0]][1]; a_ = max(range(3), key=lambda k: abs(n0[k])); ax = [k for k in range(3) if k != a_]
                cx = sum(p[0] for p in CLIP_LAST) / len(CLIP_LAST); cy = sum(p[1] for p in CLIP_LAST) / len(CLIP_LAST)
                def lift(f):
                    n, d = F[f][1], F[f][2]
                    return (d - n[ax[0]] * cx - n[ax[1]] * cy) / n[a_]
                real_gap = abs(lift(i) - lift(j)) * abs(n0[a_])
                if real_gap > 0.002: continue
                k = tuple(sorted((F[i][0].split('.')[0], F[j][0].split('.')[0])))
                h = hits[k]; h[0] += 1; h[1] += ar
                if h[2] is None: c = sum(F[i][3], Vector()) / len(F[i][3]); h[2] = (round(c.x, 2), round(c.y, 2), round(c.z, 2), 'n', round(F[i][1].x, 2), round(F[i][1].y, 2), round(F[i][1].z, 2), 'gap_mm', round(real_gap * 1000, 2))
res = sorted(([k[0], k[1], v[0], round(v[1], 4), v[2]] for k, v in hits.items()), key=lambda r: -r[3])
json.dump(res, open(OPT['out'], 'w'), ensure_ascii=False, indent=0)
print('PAIRS', len(res), 'area', round(sum(r[3] for r in res), 3))
for r in res: print(r)

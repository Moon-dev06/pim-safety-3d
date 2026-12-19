# tester03 zfight r1 — หาคู่สามเหลี่ยมที่อยู่ระนาบเดียวกัน (มุม < ~1°, ห่าง < TOL) และซ้อนทับกันจริง (เวกเตอร์ numpy/pandas)
import json, base64, sys, math, collections, re
import numpy as np, pandas as pd
which = sys.argv[1] if len(sys.argv) > 1 else 'scene'
TOL = float(sys.argv[2]) if len(sys.argv) > 2 else 0.010
SKIPMAT = re.compile(r'bald_cypress|cypreschauve', re.I)
D = json.load(open(f'dump/{which}.json'))
P_all = []; meta = []
for mi, m in enumerate(D):
    if not m['visible']: continue
    P = np.frombuffer(base64.b64decode(m['P']), dtype=np.float32).reshape(-1, 3).astype(np.float64)
    I = np.frombuffer(base64.b64decode(m['I']), dtype=np.uint32)
    for gi, gr in enumerate(m['groups']):
        if SKIPMAT.search(gr['mat'] or ''): continue
        ii = I[gr['start']: gr['start'] + gr['count']]
        ii = ii[: len(ii) // 3 * 3].reshape(-1, 3)
        if len(ii) == 0: continue
        P_all.append(P[ii]); meta.append(np.full(len(ii), mi * 100 + gi))
TRI = np.concatenate(P_all); MG = np.concatenate(meta)
a, b, c = TRI[:, 0], TRI[:, 1], TRI[:, 2]
n = np.cross(b - a, c - a); area2 = np.linalg.norm(n, axis=1)
ok = area2 > 2e-5
TRI, MG, n, area2 = TRI[ok], MG[ok], n[ok], area2[ok]
n = n / area2[:, None]
ax = np.argmax(np.abs(n), axis=1); sgn = np.sign(n[np.arange(len(n)), ax]); nc = n * sgn[:, None]
d = np.einsum('ij,ij->i', nc, TRI[:, 0])
N = len(TRI); print(which, 'tris', N, flush=True)
qn = np.round(nc / 0.03).astype(np.int64)
nkey = (qn[:, 0] + 64) * 16384 + (qn[:, 1] + 64) * 128 + (qn[:, 2] + 64)
dbin = np.floor(d / TOL).astype(np.int64)
CELL = 1.0
allpairs = []
for nk in np.unique(nkey):
    idx = np.nonzero(nkey == nk)[0]
    if len(idx) < 2: continue
    nv = nc[idx].mean(0); nv /= np.linalg.norm(nv)
    t = np.array([1.0, 0, 0]) if abs(nv[0]) < 0.9 else np.array([0, 1.0, 0])
    u = np.cross(nv, t); u /= np.linalg.norm(u); w = np.cross(nv, u)
    p2 = np.stack([TRI[idx] @ u, TRI[idx] @ w], -1)  # (k,3,2)
    mn = np.floor(p2.min(1) / CELL).astype(np.int64); mx = np.floor(p2.max(1) / CELL).astype(np.int64)
    span = (mx - mn + 1)
    big = span.prod(1) > 400  # สามเหลี่ยมใหญ่มาก: ใช้ cell หยาบ
    rows = []
    for k in range(len(idx)):
        sx, sy = span[k]
        if sx * sy > 400:
            # ใช้ทุก cell ก็หนัก -> ใส่ cell พิเศษ ใหญ่ (จับคู่กับทุกตัวใน bin เดียวกันภายหลัง)
            rows.append((dbin[idx[k]], -999999, -999999, k)); continue
        for gx in range(mn[k, 0], mx[k, 0] + 1):
            for gy in range(mn[k, 1], mx[k, 1] + 1):
                rows.append((dbin[idx[k]], gx, gy, k))
    df = pd.DataFrame(rows, columns=['db', 'cx', 'cy', 'k'])
    bigdf = df[df.cx == -999999]; df = df[df.cx != -999999]
    pp = []
    for off in (0, 1):
        r2 = df.copy(); r2['db'] = r2['db'] - off
        m = df.merge(r2, on=['db', 'cx', 'cy'], suffixes=('a', 'b'))
        if off == 0: m = m[m.ka < m.kb]
        else: m = m[m.ka != m.kb]
        pp.append(m[['ka', 'kb']].values)
    if len(bigdf):
        for _, r in bigdf.iterrows():
            same = df[(df.db - r.db).abs() <= 1].k.unique()
            others = bigdf[(bigdf.db - r.db).abs() <= 1].k.values
            cand = np.unique(np.concatenate([same, others]))
            cand = cand[cand != r.k]
            pp.append(np.stack([np.full(len(cand), r.k), cand], -1))
    if not pp: continue
    pr = np.concatenate(pp)
    if len(pr) == 0: continue
    pr = np.sort(pr, 1); pr = np.unique(pr, axis=0)
    ia, ib = idx[pr[:, 0]], idx[pr[:, 1]]
    # มุมจริง < 1° และ ห่างจริงตาม TOL (ที่ศูนย์กลาง)
    keep = np.abs(np.einsum('ij,ij->i', nc[ia], nc[ib])) > 0.99985
    ia, ib, pr = ia[keep], ib[keep], pr[keep]
    # SAT 2D กับสามเหลี่ยมที่หดเข้า 2 มม. (ขอบแตะกันไม่นับ)
    A2 = p2[pr[:, 0]]; B2 = p2[pr[:, 1]]
    def shrink(T2, e=0.002):
        cen = T2.mean(1, keepdims=True); v = T2 - cen; L = np.linalg.norm(v, axis=2, keepdims=True) + 1e-12
        return cen + v * np.clip((L - e) / L, 0, 1)
    A2s, B2s = shrink(A2), shrink(B2)
    sep = np.zeros(len(pr), bool)
    for T2 in (A2s, B2s):
        for e in range(3):
            ed = T2[:, (e + 1) % 3] - T2[:, e]; ax2 = np.stack([-ed[:, 1], ed[:, 0]], -1)
            pa = np.einsum('ikj,ij->ik', A2s, ax2); pb = np.einsum('ikj,ij->ik', B2s, ax2)
            sep |= (pa.max(1) <= pb.min(1)) | (pb.max(1) <= pa.min(1))
    ia, ib, pr, A2, B2 = ia[~sep], ib[~sep], pr[~sep], A2[~sep], B2[~sep]
    if len(ia) == 0: continue
    allpairs.append((ia, ib, A2, B2, u, w))
    print('nk', nk, 'tris', len(idx), 'overlap pairs', len(ia), flush=True)
def clip(poly, A, B):
    out = []
    def side(p): return (B[0]-A[0])*(p[1]-A[1]) - (B[1]-A[1])*(p[0]-A[0])
    for k in range(len(poly)):
        P1, P2 = poly[k], poly[(k+1) % len(poly)]
        s1, s2 = side(P1), side(P2)
        if s1 >= 0: out.append(P1)
        if (s1 >= 0) != (s2 >= 0):
            tt = s1 / (s1 - s2); out.append((P1[0] + tt*(P2[0]-P1[0]), P1[1] + tt*(P2[1]-P1[1])))
    return out
def ccw(t):
    if (t[1][0]-t[0][0])*(t[2][1]-t[0][1]) - (t[1][1]-t[0][1])*(t[2][0]-t[0][0]) < 0: return [t[0], t[2], t[1]]
    return list(t)
def parea(p):
    s = 0
    for k in range(len(p)): s += p[k][0]*p[(k+1)%len(p)][1] - p[(k+1)%len(p)][0]*p[k][1]
    return abs(s) / 2
pairs = collections.defaultdict(lambda: {'area': 0.0, 'gaps': [], 'pts': [], 'n': None, 'same': 0, 'opp': 0, 'tri': [], 'ars': []})
for ia, ib, A2, B2, u, w in allpairs:
    for q in range(len(ia)):
        ti, tj = ia[q], ib[q]
        poly = ccw([tuple(x) for x in A2[q]]); cl = ccw([tuple(x) for x in B2[q]])
        for e in range(3):
            poly = clip(poly, cl[e], cl[(e+1) % 3])
            if len(poly) < 3: break
        if len(poly) < 3: continue
        ar = parea(poly)
        if ar < 1e-4: continue
        cx = sum(p[0] for p in poly)/len(poly); cy = sum(p[1] for p in poly)/len(poly)
        # จุด 3D บนระนาบ A ที่ศูนย์กลางพื้นที่ซ้อน
        base = TRI[ti, 0]; b2 = np.array([base @ u, base @ w])
        qp = base + (cx - b2[0]) * u + (cy - b2[1]) * w
        qp = qp - nc[ti] * np.dot(nc[ti], qp - base)
        gap = abs(np.dot(nc[tj], qp - TRI[tj, 0]))
        if gap > TOL: continue
        sf = bool(np.dot(n[ti], n[tj]) > 0)
        key = tuple(sorted((int(MG[ti]), int(MG[tj])))) + (sf,)
        pr_ = pairs[key]; pr_['tri'].append((int(ti), int(tj))); pr_['ars'].append(ar); pr_['area'] += ar; pr_['gaps'].append(gap); pr_['pts'].append(qp.tolist()); pr_['n'] = nc[ti].round(3).tolist()
        if np.dot(n[ti], n[tj]) > 0: pr_['same'] += 1
        else: pr_['opp'] += 1
def mname(mg):
    m = D[mg // 100]; gr = m['groups'][mg % 100]
    return {'mesh': m['name'], 'chain': m['chain'][:100], 'mat': gr['mat'], 'type': gr['type'], 'tr': gr['transparent'], 'dw': gr['depthWrite'], 'po': gr['po'], 'pof': gr['pof'], 'pou': gr['pou'], 'side': gr['side'], 'ro': m['renderOrder'], 'alphaTest': gr['alphaTest']}
res = []
for key, pr_ in pairs.items():
    pts = np.array(pr_['pts']); g = np.array(pr_['gaps'])
    # แยกเป็นกลุ่มตำแหน่ง (ห่าง > 4 ม. = คนละจุด)
    lab = -np.ones(len(pts), int); cl = 0
    for i0 in range(len(pts)):
        if lab[i0] >= 0: continue
        stack = [i0]; lab[i0] = cl
        while stack:
            s = stack.pop(); dd = np.linalg.norm(pts - pts[s], axis=1); nb = np.nonzero((dd < 4) & (lab < 0))[0]
            lab[nb] = cl; stack.extend(nb.tolist())
        cl += 1
    for L in range(cl):
        sel = lab == L; P = pts[sel]; G = g[sel]
        TT = np.array(pr_['tri'])[sel]; AR = np.array(pr_['ars'])[sel]
        res.append({'a': mname(key[0]), 'b': mname(key[1]), 'self': key[0] == key[1], 'same': key[2], 'n_pairs': int(sel.sum()), 'area_m2': round(float(AR.sum()), 4), 'area_m2_all': round(pr_['area'], 4),
                    'tri_sample': [[TRI[x].round(3).tolist(), TRI[y].round(3).tolist()] for x, y in TT[np.argsort(-AR)[:4]]],
                    'gap_min_mm': round(G.min()*1000, 2), 'gap_med_mm': round(float(np.median(G))*1000, 2), 'gap_max_mm': round(G.max()*1000, 2),
                    'normal': pr_['n'], 'same_facing': pr_['same'], 'opp_facing': pr_['opp'],
                    'bbox_three': [P.min(0).round(2).tolist(), P.max(0).round(2).tolist()],
                    'center_game_XY': [round(float(P[:,0].mean()), 2), round(float(-P[:,2].mean()), 2)], 'h': round(float(P[:,1].mean()), 3),
                    'pts_sample': P[np.linspace(0, len(P)-1, min(12, len(P))).astype(int)].round(3).tolist()})
res.sort(key=lambda r: -r['n_pairs'])
json.dump(res, open(f'dump/coplanar_{which}.json', 'w'), ensure_ascii=False, indent=1)
for r in res[:300]:
    print(f"{'SF' if r['same'] else 'op'} n={r['n_pairs']:5d} A={r['area_m2']:8.3f} gap {r['gap_min_mm']:.2f}/{r['gap_med_mm']:.2f}/{r['gap_max_mm']:.2f}mm XY{r['center_game_XY']} h{r['h']} nrm{r['normal']} sf{r['same_facing']}/{r['opp_facing']} | {r['a']['mesh']}[{r['a']['mat']}] <> {r['b']['mesh']}[{r['b']['mat']}] {'SELF' if r['self'] else ''}")

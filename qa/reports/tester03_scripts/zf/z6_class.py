# จัดกลุ่มผลยิงรังสี: คู่ผิว (ชั้น1, ชั้น2 ที่ห่าง < 5 ซม.) + ตำแหน่ง
import json, collections, math, sys
P = [json.loads(l) for l in open('pick.jsonl')]
rows = []
for r in P:
    for ci, c in enumerate(r['comps']):
        for pk in c['picks']:
            H = pk['hits']
            if not H: rows.append((r['name'], ci, c['px'], None)); continue
            h0 = H[0]; pair = None
            for h in H[1:]:
                if h['d'] - h0['d'] < 0.05: pair = h; break
            rows.append((r['name'], ci, c['px'], (h0, pair)))
def short(h):
    if h is None: return '-'
    m = h['mesh'].split('<')[0]
    return f"{m}[{h['mat']}]"
agg = collections.defaultdict(lambda: {'n': 0, 'px': 0, 'views': set(), 'pts': [], 'gaps': [], 'nrm': None})
for name, ci, px, hp in rows:
    if hp is None: k = ('NOHIT',); 
    else:
        h0, h1 = hp
        k = (short(h0), short(h1))
    a = agg[k]; a['n'] += 1; a['px'] += px; a['views'].add(name)
    if hp:
        a['pts'].append(hp[0]['p']); a['nrm'] = hp[0]['n']
        if hp[1]: a['gaps'].append(round((hp[1]['d'] - hp[0]['d']) * 1000, 1))
for k, a in sorted(agg.items(), key=lambda x: -x[1]['px']):
    pts = a['pts']
    xs = [p[0] for p in pts]; ys = [-p[2] for p in pts]; hs = [p[1] for p in pts]
    rng = f"X {min(xs):.1f}..{max(xs):.1f} Y {min(ys):.1f}..{max(ys):.1f} h {min(hs):.2f}..{max(hs):.2f}" if pts else ''
    g = sorted(a['gaps'])
    print(f"px={a['px']:7d} n={a['n']:4d} views={len(a['views']):3d} {k} nrm={a['nrm']} gap(ray mm) {g[:1]}..{g[-1:]} med {g[len(g)//2] if g else None} | {rng}")

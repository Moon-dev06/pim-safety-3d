import json, math
d = json.load(open('/mnt/user-data/outputs/pim3d_render/osm_v11.json'))
B = d['buildings']
FL, FR = -10.1, 30.0
def cover(side, depth=18.0):
    iv = []
    for b in B:
        xs = [p[0] for p in b['poly']]; ys = [p[1] for p in b['poly']]
        if side == 'L':
            if max(xs) < FL - depth or min(xs) > FL + 1: continue
        else:
            if min(xs) > FR + depth or max(xs) < FR - 1: continue
        iv.append((min(ys), max(ys), b['cls'], b.get('name','')))
    iv.sort()
    return iv
for side in 'LR':
    iv = cover(side)
    merged = []
    for a, b_, c, n in iv:
        if merged and a < merged[-1][1] + 2: merged[-1][1] = max(merged[-1][1], b_)
        else: merged.append([a, b_])
    gaps = []; prev = -420
    for a, b_ in merged:
        if a - prev > 6: gaps.append((round(prev,1), round(a,1), round(a-prev,1)))
        prev = max(prev, b_)
    if 420 - prev > 6: gaps.append((round(prev,1), 420, round(420-prev,1)))
    print(side, 'gaps >6m:'); [print('  ', g) for g in gaps]
print([ (m['side'], m['y'], m['w'], m['kind']) for m in d['mouths']])
print([(n['tags'].get('name'), [round(min(p[1] for p in n['poly'])), round(max(p[1] for p in n['poly']))], [round(min(p[0] for p in n['poly'])), round(max(p[0] for p in n['poly']))]) for n in d['osm_named']])

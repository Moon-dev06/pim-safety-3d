import json, sys, glob
rows = {}
for f in ['logs_r7/t7b_sweep.log']:
    for l in open(f):
        if l.startswith('SW '):
            d = json.loads(l[3:]); rows[(d['X'], d['Y'], d['kind'])] = d
print('N', len(rows))
for kind in ['A', 'B', 'C', 'safe']:
    R = [d for k, d in rows.items() if k[2] == kind]
    if not R: continue
    hit = [d for d in R if d['hitT'] is not None]
    oth = [d['otherPairsMin'][1][0] for d in R if d['otherPairsMin']]
    obs = {}
    for d in R:
        for n, o in d['obst'].items():
            c = obs.setdefault(n, [9, 9, 9]); c[0] = min(c[0], o['low']); c[1] = min(c[1], o['high']); c[2] = min(c[2], o['minY'])
    print(kind, json.dumps({'n': len(R), 'hits': len(hit), 'hitT': [min([d['hitT'] for d in hit], default=None), max([d['hitT'] for d in hit], default=None)],
        'atHit': [min([d['atHit'] for d in hit if d['atHit'] is not None], default=None), max([d['atHit'] for d in hit if d['atHit'] is not None], default=None)],
        'postMin': min([d['postMin'] for d in hit if d['postMin'] is not None], default=None), 'otherPairsMin': min(oth, default=None), 'obst_low_high_minY': obs}, ensure_ascii=False))

# OSM landuse/parking/water/park polygons -> พิกัดเกม (ค่าแปลงเดียวกับ dev02_r6 §1) -> landuse.json
import sys, json, math, xml.etree.ElementTree as ET
sys.path.insert(0, '/home/claude/pim-3d/qa/dev02/r6'); import xform
T = ET.parse('/home/claude/pim-3d/qa/osm/muangthong_uturn.osm').getroot()
N = {n.get('id'): (float(n.get('lat')), float(n.get('lon'))) for n in T.iter('node')}
W = {}
for w in T.iter('way'):
    W[w.get('id')] = ([nd.get('ref') for nd in w.iter('nd')], {t.get('k'): t.get('v') for t in w.iter('tag')})
def kind(t):
    lu = t.get('landuse'); am = t.get('amenity'); le = t.get('leisure'); na = t.get('natural')
    if na == 'water' or lu in ('reservoir', 'basin'): return 'water'
    if am == 'parking': return 'parking'
    if le in ('park', 'pitch', 'garden') or lu in ('grass', 'meadow', 'recreation_ground') or na in ('grassland', 'scrub', 'wood'): return 'green'
    if lu in ('retail', 'commercial'): return 'retail'
    if lu == 'residential': return 'residential'
    if lu == 'construction': return 'construction'
    if am in ('school', 'university', 'hospital', 'fuel'): return 'civic'
    return None
out = []
def add(ids, k, src):
    P = [xform.game(*N[i]) for i in ids if i in N]
    if len(P) < 4: return
    if not any(-650 < x < 650 and -480 < y < 460 for x, y in P): return
    out.append({'k': k, 'src': src, 'poly': [[round(x, 1), round(y, 1)] for x, y in P[:-1] if True]})
for wid, (nds, t) in W.items():
    k = kind(t)
    if k and len(nds) > 3 and nds[0] == nds[-1]: add(nds, k, 'w' + wid)
for r in T.iter('relation'):
    t = {x.get('k'): x.get('v') for x in r.iter('tag')}
    k = kind(t)
    if not k or t.get('type') != 'multipolygon': continue
    for m in r.iter('member'):
        if m.get('type') == 'way' and m.get('role') == 'outer' and m.get('ref') in W:
            nds = W[m.get('ref')][0]
            if nds[0] == nds[-1]: add(nds, k, 'r' + r.get('id'))
import collections
print(collections.Counter(o['k'] for o in out), len(out))
for o in out:
    xs = [p[0] for p in o['poly']]; ys = [p[1] for p in o['poly']]
    print(o['k'], o['src'], 'X', round(min(xs)), round(max(xs)), 'Y', round(min(ys)), round(max(ys)))
json.dump(out, open('landuse.json', 'w'))

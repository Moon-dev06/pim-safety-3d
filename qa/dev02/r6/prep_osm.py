# dev02 r6: แปลงข้อมูล OpenStreetMap + Overture Maps (qa/osm/) เป็นพิกัดเกม -> osm_v11.json (ใช้โดย build_junction_v11.py)
# รันนอก Blender:  python3 -I prep_osm.py <out.json>
# ทุกค่าที่ build ใช้ถูกคำนวณที่นี่ครั้งเดียว (ผลเหมือนเดิมทุกครั้ง: ไม่มีการสุ่มแบบ random — ใช้ md5 ของ id อาคารเป็นค่าสุ่ม)
import json, math, sys, hashlib, os
import xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xform

OSM = '/home/claude/pim-3d/qa/osm/muangthong_uturn.osm'
OVT = '/home/claude/pim-3d/qa/osm/muangthong_buildings.geojson'
OUT = sys.argv[1] if len(sys.argv) > 1 else 'osm_v11.json'

# ---- ผังเกม (ต้องตรงกับ build_junction_v10/v11) ----
ROAD_L, MED_L, MED_R, ROAD_R = -7.5, 4.5, 14.0, 26.0
FRONT_L, FRONT_R = ROAD_L - 2.6, ROAD_R + 4.0
YMIN, YMAX = -420.0, 420.0          # ช่วงที่สร้างตาม OSM/Overture
XMAX = 400.0                         # ไกลจากแนวถนนสุด (เกินนี้ไม่สร้าง)
NEAR_X = 250.0                       # ไกลกว่านี้ = กล่องเรียบ (ไม่มีลายหน้าตึก)
UT = (9.2, 21.5)                     # กลางช่องกลับรถ
KEEP_R = 60.0                        # รัศมีที่ยึดของเดิม (เทียบ Street View แล้ว)

# ของเดิมใน v10 ที่ปั้นตาม Street View (x0, x1, y0, y1) — อาคาร Overture ที่ทับเกิน 15% ของพื้นที่จะถูกตัดทิ้ง (ยึด Street View)
KEEP = [
    (-24.1, -10.1, -66.0, -35.5, 'old_row'), (-26.3, -10.1, -80.0, -66.0, 'cafe'), (-24.1, -10.1, -92.0, -80.0, 'gable_house'),
    (-22.1, -10.1, -98.0, -92.0, 'yellow_bldg'), (-24.1, -10.1, -114.0, -98.0, 'old_row2'), (-18.9, -10.1, -26.5, -12.5, 'bike_shop'),
    (-50.1, -19.2, -20.2, -12.2, 'open_bay'), (-54.1, -10.1, -12.0, 42.0, 'thai_mart_shed'), (-64.1, -56.1, -11.5, 14.0, 'shed_rear'),
    (-80.0, -22.1, -47.5, -35.5, 'soi32_bldg_s'), (-80.0, -22.1, -26.5, -20.5, 'soi32_bldg_n'),
    (-26.0, -10.1, -210.0, -116.0, 'lot_hedge_trees'),
    (36.0, 52.0, -50.0, -32.0, 'opp_old_bldg'), (41.5, 46.5, -56.8, -52.2, 'hut'), (30.0, 57.0, -71.0, -57.0, 'long_warehouse'),
    (36.5, 42.0, -106.0, -84.0, 'market_stalls'), (42.0, 62.0, -1.3, 21.3, 'tyreplus'), (30.0, 46.0, -10.0, 26.0, 'tyreplus_apron'),
    (46.5, 62.0, -19.0, -1.6, 'white5_sv_tyreplus'), (46.5, 60.0, 21.6, 33.0, 'rent2'),
]
def rect_poly(r):
    x0, x1, y0, y1 = r[:4]
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]

def h01(s, salt=''):
    return int(hashlib.md5((salt + s).encode()).hexdigest()[:8], 16) / 0xFFFFFFFF

def area(P):
    return 0.5 * sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P)))

def clip_half(P, a, b, c):
    """เก็บส่วนที่ a*x + b*y <= c (Sutherland–Hodgman)"""
    out = []
    for i in range(len(P)):
        p, q = P[i], P[(i + 1) % len(P)]
        fp, fq = a * p[0] + b * p[1] - c, a * q[0] + b * q[1] - c
        if fp <= 0: out.append(p)
        if (fp < 0) != (fq < 0) and fp != fq:
            t = fp / (fp - fq); out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
    return out

def clip_rect_area(P, r):
    Q = P
    for (a, b, c) in ((1, 0, r[1]), (-1, 0, -r[0]), (0, 1, r[3]), (0, -1, -r[2])):
        Q = clip_half(Q, a, b, c)
        if len(Q) < 3: return 0.0
    return abs(area(Q))

def simplify(P, tol=0.15):
    """ตัดจุดซ้ำ/จุดเกือบเป็นเส้นตรง"""
    Q = []
    for p in P:
        if not Q or math.hypot(p[0] - Q[-1][0], p[1] - Q[-1][1]) > 0.05: Q.append(p)
    if len(Q) > 1 and math.hypot(Q[0][0] - Q[-1][0], Q[0][1] - Q[-1][1]) < 0.05: Q.pop()
    changed = True
    while changed and len(Q) > 3:
        changed = False
        for i in range(len(Q)):
            a, b, c = Q[i - 1], Q[i], Q[(i + 1) % len(Q)]
            L = math.hypot(c[0] - a[0], c[1] - a[1])
            if L < 1e-6: continue
            d = abs((c[0] - a[0]) * (a[1] - b[1]) - (a[0] - b[0]) * (c[1] - a[1])) / L
            if d < tol:
                Q.pop(i); changed = True; break
    return Q

# ---------------- OSM ----------------
root = ET.parse(OSM).getroot()
nodes = {n.get('id'): (float(n.get('lat')), float(n.get('lon'))) for n in root.iter('node')}
ways = []
for w in root.iter('way'):
    tags = {t.get('k'): t.get('v') for t in w.iter('tag')}
    pts = [nodes[nd.get('ref')] for nd in w.iter('nd') if nd.get('ref') in nodes]
    ways.append((w.get('id'), tags, pts))
osm_bld_tags = []   # (polygon game, tags) สำหรับจับคู่ชื่อ/ประเภทอาคาร OSM
for wid, t, pts in ways:
    if 'building' in t and len(pts) >= 4:
        osm_bld_tags.append(([xform.game(*p) for p in pts[:-1]], t))

# ---------------- อาคาร Overture ----------------
B = json.load(open(OVT))
blds = []; stats = {'total': 0, 'range': 0, 'corridor_drop': 0, 'corridor_clip': 0, 'keep_drop': 0, 'station': 0, 'kept': 0}
station_poly = None
for f in B['features']:
    stats['total'] += 1
    g = f['geometry']; ring = g['coordinates'][0] if g['type'] == 'Polygon' else g['coordinates'][0][0]
    P = [xform.game(la, lo) for lo, la in ring]
    P = simplify(P)
    if len(P) < 3: continue
    if area(P) < 0: P = P[::-1]
    A0 = area(P)
    cx = sum(p[0] for p in P) / len(P); cy = sum(p[1] for p in P) / len(P)
    if not (YMIN <= cy <= YMAX) or abs(cx - 9.0) > XMAX: continue
    stats['range'] += 1
    pr = f['properties']; src = pr['sources'][0]['dataset']
    cls_ovt = pr.get('class'); sub = pr.get('subtype'); floors = pr.get('num_floors'); hgt = pr.get('height')
    name = (pr.get('names') or {}).get('primary') if pr.get('names') else None
    if cls_ovt == 'train_station':
        station_poly = P; stats['station'] += 1; continue
    # ตัดส่วนที่ล้ำเข้าถนน/ทางเท้า
    side = 'L' if cx < 9.0 else 'R'
    Q = clip_half(P, 1, 0, FRONT_L - 0.3) if side == 'L' else clip_half(P, -1, 0, -(FRONT_R + 0.3))
    if len(Q) < 3 or abs(area(Q)) < 0.4 * A0:
        stats['corridor_drop'] += 1; continue
    if abs(area(Q) - A0) > 0.5: stats['corridor_clip'] += 1
    P = simplify(Q); A = abs(area(P))
    if A < 12: continue
    # ทับของเดิม (Street View) -> ตัดทิ้ง
    hit = None
    for r in KEEP:
        ov = clip_rect_area(P, r)
        if ov > 0.15 * A or ov > 25.0:      # ทับของเดิมเกิน 15% หรือเกิน 25 ตร.ม. = ขัดกับ Street View -> ยึดของเดิม
            hit = r[4]; break
    if hit:
        stats['keep_drop'] += 1; continue
    xs = [p[0] for p in P]; ys = [p[1] for p in P]
    dist_road = (FRONT_L - max(xs)) if side == 'L' else (min(xs) - FRONT_R)     # ระยะจากแนวหน้าตึกเดิม (ขอบทางเท้า)
    # ประเภท + ความสูง (ไม่มีข้อมูลความสูงจริง: ใช้กติกาตามขนาด/ตำแหน่ง — บันทึกใน dev02_r6.md)
    fid = f['id']; u = h01(fid)
    long_side = max(math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]) for i in range(len(P)))
    if floors:
        cls = 'big' if A > 1500 else 'shop'; nfl = int(floors); fh = 3.2; h = nfl * fh + (0.8 if cls == 'shop' else 0)
    elif cls_ovt == 'apartments':
        cls = 'tower'; h = 78.0; nfl = 24; fh = 3.2           # The Key แจ้งวัฒนะ: เท่าคอนโดเดิมใน v10 (ประมาณจาก sv_150)
    elif cls_ovt == 'school':
        cls = 'row'; nfl = 3; fh = 3.4; h = nfl * fh + 0.8
    elif cls_ovt == 'office':
        cls = 'shop'; nfl = 4; fh = 3.4; h = nfl * fh + 0.8
    elif A > 1500:
        cls = 'big'; nfl = 1; fh = 8.0; h = 7.5 + 2.5 * u        # โกดัง/ห้าง/โรงงานชั้นเดียวสูง
    elif dist_road < 14.0 and A >= 40:
        cls = 'shop'; nfl = 3 if u < 0.5 else 4; fh = 3.2; h = nfl * fh + 0.8   # ตึกแถวริมถนน 3–4 ชั้น
    elif cls_ovt == 'residential' or sub == 'residential':
        cls = 'row'; nfl = 3; fh = 3.2; h = nfl * fh + 0.6         # ทาวน์เฮาส์ (terrace)
    elif A < 130:
        cls = 'house'; nfl = 1 if u < 0.45 else 2; fh = 3.0; h = nfl * fh + 0.3   # บ้าน 1–2 ชั้น
    else:
        cls = 'row'; nfl = 2 if u < 0.55 else 3; fh = 3.2; h = nfl * fh + 0.6   # อาคาร/ทาวน์เฮาส์ด้านใน 2–3 ชั้น
    far = abs(cx - 9.0) > NEAR_X
    # ด้านหน้าที่หันเข้าถนน (ใส่กันสาด/ป้ายร้าน เฉพาะตึกแถวริมถนน)
    fronts = []
    if cls == 'shop' and dist_road < 14.0:
        for i in range(len(P)):
            a, b = P[i], P[(i + 1) % len(P)]
            L = math.hypot(b[0] - a[0], b[1] - a[1])
            if L < 3.0: continue
            nx = (b[1] - a[1]) / L            # normal ด้านนอก (polygon ทวนเข็ม)
            mx = (a[0] + b[0]) / 2
            if (side == 'L' and nx > 0.85 and mx > max(xs) - 3.0) or (side == 'R' and nx < -0.85 and mx < min(xs) + 3.0):
                fronts.append(i)
    blds.append({'id': fid[:12], 'src': src[0], 'poly': [[round(p[0], 3), round(p[1], 3)] for p in P], 'h': round(h, 2), 'nfl': nfl, 'fh': fh,
                 'cls': cls, 'seed': round(u, 6), 'side': side, 'far': far, 'fronts': fronts, 'name': name, 'dist': round(dist_road, 1)})
    stats['kept'] += 1
# ซ้ำซ้อน: Overture รวม Google/Microsoft/OSM บางหลังทับกัน -> ผนัง/หลังคาซ้อนระนาบ (Z-fighting) : ทับ > 30% ของหลังเล็ก ให้เก็บหลังใหญ่
def hull(P):
    pts = sorted(set(P))
    if len(pts) < 3: return pts
    def cr(o, a, b): return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0: lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cr(up[-2], up[-1], p) <= 0: up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]
def clip_convex(P, H):
    Q = P
    for i in range(len(H)):
        a, b = H[i], H[(i + 1) % len(H)]
        # เก็บด้านซ้ายของ a->b (H ทวนเข็ม): cross <= 0 ของ -normal
        Q = clip_half(Q, (b[1] - a[1]), -(b[0] - a[0]), (b[1] - a[1]) * a[0] - (b[0] - a[0]) * a[1])
        if len(Q) < 3: return 0.0
    return abs(area(Q))
blds.sort(key=lambda b: -abs(area([tuple(p) for p in b['poly']])))
kept = []; stats['dup_drop'] = 0
for b in blds:
    P = [tuple(p) for p in b['poly']]; A = abs(area(P)); bb = (min(p[0] for p in P), max(p[0] for p in P), min(p[1] for p in P), max(p[1] for p in P))
    dup = False
    for k, kb, H in kept:
        if kb[0] > bb[1] or kb[1] < bb[0] or kb[2] > bb[3] or kb[3] < bb[2]: continue
        if clip_convex(P, H) > 0.3 * A: dup = True; break
    if dup: stats['dup_drop'] += 1; continue
    kept.append((b, bb, hull(P)))
blds = [k[0] for k in kept]
# รัศมี 60 ม. จากยูเทิร์น ฝั่งตรงข้าม: Street View (sv_uturn/v10) = อาคารเตี้ย 1-2 ชั้น ฟ้าเปิด -> จำกัดสูง 6.6 ม.
stats['sv_cap'] = 0
for b in blds:
    cx = sum(p[0] for p in b['poly']) / len(b['poly']); cy = sum(p[1] for p in b['poly']) / len(b['poly'])
    if b['side'] == 'R' and math.hypot(cx - UT[0], cy - UT[1]) < KEEP_R and b['h'] > 6.6:
        b['h'] = 6.6; b['nfl'] = 2; b['sv_cap'] = True; stats['sv_cap'] += 1
blds.sort(key=lambda b: (b['poly'][0][1], b['poly'][0][0], b['id']))

# ---------------- ถนนซอย (OSM) ----------------
SIDE_W = {'residential': 6.0, 'service': 4.5, 'tertiary': 8.0, 'unclassified': 6.0, 'secondary': 9.0, 'living_street': 5.0}
side_roads = []
mouths = []    # ปากซอยที่บรรจบถนนหลัก (side, y, w, name)
for wid, t, pts in ways:
    hw = t.get('highway')
    if hw not in SIDE_W: continue
    P = [xform.game(*p) for p in pts]
    if not any(YMIN - 30 < p[1] < YMAX + 30 and abs(p[0] - 9) < XMAX for p in P): continue
    w = SIDE_W[hw] if t.get('lanes') is None else max(SIDE_W[hw], 3.0 * int(t['lanes']) if t['lanes'].isdigit() else SIDE_W[hw])
    # ปลายที่ต่อกับถนนหลัก: จุดปลายอยู่บนเส้นกลางฝั่ง (X ~ -1.5 หรือ ~20)
    for idx in (0, -1):
        x, y = P[idx]
        if YMIN < y < YMAX and (abs(x - (-1.5)) < 3.5 or abs(x - 20.0) < 3.5):
            other = P[1] if idx == 0 else P[-2]
            sd = 'L' if other[0] < x else 'R'
            if (sd == 'L' and abs(x + 1.5) < 3.5) or (sd == 'R' and abs(x - 20.0) < 3.5):
                mouths.append({'side': sd, 'y': round(y, 2), 'w': w, 'kind': hw, 'name': t.get('name', ''), 'id': wid})
    # ตัดส่วนที่อยู่ในแนวถนนหลัก (ระหว่างแนวหน้าตึกสองฝั่ง) ออก — เหลือเฉพาะนอกแนว
    segs = []; cur = []
    def inside(p): return FRONT_L - 0.5 < p[0] < FRONT_R + 0.5
    for i, p in enumerate(P):
        if inside(p):
            if cur:
                # เติมจุดตัดที่ขอบ
                q = P[i - 1]; xe = FRONT_L - 0.5 if q[0] < p[0] else FRONT_R + 0.5
                tt = (xe - q[0]) / (p[0] - q[0]) if p[0] != q[0] else 0; cur.append((xe, q[1] + tt * (p[1] - q[1])))
                if len(cur) >= 2: segs.append(cur)
                cur = []
        else:
            if not cur and i > 0 and inside(P[i - 1]):
                q = P[i - 1]; xe = FRONT_L - 0.5 if p[0] < q[0] else FRONT_R + 0.5
                tt = (xe - q[0]) / (p[0] - q[0]) if p[0] != q[0] else 0; cur.append((xe, q[1] + tt * (p[1] - q[1])))
            cur.append(p)
    if len(cur) >= 2: segs.append(cur)
    for s in segs:
        side_roads.append({'pts': [[round(p[0], 2), round(p[1], 2)] for p in s], 'w': w, 'kind': hw, 'id': wid})
mouths.sort(key=lambda m: (m['side'], m['y']))
side_roads.sort(key=lambda r: (r['id'], r['pts'][0][1]))

# ---------------- รถไฟฟ้าสายสีชมพู (monorail) ----------------
rail = []
for wid, t, pts in ways:
    if t.get('railway') == 'monorail':
        P = [xform.game(*p) for p in pts]
        if any(YMIN - 40 < p[1] < YMAX + 40 and abs(p[0] - 9) < 200 for p in P):
            rail.append({'id': wid, 'layer': t.get('layer'), 'name': t.get('name:en', t.get('name', '')), 'pts': [[round(p[0], 2), round(p[1], 2)] for p in P]})
rail.sort(key=lambda r: r['id'])

# ---------------- ช่องกลับรถ / ทางยกระดับ ----------------
links = {}
for wid, t, pts in ways:
    if t.get('highway') == 'primary_link' or (t.get('bridge') == 'viaduct' and t.get('highway') == 'primary'):
        links[wid] = {'tags': {k: v for k, v in t.items() if k in ('highway', 'bridge', 'layer', 'lanes', 'oneway')}, 'pts': [[round(a, 2), round(b, 2)] for a, b in (xform.game(*p) for p in pts)]}

stats['kept'] = len(blds)
out = {'xform': {'lat0': xform.LAT0, 'lon0': xform.LON0, 'heading_deg': xform.HEAD, 'c_y': xform.C_Y, 'x_wb_osm': xform.X_WB, 'x_eb_osm': xform.X_EB,
                 'x_wb_game': xform.G_WB, 'x_eb_game': xform.G_EB, 'note': 'Y_game = Y\' + c_y ; X_game = xmap(X\') (เลื่อนคงที่นอกแนวถนน บีบเชิงเส้นระหว่างเส้นกลางสองฝั่ง)'},
       'stats': stats, 'buildings': blds, 'station': station_poly and [[round(p[0], 2), round(p[1], 2)] for p in station_poly],
       'side_roads': side_roads, 'mouths': mouths, 'rail': rail, 'links': links,
       'osm_named': [{'poly': [[round(a, 2), round(b, 2)] for a, b in p], 'tags': {k: v for k, v in t.items() if k in ('building', 'name', 'shop', 'layer', 'building:levels')}} for p, t in osm_bld_tags
                     if any(YMIN < q[1] < YMAX and abs(q[0] - 9) < XMAX for q in p)]}
json.dump(out, open(OUT, 'w'), ensure_ascii=False, separators=(',', ':'), sort_keys=True)
stats['kept'] = len(blds)
print(json.dumps(stats), 'buildings', len(blds), 'side_roads', len(side_roads), 'mouths', len(mouths), 'rail', len(rail))
import collections
print(collections.Counter(b['cls'] for b in blds), 'far', sum(b['far'] for b in blds), 'fronts', sum(len(b['fronts']) for b in blds))
for m in mouths: print('mouth', m)

# รอบ 7: วิเคราะห์ตำแหน่งรถ NPC (logs_r7/npc_*.json) เทียบแผนที่ความสูงฉาก (logs_r7/hm_opp.json, hm_near.json)
#  รถสวน (dir -1): ขอบซ้าย/ขวาของรถ (X ± w/2) ต้องอยู่บนผิวถนน (สูง ≤ 0.06) ตลอดความยาวรถ ; เลน 3 มีเฉพาะ Y 138–165
#  รถทางเดียวกัน (dir +1 ไม่ใช่ actor): เหมือนกัน ใช้ hm_near ช่วง Y -70..40
import json, sys, glob, math
def load(n):
    d = json.load(open(f'logs_r7/hm_{n}.json')); return d
HM = {n: load(n) for n in ['opp2', 'near2']}
def h(X, Y):
    for d in HM.values():
        i = int((X - d['x0']) / d['r']); j = int((Y - d['y0']) / d['r'])
        if 0 <= i < d['nx'] and 0 <= j < d['ny']: return d['H'][j * d['nx'] + i] / 100
    return None
def span(Y, x_from, x_to, d=HM['opp2']):
    # ช่วงผิวถนนต่อเนื่องที่มี x_from อยู่ (ระดับ ≤0.06)
    xs = [x_from + k * 0.1 for k in range(int((x_to - x_from) / 0.1))]
    return xs
def free_span(Y, X):
    # หาช่วงผิวถนนต่อเนื่องรอบ X ที่ระดับ Y
    if h(X, Y) is None or h(X, Y) > 0.06: return None
    l = X
    while h(l - 0.1, Y) is not None and h(l - 0.1, Y) <= 0.06 and l > X - 20: l -= 0.1
    r = X
    while h(r + 0.1, Y) is not None and h(r + 0.1, Y) <= 0.06 and r < X + 20: r += 0.1
    return round(l, 1), round(r, 1)
out = {}
# ขอบถนนฝั่งสวนตาม Y (ทุก 5 ม.)
edges = []
for Y in range(-228, 139, 4):
    edges.append((Y, free_span(Y, 18.0)))
print('OPP_EDGES', json.dumps(edges))
for f in sorted(glob.glob('logs_r7/npc_*.json')):
    NL = json.load(open(f)); bad = []; nOpp = 0; nSame = 0; lanesOpp = {}; minClrOpp = 9; minClrSame = 9; ids = set()
    for row in NL:
        k, pY, cars = row[0], row[1], row[2]
        for car in cars:
            actor, dr, X, Y, w, l, turn, uid = car[:8]
            if actor: continue
            if dr < 0: nOpp += 1
            else: nSame += 1
            ids.add((uid, dr))
            if dr < 0: lanesOpp[round(X, 1)] = lanesOpp.get(round(X, 1), 0) + 1
            if turn: continue  # รถเลี้ยวเข้าซอย (ตรวจแยก)
            worst = 9
            for fy in [-l / 2 + 0.3, 0, l / 2 - 0.3]:
                for side in [-1, 1]:
                    xx = X + side * (w / 2 - 0.05); yy = Y + fy
                    hh = h(xx, yy)
                    if hh is None: continue
                    if hh > 0.06: bad.append([f, k, dr, X, Y, w, round(xx, 2), round(yy, 2), hh, uid])
                sp = free_span(Y + fy, X)
                if sp: worst = min(worst, X - w / 2 - sp[0], sp[1] - (X + w / 2))
            if dr < 0: minClrOpp = min(minClrOpp, worst)
            else: minClrSame = min(minClrSame, worst)
    print('NPC', f, json.dumps({'samplesOpp': nOpp, 'samplesSame': nSame, 'uniqueCars': len(ids), 'oppLaneX': lanesOpp, 'minClearanceOpp_m': round(minClrOpp, 2), 'minClearanceSame_m': round(minClrSame, 2), 'onCurbSamples': len(bad), 'firstBad': bad[:12]}))
    # รถเลี้ยวเข้าซอย: จุดเริ่มเลี้ยว + จุดสัมผัสสิ่งกีดขวางสูงระหว่างเลี้ยว
    turns = {}
    for row in NL:
        k, pY, cars = row[0], row[1], row[2]
        for car in cars:
            actor, dr, X, Y, w, l, turn, uid = car[:8]
            if turn and not actor:
                turns.setdefault(uid, []).append((X, Y))
    tb = []
    for uid, pts in turns.items():
        hit = [(round(x, 1), round(y, 1), h(x, y)) for x, y in pts if (h(x, y) or 0) > 0.3]
        tb.append({'uid': uid, 'start': [round(v, 1) for v in pts[0]], 'end': [round(v, 1) for v in pts[-1]], 'n': len(pts), 'highCells': hit[:5]})
    print('TURNS', f, json.dumps(tb))

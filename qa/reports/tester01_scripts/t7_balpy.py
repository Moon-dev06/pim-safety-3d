# รอบ 7: เทียบทรงตัว ก่อน (dev01_r2: K_FOLLOW 2.4, แรงล้ม 1.2+6·slow², ไม่มี self-right/foot-down) กับ ตอนนี้ (main.js บรรทัด 746-758)
# สูตรคัดจาก src/real/main.js + LeanInput (คีย์บอร์ด: กดค้างค่าเอียงเพิ่ม 2.2/วิ ปล่อยคืน 3.2/วิ) ; noise ใช้สูตรปัจจุบันทั้งสองแบบ (ไม่รู้ค่าเดิม)
import math, random, json, sys
DT = 1/60; MAXL = math.radians(34); FALL = math.radians(48)
def step(s, ver, lean, thr, brk):
    v = s['v']; a = -0.35 + (3.6*(1-v/(85/3.6)) if thr else 0) - (6.5 if brk else 0)
    s['v'] = v = max(0, min(85/3.6, v + a*DT))
    slow = min(1, max(0, 1 - v/6)); cmd = lean*MAXL
    s['noise'] += (random.random()-0.5)*2.2*DT - s['noise']*1.6*DT
    if ver == 'new':
        foot = v < 1.6 and (brk or v < 0.5); lam = 0.9 + 3.2*slow*slow; sr = 1.6*(1-slow*0.6) if abs(lean) < 0.12 else 0; K = 4.6
    else:
        foot = False; lam = 1.2 + 6*slow*slow; sr = 0; K = 2.4
    d = 5*(0-s['phi']) if foot else K*(cmd-s['phi']) + lam*math.sin(s['phi']) - sr*s['phi'] + s['noise']*(0.3+slow*0.5)
    s['phi'] += d*DT
    return abs(s['phi']) > FALL
def run(ver, kmh, secs, player, react=0.25, thr_hold=True, seed=0):
    random.seed(seed); s = {'v': kmh/3.6, 'phi': 0, 'noise': 0}; kl = 0; hist = []
    for k in range(int(secs/DT)):
        hist.append(s['phi'])
        target = 0
        if player == 'kbd':   # คนเล่นคีย์บอร์ด: เห็นมุมเอียงช้าไป react วิ ; เอียงเกิน 4° กดฝั่งตรงข้าม (ทิศเดียวกับที่เอียงเพื่อดึงกลับ = กดไปทางที่ล้ม แบบรถจริง) ; เกม: cmd ดึง phi เข้าหา cmd
            ph = hist[max(0, len(hist)-1-int(react/DT))]
            if ph > math.radians(4): target = -1
            elif ph < -math.radians(4): target = 1
        rate = 3.2 if target == 0 else 2.2
        kl += max(-rate*DT, min(rate*DT, target-kl))
        if thr_hold: s['v'] = kmh/3.6 + 0.006
        if step(s, ver, kl if player else 0, 0, 0): return k*DT
    return None
out = {}
for ver in ['old', 'new']:
    for player in [None, 'kbd']:
        for kmh in [3, 5, 8, 10, 15, 20, 40]:
            fails = [run(ver, kmh, 20, player, seed=i) for i in range(200)]
            nf = [f for f in fails if f is not None]
            out[f'{ver}|{player or "handsoff"}|{kmh}'] = {'fallRate': round(len(nf)/len(fails), 3), 'medianFallT': round(sorted(nf)[len(nf)//2], 2) if nf else None}
for k, v in out.items(): print('PY', k, json.dumps(v))

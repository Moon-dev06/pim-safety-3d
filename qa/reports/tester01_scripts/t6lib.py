# tester01 รอบ 6 (ฉาก v10): ใช้ t5lib เดิม แต่ภาพไป img/tester01_r6
#   + HMAP: แผนที่ความสูงสิ่งกีดขวางจากสามเหลี่ยมจริงของ level.glb (ไม่เดาพิกัด) ช่วง X -12..30, Y -15..55 ละเอียด 5 ซม.
#     เซลล์ที่มีสามเหลี่ยมของฉากสูง > 0.06 ม. และเริ่มต่ำกว่า 2.4 ม. (ไม่รวมพื้นสะพาน/หัวเสาบาน/แขนไฟ ที่อยู่เหนือรถ) = สิ่งกีดขวาง (คันหิน/เกาะ/ทางเท้า/เสา/ป้อม/พุ่มไม้)
#     + ระยะ (EDT) จากทุกเซลล์ถึงสิ่งกีดขวางที่ใกล้สุด 2 ชั้น: ต่ำ (0.06-0.7 ม. คันหิน/ทางเท้า) และสูง (>0.7 ม. เสา/ป้อม/พุ่ม)
#     __hobst(obj) = ระยะแนวราบที่ใกล้สุดของ vertex รถ ที่ "ต่ำกว่ายอด" สิ่งกีดขวางนั้น (0 = อยู่ในเซลล์สิ่งกีดขวาง = ทับ/ลอยผ่าน)
import os
os.environ['T01_SUB'] = ''
import t5lib, t01lib
t01lib.IMG = '/home/claude/pim-3d/qa/reports/img/tester01_r6'
os.makedirs(t01lib.IMG, exist_ok=True)
from t5lib import *

HMAP = r"""(() => { const g = __game; if (window.__HM) return window.__HM.info;
  const X0 = -12, Y0 = -15, R = 0.05, NX = 840, NY = 1400; const H = new Float32Array(NX * NY);
  const V = g.player.position.constructor; const meshes = []; g.scene.traverse(o => { if (o.isMesh && o.material && /^(BAKED_|SIGN_)/.test(o.material.name || '')) meshes.push(o); });
  let ntri = 0, nused = 0; const a = new V(), b = new V(), c = new V();
  const mark = (ax, ay, bx, by, cx, cy, h) => { const x0 = Math.max(0, Math.floor((Math.min(ax, bx, cx) - X0) / R) - 1), x1 = Math.min(NX - 1, Math.ceil((Math.max(ax, bx, cx) - X0) / R) + 1);
    const y0 = Math.max(0, Math.floor((Math.min(ay, by, cy) - Y0) / R) - 1), y1 = Math.min(NY - 1, Math.ceil((Math.max(ay, by, cy) - Y0) / R) + 1); if (x0 > x1 || y0 > y1) return;
    const seg = (px, py, qx, qy, rx, ry) => { const dx = rx - qx, dy = ry - qy; const L = dx * dx + dy * dy; let t = L > 0 ? ((px - qx) * dx + (py - qy) * dy) / L : 0; t = Math.max(0, Math.min(1, t)); return Math.hypot(px - qx - t * dx, py - qy - t * dy); };
    const area = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax);
    for (let j = y0; j <= y1; j++) for (let i = x0; i <= x1; i++) { const px = X0 + (i + 0.5) * R, py = Y0 + (j + 0.5) * R; let inside = false;
      if (Math.abs(area) > 1e-9) { const s1 = (bx - ax) * (py - ay) - (by - ay) * (px - ax), s2 = (cx - bx) * (py - by) - (cy - by) * (px - bx), s3 = (ax - cx) * (py - cy) - (ay - cy) * (px - cx); inside = (s1 >= 0 && s2 >= 0 && s3 >= 0) || (s1 <= 0 && s2 <= 0 && s3 <= 0); }
      if (!inside) { const d = Math.min(seg(px, py, ax, ay, bx, by), seg(px, py, bx, by, cx, cy), seg(px, py, cx, cy, ax, ay)); if (d > R * 0.5) continue; }
      const k = j * NX + i; if (h > H[k]) H[k] = h; } };
  for (const o of meshes) { o.updateMatrixWorld(true); const ge = o.geometry; const pa = ge.attributes.position; const idx = ge.index; const n = idx ? idx.count : pa.count;
    for (let t = 0; t < n; t += 3) { ntri++; const i0 = idx ? idx.getX(t) : t, i1 = idx ? idx.getX(t + 1) : t + 1, i2 = idx ? idx.getX(t + 2) : t + 2;
      a.fromBufferAttribute(pa, i0).applyMatrix4(o.matrixWorld); b.fromBufferAttribute(pa, i1).applyMatrix4(o.matrixWorld); c.fromBufferAttribute(pa, i2).applyMatrix4(o.matrixWorld);
      const zmax = Math.max(a.y, b.y, c.y), zmin = Math.min(a.y, b.y, c.y); if (zmax < 0.06 || zmin > 2.4) continue;
      const ax = a.x, ay = -a.z, bx = b.x, by = -b.z, cx = c.x, cy = -c.z; if (Math.max(ax, bx, cx) < X0 || Math.min(ax, bx, cx) > X0 + NX * R || Math.max(ay, by, cy) < Y0 || Math.min(ay, by, cy) > Y0 + NY * R) continue;
      nused++; mark(ax, ay, bx, by, cx, cy, Math.min(zmax, 6)); } }
  // EDT (Felzenszwalb) + ดัชนีเซลล์ใกล้สุด สำหรับ mask
  const edt = (mask) => { const BIG = 1e20, N = Math.max(NX, NY); const f = new Float64Array(N), d = new Float64Array(N), v = new Int32Array(N), z = new Float64Array(N + 1), ar = new Int32Array(N);
    const dt1 = (n) => { let k = 0; v[0] = 0; z[0] = -BIG; z[1] = BIG; for (let q = 1; q < n; q++) { let s = ((f[q] + q * q) - (f[v[k]] + v[k] * v[k])) / (2 * q - 2 * v[k]); while (s <= z[k]) { k--; s = ((f[q] + q * q) - (f[v[k]] + v[k] * v[k])) / (2 * q - 2 * v[k]); } k++; v[k] = q; z[k] = s; z[k + 1] = BIG; }
      k = 0; for (let q = 0; q < n; q++) { while (z[k + 1] < q) k++; d[q] = (q - v[k]) * (q - v[k]) + f[v[k]]; ar[q] = v[k]; } };
    const D = new Float64Array(NX * NY), RJ = new Int32Array(NX * NY), I = new Int32Array(NX * NY);
    for (let i = 0; i < NX; i++) { for (let j = 0; j < NY; j++) f[j] = mask[j * NX + i] ? 0 : BIG; dt1(NY); for (let j = 0; j < NY; j++) { D[j * NX + i] = d[j]; RJ[j * NX + i] = ar[j]; } }
    for (let j = 0; j < NY; j++) { for (let i = 0; i < NX; i++) f[i] = D[j * NX + i]; dt1(NX); for (let i = 0; i < NX; i++) { const si = ar[i]; const ok = d[i] < 1e19; D[j * NX + i] = ok ? Math.sqrt(d[i]) * R : 1e9; I[j * NX + i] = ok ? RJ[j * NX + si] * NX + si : -1; } }
    return {D, I}; };
  const mLow = new Uint8Array(NX * NY), mHigh = new Uint8Array(NX * NY); for (let k = 0; k < NX * NY; k++) { if (H[k] > 0.06 && H[k] <= 0.7) mLow[k] = 1; else if (H[k] > 0.7) mHigh[k] = 1; }
  const lo = edt(mLow), hi = edt(mHigh);
  const cell = (X, Y) => { const i = Math.floor((X - X0) / R), j = Math.floor((Y - Y0) / R); if (i < 0 || j < 0 || i >= NX || j >= NY) return -1; return j * NX + i; };
  const cxy = (k) => [+(X0 + (k % NX + 0.5) * R).toFixed(2), +(Y0 + (Math.floor(k / NX) + 0.5) * R).toFixed(2)];
  window.__HM = {X0, Y0, R, NX, NY, H, lo, hi, cell, cxy, info: {meshes: meshes.length, ntri, nused}};
  window.__hAt = (X, Y) => { const k = cell(X, Y); return k < 0 ? null : H[k]; };
  // ระยะของรถ obj ถึงสิ่งกีดขวาง: เฉพาะ vertex ที่ต่ำกว่ายอดสิ่งกีดขวางใกล้สุด - 0.02 ; คืน {low, lowAt, lowH, high, highAt, highH}
  window.__hobst = (obj, maxN) => { let bl = 1e9, bh = 1e9, al = null, ah = null, hl = null, hh = null, pl = null, ph = null;
    for (const v of window.__verts(obj, maxN || 4000)) { const X = v.x, Y = -v.z, Z = v.y; const k = cell(X, Y); if (k < 0) continue;
      let ki = lo.I[k]; if (ki >= 0) { const d = lo.D[k]; if (d < bl && Z < H[ki] - 0.02) { bl = d; al = ki; hl = H[ki]; pl = [+X.toFixed(2), +Y.toFixed(2), +Z.toFixed(2)]; } }
      ki = hi.I[k]; if (ki >= 0 && Z < 2.4) { const d = hi.D[k]; if (d < bh && Z < H[ki] - 0.02) { bh = d; ah = ki; hh = H[ki]; ph = [+X.toFixed(2), +Y.toFixed(2), +Z.toFixed(2)]; } } }
    return {low: bl > 1e8 ? null : +bl.toFixed(3), lowAt: al === null ? null : cxy(al), lowH: hl === null ? null : +hl.toFixed(2), lowV: pl, high: bh > 1e8 ? null : +bh.toFixed(3), highAt: ah === null ? null : cxy(ah), highH: hh === null ? null : +hh.toFixed(2), highV: ph}; };
  return window.__HM.info; })()"""

# ภาพแผนที่ความสูง (ช่วงหนึ่ง) เป็น RGBA ส่งกลับเป็นอาร์เรย์ (ใช้ดูด้วยตาว่าแผนที่ตรงฉาก)
HMIMG = r"""(([x0, x1, y0, y1]) => { const M = window.__HM; const i0 = Math.floor((x0 - M.X0) / M.R), i1 = Math.floor((x1 - M.X0) / M.R), j0 = Math.floor((y0 - M.Y0) / M.R), j1 = Math.floor((y1 - M.Y0) / M.R);
  const w = i1 - i0, h = j1 - j0; const out = new Array(w * h); for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) out[(h - 1 - j) * w + i] = +M.H[(j0 + j) * M.NX + (i0 + i)].toFixed(2); return {w, h, d: out}; })"""

def save_hm_png(r, path, marks=()):
    from PIL import Image, ImageDraw
    w, h, d = r['w'], r['h'], r['d']
    im = Image.new('RGB', (w, h))
    px = im.load()
    for j in range(h):
        for i in range(w):
            z = d[j * w + i]
            if z <= 0.06: c = (40, 40, 40)
            elif z <= 0.3: c = (90, 160, 90)
            elif z <= 0.45: c = (230, 200, 60)
            elif z <= 0.7: c = (230, 120, 40)
            elif z <= 3.0: c = (60, 120, 230)
            else: c = (230, 40, 200)
            px[i, j] = c
    im.save(path)
    return path

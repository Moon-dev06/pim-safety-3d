# รอบ 6: สร้างแผนที่ความสูงจากฉาก v10 จริง แล้วพิมพ์/วาดบริเวณช่องกลับรถ + ตอม่อ + ป้อม (ตรวจพิกัดตาม dev02_r5)
from t6lib import *
async def go(p):
    t = await T(p, 'startY=-30').open()
    await t.ev(VGEOM)
    import time; t0 = time.time(); info = await t.ev(HMAP); print('HMAP', J(info), round(time.time() - t0, 1), 's', flush=True)
    r = await t.ev(HMIMG, [-12, 30, -15, 55]); save_hm_png(r, t01lib.IMG + '/HM_full.png')
    r = await t.ev(HMIMG, [2, 17, 0, 52]); save_hm_png(r, t01lib.IMG + '/HM_uturn.png')
    # โปรไฟล์ความสูงตามแนว X ที่ Y ต่างๆ และตามแนว Y ที่ X 4.6 (คันหิน MED_L) / 13.9
    for Y in [5, 9.6, 11.0, 11.8, 12.2, 20, 30.8, 31.2, 35, 40]:
        row = await t.ev("((Y)=>{const o=[]; for(let X=2;X<=16;X+=0.1){ const h=__hAt(X,Y); o.push(h); } let segs=[], cur=null; for(let i=0;i<o.length;i++){ const X=+(2+i*0.1).toFixed(1); const h=+o[i].toFixed(2); const on=h>0.06; if(on&&!cur) cur=[X,X,h]; else if(on&&cur){cur[1]=X; cur[2]=Math.max(cur[2],h);} else if(!on&&cur){segs.push(cur);cur=null;} } if(cur) segs.push(cur); return segs;})", Y)
        print('ROW Y', Y, J(row), flush=True)
    for X in [4.55, 4.65, 4.8, 9.2, 13.85]:
        col = await t.ev("((X)=>{const o=[]; for(let Y=-10;Y<=52;Y+=0.1){ o.push(__hAt(X,Y)); } let segs=[], cur=null; for(let i=0;i<o.length;i++){ const Y=+(-10+i*0.1).toFixed(1); const h=+o[i].toFixed(2); const on=h>0.06; if(on&&!cur) cur=[Y,Y,h]; else if(on&&cur){cur[1]=Y; cur[2]=Math.max(cur[2],h);} else if(!on&&cur){segs.push(cur);cur=null;} } if(cur) segs.push(cur); return segs;})", X)
        print('COL X', X, J(col), flush=True)
    # เซลล์สูง > 3 ม. (เสา) บริเวณ X 3..16, Y -10..52: กรอบของแต่ละก้อน
    blobs = await t.ev(r"""(() => { const M = window.__HM; const seen = new Uint8Array(M.NX * M.NY); const out = [];
      for (let k = 0; k < M.NX * M.NY; k++) { if (seen[k] || M.H[k] < 2.0) continue; const st = [k]; seen[k] = 1; let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9, n = 0, hm = 0;
        while (st.length) { const q = st.pop(); n++; const [x, y] = M.cxy(q); x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); hm = Math.max(hm, M.H[q]); const i = q % M.NX, j = Math.floor(q / M.NX);
          for (const [di, dj] of [[1,0],[-1,0],[0,1],[0,-1]]) { const ii = i + di, jj = j + dj; if (ii < 0 || jj < 0 || ii >= M.NX || jj >= M.NY) continue; const qq = jj * M.NX + ii; if (!seen[qq] && M.H[qq] >= 2.0) { seen[qq] = 1; st.push(qq); } } }
        if (x1 > -12 && n > 3) out.push({x: [+x0.toFixed(2), +x1.toFixed(2)], y: [+y0.toFixed(2), +y1.toFixed(2)], n, hmax: +hm.toFixed(2)}); }
      return out.filter(b => b.x[1] > -9 && b.x[0] < 28); })()""")
    for b in blobs: print('TALL', J(b), flush=True)
    await t.close()
run(go)

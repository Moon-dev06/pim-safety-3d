# B/C: เกิดการชนจริงไหม — กวาดหลายตำแหน่งหยุด (จำลองเหตุการณ์จนจบโดยไม่เรนเดอร์) + ถ่ายภาพระหว่างเล่น B และ C
import json
from t1lib2 import *

SWEEP = r"""(() => { const g = __game; const out = []; const warns = []; const ow = console.warn; console.warn = (...a) => { warns.push(a.join(' ')); ow(...a); };
  const s0 = {...g.stopPos};
  for (const X of [0.5, 1.5, 2.6, 3.5]) for (const Y of [-7.5, -6.5, -5]) for (const kind of ['A', 'B', 'C']) {
    g.stopPos = {X, Y}; g.pos = {X, Y}; g.resetToChoice(); const w0 = warns.length;
    const an = g.buildAnim(kind); let k = 0; let minGap = 1e9; const other = an.hit.other.obj;
    for (; k < 60 * 16 && !an.done; k++) { an.update(1/60); if (k % 6 === 0) minGap = Math.min(minGap, window.__gap2(g.player, other)); }
    out.push({X, Y, kind, hitT: an.hitT === null ? null : +an.hitT.toFixed(2), otherDelay: +an.hit.other.o.delay.toFixed(2), minGap: +minGap.toFixed(2), warn: warns.length > w0});
  }
  g.stopPos = s0; g.pos = {...s0}; g.resetToChoice(); console.warn = ow; return out; })()"""

PLAYTO = r"""((T) => { const g = __game; while (g.state === 'anim' && g.anim.t < T) window.__upd(1/60); for (let i = 0; i < 90; i++) g.updateCamera(1/60);
  const A = g.anim; return A ? {t: +A.t.toFixed(2), hitT: A.hitT, gap: A.hit ? +window.__gap2(g.player, A.hit.other.obj).toFixed(2) : null, state: g.state} : g.state; })"""

async def go(p):
    t = await T(p, 'startY=-30').open()
    await t.ev(GEOM)
    await to_choose(t)
    for kind in ['B', 'C']:
        await t.pg.wait_for_function("__game.state==='choose'", timeout=15000)
        await t.ev(f"__game.onChoose('{kind}')")
        await t.pg.wait_for_function("__game.state==='anim'", timeout=10000)
        for T_ in [2, 4, 6, 8, 10, 11.9]:
            r = await t.ev(PLAYTO, T_)
            print(kind, T_, r, flush=True)
            if T_ in (4, 8, 11.9): await t.shot(f'BC_{kind}_t{T_}', 500)
            if not isinstance(r, dict) or r.get('state') != 'anim': break
        await t.ev("(()=>{const g=__game; let k=0; while(g.state==='anim' && k++<2000) window.__upd(1/60);})()")
        await t.pg.wait_for_function("document.querySelector('#modal .btn')", timeout=10000)
        await t.ev("document.querySelector('#modal .btn').click()")
    # A ถูก -> การ์ด -> ปลอดภัย: หาเฟรมที่รถเก๋ง A กับมอเตอร์ไซค์ B ซ้อนกัน
    await t.pg.wait_for_function("__game.state==='choose'", timeout=15000)
    await t.ev("__game.onChoose('A')")
    await t.pg.wait_for_function("__game.state==='anim'", timeout=10000)
    await t.ev("(()=>{const g=__game; while(g.state==='anim') window.__upd(1/60);})()")
    await t.pg.wait_for_function("!document.getElementById('lesson').hidden", timeout=15000)
    await t.ev("document.querySelector('#lesson .next').click()")
    await t.pg.wait_for_function("__game.state==='anim' && __game.animKind==='safe'", timeout=10000)
    ov = await t.ev(r"""(()=>{const g=__game; const A=g.actors.carLeft, B=g.actors.motoLeft; const rows=[]; let worst={gap:9};
      while(g.state==='anim'){ window.__upd(1/60); const gp=window.__gap2(A,B); if(gp<0.2) rows.push([+g.anim.t.toFixed(2), +gp.toFixed(3), [+A.position.x.toFixed(2),+A.position.z.toFixed(2),+(A.rotation.y*57.3).toFixed(0)], [+B.position.x.toFixed(2),+B.position.z.toFixed(2),+(B.rotation.y*57.3).toFixed(0)]]);
        if(gp<worst.gap){worst={gap:+gp.toFixed(3), t:+g.anim.t.toFixed(2)};} if(worst.gap<-0.25 && g.anim.t>worst.t+0.05) break; }
      for(let i=0;i<120;i++) g.updateCamera(1/60); return {worst, rows:rows.slice(0,40), state:g.state};})()""")
    print('SAFE A-B overlap', json.dumps(ov), flush=True)
    await t.shot('BC_safe_overlap', 500)
    await t.ev("(()=>{const g=__game; g.camMode='free'; const A=g.actors.carLeft.position, B=g.actors.motoLeft.position; const m=A.clone().add(B).multiplyScalar(0.5); g.camera.position.set(m.x-4, 3.2, m.z+5); g.camera.lookAt(m.x, 0.6, m.z);})()")
    await t.shot('BC_safe_overlap_close', 500)
    print('CONSOLE', [c for c in t.cons if 'GPU stall' not in c], '\nERRS', t.errs, flush=True)
    await t.close()

run(go)

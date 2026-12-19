# รอบ 2: กวาด 12 ตำแหน่งหยุด x A/B/C/safe : เวลาชน, ระยะก่อนชน, ซ้อนหลังชน, ระยะทุกคู่ในฉากปลอดภัย, คำเตือน console
import json
from t2lib import *

SWEEP = r"""(() => { const g = __game; const out = []; const warns = []; const ow = console.warn; console.warn = (...a) => { warns.push(a.join(' ')); ow(...a); };
  const s0 = {...g.stopPos}; const P = g.player;
  const name = (o) => o === P ? 'player' : (Object.entries(g.actors).find(([k, v]) => v === o) || ['?'])[0];
  for (const X of [0.5, 1.5, 2.6, 3.5]) for (const Y of [-7.5, -6.5, -5]) for (const kind of ['A', 'B', 'C', 'safe']) {
    g.stopPos = {X, Y}; g.pos = {X, Y}; g.resetToChoice(); const w0 = warns.length;
    const an = g.buildAnim(kind); let k = 0; const other = an.hit ? an.hit.other.obj : null;
    let pre = 1e9, post = 1e9, pairMin = {}; let capT = []; let lastCap = '';
    const ms = an.movers.map(m => m.obj);
    for (; k < 60 * 20 && !an.done; k++) { an.update(1/60);
      const c = document.getElementById('caption'); const ct = c && !c.hidden ? c.innerText : ''; if (ct !== lastCap) { capT.push([+an.t.toFixed(2), ct.slice(0, 30)]); lastCap = ct; }
      if (k % 3 === 0) {
        if (other) { const gp = window.__gap2(P, other); if (an.hitT === null) pre = Math.min(pre, gp); else post = Math.min(post, gp); }
        for (let i = 0; i < ms.length; i++) for (let j = i + 1; j < ms.length; j++) { if (other && ((ms[i] === P && ms[j] === other) || (ms[j] === P && ms[i] === other))) continue;
          const key = name(ms[i]) + '-' + name(ms[j]); const gg = window.__gap2(ms[i], ms[j]); pairMin[key] = Math.min(pairMin[key] ?? 1e9, +gg.toFixed(3)); }
      } }
    const pm = Math.min(...Object.values(pairMin));
    out.push({X, Y, kind, hitT: an.hitT === null ? null : +an.hitT.toFixed(2), dur: +an.t.toFixed(2), pre: other ? +pre.toFixed(3) : null, post: post < 1e8 ? +post.toFixed(3) : null,
      otherPairsMin: +pm.toFixed(3), worstPair: Object.entries(pairMin).sort((a,b)=>a[1]-b[1])[0], caps: capT, warn: warns.slice(w0)});
  }
  g.stopPos = s0; g.pos = {...s0}; g.resetToChoice(); console.warn = ow; return out; })()"""

async def go(p):
    t = await T(p, 'startY=-30').open()
    print('load s', round(t.loadT, 1), flush=True)
    await t.ev(GEOM)
    await to_choose(t)
    res = await t.ev(SWEEP)
    for r in res: print('SW', json.dumps(r, ensure_ascii=False), flush=True)
    for kind in 'ABC':
        rr = [r for r in res if r['kind'] == kind]
        hits = [r['hitT'] for r in rr if r['hitT'] is not None]
        print('SUM', kind, 'hits', len(hits), '/12', 'hitT range', (min(hits), max(hits)) if hits else None,
              'pre-hit min gap', min(r['pre'] for r in rr), 'post-hit min', min((r['post'] for r in rr if r['post'] is not None), default=None),
              'other pairs min', min(r['otherPairsMin'] for r in rr), 'warns', sum(len(r['warn']) for r in rr), flush=True)
    rs = [r for r in res if r['kind'] == 'safe']
    print('SUM safe all-pairs min', min(r['otherPairsMin'] for r in rs), [ (r['X'], r['Y'], r['worstPair']) for r in rs], flush=True)
    print('ERRS', t.errs, '\nCONSOLE', [c for c in t.cons if 'GPU stall' not in c], flush=True)
    await t.close()

run(go)

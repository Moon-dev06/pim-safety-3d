# เลือก B (ผิด) -> C (ผิด) -> A (ถูก) -> การ์ดความรู้ -> ปลอดภัย -> จบด่าน ; วัดการชนจริง/ทะลุ/ลอย ทุกเฟรม
import json, sys
from t1lib2 import *

ANIM_PROBE = r"""(([n, every]) => { const g = __game; const A = g.anim; const P = g.player;
  const name = (o) => o === P ? 'player' : (Object.entries(g.actors).find(([k, v]) => v === o) || ['?'])[0];
  const other = A.hit ? A.hit.other.obj : null; const rows = [];
  for (let k = 0; k < n && g.state === 'anim'; k++) {
    const hadHit = A.hitT !== null; window.__upd(1/60);
    if (k % every === 0 || (!hadHit && A.hitT !== null)) {
      const r = {t: +A.t.toFixed(2), hit: A.hitT !== null};
      if (other) r.gap = +window.__gap2(P, other).toFixed(3);
      const ms = A.movers.map(m => m.obj); r.minY = {}; for (const o of ms) r.minY[name(o)] = +window.__minY(o).toFixed(3);
      r.pairs = {}; for (let i = 0; i < ms.length; i++) for (let j = i + 1; j < ms.length; j++) { if (other && ((ms[i] === P && ms[j] === other) || (ms[j] === P && ms[i] === other))) continue;
        const gg = window.__gap2(ms[i], ms[j]); if (gg < 0.3) r.pairs[name(ms[i]) + '-' + name(ms[j])] = +gg.toFixed(3); }
      r.pos = {}; for (const o of ms) r.pos[name(o)] = [+o.position.x.toFixed(2), +o.position.z.toFixed(2), +(o.rotation.y*57.3).toFixed(0)];
      rows.push(r);
      if (!hadHit && A.hitT !== null) break; // หยุดที่เฟรมชนเพื่อถ่ายภาพ
    }
  }
  g.updateCamera(1/60);
  return {state: g.state, t: +(A.t).toFixed(2), hitT: A.hitT, rows}; })"""

def summarize(tag, rows):
    pre = [r['gap'] for r in rows if 'gap' in r and not r['hit']]
    post = [r['gap'] for r in rows if 'gap' in r and r['hit']]
    miny = {}
    for r in rows:
        for k, v in r['minY'].items():
            a = miny.setdefault(k, [9, -9]); a[0] = min(a[0], v); a[1] = max(a[1], v)
    pairs = {}
    for r in rows:
        for k, v in r['pairs'].items(): pairs[k] = min(pairs.get(k, 9), v)
    s = {'tag': tag, 'gap_before_hit_min': min(pre) if pre else None, 'gap_at_hit': post[0] if post else None,
         'max_penetration_after_hit': min(post) if post else None, 'minY_range': miny, 'other_pairs_close(<0.3m)': pairs}
    print('SUMMARY', json.dumps(s, ensure_ascii=False), flush=True)
    return s

async def play(t, key, tag):
    u = await t.ui()
    spots = [h for h in u['hotspots'] if h['k'] == key and h['vis']]
    print(tag, 'hotspots', [(h['k'], h['cls'], h['vis']) for h in u['hotspots']], flush=True)
    h = spots[0]
    await t.pg.mouse.click(h['r'][0] + h['r'][2] / 2, h['r'][1] + h['r'][3] / 2)
    await t.pg.wait_for_function("__game.state==='anim'", timeout=10000)
    ids = await t.ev("""(()=>{const g=__game; return g.anim.movers.map(m=>({uuid:m.obj.uuid, key:(Object.entries(g.actors).find(([k,v])=>v===m.obj)||['player'])[0], meshes:(()=>{let n=[];m.obj.traverse(o=>{if(o.isMesh&&n.length<4)n.push(o.name)});return n})(), size:m.obj.userData.size, delay:+m.o.delay.toFixed(2)}))})()""")
    print(tag, 'movers', json.dumps(ids, ensure_ascii=False), flush=True)
    rows = []
    r = await t.ev(ANIM_PROBE, [60 * 14, 6]); rows += r['rows']
    print(tag, 'first stop', r['state'], r['t'], r['hitT'], rows[-1] if rows else None, flush=True)
    await t.shot(f'{tag}_hit', 400)
    r = await t.ev(ANIM_PROBE, [30, 3]); rows += r['rows']
    await t.shot(f'{tag}_hit+0.5s', 300)
    cap = (await t.ui())['caption']
    r = await t.ev(ANIM_PROBE, [60 * 14, 6]); rows += r['rows']
    print(tag, 'end', r['state'], r['t'], 'caption', cap, flush=True)
    summarize(tag, rows)
    return rows

async def go(p):
    t = await T(p, 'startY=-30').open()
    await t.ev(GEOM)
    await t.start()
    await t.ev(FREEZE)
    # ระหว่างขับ: รถในเหตุการณ์ออกมาวิ่งด้วยกันไหม (uuid)
    r = await t.ev(STEP, [30, None, None])
    drv = await t.ev("""(()=>__game.npcs.filter(n=>n.actor).map(n=>({actor:n.actor, uuid:n.obj.uuid, X:+n.X.toFixed(1), Y:+n.Y.toFixed(1)})))()""")
    print('drive actors', drv, r, flush=True)
    await t.shot('R0_drive_actors', 600)
    r = await t.ev(STEP, [60 * 30, "(g)=>{ g.input.btn.brake = g.pos.Y>-12?1:0; }", ['question']])
    print('stopped', r, flush=True)
    await t.pg.wait_for_function("__game.state==='choose'", timeout=20000)
    await t.shot('R1_choose', 300)
    allrows = {}
    for key in ['B', 'C', 'A']:
        allrows[key] = await play(t, key, f'R_{key}')
        await t.pg.wait_for_timeout(700)
        st = await t.ev("__game.state")
        if key != 'A':
            u = await t.ui(); print(key, 'popup', json.dumps(u['modal'], ensure_ascii=False), 'hearts', await t.ev("__game.hearts"), flush=True)
            await t.shot(f'R_{key}_popup', 300)
            await t.ev("document.querySelector('#modal .btn').click()")
            await t.pg.wait_for_timeout(500)
            u = await t.ui(); print(key, 'after popup', u['state'], [(h['k'], h['cls'], h['vis']) for h in u['hotspots']], 'timer', u['timer'], 'timerLeft', await t.ev("__game.timerLeft.toFixed(2)"), flush=True)
            await t.shot(f'R_{key}_after_popup', 300)
        else:
            await t.pg.wait_for_timeout(1200)
            u = await t.ui(); print('lesson', json.dumps(u['lesson'], ensure_ascii=False), flush=True)
            await t.shot('R_A_lesson', 800)
    await t.ev("document.querySelector('#lesson .next').click()")
    await t.pg.wait_for_timeout(300)
    print('safe start', await t.ev("__game.state+' '+__game.animKind"), flush=True)
    rows = []
    for i in range(4):
        r = await t.ev(ANIM_PROBE, [60 * 4, 6]); rows += r['rows']
        await t.shot(f'R_safe_{i}', 300)
        print('safe', i, r['state'], r['t'], (await t.ui())['caption'], flush=True)
        if r['state'] != 'anim': break
    summarize('safe', rows)
    await t.pg.wait_for_timeout(800)
    u = await t.ui(); print('complete', json.dumps(u['modal'], ensure_ascii=False), flush=True)
    await t.shot('R_complete', 300)
    json.dump(allrows, open('/tmp/t01_replay_rows.json', 'w'))
    print('ERRS', t.errs, '\nCONSOLE', t.cons, flush=True)
    await t.close()

run(go)

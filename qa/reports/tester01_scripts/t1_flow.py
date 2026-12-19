# วงจรเกมครบ: หน้าเริ่ม → หัวข้อ → ขับ → หยุดก่อนเส้น → คำถาม → เลือก A (ถูก) → เหตุการณ์ → การ์ดความรู้ → ปลอดภัย → จบด่าน
import json, sys
from t01lib import *

async def go(p):
    t = await T(p, 'startY=-30').open()
    print('load s', round(t.loadT, 1), flush=True)
    await t.shot('01_intro', 300)
    await t.start(wait_drive=False)
    await t.pg.wait_for_timeout(400)
    print('topic', json.dumps(await t.ui(), ensure_ascii=False)[:400], flush=True)
    await t.shot('02_topic', 200)
    await t.pg.wait_for_function("__game.state==='drive'", timeout=30000)
    await t.shot('03_drive_start', 600)
    print('drive ui', json.dumps(await t.ui(), ensure_ascii=False)[:600], flush=True)
    r = await stop_before_line(t, -12)
    print('stop', r, flush=True)
    if r['state'] == 'creep':
        r = await t.sim("(g)=>{}", 600, ['question'])
        print('after creep', r, flush=True)
    await t.shot('04_question', 300)
    print('q ui', json.dumps(await t.ui(), ensure_ascii=False)[:500], flush=True)
    await t.pg.wait_for_function("__game.state==='choose'", timeout=15000)
    await t.shot('05_choose', 300)
    u = await t.ui(); print('choose ui', json.dumps(u, ensure_ascii=False), flush=True)
    # คลิก A ด้วยเมาส์จริงบน hotspot
    a = [h for h in u['hotspots'] if h['k'] == 'A'][0]
    await t.pg.mouse.click(a['r'][0] + a['r'][2] / 2, a['r'][1] + a['r'][3] / 2)
    await t.pg.wait_for_function("__game.state==='anim'", timeout=10000)
    print('anim started', flush=True)
    for i in range(7):
        r = await t.sim("(g)=>{ g.updateCamera(1/60); }", 90, ['modal'])
        await t.shot(f'06_animA_{i}', 900)
        print('animA', i, r['state'], await t.ev("__game.anim? (__game.anim.t.toFixed(2)+' hitT='+__game.anim.hitT):''"), (await t.ui())['caption'], flush=True)
        if r['state'] != 'anim':
            break
    await t.pg.wait_for_timeout(1500)
    u = await t.ui(); print('lesson ui', json.dumps(u['lesson'], ensure_ascii=False), flush=True)
    await t.shot('07_lesson', 1500)
    await t.ev("document.querySelector('#lesson .next').click()")
    await t.pg.wait_for_timeout(300)
    print('after lesson', await t.ev("__game.state+' '+__game.animKind"), flush=True)
    for i in range(6):
        r = await t.sim("(g)=>{ g.updateCamera(1/60); }", 180, ['modal'])
        await t.shot(f'08_safe_{i}', 900)
        print('safe', i, r['state'], (await t.ui())['caption'], flush=True)
        if r['state'] != 'anim':
            break
    await t.pg.wait_for_timeout(800)
    u = await t.ui(); print('complete', json.dumps(u['modal'], ensure_ascii=False), flush=True)
    await t.shot('09_complete', 500)
    await t.ev("document.querySelector('#modal .btn').click()")
    await t.pg.wait_for_timeout(500)
    print('after complete', await t.ev("__game.state"), flush=True)
    print('ERRS', t.errs, '\nCONSOLE', t.cons, flush=True)
    await t.close()

run(go)

# เลยเส้นแบบเวลาจริง (ไม่ freeze): กด ↑ ค้างจนเลยเส้น แล้วดูว่าเข้าหน้าเลือกได้ไหม
import json, time
from t2lib import *
async def go(p):
    t = await T(p, 'startY=-30').open()
    await t.start()
    await t.pg.keyboard.down('ArrowUp')
    t0 = time.time(); seen = []
    while time.time() - t0 < 90:
        s = await t.ev("[__game.state, +__game.pos.Y.toFixed(2), +(__game.v*3.6).toFixed(1), __game.passedLine]")
        if not seen or seen[-1][1] != s[0]: seen.append((round(time.time() - t0, 1), s[0], s[1], s[2]))
        if s[0] != 'drive': await t.pg.keyboard.up('ArrowUp')
        if s[0] == 'choose': break
        await t.pg.wait_for_timeout(250)
    print("RT states", seen, "final", await t.ev("[__game.state, +__game.pos.Y.toFixed(2), +(__game.v*3.6).toFixed(1), __game.levelTime.toFixed(1)]"), flush=True)
    await t.shot('BK_rt_final', 300)
    print('ERRS', t.errs, 'CONSOLE', [c for c in t.cons if 'GPU stall' not in c])
    await t.close()
run(go)

# tester03 r4 — หน้าโหลด/ไตเติล(intro)/กระดานหัวข้อ (topic 2.6 วิ) ที่ W H ; HOLD ต้องมี 2600
from t03lib import *
W, H = int(sys.argv[1]), int(sys.argv[2]); MOB = W < 1000
D = f"{IMG}/ui_{W}"
async def go(p):
    t = T(p, vw=W, vh=H, mobile=MOB)
    await t.open(start=False); await t.pg.wait_for_timeout(2500)
    os.makedirs(D, exist_ok=True)
    await t.pg.screenshot(path=f'{D}/t0_title.png')
    await t.ev("document.querySelector('#intro .hit').click()"); await t.pg.wait_for_timeout(1500)
    await t.pg.screenshot(path=f'{D}/t1_topic_board.png'); print(await t.ev("__game.state"), flush=True)
    await t.ev("window.__release && window.__release(2600)"); await t.pg.wait_for_timeout(2500)
    await t.pg.screenshot(path=f'{D}/t2_drive_first.png'); print(await t.ev("__game.state"))
    print('errs', t.errs[:5], [c for c in t.cons if 'GL Driver' not in c][:8]); await t.close()
run(go)

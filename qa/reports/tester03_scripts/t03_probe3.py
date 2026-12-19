from t03lib import *
async def go(p):
    t=T(p); await t.open(); await t.ev(NOLOOP); await t.pg.wait_for_timeout(3000)
    t0=time.time(); await gshot(t, IMG+'/probe/p3.jpg', jpeg=True); print('jpeg shot', time.time()-t0)
    t0=time.time(); await gshot(t, IMG+'/probe/p3.png'); print('png shot', time.time()-t0)
    t0=time.time(); await grab(t, IMG+'/probe/p3_chase.jpg', (-5.2,2.5,170+6.2),(-1.6,0.9,170)); print('grab', time.time()-t0)
    print(t.errs); await t.close()
run(go)

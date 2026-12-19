import sys; sys.path.insert(0,'/home/claude/pim-3d/qa/reports/tester03_scripts/zf'); sys.path.insert(0,'.')
from ztie6 import *
O='/home/claude/pim-3d/qa/reports/img/tester03_r6/dbg'
async def go(p):
    t = await opengame(p)
    v={'mode':'pov','X':-1.6,'Y':-150,'vmcam':{'p':[0,1.43,0.238],'l':[0,1.1,-0.6],'fov':90}}
    for i in range(3):
        r = await t.ev("([v,w])=>window.__tieView(v,w)", [v, True]); print(i, r['cnt'], r['ms'], flush=True)
    a = await t.ev("""(()=>{const g=__game;const T=window.__THREE; window.__setDF(T.LessDepth); g.mirrorFrame=0; g.render(); const u=g.renderer.domElement.toDataURL('image/jpeg',0.9); window.__setDF(T.LessEqualDepth); return u;})()""")
    save_url(a, O+'/less.jpg')
    b = await t.ev("""(()=>{const g=__game; g.mirrorFrame=0; g.render(); return g.renderer.domElement.toDataURL('image/jpeg',0.9);})()""")
    save_url(b, O+'/lequal.jpg')
    await t.close()
run(go)

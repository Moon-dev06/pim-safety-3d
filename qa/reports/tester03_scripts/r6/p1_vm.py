import sys; sys.path.insert(0,'/home/claude/pim-3d/qa/reports/tester03_scripts/zf')
from ztie import *
async def go(p):
    t = await opengame(p)
    r = await t.ev("""(()=>{const g=__game; const T=window.__THREE; g.vmScene.updateMatrixWorld(true); const o={vmView:g.vmView, cam:[g.vmCam.position.toArray(), g.vmCam.rotation.toArray()]}; o.m=[];
     g.vmScene.traverse(x=>{ if(x.isMesh){ const b=new T.Box3().setFromObject(x); const mt=x.material; o.m.push([x.name||('('+(x.parent&&x.parent.name)+')'), x.type, mt.name||mt.type, x.visible, b.min.toArray().map(v=>+v.toFixed(3)), b.max.toArray().map(v=>+v.toFixed(3)), mt.polygonOffset, mt.depthWrite, mt.transparent, x.renderOrder, mt.side]); }});
     const pm=[]; g.player.updateMatrixWorld(true); g.player.traverse(x=>{ if(x.isMesh){ const b=new T.Box3().setFromObject(x); const mt=x.material; pm.push([x.name||('('+(x.parent&&x.parent.name)+')'), mt.name||mt.type, x.visible, b.min.toArray().map(v=>+v.toFixed(3)), b.max.toArray().map(v=>+v.toFixed(3)), mt.polygonOffset, mt.transparent, mt.side]); }}); o.pm=pm; o.ppos=g.player.position.toArray(); return o;})()""")
    print(json.dumps(r, ensure_ascii=False, indent=0))
    await t.close()
run(go)

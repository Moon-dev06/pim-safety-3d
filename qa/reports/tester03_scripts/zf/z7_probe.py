from ztie import *
async def go(p):
    t = await opengame(p, 640, 360)
    r = await t.ev("""(()=>{const g=__game; const out={}; for (const [k,a] of Object.entries(g.actors)) out[k]={vis:a.visible, p:[+a.position.x.toFixed(2),+a.position.y.toFixed(2),+a.position.z.toFixed(2)], par: a.parent? (a.parent.type):null};
      out.npcs=(g.npcs||[]).map(n=>({vis:n.obj.visible,p:[+n.obj.position.x.toFixed(1),+n.obj.position.z.toFixed(1)], kind:n.obj.userData.kind||n.obj.name}));
      const blobs=[]; g.scene.traverse(o=>{ if(o.name==='blob'){ const v=new o.position.constructor(); o.getWorldPosition(v); blobs.push([+v.x.toFixed(1),+v.y.toFixed(3),+v.z.toFixed(1), o.parent && o.parent.name]); }}); out.blobs=blobs;
      const sm=[]; g.scene.traverse(o=>{ if(o.material && o.material.isShadowMaterial){ const v=new o.position.constructor(); o.getWorldPosition(v); sm.push([o.name, +v.y.toFixed(4), o.geometry.type, o.geometry.parameters]); }}); out.shadowPlanes=sm;
      return out; })()""")
    print(json.dumps(r, ensure_ascii=False, indent=0))
    await t.close()
run(go)

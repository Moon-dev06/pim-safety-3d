import sys; sys.path.insert(0,'/home/claude/pim-3d/qa/reports/tester03_scripts/zf')
from ztie import *
async def go(p):
    t = await opengame(p)
    r = await t.ev("""(()=>{const g=__game; const o={}; o.keys=Object.keys(g).filter(k=>typeof g[k]!=='function').slice(0,200);
     o.fns=Object.getOwnPropertyNames(Object.getPrototypeOf(g)); 
     const cnt={}; g.scene.traverse(x=>{ if(x.isSprite){cnt.sprite=(cnt.sprite||0)+1;} if(x.isMesh) cnt.mesh=(cnt.mesh||0)+1;});
     o.cnt=cnt; o.vm=[]; g.vmScene.traverse(x=>{ if(x.isMesh||x.isSkinnedMesh) o.vm.push([x.name,x.type, (x.material&&x.material.name)||'', x.visible]);});
     o.player=[]; g.player.traverse(x=>{ if(x.isMesh) o.player.push([x.name,x.type,(x.material&&x.material.name)||'',x.visible]);});
     const sp=[]; g.scene.traverse(x=>{ if(x.isSprite && sp.length<8) sp.push([x.name, x.position.toArray().map(v=>+v.toFixed(2)), x.scale.x.toFixed(2), x.material.opacity, x.material.depthTest, x.material.depthWrite, x.material.blending, x.renderOrder, x.parent&&x.parent.name]);});
     o.sp=sp; o.cam=[g.camera.near,g.camera.far]; o.camMode=g.camMode; o.vmCam=[g.vmCam.near,g.vmCam.far,g.vmCam.fov]; o.rear=g.rearCam?[g.rearCam.near,g.rearCam.far,g.rearCam.fov]:null; return o;})()""")
    print(json.dumps(r, ensure_ascii=False)[:8000])
    print(t.errs[:5], [c for c in t.cons if 'error' in c][:5])
    await t.close()
run(go)

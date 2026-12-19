from t03lib import *
JS = r"""(() => { const g = __game; const T = window.__THREE; const out = {}; g.vmRig.updateMatrixWorld(true);
 const inv = new T.Matrix4().copy(g.vmRig.matrixWorld).invert(); const v = new T.Vector3();
 g.vmModel.traverse(o => { if (!o.isMesh || !o.visible) return; const m = new T.Matrix4().multiplyMatrices(inv, o.matrixWorld); const p = o.geometry.attributes.position;
   for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i).applyMatrix4(m); if (v.x < -0.2 || v.x > 0.25 || v.y < 0.6 || v.y > 1.0 || v.z < -0.65 || v.z > -0.15) continue;
     const k = o.material.name + '|' + (Math.round(v.y * 50) / 50).toFixed(2); const e = out[k] || (out[k] = [1, 1, 1, -1, -1, -1, 0]);
     e[0] = Math.min(e[0], v.x); e[1] = Math.min(e[1], v.z); e[3] = Math.max(e[3], v.x); e[4] = Math.max(e[4], v.z); e[6]++; } });
 return Object.entries(out).sort().map(([k, e]) => k + ' x[' + e[0].toFixed(3) + ',' + e[3].toFixed(3) + '] z[' + e[1].toFixed(3) + ',' + e[4].toFixed(3) + '] n' + e[6]); })()"""
async def go(p):
    t = T(p, query='startY=-150', vw=400, vh=300); await t.open(); await t.ev(NOLOOP)
    for l in await t.ev(JS): print(l)
    print(await t.ev("(()=>{const r=[];__game.vmModel.traverse(o=>{if(o.isMesh)r.push(o.name+':'+o.material.name+':'+o.geometry.attributes.position.count+':'+o.visible)});return r})()"))
    await t.close()
run(go)

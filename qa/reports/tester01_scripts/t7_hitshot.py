# รอบ 7: ภาพระยะใกล้ ณ เฟรมที่เกมนับว่าชน (an.hitT) — ช่องว่างระหว่างรถเรา (Vespa/Remy ใหม่) กับคู่ชน ; มุมบน + มุมระดับพื้น 2 ด้าน
from t7lib import *
import t7_sweep as S
CASES = [('C', 1.5, -7), ('C', 1.0, -5), ('B', 1.0, -6), ('A', 1.0, -5), ('B', 1.0, -5)]
TOHIT = r"""(()=>{const g=__game, an=window.__an; let k=0; while(!an.done && an.hitT===null && k++<2000) an.update(1/60); const o=an.hit? an.hit.other.obj : null; const P=g.player;
  const d=o? window.__vgap(P,o):null; const pp=P.position, op=o?o.position:null; return {t:+an.t.toFixed(2), hitT:an.hitT, gap: d==null?null:+d.toFixed(3), P:[+pp.x.toFixed(2), +pp.z.toFixed(2)], O: op?[+op.x.toFixed(2), +op.z.toFixed(2)]:null};})()"""
CAM = r"""(([x,z,cx,cy,cz])=>{const g=__game; g.camMode='free'; g.setRiderVisible(true); g.camera.position.set(cx,cy,cz); g.camera.lookAt(x,0.5,z); g.camera.updateMatrixWorld(true); for (const id of ['hud','hotspots','ask','timer','caption','modal']) { const e=document.getElementById(id); if(e) e.style.visibility='hidden'; } return 1;})"""
async def go(p):
    t = await T(p, '').open()
    await t.ev(GEOM); await t.ev(VGEOM)
    await t.start(wait_drive=True); await t.ev(FREEZE)
    for kind, X, Y in CASES:
        await t.ev(S.SETUP2, [kind, X, Y]); r = await t.ev(TOHIT); print('HIT', kind, X, Y, J(r), flush=True)
        if not r['O']: continue
        mx, mz = (r['P'][0] + r['O'][0]) / 2, (r['P'][1] + r['O'][1]) / 2
        tag = f'H_{kind}_X{X}_Y{Y}'
        await t.ev(CAM, [mx, mz, mx + 0.01, 4.0, mz + 0.01]); await t.shot(tag + '_top', 300)
        dx, dz = r['O'][0] - r['P'][0], r['O'][1] - r['P'][1]; L = max(0.1, (dx * dx + dz * dz) ** 0.5); nx, nz = -dz / L, dx / L
        await t.ev(CAM, [mx, mz, mx + nx * 2.6, 0.6, mz + nz * 2.6]); await t.shot(tag + '_gndA', 300)
        await t.ev(CAM, [mx, mz, mx - nx * 2.6, 0.6, mz - nz * 2.6]); await t.shot(tag + '_gndB', 300)
    print('ERRS', ERRF(t), flush=True)
    await t.close()
if __name__ == '__main__': run(go)

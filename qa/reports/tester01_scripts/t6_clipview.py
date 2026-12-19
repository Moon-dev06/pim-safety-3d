# รอบ 6: ดูด้วยตาทุกคลิป (ฉาก v10) — (ก) มุมกล้องเกมจริงทุก 1 วิ (ข) มุมบนสูง 26 ม. เหนือช่องกลับรถทุก 1.5 วิ ; รวมเป็นภาพตาราง
#   จุดหยุด X1.0/Y-5 และ X2.0/Y-8 ; รถทุกคันต้องไม่ทับ/ลอยผ่านหัวเกาะ ตอม่อใหม่ (9.2, 9.6) ป้อม
import sys
from t6lib import *
from PIL import Image, ImageDraw
SETUP2 = r"""(([kind, X, Y]) => { const g = __game; g.stopPos = {X, Y}; g.pos = {X, Y}; g.heading = 0; g.resetToChoice(); g.playAnim(kind); window.__an = g.anim; return g.state; })"""
# เดินเวลาด้วย update ของเกม (กล้อง chase/fov/ล้อ ทำงานจริง) ถึงเวลา T
STEPG = r"""((T) => { const g = __game; const an = window.__an; let k = 0; while (g.state === 'anim' && an.t < T - 1e-6 && k++ < 2000) { window.__upd(1/60); g.updateCamera(1/60); } return [g.state, +an.t.toFixed(2), +g.camera.fov.toFixed(1)]; })"""
TOPV = r"""(([x, y, h]) => { const g = __game; g.camMode = 'free'; g.setRiderVisible(true); g.camera.position.set(x + 0.01, h, -y + 0.01); g.camera.lookAt(x, 0, -y); g.camera.fov = 50; g.camera.near = h - 7.6; g.camera.updateProjectionMatrix(); g.camera.updateMatrixWorld(true); return 1; })"""
def sheet(paths, out, cols=4, w=480):
    ims = [Image.open(p) for p in paths]
    h = int(ims[0].height * w / ims[0].width)
    rows = (len(ims) + cols - 1) // cols
    S = Image.new('RGB', (cols * w, rows * h), 'white')
    for i, (im, p) in enumerate(zip(ims, paths)):
        S.paste(im.resize((w, h)), ((i % cols) * w, (i // cols) * h))
        ImageDraw.Draw(S).text(((i % cols) * w + 6, (i // cols) * h + 4), p.split('/')[-1][:-4], fill=(255, 255, 0))
    S.save(out, quality=88); return out
async def go(p):
    t = await T(p, '').open()
    await t.start(wait_drive=False); await t.pg.wait_for_function("__game.state==='drive'", timeout=60000); await t.ev(FREEZE)
    pts = [(1.0, -5)] + ([(2.0, -8)] if 'both' in sys.argv else [])
    kinds = [a for a in sys.argv[1:] if a in ('A', 'B', 'C', 'safe')] or ['A', 'B', 'C', 'safe']
    for (X, Y) in pts:
        for kind in kinds:
            await t.ev(SETUP2, [kind, X, Y]); dur = {'A': 10.2, 'B': 9.6, 'C': 11.0, 'safe': 15.0}[kind]
            gp, tp = [], []
            T0 = 0.5
            while T0 <= dur:
                r = await t.ev(STEPG, T0)
                if r[0] != 'anim': break
                tag = f'CV_X{X}_Y{Y}_{kind}_t{T0:04.1f}'
                await t.ev("(()=>{const g=__game; g.updateCamera(0); return 1;})()")
                gp.append(await t.shot(tag + '_game', 250))
                if abs((T0 * 2) % 3) < 1e-6 or T0 + 1 > dur:
                    st = await t.ev("[__game.camMode, __game.camera.position.x, __game.camera.position.y, __game.camera.position.z, __game.camera.fov, __game.chaseFixed? __game.chaseFixed.toArray():null, __game.chaseLookAt? __game.chaseLookAt.toArray():null]")
                    await t.ev(TOPV, [9.0, 14.0, 34.0]); tp.append(await t.shot(tag + '_top', 250))
                    # คืนกล้องเกม
                    await t.ev(f"(([m,x,y,z,f,cf,cl])=>{{const g=__game; g.camMode=m; g.camera.position.set(x,y,z); g.camera.fov=f; g.camera.near=0.1; g.camera.updateProjectionMatrix(); if(cf) g.chaseFixed.fromArray(cf); if(cl) g.chaseLookAt.fromArray(cl); g.setRiderVisible(m!=='pov'); return 1;}})", st)
                T0 = round(T0 + 1.0, 1)
            print('CLIP', kind, X, Y, len(gp), len(tp), flush=True)
            sheet(gp, f'{t01lib.IMG}/CVS_X{X}_Y{Y}_{kind}_game.jpg')
            if tp: sheet(tp, f'{t01lib.IMG}/CVS_X{X}_Y{Y}_{kind}_top.jpg', cols=4, w=400)
    print('ERRS', [e for e in t.errs if 'fonts.g' not in e], flush=True)
    await t.close()
if __name__ == "__main__": run(go)

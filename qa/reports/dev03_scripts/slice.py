# dev03: ภาพตัดขวางแนวนอนของ view model (ดูตำแหน่งท่อคอจริง) มองจากบน กล้อง ortho 0.5 ม.
from t03lib import *
tag = sys.argv[1] if len(sys.argv) > 1 else 'slice'
D = f'{IMG}/vm_{tag}'
JS = r"""((Y) => { const g = __game; const T = window.__THREE; const r = g.renderer;
 const c = new T.OrthographicCamera(-0.25, 0.25, 0.25, -0.25, 0.01, 5); c.position.set(0.0, 3, -0.38); c.up.set(0, 0, -1); c.lookAt(0.0, 0, -0.38);
 const p1 = new T.Plane(new T.Vector3(0, -1, 0), Y), p2 = new T.Plane(new T.Vector3(0, 1, 0), -(Y - 0.012));
 r.clippingPlanes = [p1, p2]; g.vmScene.overrideMaterial = new T.MeshBasicMaterial({ color: 0xffffff, side: T.DoubleSide });
 const sv = g.vmScene.children.filter(o => o.name === 'neckCover'); 
 r.setClearColor(0x000000, 1); r.setViewport(0,0,400,400); r.setScissorTest(false); r.clear(); r.render(g.vmScene, c);
 r.clippingPlanes = []; g.vmScene.overrideMaterial = null; return r.domElement.toDataURL('image/png'); })"""
async def go(p):
    t = T(p, query='startY=-150', vw=400, vh=400); await t.open(); await t.ev(NOLOOP)
    for Y in [0.70, 0.74, 0.78, 0.82, 0.85, 0.88, 0.91, 0.94, 0.97]:
        save_url(await t.ev(JS, Y), f'{D}/y{int(Y*100)}.png')
    await t.close()
run(go)

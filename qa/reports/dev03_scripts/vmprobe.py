# dev03: เรนเดอร์ view model (แฮนด์ POV) จากกล้องอิสระ เพื่อดูรูปทรงคอแฮนด์  usage: python3 vmprobe.py <tag>
from t03lib import *
tag = sys.argv[1] if len(sys.argv) > 1 else 'probe'
D = f'{IMG}/vm_{tag}'
VMGRAB = r"""((v) => { const g = __game; const T = window.__THREE; const r = g.renderer; const c = new T.PerspectiveCamera(v.fov || 30, 1, 0.01, 20);
  c.position.set(...v.p); c.lookAt(...v.l); r.setClearColor(0x6080a0, 1); r.autoClear = true; r.clear(); r.render(g.vmScene, c); return r.domElement.toDataURL('image/png'); })"""

async def go(p):
    t = T(p, query='startY=-150', vw=800, vh=800)
    await t.open(); await t.ev(NOLOOP)
    views = {
        'ohm': {'p': [0, 1.36, 0.4], 'l': [0, 0.85, -0.38], 'fov': 26},
        'side': {'p': [1.2, 0.85, -0.38], 'l': [0, 0.85, -0.38], 'fov': 26},
        'front': {'p': [0, 0.9, -1.6], 'l': [0, 0.85, -0.38], 'fov': 26},
        'below': {'p': [0.25, 0.55, 0.3], 'l': [0, 0.85, -0.38], 'fov': 34},
        'bar': {'p': [0, 1.36, 0.4], 'l': [0, 1.0, -0.3], 'fov': 64},
    }
    for n, v in views.items():
        save_url(await t.ev(VMGRAB, v), f'{D}/{n}.png')
    print('errs', t.errs[:3]); await t.close()

run(go)

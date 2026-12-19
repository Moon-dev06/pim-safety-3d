# รอบ 7: แผนที่ความสูงจากสามเหลี่ยมจริงของฉาก v11c (สูตร HMAP ของ t6lib เปลี่ยนเฉพาะขอบเขต) — ใช้ตรวจว่ารถสวน/รถทางเดียวกันอยู่บนผิวถนน ไม่ขึ้นทางเท้า/เกาะ
import sys, json
from t7lib import *
import t6lib
MATS = r"""(()=>{const g=__game; const c={}; g.scene.traverse(o=>{ if(o.isMesh&&o.material){ const n=(o.material.name||'(none)').replace(/[0-9_.]+$/,'').slice(0,18); c[n]=(c[n]||0)+1; } }); return c;})()"""
REG = {'opp': (10, -230, 0.1, 170, 3700), 'near': (-36, -70, 0.1, 440, 1100)}
async def go(p):
    t = await T(p, '').open()
    print('MATS', J(await t.ev(MATS)), flush=True)
    for name, (x0, y0, r, nx, ny) in REG.items():
        src = t6lib.HMAP.replace('if (window.__HM) return window.__HM.info;', '').replace('const X0 = -12, Y0 = -15, R = 0.05, NX = 840, NY = 1400;', f'const X0 = {x0}, Y0 = {y0}, R = {r}, NX = {nx}, NY = {ny};')
        src = src.replace("/^(BAKED_|SIGN_)/.test(o.material.name || '')", "!(o.material.name||'').startsWith('__none')")
        assert 'NX = %d' % nx in src
        info = await t.ev(src); print('HM', name, J(info), flush=True)
        H = await t.ev("Array.from(window.__HM.H, v=>Math.round(v*100))")
        json.dump({'x0': x0, 'y0': y0, 'r': r, 'nx': nx, 'ny': ny, 'H': H}, open(f'logs_r7/hm_{name}.json', 'w'))
    await t.close()
run(go)

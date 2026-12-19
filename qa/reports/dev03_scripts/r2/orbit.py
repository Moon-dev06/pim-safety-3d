# dev03 r2: หมุนกล้องรอบรถผู้เล่น 8 มุม (ระยะ 2.2 ม.) ท่าขี่ (เท้าบนพื้นรถ) และท่าหยุด (เท้าซ้ายแตะพื้น) + ซูมมือ/หมวก
# usage: python3 orbit.py <port> <outdir>
import asyncio, sys, os
from playwright.async_api import async_playwright
PORT, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
JS_CAM = """([ang,dist,h,look,fov,foot])=>{const g=__game,T=__THREE; g.camMode='free'; g.setRiderVisible(true);
 for (const a of Object.values(g.actors)) a.visible=false; (g.npcs||[]).forEach(n=>n.obj.visible=false);
 const rig=g.riderRig; if(rig){ rig.update=()=>{}; rig.footW=foot; rig.space.rotation.z=0.075*foot*foot*(3-2*foot); rig.pose(foot,0);} 
 const p=g.player.position.clone(); const q=g.player.quaternion;
 const o=new T.Vector3(Math.sin(ang)*dist,h,-Math.cos(ang)*dist).applyQuaternion(q);
 g.camera.position.copy(p).add(o); g.baseFov=fov; g.camera.fov=fov; g.camera.updateProjectionMatrix();
 const L=new T.Vector3(...look).applyQuaternion(q).add(p); g.camera.lookAt(L);
 document.getElementById('hud').style.visibility='hidden'; const lm=document.getElementById('leanMeter'); if(lm) lm.style.visibility='hidden';}"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
        pg = await b.new_page(viewport={'width': 960, 'height': 720})
        await pg.goto(f'http://localhost:{PORT}/index.html?startY=-125')
        await pg.wait_for_function("window.__game && __game.state==='title'", timeout=180000)
        await pg.evaluate("(()=>{const g=__game; document.getElementById('intro').hidden=true; g.state='paused'; g.pos.X=2.4; g.pos.Y=-125; g.v=0; g.syncPlayer();})()")
        names = ['front', 'front_r', 'right', 'back_r', 'back', 'back_l', 'left', 'front_l']
        for foot in (0, 1):
            for i, nm in enumerate(names):
                ang = i * 3.14159265 / 4
                await pg.evaluate(JS_CAM, [ang, 2.4, 1.15, [0, 0.75, 0], 38, foot])
                await pg.wait_for_timeout(500)
                await pg.screenshot(path=f'{OUT}/orb{foot}_{i}_{nm}.png')
        # ซูม: มือขวา/ซ้าย, หมวก, เท้า
        for nm, ang, d, h, look, fov, foot in [('z_hand_r', 0.6, 0.9, 1.25, [0.3, 0.92, -0.2], 30, 0), ('z_hand_l', -0.6, 0.9, 1.25, [-0.3, 0.92, -0.2], 30, 0),
                                               ('z_helmet_f', 0.3, 1.2, 1.6, [0, 1.5, 0.15], 30, 0), ('z_helmet_s', 1.57, 1.2, 1.55, [0, 1.5, 0.15], 30, 0), ('z_helmet_b', 3.14, 1.3, 1.6, [0, 1.5, 0.15], 30, 0),
                                               ('z_feet_l', -1.57, 1.5, 0.6, [0, 0.3, 0.1], 34, 1), ('z_feet_r', 1.57, 1.5, 0.6, [0, 0.3, 0.1], 34, 0), ('z_mirror', 0.2, 1.0, 1.35, [0, 1.05, -0.24], 32, 0),
                                               ('z_plate', 3.14, 1.4, 0.75, [0, 0.55, 0.85], 30, 0)]:
            await pg.evaluate(JS_CAM, [ang, d, h, look, fov, foot])
            await pg.wait_for_timeout(500)
            await pg.screenshot(path=f'{OUT}/{nm}.png')
        await b.close()
asyncio.run(main())

# PM03 r2: โหลดหน้าเกม (วัดเวลา/หน่วยความจำ) + POV คอรถ + คนขี่ หน้า/ข้าง/หลัง + รถเก๋ง NPC ใกล้ๆ
import asyncio, sys, time, json
from playwright.async_api import async_playwright
OUT='/home/claude/pim-3d/qa/reports/img/PM03_r2/'
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    pg=await b.new_page(viewport={'width':1280,'height':720})
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('crash',lambda:errs.append('CRASH'))
    t=time.time(); await pg.goto('http://localhost:8768/index.html?startY=-60')
    await pg.wait_for_function("window.__game && __game.state==='title'",timeout=200000)
    print('LOAD_s',round(time.time()-t,1),flush=True)
    print('RENDERER', await pg.evaluate("JSON.stringify(__game.renderer? __game.renderer.info.memory : null)"))
    await pg.evaluate("document.querySelector('#intro .hit').click()"); await pg.wait_for_timeout(4000)
    await pg.evaluate("document.getElementById('hud').style.display='none'"); await pg.wait_for_timeout(800)
    await pg.screenshot(path=OUT+'pov_clean.png')
    await pg.screenshot(path=OUT+'pov_neck_zoom.png',clip={'x':380,'y':360,'width':520,'height':360})
    await pg.evaluate("(()=>{const g=__game; g.update=function(){}; g.camMode='none'; g.setRiderVisible(true); for(const el of document.getElementById('app').children){ if(el.id!=='stage') el.style.display='none'; } })()")
    views={'front':(0,1.1,-2.8),'front34':(-1.6,1.3,-2.4),'side_left':(-2.6,0.9,0),'rear':(0,1.2,2.8)}
    for n,(dx,dy,dz) in views.items():
      await pg.evaluate(f"(()=>{{const g=__game,p=g.player.position,c=g.camera; c.fov=40; c.updateProjectionMatrix(); c.position.set(p.x+{dx},p.y+{dy},p.z+{dz}); c.lookAt(p.x,p.y+0.85,p.z);}})()")
      await pg.wait_for_timeout(1200); await pg.screenshot(path=OUT+f'bike_{n}.png')
    # NPC cars: list and frame each car-like npc/actor from front34
    info=await pg.evaluate("""(()=>{const g=__game; const L=[]; (g.npcs||[]).forEach((n,i)=>{ if(n.obj) L.push(['npc'+i+':'+(n.kind||n.type||''), n.obj.position.toArray()]); }); Object.entries(g.actors||{}).forEach(([k,v])=>{ const o=v.obj||v; if(o&&o.position) L.push(['actor:'+k,o.position.toArray()]);}); return L;})()""")
    print('OBJS',json.dumps(info))
    for name,pos in info:
      if not any(s in name.lower() for s in ['car','city','sedan','van','dmax','npc']): continue
      for tag,(dx,dz) in {'f':(-2.2,-4.2),'r':(2.0,4.5)}.items():
        await pg.evaluate(f"(()=>{{const c=__game.camera; c.fov=35; c.updateProjectionMatrix(); c.position.set({pos[0]}+{dx},{pos[1]}+1.2,{pos[2]}+{dz}); c.lookAt({pos[0]},{pos[1]}+0.6,{pos[2]});}})()")
        await pg.wait_for_timeout(1000); await pg.screenshot(path=OUT+f"car_{name.replace(':','_')}_{tag}.png")
    print('ERRS',errs); await b.close()
asyncio.run(main())

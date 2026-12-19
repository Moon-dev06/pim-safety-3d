# tester03 zfight r1 — รถทุกคัน (actor/NPC/จอด/รถเรา) 8 มุม ระยะ 2.5 และ 5 ม. : หาความลึกเท่ากัน
from ztie import *
O = '/home/claude/pim-3d/qa/reports/img/tester03_zfight_r1/veh'
LOG = '/home/claude/pim-3d/qa/reports/tester03_scripts/zf/veh.jsonl'
async def go(p):
    t = await opengame(p, 1280, 720, startY=-150)
    info = await t.ev("""(()=>{ const g=__game; const out=[]; const T=window.__THREE;
      // ย้าย actor/NPC ไปจุดว่างบนถนนคนละที่ (ไม่ซ้อนกัน)
      const spots=[[-4.5,-120],[-1.0,-120],[-4.5,-135],[-1.0,-135],[-4.5,-105],[-1.0,-105]]; let k=0;
      const vs=[]; g.scene.traverse(o=>{ if(o.userData && o.userData.size && o!==g.player) vs.push(o); });
      const top = vs.filter(o=>{ let n=o.parent; while(n){ if(n.userData && n.userData.size) return false; n=n.parent;} return true; });
      window.__veh = top; 
      top.forEach((o,i)=>{ o.visible=true; const wp=new T.Vector3(); o.getWorldPosition(wp);
        if (Math.hypot(wp.x, wp.z) < 1 || (o.parent!==g.scene)) {}
        if (Math.hypot(wp.x, wp.z) < 1) { const s=spots[k++%spots.length]; o.position.set(s[0], o.position.y, -s[1]); o.rotation.set(0,0,0); }
        o.updateMatrixWorld(true); o.getWorldPosition(wp);
        out.push({i, name:o.name||o.userData.kind||'', size:o.userData.size, p:[+wp.x.toFixed(2),+wp.y.toFixed(2),+wp.z.toFixed(2)]}); });
      g.setRiderVisible(true); g.pos.X=2.6; g.pos.Y=-150; g.heading=0; g.syncPlayer();
      const wp=new T.Vector3(); g.player.getWorldPosition(wp); out.push({i:-1, name:'player', p:[wp.x,wp.y,wp.z], size:{w:0.7,l:1.8}});
      return out; })()""")
    print(json.dumps(info), flush=True)
    for v in info:
        x, y, z = v['p']; L = max(v['size'].get('l', 4), 2)
        for dist in (L * 0.6 + 1.2, L * 0.6 + 3.5):
            for k in range(8):
                a = k * math.pi / 4; px, pz = x + math.sin(a) * dist, z + math.cos(a) * dist
                name = f"veh{v['i']}_{v['name'][:10]}_d{dist:.1f}_a{k*45}"
                view = {'mode': 'free', 'player': True, 'p': [px, 1.5 if k % 2 == 0 else 2.6, pz], 'l': [x, 0.7, z], 'fov': 50}
                r = await t.ev("([v,w])=>window.__tieView(v,w)", [view, True])
                if r['cnt'] > 0:
                    save_url(r['img'], f'{O}/{name}.jpg'); save_url(r['mask'], f'{O}/{name}_mask.png')
                open(LOG, 'a').write(json.dumps({'name': name, 'view': view, 'cnt': r['cnt'], 'veh': v}) + '\n')
                print(name, r['cnt'], flush=True)
    await t.close()
run(go)

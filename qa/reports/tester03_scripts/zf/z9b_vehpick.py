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
    print('placed', len(info), flush=True)
    import cv2, numpy as np
    from PIL import Image
    recs=[json.loads(l) for l in open(LOG)]
    out=open('/home/claude/pim-3d/qa/reports/tester03_scripts/zf/veh_pick.jsonl','w')
    for r in recs:
        if r['cnt']==0: continue
        m=np.array(Image.open(f"{O}/{r['name']}_mask.png").convert('L'))>0; H,W=m.shape
        n,lab,st,cen=cv2.connectedComponentsWithStats(cv2.dilate(m.astype(np.uint8),np.ones((3,3),np.uint8)),8)
        pts=[];meta=[]
        for i in range(1,n):
            real=(lab==i)&m; c=int(real.sum())
            if c<6: continue
            ys,xs=np.nonzero(real); sel=np.linspace(0,len(xs)-1,min(3,len(xs))).astype(int)
            for k in sel: pts.append([float(xs[k]+.5)/W,float(ys[k]+.5)/H]); meta.append((i,c,[int(v) for v in st[i][:4]]))
        if not pts: continue
        pk=await t.ev("([v,p])=>window.__pick(v,p)",[r['view'],pts[:400]])
        res=[]
        for (i,c,bb),p in zip(meta,pk):
            H_=p['hits']
            if H_ and not H_[0]['mesh'].startswith('chunk_'):
                res.append({'comp':i,'px':c,'bbox':bb,'hits':H_[:3]})
        out.write(json.dumps({'name':r['name'],'veh':r['veh'],'hits':res})+'\n'); out.flush()
        print(r['name'], len(res), sum(x['px'] for x in res), flush=True)
    await t.close()
run(go)

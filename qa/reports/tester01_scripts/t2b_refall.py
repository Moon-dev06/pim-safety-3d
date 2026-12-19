import json
from t2blib import *
async def go(p):
    t = await T(p, '').open()
    await t.start(); await t.ev(FREEZE)
    rr = await t.ev(r"""(()=>{const g=__game; const res={none:[], tilt:[], accelOnly:[], tiltAccel:[]}; const log=[];
      for (const mode of ['none','tilt','accelOnly','tiltAccel']) for (let i=0;i<10;i++){ g.resetLevel(); g.pos.Y=-120; g.pos.X=-1.6; g.syncPlayer(); g.startDrive(); g.v=2;
        let falls=0, prev=g.state, h=[], rec=null; for(let k=0;k<60*10;k++){ g.npcs.forEach(n=>{ if(!n.actor) n.Y=999; });
          if (g.state==='drive') { if (falls===0) g.input.btn.left=1; else { g.input.btn.left=0; if(rec===null) rec={v:+(g.v*3.6).toFixed(1), phi:+(g.phi*57.3).toFixed(1)};
            g.input.btn.accel = mode.includes('ccel')?1:0; if (mode.startsWith('tilt')) { g.input.mode='tilt'; g.input.tilt.last=1; h.push(g.phi); const ph=h[Math.max(0,h.length-16)]; const l=Math.max(-1,Math.min(1,-1*ph/0.593)); g.input.tilt.value=l*28+Math.sign(l)*1.5; } } }
          window.__upd(1/60); if (g.state==='fallen' && prev!=='fallen') falls++; prev=g.state; }
        g.input.mode='keys'; g.input.tilt.last=0; g.input.btn.left=0; res[mode].push(falls); if(i<2) log.push([mode, rec, +(g.v*3.6).toFixed(1), g.state]); }
      return {res, log};})()""")
    print('REFALL', json.dumps(rr), flush=True)
    await t.close()
run(go)

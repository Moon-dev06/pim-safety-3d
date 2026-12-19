# tester02 r4: parked-car probe (numbers) + sv_* cameras + parked closeups + bike/actor views, one Chrome
import asyncio, sys, json, math, subprocess
from playwright.async_api import async_playwright
sys.path.insert(0, '/home/claude/pim-3d/qa/reports/tester02_scripts')
OUT = '/home/claude/pim-3d/qa/reports/img/tester02_r4/'
SHOT = {
 'sv_forward': ((-4.2, -4.0, 2.4), (-9.38, 15.32, 2.4)),
 'sv_left': ((-4.2, -4.0, 2.4), (-23.52, 1.18, 2.6)),
 'sv_65r': ((-4.2, -65.0, 2.4), (15.4, -68.5, 2.8)),
 'sv_150': ((-3.0, -150.0, 2.4), (-2.0, -170.0, 2.3)),
 'sv_65': ((-4.2, -65.0, 2.4), (-7.0, -85.0, 3.4)),
 'sv_back': ((-4.2, -4.0, 2.4), (-17.06, -19.32, 3.4)),
 'sv_tyreplus': ((28.7, 1.3, 2.5), (47.2, 8.8, 4.0)),
 'sv_uturn': ((-2.5, 25.5, 2.5), (17.5, 27.5, 2.2)),
 'sv_soi32': ((-4.2, -30.0, 2.4), (-23.0, -36.5, 2.8)),
 'tp_close': ((36.0, 4.0, 5.0), (60.0, 9.0, 5.5)),
 'police_close': ((-1.0, 14.0, 2.0), (6.0, 22.0, 1.8)),
 'far150': ((-3.0, -150.0, 2.4), (-30.0, -170.0, 3.0)),
 'hedge150_close': ((-3.0, -150.0, 1.6), (-14.0, -156.0, 1.4)),
 'lot_side': ((-3.0, -150.0, 2.4), (-25.0, -150.0, 4.0)),
 # parked cars under the bridge, ground level side views and rider-eye view
 'park_low_a': ((2.5, -58.0, 0.35), (6.8, -55.5, 0.35)),
 'park_low_b': ((2.5, -63.0, 0.35), (11.8, -60.0, 0.35)),
 'park_low_c': ((2.5, -42.0, 0.35), (6.8, -40.0, 0.35)),
 'park_low_d': ((15.5, -50.0, 0.35), (11.8, -48.0, 0.35)),
 'park_low_e': ((2.5, -64.0, 0.35), (6.8, -62.0, 0.35)),
 'park_eye_60': ((-2.0, -70.0, 1.4), (9.0, -56.0, 0.6)),
 'park_eye_45': ((-2.0, -52.0, 1.4), (9.0, -42.0, 0.6)),
}
W, H = 960, 720
PROBE = r"""(()=>{const g=__game,s=g.scene; const V=g.camera.position.constructor; s.updateMatrixWorld(true);
 const ground=[]; s.traverse(o=>{ if(o.isMesh && o.material && /^BAKED_/.test(o.material.name||'')) ground.push(o); });
 const RC=new (Object.getPrototypeOf(g).constructor.__RC || null || Object)();
 return ground.length; })()"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-dev-shm-usage','--js-flags=--max-old-space-size=4096'])
        pg = await b.new_page(viewport={'width':W,'height':H})
        logs = []
        pg.on('pageerror', lambda e: logs.append('ERR '+str(e)))
        await pg.goto('http://localhost:8767/index.html?startY=-30')
        await pg.wait_for_function("window.__game && __game.state==='title'", timeout=240000)
        await pg.evaluate("document.querySelector('#intro .hit').click()")
        await pg.wait_for_timeout(4000)
        print('MEM', subprocess.run("ps -eo rss,args | grep -i [c]hrome | awk '{s+=$1} END{print s/1024}'", shell=True, capture_output=True, text=True).stdout.strip())
        print('RINFO', await pg.evaluate("JSON.stringify(__game.renderer.info.memory)"))
        # ---- parked-car probe: per-wheel lowest vertex vs. raycast ground (BAKED_ meshes) ----
        r = await pg.evaluate(r"""(()=>{const g=__game,s=g.scene; const V=g.camera.position.constructor; s.updateMatrixWorld(true);
          const ground=[]; s.traverse(o=>{ if(o.isMesh && o.material && /^BAKED_/.test(o.material.name||'')) ground.push(o); });
          // Raycaster class: find via any existing instance is not exposed; build from three via camera's module -> use g.__THREE if present
          const T = window.THREE || g.THREE || null;
          const spots=[[6.8,-62],[6.8,-55.5],[11.8,-60],[11.8,-48],[6.8,-40]];
          const out=['ground meshes '+ground.length+' THREE '+(!!T)];
          // ground height by brute-force triangle test (no Raycaster needed): highest triangle under (x,z) with y<1.5
          function groundY(x,z){ let best=null; const a=new V(),b=new V(),c=new V();
            for(const m of ground){ const pa=m.geometry.attributes.position, ix=m.geometry.index; const n=ix?ix.count:pa.count;
              m.geometry.computeBoundingBox(); const bb=m.geometry.boundingBox.clone().applyMatrix4(m.matrixWorld); if(x<bb.min.x-0.1||x>bb.max.x+0.1||z<bb.min.z-0.1||z>bb.max.z+0.1) continue;
              for(let i=0;i<n;i+=3){ const i0=ix?ix.getX(i):i,i1=ix?ix.getX(i+1):i+1,i2=ix?ix.getX(i+2):i+2;
                a.fromBufferAttribute(pa,i0).applyMatrix4(m.matrixWorld); b.fromBufferAttribute(pa,i1).applyMatrix4(m.matrixWorld); c.fromBufferAttribute(pa,i2).applyMatrix4(m.matrixWorld);
                if(Math.max(a.x,b.x,c.x)<x||Math.min(a.x,b.x,c.x)>x||Math.max(a.z,b.z,c.z)<z||Math.min(a.z,b.z,c.z)>z) continue;
                const d=(b.z-c.z)*(a.x-c.x)+(c.x-b.x)*(a.z-c.z); if(Math.abs(d)<1e-9) continue;
                const l1=((b.z-c.z)*(x-c.x)+(c.x-b.x)*(z-c.z))/d, l2=((c.z-a.z)*(x-c.x)+(a.x-c.x)*(z-c.z))/d, l3=1-l1-l2;
                if(l1<-1e-6||l2<-1e-6||l3<-1e-6) continue; const y=l1*a.y+l2*b.y+l3*c.y; if(y<1.5 && (best===null||y>best)) best=y; } }
            return best; }
          for(const [X,Y] of spots){ const wx=X, wz=-Y; let obj=null,bd=1.0;
            for(const o of s.children){ if(o.isMesh||o.name==='props') continue; const d=Math.hypot(o.position.x-wx,o.position.z-wz); if(d<bd){bd=d;obj=o;} }
            if(!obj){ out.push(`spot ${X},${Y}: no object`); continue; }
            // collect visible vertices excluding blob
            const pts=[]; obj.traverse(m=>{ if(m.isMesh && m.visible && m.name!=='blob'){ const pa=m.geometry.attributes.position; const v=new V(); for(let i=0;i<pa.count;i++){ v.fromBufferAttribute(pa,i).applyMatrix4(m.matrixWorld); pts.push([v.x,v.y,v.z]); } } });
            let mn=1e9; for(const q of pts) if(q[1]<mn) mn=q[1];
            // local frame: yaw
            const yaw=obj.rotation.y, cs=Math.cos(yaw), sn=Math.sin(yaw);
            const loc=pts.map(q=>{const dx=q[0]-obj.position.x, dz=q[2]-obj.position.z; return [dx*cs-dz*sn, q[1], dx*sn+dz*cs, q[0], q[2]];});
            let lx0=1e9,lx1=-1e9,lz0=1e9,lz1=-1e9; for(const q of loc){lx0=Math.min(lx0,q[0]);lx1=Math.max(lx1,q[0]);lz0=Math.min(lz0,q[2]);lz1=Math.max(lz1,q[2]);}
            const wheels=[];
            for(const sx of [-1,1]) for(const sz of [-1,1]){ // quadrant lowest vertex = tyre contact
              let lo=null; for(const q of loc){ if(Math.sign(q[0]||1)!==sx||Math.sign(q[2]||1)!==sz) continue; if(Math.abs(q[2])<0.12*(lz1-lz0)) continue; if(!lo||q[1]<lo[1]) lo=q; }
              if(!lo){wheels.push('none');continue;}
              const gy=groundY(lo[3],lo[4]); wheels.push(`${(lo[1]-(gy??0)).toFixed(3)}(y${lo[1].toFixed(2)}/g${gy===null?'NA':gy.toFixed(2)})`); }
            const gc=groundY(obj.position.x,obj.position.z);
            out.push(`spot ${X},${Y}: obj y=${obj.position.y.toFixed(3)} ground@centre=${gc===null?'NA':gc.toFixed(3)} minY=${mn.toFixed(3)} size L=${(lz1-lz0).toFixed(2)} W=${(lx1-lx0).toFixed(2)} wheelGaps[m]= ${wheels.join(' ')}`);
          }
          return out.join('\n');})()""")
        print(r)
        # list parked glass / plate materials (R-70) for sedans
        print('PARKMAT', await pg.evaluate(r"""(()=>{const s=__game.scene,out=[]; for(const o of s.children){ const P=o.position; if(P.x>5&&P.x<13&&-P.z>-64&&-P.z<-38){ const ms=new Set(); o.traverse(m=>{ if(m.isMesh&&m.visible) ms.add((m.name+':'+(m.material.name||'')+':'+(m.material.opacity??1).toFixed(2)).slice(0,60)); }); out.push(o.name+'@'+P.x.toFixed(1)+','+(-P.z).toFixed(1)+' ['+[...ms].slice(0,30).join(' | ')+']'); } } return out.join('\n');})()"""))
        vf = 2*math.degrees(math.atan(math.tan(math.radians(45))*H/W))
        print('vfov', vf)
        for n, ((px, py, pz), (lx, ly, lz)) in SHOT.items():
            js = f"""(()=>{{const g=__game; g.v=0; g.pos.X={px}; g.pos.Y={py}; g.syncPlayer(); g.player.visible=false;
              g.camMode='none'; document.getElementById('hud').style.display='none'; for(const el of document.getElementById('app').children){{ if(el.id!=='stage') el.style.display='none'; }} if(!g._fz){{g._fz=1; g.update=function(){{}};}}
              const c=g.camera; c.fov={vf}; c.updateProjectionMatrix(); c.position.set({px},{pz},{-py}); c.up.set(0,1,0); c.lookAt({lx},{lz},{-ly});
              return g.state;}})()"""
            await pg.evaluate(js); await pg.wait_for_timeout(2500); await pg.evaluate(js); await pg.wait_for_timeout(800)
            await pg.screenshot(path=f'{OUT}game_{n}.png', timeout=180000)
            print('shot', n, flush=True)
        print('\n'.join(logs[:20])); await b.close()
asyncio.run(main())

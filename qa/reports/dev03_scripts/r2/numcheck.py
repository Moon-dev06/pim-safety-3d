# dev03 r2: ตรวจตัวเลข: ล้อหมุน, จุดต่ำสุดของรถ/คนขี่ (ลอย/จม), ระยะข้อมือถึงปลอกแฮนด์, ตำแหน่งตา
import asyncio, sys, json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
        pg = await b.new_page(viewport={'width': 640, 'height': 360}); pg.set_default_timeout(120000)
        await pg.goto(f'http://localhost:{sys.argv[1]}/index.html?startY=-120')
        await pg.wait_for_function("window.__game && __game.state==='title'", timeout=180000)
        r = await pg.evaluate("""(()=>{const g=__game,T=__THREE,P=g.player,rig=g.riderRig; const out={};
          out.spinCount=(P.userData.spin||[]).length; out.inWheeled=true;
          const minY=(root,onlySkinned)=>{root.updateMatrixWorld(true); let mn=1e9; const v=new T.Vector3(); root.traverse(m=>{ if(!m.isMesh||m.name==='blob'||!m.visible) return; if(onlySkinned&&!m.isSkinnedMesh) return; const pa=m.geometry.attributes.position; const st=Math.max(1,Math.floor(pa.count/6000)); for(let i=0;i<pa.count;i+=st){v.fromBufferAttribute(pa,i); if(m.isSkinnedMesh) m.applyBoneTransform(i,v); v.applyMatrix4(m.matrixWorld); if(v.y<mn) mn=v.y;} }); return +(mn-P.position.y).toFixed(4); };
          rig.update=()=>{};
          rig.space.rotation.z=0; rig.pose(0,0); out.minY_ride_all=minY(P,false); out.minY_ride_rider=minY(P,true);
          rig.space.rotation.z=0.075; rig.pose(1,0); out.minY_footdown_all=minY(P,false); out.minY_footdown_rider=minY(P,true);
          // จุดต่ำสุดของตัวรถอย่างเดียว (ไม่รวมคนขี่)
          rig.rider.visible=false; rig.space.rotation.z=0; out.minY_bike_only=minY(P,false); rig.rider.visible=true; rig.pose(0,0);
          const W=(o)=>o.getWorldPosition(new T.Vector3());
          const gl=rig.space.localToWorld(rig.refs.gripL.clone()), gr=rig.space.localToWorld(rig.refs.gripR.clone());
          out.handToGrip=[+W(rig.B.LeftHandMiddle2).distanceTo(gl).toFixed(3), +W(rig.B.RightHandMiddle2).distanceTo(gr).toFixed(3)];
          out.wristToGrip=[+W(rig.B.LeftHand).distanceTo(gl).toFixed(3), +W(rig.B.RightHand).distanceTo(gr).toFixed(3)];
          const fl=rig.space.localToWorld(rig.refs.floorL.clone()); out.footToFloorY=[+(W(rig.B.LeftToeBase).y-fl.y).toFixed(3), +(W(rig.B.RightToeBase).y-fl.y).toFixed(3)];
          out.eye=g.vmEye; out.size=P.userData.size; out.helmet=!!rig.B.Head.getObjectByName('helmet');
          // ล้อหมุน: ขยับรถ 1 ม. แล้วดูมุมล้อ
          const w0=(P.userData.spin||[]).map(w=>w.rotation.x); g.state='paused'; g.pos.Y+=1; g.syncPlayer(); g.spinWheels(); out.wheelDeltaRad=(P.userData.spin||[]).map((w,i)=>+(w.rotation.x-w0[i]).toFixed(3)); out.wheelR=(P.userData.spin||[]).map(w=>+w.userData.r.toFixed(3));
          return out;})()""")
        print(json.dumps(r, indent=1))
        await b.close()
asyncio.run(main())

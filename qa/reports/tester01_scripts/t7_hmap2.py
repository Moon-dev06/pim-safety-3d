# รอบ 7: แผนที่ความสูงแบบ "ความสูงจริงของผิว ณ จุดนั้น" (interpolate บนสามเหลี่ยม) — t6lib.HMAP ใช้ค่าสูงสุดของทั้งสามเหลี่ยม
#   ทำให้สามเหลี่ยมพื้นถนนแผ่นใหญ่ที่ขอบหนึ่งสูง 0.26 ม. กลายเป็น "สิ่งกีดขวาง" ทั้งแผ่น (ผลหลอกใน hm_opp.json ช่วง Y -92..-24)
import sys, json
from t7lib import *
H2 = r"""(([X0,Y0,R,NX,NY])=>{ const g=__game; const H=new Float32Array(NX*NY); const V=g.player.position.constructor; const skip=new Set(); const mk=o=>o.traverse(c=>skip.add(c));
  mk(g.player); for(const k in g.actors) mk(g.actors[k]); (g.npcs||[]).forEach(n=>mk(n.obj));
  const meshes=[]; g.scene.traverse(o=>{ if(o.isMesh && o.visible && !skip.has(o) && o.material && !o.material.transparent) meshes.push(o); });
  const a=new V(), b=new V(), c=new V(); let nused=0;
  const segz=(px,py,qx,qy,qz,rx,ry,rz)=>{ const dx=rx-qx, dy=ry-qy; const L=dx*dx+dy*dy; let t=L>0?((px-qx)*dx+(py-qy)*dy)/L:0; t=Math.max(0,Math.min(1,t)); return [Math.hypot(px-qx-t*dx, py-qy-t*dy), qz+(rz-qz)*t, Math.max(qz,rz)]; };
  for(const o of meshes){ o.updateMatrixWorld(true); const ge=o.geometry; const pa=ge.attributes.position; if(!pa) continue; const idx=ge.index; const n=idx?idx.count:pa.count;
    if(!ge.boundingBox) ge.computeBoundingBox(); 
    for(let t=0;t<n;t+=3){ const i0=idx?idx.getX(t):t, i1=idx?idx.getX(t+1):t+1, i2=idx?idx.getX(t+2):t+2;
      a.fromBufferAttribute(pa,i0).applyMatrix4(o.matrixWorld); b.fromBufferAttribute(pa,i1).applyMatrix4(o.matrixWorld); c.fromBufferAttribute(pa,i2).applyMatrix4(o.matrixWorld);
      const zmax=Math.max(a.y,b.y,c.y), zmin=Math.min(a.y,b.y,c.y); if(zmax<0.04||zmin>2.4) continue;
      const ax=a.x, ay=-a.z, bx=b.x, by=-b.z, cx=c.x, cy=-c.z;
      const x0=Math.max(0,Math.floor((Math.min(ax,bx,cx)-X0)/R)-1), x1=Math.min(NX-1,Math.ceil((Math.max(ax,bx,cx)-X0)/R)+1), y0=Math.max(0,Math.floor((Math.min(ay,by,cy)-Y0)/R)-1), y1=Math.min(NY-1,Math.ceil((Math.max(ay,by,cy)-Y0)/R)+1);
      if(x0>x1||y0>y1) continue; nused++;
      const det=(by-cy)*(ax-cx)+(cx-bx)*(ay-cy);
      for(let j=y0;j<=y1;j++) for(let i=x0;i<=x1;i++){ const px=X0+(i+0.5)*R, py=Y0+(j+0.5)*R; let z=null;
        if(Math.abs(det)>1e-9){ const l1=((by-cy)*(px-cx)+(cx-bx)*(py-cy))/det, l2=((cy-ay)*(px-cx)+(ax-cx)*(py-cy))/det, l3=1-l1-l2; if(l1>=0&&l2>=0&&l3>=0) z=l1*a.y+l2*b.y+l3*c.y; }
        if(z===null){ const e=[segz(px,py,ax,ay,a.y,bx,by,b.y),segz(px,py,bx,by,b.y,cx,cy,c.y),segz(px,py,cx,cy,c.y,ax,ay,a.y)].sort((u,v)=>u[0]-v[0])[0]; if(e[0]>R*0.5) continue; z=Math.abs(det)>1e-9? e[1] : e[2]; }
        if(z>2.4) continue; const k=j*NX+i; if(z>H[k]) H[k]=z; } } }
  window.__H2=H; return {meshes:meshes.length, nused}; })"""
REG = {'opp2': (10, -230, 0.1, 170, 3700), 'near2': (-36, -70, 0.1, 440, 1100)}
async def go(p):
    t = await T(p, '').open()
    for name, (x0, y0, r, nx, ny) in REG.items():
        info = await t.ev(H2, [x0, y0, r, nx, ny]); print('HM2', name, J(info), flush=True)
        H = await t.ev("Array.from(window.__H2, v=>Math.round(v*100))")
        json.dump({'x0': x0, 'y0': y0, 'r': r, 'nx': nx, 'ny': ny, 'H': H}, open(f'logs_r7/hm_{name}.json', 'w'))
    await t.close()
if __name__ == '__main__': run(go)

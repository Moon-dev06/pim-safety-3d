# วัดระยะแม่นขึ้น: vertex จริงของคันหนึ่ง เทียบกล่องของอีกคันในกรอบของคันนั้นเอง (ไม่พองจากการหมุน) ; ลบ = ซ้อนกัน (ความลึก)
VGEOM = r"""(() => { const g = __game; const V = g.player.position.constructor; const M = g.player.matrixWorld.constructor;
  window.__verts = (obj, maxN = 4000) => { obj.updateMatrixWorld(true); const out = []; obj.traverse(o => { if (!o.isMesh || o.name === 'blob' || !o.visible) return;
      const pa = o.geometry.attributes.position; const step = Math.max(1, Math.floor(pa.count / 800));
      for (let i = 0; i < pa.count; i += step) { const v = new V().fromBufferAttribute(pa, i);
        if (o.isSkinnedMesh) o.applyBoneTransform(i, v); out.push(v.applyMatrix4(o.matrixWorld)); } }); return out; };
  window.__lbox = (obj) => { const inv = new M().copy(obj.matrixWorld).invert(); const b = window.__box(window.__verts(obj), inv); return {b, inv}; };
  window.__d1 = (A, B) => { const {b, inv} = window.__lbox(B); let best = 1e9;
    for (const p0 of window.__verts(A)) { const p = p0.clone().applyMatrix4(inv); const c = [p.x, p.y, p.z];
      if (c[1] < b.a[1] - 0.05 || c[1] > b.b[1] + 0.05) continue;
      const dx = Math.max(b.a[0] - c[0], c[0] - b.b[0]), dz = Math.max(b.a[2] - c[2], c[2] - b.b[2]);
      const d = (dx > 0 || dz > 0) ? Math.hypot(Math.max(0, dx), Math.max(0, dz)) : Math.max(dx, dz); if (d < best) best = d; } return best; };
  window.__vgap = (A, B) => Math.min(window.__d1(A, B), window.__d1(B, A));
  return true; })()"""
HIDEUI = "(()=>{for(const id of ['hotspots','timer','ask']){const e=document.getElementById(id); if(e) e.style.visibility='hidden';} return 1;})()"

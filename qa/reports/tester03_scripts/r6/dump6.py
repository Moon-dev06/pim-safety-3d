# tester03 zfight r1 — ดึงสามเหลี่ยมพิกัดโลกของทุก mesh ที่มองเห็นได้ (ฉาก + view model) ไปวิเคราะห์ใน numpy
import sys, json, base64
sys.path.insert(0, '/home/claude/pim-3d/qa/reports/tester03_scripts')
from t03lib import *
OUT = '/home/claude/pim-3d/qa/reports/tester03_scripts/r6/dump'
os.makedirs(OUT, exist_ok=True)
DUMP = r"""((which) => { const g = __game; const T = window.__THREE; if (which === 'player') { g.setRiderVisible(true); g.pos.X=2.6; g.pos.Y=-150; g.heading=0; g.v=0; g.syncPlayer(); }
  const sc = which === 'vm' ? g.vmScene : which === 'player' ? g.player : g.scene; sc.updateMatrixWorld(true);
  const meshes = []; sc.traverse(o => { if (o.isMesh || o.isInstancedMesh) meshes.push(o); });
  const out = []; const v = new T.Vector3();
  const visChain = (o) => { let n = o; while (n) { if (!n.visible) return false; n = n.parent; } return true; };
  for (const m of meshes) { const geo = m.geometry; const pos = geo.attributes.position; if (!pos) continue;
    const idx = geo.index; const nT = idx ? idx.count / 3 : pos.count / 3; if (nT > 400000) continue;
    const mats = Array.isArray(m.material) ? m.material : [m.material];
    const groups = geo.groups && geo.groups.length ? geo.groups : [{start: 0, count: idx ? idx.count : pos.count, materialIndex: 0}];
    const P = new Float32Array(pos.count * 3);
    for (let i = 0; i < pos.count; i++) { if (m.isSkinnedMesh) m.getVertexPosition(i, v); else v.fromBufferAttribute(pos, i); v.applyMatrix4(m.matrixWorld); P[i*3] = v.x; P[i*3+1] = v.y; P[i*3+2] = v.z; }
    const I = new Uint32Array(idx ? idx.count : pos.count); for (let i = 0; i < I.length; i++) I[i] = idx ? idx.getX(i) : i;
    const enc = (ta) => { const u = new Uint8Array(ta.buffer); let s = ''; for (let i = 0; i < u.length; i += 32768) s += String.fromCharCode.apply(null, u.subarray(i, i + 32768)); return btoa(s); };
    const chain = []; let n = m; while (n && chain.length < 6) { chain.push(n.name || n.type); n = n.parent; }
    out.push({ name: m.name, chain: chain.join('<'), uuid: m.uuid, visible: visChain(m), renderOrder: m.renderOrder,
      groups: groups.map(gr => { const mt = mats[gr.materialIndex] || mats[0]; return { start: gr.start, count: gr.count, mat: mt ? (mt.name || mt.type) : '', type: mt ? mt.type : '',
        transparent: mt ? !!mt.transparent : false, depthWrite: mt ? mt.depthWrite : true, depthTest: mt ? mt.depthTest : true, po: mt ? !!mt.polygonOffset : false,
        pof: mt ? mt.polygonOffsetFactor : 0, pou: mt ? mt.polygonOffsetUnits : 0, side: mt ? mt.side : 0, alphaTest: mt ? mt.alphaTest : 0, opacity: mt ? mt.opacity : 1 }; }),
      P: enc(P), I: enc(I) });
  }
  return out; })"""
async def go(p):
    t = T(p, query='startY=-172', vw=640, vh=360)
    await t.open(start=True)
    await t.ev(NOLOOP)
    cams = await t.ev("(()=>{const g=__game; return {main:[g.camera.near,g.camera.far,g.camera.fov], vm: g.vmCam?[g.vmCam.near,g.vmCam.far]:null, rear: g.rearCam?[g.rearCam.near,g.rearCam.far]:null, log: !!g.renderer.capabilities.logarithmicDepthBuffer, depthBits: (()=>{const gl=g.renderer.getContext(); return gl.getParameter(gl.DEPTH_BITS)})(), npcs: (g.npcs||[]).length, actors: Object.keys(g.actors||{})}})()")
    print('CAMS', cams, flush=True)
    json.dump(cams, open(f'{OUT}/cams.json', 'w'))
    for which in sys.argv[1:]:
        d = await t.ev(DUMP, which)
        json.dump(d, open(f'{OUT}/{which}.json', 'w'))
        print(which, len(d), 'meshes', sum(len(base64.b64decode(x['I']))//12 for x in d), 'tris', flush=True)
    await t.close()
run(go)

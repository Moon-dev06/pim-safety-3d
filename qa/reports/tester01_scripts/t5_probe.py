# รอบ 5: ตรวจว่าฉาก v9 ในเกมมีวงคันหินรอบเสากลางช่องกลับรถ + เสาป้ายทางม้าลาย Y 1.2 จริง (อ่าน vertex จากฉากที่โหลดในเกม)
from t5lib import *
SCAN = r"""(() => { const g = __game; const V = g.player.position.constructor; const ring = [], pole = [], names = {};
  g.scene.updateMatrixWorld(true);
  g.scene.traverse(o => { if (!o.isMesh || !o.geometry || !o.geometry.attributes.position) return; const pa = o.geometry.attributes.position; const v = new V();
    for (let i = 0; i < pa.count; i++) { v.fromBufferAttribute(pa, i).applyMatrix4(o.matrixWorld); const X = v.x, Y = -v.z, Z = v.y;
      const dc = Math.hypot(X - 7.6, Y - 20.7);
      if (dc > 0.9 && dc < 1.6 && Z < 0.6) { ring.push([+dc.toFixed(3), +Z.toFixed(3)]); names[o.name] = (names[o.name] || 0) + 1; }
      if (Math.hypot(X + 8.2, Y - 1.2) < 0.7 && Z < 3.2) { pole.push([+X.toFixed(2), +Y.toFixed(2), +Z.toFixed(2)]); names['pole:' + o.name] = (names['pole:' + o.name] || 0) + 1; } } });
  const rz = ring.filter(p => p[1] > 0.05); const maxR = rz.length ? Math.max(...rz.map(p => p[0])) : null; const maxZ = rz.length ? Math.max(...rz.map(p => p[1])) : null;
  const py = pole.map(p => p[1]); const pz = pole.map(p => p[2]);
  return {ringN: ring.length, ringRaisedN: rz.length, ringMaxR: maxR, ringMaxZ: maxZ, ringHist: [0.95,1.0,1.05,1.1,1.15,1.2,1.25,1.3].map(r => rz.filter(p => p[0] >= r && p[0] < r + 0.05).length),
    poleN: pole.length, poleY: py.length ? [Math.min(...py), Math.max(...py)] : null, poleZ: pz.length ? [Math.min(...pz), Math.max(...pz)] : null, poleX: pole.length ? [Math.min(...pole.map(p=>p[0])), Math.max(...pole.map(p=>p[0]))] : null, names}; })()"""
async def go(p):
    t = await T(p, 'startY=-30').open()
    print('LOAD', round(t.loadT, 1), flush=True)
    print('SCAN', J(await t.ev(SCAN)), flush=True)
    print('API', J(await t.ev("(()=>{const g=__game; return ['resetToChoice','playAnim','beginQuestion','resetLevel','startDrive','syncPlayer','laneCenters','setRiderVisible','updateCamera','buildAnim'].map(k=>[k, typeof g[k]]).concat([['actors', Object.keys(g.actors||{})], ['choices', (g.level&&g.level.choices||[]).map(c=>[c.key,c.actor])]]);})()")), flush=True)
    print('ERRS', t.errs, t.cons[:10])
    await t.close()
run(go)

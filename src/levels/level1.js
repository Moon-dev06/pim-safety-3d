import Path, { Mover } from '../systems/Path.js';
import ScriptedAnim from '../systems/Anim.js';
import { makeSedan, makeBike } from '../world/vehicles.js';
import { LAYOUT } from '../world/World.js';

// ด่าน 1: การกลับรถบริเวณทางแยก (ยูเทิร์นหน้าป้อมตำรวจ)
// ตัวเลือกจาก Storyboard:  A = รถเก๋งจากทางซ้าย (ถูก)  B = มอเตอร์ไซค์ด้านซ้าย  C = รถฝั่งตรงข้ามฝ่าไฟแดง
// เวลาต่างๆ ด้านล่างจูนให้รถมาเจอกันในจังหวะที่เห็นชัด (มี fallbackT กันพลาด)

const PI = Math.PI;
const L = LAYOUT;

export const LEVEL1 = {
  approachZ: -212, // เริ่มชะลอเข้าจุดเสี่ยงอัตโนมัติ
  navZ: -120, // เริ่มบอกระยะ
  keepRightZ: -165, // เริ่มบอก "ชิดขวา"
  // ตามเหตุการณ์ใน Storyboard: จักรยานยนต์หยุดรถเลยเส้น
  freeze: { x: L.lanesX[2], z: L.stopLineZ - 3.5, a: 0 },
  // ขับผ่านอย่างปลอดภัย: หยุดก่อนถึงเส้น
  safeStart: { x: L.lanesX[2], z: L.stopLineZ + 2.5, a: 0 },
  cineCam: { pos: [-3.5, 6.2, -264], look: [0.5, 0, -283] }
};

const START = {
  carLeft: { x: -16, z: L.sideLanesZ.toMain, a: -PI / 2 },
  motoLeft: { x: L.lanesX[1], z: L.stopLineZ - 2.5, a: 0 },
  carOpposite: { x: L.oppLanesX[0], z: L.junctionZ - L.junctionHalf - 3, a: PI }
};

export function createLevel1(scene) {
  const actors = {
    carLeft: makeSedan(0xf2f2f2),
    motoLeft: makeBike({ body: 0x2c7be5, shirt: 0x5b3a29, pants: 0x333333, helmet: 0xffffff }),
    carOpposite: makeSedan(0x34495e)
  };
  for (const a of Object.values(actors)) {
    a.visible = false;
    scene.add(a);
  }

  function place(obj, p) {
    obj.position.set(p.x, 0, p.z);
    obj.rotation.set(0, p.a, 0);
    if (obj.userData.tilt) obj.userData.tilt.rotation.set(0, 0, 0);
  }

  function placeActors() {
    for (const [k, a] of Object.entries(actors)) {
      place(a, START[k]);
      a.visible = true;
    }
  }

  function hideActors() {
    for (const a of Object.values(actors)) a.visible = false;
  }

  // ---------- เส้นทาง ----------
  const playerUturn = (from) => {
    const p = new Path(from.x, from.z, from.a);
    const toTurn = from.z - (L.stopLineZ - 6.5); // ขับตรงไปถึงจุดเริ่มเลี้ยว
    if (toTurn > 0) p.straight(toTurn);
    return p.arc(-L.lanesX[2], PI, 'right').straight(25);
  };
  const carLeftPath = () =>
    new Path(START.carLeft.x, START.carLeft.z, START.carLeft.a).straight(14.5).arc(5, PI / 2, 'right').straight(30);
  const motoLeftPath = () =>
    new Path(START.motoLeft.x, START.motoLeft.z, 0).straight(2).arc(4, PI / 2, 'right').straight(3).arc(3, PI / 2, 'right').straight(25);
  const carOppPath = () => new Path(START.carOpposite.x, START.carOpposite.z, PI).straight(60);

  /**
   * สร้างแอนิเมชันตามตัวเลือก
   * ctx: { player, setLights(ours, opposite), caption(text), onHit(effect) , captions }
   */
  function buildAnim(kind, ctx) {
    const { player } = ctx;
    if (kind === 'B') {
      // B: มอเตอร์ไซค์ด้านซ้ายเลี้ยวขวาตัดหน้า → เฉี่ยว
      return new ScriptedAnim({
        player,
        movers: [
          new Mover(player, playerUturn(LEVEL1.freeze), { speed: 3, delay: 0.3, accelTime: 1 }),
          new Mover(actors.motoLeft, motoLeftPath(), { speed: 5, delay: 0.4, accelTime: 0.8 })
        ],
        hit: { a: player, b: actors.motoLeft, radius: 1.3, effect: 'graze', fallbackT: 3.2 },
        events: [{ t: 0, fn: () => ctx.setLights('green', 'red') }],
        duration: 6,
        holdAfterHit: 1.8,
        onHit: ctx.onHit
      });
    }
    if (kind === 'C') {
      // C: รถฝั่งตรงข้ามฝ่าไฟแดงพุ่งเข้ามาตอนกำลังกลับรถ → ชน
      return new ScriptedAnim({
        player,
        movers: [
          new Mover(player, playerUturn(LEVEL1.freeze), { speed: 3, delay: 0.3, accelTime: 1 }),
          new Mover(actors.carOpposite, carOppPath(), { speed: 12, delay: 2.6, accelTime: 0.8 })
        ],
        hit: { a: player, b: actors.carOpposite, radius: 2.3, effect: 'fall', fallbackT: 5.4 },
        events: [{ t: 0, fn: () => ctx.setLights('green', 'red') }],
        duration: 7,
        holdAfterHit: 1.8,
        onHit: ctx.onHit
      });
    }
    if (kind === 'A') {
      // A (ถูก): กลับรถแล้วถูกรถเก๋งจากทางซ้ายที่เลี้ยวขวาเบียดจนล้ม
      return new ScriptedAnim({
        player,
        movers: [
          new Mover(player, playerUturn(LEVEL1.freeze), { speed: 3, delay: 0.3, accelTime: 1 }),
          new Mover(actors.carLeft, carLeftPath(), { speed: 7, delay: 0.9, accelTime: 1 })
        ],
        hit: { a: player, b: actors.carLeft, radius: 2.4, effect: 'fall', fallbackT: 5.6 },
        events: [
          { t: 0, fn: () => ctx.setLights('green', 'red') },
          { t: 0, fn: () => ctx.caption(ctx.captions[0]) },
          { t: 2.6, fn: () => ctx.caption(ctx.captions[1]) }
        ],
        duration: 8,
        holdAfterHit: 2.4,
        onHit: ctx.onHit
      });
    }
    // safe: หยุดก่อนเส้น รอรถซ้าย-ขวาผ่านไปก่อน แล้วค่อยกลับรถด้วยความเร็วต่ำ
    place(player, LEVEL1.safeStart);
    return new ScriptedAnim({
      player,
      movers: [
        new Mover(actors.carLeft, carLeftPath(), { speed: 7, delay: 0.8, accelTime: 1 }),
        new Mover(actors.motoLeft, motoLeftPath(), { speed: 5, delay: 2.2, accelTime: 0.8 }),
        new Mover(player, playerUturn(LEVEL1.safeStart), { speed: 2.4, delay: 5.2, accelTime: 1.2 })
      ],
      events: [
        { t: 0, fn: () => ctx.setLights('green', 'red') },
        { t: 0, fn: () => ctx.caption(ctx.safeLabel) }
      ],
      duration: 13.5
    });
  }

  return {
    actors,
    placeActors,
    hideActors,
    place,
    buildAnim
  };
}

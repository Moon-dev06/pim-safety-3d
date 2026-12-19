import Path, { Mover } from '../systems/Path.js';
import ScriptedAnim from '../systems/Anim.js';
import { makeSedan, makeBike } from '../world/vehicles.js';
import storyUrl from '../assets/photos/l1_story.jpg';
import choiceUrl from '../assets/photos/l1_choice.jpg';
import lessonUrl from '../assets/photos/l1_lesson.jpg';

// ด่าน 1: การกลับรถบริเวณทางแยก — มุมคนขี่บนภาพจาก Storyboard
// พิกัดทั้งหมดเป็นเมตร วัดจากภาพ (ดู PovStage.imageToGround) กล้องอยู่ที่ (0, 0) หันไป -z
// ตัวเลือกจาก Storyboard:  A = รถเก๋งจากทางซ้าย (ถูก)  B = มอเตอร์ไซค์ด้านซ้าย  C = รถฝั่งตรงข้ามฝ่าไฟแดง

const PI = Math.PI;

export const LEVEL1POV = {
  // ภาพฉาก 3 (เนื้อเรื่อง: ขับทางตรงใต้สะพาน) ใช้ตอนขับ
  story: { url: storyUrl, calib: { hfov: 90, horizon: 0.433, lanes: [-1.3, 1.2] }, lanesX: [-2.6, 0, 2.4] },
  // ภาพฉาก 5 (ทางแยก) ใช้ตอนเข้าจุดเสี่ยง ตั้งคำถาม และเฉลย
  choice: { url: choiceUrl, calib: { hfov: 90, horizon: 0.455, lanes: [-1.22, 1.5] }, lanesX: [-2.9, 0, 2.9] },
  // ภาพฉาก 8 (การ์ดความรู้) — ใช้เป็นพื้นหลัง แล้ววางข้อความทับตรงกรอบเดิม
  lesson: { url: lessonUrl, textBox: [45, 52, 430, 392], next: [288, 452, 462, 493], size: [1096, 614] },
  driveLength: 190, // ระยะขับก่อนถึงทางแยก (ม.)
  approachFrom: 14 // เริ่มชะลอเข้าจุดหยุดจากระยะนี้ (ม.) บนภาพทางแยก
};

// ตำแหน่งรถในภาพฉาก 5 (วัดจากภาพ)
const START = {
  carLeft: { x: -8.1, z: -9.6, a: -PI / 2 + 0.22 },
  motoLeft: { x: -2.6, z: -10.6, a: 0 },
  carOpposite: { x: 3.5, z: -13.4, a: PI }
};

export function createLevel1Pov(scene) {
  const actors = {
    carLeft: makeSedan(0xf2f2f2),
    motoLeft: makeBike({ body: 0x2c7be5, helmet: 0xffffff }),
    carOpposite: makeSedan(0x1c1f26)
  };
  for (const a of Object.values(actors)) {
    a.visible = false;
    a.traverse((o) => { if (o.isMesh) o.castShadow = true; });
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
  // ผู้เล่น: ตรงไปจนถึงหน้าเกาะกลาง แล้วเลี้ยวขวากลับรถ
  const playerUturn = () => new Path(0, 0, 0).straight(9.5).arc(2.9, PI, 'right').straight(20);
  // A: รถจากทางซ้ายออกจากซอย ตัดข้ามหน้า แล้วเลี้ยวขวาเข้าฝั่งตรงข้าม
  const carLeftPath = () => new Path(START.carLeft.x, START.carLeft.z, -PI / 2).straight(9.7).arc(3.2, PI / 2, 'right').straight(25);
  // B: มอเตอร์ไซค์ด้านซ้ายเลี้ยวขวาตัดหน้า
  const motoLeftPath = () => new Path(START.motoLeft.x, START.motoLeft.z, 0).straight(0.8).arc(3.2, PI / 2, 'right').straight(16);
  // C: รถฝั่งตรงข้ามวิ่งตรงฝ่าไฟแดงเข้าทางแยก
  const carOppPath = () => new Path(START.carOpposite.x + 1.2, START.carOpposite.z - 24, PI).straight(60);

  // รถที่ไม่ใช่ต้นเหตุ: วิ่งต่อไปตามปกติ (ไม่ขวางทางกลับรถ)
  const oppPass = () => new Mover(actors.carOpposite, new Path(START.carOpposite.x, START.carOpposite.z, PI).straight(40), { speed: 6, delay: 0, accelTime: 1 });
  const motoAhead = () => new Mover(actors.motoLeft, new Path(START.motoLeft.x, START.motoLeft.z, 0).straight(40), { speed: 5, delay: 0, accelTime: 1 });

  /** ctx: { player, caption(text), captions, safeLabel, onHit(effect) } */
  function buildAnim(kind, ctx) {
    const { player } = ctx;
    if (kind === 'B') {
      return new ScriptedAnim({
        player,
        movers: [
          new Mover(player, playerUturn(), { speed: 3.4, delay: 0.2, accelTime: 1 }),
          new Mover(actors.motoLeft, motoLeftPath(), { speed: 4.6, delay: 1.2, accelTime: 0.8 }),
          oppPass()
        ],
        hit: { a: player, b: actors.motoLeft, radius: 1.4, effect: 'graze', fallbackT: 4.6 },
        duration: 7,
        holdAfterHit: 1.8,
        onHit: ctx.onHit
      });
    }
    if (kind === 'C') {
      place(actors.carOpposite, { x: START.carOpposite.x + 1.2, z: START.carOpposite.z - 24, a: PI });
      return new ScriptedAnim({
        player,
        movers: [
          new Mover(player, playerUturn(), { speed: 3.4, delay: 0.2, accelTime: 1 }),
          new Mover(actors.carOpposite, carOppPath(), { speed: 13, delay: 2.6, accelTime: 0.6 }),
          motoAhead()
        ],
        hit: { a: player, b: actors.carOpposite, radius: 2.4, effect: 'fall', fallbackT: 5.3 },
        duration: 8,
        holdAfterHit: 1.8,
        onHit: ctx.onHit
      });
    }
    if (kind === 'A') {
      return new ScriptedAnim({
        player,
        movers: [
          new Mover(player, playerUturn(), { speed: 3.4, delay: 0.2, accelTime: 1 }),
          new Mover(actors.carLeft, carLeftPath(), { speed: 6, delay: 1.9, accelTime: 1 }),
          oppPass(),
          motoAhead()
        ],
        hit: { a: player, b: actors.carLeft, radius: 2.3, effect: 'fall', fallbackT: 4.6 },
        events: [
          { t: 0, fn: () => ctx.caption(ctx.captions[0]) },
          { t: 3.2, fn: () => ctx.caption(ctx.captions[1]) }
        ],
        duration: 9,
        holdAfterHit: 2.4,
        onHit: ctx.onHit
      });
    }
    // safe: หยุดรอให้รถซ้าย-ขวาผ่านไปก่อน แล้วค่อยเคลื่อนตัวเข้าทางแยกช้าๆ เพื่อกลับรถ
    return new ScriptedAnim({
      player,
      movers: [
        new Mover(actors.carLeft, carLeftPath(), { speed: 6, delay: 0.6, accelTime: 1 }),
        new Mover(actors.motoLeft, motoLeftPath(), { speed: 4.6, delay: 2.4, accelTime: 0.8 }),
        oppPass(),
        new Mover(player, playerUturn(), { speed: 2.6, delay: 6.2, accelTime: 1.2 })
      ],
      events: [{ t: 0, fn: () => ctx.caption(ctx.safeLabel) }],
      duration: 12.5
    });
  }

  return { actors, placeActors, hideActors, place, buildAnim };
}

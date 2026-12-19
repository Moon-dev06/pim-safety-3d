import * as THREE from 'three';
import { instance } from './assets.js';
import { wrapModel, splitWheels, addHelmet } from './vehicles.js';

/**
 * รถผู้เล่นชุดใหม่ (dev03 r2): สกู๊ตเตอร์ "Vespa / scooter" (henriid, CC BY-NC 4.0) + คนขี่ Remy (Mixamo)
 * - โมเดลรถเตรียมใน Blender แล้ว (qa/dev03/r2/build): ล้อแยก wheel_front/rear, กระจก mirror_body_L/R + mirror_glass_L/R,
 *   หน้าปัด gauge_face, จุดอ้างอิง grip_L/R, seat_top, floor_L/R
 * - คนขี่ไม่มีแอนิเมชันมาในไฟล์ (T-pose) -> จัดท่านั่งขี่ด้วยกระดูกในโค้ดนี้ (IK แขนจับปลอกแฮนด์, IK ขาวางบนพื้นรถ)
 *   และให้เกมขับได้ตลอด: เท้าซ้ายแตะพื้นเมื่อรถหยุด, หัวตั้งตรงขึ้นเล็กน้อยเมื่อรถเอียง
 * พิกัดทั้งหมดในไฟล์นี้เป็นพิกัดของตัวรถ (หน้า = -z, ขึ้น = +y, ขวา = +x) หน่วยเมตร
 */

const _a = new THREE.Vector3();
const _q = new THREE.Quaternion();
const wpos = (o, v = new THREE.Vector3()) => o.getWorldPosition(v);

/** หมุนกระดูกด้วยการหมุนในพิกัดโลก dq (รอบจุดข้อต่อของกระดูกเอง) */
function rotWorld(bone, dq) {
  const bw = bone.getWorldQuaternion(new THREE.Quaternion());
  const pw = bone.parent.getWorldQuaternion(new THREE.Quaternion());
  bone.quaternion.copy(pw.invert().multiply(dq.clone().multiply(bw)));
  bone.updateMatrixWorld(true);
}
/** หมุนกระดูกให้ทิศ (ข้อต่อ -> ข้อต่อลูก) ชี้ไปทาง dir (พิกัดโลก) */
function aim(bone, child, dir) {
  bone.updateMatrixWorld(true);
  const cur = wpos(child).sub(wpos(bone)).normalize();
  rotWorld(bone, new THREE.Quaternion().setFromUnitVectors(cur, dir.clone().normalize()));
}
/** หมุนกระดูกด้วยเวกเตอร์สองตัว: ทิศหลัก (bone->child) ไป P และทิศรอง (refA->refB) ไป S (กันข้อมือ/แขนบิดผิดทาง) */
function orient(bone, child, refA, refB, P, S) {
  bone.updateMatrixWorld(true);
  const p = wpos(child).sub(wpos(bone)).normalize();
  const s = wpos(refB).sub(wpos(refA)); s.addScaledVector(p, -s.dot(p)).normalize();
  const Pn = P.clone().normalize();
  const Sn = S.clone().addScaledVector(Pn, -S.dot(Pn)).normalize();
  const q0 = new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(p, s, p.clone().cross(s)));
  const q1 = new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(Pn, Sn, Pn.clone().cross(Sn)));
  rotWorld(bone, q1.multiply(q0.invert()));
}
/** IK สองท่อน (พิกัดโลก): ปลาย end ไปที่ target, ข้อพับ (ศอก/เข่า) หันไปทาง pole */
function ik2(upper, lower, end, target, pole) {
  upper.updateMatrixWorld(true);
  const S = wpos(upper), L = wpos(lower), E = wpos(end);
  const a = S.distanceTo(L), b = L.distanceTo(E);
  const dir = target.clone().sub(S);
  const d = Math.min(dir.length(), (a + b) * 0.999);
  dir.normalize();
  const x = (a * a - b * b + d * d) / (2 * d), h = Math.sqrt(Math.max(0, a * a - x * x));
  const tp = pole.clone().sub(S); tp.addScaledVector(dir, -tp.dot(dir)).normalize();
  const K = S.clone().addScaledVector(dir, x).addScaledVector(tp, h);
  aim(upper, lower, K.sub(S));
  aim(lower, end, S.clone().addScaledVector(dir, d).sub(wpos(lower)));
}

// ---- ค่าท่านั่ง (ปรับจากภาพ) ----
export const RIDE = {
  hipUp: 0.085, // ข้อสะโพกสูงกว่าผิวเบาะ
  hipZ: 0.30, // ตำแหน่งนั่งบนเบาะ (ห่างจากกลางรถไปทางท้าย)
  lean: [0.10, 0.17, 0.2], // เอนตัวไปข้างหน้า (เรเดียน) ของ Spine, Spine1, Spine2
  neck: 0.02,
  wristBack: 0.085, wristUp: 0.032, // ข้อมืออยู่หลัง-เหนือแกนปลอกแฮนด์
  curl: [1.05, 1.15, 0.75], // งอนิ้วรอบปลอกแฮนด์ (ข้อ 1-3)
  ankleUp: 0.085, feetX: 0.11, feetZ: -0.03, kneeOut: 0.08, // เข่าหุบอยู่หลังบังลม (เดิมกางออกนอกตัวรถ)
  helmetScale: 0.93, helmetDown: 0.012,
  footLean: 0.075, // รถเอียงเข้าหาเท้าที่แตะพื้นตอนหยุด (เรเดียน)
  groundAnkle: 0.115, // ข้อเท้าเหนือถนนตอนแตะพื้น (ตรวจตัวเลข: 0.085 พื้นรองเท้าจมถนน 2.8 ซม.)
  wheelR: 0.202 // รัศมียางจริงของโมเดล (Blender) — splitWheels วัดได้ 0.18 จากกรอบที่ตัดขอบ ทำให้ล้อหมุนเร็วเกิน ~10%
};

export class RiderRig {
  /**
   * @param rider  คนขี่ (instance('remy'))
   * @param space  กลุ่มที่ rider อยู่ (พิกัดตัวรถ)
   * @param refs   { gripL, gripR, seat, floorL, floorR } (Vector3 พิกัดตัวรถ)
   * @param ground กลุ่มพิกัดที่พื้นอยู่ที่ y=0 (tilt) ใช้วางเท้าแตะพื้น
   */
  constructor(rider, space, refs, ground) {
    this.rider = rider; this.space = space; this.refs = refs; this.ground = ground;
    const B = {};
    rider.traverse((c) => { if (c.isBone) { B[c.name.replace(/_\d+$/, '')] = c; c.userData.rest = c.quaternion.clone(); } });
    this.B = B;
    this.footW = 0; this.phi = 0; this._last = null; this._lp = null; this.speed = 0;
    // ทิศของหัวตอนยืนตรง (ใช้คืนให้หน้ามองตรงไปข้างหน้าหลังเอนตัว)
    space.updateWorldMatrix(true, true);
    this.headRest = this.toLocalDir(wpos(B.HeadTop_End).sub(wpos(B.Head)));
    // วางสะโพกบนเบาะ
    const hip = space.worldToLocal(wpos(B.Hips));
    const want = new THREE.Vector3(0, refs.seat.y + RIDE.hipUp, RIDE.hipZ);
    rider.position.add(want.sub(hip));
    this.pose(0, 0);
  }
  toWorldDir(v) { return v.clone().transformDirection(this.space.matrixWorld); }
  toLocalDir(v) { return v.clone().transformDirection(new THREE.Matrix4().copy(this.space.matrixWorld).invert()); }
  P(v) { return this.space.localToWorld(v.clone()); }

  /** จัดท่าทั้งตัวใหม่ footW: 0 = เท้าบนพื้นรถ, 1 = เท้าซ้ายแตะถนน ; phi = มุมเอียงรถ (ใช้ตั้งหัวให้ตรงขึ้น) */
  pose(footW = 0, phi = 0) {
    const B = this.B, R = this.refs, W = (x, y, z) => this.toWorldDir(new THREE.Vector3(x, y, z));
    this.space.updateWorldMatrix(true, true);
    for (const b of Object.values(B)) b.quaternion.copy(b.userData.rest);
    this.rider.updateMatrixWorld(true);
    // ลำตัวเอนไปข้างหน้าเล็กน้อย
    const sp = [[B.Spine, B.Spine1], [B.Spine1, B.Spine2], [B.Spine2, B.Neck]];
    sp.forEach(([b, c], i) => aim(b, c, W(0, Math.cos(RIDE.lean[i]), -Math.sin(RIDE.lean[i]))));
    aim(B.Neck, B.Head, W(0, Math.cos(RIDE.neck), -Math.sin(RIDE.neck)));
    // หัวตั้ง มองตรงไปข้างหน้า (ทิศเดียวกับตอนยืน) + ตั้งตรงขึ้นครึ่งหนึ่งของมุมเอียงรถ
    aim(B.Head, B.HeadTop_End, this.toWorldDir(this.headRest));
    if (phi) rotWorld(B.Head, _q.setFromAxisAngle(W(0, 0, 1), phi * 0.5));
    // แขน: ข้อมือหลัง-เหนือปลอกแฮนด์ แล้วหมุนมือคว่ำลงจับรอบปลอกแฮนด์
    for (const [s, g, sx] of [['Left', R.gripL, -1], ['Right', R.gripR, 1]]) {
      const inward = new THREE.Vector3(-sx * 0.12, 0.054, -0.076).normalize(); // แกนปลอกแฮนด์ชี้เข้ากลางรถ (จากโมเดล)
      const wrist = g.clone().add(new THREE.Vector3(0, RIDE.wristUp, RIDE.wristBack));
      const sh = this.space.worldToLocal(wpos(B[`${s}Arm`]));
      const pole = sh.clone().add(new THREE.Vector3(sx * 0.5, -0.35, 0.25));
      ik2(B[`${s}Arm`], B[`${s}ForeArm`], B[`${s}Hand`], this.P(wrist), this.P(pole));
      // แขนท่อนล่าง: นิ้วโป้งชี้เข้ากลางรถ (คว่ำมือ) — ลดการบิดที่ข้อมือ
      orient(B[`${s}ForeArm`], B[`${s}Hand`], B[`${s}Hand`], B[`${s}HandThumb1`], wpos(B[`${s}Hand`]).sub(wpos(B[`${s}ForeArm`])), W(-sx, 0.35, -0.2));
      const knuckle = g.clone().add(new THREE.Vector3(0, 0.024, -0.012));
      orient(B[`${s}Hand`], B[`${s}HandMiddle1`], B[`${s}HandPinky1`], B[`${s}HandIndex1`], this.P(knuckle).sub(wpos(B[`${s}Hand`])), this.toWorldDir(inward));
      // งอนิ้วรอบปลอกแฮนด์
      for (const f of ['Index', 'Middle', 'Ring', 'Pinky']) {
        for (let k = 1; k <= 3; k++) {
          const b = B[`${s}Hand${f}${k}`], c = B[`${s}Hand${f}${k + 1}`];
          if (!b || !c) continue;
          const fd = wpos(c).sub(wpos(b)).normalize();
          const ax = fd.clone().cross(W(0, -1, 0)).normalize();
          rotWorld(b, _q.setFromAxisAngle(ax, RIDE.curl[k - 1] * (f === 'Pinky' ? 1.1 : 1)));
        }
      }
      // นิ้วโป้งอ้อมใต้ปลอกแฮนด์ด้านใน
      const t1 = B[`${s}HandThumb1`], t2 = B[`${s}HandThumb2`], t3 = B[`${s}HandThumb3`];
      if (t1 && t2) {
        const tt = g.clone().addScaledVector(inward, 0.035).add(new THREE.Vector3(0, -0.012, 0.012));
        aim(t1, t2, this.P(tt).sub(wpos(t1)));
        if (t3) { const fd = wpos(t3).sub(wpos(t2)).normalize(); rotWorld(t2, _q.setFromAxisAngle(fd.clone().cross(W(0, -1, 0)).normalize(), 0.5)); }
      }
    }
    // ขา: ข้อเท้าวางบนพื้นรถ ; เท้าซ้ายแตะถนนเมื่อหยุด (footW)
    const e = footW * footW * (3 - 2 * footW);
    for (const [s, fl, sx] of [['Left', R.floorL, -1], ['Right', R.floorR, 1]]) {
      const ride = new THREE.Vector3(sx * RIDE.feetX, fl.y + RIDE.ankleUp, fl.z + RIDE.feetZ);
      let tgt = this.P(ride), dirFoot = W(0, -0.5 - 0.1 * (s === 'Left' ? e : 0), -0.86), poleL = new THREE.Vector3(sx * RIDE.kneeOut, 0.5, -1);
      if (s === 'Left' && e > 0) {
        // จุดแตะถนน (พิกัดพื้น: y = 0) ข้างรถด้านซ้าย ช่วงกลางพื้นรถ — ยกเท้าเป็นโค้งไม่ให้ทะลุบังลมข้าง
        const gp = this.ground.localToWorld(new THREE.Vector3(-0.33, RIDE.groundAnkle, fl.z + 0.06));
        tgt = tgt.clone().lerp(gp, e);
        tgt.addScaledVector(W(0, 1, 0), Math.sin(Math.PI * e) * 0.07);
        tgt.addScaledVector(W(-1, 0, 0), Math.sin(Math.PI * e) * 0.06);
        poleL = poleL.lerp(new THREE.Vector3(-0.6, 0.2, -1), e);
      }
      const hip = this.space.worldToLocal(wpos(B[`${s}UpLeg`]));
      ik2(B[`${s}UpLeg`], B[`${s}Leg`], B[`${s}Foot`], tgt, this.P(hip.clone().add(poleL)));
      aim(B[`${s}Foot`], B[`${s}ToeBase`], dirFoot);
    }
    this.rider.updateMatrixWorld(true);
    this._last = { footW, phi };
  }

  /** ตำแหน่งตา (กลางระหว่างกระดูกตา) ในพิกัดตัวรถ */
  eye() {
    const B = this.B;
    return this.space.worldToLocal(wpos(B.LeftEye).add(wpos(B.RightEye)).multiplyScalar(0.5));
  }

  /** เรียกทุกเฟรม: หาความเร็วจากการเคลื่อนที่จริงของรถ แล้วค่อยๆ วาง/ยกเท้า ; fallen = ห้ามวางเท้า */
  update(dt, { fallen = false, phi = 0 } = {}) {
    const p = wpos(this.ground);
    if (this._lp && dt > 0) {
      const v = p.distanceTo(this._lp) / dt;
      this.speed += (v - this.speed) * Math.min(1, dt * 6);
    }
    this._lp = p.clone();
    const want = !fallen && this.speed < 1.0 ? 1 : 0;
    const step = dt * (want ? 2.2 : 3.0);
    this.footW = THREE.MathUtils.clamp(this.footW + Math.sign(want - this.footW) * step, 0, 1);
    if (Math.abs(this.footW - want) < step) this.footW = want;
    this.space.rotation.z = RIDE.footLean * (this.footW * this.footW * (3 - 2 * this.footW));
    const L = this._last;
    if (!L || Math.abs(L.footW - this.footW) > 1e-3 || Math.abs(L.phi - phi) > 0.01) this.pose(this.footW, phi);
  }
}

/** หาจุดอ้างอิงในโมเดลรถ (ชื่อ node จาก Blender) เป็นพิกัดของกลุ่ม space */
function refPoint(model, space, name, fallback) {
  const o = model.getObjectByName(name);
  if (!o) return fallback.clone();
  space.updateWorldMatrix(true, true);
  return space.worldToLocal(wpos(o));
}

/**
 * สร้างรถผู้เล่น + คนขี่
 * pov: true = ชุดสำหรับมุมคนขี่ (ไม่ใส่หมวก, ยุบหัวคนขี่, ไม่ลงทะเบียนล้อหมุน)
 */
export function makePlayerScooter({ pov = false } = {}) {
  const model = instance('pvespa');
  const g = wrapModel(model);
  const tilt = g.userData.tilt;
  // กลุ่มเอียงย่อยสำหรับ "เอียงรถเข้าหาเท้าที่แตะพื้น" (ไม่ยุ่งกับ tilt ที่เกมใช้เอียงตอนขี่/ล้ม)
  const lean2 = new THREE.Group(); lean2.name = 'footLean';
  tilt.remove(model); lean2.add(model); tilt.add(lean2);
  g.userData.lean2 = lean2;
  model.traverse((o) => { if (o.isMesh) { o.castShadow = !pov; o.receiveShadow = !pov; } });
  if (!pov) {
    splitWheels(g, (o) => /^wheel_(front|rear)/.test(o.name), false);
    for (const w of g.userData.spin || []) w.userData.r = RIDE.wheelR;
  }
  const refs = {
    gripL: refPoint(model, lean2, 'grip_L', new THREE.Vector3(-0.31, 0.91, -0.21)),
    gripR: refPoint(model, lean2, 'grip_R', new THREE.Vector3(0.31, 0.91, -0.21)),
    seat: refPoint(model, lean2, 'seat_top', new THREE.Vector3(0, 0.75, 0.5)),
    floorL: refPoint(model, lean2, 'floor_L', new THREE.Vector3(-0.12, 0.2, -0.1)),
    floorR: refPoint(model, lean2, 'floor_R', new THREE.Vector3(0.12, 0.2, -0.1))
  };
  g.userData.refs = refs;
  const rider = instance('remy');
  if (rider) {
    rider.traverse((o) => { if (o.isMesh) { o.castShadow = !pov; o.frustumCulled = false; } });
    lean2.add(rider);
    const rig = new RiderRig(rider, lean2, refs, tilt);
    g.userData.rider = rider;
    g.userData.riderRig = rig;
    if (!pov) {
      addHelmet(rider, { head: rig.B.Head, head_end: rig.B.HeadTop_End }, 0x1b1c1f, true, rig.B.Head);
      // หัวของ Remy เล็กกว่าโมเดลคนเดิม (Eric) -> ย่อหมวกลงเล็กน้อยและเลื่อนลงให้ครอบถึงคาง (ภาพทดสอบ: เดิมดูเป็นลูกบอลใหญ่ลอยเหนือคอ)
      const h = rig.B.Head.children[rig.B.Head.children.length - 1];
      if (h && !h.isBone) {
        h.scale.multiplyScalar(RIDE.helmetScale);
        const wp = h.getWorldPosition(new THREE.Vector3()); wp.y -= RIDE.helmetDown;
        h.position.copy(rig.B.Head.worldToLocal(wp));
        h.name = 'helmet';
      }
    }
  }
  g.userData.size = { w: 0.8, h: 1.85, l: g.userData.size.l };
  return g;
}

/** หน้าปัดเรือนไมล์ของเกม (0-120 กม./ชม. เข็มแดง) วางทับตำแหน่งหน้าปัดของโมเดล (ซ่อนหน้าปัดเดิมที่มีเข็มพิมพ์ตายตัว) */
export function fitGauge(model, parent) {
  const face = model.getObjectByName('gauge_face');
  if (!face || !face.isMesh) return null;
  parent.updateWorldMatrix(true, true);
  const inv = new THREE.Matrix4().copy(parent.matrixWorld).invert();
  const m = new THREE.Matrix4().multiplyMatrices(inv, face.matrixWorld);
  const pa = face.geometry.attributes.position, ix = face.geometry.index;
  const v0 = new THREE.Vector3(), v1 = new THREE.Vector3(), v2 = new THREE.Vector3(), n = new THREE.Vector3(), c = new THREE.Vector3();
  const pts = [];
  for (let i = 0; i < pa.count; i++) pts.push(new THREE.Vector3().fromBufferAttribute(pa, i).applyMatrix4(m));
  pts.forEach((p) => c.add(p)); c.divideScalar(pts.length);
  const tri = ix ? ix.count / 3 : pa.count / 3;
  for (let t = 0; t < tri; t++) {
    const [a, b, d] = [0, 1, 2].map((k) => (ix ? ix.getX(t * 3 + k) : t * 3 + k));
    v0.copy(pts[a]); v1.copy(pts[b]); v2.copy(pts[d]);
    n.add(v1.sub(v0).cross(v2.sub(v0)));
  }
  n.normalize();
  if (n.y < 0) n.negate(); // หน้าปัดหันขึ้นหาผู้ขี่
  let r = 0; pts.forEach((p) => { r = Math.max(r, p.clone().sub(c).addScaledVector(n, -p.clone().sub(c).dot(n)).length()); });
  face.visible = false;
  return { center: c, normal: n, r };
}

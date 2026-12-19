import * as THREE from 'three';
import { instance, animationsOf } from '../world/assets.js';

// ตัวรถผู้เล่นในมุมคนขี่: สกู๊ตเตอร์สีเหลือง (น้องเหลือง) + กระจกกลม + มือใส่ถุงมือจับแฮนด์
// ตำแหน่งแฮนด์ของโมเดล (ม.) วัดจากโมเดลหลังจัดให้ตรงแล้ว
export const GRIP = { x: 0.231, y: 0.957, z: -0.255 };
const BAR_SHIFT = 0.045; // แฮนด์ของโมเดลเยื้องซ้ายหลังจัดตรง

const LEATHER = new THREE.MeshStandardMaterial({ color: 0x1b1b1d, roughness: 0.55, metalness: 0.05 });
const LEATHER2 = new THREE.MeshStandardMaterial({ color: 0x2a2a2e, roughness: 0.75 });
const SLEEVE = new THREE.MeshStandardMaterial({ color: 0x222833, roughness: 0.9 });
const CHROME = new THREE.MeshStandardMaterial({ color: 0xd9dde2, roughness: 0.12, metalness: 1 });
const HOUSING = new THREE.MeshStandardMaterial({ color: 0x111113, roughness: 0.4, metalness: 0.2 });

/** ถุงมือกำแฮนด์ (side = -1 ซ้าย, 1 ขวา) วางที่จุดศูนย์กลางของปลอกแฮนด์ */
function makeGlove(side) {
  const g = new THREE.Group();
  const r = 0.019; // รัศมีปลอกแฮนด์
  // นิ้ว 4 นิ้วงอรอบปลอกแฮนด์ (เห็นจากด้านบน-หน้า)
  for (let i = 0; i < 4; i++) {
    const f = new THREE.Group();
    const seg = new THREE.Mesh(new THREE.CapsuleGeometry(0.0105, 0.03, 6, 10), LEATHER);
    seg.position.set(0, r + 0.012, -0.004);
    seg.rotation.x = Math.PI / 2 - 0.35;
    const tip = new THREE.Mesh(new THREE.CapsuleGeometry(0.0098, 0.022, 6, 10), LEATHER);
    tip.position.set(0, 0.0, -(r + 0.014));
    tip.rotation.x = 0.1;
    f.add(seg, tip);
    f.position.x = side * (-0.028 + i * 0.0215) * -1;
    g.add(f);
  }
  // หลังมือ + สนับข้อนิ้ว
  const back = new THREE.Mesh(new THREE.SphereGeometry(0.05, 20, 14), LEATHER);
  back.scale.set(1.15, 0.62, 1.05);
  back.position.set(-side * 0.005, r + 0.028, 0.035);
  back.rotation.x = -0.35;
  g.add(back);
  const knuckle = new THREE.Mesh(new THREE.BoxGeometry(0.085, 0.016, 0.032), LEATHER2);
  knuckle.position.set(0, r + 0.034, 0.008);
  knuckle.rotation.x = -0.4;
  g.add(knuckle);
  // นิ้วโป้งด้านใน
  const thumb = new THREE.Mesh(new THREE.CapsuleGeometry(0.011, 0.04, 6, 10), LEATHER);
  thumb.position.set(side * 0.045, r * 0.2, 0.012);
  thumb.rotation.set(0.4, 0, side * 1.25);
  g.add(thumb);
  // ข้อมือ + แขนเสื้อ ยื่นลงไปหาผู้ขับ
  const cuff = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.043, 0.07, 18), LEATHER2);
  cuff.position.set(side * 0.005, r + 0.012, 0.1);
  cuff.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), new THREE.Vector3(-side * 0.16, 0.23, -0.3).normalize());
  g.add(cuff);
  // แขนท่อนล่าง: จากข้อมือลงไปด้านหลัง-ออกด้านข้าง (ข้อศอกอยู่นอกจอ)
  const sleeve = new THREE.Mesh(new THREE.CylinderGeometry(0.036, 0.05, 0.42, 20, 1, false), SLEEVE);
  const wrist = new THREE.Vector3(side * 0.01, r - 0.005, 0.105);
  const elbow = new THREE.Vector3(side * 0.2, -0.3, 0.36);
  sleeve.position.copy(wrist).lerp(elbow, 0.5);
  sleeve.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), wrist.clone().sub(elbow).normalize());
  g.add(sleeve);
  g.traverse((o) => { if (o.isMesh) o.castShadow = true; });
  return g;
}

/** กระจกมองหลังทรงกลม */
function makeMirror(side, reflectTex) {
  const g = new THREE.Group();
  const top = new THREE.Vector3(side * 0.24, 0.2, 0.03);
  const stalk = new THREE.Mesh(new THREE.CylinderGeometry(0.006, 0.006, top.length(), 8), CHROME);
  stalk.position.copy(top).multiplyScalar(0.5);
  stalk.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), top.clone().normalize());
  g.add(stalk);
  const head = new THREE.Group();
  head.position.copy(top).add(new THREE.Vector3(side * 0.03, 0.05, 0));
  const shell = new THREE.Mesh(new THREE.CylinderGeometry(0.056, 0.056, 0.026, 32), HOUSING);
  shell.rotation.x = Math.PI / 2;
  head.add(shell);
  const glassMat = reflectTex
    ? new THREE.MeshBasicMaterial({ map: reflectTex, toneMapped: false })
    : new THREE.MeshStandardMaterial({ color: 0x9aa4ad, roughness: 0.05, metalness: 1 });
  const glass = new THREE.Mesh(new THREE.CircleGeometry(0.049, 32), glassMat);
  glass.position.z = 0.0145;
  head.add(glass);
  head.rotation.y = side * 0.25;
  g.add(head);
  g.userData.glass = glass;
  return g;
}

/** ภาพสะท้อนในกระจก: ใช้ส่วนของภาพฉากกลับซ้ายขวา (ให้ความรู้สึกเห็นถนนด้านหลัง) */
function mirrorTexture(srcTex, side) {
  const t = srcTex.clone();
  t.colorSpace = THREE.SRGBColorSpace;
  t.wrapS = THREE.RepeatWrapping;
  t.repeat.set(-0.28, 0.32);
  t.offset.set(side < 0 ? 0.42 : 0.86, 0.36);
  t.needsUpdate = true;
  return t;
}

export function buildRig(stage, plateTex) {
  const v = instance('vespa');
  if (!v) return null;
  // ลบกระจกเดิมของโมเดล (มีข้างเดียว) แล้วใส่กระจกกลมเองทั้งสองข้าง
  v.traverse((m) => {
    if (!m.isMesh) return;
    const g = m.geometry;
    const pos = g.attributes.position;
    if (!pos || g.index) return;
    m.updateMatrixWorld(true);
    const inv = new THREE.Matrix4().copy(m.matrixWorld).invert();
    const p = new THREE.Vector3();
    const keep = [];
    v.updateMatrixWorld(true);
    for (let i = 0; i < pos.count; i += 3) {
      let cx = 0, cy = 0;
      for (let k = 0; k < 3; k++) {
        p.fromBufferAttribute(pos, i + k).applyMatrix4(m.matrixWorld);
        cx += p.x / 3; cy += p.y / 3;
      }
      const drop = cx < -0.285 && cy > 0.95;
      if (!drop) keep.push(i);
    }
    if (keep.length * 3 === pos.count) return;
    const ng = new THREE.BufferGeometry();
    for (const [k, a] of Object.entries(g.attributes)) {
      const n = a.itemSize;
      const arr = new a.array.constructor(keep.length * 3 * n);
      keep.forEach((i, j) => arr.set(a.array.subarray(i * n, (i + 3) * n), j * 3 * n));
      ng.setAttribute(k, new THREE.BufferAttribute(arr, n, a.normalized));
    }
    void inv;
    m.geometry = ng;
  });
  v.position.x = BAR_SHIFT;
  stage.rig.add(v);
  for (const side of [-1, 1]) {
    const m = makeMirror(side, plateTex ? mirrorTexture(plateTex, side) : null);
    m.position.set(side * (GRIP.x - 0.08), GRIP.y + 0.03, GRIP.z + 0.03);
    stage.rig.add(m);
  }
  const arms = buildArms(stage);
  if (!arms) {
    for (const side of [-1, 1]) {
      const gl = makeGlove(side);
      gl.position.set(side * GRIP.x, GRIP.y + 0.005, GRIP.z - 0.005);
      stage.rig.add(gl);
    }
  }
  return v;
}

// ---------- แขน FPS (โมเดล Hand With Gloves) + IK สองท่อนให้มือจับแฮนด์พอดี ----------
const _a = new THREE.Vector3();
const _b = new THREE.Vector3();

/** หมุนกระดูก bone ให้ child ชี้ไปที่จุด target (พิกัดโลก) */
function aimWorld(bone, child, target) {
  bone.updateWorldMatrix(true, true);
  const p = bone.getWorldPosition(new THREE.Vector3());
  const cur = child.getWorldPosition(new THREE.Vector3()).sub(p).normalize();
  const want = target.clone().sub(p).normalize();
  const dq = new THREE.Quaternion().setFromUnitVectors(cur, want);
  const bw = bone.getWorldQuaternion(new THREE.Quaternion());
  const pw = bone.parent.getWorldQuaternion(new THREE.Quaternion());
  bone.quaternion.copy(pw.invert().multiply(dq.multiply(bw)));
  bone.updateWorldMatrix(false, true);
}

function ik(upper, lower, hand, target, pole) {
  upper.updateWorldMatrix(true, true);
  const S = upper.getWorldPosition(new THREE.Vector3());
  const L = lower.getWorldPosition(new THREE.Vector3());
  const H = hand.getWorldPosition(new THREE.Vector3());
  const a = S.distanceTo(L);
  const b = L.distanceTo(H);
  const dir = target.clone().sub(S);
  const d = Math.min(dir.length(), (a + b) * 0.999);
  dir.normalize();
  const x = (a * a - b * b + d * d) / (2 * d);
  const h = Math.sqrt(Math.max(0, a * a - x * x));
  // ทิศของข้อศอก: ตั้งฉากกับ ST ไปทาง pole
  const toPole = pole.clone().sub(S);
  toPole.sub(_a.copy(dir).multiplyScalar(toPole.dot(dir))).normalize();
  const E = S.clone().addScaledVector(dir, x).addScaledVector(toPole, h);
  aimWorld(upper, lower, E);
  aimWorld(lower, hand, S.clone().addScaledVector(dir, d));
}

function buildArms(stage) {
  const arms = instance('gloves');
  if (!arms) return null;
  const clips = animationsOf('gloves');
  const idle = clips.find((c) => /Idle$/.test(c.name) && !/Shield|Take/.test(c.name)) || clips[0];
  const bones = {};
  arms.traverse((c) => {
    if (c.isBone) bones[c.name.replace(/_\d+$/, '')] = c;
    if (c.isMesh) { c.frustumCulled = false; c.castShadow = false; }
  });
  // ท่าพื้นฐาน = Idle (กำมือ) แล้วค่อย IK
  if (idle) {
    const mixer = new THREE.AnimationMixer(arms);
    mixer.clipAction(idle).play();
    mixer.setTime(idle.duration * 0.5);
    mixer.stopAllAction();
    // stopAllAction คืนค่าเดิม → ตั้งเวลาใหม่แล้วอ่านท่าค้างไว้
    const act = mixer.clipAction(idle);
    act.play();
    mixer.setTime(idle.duration * 0.5);
    act.paused = true;
    arms.userData.mixer = mixer;
  }
  const holder = new THREE.Group();
  holder.add(arms);
  stage.rig.add(holder);
  // วางให้ "กล้อง" ของโมเดลแขนตรงกับตาผู้ขี่ และย่อขนาดให้ไหล่กว้างประมาณ 0.38 ม.
  arms.updateMatrixWorld(true);
  const sL = bones.shoulder_LL, sR = bones.shoulder_LR;
  const camB = bones.camera;
  const span = sL.getWorldPosition(_a).distanceTo(sR.getWorldPosition(_b));
  // ขนาดจริง: ต้นแขนยาวประมาณ 0.29 ม.
  const upLen = bones.upperarm_LL.getWorldPosition(_a).distanceTo(bones.lowerarm_LL.getWorldPosition(_b));
  const k = 0.29 / upLen;
  arms.scale.setScalar(k);
  arms.updateMatrixWorld(true);
  const eye = new THREE.Vector3(0, 1.3, 0.28); // ตำแหน่งตาอ้างอิงที่ใช้จัดแขน (จูนจากภาพ)
  const cw = camB.getWorldPosition(new THREE.Vector3());
  // โมเดลแขนหันไปทาง +z → หมุนให้หันไป -z
  holder.rotation.y = Math.PI;
  holder.updateMatrixWorld(true);
  const cw2 = camB.getWorldPosition(new THREE.Vector3());
  holder.position.set(eye.x - cw2.x, eye.y - cw2.y - 0.06, eye.z - cw2.z + 0.04);
  holder.updateMatrixWorld(true);
  void cw;
  const solve = () => {
    for (const [s, side] of [['L', -1], ['R', 1]]) {
      const up = bones[`upperarm_L${s}`];
      const lo = bones[`lowerarm_L${s}`];
      const ha = bones[`hand_L${s}`];
      if (!up || !lo || !ha) continue;
      const target = stage.rig.localToWorld(new THREE.Vector3(side * GRIP.x, GRIP.y - 0.005, GRIP.z + 0.035));
      const pole = stage.rig.localToWorld(new THREE.Vector3(side * 0.6, GRIP.y - 0.45, GRIP.z + 0.5));
      ik(up, lo, ha, target, pole);
    }
  };
  arms.userData.bones = bones;
  arms.userData.solve = solve;
  solve();
  return arms;
}

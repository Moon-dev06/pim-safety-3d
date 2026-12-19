import * as THREE from 'three';
import { hasModel, instance, poseRider, RIDER_OFFSET, reachArm } from './assets.js';
import { GRIP } from '../pov/rig.js';

// ยานพาหนะและคนขี่แบบละเอียดขึ้น (สร้างจากโค้ด ไม่มีไฟล์โมเดล)
// ทุกคันหันหน้า -z จุดกำเนิดที่พื้นตรงกลางตัวรถ  userData.tilt = กลุ่มที่ใช้เอียง/ล้ม

const cache = new Map();
function paint(color) {
  const k = `p${color}`;
  if (!cache.has(k)) cache.set(k, new THREE.MeshStandardMaterial({ color, metalness: 0.45, roughness: 0.32 }));
  return cache.get(k);
}
function matte(color, rough = 0.85) {
  const k = `m${color}-${rough}`;
  if (!cache.has(k)) cache.set(k, new THREE.MeshStandardMaterial({ color, metalness: 0, roughness: rough }));
  return cache.get(k);
}
const GLASS = new THREE.MeshStandardMaterial({ color: 0x1a2430, metalness: 0.6, roughness: 0.08 });
const TIRE = new THREE.MeshStandardMaterial({ color: 0x151515, roughness: 0.9 });
const RIM = new THREE.MeshStandardMaterial({ color: 0xb8bcc2, metalness: 0.9, roughness: 0.3 });
const CHROME = new THREE.MeshStandardMaterial({ color: 0xdddddd, metalness: 1, roughness: 0.2 });
const TAIL = new THREE.MeshStandardMaterial({ color: 0xc81010, emissive: 0x500000, roughness: 0.3 });
const HEAD = new THREE.MeshStandardMaterial({ color: 0xf4f4ea, emissive: 0x30302a, roughness: 0.2 });
const PLATE = new THREE.MeshStandardMaterial({ color: 0xf2f2f2, roughness: 0.6 });

/** ขึ้นรูปจากโปรไฟล์ด้านข้าง [ [z, y], ... ] (z = ความยาว, y = ความสูง) แล้วรีดออกด้านข้างกว้าง width */
function profileMesh(points, width, material, bevel = 0.06) {
  const s = new THREE.Shape();
  points.forEach(([z, y], i) => (i === 0 ? s.moveTo(z, y) : s.lineTo(z, y)));
  s.closePath();
  const geo = new THREE.ExtrudeGeometry(s, {
    depth: width - bevel * 2,
    bevelEnabled: bevel > 0,
    bevelThickness: bevel,
    bevelSize: bevel,
    bevelSegments: 3,
    curveSegments: 6
  });
  geo.translate(0, 0, -(width - bevel * 2) / 2);
  geo.rotateY(-Math.PI / 2); // แกนยาวของโปรไฟล์ → z (ค่าลบ = หน้ารถ)
  const m = new THREE.Mesh(geo, material);
  m.castShadow = true;
  return m;
}

function wheel(r, w, x, y, z) {
  const g = new THREE.Group();
  const tire = new THREE.Mesh(new THREE.CylinderGeometry(r, r, w, 20), TIRE);
  tire.rotation.z = Math.PI / 2;
  tire.castShadow = true;
  const rim = new THREE.Mesh(new THREE.CylinderGeometry(r * 0.62, r * 0.62, w + 0.02, 14), RIM);
  rim.rotation.z = Math.PI / 2;
  g.add(tire, rim);
  g.position.set(x, y, z);
  return g;
}

function box(w, h, d, mat, x, y, z) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat);
  m.position.set(x, y, z);
  return m;
}

/** รถเก๋ง 4 ประตู */
function makeSedanBox(color = 0xf2f2f2) {
  const g = new THREE.Group();
  const shell = new THREE.Group();
  g.add(shell);
  const L = 4.5;
  const W = 1.78;
  // ตัวถังล่าง (หน้า = -z)
  const body = profileMesh(
    [[-2.25, 0.35], [-2.25, 0.72], [-1.95, 0.86], [-0.9, 0.95], [1.3, 0.98], [2.2, 0.92], [2.25, 0.62], [2.2, 0.35]],
    W, paint(color)
  );
  shell.add(body);
  // ห้องโดยสาร (กระจก)
  const cabin = profileMesh([[-0.95, 0.94], [-0.25, 1.42], [1.0, 1.44], [1.62, 0.97]], W - 0.16, GLASS, 0.05);
  shell.add(cabin);
  // หลังคาสีเดียวกับรถ
  shell.add(profileMesh([[-0.18, 1.4], [0.95, 1.42], [0.98, 1.47], [-0.15, 1.46]], W - 0.2, paint(color), 0.03));
  // เสาประตู
  shell.add(box(W - 0.12, 0.42, 0.06, paint(color), 0, 1.18, 0.38));
  // ไฟ + ป้าย
  shell.add(box(0.42, 0.12, 0.05, TAIL, -0.62, 0.84, L / 2 - 0.02), box(0.42, 0.12, 0.05, TAIL, 0.62, 0.84, L / 2 - 0.02));
  shell.add(box(0.36, 0.1, 0.05, HEAD, -0.6, 0.74, -L / 2), box(0.36, 0.1, 0.05, HEAD, 0.6, 0.74, -L / 2));
  shell.add(box(0.52, 0.16, 0.03, PLATE, 0, 0.55, L / 2 + 0.03));
  shell.add(box(W + 0.02, 0.1, 0.1, matte(0x222222), 0, 0.4, -L / 2 + 0.03)); // กันชน
  shell.add(box(W + 0.02, 0.1, 0.1, matte(0x222222), 0, 0.4, L / 2 - 0.03));
  shell.add(box(0.08, 0.06, 0.2, paint(color), -W / 2 - 0.05, 1.0, -0.75), box(0.08, 0.06, 0.2, paint(color), W / 2 + 0.05, 1.0, -0.75)); // กระจกข้าง
  for (const [x, z] of [[-0.8, -1.38], [0.8, -1.38], [-0.8, 1.42], [0.8, 1.42]]) shell.add(wheel(0.33, 0.22, x, 0.33, z));
  g.userData = { tilt: shell, size: { w: W, h: 1.5, l: L } };
  return g;
}

/** รถกระบะ (เห็นบ่อยบนถนนไทย) */
function makePickupBox(color = 0xa7abb0) {
  const g = new THREE.Group();
  const shell = new THREE.Group();
  g.add(shell);
  const L = 5.3;
  const W = 1.85;
  shell.add(profileMesh([[-2.65, 0.45], [-2.65, 0.9], [-2.3, 1.08], [-1.2, 1.12], [-1.2, 1.1], [2.6, 1.1], [2.65, 0.45]], W, paint(color)));
  shell.add(profileMesh([[-1.25, 1.08], [-0.55, 1.75], [0.75, 1.78], [0.8, 1.08]], W - 0.12, GLASS, 0.05));
  shell.add(profileMesh([[-0.5, 1.72], [0.72, 1.74], [0.74, 1.8], [-0.47, 1.78]], W - 0.16, paint(color), 0.03));
  shell.add(box(W - 0.1, 0.55, 0.07, paint(color), 0, 1.36, 0.0)); // เสากลาง
  // กระบะท้าย (ด้านในมืด)
  shell.add(box(W - 0.3, 0.04, 1.7, matte(0x2a2a2a), 0, 1.115, 1.7));
  shell.add(box(0.1, 0.38, 1.8, paint(color), -W / 2 + 0.05, 1.28, 1.7), box(0.1, 0.38, 1.8, paint(color), W / 2 - 0.05, 1.28, 1.7));
  shell.add(box(W, 0.38, 0.1, paint(color), 0, 1.28, 2.6));
  shell.add(box(0.2, 0.5, 0.05, TAIL, -0.82, 1.15, L / 2 + 0.01), box(0.2, 0.5, 0.05, TAIL, 0.82, 1.15, L / 2 + 0.01));
  shell.add(box(0.4, 0.14, 0.05, HEAD, -0.6, 0.92, -L / 2), box(0.4, 0.14, 0.05, HEAD, 0.6, 0.92, -L / 2));
  shell.add(box(W * 0.6, 0.3, 0.05, CHROME, 0, 0.8, -L / 2 - 0.01)); // กระจังหน้า
  shell.add(box(0.52, 0.16, 0.03, PLATE, 0, 0.62, L / 2 + 0.03));
  shell.add(box(W + 0.04, 0.14, 0.14, matte(0x333333), 0, 0.5, L / 2 - 0.02));
  for (const [x, z] of [[-0.82, -1.65], [0.82, -1.65], [-0.82, 1.6], [0.82, 1.6]]) shell.add(wheel(0.38, 0.26, x, 0.38, z));
  g.userData = { tilt: shell, size: { w: W, h: 1.8, l: L } };
  return g;
}

/** รถตู้ */
function makeVanBox(color = 0xe8e8e8) {
  const g = new THREE.Group();
  const shell = new THREE.Group();
  g.add(shell);
  const L = 5.2;
  const W = 1.9;
  shell.add(profileMesh([[-2.6, 0.42], [-2.6, 1.05], [-2.0, 1.5], [-1.7, 2.05], [2.55, 2.08], [2.6, 0.42]], W, paint(color)));
  shell.add(profileMesh([[-2.45, 1.15], [-1.95, 1.55], [-1.72, 1.98], [-1.6, 1.98], [-1.6, 1.2]], W - 0.08, GLASS, 0.03));
  shell.add(box(W + 0.02, 0.5, 3.6, GLASS, 0, 1.62, 0.6));
  shell.add(box(0.25, 0.3, 0.05, TAIL, -0.8, 1.0, L / 2 + 0.01), box(0.25, 0.3, 0.05, TAIL, 0.8, 1.0, L / 2 + 0.01));
  shell.add(box(0.4, 0.14, 0.05, HEAD, -0.62, 0.95, -L / 2), box(0.4, 0.14, 0.05, HEAD, 0.62, 0.95, -L / 2));
  shell.add(box(0.52, 0.16, 0.03, PLATE, 0, 0.6, L / 2 + 0.03));
  for (const [x, z] of [[-0.85, -1.75], [0.85, -1.75], [-0.85, 1.7], [0.85, 1.7]]) shell.add(wheel(0.36, 0.24, x, 0.36, z));
  g.userData = { tilt: shell, size: { w: W, h: 2.1, l: L } };
  return g;
}

/** คนขี่ (ใส่หมวกกันน็อก) */
function makeRider({ shirt = 0xf5f5f5, pants = 0x1f2a44, helmet = 0xf4c20d, skin = 0xd9a77c }) {
  const r = new THREE.Group();
  const cap = (rad, len, mat) => {
    const m = new THREE.Mesh(new THREE.CapsuleGeometry(rad, len, 4, 10), mat);
    m.castShadow = true;
    return m;
  };
  const torso = cap(0.19, 0.38, matte(shirt, 0.9));
  torso.position.set(0, 1.18, 0.16);
  torso.rotation.x = -0.12;
  r.add(torso);
  // ต้นขา + หน้าแข้ง (นั่งเท้าวางบนพื้นสกู๊ตเตอร์)
  for (const sx of [-0.13, 0.13]) {
    const thigh = cap(0.085, 0.32, matte(pants));
    thigh.position.set(sx, 0.86, -0.04);
    thigh.rotation.x = Math.PI / 2 - 0.15;
    r.add(thigh);
    const shin = cap(0.075, 0.32, matte(pants));
    shin.position.set(sx, 0.58, -0.26);
    shin.rotation.x = 0.25;
    r.add(shin);
    const shoe = box(0.11, 0.08, 0.24, matte(0x222222), sx, 0.36, -0.32);
    r.add(shoe);
  }
  // แขนจับแฮนด์
  for (const sx of [-1, 1]) {
    const upper = cap(0.065, 0.26, matte(shirt, 0.9));
    upper.position.set(sx * 0.24, 1.25, -0.04);
    upper.rotation.set(0.9, 0, sx * -0.25);
    r.add(upper);
    const fore = cap(0.06, 0.26, matte(skin, 0.7));
    fore.position.set(sx * 0.28, 1.08, -0.3);
    fore.rotation.set(1.35, 0, sx * -0.1);
    r.add(fore);
  }
  const neck = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.07, 0.1, 10), matte(skin, 0.7));
  neck.position.set(0, 1.47, 0.12);
  r.add(neck);
  const helm = new THREE.Mesh(new THREE.SphereGeometry(0.17, 20, 14), new THREE.MeshStandardMaterial({ color: helmet, roughness: 0.25, metalness: 0.2 }));
  helm.scale.set(1, 1.02, 1.12);
  helm.position.set(0, 1.64, 0.1);
  helm.castShadow = true;
  r.add(helm);
  const visor = new THREE.Mesh(new THREE.SphereGeometry(0.172, 18, 10, -Math.PI * 0.32, Math.PI * 0.64, Math.PI * 0.38, Math.PI * 0.26), GLASS);
  visor.scale.set(1, 1.02, 1.12);
  visor.position.copy(helm.position);
  visor.rotation.y = Math.PI; // หันไปข้างหน้า (-z)
  r.add(visor);
  return r;
}

/** รถจักรยานยนต์แบบสกู๊ตเตอร์ + คนขี่ (ผู้เล่น = "น้องเหลือง") */
function makeBikeBox({ body = 0xf4c20d, shirt = 0xf5f5f5, pants = 0x1f2a44, helmet = 0xf4c20d } = {}) {
  const g = new THREE.Group();
  const tilt = new THREE.Group();
  g.add(tilt);
  const W = 0.34;
  // ตัวถังสกู๊ตเตอร์ (โปรไฟล์ด้านข้าง)
  tilt.add(profileMesh(
    [[-0.78, 0.42], [-0.72, 1.02], [-0.6, 1.1], [-0.5, 0.62], [-0.2, 0.42], [0.25, 0.42], [0.3, 0.62], [0.78, 0.7], [0.85, 0.55], [0.6, 0.32], [-0.6, 0.3]],
    W, paint(body), 0.05
  ));
  tilt.add(box(0.3, 0.1, 0.62, matte(0x1c1c1c, 0.6), 0, 0.78, 0.42)); // เบาะ
  tilt.add(box(0.36, 0.04, 0.5, matte(0x2b2b2b), 0, 0.43, -0.05)); // พื้นวางเท้า
  // คอ + แฮนด์
  const stem = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 0.5, 10), matte(0x333333));
  stem.position.set(0, 0.95, -0.72);
  stem.rotation.x = -0.35;
  tilt.add(stem);
  tilt.add(box(0.66, 0.05, 0.05, matte(0x222222), 0, 1.15, -0.66));
  tilt.add(box(0.42, 0.12, 0.16, paint(body), 0, 1.13, -0.7)); // ฝาครอบแฮนด์
  tilt.add(box(0.22, 0.08, 0.04, HEAD, 0, 1.12, -0.79));
  tilt.add(box(0.12, 0.08, 0.2, CHROME, -0.38, 1.25, -0.62), box(0.12, 0.08, 0.2, CHROME, 0.38, 1.25, -0.62)); // กระจกมองหลัง
  tilt.add(box(0.2, 0.08, 0.04, TAIL, 0, 0.66, 0.86));
  tilt.add(box(0.26, 0.14, 0.02, PLATE, 0, 0.5, 0.82));
  // ล้อ
  const fw = wheel(0.25, 0.1, 0, 0.25, -0.62);
  const rw = wheel(0.25, 0.12, 0, 0.25, 0.55);
  tilt.add(fw, rw);
  const muffler = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.07, 0.45, 10), CHROME);
  muffler.rotation.x = Math.PI / 2;
  muffler.position.set(0.2, 0.32, 0.55);
  tilt.add(muffler);
  tilt.add(makeRider({ shirt, pants, helmet }));
  g.traverse((o) => {
    if (o.isMesh) o.castShadow = true;
  });
  g.userData = { tilt, size: { w: 0.8, h: 1.85, l: 1.75 } };
  return g;
}

/** รถทั่วไปแบบสุ่ม */
export function makeRandomCar(rnd = Math.random) {
  const colors = [0xf2f2f2, 0xf2f2f2, 0x1c1c1c, 0x9aa0a6, 0xb0b5bb, 0x7a1f1f, 0x1f3a5f, 0xd9d4c7];
  const c = colors[Math.floor(rnd() * colors.length)];
  const r = rnd();
  if (r < 0.35) return makePickup(c);
  if (r < 0.5) return makeVan(c);
  return makeSedan(c);
}

// คงชื่อเดิมไว้ให้โค้ดเก่าเรียกได้
export const makeCar = makeSedan;

// ---------- โมเดลสมจริง (ถ้าโหลดสำเร็จ) ไม่งั้นใช้แบบกล่องด้านบน ----------

export function wrapModel(model) {
  const g = new THREE.Group();
  const tilt = new THREE.Group();
  tilt.add(model);
  g.add(tilt);
  const sz = model.userData.size;
  g.userData = { tilt, size: { w: sz.x, h: sz.y, l: sz.z } };
  return g;
}

/** หมวกกันน็อก วางตามตำแหน่งหัวของโมเดลคน
 *  แบบเต็มใบตามหน้า 61 ของ Storyboard: เปลือกครอบหัวลงถึงท้ายทอย/ข้างแก้ม เปิดช่องหน้า มีชิลด์ใสสีชาด้านหน้า */
export function addHelmet(rider, bones, color, gloss = false, attachTo = null) {
  const head = bones.head;
  const end = bones.head_end;
  if (!head) return;
  rider.updateMatrixWorld(true);
  const a = rider.worldToLocal(head.getWorldPosition(new THREE.Vector3()));
  const b = end ? rider.worldToLocal(end.getWorldPosition(new THREE.Vector3())) : a.clone().add(new THREE.Vector3(0, 0.2, 0));
  const c = a.clone().lerp(b, 0.5);
  const h = new THREE.Group();
  const mat = gloss ? new THREE.MeshStandardMaterial({ color, roughness: 0.22, metalness: 0.1, side: THREE.DoubleSide }) : paint(color);
  const R = 0.148;
  // ด้านหน้า = -z = phi 1.5π ; ช่องหน้าเปิดกว้าง ±0.3π
  const top = new THREE.Mesh(new THREE.SphereGeometry(R, 32, 14, 0, Math.PI * 2, 0, Math.PI * 0.42), mat);
  const lower = new THREE.Mesh(new THREE.SphereGeometry(R, 32, 14, Math.PI * 1.8, Math.PI * 1.4, Math.PI * 0.41, Math.PI * 0.41), mat);
  const brow = new THREE.Mesh(new THREE.SphereGeometry(R, 16, 4, Math.PI * 1.2, Math.PI * 0.6, Math.PI * 0.41, Math.PI * 0.07), mat);
  const chin = new THREE.Mesh(new THREE.SphereGeometry(R, 16, 5, Math.PI * 1.2, Math.PI * 0.6, Math.PI * 0.7, Math.PI * 0.1), mat);
  for (const m of [top, lower, brow, chin]) { m.scale.set(1.0, 0.98, 1.04); h.add(m); } // ทรงกลมมนขึ้น (tester03 R-77: เดิมยืดหน้า-หลังเป็นทรงไข่)
  const visor = new THREE.Mesh(
    new THREE.SphereGeometry(R * 1.035, 24, 10, Math.PI * 1.18, Math.PI * 0.64, Math.PI * 0.46, Math.PI * 0.24),
    new THREE.MeshStandardMaterial({ color: 0x2b2a2e, roughness: 0.05, metalness: 0.4, transparent: true, opacity: 0.72, side: THREE.DoubleSide, depthWrite: false }) // ชิลด์สีชาเข้ม มองเห็นชัดว่าเป็นหมวกเต็มใบ
  );
  visor.scale.set(1.0, 0.98, 1.04);
  h.add(visor);
  h.position.copy(c);
  h.position.y -= 0.03;
  h.position.z -= 0.004; // ค่อนไปด้านหน้าเล็กน้อย ให้เปลือกคลุมผมด้านหน้า-บน (เดิมผมโผล่ทะลุ)
  h.traverse((o) => { if (o.isMesh) o.castShadow = true; });
  rider.add(h);
  // คนขี่ที่ขยับหัวได้ (รถผู้เล่น dev03 r2): ผูกหมวกกับกระดูกหัวให้หมุนตามหัว
  if (attachTo) { rider.updateMatrixWorld(true); attachTo.attach(h); }
}

/** แต่งตัวคนขี่ตามหน้า 61: เสื้อยืดขาวแขนสั้น กางเกงดำ รองเท้าดำ + ถุงมือดำ (โอห์มเลือกใส่ถุงมือ)
 *  ใช้น้ำหนักกระดูกของแต่ละจุดเลือกสี แล้วผสมทับภาพผิวเดิม (หัว/หน้าคงภาพเดิม) */
export const OUTFIT = { shirt: 0xf3f3f1, pants: 0x202020, skin: 0xf6c8a5, glove: 0x1c1c1e, shoe: 0x222224 };
/** ชุดคนขี่ NPC: เสื้อยืดสีเรียบ (ไม่มีปก/เนกไท/เสื้อกั๊ก) หน้า-หลังสีเดียวกัน กางเกงสีเข้ม มือไม่ใส่ถุงมือ */
// เสื้อคนขี่ NPC: ไม่มีโทนส้ม/เนื้อ/ครีม (tester03 G-27: เสื้อสีเดียวกับผิวดูเหมือนไม่ใส่เสื้อ)
const NPC_SHIRTS = [0x2f5d9a, 0x5a6470, 0x2f6b4a, 0x1f2f4f, 0x7a2430, 0x3a3f46];
export function npcOutfit(seed = 0) {
  const i = Math.abs(Math.floor(seed)) % NPC_SHIRTS.length;
  return { shirt: NPC_SHIRTS[i], pants: i % 2 ? 0x2b3140 : 0x1f2124, skin: 0xd9a77c, glove: 0xd9a77c, shoe: 0x2a2a2c };
}
export function dressRider(rider, outfit = OUTFIT) {
  const C = {}; for (const k in outfit) C[k] = new THREE.Color(outfit[k]);
  const zone = (name) => {
    if (/head|jaw|eye|mouth/.test(name)) return null;
    if (/neck/.test(name)) return 'neck';
    if (/thumb|index|middle|ring|pinky|hand/.test(name)) return 'glove';
    if (/lowerarm/.test(name)) return 'skin';
    if (/upperarm_twist/.test(name)) return 'skinShirt';
    if (/spine|shoulder|upperarm|clavicle/.test(name)) return 'shirt';
    if (/foot|ball/.test(name)) return 'shoe';
    if (/hip|upperleg|lowerleg|root/.test(name)) return 'pants';
    return null;
  };
  rider.traverse((o) => {
    if (!o.isSkinnedMesh || !o.geometry.attributes.skinIndex) return;
    o.geometry = o.geometry.clone();
    const bones = o.skeleton.bones;
    const si = o.geometry.attributes.skinIndex, sw = o.geometry.attributes.skinWeight;
    const n = si.count;
    const dc = new Float32Array(n * 4);
    const zt = new Float32Array(n); // 1 = ลำตัว/กางเกง (ตัดสีด้วยแนวชายเสื้อตรงใน shader)
    const pos = o.geometry.attributes.position;
    const torsoY = [];
    for (let i = 0; i < n; i++) {
      const acc = {};
      for (let k = 0; k < 4; k++) {
        const b = bones[si.getComponent(i, k)];
        const z = b ? zone(b.name) : null;
        const w = sw.getComponent(i, k);
        acc[z] = (acc[z] || 0) + w;
      }
      let best = 'null', bw = -1;
      for (const z in acc) if (acc[z] > bw) { bw = acc[z]; best = z; }
      let col = null;
      if (best === 'neck') col = (acc.shirt || 0) > 0.15 ? C.shirt : C.skin; // คอเสื้อยืด: ปกเชิ้ต/เนกไทเดิมกลายเป็นเสื้อขาว ส่วนคอเป็นผิว
      else if (best === 'skinShirt') col = (acc.shirt || 0) + (acc.skinShirt || 0) * 0.55 > 0.5 ? C.shirt : C.skin; // แขนเสื้อสั้นครึ่งต้นแขน
      else if (best !== 'null') col = C[best];
      if (col) { dc[i * 4] = col.r; dc[i * 4 + 1] = col.g; dc[i * 4 + 2] = col.b; dc[i * 4 + 3] = 1; }
      if (best === 'shirt' || best === 'pants') { zt[i] = 1; if (best === 'shirt') torsoY.push(pos.getY(i)); }
    }
    // แนวชายเสื้อ: ระดับความสูง (ท่ายืนต้นแบบ) ของลำตัวช่วงล่างสุด -> ตัดสีเสื้อ/กางเกงเป็นเส้นตรง ไม่หยักตามสามเหลี่ยม
    torsoY.sort((a, b) => a - b);
    const hem = torsoY.length ? torsoY[Math.floor(torsoY.length * 0.04)] : -1e9;
    o.geometry.setAttribute('dressCol', new THREE.BufferAttribute(dc, 4));
    o.geometry.setAttribute('dressZone', new THREE.BufferAttribute(zt, 1));
    const uShirt = C.shirt.clone(), uPants = C.pants.clone();
    o.material = [].concat(o.material).map((m0) => {
      const m = m0.clone();
      m.onBeforeCompile = (sh) => {
        sh.uniforms.uHem = { value: hem };
        sh.uniforms.uShirt = { value: uShirt };
        sh.uniforms.uPants = { value: uPants };
        sh.vertexShader = 'attribute vec4 dressCol;\nattribute float dressZone;\nvarying vec4 vDress;\nvarying float vZone;\nvarying float vBindY;\n' + sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n  vDress = dressCol; vZone = dressZone; vBindY = position.y;');
        sh.fragmentShader = 'uniform float uHem;\nuniform vec3 uShirt;\nuniform vec3 uPants;\nvarying vec4 vDress;\nvarying float vZone;\nvarying float vBindY;\n' + sh.fragmentShader
          .replace('#include <map_fragment>', '#include <map_fragment>\n  vec3 dcol = vDress.rgb;\n  if (vZone > 0.5) dcol = vBindY > uHem ? uShirt : uPants;\n  diffuseColor.rgb = mix(diffuseColor.rgb, dcol, max(vDress.a, step(0.5, vZone)));')
          // ผ้าเรียบแบบเสื้อยืด: ไม่ใช้ลาย normal map ของเชิ้ตเดิม (สาบกระดุม/ปก/รอยพับ) ในส่วนที่แต่งสีทับ
          .replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\n  if (vDress.a > 0.5 || vZone > 0.5) normal = nonPerturbedNormal;');
      };
      m.customProgramCacheKey = () => 'dress2';
      return m;
    });
    if (o.material.length === 1) o.material = o.material[0];
  });
}


/** ล้อหมุนได้ (tester03: ล้อทุกคันไม่หมุน): แยก mesh ล้อออกเป็นล้อละชิ้น (ตามฝั่งหน้า/หลัง และซ้าย/ขวาสำหรับรถยนต์)
 *  ย้ายจุดหมุนไปกลางล้อ แล้วเก็บไว้ใน g.userData.spin ให้ main loop หมุนตามระยะที่รถเคลื่อนจริง
 *  ใช้เฉพาะชิ้นที่รูปทรงเป็นวงล้อ (สูง≈ยาว, บาง) กันชิ้นอื่นหลุดมา */
export const WHEELED = new Set();
export function splitWheels(g, test, perSide) {
  const tilt = g.userData.tilt; tilt.updateMatrixWorld(true);
  const inv = new THREE.Matrix4().copy(tilt.matrixWorld).invert();
  const meshes = []; tilt.traverse((o) => { if (o.isMesh && !o.isSkinnedMesh && test(o)) meshes.push(o); });
  const spin = g.userData.spin || [];
  for (const o of meshes) {
    const geo = o.geometry.index ? o.geometry.toNonIndexed() : o.geometry.clone();
    // ไฟล์ถูกบีบอัดแบบ quantize (จำนวนเต็ม normalized) — แปลงเป็น float ก่อนย้ายพิกัด ไม่งั้นค่าถูกตัด (ล้อไปอยู่ใต้ประตู)
    for (const name of Object.keys(geo.attributes)) {
      const a = geo.attributes[name];
      if (a.array instanceof Float32Array && !a.isInterleavedBufferAttribute) continue;
      const f = new Float32Array(a.count * a.itemSize), get = ['getX', 'getY', 'getZ', 'getW'];
      for (let i = 0; i < a.count; i++) for (let k = 0; k < a.itemSize; k++) f[i * a.itemSize + k] = a[get[k]](i);
      geo.setAttribute(name, new THREE.BufferAttribute(f, a.itemSize));
    }
    geo.applyMatrix4(new THREE.Matrix4().multiplyMatrices(inv, o.matrixWorld));
    const pa = geo.attributes.position, nTri = pa.count / 3;
    // จัดกลุ่มสามเหลี่ยมเป็นล้อละกลุ่มด้วย k-means บนจุดกึ่งกลาง (x,z) เริ่มจากมุมกรอบของชิ้น
    geo.computeBoundingBox(); const B = geo.boundingBox; const v = new THREE.Vector3();
    const cen = new Float32Array(nTri * 2);
    for (let t = 0; t < nTri; t++) { let cx = 0, cz = 0; for (let k = 0; k < 3; k++) { v.fromBufferAttribute(pa, t * 3 + k); cx += v.x; cz += v.z; } cen[t * 2] = cx / 3; cen[t * 2 + 1] = cz / 3; }
    // จำนวนล้อในชิ้นนี้: ชิ้นสั้น (<1 ม.) = ล้อเดียว, ชิ้นแคบ (<0.8 ม.) = ฝั่งเดียว
    const xs = perSide && B.max.x - B.min.x > 0.8 ? [B.min.x, B.max.x] : [(B.min.x + B.max.x) / 2];
    const zs = B.max.z - B.min.z > 1.0 ? (perSide ? [B.min.z, B.max.z] : [B.min.z, (B.min.z + B.max.z) / 2, B.max.z]) : [(B.min.z + B.max.z) / 2]; // 3 กลุ่มเฉพาะมอเตอร์ไซค์ (Vespa มีล้ออะไหล่กลางคัน); รถยนต์ 2 แถว (tester01 r6 #1)
    let seeds = []; for (const x of xs) for (const z of zs) seeds.push([x, z]);
    const lab = new Int32Array(nTri);
    for (let it = 0; it < 12; it++) {
      const acc = seeds.map(() => [0, 0, 0]);
      for (let t = 0; t < nTri; t++) { let bi = 0, bd = 1e9; seeds.forEach((sd, i) => { const d = (cen[t * 2] - sd[0]) ** 2 + (cen[t * 2 + 1] - sd[1]) ** 2; if (d < bd) { bd = d; bi = i; } }); lab[t] = bi; acc[bi][0] += cen[t * 2]; acc[bi][1] += cen[t * 2 + 1]; acc[bi][2]++; }
      seeds = seeds.map((sd, i) => (acc[i][2] ? [acc[i][0] / acc[i][2], acc[i][1] / acc[i][2]] : sd));
    }
    const groups = new Map();
    for (let t = 0; t < nTri; t++) { if (!groups.has(lab[t])) groups.set(lab[t], []); groups.get(lab[t]).push(t); }
    const made = []; const rest = [];
    for (const [, tris] of groups) {
      const sub = new THREE.BufferGeometry();
      for (const name of Object.keys(geo.attributes)) {
        const a = geo.attributes[name], arr = new a.array.constructor(tris.length * 3 * a.itemSize);
        tris.forEach((t, i) => { for (let k = 0; k < 3 * a.itemSize; k++) arr[i * 3 * a.itemSize + k] = a.array[t * 3 * a.itemSize + k]; });
        sub.setAttribute(name, new THREE.BufferAttribute(arr, a.itemSize, a.normalized));
      }
      // กรอบแบบตัดจุดหลุด 2% (บางไฟล์มีจุดหลงอยู่ไกล)
      const sp = sub.attributes.position, ax = [[], [], []];
      for (let i = 0; i < sp.count; i++) { ax[0].push(sp.getX(i)); ax[1].push(sp.getY(i)); ax[2].push(sp.getZ(i)); }
      const lo = [], hi = []; ax.forEach((a, k) => { a.sort((p, q) => p - q); lo[k] = a[Math.floor(a.length * 0.02)]; hi[k] = a[Math.min(a.length - 1, Math.ceil(a.length * 0.98))]; });
      const c = new THREE.Vector3((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, (lo[2] + hi[2]) / 2), sz = new THREE.Vector3(hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]);
      if (!(sz.y > 0.2 && sz.y < 0.9 && Math.abs(sz.y - sz.z) < 0.35 * sz.y && sz.x < sz.y * 0.8)) { rest.push(...tris); continue; } // กลุ่มนี้ไม่ใช่วงล้อ -> คงไว้ในชิ้นเดิม
      // เก็บเฉพาะสามเหลี่ยมที่อยู่ในวงล้อจริง (รัศมีจากแกน + ความหนา) — ชิ้นอื่นที่ติดมาด้วย เช่น บังโคลน ท่อ ไม่หมุนตาม (tester03 r5 G-55/G-57)
      const R = Math.min(sz.y, sz.z) / 2 * 1.06, hw = Math.max(sz.x / 2, 0.06) * 1.1, keep = [];
      const q = new THREE.Vector3();
      for (const t of tris) {
        let ok = true;
        for (let k = 0; k < 3 && ok; k++) { q.fromBufferAttribute(pa, t * 3 + k); if (Math.hypot(q.y - c.y, q.z - c.z) > R || Math.abs(q.x - c.x) > hw) ok = false; }
        (ok ? keep : rest).push(t);
      }
      if (keep.length < tris.length * 0.5) { rest.push(...keep); continue; }
      const sub2 = new THREE.BufferGeometry();
      for (const name of Object.keys(geo.attributes)) {
        const a = geo.attributes[name], arr = new a.array.constructor(keep.length * 3 * a.itemSize);
        keep.forEach((t, i) => { for (let k = 0; k < 3 * a.itemSize; k++) arr[i * 3 * a.itemSize + k] = a.array[t * 3 * a.itemSize + k]; });
        sub2.setAttribute(name, new THREE.BufferAttribute(arr, a.itemSize, a.normalized));
      }
      sub2.translate(-c.x, -c.y, -c.z);
      made.push({ sub: sub2, c, r: Math.min(sz.y, sz.z) / 2 });
    }
    if (!made.length) continue;
    // แขวนล้อไว้กับ parent เดิมของชิ้น (ไม่ใช่ tilt) เพื่อให้การย่อ/ขยายโมเดลภายหลังมีผลกับล้อด้วย
    // (tester01 r6 #1: เดิมแขวนที่ tilt พอโมเดลถูกย่อทีหลัง ล้อเลยไปอยู่ใต้ประตู)
    const P = o.parent; P.updateMatrixWorld(true);
    const toP = new THREE.Matrix4().copy(P.matrixWorld).invert().multiply(tilt.matrixWorld);
    for (const { sub, c, r } of made) {
      const piv = new THREE.Group();
      new THREE.Matrix4().copy(toP).multiply(new THREE.Matrix4().makeTranslation(c.x, c.y, c.z)).decompose(piv.position, piv.quaternion, piv.scale);
      const spinner = new THREE.Group(); // หมุนรอบแกน x ของ tilt (แกนเพลาล้อ)
      const m = new THREE.Mesh(sub, o.material); m.castShadow = o.castShadow; m.receiveShadow = o.receiveShadow;
      spinner.add(m); piv.add(spinner); P.add(piv); spinner.userData.r = r; spin.push(spinner);
    }
    if (rest.length) {
      // สามเหลี่ยมที่เหลือ (ไม่ใช่ล้อ) อยู่ในชิ้นใหม่ที่ไม่หมุน
      const sub = new THREE.BufferGeometry();
      for (const name of Object.keys(geo.attributes)) {
        const a = geo.attributes[name], arr = new a.array.constructor(rest.length * 3 * a.itemSize);
        rest.forEach((t, i) => { for (let k = 0; k < 3 * a.itemSize; k++) arr[i * 3 * a.itemSize + k] = a.array[t * 3 * a.itemSize + k]; });
        sub.setAttribute(name, new THREE.BufferAttribute(arr, a.itemSize, a.normalized));
      }
      const m = new THREE.Mesh(sub, o.material); m.castShadow = o.castShadow;
      const hold = new THREE.Group(); toP.decompose(hold.position, hold.quaternion, hold.scale); hold.add(m); P.add(hold);
    }
    o.visible = false;
  }
  if (spin.length) { g.userData.spin = spin; WHEELED.add(g); }
  return g;
}

export function makeSedan(color = 0xf2f2f2) {
  const m = hasModel('city') ? instance('city', { tint: color }) : null;
  return m ? splitWheels(wrapModel(m), (o) => /^tyre/i.test(o.name), true) : makeSedanBox(color);
}
export function makePickup(color = 0xa7abb0) {
  const m = hasModel('dmax') ? instance('dmax') : null;
  if (!m) return makePickupBox(color);
  const g = wrapModel(m);
  // ไฟล์กระบะไม่มีล้อ ตัวถังจึงวางติดพื้น (ขอบล่าง ~0.05 ม. ซุ้มล้อสูงแค่ 0.55 ม.) -> ยกตัวถัง 0.30 ม.
  // ให้ซุ้มล้อสูง ~0.85 ม. ครอบล้อรัศมี 0.37 ได้พอดีแบบกระบะจริง (tester03 r4 G-49)
  m.position.y += 0.30;
  g.userData.size.h += 0.30;
  // ฝาท้ายในไฟล์เป็นแผ่นลวดลายแถบม่วงรูปกากบาท (tester03 G-49) -> ทาสีตัวถังเรียบ
  m.traverse((o) => {
    if (o.isMesh && o.material && o.material.name === 'Material') {
      o.material = new THREE.MeshStandardMaterial({ name: 'tailgate_plain', color: 0xb4b8bd, roughness: 0.45, metalness: 0.2 });
      // ฝาท้ายเป็นแค่โครงกากบาท มองทะลุเข้ากระบะ -> ใส่แผ่นฝาทึบหลังโครง (ขนาดตามกรอบของชิ้นนี้)
      o.geometry.computeBoundingBox();
      const b = o.geometry.boundingBox, sz = new THREE.Vector3(), c = new THREE.Vector3();
      b.getSize(sz); b.getCenter(c);
      const thin = Math.min(sz.x, sz.y, sz.z);
      const dims = [sz.x, sz.y, sz.z].map((v) => (v === thin ? Math.max(v, 0.01) : v * 0.98));
      const panel = new THREE.Mesh(new THREE.BoxGeometry(...dims), o.material);
      panel.position.copy(c);
      o.add(panel);
    }
  });
  addPickupWheels(g);
  return g;
}

// โมเดลกระบะไม่มีล้อมาในไฟล์ (tester02 r4 #1: ซุ้มล้อว่างเป็นรูดำ) -> ใส่ล้อเอง: ยาง + กระทะล้อ ตามสัดส่วนกระบะ 5.27 ม.
const WHEEL_GEO = { tire: null, rim: null };
const WHEEL_MAT = { tire: new THREE.MeshStandardMaterial({ color: 0x1b1b1c, roughness: 0.9 }), rim: new THREE.MeshStandardMaterial({ color: 0x5d6168, roughness: 0.5, metalness: 0.4 }) };
function addPickupWheels(g) {
  if (!WHEEL_GEO.tire) {
    WHEEL_GEO.tire = new THREE.CylinderGeometry(0.37, 0.37, 0.26, 28).rotateZ(Math.PI / 2);
    WHEEL_GEO.rim = new THREE.CylinderGeometry(0.22, 0.22, 0.27, 20).rotateZ(Math.PI / 2);
  }
  const tilt = g.userData.tilt;
  g.userData.wheels = [];
  for (const z of [PICKUP_AXLE.front, PICKUP_AXLE.rear]) for (const sx of [-1, 1]) {
    const w = new THREE.Group();
    const t = new THREE.Mesh(WHEEL_GEO.tire, WHEEL_MAT.tire), r = new THREE.Mesh(WHEEL_GEO.rim, WHEEL_MAT.rim);
    t.castShadow = true; w.add(t, r);
    w.position.set(sx * PICKUP_AXLE.x, 0.37, z);
    tilt.add(w);
    g.userData.wheels.push(w);
    w.userData.r = 0.37;
  }
  g.userData.spin = g.userData.wheels; WHEELED.add(g);
}
export const PICKUP_AXLE = { front: -1.66, rear: 1.43, x: 0.76 };
export function makeVan(color = 0xe8e8e8) {
  const m = hasModel('hiace') ? instance('hiace', { tint: color }) : null;
  return m ? splitWheels(wrapModel(m), (o) => /wheel/i.test(o.name), true) : makeVanBox(color);
}
export function makeBike(opts = {}) {
  const { body = 0xf4c20d, helmet = 0xf4c20d, jacket = null, model = 'dio' } = opts;
  if (!hasModel(model) || !hasModel('eric')) return makeBikeBox(opts);
  // model 'vespa' = รถของผู้เล่นตามแบบในเอกสาร (สกู๊ตเตอร์ทรงคลาสสิกสีเหลือง เบาะน้ำตาล ตะแกรงท้าย)
  const g = wrapModel(model === 'dio' ? instance('dio', { tint: body }) : instance(model));
  const rider = instance('eric');
  // เสื้อแจ็กเก็ตสีเข้มให้ตรงกับแขนเสื้อที่เห็นในมุมคนขี่
  if (jacket !== null) rider.traverse((o) => { if (o.isMesh && o.material) { o.material = o.material.clone(); o.material.color.setHex(jacket); } });
  // ผู้เล่น = ชุดหน้า 61 ; คนขี่ NPC = เสื้อยืดสีเรียบ (เดิมเป็นชุดเชิ้ต+กั๊ก+เนกไทของโมเดลต้นฉบับ หน้าดำหลังเทา)
  dressRider(rider, opts.outfit ? OUTFIT : npcOutfit(opts.shirtSeed ?? body));
  const bones = poseRider(rider);
  rider.position.set(RIDER_OFFSET.x, RIDER_OFFSET.y + (opts.riderDy || 0), RIDER_OFFSET.z + (opts.riderDz || 0));
  let grip = model === 'vespa' ? GRIP : null;
  if (!grip) {
    // รุ่นอื่น (เช่น มอไซค์ B): หาปลายแฮนด์จากรูปทรงโมเดล = จุดที่กว้างสุดในช่วงสูงด้านหน้า
    const tilt = g.userData.tilt; tilt.updateMatrixWorld(true);
    const inv = new THREE.Matrix4().copy(tilt.matrixWorld).invert();
    const v = new THREE.Vector3(); let top = 0; const pts = [];
    tilt.traverse((o) => {
      if (!o.isMesh || o.isSkinnedMesh || o.name === 'blob') return;
      const m = new THREE.Matrix4().multiplyMatrices(inv, o.matrixWorld), pa = o.geometry.attributes.position;
      const st = Math.max(1, Math.floor(pa.count / 6000));
      for (let i = 0; i < pa.count; i += st) { v.fromBufferAttribute(pa, i).applyMatrix4(m); pts.push(v.clone()); if (v.y > top) top = v.y; }
    });
    let best = null;
    for (const q of pts) if (q.y > top * 0.6 && q.y < top - 0.22 && q.z < 0.1 && (!best || Math.abs(q.x) > Math.abs(best.x))) best = q; // ต่ำกว่ากระจก
    if (best && Math.abs(best.x) > 0.2) grip = { x: Math.abs(best.x) - 0.02, y: best.y, z: best.z };
  }
  if (grip) {
    const GRIP = grip;
    // มือจับปลอกแฮนด์จริง: ข้อมืออยู่ด้านในปลอกแฮนด์เล็กน้อย (ตำแหน่งปลอกแฮนด์เดียวกับมุมคนขี่)
    for (const [s, sx] of [['l', 1], ['r', -1]]) {
      rider.updateMatrixWorld(true);
      const side = Math.sign(rider.worldToLocal(bones[`upperarm_${s}`].getWorldPosition(new THREE.Vector3())).x) || sx;
      const t = new THREE.Vector3(side * (GRIP.x - 0.055), GRIP.y + 0.015, GRIP.z + 0.03).sub(rider.position);
      reachArm(rider, bones, s, t);
    }
    rider.userData.gripErr = ['l', 'r'].map((s) => {
      rider.updateMatrixWorld(true);
      const hp = rider.worldToLocal(bones[`hand_${s}`].getWorldPosition(new THREE.Vector3())).add(rider.position);
      return +Math.abs(Math.abs(hp.x) - (GRIP.x - 0.055)).toFixed(3) + Math.abs(hp.y - GRIP.y - 0.015) + Math.abs(hp.z - GRIP.z - 0.03);
    });
  }
  addHelmet(rider, bones, helmet, opts.helmetGloss);
  splitWheels(g, (o) => (model === 'dio' ? /^pCylinder1[0-3]/.test(o.name) : /wheel/i.test(o.name) || /^Object_10/.test(o.name)), false);
  g.userData.tilt.add(rider);
  g.userData.rider = rider;
  g.userData.size = { w: 0.8, h: 1.85, l: g.userData.size.l };
  return g;
}

/** กระจกมองหลังกลมแบบสกู๊ตเตอร์คลาสสิก (ตามแบบรถหน้า 63): ก้านโครเมียมสั้นตั้งขึ้นแล้วหักออกด้านนอก
 *  หัวกระจกกลมทึบ ฝาหลังโครเมียมโค้ง ขอบโครเมียมหนา ผิวกระจกหันกลับหาผู้ขี่ (+z)
 *  จุดกำเนิด = โคนก้านบนแฮนด์  side: -1 ซ้าย, 1 ขวา  glassMat: วัสดุผิวกระจก (มุมคนขี่ใช้ภาพด้านหลังจริง) */
const MIRROR_CHROME = new THREE.MeshStandardMaterial({ color: 0xd4d8dd, roughness: 0.16, metalness: 1, envMapIntensity: 1.2 });
const MIRROR_GLASS = new THREE.MeshStandardMaterial({ color: 0xb9c1ca, roughness: 0.04, metalness: 1 });
export function makeRoundMirror(side, { glassMat = MIRROR_GLASS, uvHalf = false, scale = 1 } = {}) {
  const g = new THREE.Group();
  g.name = 'roundMirror';
  const tube = (a, b, r0, r1) => {
    const m = new THREE.Mesh(new THREE.CylinderGeometry(r1, r0, a.distanceTo(b), 14), MIRROR_CHROME);
    m.position.copy(a).lerp(b, 0.5);
    m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), b.clone().sub(a).normalize());
    m.castShadow = true;
    return m;
  };
  const p0 = new THREE.Vector3(0, 0, 0);
  const p1 = new THREE.Vector3(side * 0.025, 0.1, 0.004); // ก้านตั้งขึ้น
  const p2 = new THREE.Vector3(side * 0.1, 0.14, 0.008); // หักออกด้านนอก (สั้นลงตาม tester03: ก้านยาวเกิน)
  g.add(tube(p0, p1, 0.0085, 0.007), tube(p1, p2, 0.007, 0.0062));
  const knee = new THREE.Mesh(new THREE.SphereGeometry(0.0075, 12, 8), MIRROR_CHROME);
  knee.position.copy(p1);
  const foot = new THREE.Mesh(new THREE.CylinderGeometry(0.014, 0.016, 0.02, 16), MIRROR_CHROME); // ฐานยึดบนแฮนด์
  foot.position.y = 0.004;
  g.add(knee, foot);
  const head = new THREE.Group();
  const R = 0.048; // หัวกระจกเล็กลง (เดิม 0.06 กินจอ)
  head.position.copy(p2).add(new THREE.Vector3(side * 0.03, 0.045, 0));
  // ฝาหลังโค้ง (ครึ่งทรงกลมแบน) + ขอบหนา + ผิวกระจก
  const back = new THREE.Mesh(new THREE.SphereGeometry(R + 0.004, 32, 12, 0, Math.PI * 2, 0, Math.PI / 2), MIRROR_CHROME);
  back.rotation.x = -Math.PI / 2; // โดมหันไปด้านหน้า (-z)
  back.scale.set(1, 0.32, 1);
  back.position.z = -0.002;
  const rim = new THREE.Mesh(new THREE.TorusGeometry(R, 0.0065, 12, 48), MIRROR_CHROME);
  rim.position.z = 0.004;
  const gg = new THREE.CircleGeometry(R - 0.006, 40);
  if (uvHalf) { const uv = gg.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setX(i, (side < 0 ? 1 : 0.5) - uv.getX(i) * 0.5); }
  const glass = new THREE.Mesh(gg, glassMat);
  glass.position.z = 0.006;
  head.add(back, rim, glass);
  head.rotation.set(-0.1, side * -0.24, 0);
  // ก้านช่วงสุดท้ายเข้ากลางฝาหลังกระจก
  const hp = head.position.clone();
  g.add(tube(p2, hp.clone().add(new THREE.Vector3(0, 0, -0.012)), 0.0062, 0.0075));
  g.add(head);
  g.userData.glass = glass;
  g.scale.setScalar(scale);
  return g;
}

import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js';
import { clone as cloneSkinned } from 'three/examples/jsm/utils/SkeletonUtils.js';

// โมเดล 3D จาก Sketchfab (CC Attribution — ต้องใส่เครดิต ดู CREDITS ด้านล่าง)
// บีบอัดด้วย gltf-transform (meshopt + webp) ให้โหลดเร็ว
import cityUrl from '../assets/models/city.glb';
import dmaxUrl from '../assets/models/dmax.glb';
import hiaceUrl from '../assets/models/hiace.glb';
import dioUrl from '../assets/models/dio.glb';
import ericUrl from '../assets/models/eric.glb';
// รถผู้เล่น + คนขี่ชุดใหม่ (dev03 r2) แทน pov_vespa16 (Yellow scooter) + pov_gloves44 (Hand With Gloves) — ไฟล์เดิมสำรองใน qa/dev03/r2/backup
import pvespaUrl from '../assets/models/player_vespa.glb';
import remyUrl from '../assets/models/player_remy.glb';

export const CREDITS = [
  { what: 'Honda City 2017', by: 'dewa', url: 'https://sketchfab.com/3d-models/75671276d4da476294202a5dc050a99e' },
  { what: '2020 Isuzu D-max Twin Turbo Tuned', by: 'Ayo850850', url: 'https://sketchfab.com/3d-models/fa65c20c388d4fcabf179c7558606b84' },
  { what: 'Low Poly 2013 Toyota HiAce', by: 'Alvin.Woodly', url: 'https://sketchfab.com/3d-models/f83b4ed4d8534efb81def77b6c1b642d' },
  { what: 'honda-smart-dio-z4-2006', by: 'PhotoCanon', url: 'https://sketchfab.com/3d-models/ef6060608fe04cacbf6d4c817f494d6c' },
  { what: 'Eric Rigged 001', by: 'Renderpeople', url: 'https://sketchfab.com/3d-models/a46bc9f67aaa415bb4f3241eef900e7f' },
  // รถผู้เล่น: ไลเซนส์ CC BY-NC 4.0 = ห้ามใช้เชิงพาณิชย์ (ดู qa/reports/dev03_models_r2.md)
  { what: 'Vespa / scooter', by: 'henriid', url: 'Sketchfab', license: 'CC BY-NC 4.0 (ใช้เพื่อการศึกษา/ไม่ใช่เชิงพาณิชย์) — ดัดแปลง: ลบตัวหนังสือ/ตรา/ทะเบียน ลดขนาดไฟล์' },
  { what: 'Remy', by: 'Mixamo (Adobe)', url: 'https://www.mixamo.com', license: 'Mixamo — จัดท่า แต่งสีชุด และใส่หมวกกันน็อกในเกม' }
];
export const LICENSE_NOTE = 'โมเดล 3D ใช้ภายใต้สัญญาอนุญาต Creative Commons Attribution 4.0 (CC BY 4.0) · Texture จาก Poly Haven (CC0) · ภาพฉาก ตัวละครพี่วินัย และภาพหน้าเริ่มเกมจาก Storyboard PIM Safety Challenge';

// ขนาดจริง (ม.) และการหมุนให้หน้ารถหันไปทาง -z
const SPECS = {
  city: { url: cityUrl, length: 4.44, rotY: Math.PI, hide: /shadow/i, tintMat: /^body$/i },
  dmax: { url: dmaxUrl, length: 5.27, rotY: 0 },
  hiace: { url: hiaceUrl, length: 4.84, rotY: Math.PI, tintMat: /^base$/i },
  // โมเดล Dio ไม่มีสี/texture มาให้ จึงใส่วัสดุเองตามชิ้นส่วน
  dio: {
    url: dioUrl, length: 1.78, rotY: -Math.PI / 2, tintMesh: /^polySurface1/,
    parts: [
      [/^polySurface1/, { color: 0xf4c20d, roughness: 0.35, metalness: 0.1 }],
      [/^pCylinder1[23]_/, { color: 0x161616, roughness: 0.85 }],
      [/^pCylinder[23]_/, { color: 0xc9ccd0, roughness: 0.15, metalness: 1 }],
      [/./, { color: 0x3a3c40, roughness: 0.5, metalness: 0.6 }]
    ]
  },
  eric: { url: ericUrl, height: 1.72, rotY: Math.PI, skinned: true },
  // รถผู้เล่น (Blender จัดให้หน้ารถชี้ -z ยาว 1.80 ม. ล้อแตะพื้นแล้ว) + คนขี่ Remy (T-pose จัดท่าใน rider2.js)
  pvespa: { url: pvespaUrl, length: 1.8, rotY: 0 },
  remy: { url: remyUrl, height: 1.72, rotY: Math.PI, skinned: true }
};

const templates = {};
let ready = false;

/** กรอบของเฉพาะ mesh ที่มองเห็น (ไม่นับเงาปลอม/พื้นที่ติดมากับโมเดล) */
export function visibleBox(obj) {
  obj.updateMatrixWorld(true);
  const box = new THREE.Box3();
  const tmp = new THREE.Box3();
  obj.traverse((c) => {
    if (c.isMesh && c.visible) {
      if (c.isInstancedMesh) {
        // InstancedMesh (เช่น ล้อ 4 ล้อที่ใช้ geometry เดียวกัน): ต้องรวมตำแหน่งของทุก instance
        c.computeBoundingBox();
        tmp.copy(c.boundingBox).applyMatrix4(c.matrixWorld);
      } else if (c.isSkinnedMesh) {
        // SkinnedMesh: ต้องคิดตำแหน่งจากกระดูก ไม่ใช่ geometry ดิบ
        c.skeleton.update();
        c.computeBoundingBox();
        tmp.copy(c.boundingBox).applyMatrix4(c.matrixWorld);
      } else {
        // คิดจากจุดยอดจริง (precise) — กล่องของชิ้นที่ถูกหมุน (เช่น ล้อ) จะไม่พองเกินจริงจนรถลอย
        tmp.makeEmpty();
        const pos = c.geometry.attributes.position;
        const v = new THREE.Vector3();
        const step = Math.max(1, Math.floor(pos.count / 4000));
        for (let i = 0; i < pos.count; i += step) tmp.expandByPoint(v.fromBufferAttribute(pos, i).applyMatrix4(c.matrixWorld));
      }
      box.union(tmp);
    }
  });
  return box;
}

function normalize(scene, spec) {
  // ล้อของบางโมเดลติดค่าหมุนแปลกๆ มาจากไฟล์ต้นฉบับ (ล้อเรียงขึ้นแนวตั้ง ทำให้ตัวรถลอย) -> คืนค่าหมุนเป็นปกติ
  if (spec.resetRot) scene.traverse((c) => { if (spec.resetRot.test(c.name || '')) c.quaternion.identity(); });
  scene.traverse((c) => {
    if (c.isMesh) {
      const n = `${c.name} ${c.material && c.material.name}`;
      if (spec.hide && spec.hide.test(n)) c.visible = false;
      c.castShadow = true;
      c.receiveShadow = true;
      if (c.isSkinnedMesh) c.frustumCulled = false;
      if (spec.parts) {
        const hit = spec.parts.find(([re]) => re.test(c.name));
        c.material = new THREE.MeshStandardMaterial(hit[1]);
      }
      if (c.material) c.material.envMapIntensity = 1;
    }
  });
  const pivot = new THREE.Group();
  if (spec.raw) {
    pivot.add(scene);
    pivot.userData.size = new THREE.Vector3(1, 1, 1);
    return pivot;
  }
  const inner = new THREE.Group();
  inner.add(scene);
  inner.rotation.y = spec.rotY;
  pivot.add(inner);
  let box = visibleBox(pivot);
  const size = box.getSize(new THREE.Vector3());
  const k = spec.height ? spec.height / size.y : spec.length / Math.max(size.x, size.z);
  inner.scale.setScalar(k);
  box = visibleBox(pivot);
  const c = box.getCenter(new THREE.Vector3());
  inner.position.set(-c.x, -box.min.y, -c.z);
  pivot.userData.size = box.getSize(new THREE.Vector3());
  if (spec.steer) straighten(pivot, spec.steer);
  return pivot;
}

/** แยกสามเหลี่ยมที่อยู่ในบริเวณคอแฮนด์ แล้วหมุนรอบแกนคอรถ (ใช้กับโมเดลที่หักแฮนด์มา) */
function straighten(pivot, st) {
  pivot.updateMatrixWorld(true);
  const inv = new THREE.Matrix4().copy(pivot.matrixWorld).invert();
  const meshes = [];
  pivot.traverse((c) => { if (c.isMesh) meshes.push(c); });
  const P = new THREE.Vector3(...st.point);
  const q = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(...st.dir).normalize(), st.angle);
  const v = new THREE.Vector3();
  for (const m of meshes) {
    const toPivot = new THREE.Matrix4().multiplyMatrices(inv, m.matrixWorld);
    const back = new THREE.Matrix4().copy(toPivot).invert();
    let g = m.geometry.index ? m.geometry.toNonIndexed() : m.geometry.clone();
    // meshopt บีบอัดตำแหน่งเป็นจำนวนเต็ม → แปลงเป็น float ก่อนแก้
    for (const key of ['position', 'normal']) {
      const a = g.attributes[key];
      if (!a) continue;
      const f = new Float32Array(a.count * 3);
      for (let i = 0; i < a.count; i++) { f[i * 3] = a.getX(i); f[i * 3 + 1] = a.getY(i); f[i * 3 + 2] = a.getZ(i); }
      g.setAttribute(key, new THREE.BufferAttribute(f, 3));
    }
    g.applyMatrix4(toPivot);
    const pos = g.attributes.position;
    const nor = g.attributes.normal;
    const n = new THREE.Vector3();
    const D = new THREE.Vector3(...st.dir).normalize();
    const w = new THREE.Vector3();
    const qa = new THREE.Quaternion();
    const tw = st.twist; // ช่วงบิดแบบค่อยเป็นค่อยไปบนท่อคอรถ (กันรอยแตกตรงรอยตัด)
    for (let i = 0; i < pos.count; i += 3) {
      let cy = 0, cz = 0;
      for (let k = 0; k < 3; k++) { cy += pos.getY(i + k); cz += pos.getZ(i + k); }
      cy /= 3; cz /= 3;
      for (let k = 0; k < 3; k++) {
        v.fromBufferAttribute(pos, i + k);
        let f = 0;
        if (tw) {
          w.copy(v).sub(P);
          const h = w.dot(D);
          const rad = w.clone().addScaledVector(D, -h).length();
          if (v.z <= st.maxZ) {
            // ต่อเนื่องทุกจุด (ไม่ตัดเป็นสามเหลี่ยม) -> ไม่มีรอยฉีก: ท่อคอบิดตามแกน ส่วนอื่นค่อยๆ หมุนในแถบความสูงแคบๆ
            const e = rad < tw.r ? (h - tw.h0) / (tw.h1 - tw.h0) : (v.y - (st.minY - tw.band)) / (2 * tw.band);
            const c = THREE.MathUtils.clamp(e, 0, 1);
            f = c * c * (3 - 2 * c);
          }
        } else if (cy >= st.minY && cz <= st.maxZ) f = 1;
        if (f === 0) continue;
        qa.setFromAxisAngle(D, st.angle * f);
        v.sub(P).applyQuaternion(qa).add(P);
        pos.setXYZ(i + k, v.x, v.y, v.z);
        if (nor) { n.fromBufferAttribute(nor, i + k).applyQuaternion(qa); nor.setXYZ(i + k, n.x, n.y, n.z); }
      }
    }
    g.applyMatrix4(back);
    g.computeBoundingBox();
    g.computeBoundingSphere();
    m.geometry = g;
  }
}

export function animationsOf(name) {
  return templates[name] ? templates[name].userData.animations || [] : [];
}

export async function loadModels(onProgress) {
  const loader = new GLTFLoader();
  loader.setMeshoptDecoder(MeshoptDecoder);
  const names = Object.keys(SPECS);
  let done = 0;
  await Promise.all(
    names.map(async (n) => {
      try {
        const g = await loader.loadAsync(SPECS[n].url);
        templates[n] = normalize(g.scene, SPECS[n]);
        templates[n].userData.animations = g.animations;
      } catch (e) {
        console.warn('[assets] โหลดโมเดลไม่สำเร็จ', n, e);
      }
      done += 1;
      onProgress && onProgress(done / names.length);
    })
  );
  ready = true;
  return templates;
}


export function hasModel(name) {
  return ready && Boolean(templates[name]);
}

/** สร้างสำเนาโมเดล  tint: เปลี่ยนสีตัวถัง (วัสดุที่ชื่อมี body/paint) */
export function instance(name, { tint = null } = {}) {
  const t = templates[name];
  if (!t) return null;
  const obj = SPECS[name].skinned ? cloneSkinned(t) : t.clone(true);
  const spec = SPECS[name];
  // กฎข้อ 13: ไม่แสดงตราสัญลักษณ์ยี่ห้อจริงบนรถ (ชิ้นส่วนตราที่โมเดลแยกไว้)
  // (ไม่ใช้คำว่า emblem: เมช์ grilleEmblem_Kaca ของรถเก๋งคือกระจกทั้งคัน — ตรา H ลบในโมเดลแล้ว)
  obj.traverse((c) => { if (c.isMesh && /badge|logo/i.test(c.name + ' ' + (c.parent ? c.parent.name : ''))) c.visible = false; });
  if (tint !== null && (spec.tintMat || spec.tintMesh)) {
    obj.traverse((c) => {
      if (!c.isMesh || !c.material) return;
      const ok = (spec.tintMesh && spec.tintMesh.test(c.name)) || (spec.tintMat && spec.tintMat.test(c.material.name || ''));
      if (!ok) return;
      c.material = c.material.clone();
      c.material.color = new THREE.Color(tint);
    });
  }
  obj.userData.size = t.userData.size.clone();
  return obj;
}

/**
 * จัดท่าคนขี่ (โครงกระดูก Renderpeople) ให้นั่งบนสกู๊ตเตอร์ มือจับแฮนด์
 * ระบุเป็น "ทิศที่กระดูกชี้" ในพิกัดของตัวคน (หน้า = -z, ขึ้น = +y, x = ด้านข้างของกระดูกฝั่งนั้น)
 * แกน local ของกระดูกจาก FBX ไม่ตรงกันทุกท่อน จึงเล็งทิศแทนการใส่มุมตรงๆ
 */
export const RIDE_POSE = {
  spine: [0, 0.97, -0.24],
  upperleg: [0.12, -0.12, -1],
  lowerleg: [0.03, -1, -0.4],
  foot: [0, -0.2, -1],
  upperarm: [0.3, -0.68, -0.62],
  lowerarm: [0.2, -0.12, -1]
};
/** ตำแหน่งคนขี่เทียบกับตัวรถ Dio (ม.) */
export const RIDER_OFFSET = { x: 0, y: -0.16, z: 0.12 };

const _v = new THREE.Vector3();
function bonePos(rider, b) {
  return rider.worldToLocal(b.getWorldPosition(new THREE.Vector3()));
}
function aim(rider, bone, child, dir, side) {
  if (!bone || !child) return;
  rider.updateMatrixWorld(true);
  const a = bonePos(rider, bone);
  const cur = bonePos(rider, child).sub(a).normalize();
  const target = _v.set(dir[0] * side, dir[1], dir[2]).normalize();
  const dLocal = new THREE.Quaternion().setFromUnitVectors(cur, target);
  const rq = rider.getWorldQuaternion(new THREE.Quaternion());
  const dWorld = rq.clone().multiply(dLocal).multiply(rq.clone().invert());
  const bw = bone.getWorldQuaternion(new THREE.Quaternion());
  const pw = bone.parent.getWorldQuaternion(new THREE.Quaternion());
  bone.quaternion.copy(pw.invert().multiply(dWorld.multiply(bw)));
  bone.updateMatrixWorld(true);
}

export function poseRider(rider, pose = RIDE_POSE) {
  const bones = {};
  rider.traverse((c) => {
    if (c.isBone) {
      bones[c.name.replace(/_\d+$/, '')] = c;
      if (!c.userData.rest) c.userData.rest = c.quaternion.clone();
      c.quaternion.copy(c.userData.rest);
    }
  });
  rider.updateMatrixWorld(true);
  const sideOf = (b) => (b ? Math.sign(bonePos(rider, b).x) || 1 : 1);
  aim(rider, bones.spine_01, bones.neck, pose.spine, 1);
  for (const s of ['l', 'r']) {
    const side = sideOf(bones[`upperleg_${s}`]);
    aim(rider, bones[`upperleg_${s}`], bones[`lowerleg_${s}`], pose.upperleg, side);
    aim(rider, bones[`lowerleg_${s}`], bones[`foot_${s}`], pose.lowerleg, side);
    aim(rider, bones[`foot_${s}`], bones[`ball_${s}`], pose.foot, side);
    const as = sideOf(bones[`upperarm_${s}`]);
    aim(rider, bones[`upperarm_${s}`], bones[`lowerarm_${s}`], pose.upperarm, as);
    aim(rider, bones[`lowerarm_${s}`], bones[`hand_${s}`], pose.lowerarm, as);
  }
  return bones;
}

/** IK สองท่อน: วางข้อมือ (hand) ไปที่ target (พิกัดของตัวคน) ข้อศอกกางออกด้านข้างและลงล่างเล็กน้อย */
export function reachArm(rider, bones, s, target) {
  const up = bones[`upperarm_${s}`], lo = bones[`lowerarm_${s}`], ha = bones[`hand_${s}`];
  if (!up || !lo || !ha) return;
  rider.updateMatrixWorld(true);
  const S = bonePos(rider, up);
  const L1 = bonePos(rider, lo).distanceTo(S), L2 = bonePos(rider, ha).distanceTo(bonePos(rider, lo));
  const T = target.clone();
  const toT = T.clone().sub(S);
  let d = toT.length();
  d = Math.min(d, (L1 + L2) * 0.999);
  const dir = toT.normalize();
  const a = (L1 * L1 - L2 * L2 + d * d) / (2 * d);
  const h = Math.sqrt(Math.max(0, L1 * L1 - a * a));
  const side = Math.sign(S.x) || 1;
  const pole = new THREE.Vector3(side * 0.8, -0.6, 0.15);
  pole.addScaledVector(dir, -pole.dot(dir)).normalize();
  const E = S.clone().addScaledVector(dir, a).addScaledVector(pole, h);
  const dU = E.clone().sub(S).normalize();
  aim(rider, up, lo, [dU.x, dU.y, dU.z], 1);
  rider.updateMatrixWorld(true);
  const El = bonePos(rider, lo);
  const W = S.clone().addScaledVector(dir, d);
  const dL = W.sub(El).normalize();
  aim(rider, lo, ha, [dL.x, dL.y, dL.z], 1);
}

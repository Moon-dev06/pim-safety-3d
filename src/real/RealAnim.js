import * as THREE from 'three';

// การเคลื่อนที่ในฉากเหตุการณ์ให้ดูเป็นธรรมชาติ:
//  - ความเร็วเปลี่ยนแบบค่อยเป็นค่อยไป ชะลอก่อนเข้าโค้ง (แรงเหวี่ยงด้านข้างไม่เกิน aLat)
//  - รถสองล้อเอียงตามโค้งตามฟิสิกส์ (tan φ = v²κ/g) รถยนต์โคลงตัวเล็กน้อย
//  - ตอนชน: รถยนต์เบรกหยุด รถผู้เล่นล้มแล้วไถลไปตามแรงส่ง (ไม่หยุดกึก)
const G = 9.81;
const DT = 1 / 60;

export class SmoothMover {
  /**
   * @param obj Object3D (ถ้ามี userData.tilt จะเอียงตัว)
   * @param path Path (systems/Path.js)
   * opts: speed (m/s), delay (s), v0 ความเร็วเริ่ม, accel, decel, aLat, twoWheel, stopAtEnd
   */
  constructor(obj, path, opts = {}) {
    this.obj = obj;
    this.path = path;
    this.o = { speed: 5, delay: 0, v0: 0, accel: 2.2, decel: 3.5, aLat: 2.4, twoWheel: false, stopAtEnd: false, ...opts };
    this.buildProfile();
    this.reset();
  }

  // ความเร็วสูงสุดที่แต่ละระยะทาง (ชะลอก่อนโค้ง ชะลอก่อนจุดจอด)
  buildProfile() {
    const { speed, aLat, decel, stopAtEnd } = this.o;
    const L = this.path.length;
    const step = 0.5;
    const n = Math.max(2, Math.ceil(L / step) + 1);
    const vmax = new Float32Array(n);
    for (let i = 0; i < n; i++) {
      const k = Math.abs(this.curv(i * step));
      vmax[i] = Math.min(speed, k > 1e-4 ? Math.sqrt(aLat / k) : speed);
    }
    if (stopAtEnd) vmax[n - 1] = 0;
    for (let i = n - 2; i >= 0; i--) vmax[i] = Math.min(vmax[i], Math.sqrt(vmax[i + 1] ** 2 + 2 * decel * step));
    this.prof = { vmax, step, n };
  }

  curv(s) {
    const L = this.path.length;
    const a = this.path.at(Math.max(0, s - 0.4)).a;
    const b = this.path.at(Math.min(L, s + 0.4)).a;
    let d = b - a;
    while (d > Math.PI) d -= 2 * Math.PI;
    while (d < -Math.PI) d += 2 * Math.PI;
    return d / 0.8;
  }

  vLimit(s) {
    const { vmax, step, n } = this.prof;
    const i = Math.min(n - 1, Math.max(0, Math.floor(s / step)));
    return vmax[i];
  }

  reset() {
    this.t = 0;
    this.s = Math.min(this.o.s0 || 0, this.path.length);
    this.v = this.o.v0;
    this.phi = 0;
    this.crashed = false;
    this.slide = null;
  }

  /** ก้าวเวลา คืนค่าตำแหน่ง {x,z,a} (ไม่แตะ object) */
  step(dt) {
    this.t += dt;
    if (this.crashed) {
      this.v = Math.max(0, this.v - (this.crashDecel || 6) * dt);
      this.s += this.v * dt;
    } else if (this.t >= this.o.delay) {
      const lim = this.vLimit(this.s + Math.max(1, this.v * 0.4));
      const want = Math.min(this.o.speed, lim);
      if (this.v < want) this.v = Math.min(want, this.v + this.o.accel * dt);
      else this.v = Math.max(want, this.v - this.o.decel * dt);
      this.s = Math.min(this.path.length, this.s + this.v * dt);
    }
    return this.path.at(Math.min(this.s, this.path.length));
  }

  update(dt) {
    const p = this.step(dt);
    const o = this.obj;
    o.position.x = p.x;
    o.position.z = p.z;
    o.rotation.y = p.a;
    const tilt = o.userData.tilt;
    if (tilt && !this.fallen) {
      const k = this.curv(this.s);
      const target = this.o.twoWheel ? Math.atan((this.v * this.v * k) / G) : -Math.atan((this.v * this.v * k) / G) * 0.08;
      this.phi += (THREE.MathUtils.clamp(target, -0.6, 0.6) - this.phi) * Math.min(1, dt * 6);
      tilt.rotation.z = this.phi;
    }
    return p;
  }

  /** จำลองล่วงหน้า (ใช้หาจังหวะชน) */
  trace(T) {
    const save = { t: this.t, s: this.s, v: this.v };
    this.reset();
    const out = [];
    for (let t = 0; t <= T; t += DT) out.push(this.step(DT));
    Object.assign(this, save);
    return out;
  }

  get done() {
    return this.s >= this.path.length - 0.01 || (this.crashed && this.v <= 0.01);
  }
}

/** ชนกันไหม: กล่องของ b (กว้าง/ยาว) เทียบตำแหน่ง a ในพิกัดของ b */
// ระยะเผื่อของกล่องตอนนับว่าชน (เมช์จริงใหญ่กว่ากล่องเล็กน้อยที่กระจก/แฮนด์)
const HIT_M0 = 0.1;
// สองล้อกับสองล้อ: กล่องแคบกว่าแฮนด์/กระจกจริง จึงเผื่อมากกว่า
const hitM = (a, b) => (a.obj.userData.size.w < 1.2 && b.obj.userData.size.w < 1.2 ? 0.25 : HIT_M0);

export function overlap(pa, pb, sizeA, sizeB, full = false, margin = 0) {
  const dx = pa.x - pb.x;
  const dz = pa.z - pb.z;
  const c = Math.cos(pb.a), s = Math.sin(pb.a);
  const lx = dx * c - dz * s;
  const lz = dx * s + dz * c;
  if (full) {
    // กล่องเต็ม (หมุนตาม a ทั้งสองคัน) ใช้ตรวจการชนจริง/กันทะลุ — ใช้ภาพฉายแกนแบบ SAT
    return obbHit(pa, sizeA, pb, sizeB, margin);
  }
  return Math.abs(lx) < sizeB.w / 2 + sizeA.w / 2 * 0.8 && Math.abs(lz) < sizeB.l / 2 + sizeA.l / 2 * 0.6;
}

function obbHit(pa, sa, pb, sb, m) {
  const axes = (p) => [[Math.cos(p.a), -Math.sin(p.a)], [Math.sin(p.a), Math.cos(p.a)]]; // [ขวา(w), หน้า(l)] ในระนาบ x,z
  const A = axes(pa), B = axes(pb);
  const ha = [sa.w / 2 + m / 2, sa.l / 2 + m / 2], hb = [sb.w / 2 + m / 2, sb.l / 2 + m / 2];
  const d = [pb.x - pa.x, pb.z - pa.z];
  for (const ax of [...A, ...B]) {
    const proj = (Ax, h) => h[0] * Math.abs(Ax[0][0] * ax[0] + Ax[0][1] * ax[1]) + h[1] * Math.abs(Ax[1][0] * ax[0] + Ax[1][1] * ax[1]);
    if (Math.abs(d[0] * ax[0] + d[1] * ax[1]) > proj(A, ha) + proj(B, hb)) return false;
  }
  return true;
}

/** ปรับ delay ของ other ให้ชนกับ player จริงระหว่างเวลา tMin..tMax (คืน delay และเวลาที่ชน) */
export function timeCollision(player, other, { tMin = 2.5, tMax = 7, T = 12, delays = [0, 5], lead = 0 } = {}) {
  // ค้นหาจังหวะให้ชนกันจริงในช่วงเวลา tMin..tMax:
  //  1) ลองหน่วงเวลาออกตัวของ other ก่อน (ดูเป็นธรรมชาติที่สุด)
  //  2) ถ้าไม่เจอและอนุญาต lead (เมตร) ให้ other เริ่มไกล/ใกล้ขึ้นตามเส้นทาง
  const pt = player.trace(T);
  const sa = player.obj.userData.size, sb = other.obj.userData.size;
  const mid = (tMin + tMax) / 2;
  const s0Orig = other.o.s0 || 0, dOrig = other.o.delay || 0;
  const tryOne = () => {
    const ot = other.trace(T);
    for (let i = 0; i < pt.length; i++) {
      const t = i * DT;
      if (t > tMax) return null;
      if (overlap(pt[i], ot[i], sa, sb)) return t >= tMin ? t : null;
    }
    return null;
  };
  let best = null;
  for (let d = delays[0]; d <= delays[1] + 1e-6; d += 0.05) {
    other.o.delay = d; other.o.s0 = s0Orig;
    const t = tryOne();
    if (t != null && (!best || Math.abs(t - mid) < Math.abs(best.t - mid))) best = { delay: d, s0: s0Orig, t };
  }
  if (!best && lead > 0) {
    // เลื่อนจุดเริ่มทีละ 0.5 ม. ใกล้ที่สุดก่อน (หยุดเมื่อเจอ)
    for (let k = 1; k <= lead * 2 && !best; k++) {
      const s0 = s0Orig + k * 0.5;
      for (let d = 0; d <= 1.5 + 1e-6; d += 0.1) {
        other.o.delay = d; other.o.s0 = s0;
        const t = tryOne();
        if (t != null && (!best || Math.abs(t - mid) < Math.abs(best.t - mid))) best = { delay: d, s0, t };
      }
    }
  }
  other.o.delay = best ? best.delay : dOrig;
  other.o.s0 = best ? best.s0 : s0Orig;
  other.reset();
  return best;
}

/**
 * เล่นเหตุการณ์: movers, hit {player, other, effect:'fall'|'graze'}, events [{t, fn}], duration, holdAfterHit, onHit
 */
export default class RealAnim {
  constructor({ movers, hit = null, events = [], duration = 10, holdAfterHit = 2, onHit = null }) {
    this.movers = movers;
    this.hit = hit;
    this.events = events.slice().sort((a, b) => a.t - b.t);
    this.duration = duration;
    this.hold = holdAfterHit;
    this.onHit = onHit;
    this.t = 0;
    this.hitT = null;
    this.done = false;
  }

  update(dt) {
    if (this.done) return;
    this.t += dt;
    while (this.events.length && this.events[0].t <= this.t) this.events.shift().fn();
    const prev = this.hitT !== null ? this.movers.map((m) => ({ m, s: m.s, x: m.obj.position.x, z: m.obj.position.z, a: m.obj.rotation.y })) : null;
    for (const m of this.movers) m.update(dt);
    if (prev) {
      // หลังชน: ห้ามรถไถลทะลุกัน ถ้าซ้อนกันให้ถอยกลับเฟรมก่อนแล้วหยุด
      // ทุกคู่ที่มีรถที่ชนแล้วเกี่ยวข้อง (รถคันอื่นต้องเบรกหยุดก่อนถึงรถที่ล้ม ไม่ใช่วิ่งทะลุ)
      const { player, other } = this.hit;
      const P = (m) => ({ x: m.obj.position.x, z: m.obj.position.z, a: m.obj.rotation.y });
      const stuck = new Set();
      for (const a of [player, other]) for (const b of this.movers) {
        if (a === b || stuck.has(b) && stuck.has(a)) continue;
        const mg = (a === player && b === other) || (a === other && b === player) ? (this.hit.margin ?? hitM(a, b)) : 0.5;
        if (overlap(P(a), P(b), a.obj.userData.size, b.obj.userData.size, true, mg)) {
          stuck.add(b);
          if (b === player || b === other) stuck.add(a);
        }
      }
      for (const q of prev) if (stuck.has(q.m)) { q.m.s = q.s; q.m.v = 0; q.m.obj.position.x = q.x; q.m.obj.position.z = q.z; q.m.obj.rotation.y = q.a; }
    }
    if (this.hit && this.hitT === null) {
      const { player, other } = this.hit;
      const pa = { x: player.obj.position.x, z: player.obj.position.z, a: player.obj.rotation.y };
      const pb = { x: other.obj.position.x, z: other.obj.position.z, a: other.obj.rotation.y };
      if (overlap(pa, pb, player.obj.userData.size, other.obj.userData.size, true, this.hit.margin ?? hitM(player, other))) this.doHit();
    }
    if (this.hitT !== null) {
      this.animateFall(dt);
      if (this.t - this.hitT > this.hold) this.done = true;
    } else if (this.t > this.duration || this.movers.every((m) => m.done)) this.done = true;
  }

  doHit() {
    const { player, other, effect } = this.hit;
    this.hitT = this.t;
    other.crashed = true;
    other.crashDecel = 7;
    player.crashed = true;
    player.crashDecel = effect === 'fall' ? 4.5 : 8;
    if (effect === 'fall') {
      player.fallen = true;
      // ล้มไปทางตรงข้ามกับด้านที่ถูกชน
      const toOther = new THREE.Vector3().subVectors(other.obj.position, player.obj.position);
      const right = new THREE.Vector3(Math.cos(player.obj.rotation.y), 0, -Math.sin(player.obj.rotation.y));
      this.fallDir = toOther.dot(right) > 0 ? 1 : -1; // ถูกชนจากขวา -> ล้มซ้าย
      this.fall0 = player.obj.userData.tilt ? player.obj.userData.tilt.rotation.z : 0;
      // ยกตัวรถตอนล้มนอนให้จุดต่ำสุดแตะพื้นพอดี (ไม่จมถนน)
      this.fallLift = lowestLift(player.obj, player.obj.userData.tilt, this.fallDir * 1.38);
    }
    if (this.onHit) this.onHit(effect);
  }

  animateFall() {
    const { player, effect } = this.hit;
    const tilt = player.obj.userData.tilt;
    if (!tilt) return;
    const e = Math.min(1, (this.t - this.hitT) / 0.6);
    const ease = e * e * (3 - 2 * e);
    if (effect === 'fall') {
      tilt.rotation.z = this.fall0 + (this.fallDir * 1.38 - this.fall0) * ease;
      tilt.position.y = (this.fallLift || 0.02) * ease;
    } else {
      // เฉี่ยว: เซแล้วตั้งตัว
      tilt.rotation.z = Math.sin(e * Math.PI) * 0.35;
    }
  }
}

/** กันรถฉากหลังวิ่งทะลุกัน: ถ้าคู่ไหนชนกันในการจำลอง ให้คันหลังออกตัวช้าลงจนไม่ชน (ยกเว้นคู่ที่ตั้งใจให้ชน) */
export function keepApart(movers, exempt = [], T = 14) {
  const isEx = (a, b) => exempt.some(([x, y]) => (x === a && y === b) || (x === b && y === a));
  for (let j = 1; j < movers.length; j++) {
    for (let tries = 0; tries < 30; tries++) {
      const tj = movers[j].trace(T);
      let hit = false;
      for (let i = 0; i < j && !hit; i++) {
        if (isEx(movers[i], movers[j])) continue;
        const ti = movers[i].trace(T);
        for (let k = 0; k < tj.length; k += 2) {
          if (overlap(tj[k], ti[k], movers[j].obj.userData.size, movers[i].obj.userData.size, true, 0.5)) { hit = true; break; }
        }
      }
      if (!hit) break;
      movers[j].o.delay += 0.3;
    }
  }
}

/** ระยะที่ต้องยก tilt ขึ้นเพื่อให้จุดต่ำสุด (ทุก vertex) อยู่ที่พื้น เมื่อเอียง rotZ */
export function lowestLift(root, tilt, rotZ) {
  if (!tilt) return 0;
  const r0 = tilt.rotation.z, y0 = tilt.position.y;
  tilt.rotation.z = rotZ; tilt.position.y = 0;
  root.updateMatrixWorld(true);
  const gy = root.getWorldPosition(new THREE.Vector3()).y;
  const v = new THREE.Vector3();
  let mn = Infinity;
  tilt.traverse((m) => {
    if (!m.isMesh || m.name === 'blob' || !m.visible) return;
    const pa = m.geometry.attributes.position;
    const st = Math.max(1, Math.floor(pa.count / 4000));
    for (let i = 0; i < pa.count; i += st) {
      v.fromBufferAttribute(pa, i);
      if (m.isSkinnedMesh) m.applyBoneTransform(i, v);
      v.applyMatrix4(m.matrixWorld);
      if (v.y < mn) mn = v.y;
    }
  });
  tilt.rotation.z = r0; tilt.position.y = y0;
  root.updateMatrixWorld(true);
  return Number.isFinite(mn) ? Math.max(0, gy - mn) + 0.005 : 0.02;
}

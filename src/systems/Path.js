// Path — เส้นทางสำหรับแอนิเมชันรถ (เส้นตรง + โค้ง) บนพื้น x/z
// มุม a = rotation.y ของโมเดล (โมเดลหันหน้า -z): ทิศไปข้างหน้า = (-sin a, -cos a)
// เลี้ยวขวา = a ลดลง, เลี้ยวซ้าย = a เพิ่มขึ้น

const fwd = (a) => ({ x: -Math.sin(a), z: -Math.cos(a) });
const right = (a) => ({ x: Math.cos(a), z: -Math.sin(a) });

export default class Path {
  constructor(x, z, a) {
    this.start = { x, z, a };
    this.cur = { x, z, a };
    this.segs = [];
    this.length = 0;
  }

  straight(len) {
    const { x, z, a } = this.cur;
    const f = fwd(a);
    this.segs.push({ type: 'line', s0: this.length, len, x, z, a });
    this.length += len;
    this.cur = { x: x + f.x * len, z: z + f.z * len, a };
    return this;
  }

  /** dir: 'right' | 'left', angle เป็นเรเดียน */
  arc(radius, angle, dir = 'right') {
    const { x, z, a } = this.cur;
    const r = right(a);
    const sign = dir === 'right' ? 1 : -1;
    const cx = x + r.x * radius * sign;
    const cz = z + r.z * radius * sign;
    const len = radius * angle;
    this.segs.push({ type: 'arc', s0: this.length, len, cx, cz, radius, a0: a, sign, angle });
    this.length += len;
    const a1 = a - sign * angle;
    const r1 = right(a1);
    this.cur = { x: cx - r1.x * radius * sign, z: cz - r1.z * radius * sign, a: a1 };
    return this;
  }

  /** ตำแหน่งที่ระยะ s (เมตร) */
  at(s) {
    if (this.segs.length === 0) return { ...this.start };
    const d = Math.max(0, Math.min(this.length, s));
    let seg = this.segs[this.segs.length - 1];
    for (const sg of this.segs) {
      if (d <= sg.s0 + sg.len) {
        seg = sg;
        break;
      }
    }
    const u = d - seg.s0;
    if (seg.type === 'line') {
      const f = fwd(seg.a);
      return { x: seg.x + f.x * u, z: seg.z + f.z * u, a: seg.a };
    }
    const a = seg.a0 - seg.sign * (u / seg.radius);
    const r = right(a);
    return { x: seg.cx - r.x * seg.radius * seg.sign, z: seg.cz - r.z * seg.radius * seg.sign, a };
  }
}

/**
 * Mover — ขยับวัตถุตามเส้นทางด้วยความเร็วคงที่หลังช่วงออกตัว
 * delay: วินาทีก่อนเริ่ม, speed: m/s, accelTime: วินาทีที่ใช้ออกตัว
 */
export class Mover {
  constructor(object, path, { speed = 5, delay = 0, accelTime = 0.8 } = {}) {
    this.object = object;
    this.path = path;
    this.speed = speed;
    this.delay = delay;
    this.accelTime = accelTime;
    this.frozenAt = null; // หยุดที่ระยะนี้ (หลังชน)
    this.s = 0;
  }

  distanceAt(t) {
    const tau = t - this.delay;
    if (tau <= 0) return 0;
    const ta = this.accelTime;
    if (ta > 0 && tau < ta) return (0.5 * this.speed * tau * tau) / ta;
    return this.speed * (tau - ta / 2);
  }

  update(t) {
    this.s = this.frozenAt !== null ? this.frozenAt : this.distanceAt(t);
    const p = this.path.at(this.s);
    this.object.position.x = p.x;
    this.object.position.z = p.z;
    this.object.rotation.y = p.a;
    return p;
  }

  freeze() {
    if (this.frozenAt === null) this.frozenAt = this.s;
  }

  get done() {
    return this.s >= this.path.length;
  }
}

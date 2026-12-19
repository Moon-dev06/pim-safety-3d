// ScriptedAnim — เล่นเหตุการณ์จำลองแบบกำหนดเวลา (ใช้ตอนเฉลยแต่ละตัวเลือก และตอนขับผ่านอย่างปลอดภัย)
// movers: รายการ Mover, hit: {a, b, radius, effect:'fall'|'graze', fallbackT}
// events: [{t, fn}] เรียกครั้งเดียวเมื่อถึงเวลา (เปลี่ยนไฟ, คำบรรยาย, ฯลฯ)

export default class ScriptedAnim {
  constructor({ movers = [], hit = null, events = [], duration = 5, holdAfterHit = 1.6, player = null, onHit = null }) {
    this.movers = movers;
    this.hit = hit;
    this.events = events.map((e) => ({ ...e, fired: false })).sort((x, y) => x.t - y.t);
    this.duration = duration;
    this.holdAfterHit = holdAfterHit;
    this.player = player;
    this.onHit = onHit;
    this.t = 0;
    this.hitAt = null;
    this.done = false;
  }

  update(dt) {
    if (this.done) return;
    this.t += dt;
    const t = this.t;
    for (const m of this.movers) m.update(t);
    for (const e of this.events) {
      if (!e.fired && t >= e.t) {
        e.fired = true;
        e.fn();
      }
    }

    if (this.hit && this.hitAt === null) {
      const { a, b, radius, fallbackT } = this.hit;
      const d = Math.hypot(a.position.x - b.position.x, a.position.z - b.position.z);
      // fallbackT: กันกรณีจังหวะคลาดกันบนเครื่องช้า ให้เกิดเหตุการณ์แน่นอน
      if (d < radius || t >= fallbackT) {
        this.hitAt = t;
        this.movers.forEach((m) => m.freeze());
        this.onHit && this.onHit(this.hit.effect);
      }
    }

    if (this.hitAt !== null && this.player) {
      const k = t - this.hitAt;
      const tilt = this.player.userData.tilt;
      if (this.hit.effect === 'fall') {
        // รถล้มไปด้านข้าง
        const p = Math.min(1, k / 0.45);
        const e = p * p * (3 - 2 * p);
        // มุมคนขี่ (POV) ใช้มุมล้มน้อยกว่า + ลดระดับสายตาลง
        tilt.rotation.z = (this.player.userData.fallRoll ?? -1.35) * e;
        if (this.player.userData.fallDrop) tilt.position.y = -this.player.userData.fallDrop * e;
      } else {
        // เฉี่ยว: ส่ายแล้วทรงตัวกลับ
        tilt.rotation.z = Math.sin(k * 18) * 0.35 * Math.exp(-k * 2.2);
      }
    }

    if (this.hitAt !== null ? t - this.hitAt >= this.holdAfterHit : t >= this.duration) {
      this.done = true;
    }
  }
}

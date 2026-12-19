// LeanInput — คำสั่งเอียงรถแบบต่อเนื่อง (-1 ซ้ายสุด .. +1 ขวาสุด) + คันเร่ง/เบรก
//   มือถือ: เอียงโทรศัพท์ (แนวนอน) = เอียงรถ, ปุ่มเร่ง/เบรกบนจอ
//   คีย์บอร์ด: ← → / A D เอียง, ↑ / W เร่ง, ↓ / S / Space เบรก
// ค่าเอียงเต็มที่ของโทรศัพท์ (องศา) ที่นับเป็นคำสั่ง ±1
const TILT_FULL_DEG = 28;
const TILT_DEAD_DEG = 1.5;

export default class LeanInput {
  constructor() {
    this.lean = 0; // -1..1
    this.throttle = 0; // 0..1
    this.brake = 0; // 0..1
    this.enabled = true;
    this.mode = 'keys';
    this.keys = new Set();
    this.btn = { accel: 0, brake: 0, left: 0, right: 0 };
    this.tilt = { raw: null, neutral: null, value: 0, last: 0 };
    this._keyLean = 0;
    this.onKeyDown = (e) => {
      if (['ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown', ' '].includes(e.key)) e.preventDefault();
      this.keys.add(e.key.toLowerCase());
    };
    this.onKeyUp = (e) => this.keys.delete(e.key.toLowerCase());
    this.onBlur = () => { this.keys.clear(); this.btn = { accel: 0, brake: 0, left: 0, right: 0 }; };
    this.onOrientation = (e) => this.handleOrientation(e);
    window.addEventListener('keydown', this.onKeyDown);
    window.addEventListener('keyup', this.onKeyUp);
    window.addEventListener('blur', this.onBlur);
  }

  enableTilt() {
    this.disableTilt();
    this.mode = 'tilt';
    this.tilt.neutral = null;
    this.tilt.last = 0;
    window.addEventListener('deviceorientation', this.onOrientation);
    return new Promise((res) => setTimeout(() => res(this.tilt.last > 0 ? 'ok' : 'unsupported'), 1500));
  }

  disableTilt() {
    window.removeEventListener('deviceorientation', this.onOrientation);
    this.mode = 'keys';
  }

  /** ตั้งท่าถือเครื่องปัจจุบันเป็นจุดตรง */
  recenter() {
    if (this.tilt.raw !== null) this.tilt.neutral = this.tilt.raw;
  }

  handleOrientation(e) {
    if (e.beta === null && e.gamma === null) return;
    let angle = 0;
    try {
      angle = screen.orientation && typeof screen.orientation.angle === 'number' ? screen.orientation.angle : window.orientation || 0;
    } catch {
      angle = 0;
    }
    let raw;
    if (angle === 90) raw = e.beta;
    else if (angle === -90 || angle === 270) raw = -e.beta;
    else raw = e.gamma;
    if (typeof raw !== 'number' || Number.isNaN(raw)) return;
    this.tilt.raw = raw;
    this.tilt.last = performance.now();
    if (this.tilt.neutral === null) this.tilt.neutral = raw;
    this.tilt.value = raw - this.tilt.neutral;
  }

  update(dt) {
    if (!this.enabled) {
      this.lean = 0; this.throttle = 0; this.brake = 0;
      return;
    }
    const k = this.keys;
    const left = k.has('arrowleft') || k.has('a') || this.btn.left;
    const right = k.has('arrowright') || k.has('d') || this.btn.right;
    // คีย์บอร์ด: กดค้างแล้วค่าเอียงค่อยๆ เพิ่ม (ปล่อยแล้วคืนตรง) ให้ความรู้สึกเหมือนโยกตัว
    const target = (right ? 1 : 0) - (left ? 1 : 0);
    const rate = target === 0 ? 3.2 : 2.2;
    this._keyLean += Math.max(-rate * dt, Math.min(rate * dt, target - this._keyLean));
    let lean = this._keyLean;
    if (this.mode === 'tilt' && this.tilt.last > 0) {
      let v = this.tilt.value;
      v = Math.sign(v) * Math.max(0, Math.abs(v) - TILT_DEAD_DEG);
      lean = Math.max(-1, Math.min(1, v / TILT_FULL_DEG));
    }
    this.lean = lean;
    this.throttle = k.has('arrowup') || k.has('w') || this.btn.accel ? 1 : 0;
    this.brake = k.has('arrowdown') || k.has('s') || k.has(' ') || this.btn.brake ? 1 : 0;
  }
}

// Input — คีย์บอร์ด / ปุ่มบนจอ / เอียงเครื่อง → laneTarget + throttle
//   Desktop: ← → / A D เปลี่ยนเลน, ↑ / W เร่ง, ↓ / S เบรก
//   มือถือ: ปุ่มบนจอ หรือเอียงเครื่อง (เอียงซ้าย/ตรง/ขวา = เลนซ้าย/กลาง/ขวา)

const MODE_KEY = 'pim3d_control_mode';
const TILT_ON = 12;
const TILT_OFF = 7;
const TILT_TIMEOUT_MS = 1500;

export async function requestTiltPermission() {
  if (typeof window.DeviceOrientationEvent === 'undefined') return 'unsupported';
  const DOE = window.DeviceOrientationEvent;
  if (typeof DOE.requestPermission === 'function') {
    try {
      return (await DOE.requestPermission()) === 'granted' ? 'granted' : 'denied';
    } catch {
      return 'denied';
    }
  }
  return 'granted';
}

export function isTouchDevice() {
  try {
    return window.matchMedia('(pointer: coarse)').matches || 'ontouchstart' in window;
  } catch {
    return false;
  }
}

export function loadControlMode() {
  try {
    return window.localStorage.getItem(MODE_KEY) === 'tilt' ? 'tilt' : 'buttons';
  } catch {
    return 'buttons';
  }
}

export function saveControlMode(mode) {
  try {
    window.localStorage.setItem(MODE_KEY, mode);
  } catch {
    /* จำไม่ได้แต่เล่นต่อได้ */
  }
}

export default class Input {
  constructor({ lanes = 3, startLane = 1 } = {}) {
    this.lanes = lanes;
    this.laneTarget = startLane;
    this.throttle = 0;
    this.buttonThrottle = 0;
    this.enabled = true;
    this.mode = 'buttons';
    this.keys = new Set();
    this.tilt = { raw: null, neutral: null, value: 0, zone: 0, lastEventAt: 0 };

    this.onKeyDown = (e) => {
      if (['ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown', ' '].includes(e.key)) e.preventDefault();
      const k = e.key.toLowerCase();
      if (!this.keys.has(k)) {
        if (k === 'arrowleft' || k === 'a') this.pressLeft();
        if (k === 'arrowright' || k === 'd') this.pressRight();
      }
      this.keys.add(k);
    };
    this.onKeyUp = (e) => this.keys.delete(e.key.toLowerCase());
    this.onBlur = () => {
      this.keys.clear();
      this.buttonThrottle = 0;
    };
    this.onOrientation = (e) => this.handleOrientation(e);
    window.addEventListener('keydown', this.onKeyDown);
    window.addEventListener('keyup', this.onKeyUp);
    window.addEventListener('blur', this.onBlur);
  }

  pressLeft() {
    if (this.enabled) this.laneTarget = Math.max(0, this.laneTarget - 1);
  }

  pressRight() {
    if (this.enabled) this.laneTarget = Math.min(this.lanes - 1, this.laneTarget + 1);
  }

  setButtonThrottle(v) {
    this.buttonThrottle = v;
  }

  enableTilt() {
    this.disableTilt();
    this.mode = 'tilt';
    this.tilt.neutral = null;
    this.tilt.zone = 0;
    this.tilt.lastEventAt = 0;
    window.addEventListener('deviceorientation', this.onOrientation);
    return new Promise((resolve) => setTimeout(() => resolve(this.tilt.lastEventAt > 0 ? 'ok' : 'unsupported'), TILT_TIMEOUT_MS));
  }

  disableTilt() {
    window.removeEventListener('deviceorientation', this.onOrientation);
    this.mode = 'buttons';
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
    this.tilt.lastEventAt = performance.now();
    if (this.tilt.neutral === null) this.tilt.neutral = raw;
    this.tilt.value = raw - this.tilt.neutral;
  }

  updateTilt() {
    const t = this.tilt;
    const v = t.value;
    if (t.zone === 0) {
      if (v <= -TILT_ON) t.zone = -1;
      else if (v >= TILT_ON) t.zone = 1;
    } else if (t.zone === -1 && v > -TILT_OFF) {
      t.zone = v >= TILT_ON ? 1 : 0;
    } else if (t.zone === 1 && v < TILT_OFF) {
      t.zone = v <= -TILT_ON ? -1 : 0;
    }
    this.laneTarget = Math.max(0, Math.min(this.lanes - 1, Math.floor(this.lanes / 2) + t.zone));
  }

  update() {
    if (!this.enabled) {
      this.throttle = 0;
      return;
    }
    if (this.mode === 'tilt') this.updateTilt();
    let th = this.buttonThrottle;
    if (this.keys.has('arrowup') || this.keys.has('w')) th = 1;
    else if (this.keys.has('arrowdown') || this.keys.has('s')) th = -1;
    this.throttle = th;
  }

  destroy() {
    window.removeEventListener('keydown', this.onKeyDown);
    window.removeEventListener('keyup', this.onKeyUp);
    window.removeEventListener('blur', this.onBlur);
    window.removeEventListener('deviceorientation', this.onOrientation);
  }
}

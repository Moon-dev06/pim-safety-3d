import * as THREE from 'three';
import { CONFIG, UI } from '../config.js';
import { loadModels, visibleBox, CREDITS, LICENSE_NOTE } from '../world/assets.js';
import { makeRandomCar, makeSedan, makePickup, makeVan, makeBike, OUTFIT, makeRoundMirror, WHEELED } from '../world/vehicles.js';
import { requestTiltPermission, isTouchDevice, loadControlMode, saveControlMode } from '../systems/Input.js';
import { playSfx, unlockAudio } from '../systems/Audio.js';
import Path from '../systems/Path.js';
import Hud, { esc } from '../ui/Hud.js';
import LeanInput from './LeanInput.js';
import { loadWorld, bl } from './World.js';
import { buildRig } from '../pov/rig.js';
import { installLook, makeGlow } from './look.js';
import RealAnim, { SmoothMover, timeCollision, keepApart, lowestLift } from './RealAnim.js';
import introUrl from '../assets/photos/intro.jpg';
import winaiUrl from '../assets/photos/winai_open.webp';
import lessonUrl from '../assets/photos/l1_lesson.jpg';
import levelData from '../data/levels.json';

// ด่าน 1 (ฉากจริง): ถนนแจ้งวัฒนะ-ปากเกร็ด ก่อนถึงช่องกลับรถหน้าป้อมตำรวจจราจรปากเกร็ด
// ผู้เล่นขี่มุมคนขี่ ~170 ม. เอียงโทรศัพท์เพื่อเลี้ยวและทรงตัว แล้วหยุดก่อนเส้นที่ทางแยก -> คำถามจุดเสี่ยง A/B/C

const KMH = 3.6;
const G = 9.81;
const PI = Math.PI;

// ข้อความที่เกมเขียนเอง (ไม่มีใน Storyboard) — [ต้องยืนยันกับเจ้าของเนื้อหา]
const UI_REAL = {
  loading: 'กำลังโหลดฉาก',
  navStop: 'ชะลอ หยุดรถก่อนถึงเส้น', // อิงจากการ์ดความรู้: "ควรหยุดรถก่อนถึงเส้น"
  passedLine: 'หยุดรถเลยเส้น',
  closer: 'ขยับเข้าไปใกล้เส้นหยุดอีกนิด', // [ข้อความที่ทีมเขียนเอง — รอโอห์มยืนยัน]
  fell: 'รถล้ม! เร่งเครื่องและเอียงเครื่องกลับเพื่อทรงตัว', // [ข้อความที่ทีมเขียนเอง — โอห์มสั่งเพิ่มคำว่า "เร่งเครื่อง" 3 ธ.ค.]
  curb: 'ระวังขอบทาง!', // [ข้อความที่ทีมเขียนเอง — รอโอห์มยืนยัน]
  keyboard: '← → เอียงรถ   ↑ เร่ง   ↓ เบรก',
  tiltHint: 'เอียงโทรศัพท์เพื่อเลี้ยว ขี่ช้ารถจะทรงตัวยาก', // [ข้อความที่ทีมเขียนเอง — รอโอห์มยืนยัน]
  recenter: 'ตั้งตรง'
};

const QS = (() => { try { return new URLSearchParams(location.search); } catch { return new URLSearchParams(); } })();
const PHYS = {
  START_Y: -172, // จุดเริ่ม (พิกัด Blender Y) ช่วงถนน 2 เลน
  START_X: -1.6,
  START_V: 8.5, // m/s
  MAX_LEAN: THREE.MathUtils.degToRad(34),
  FALL_LEAN: THREE.MathUtils.degToRad(48),
  K_FOLLOW: 4.6, // ความไวที่ตัวรถเอียงตามคำสั่ง — 5 ธ.ค. โอห์ม: ทรงตัวยากไป ให้ง่ายขึ้น (เดิม 2.4)
  ACCEL: 3.6, // โอห์มเลือก "ถึง 60 ได้": จากความเร็วเริ่มถึง 60 กม./ชม. ในราว 90 ม.
  BRAKE: 6.5,
  DRAG: 0.35,
  MAX_V: 85 / KMH,
  EYE: 1.42,
  STOP_ZONE: [-14, 0.6], // ช่วงหยุดที่นับว่าหยุดก่อนเส้น (Y)
  NPC_SPEED: [5.5, 9]
};

// เมื่อเปิดผ่าน claude.ai artifact ไฟล์ .glb/.hdr ถูกเก็บเป็น asset (/_blob/...) -> แปลง URL ตาม assetmap.json
async function installAssetMap() {
  try {
    const r = await fetch('./assetmap.json');
    if (!r.ok) return;
    const map = await r.json();
    const keys = Object.keys(map);
    THREE.DefaultLoadingManager.setURLModifier((url) => {
      const k = keys.find((key) => url.endsWith(key));
      return k ? map[k] : url;
    });
  } catch {
    /* ไม่มีไฟล์แผนที่ = โหลดตามปกติ */
  }
}

// เงาใต้ท้องรถ (ทำให้รถดูแตะพื้น ไม่ลอย แม้อยู่ไกลเกินระยะเงาจริง)
let BLOB_TEX = null;
function blobTexture() {
  if (BLOB_TEX) return BLOB_TEX;
  const c = document.createElement('canvas');
  c.width = c.height = 128;
  const g = c.getContext('2d');
  const grd = g.createRadialGradient(64, 64, 8, 64, 64, 64);
  grd.addColorStop(0, 'rgba(0,0,0,0.95)');
  grd.addColorStop(0.6, 'rgba(0,0,0,0.8)');
  grd.addColorStop(0.85, 'rgba(0,0,0,0.35)');
  grd.addColorStop(1, 'rgba(0,0,0,0)');
  g.fillStyle = grd;
  g.fillRect(0, 0, 128, 128);
  BLOB_TEX = new THREE.CanvasTexture(c);
  return BLOB_TEX;
}
function addBlobShadow(obj, opacity = 0.85) {
  const s = obj.userData.size || { w: 1.8, l: 4.4 };
  // ใหญ่กว่าตัวรถพอให้เห็นเงาเข้มโผล่รอบตัวรถเมื่อมองจากไกล (เกินระยะเงาจริงของแดด ~28-40 ม. รถจะไม่ดูลอย)
  const mesh = new THREE.Mesh(new THREE.PlaneGeometry(s.w * 1.32, s.l * 1.14), new THREE.MeshBasicMaterial({ map: blobTexture(), transparent: true, depthWrite: false, opacity: Math.min(1, opacity * 1.1), toneMapped: false }));
  mesh.rotation.x = -Math.PI / 2;
  mesh.position.y = 0.025;
  mesh.renderOrder = 2;
  mesh.name = 'blob';
  obj.add(mesh);
  return mesh;
}

// สีเหลืองตามแบบรถหน้า 63 (เหลืองทองอมส้ม) แยกค่าตามการไล่โทนของแต่ละฉาก (มุมคนขี่ Neutral, ฉากหลัก AgX)
// จุดจอดรอสัญญาณ: ไม่ชิดซ้ายเกิน (ห่างรถเก๋ง A ที่จอดเลนซ้าย ≥ 1 ม.) และหน้ารถอยู่ที่เส้นหยุด (Y≈0.6)
// จุดจอดรถ (กึ่งกลางรถ) ตามสคริปต์ฉาก build_junction_v8.py car(...)
const PARK_SPOTS = [[6.8, -62], [6.8, -55.5], [11.8, -60], [11.8, -48], [6.8, -40], [-2.4, -14], [-2.4, 55], [20.0, 45], [17.8, 6]];
// ระยะเผื่อกล่องตอนนับว่าชน ต่อเหตุการณ์ (วัดจากเมช์จริงให้ภาพแตะกันพอดี, ซ้อนหลังชน ≤ 0.10 ม.)
const HIT_MARGIN = { A: -0.14, B: 0.12, C: -0.18 }; // t01r5: ช่องว่างตอนชน A 0.18–0.30 / B 0.08–0.19 / C 0.07–0.16 ม.
const STOP_XMIN = 1.0;
const STOP_XMAX = 2.0; // ชิดขวาเกินนี้ วง A หลุดจอ (tester03 G-25)
const STOP_YMAX = -5; // โอห์มเลือก "ถอยมาที่เส้น = วางรถก่อนเส้นเหมือนเดิม (Y −5) แต่ไม่วาร์ป" — ตำแหน่งนี้เห็นรถ A/B/C ครบในมุมมอง
const YCACHE = {};
// กรอบ UV ของโลโก้บนผิวรถ (วัดจากการยิงรังสีลงโมเดล)
const LOGO_UV = [[0.622, 0.705, 0.043, 0.097], [0.562, 0.602, 0.0, 0.028]];
const YPOV = [255, 150, 4];
const YEXT = [252, 152, 0];
const NECK_RGB = [180, 129, 3];
/** เปลี่ยนสีเหลืองมัสตาร์ดในภาพผิวของสกู๊ตเตอร์เป็นเหลืองสดตามแบบในเอกสาร */
function yellowVespa(src, tgt = YPOV) {
  const key = tgt.join(',');
  if (YCACHE[key]) return YCACHE[key];

        // เปลี่ยนเฉพาะพิกเซลสีเหลืองมัสตาร์ดในภาพผิว ให้เป็นเหลืองสดแบบในเอกสาร (คงความสว่าง-เงาเดิม)
        const img = src.map.image;
        const cv = document.createElement('canvas');
        cv.width = img.width; cv.height = img.height;
        const g2 = cv.getContext('2d');
        g2.drawImage(img, 0, 0);
        const d = g2.getImageData(0, 0, cv.width, cv.height);
        const p = d.data;
        for (let i = 0; i < p.length; i += 4) {
          const r = p[i], gg = p[i + 1], b2 = p[i + 2];
          const mx = Math.max(r, gg, b2), mn = Math.min(r, gg, b2);
          if (mx < 40 || r < gg || gg < b2) continue;
          const sat = (mx - mn) / mx;
          if (sat < 0.35) continue;
          const hue = (gg - b2) / Math.max(1, r - b2); // 0 = แดง, 1 = เหลือง
          if (hue < 0.45) continue;
          const lum = 0.299 * r + 0.587 * gg + 0.114 * b2;
          const k = Math.min(1.2, lum / 118);
          p[i] = Math.min(255, tgt[0] * k); p[i + 1] = Math.min(255, tgt[1] * k); p[i + 2] = Math.min(255, tgt[2] * k);
        }
        // ลบโลโก้ตัวเขียนบนบังลมหน้า (ห้ามใช้โลโก้จริง) : เติมด้วยสีพื้นจากขอบซ้ายของกรอบในแถวเดียวกัน
        for (const [u0, u1, v0, v1] of LOGO_UV) {
          const x0 = Math.floor(u0 * cv.width), x1 = Math.ceil(u1 * cv.width);
          for (let y = Math.floor(v0 * cv.height); y < Math.ceil(v1 * cv.height); y++) {
            const yy = src.map.flipY ? cv.height - 1 - y : y;
            const js = (yy * cv.width + x0 - 2) * 4;
            for (let x = x0; x < x1; x++) { const j = (yy * cv.width + x) * 4; p[j] = p[js]; p[j + 1] = p[js + 1]; p[j + 2] = p[js + 2]; }
          }
        }
        // หาบล็อกสีพื้นตัวรถ (เหลืองล้วน) ไว้ให้ชิ้นส่วนที่เติมเองใช้สีเดียวกันเป๊ะ
        let paintUV = null;
        for (let y = 8; y < cv.height - 8 && !paintUV; y += 8) for (let x = 8; x < cv.width - 8 && !paintUV; x += 8) {
          let ok = true;
          for (let dy = -6; dy <= 6 && ok; dy += 3) for (let dx = -6; dx <= 6 && ok; dx += 3) {
            const j = ((y + dy) * cv.width + x + dx) * 4;
            if (!(p[j] > tgt[0] * 0.92 && Math.abs(p[j + 1] - tgt[1]) < 20 && p[j + 2] < 30)) ok = false;
          }
          if (ok) paintUV = [x / cv.width, src.map.flipY ? 1 - y / cv.height : y / cv.height];
        }
        g2.putImageData(d, 0, 0);
        const t = new THREE.CanvasTexture(cv);
        t.colorSpace = src.map.colorSpace; t.flipY = src.map.flipY; t.wrapS = src.map.wrapS; t.wrapT = src.map.wrapT;
        t.anisotropy = 4;
        const mat = src.clone();
        mat.map = t;
        mat.userData.paintUV = paintUV;
        // ลายโลโก้มีใน normal/roughness/metalness/ao map ด้วย -> เติมด้วยพิกเซลขอบซ้ายของกรอบในทุกแผนที่
        const patched = new Map();
        for (const k of ['normalMap', 'roughnessMap', 'metalnessMap', 'aoMap']) {
          const tx = src[k];
          if (!tx || !tx.image) continue;
          if (!patched.has(tx)) {
            const ni = tx.image;
            const nc = document.createElement('canvas');
            nc.width = ni.width; nc.height = ni.height;
            const n2 = nc.getContext('2d');
            n2.drawImage(ni, 0, 0);
            const nd = n2.getImageData(0, 0, nc.width, nc.height); const q = nd.data;
            for (const [u0, u1, v0, v1] of LOGO_UV) {
              const x0 = Math.floor(u0 * nc.width), x1 = Math.ceil(u1 * nc.width);
              for (let y = Math.floor(v0 * nc.height); y < Math.ceil(v1 * nc.height); y++) {
                const yy = tx.flipY ? nc.height - 1 - y : y;
                const js = (yy * nc.width + x0 - 2) * 4;
                for (let x = x0; x < x1; x++) { const jj = (yy * nc.width + x) * 4; q[jj] = q[js]; q[jj + 1] = q[js + 1]; q[jj + 2] = q[js + 2]; q[jj + 3] = q[js + 3]; }
              }
            }
            n2.putImageData(nd, 0, 0);
            const nt = new THREE.CanvasTexture(nc);
            nt.colorSpace = tx.colorSpace; nt.flipY = tx.flipY; nt.wrapS = tx.wrapS; nt.wrapT = tx.wrapT; nt.channel = tx.channel;
            patched.set(tx, nt);
          }
          mat[k] = patched.get(tx);
        }
        YCACHE[key] = mat;
        return mat;
}

class Game {
  constructor() {
    this.data = levelData;
    this.level = levelData.levels[0];
    this.hud = new Hud();
    this.touch = isTouchDevice();
    this.input = new LeanInput();
    this.hearts = CONFIG.MAX_HEARTS;
    this.state = 'loading';
    this.t = 0;
    this.shake = 0;
    this.lastT = performance.now();
    this.initRenderer();
    this.bindTouch();
    this.buildLeanMeter();
    this.resize();
    window.addEventListener('resize', () => this.resize());
    this.loop();
    this.load();
  }

  initRenderer() {
    const dpr = Math.min(window.devicePixelRatio || 1, 1.6);
    this.renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
    this.renderer.setPixelRatio(dpr);
    // ภาพอบแสงถูกคืนหน่วยความจำฝั่ง CPU หลังส่งเข้า GPU (World.js) ถ้า WebGL context หลุด (มือถือสลับแอป)
    // จะกู้ภาพกลับไม่ได้และฉากดำ -> โหลดหน้าใหม่ทันทีที่ context กลับมา
    const cv = this.renderer.domElement;
    cv.addEventListener('webglcontextlost', (e) => { e.preventDefault(); }, false);
    cv.addEventListener('webglcontextrestored', () => { location.reload(); }, false);
    this.renderer.outputColorSpace = THREE.SRGBColorSpace;
    // ฉากอบแสงผ่านโทนแมป AgX มาแล้ว (toneMapped:false) ส่วนรถ/ท้องฟ้าใช้ AgX ให้เข้ากัน
    this.renderer.toneMapping = THREE.AgXToneMapping;
    this.renderer.toneMappingExposure = 1.0;
    this.renderer.shadowMap.enabled = true;
    this.renderer.shadowMap.type = THREE.PCFShadowMap; // PCFSoft ถูกยกเลิกใน three รุ่นนี้ (แทนด้วย PCF อยู่แล้ว)
    installLook(); // โทนสี A+B (สีอิ่ม แดดอุ่น เงาเย็น) ใส่ในทุกวัสดุ
    // เส้นความเร็วรอบขอบจอ (เอฟเฟกต์แบบ B) ขึ้นเมื่อเร็วกว่า ~33 กม./ชม.
    this.speedLines = document.createElement('div');
    this.speedLines.id = 'speedlines';
    (document.getElementById('stage') || document.body).appendChild(this.speedLines);
    document.getElementById('stage').appendChild(this.renderer.domElement);
    this.scene = new THREE.Scene();
    this.camera = new THREE.PerspectiveCamera(72, 16 / 9, 0.1, 900);
  }

  resize() {
    const w = window.innerWidth, h = window.innerHeight;
    this.renderer.setSize(w, h);
    this.camera.aspect = w / h;
    if (this.vmCam) { this.vmCam.aspect = w / h; this.vmCam.updateProjectionMatrix(); }
    // จอแนวตั้ง/แคบ ให้มุมกว้างขึ้นเล็กน้อย
    this.camera.fov = this.baseFov = w / h < 1.4 ? 82 : 72;
    this.camera.updateProjectionMatrix();
  }

  async load() {
    await installAssetMap();
    const bar = document.createElement('div');
    bar.id = 'loading';
    bar.innerHTML = `<div>${esc(UI_REAL.loading)} <b>0%</b></div><i><s></s></i>`;
    document.getElementById('app').appendChild(bar);
    let pa = 0, pb = 0;
    const show = () => {
      const p = Math.round((pa * 0.75 + pb * 0.25) * 100);
      bar.querySelector('b').textContent = `${p}%`;
      bar.querySelector('s').style.width = `${p}%`;
    };
    const [world] = await Promise.all([
      loadWorld(this.renderer, this.scene, (p) => { pa = p; show(); }),
      loadModels((p) => { pb = p; show(); })
    ]);
    this.world = world;
    const m = world.manifest;
    this.L = {
      ROAD_L: m.ROAD_L, MED_L: m.MED_L, MED_R: m.MED_R, ROAD_R: m.ROAD_R,
      NAR: m.NARROW_Y || [-100, -80], NAR_X: m.NAR_X ?? 0.9, UTURN: m.UTURN || [12, 31]
    };
    bar.remove();
    this.makePlayer();
    this.makeViewModel();
    this.resize();
    this.makeActors();
    this.placeParked(world.special);
    this.buildSignals(m.signals || []);
    this.npcs = [];
    this.resetLevel();
    this.showIntro();
  }

  // ---------- ผู้เล่น ----------

  makePlayer() {
    // สกู๊ตเตอร์สีเหลือง (ตามที่ตกลง "น้องเหลือง") มองจากมุมคนขี่เห็นช่วงหน้ารถ
    // ตามแบบตัวละครในเอกสาร (Storyboard หน้า 61, 63): เสื้อยืดขาว กางเกงดำ หมวกกันน็อกดำ ขี่สกู๊ตเตอร์สีเหลือง
    const bike = makeBike({ model: 'vespa', helmet: 0x1b1c1f, helmetGloss: true, outfit: true, riderDy: 0.06, riderDz: 0.08 });
    bike.traverse((o) => { if (o.isMesh) { o.castShadow = true; if (o.material && o.material.name === 'Main' && o.material.map) o.material = yellowVespa(o.material, YEXT); } });
    addBlobShadow(bike, 0.45);
    // กระจกกลมโครเมียมคู่แบบเดียวกับมุมคนขี่ (หน้า 63) แทนกระจกเดิมของโมเดลที่มีข้างเดียว
    const rider0 = bike.userData.rider;
    bike.updateMatrixWorld(true);
    bike.traverse((m) => {
      if (!m.isMesh || m.geometry.index || !m.geometry.attributes.position) return;
      let up = m; while (up && up !== rider0) up = up.parent; if (up === rider0) return;
      const g = m.geometry, pos = g.attributes.position, p = new THREE.Vector3(), keep = [];
      for (let i = 0; i < pos.count; i += 3) {
        let cx = 0, cy = 0;
        for (let k = 0; k < 3; k++) { p.fromBufferAttribute(pos, i + k).applyMatrix4(m.matrixWorld); cx += p.x / 3; cy += p.y / 3; }
        if (!(cx < -0.285 && cy > 0.95)) keep.push(i); // เกณฑ์เดียวกับ buildRig (กระจกเดิมฝั่งซ้าย)
      }
      if (keep.length * 3 === pos.count) return;
      const ng = new THREE.BufferGeometry();
      for (const [k, a] of Object.entries(g.attributes)) {
        const n = a.itemSize, arr = new a.array.constructor(keep.length * 3 * n);
        keep.forEach((i, j) => arr.set(a.array.subarray(i * n, (i + 3) * n), j * 3 * n));
        ng.setAttribute(k, new THREE.BufferAttribute(arr, n, a.normalized));
      }
      ng.computeBoundingSphere();
      m.geometry = ng;
    });
    this.extMirrors = new THREE.Group();
    this.extMirrors.name = 'extMirrors';
    for (const side of [-1, 1]) {
      const mr = makeRoundMirror(side);
      mr.position.set(side * 0.165 - 0.045, 0.972, -0.262);
      this.extMirrors.add(mr);
    }
    bike.userData.tilt.add(this.extMirrors);
    this.player = bike;
    // กระจกมองข้างบังจอมากในมุมคนขี่ -> ซ่อนตอนมุมคนขี่
    this.mirrors = [];
    bike.traverse((o) => { if (o.isMesh && /^pCylinder[23]_/.test(o.name)) this.mirrors.push(o); });
    this.scene.add(bike);
    this.lean = bike.userData.tilt;
  }

  /** ดวงไฟจราจร (สร้างในเกมเพื่อสลับสีได้) ตำแหน่งตามฉาก Blender */
  buildSignals(list) {
    const geo = new THREE.CylinderGeometry(0.11, 0.11, 0.36, 18);
    geo.rotateX(PI / 2);
    const mk = (hex) => new THREE.MeshBasicMaterial({ color: hex, toneMapped: false });
    this.sigMat = { red: mk(0xff2a1a), amber: mk(0xffb000), green: mk(0x19ff70), off: mk(0x141414) };
    this.signals = [];
    for (const s of list) {
      const lamps = { red: [], amber: [], green: [] };
      const heads = [s.arm_to + (s.arm_to < s.px ? 1.8 : -1.8), (s.px + s.arm_to) / 2];
      for (const hx of heads) {
        ['red', 'amber', 'green'].forEach((c, k) => {
          const l = new THREE.Mesh(geo, this.sigMat.off);
          l.position.copy(bl(hx, s.py, 5.75 - k * 0.32));
          // แสงเรืองรอบดวงไฟที่ติดอยู่ (เห็นไฟจราจรเด่นจากไกล)
          const glow = makeGlow(this.sigMat[c].color, 1.1);
          glow.position.set(0, 0, 0.12); glow.visible = false;
          l.add(glow); l.userData.glow = glow;
          this.scene.add(l);
          lamps[c].push(l);
        });
      }
      // ไฟของทิศเรา = เสาอยู่ฝั่งซ้ายใกล้แยก, ไฟฝั่งตรงข้าม = เสาฝั่งขวา, อื่นๆ = แยกก่อนหน้า
      const role = s.py > -20 && s.px < 0 ? 'ours' : s.py > -20 ? 'opp' : 'prev';
      this.signals.push({ role, lamps });
    }
    this.setSignal('prev', 'green');
  }

  setSignal(role, color) {
    for (const s of this.signals || []) {
      if (s.role !== role) continue;
      for (const c of ['red', 'amber', 'green']) s.lamps[c].forEach((l) => { l.material = c === color ? this.sigMat[c] : this.sigMat.off; if (l.userData.glow) l.userData.glow.visible = c === color; });
    }
  }

  /** รถจอดใต้สะพาน + สกู๊ตเตอร์จอดหน้าตึกแถว (ตำแหน่งจากฉาก Blender) */
  placeParked(list) {
    // รถจอด: ใช้รุ่นเดียวกับในฉาก Blender (เงาที่อบไว้ตรงกับตัวรถ) มุมหันตาม quat ของ manifest
    // และวางล้อบนพื้นจริงด้วยการยิงรังสีลงหาพื้นที่อบแสง (tester02 r3: รถจอดใต้สะพานลอย/จม)
    const ground = [];
    this.scene.traverse((o) => { if (o.isMesh && o.material && /^BAKED_/.test(o.material.name || '')) ground.push(o); });
    const rc = new THREE.Raycaster();
    const groundY = (x, z) => {
      let best = null;
      for (const [dx, dz] of [[0, 0], [0.6, 1.2], [-0.6, 1.2], [0.6, -1.2], [-0.6, -1.2]]) {
        rc.set(new THREE.Vector3(x + dx, 6, z + dz), new THREE.Vector3(0, -1, 0));
        rc.far = 7;
        const h = rc.intersectObjects(ground, false)[0];
        if (h && (best === null || h.point.y > best)) best = h.point.y;
      }
      return best ?? 0;
    };
    for (const p of list || []) {
      const name = p.file.replace('.glb', '');
      const obj = name === 'dio' ? makeBike({ body: [0xf4c20d, 0xd8d8d8, 0x2c7be5, 0x1c1c1c, 0xc0392b][Math.floor(Math.random() * 5)] })
        : name === 'city' ? makeSedan([0xf2f2f2, 0x9aa0a6, 0x1c1c1c][Math.floor(Math.random() * 3)])
          : name === 'dmax' ? makePickup() : name === 'hiace' ? makeVan() : makeRandomCar();
      if (obj.userData.rider) obj.userData.rider.visible = false; // สกู๊ตเตอร์จอด ไม่มีคนขี่
      addBlobShadow(obj, name === 'dio' ? 0.5 : 0.8);
      // manifest เก็บจุด origin ของโมเดล ส่วน Blender วาง "กึ่งกลางกล่อง" ไว้ที่จุดจอด -> ใช้จุดจอดเดียวกับสคริปต์ฉาก (เงาที่อบตรงตัวรถ)
      let cx = p.pos[0], cy = p.pos[1];
      if (name !== 'dio') {
        let best = null, bd = 4.5;
        for (const [sx, sy] of PARK_SPOTS) { const d = Math.hypot(sx - cx, sy - cy); if (d < bd) { bd = d; best = [sx, sy]; } }
        if (best) [cx, cy] = best;
      }
      const at = bl(cx, cy, 0);
      obj.position.set(at.x, groundY(at.x, at.z), at.z);
      const q = p.quat || [1, 0, 0, 0];
      const yawB = 2 * Math.atan2(q[3], q[0]);
      obj.rotation.y = name === 'dio' ? -PI / 2 + (Math.random() - 0.5) * 0.4 : yawB - PI / 2;
      this.scene.add(obj);
    }
  }

  /** แฮนด์รถ + มือผู้ขี่ แบบ view model ของเกมมุมบุคคลที่หนึ่ง (วาดทับฉากด้วยกล้องของตัวเอง) */
  makeViewModel() {
    this.vmScene = new THREE.Scene();
    this.vmCam = new THREE.PerspectiveCamera(64, 16 / 9, 0.02, 20);
    this.vmRig = new THREE.Group();
    this.vmScene.add(this.vmRig);
    this.vmHemi = new THREE.HemisphereLight(0xeef3fb, 0x6b6458, 1.1);
    this.vmKey = new THREE.DirectionalLight(0xfff1dc, 2.0);
    this.vmKey.position.set(-1.5, 3, 1.2);
    this.vmScene.add(this.vmHemi, this.vmKey);
    this.setVmView({});
    // กระจกมองหลัง: เรนเดอร์ภาพด้านหลังจริงลงพื้นผิวกระจก
    this.mirrorRT = new THREE.WebGLRenderTarget(320, 160, { colorSpace: THREE.SRGBColorSpace });
    this.rearCam = new THREE.PerspectiveCamera(44, 2, 0.5, 300);
    this.vmModel = buildRig({ rig: this.vmRig }, null);
    // กระจกมองหลังตามแบบหน้า 63 (Rider's POV): กระจกกลมทึบกรอบโครเมียม ก้านโครเมียมสั้นตั้งขึ้นจากด้านในปลอกแฮนด์แล้วหักออกด้านนอก
    // (ไม่พาดผ่านมือ) รวมไว้ในกลุ่มเดียว this.vmMirrors ให้ dev01 ซ่อนตอนหน้าเลือก
    const old = [];
    this.vmRig.children.forEach((c) => { let has = false; c.traverse((o) => { if (o.geometry && o.geometry.type === 'CircleGeometry') has = true; }); if (has) old.push(c); });
    old.forEach((c) => this.vmRig.remove(c));
    const rt = this.mirrorRT.texture;
    this.vmMirrors = new THREE.Group();
    this.vmMirrors.name = 'vmMirrors';
    for (const side of [-1, 1]) {
      // ใช้ภาพด้านหลังภาพเดียว: กระจกซ้ายเห็นครึ่งซ้าย กระจกขวาเห็นครึ่งขวา (กลับซ้ายขวาแบบกระจก) ผิวกระจกอมเทาให้ดูเป็นกระจกทึบ ไม่ใช่ช่องมองทะลุ
      const glassMat = new THREE.MeshBasicMaterial({ map: rt, color: 0xa9b1bb, toneMapped: false });
      const m = makeRoundMirror(side, { glassMat, uvHalf: true });
      m.position.set(side * 0.165, 0.972, -0.262);
      this.vmMirrors.add(m);
    }
    this.vmRig.add(this.vmMirrors);
    // คอแฮนด์: โมเดลต้นฉบับหักคอมา แก้ให้ตรงแล้วผิวท่อคอบิดเป็นเกลียว/ขอบปลอกหยัก
    // -> ตัดผิวท่อคอเดิมทิ้งทั้งท่อน แล้วใส่ท่อคอใหม่ทรงกลมเรียบ (บานออกรับหน้ากากแฮนด์ด้านบน จมลงในบังลมด้านล่าง)
    if (this.vmModel) {
      const AX = -0.006;
      const A0 = new THREE.Vector3(AX, 0.56, -0.497), A1 = new THREE.Vector3(AX, 0.99, -0.319);
      const D = A1.clone().sub(A0).normalize();
      const LEN = A0.distanceTo(A1);
      // รัศมีท่อตามความสูง: ท่อตรง 0.047 -> บานรับหน้ากากแฮนด์ที่ 0.90-0.94 -> โค้งปิดเป็นโดมด้านบน (ซ่อนในหน้ากาก ไม่เห็นปากท่อ)
      const YJ = 0.935, RJ = 0.057, TOP = 0.985;
      const R = (y) => {
        if (y < 0.9) return 0.047;
        if (y < YJ) { const t = (y - 0.9) / (YJ - 0.9); return 0.047 + (RJ - 0.047) * t * t * (3 - 2 * t); }
        const t = Math.min(1, (y - YJ) / (TOP - YJ)); return RJ * Math.sqrt(Math.max(0, 1 - t * t));
      };
      this.vmRig.updateMatrixWorld(true);
      const toRig = new THREE.Matrix4();
      const inv = new THREE.Matrix4().copy(this.vmRig.matrixWorld).invert();
      const va = new THREE.Vector3(), vb = new THREE.Vector3(), vc = new THREE.Vector3(), cen = new THREE.Vector3(), nf = new THREE.Vector3(), rad = new THREE.Vector3();
      let cut = 0;
      this.vmModel.traverse((o) => {
        if (!o.isMesh || !o.material || o.material.name !== 'Main' || o.geometry.index) return;
        toRig.multiplyMatrices(inv, o.matrixWorld);
        const g = o.geometry, pos = g.attributes.position;
        const keep = [];
        for (let i = 0; i < pos.count; i += 3) {
          va.fromBufferAttribute(pos, i).applyMatrix4(toRig); vb.fromBufferAttribute(pos, i + 1).applyMatrix4(toRig); vc.fromBufferAttribute(pos, i + 2).applyMatrix4(toRig);
          cen.copy(va).add(vb).add(vc).multiplyScalar(1 / 3);
          let drop = false;
          if (cen.y > 0.56 && cen.y < 0.928) {
            const h = rad.copy(cen).sub(A0).dot(D);
            rad.copy(cen).sub(A0).addScaledVector(D, -h);
            const r = rad.length(), rr = R(cen.y);
            if (r < rr - 0.004) drop = true;
            else if (cen.y > 0.79 && cen.y < 0.87 && r < rr + 0.012) drop = true; // ขอบปลอกหยักที่บังลมรอบคอ
            else if (cen.y > 0.8 && cen.y < 0.925 && r < rr + 0.014) {
              nf.copy(vb).sub(va).cross(vc.clone().sub(va)).normalize();
              if (Math.abs(nf.dot(rad.normalize())) > 0.7) drop = true; // ผิวท่อคอเดิม (หันออกตามรัศมี)
            }
          }
          if (!drop) keep.push(i);
        }
        if (keep.length * 3 === pos.count) return;
        cut += pos.count / 3 - keep.length;
        const ng = new THREE.BufferGeometry();
        for (const [k, a] of Object.entries(g.attributes)) {
          const n = a.itemSize;
          const arr = new a.array.constructor(keep.length * 3 * n);
          keep.forEach((i, j) => arr.set(a.array.subarray(i * n, (i + 3) * n), j * 3 * n));
          ng.setAttribute(k, new THREE.BufferAttribute(arr, n, a.normalized));
        }
        ng.computeBoundingSphere();
        o.geometry = ng;
      });
      // ท่อคอใหม่ (ปลายเปิดทั้งสองด้าน ซ่อนอยู่ในหน้ากากแฮนด์/บังลม)
      const SEG = 40, RINGS = 56;
      const geo = new THREE.BufferGeometry();
      const P = [], N = [], I = [];
      const ex = new THREE.Vector3(1, 0, 0), ez = new THREE.Vector3().crossVectors(ex, D).normalize();
      for (let j = 0; j <= RINGS; j++) {
        const c = A0.clone().addScaledVector(D, (LEN * j) / RINGS);
        const r = R(c.y);
        const dr = (R(c.y + 0.002) - R(c.y - 0.002)) / 0.004 * D.y; // ความชันรัศมี -> normal เอียงตามส่วนบาน
        for (let k = 0; k <= SEG; k++) {
          const a = (k / SEG) * Math.PI * 2;
          const rv = ex.clone().multiplyScalar(Math.cos(a)).addScaledVector(ez, Math.sin(a));
          const p = c.clone().addScaledVector(rv, r);
          P.push(p.x, p.y, p.z);
          const n = rv.clone().addScaledVector(D, -dr).normalize();
          N.push(n.x, n.y, n.z);
        }
      }
      for (let j = 0; j < RINGS; j++) for (let k = 0; k < SEG; k++) {
        const a = j * (SEG + 1) + k, b = a + SEG + 1;
        I.push(a, b, a + 1, b, b + 1, a + 1);
      }
      geo.setAttribute('position', new THREE.Float32BufferAttribute(P, 3));
      geo.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3));
      geo.setAttribute('uv', new THREE.Float32BufferAttribute(new Float32Array((P.length / 3) * 2), 2));
      geo.setIndex(I);
      const neck = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ color: 0xd9a92a, roughness: 0.4 }));
      neck.name = 'neckCover';
      neck.userData.cutTris = cut;
      this.vmRig.add(neck);
      this.neckCover = neck;
      this.styleVmBike();
    }
    this.vmArms = null;
    this.vmRig.traverse((o) => { if (o.userData && o.userData.solve) this.vmArms = o; });
    if (this.vmArms) this.dressArms(this.vmArms);
    this.mirrorFrame = 0;
  }

  /** ทำแฮนด์ให้เหมือนรถในเอกสาร (Storyboard): สีเหลืองสด + เรือนไมล์กลมหน้าขาว เข็มขยับตามความเร็ว */
  styleVmBike() {
    this.vmModel.traverse((o) => {
      if (!o.isMesh) return;
      if (/Glass|Light/.test(o.material.name || '')) { o.visible = false; return; }
      if (o.material.name === 'Main' && o.material.map && o.material.map.image) {
        o.material = yellowVespa(o.material);
        o.material.side = THREE.DoubleSide; // ด้านในบังลมบางจุดไม่มีหน้าหลัง -> มองทะลุเห็นถนน
        if (this.neckCover && this.neckCover.material.name !== 'Main') {
          // ท่อคอใหม่ใช้วัสดุ/ภาพผิวเดียวกับตัวรถ ชี้ UV ไปที่บล็อกสีเหลืองล้วน -> สีและแสงเงาเหมือนผิวรถรอบๆ
          const uvp = o.material.userData.paintUV;
          if (uvp) { const uv = this.neckCover.geometry.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uvp[0], uvp[1]); }
          // ไม่ใช้ normal map (ท่อเรียบ) และชดเชยสีให้ตรงกับผิวรถที่ภาพผิวเดิมสว่างกว่าบล็อกสีล้วน
          const nm = o.material.clone();
          nm.normalMap = null; nm.aoMap = null; nm.side = THREE.FrontSide;
          nm.color.setRGB(1.0, 1.16, 1.0);
          nm.name = 'Main';
          this.neckCover.material = nm;
        }
      }
    });
    // เรือนไมล์กลม
    const cv = document.createElement('canvas');
    cv.width = cv.height = 256;
    const g = cv.getContext('2d');
    g.fillStyle = '#f4f4f0'; g.beginPath(); g.arc(128, 128, 124, 0, Math.PI * 2); g.fill();
    g.strokeStyle = '#222'; g.fillStyle = '#222'; g.lineCap = 'round';
    const a0 = Math.PI * 0.8, a1 = Math.PI * 2.2; // 0..120 km/h
    for (let v = 0; v <= 120; v += 10) {
      const a = a0 + (a1 - a0) * (v / 120);
      g.lineWidth = v % 20 === 0 ? 6 : 3;
      g.strokeStyle = v >= 100 ? '#d8262b' : '#222';
      g.beginPath(); g.moveTo(128 + Math.cos(a) * 104, 128 + Math.sin(a) * 104); g.lineTo(128 + Math.cos(a) * (v % 20 === 0 ? 84 : 92), 128 + Math.sin(a) * (v % 20 === 0 ? 84 : 92)); g.stroke();
      if (v % 20 === 0) { g.font = 'bold 22px sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#222'; g.fillText(String(v), 128 + Math.cos(a) * 64, 128 + Math.sin(a) * 64); }
    }
    g.font = '16px sans-serif'; g.fillText('km/h', 128, 178);
    const face = new THREE.CanvasTexture(cv); face.colorSpace = THREE.SRGBColorSpace; face.anisotropy = 4;
    const gauge = new THREE.Group();
    const dial = new THREE.Mesh(new THREE.CircleGeometry(0.066, 48), new THREE.MeshStandardMaterial({ map: face, roughness: 0.35 }));
    const ring = new THREE.Mesh(new THREE.TorusGeometry(0.068, 0.009, 12, 48), new THREE.MeshStandardMaterial({ color: 0xd6dade, roughness: 0.15, metalness: 1 }));
    const cup = new THREE.Mesh(new THREE.CylinderGeometry(0.075, 0.07, 0.04, 40, 1, true), new THREE.MeshStandardMaterial({ color: 0x1a1a1a, roughness: 0.5, side: THREE.DoubleSide }));
    cup.rotation.x = Math.PI / 2; cup.position.z = -0.012;
    const needle = new THREE.Mesh(new THREE.BoxGeometry(0.0045, 0.05, 0.002), new THREE.MeshBasicMaterial({ color: 0xe0262b }));
    needle.geometry.translate(0, 0.022, 0);
    const needlePivot = new THREE.Group(); needlePivot.position.z = 0.003; needlePivot.add(needle);
    const hub = new THREE.Mesh(new THREE.CircleGeometry(0.008, 16), new THREE.MeshBasicMaterial({ color: 0x111111 })); hub.position.z = 0.004;
    gauge.add(cup, dial, ring, needlePivot, hub);
    // วางทับช่องเรือนไมล์รูปวงรีของโมเดลพอดี (ยิงเรย์หาตำแหน่ง/แนวผิวหน้ากาก) ให้เหลือหน้าปัดเดียว (tester03 r4: เดิมซ้อนสองแผ่น)
    gauge.position.set(-0.019, 1.0604, -0.3321);
    gauge.rotation.x = -1.276;
    gauge.scale.set(0.78, 0.62, 0.5);
    this.vmRig.add(gauge);
    this.gaugeNeedle = needlePivot;
    this.gaugeA = [a0, a1];
  }

  /** แขนตามแบบตัวละคร: มือ-แขนเปลือย (สีผิว) + แขนเสื้อยืดสีขาว (ไม่ใส่ถุงมือ) */
  dressArms(arms) {
    // ตามหน้า 61 + โอห์มเลือก "ใส่ถุงมือ": ต้นแขนเสื้อยืดขาว แขนช่วงล่างผิว มือถุงมือดำ (สีเดียวกับคนขี่มุมภายนอก)
    const SKIN = new THREE.Color(OUTFIT.skin), SHIRT = new THREE.Color(OUTFIT.shirt), GLOVE = new THREE.Color(OUTFIT.glove);
    arms.traverse((o) => {
      if (!o.isSkinnedMesh || !o.geometry.attributes.skinIndex) return;
      const bones = o.skeleton.bones;
      const si = o.geometry.attributes.skinIndex, sw = o.geometry.attributes.skinWeight;
      const n = si.count;
      const col = new Float32Array(n * 3);
      for (let i = 0; i < n; i++) {
        let w = 0, wh = 0;
        for (let k = 0; k < 4; k++) {
          const b = bones[si.getComponent(i, k)];
          if (b && /upperarm|shoulder|clavicle|spine|neck/i.test(b.name)) w += sw.getComponent(i, k);
          if (b && /hand_L|thumb|index|middle|ring|pink/i.test(b.name)) wh += sw.getComponent(i, k);
        }
        const c = w > 0.45 ? SHIRT : wh > 0.5 ? GLOVE : SKIN;
        col[i * 3] = c.r; col[i * 3 + 1] = c.g; col[i * 3 + 2] = c.b;
      }
      o.geometry.setAttribute('color', new THREE.BufferAttribute(col, 3));
      const mats = [].concat(o.material).map((mm) => new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.7 }));
      o.material = Array.isArray(o.material) ? mats : mats[0];
    });
  }

  setVmView({ eyeH = 1.36, eyeZ = 0.4, pitch = -11, fov = 64 }) {
    this.vmCam.position.set(0, eyeH, eyeZ);
    this.vmCam.rotation.set(THREE.MathUtils.degToRad(pitch), 0, 0);
    this.vmCam.fov = fov;
    this.vmCam.updateProjectionMatrix();
  }

  setRiderVisible(on) {
    // มุมคนขี่ซ่อนตัวคนขี่ (กล้องอยู่ที่ตำแหน่งหัว)
    // มุมคนขี่: ซ่อนรถทั้งคัน (ใช้แฮนด์ view model แทน) ; มุมภายนอก: แสดงรถ + คนขี่
    this.player.visible = on;
    const r = this.player.userData.rider;
    if (r) r.visible = on;
  }

  makeActors() {
    const A = {
      carLeft: makeSedan(0xf2f2f2),
      motoLeft: makeBike({ body: 0x2c7be5, helmet: 0xffffff }),
      carOpposite: makeSedan(0x1c1f26)
    };
    for (const a of Object.values(A)) {
      addBlobShadow(a, a.userData.size && a.userData.size.w < 1.2 ? 0.55 : 0.85);
      a.visible = false;
      a.traverse((o) => { if (o.isMesh) o.castShadow = true; });
      this.scene.add(a);
    }
    this.actors = A;
  }

  // ระยะขอบขวาของเลนเรา (ชิดเกาะกลาง) ตามตำแหน่ง Y: ต้นทาง 2 เลน แล้วกว้างเป็น 3 เลนก่อนถึงแยก
  rightEdge(Y) {
    const { NAR, NAR_X, MED_L } = this.L;
    if (Y <= NAR[0]) return NAR_X;
    if (Y >= NAR[1]) return MED_L;
    return NAR_X + ((Y - NAR[0]) / (NAR[1] - NAR[0])) * (MED_L - NAR_X);
  }

  resetLevel() {
    this.state = 'title';
    // ?startY=-20 เริ่มใกล้แยก (ใช้ทดสอบ)
    const sy = Number(QS.get('startY'));
    this.pos = { X: QS.has('startY') ? 2.6 : PHYS.START_X, Y: Number.isFinite(sy) && QS.has('startY') ? sy : PHYS.START_Y };
    this.heading = 0; // เรเดียน 0 = ตามถนน (+Y), บวก = หันซ้าย
    this.v = PHYS.START_V;
    this.phi = 0;
    this.fallT = 0;
    this.score = CONFIG.SCORE_START;
    this.wrongCount = 0;
    this.removed = new Set();
    this.levelTime = 0;
    this.invuln = 0;
    this.speedWarnCd = 0;
    this.curbCd = 0;
    this.timerLeft = CONFIG.DECISION_TIME_SEC;
    this.timedOut = false;
    this.anim = null;
    this.passedLine = false;
    this.spawnCd = 0.5;
    this.noise = 0;
    (this.npcs || []).forEach((n) => { if (!n.actor) this.scene.remove(n.obj); });
    this.npcs = [];
    this.actorsOut = false;
    for (const a of Object.values(this.actors)) a.visible = false;
    this.lean.rotation.set(0, 0, 0);
    this.lean.position.y = 0;
    this.camMode = 'pov';
    this.setRiderVisible(false);
    this.setSignal('ours', 'red');
    this.setSignal('opp', 'green');
    this.syncPlayer();
    this.hud.clearHotspots();
    this.hud.showTimer(false);
    this.hud.caption(null);
    this.hud.setNav(null);
    this.hud.setLevelTitle(this.level.id, this.level.title);
    this.hud.setHearts(this.hearts, CONFIG.MAX_HEARTS);
    this.hud.setScore(this.score);
    this.hud.setSpeed(this.v * KMH, CONFIG.SPEED_LIMIT_KMH);
    document.getElementById('hud').classList.remove('choosing');
  }

  syncPlayer() {
    const p = bl(this.pos.X, this.pos.Y, 0);
    this.player.position.copy(p);
    this.player.rotation.set(0, this.heading, 0);
    this.lean.rotation.z = -this.phi;
  }

  // ---------- หน้าเริ่ม / หัวข้อ ----------

  showIntro() {
    this.hud.showHud(false);
    this.hud.showTouch(false);
    const el = document.getElementById('intro');
    el.querySelector('img').src = introUrl;
    el.hidden = false;
    const btn = el.querySelector('.hit');
    const go = async () => {
      btn.removeEventListener('click', go);
      unlockAudio();
      if (this.touch) {
        const perm = await requestTiltPermission();
        if (perm === 'granted') await this.setControlMode('tilt', true);
        else this.setControlMode('keys');
      }
      el.hidden = true;
      this.showTopic();
    };
    btn.addEventListener('click', go);
  }

  showTopic() {
    const board = document.getElementById('board');
    board.querySelector('.txt').textContent = this.level.title;
    board.hidden = false;
    this.hud.say(this.level.title);
    this.state = 'topic';
    setTimeout(() => {
      board.hidden = true;
      this.startDrive();
    }, 2600);
  }

  startDrive() {
    this.state = 'drive';
    this.input.enabled = true;
    this.input.recenter();
    this.hud.showHud(true);
    this.hud.showTouch(this.touch, this.input.mode === 'tilt');
    this.leanMeter.hidden = false;
    // คำแนะนำตามโหมดควบคุมจริง: จอสัมผัสที่ไม่มีเซนเซอร์เอียง (โหมดปุ่มกด) ไม่แสดงคำว่า "เอียงโทรศัพท์"
    if (!this.touch) this.hud.hint(UI_REAL.keyboard, 6000);
    else if (this.input.mode === 'tilt') this.hud.hint(UI_REAL.tiltHint, 6000);
  }

  // ---------- ปุ่มบนจอ ----------

  bindTouch() {
    const hold = (id, key) => {
      const el = document.getElementById(id);
      const on = (e) => { e.preventDefault(); el.classList.add('on'); this.input.btn[key] = 1; };
      const off = (e) => { e.preventDefault(); el.classList.remove('on'); this.input.btn[key] = 0; };
      el.addEventListener('pointerdown', on);
      el.addEventListener('pointerup', off);
      el.addEventListener('pointercancel', off);
      el.addEventListener('pointerleave', off);
    };
    hold('btnLeft', 'left');
    hold('btnRight', 'right');
    hold('btnAccel', 'accel');
    hold('btnBrake', 'brake');
    document.getElementById('modeBtn').addEventListener('click', () => this.toggleControlMode());
  }

  async toggleControlMode() {
    if (this.input.mode === 'tilt') {
      this.setControlMode('keys');
      saveControlMode('buttons');
      return;
    }
    const perm = await requestTiltPermission();
    if (perm !== 'granted') {
      this.hud.toast(perm === 'denied' ? UI.tiltDenied : UI.tiltUnsupported);
      return;
    }
    await this.setControlMode('tilt');
    if (this.input.mode === 'tilt') saveControlMode('tilt');
  }

  async setControlMode(mode, silent = false) {
    if (mode === 'tilt') {
      const res = await this.input.enableTilt();
      if (res !== 'ok') {
        this.input.disableTilt();
        if (!silent) this.hud.toast(UI.tiltUnsupported);
      } else this.input.recenter();
    } else this.input.disableTilt();
    this.hud.showTouch(this.touch && this.state === 'drive', this.input.mode === 'tilt');
  }

  buildLeanMeter() {
    const el = document.createElement('div');
    el.id = 'leanMeter';
    el.hidden = true;
    el.innerHTML = '<i class="zone l"></i><i class="zone r"></i><b></b>';
    el.addEventListener('click', () => { this.input.recenter(); this.hud.toast(UI_REAL.recenter, 800); });
    document.getElementById('app').appendChild(el);
    this.leanMeter = el;
  }

  // ---------- วนทุกเฟรม ----------

  loop() {
    requestAnimationFrame(() => this.loop());
    const now = performance.now();
    const dt = Math.min((now - this.lastT) / 1000, 0.05);
    this.lastT = now;
    this.t += dt;
    if (this.state === 'loading') return;
    this.update(dt);
    this.shake = Math.max(0, this.shake - dt);
    this.updateCamera(dt);
    this.world.follow(this.player.position);
    this.render();
  }

  render() {
    const r = this.renderer;
    const pov = this.camMode === 'pov' && this.vmModel;
    if (pov && (this.mirrorFrame++ & 1) === 0) {
      // ภาพในกระจก: มองย้อนหลังจากหัวผู้ขี่
      this.rearCam.position.copy(this.camera.position);
      this.rearCam.rotation.set(0.02, this.heading + PI, 0, 'YXZ');
      r.setRenderTarget(this.mirrorRT);
      r.render(this.scene, this.rearCam);
      r.setRenderTarget(null);

    }
    r.autoClear = true;
    r.render(this.scene, this.camera);
    if (pov) {
      r.autoClear = false;
      r.clearDepth();
      // แฮนด์ส่ายตามการบังคับเล็กน้อย, ใต้สะพานแสงน้อยลง
      const shade = this.pos.X > (this.world.manifest.DECK_X0 ?? 2.5) - 1.5 ? 0.55 : 1;
      this.vmHemi.intensity = 1.1 * shade;
      this.vmKey.intensity = 2.0 * shade;
      this.vmRig.rotation.y = THREE.MathUtils.clamp(this.yawRate || 0, -0.5, 0.5) * 0.18;
      this.vmRig.rotation.z = -this.phi * 0.12;
      if (this.vmArms) this.vmArms.userData.solve();
      if (this.gaugeNeedle) {
        // มุมบนหน้าปัด (canvas: แกน y ลง) -> มุมหมุนของเข็ม (เข็มชี้ขึ้นที่มุม 0)
        const [a0, a1] = this.gaugeA;
        const a = a0 + (a1 - a0) * THREE.MathUtils.clamp((this.v * KMH) / 120, 0, 1);
        this.gaugeNeedle.rotation.z = -(a + Math.PI / 2);
      }
      if (!this.vmScene.environment && this.scene.environment) this.vmScene.environment = this.scene.environment; // ให้โครเมียมสะท้อนท้องฟ้า
      // แฮนด์ใช้โทนแมปแบบ Neutral เพื่อคงสีเหลืองสด (AgX ทำให้สีเหลืองหม่นเป็นเขียวอมเทา)
      const tm = r.toneMapping;
      r.toneMapping = THREE.NeutralToneMapping;
      r.render(this.vmScene, this.vmCam);
      r.toneMapping = tm;
      r.autoClear = true;
    }
  }

  // หมุนล้อตามระยะที่รถแต่ละคันเคลื่อนจริง (ทิศหน้ารถ = -z ของโมเดล) — รถที่หยุดหรือล้มก็หยุดหมุนเอง
  spinWheels() {
    const T = THREE, p = this._wp || (this._wp = new T.Vector3()), f = this._wf || (this._wf = new T.Vector3()), q = this._wq || (this._wq = new T.Quaternion());
    for (const g of WHEELED) {
      if (!g.parent) continue;
      g.getWorldPosition(p); g.getWorldQuaternion(q);
      const last = g.userData._lp;
      if (last) {
        f.set(0, 0, -1).applyQuaternion(q);
        const d = (p.x - last.x) * f.x + (p.z - last.z) * f.z;
        if (Math.abs(d) > 1e-5 && Math.abs(d) < 3) for (const w of g.userData.spin) w.rotation.x -= d / (w.userData.r || 0.3);
        last.copy(p);
      } else g.userData._lp = p.clone();
    }
  }

  update(dt) {
    this.levelTime += dt;
    this.spinWheels();
    switch (this.state) {
      case 'topic': this.cruise(dt); break;
      case 'drive': this.updateDrive(dt); break;
      case 'fallen': this.updateFallen(dt); break;
      case 'creep':
        this.v = Math.min(2.2, this.v + 2 * dt);
        {
          // คลานเข้าเส้นแบบรถจริง: หักหัวไปหาช่องจอดแล้ววิ่งตามหัวรถ (เดิมเลื่อนข้างทั้งคันโดยหัวตรง — tester03 G-46)
          const dx = THREE.MathUtils.clamp(this.pos.X, STOP_XMIN, STOP_XMAX) - this.pos.X;
          const want = Math.abs(dx) > 0.03 ? THREE.MathUtils.clamp(Math.atan2(-dx, 1.2), -0.55, 0.55) : 0;
          this.heading += THREE.MathUtils.clamp(want - this.heading, -1.2 * dt, 1.2 * dt);
          this.pos.X += -Math.sin(this.heading) * this.v * dt;
          this.pos.Y += Math.cos(this.heading) * this.v * dt;
        }
        this.syncPlayer();
        { const inX = this.pos.X >= STOP_XMIN - 0.05 && this.pos.X <= STOP_XMAX + 0.05; // เข้าช่องจอดแล้วค่อยหยุด (ไม่ต้องขยับข้างทีหลัง)
          if ((this.pos.Y >= -6.5 && inX) || this.pos.Y >= STOP_YMAX) { this.v = 0; this.heading = 0; this.beginQuestion(); } }
        break;
      case 'backup': {
        // เลยเส้นหยุด/ต้องขยับข้าง: เดินตามจุดนำทางที่ไม่ผ่านรถคันอื่น (ถอยตรง -> เดินหน้าเฉียง -> เดินหน้าเข้าที่)
        this.backupT = (this.backupT || 0) + dt;
        if (this.backupT > 14) {
          // กันวนไม่จบ: เกิน 14 วิ หรี่จอแล้วจอดที่จุดจอด
          const w = this.backupWant; this.state = 'repos'; this.backupPath = null;
          this.fadeCut(() => { this.pos.X = w.X; this.pos.Y = w.Y; this.v = 0; this.heading = 0; this.phi = 0; this.syncPlayer(); this.hud.setSpeed(0, CONFIG.SPEED_LIMIT_KMH); this.beginQuestion(); });
          break;
        }
        const wp = this.backupPath[0];
        const dX = wp.X - this.pos.X, dY = wp.Y - this.pos.Y;
        const dist = Math.hypot(dX, dY);
        const sp = Math.min(wp.back ? 1.8 : 2.2, 0.5 + dist * 0.6); // ≤ 6.5 กม./ชม. ตอนถอย (เข็นรถ)
        const step = Math.min(dist, sp * dt);
        this.v = wp.back ? -sp : sp;
        // หันหน้ารถตามทาง: ถอย = หน้ารถชี้ตรงข้ามทิศที่เคลื่อน, เดินหน้า = ชี้ไปทางที่เคลื่อน
        const want = dist > 0.25 ? THREE.MathUtils.clamp(wp.back ? Math.atan2(dX, -dY) : Math.atan2(-dX, dY), -0.9, 0.9) : 0;
        const err = want - this.heading;
        this.heading += THREE.MathUtils.clamp(err, -0.9 * dt, 0.9 * dt);
        const fw0 = wp.back ? -1 : 1;
        const ahead = (-Math.sin(this.heading) * dX + Math.cos(this.heading) * dY) * fw0 > 0.2 * dist; // จุดหมายยังอยู่ข้างหน้าทิศที่เคลื่อน
        if (dist > 0.3 && ahead) {
          // เคลื่อนตามแนวหัวรถ (ถอย = ถอยตามแนวหัวรถ) ไม่ไถลข้าง (tester01 R-36 / tester03 G-43); มุมยังไม่ตรงให้ช้าลงก่อน
          const fw = wp.back ? -1 : 1, k = Math.max(0.3, Math.cos(err));
          this.pos.X += -Math.sin(this.heading) * fw * step * k;
          this.pos.Y += Math.cos(this.heading) * fw * step * k;
        } else if (dist > 1e-4) { this.pos.X += (dX / dist) * step; this.pos.Y += (dY / dist) * step; } // ช่วงเข้าที่สุดท้าย ≤0.3 ม.
        this.phi *= Math.max(0, 1 - 4 * dt);
        this.syncPlayer();
        this.hud.setSpeed(Math.abs(this.v) * KMH, CONFIG.SPEED_LIMIT_KMH);
        if (dist < 0.03) {
          this.backupPath.shift();
          if (!this.backupPath.length) { this.v = 0; this.heading = 0; this.hud.setSpeed(0, CONFIG.SPEED_LIMIT_KMH); this.beginQuestion(); }
        }
        break;
      }
      case 'choose': this.updateChoose(dt); break;
      case 'anim':
        this.anim.update(dt);
        if (this.anim.hit && this.anim.hit.player) this.hud.setSpeed(Math.max(0, this.anim.hit.player.v || 0) * KMH, CONFIG.SPEED_LIMIT_KMH);
        else if (this.anim.movers) { const pm = this.anim.movers.find((m) => m.obj === this.player); if (pm) this.hud.setSpeed(Math.max(0, pm.v) * KMH, CONFIG.SPEED_LIMIT_KMH); }
        if (this.anim.done) this.onAnimDone();
        break;
      default: break;
    }
    if (['topic', 'drive', 'fallen', 'creep', 'backup'].includes(this.state)) this.updateNpcs(dt);
    // หน้าเลือกคำตอบ: ซ่อนกระจกมองหลังมุมคนขี่ (กระจกซ้ายบังวง A)
    if (this.vmMirrors) this.vmMirrors.visible = !['question', 'choose', 'modal'].includes(this.state);
  }

  cruise(dt) {
    this.pos.Y += this.v * dt;
    this.syncPlayer();
  }

  updateDrive(dt) {
    const inp = this.input;
    inp.update(dt);
    const v0 = this.v;
    // ---- ความเร็ว ----
    let a = -PHYS.DRAG;
    if (inp.throttle) a += PHYS.ACCEL * (1 - this.v / PHYS.MAX_V);
    if (inp.brake) a -= PHYS.BRAKE;
    if (this.autoBrake) a = Math.min(a, -PHYS.BRAKE);
    this.v = THREE.MathUtils.clamp(this.v + a * dt, 0, PHYS.MAX_V);

    // ---- ทรงตัว: ยิ่งช้ายิ่งล้มง่าย ต้องเอียงเครื่องแก้ ----
    const footDown = this.v < 1.6 && (inp.brake || this.v < 0.5);
    const cmd = inp.lean * PHYS.MAX_LEAN;
    const slow = THREE.MathUtils.clamp(1 - this.v / 6, 0, 1);
    // ง่ายขึ้น (โอห์ม 5 ธ.ค.): แรงล้มน้อยลงมาก + รถตั้งตรงเองเมื่อไม่บังคับเลี้ยว (ยังล้มได้ถ้าเอียงแรง/ช้ามากแล้วปล่อย)
    const lambda = 0.9 + 3.2 * slow * slow;
    this.noise += (Math.random() - 0.5) * 2.2 * dt - this.noise * 1.6 * dt;
    const selfRight = Math.abs(inp.lean) < 0.12 ? 1.6 * (1 - slow * 0.6) : 0;
    let dphi;
    if (footDown) dphi = 5 * (0 - this.phi); // เท้าแตะพื้น
    else dphi = PHYS.K_FOLLOW * (cmd - this.phi) + lambda * Math.sin(this.phi) - selfRight * this.phi + this.noise * (0.3 + slow * 0.5);
    this.phi += dphi * dt;
    if (Math.abs(this.phi) > PHYS.FALL_LEAN) return this.fall();

    // ---- เลี้ยวตามมุมเอียง (เลี้ยวแบบรถสองล้อจริง) ----
    const vv = Math.max(this.v, 0.8);
    let yaw = (G * Math.tan(this.phi)) / vv;
    yaw = THREE.MathUtils.clamp(yaw, -0.9, 0.9) * Math.min(1, this.v / 0.8);
    this.heading -= yaw * dt; // เอียงขวา = เลี้ยวขวา
    this.yawRate = yaw;
    this.heading = THREE.MathUtils.clamp(this.heading, -0.9, 0.9);
    // ถนนตรง: ค่อยๆ ดึงหัวรถกลับแนวถนนเมื่อไม่เอียง (ช่วยให้คุมง่ายบนมือถือ)
    if (Math.abs(cmd) < 0.02) this.heading *= 1 - Math.min(1, dt * 0.25);
    const vAvg = (v0 + this.v) / 2;
    this.pos.X += -Math.sin(this.heading) * vAvg * dt;
    this.pos.Y += Math.cos(this.heading) * vAvg * dt;

    // ---- ขอบทาง/เกาะกลาง ----
    this.curbCd = Math.max(0, this.curbCd - dt);
    const xMin = this.L.ROAD_L + 0.5;
    const xMax = this.rightEdge(this.pos.Y) - 0.5;
    if (this.pos.X < xMin || this.pos.X > xMax) {
      const side = this.pos.X < xMin ? 1 : -1;
      this.pos.X = THREE.MathUtils.clamp(this.pos.X, xMin, xMax);
      this.heading *= 0.3;
      this.phi += side * 0.12;
      if (this.curbCd <= 0) {
        this.v *= 0.55;
        this.score -= 5;
        this.hud.warn(UI_REAL.curb, 1200);
        this.hud.flash(true);
        this.shake = 0.35;
        playSfx('bump');
        this.curbCd = 1.2;
      }
    }

    // ---- ความเร็วเกินกำหนด ----
    const kmh = this.v * KMH;
    if (kmh > CONFIG.SPEED_LIMIT_KMH + 0.5) {
      this.score -= CONFIG.SCORE_SPEEDING_PER_SEC * dt;
      this.speedWarnCd -= dt;
      if (this.speedWarnCd <= 0) {
        this.hud.warn(UI.overSpeed, 1200);
        playSfx('tick');
        this.speedWarnCd = 1.6;
      }
    } else this.speedWarnCd = 0;

    this.syncPlayer();
    this.hud.setSpeed(kmh, CONFIG.SPEED_LIMIT_KMH);
    this.hud.setScore(this.score);
    this.updateLeanMeter();

    this.invuln = Math.max(0, this.invuln - dt);
    this.spawnTraffic(dt);
    this.checkCrash();

    // ---- นำทาง + จุดหยุด ----
    const toLine = -this.pos.Y;
    if (toLine > 60) this.hud.setNav(this.pos.X < this.L.MED_L - 3.6 && this.pos.Y > this.L.NAR[1] ? UI.navKeepRight : UI.navDistance(Math.round(toLine)));
    else if (toLine > 0) this.hud.setNav(UI_REAL.navStop);
    const [z0, z1] = PHYS.STOP_ZONE;
    // หยุดใกล้แยก (หรือเกมเบรกให้หลังเลยเส้น) -> เข้าคำถาม ; หยุดไกลเกินไปให้ขยับเข้าไปอีก
    if (this.v < 0.4 && (this.pos.Y > z0 || this.passedLine)) {
      this.hud.setNav(null);
      this.beginQuestion();
      return;
    }
    if (this.v < 0.4 && this.pos.Y > -40 && this.pos.Y <= z0) this.hud.setNav(UI_REAL.closer);
    if (this.pos.Y > z1 && !this.passedLine) {
      // เลยเส้นหยุด: เกมเบรกให้ แล้วเตือน (ตาม Storyboard: "จักรยานยนต์หยุดรถเลยเส้น")
      this.passedLine = true;
      this.autoBrake = true;
      this.hud.warn(UI_REAL.passedLine, 1800);
      this.score -= 10;
    }
  }

  updateLeanMeter() {
    const b = this.leanMeter.querySelector('b');
    const k = THREE.MathUtils.clamp(this.phi / PHYS.FALL_LEAN, -1, 1);
    b.style.left = `${50 + k * 48}%`;
    b.classList.toggle('danger', Math.abs(k) > 0.7);
  }

  fall() {
    this.state = 'fallen';
    this.fallT = 0; this._rise0 = null;
    this.fallSide = Math.sign(this.phi) || 1;
    this.v = 0;
    this.hud.setSpeed(0, CONFIG.SPEED_LIMIT_KMH);
    this.score -= CONFIG.SCORE_CRASH;
    this.hud.setScore(this.score);
    this.hud.flash(true);
    this.hud.warn(UI_REAL.fell, 2200);
    playSfx('crash');
    this.shake = 0.6;
  }

  updateFallen(dt) {
    this.fallT += dt;
    const k = Math.min(1, this.fallT / 0.5);
    this.phi = this.fallSide * (PHYS.FALL_LEAN + (PI / 2 - 0.15 - PHYS.FALL_LEAN) * k * k);
    // ยกตัวรถตอนนอนล้มให้จุดต่ำสุดแตะพื้นพอดี (tester03 G-54: เดิมจมถนน 0.29 ม.) — วัดครั้งเดียวที่มุมนอนสุดท้าย
    if (this._fallLift == null) this._fallLift = lowestLift(this.player, this.lean, -this.fallSide * (PI / 2 - 0.15));
    this.syncPlayer();
    this.lean.position.y = this._fallLift * k * k;
    if (this.fallT > 1.8) {
      // ยกรถตั้งขึ้นนุ่มๆ 0.6 วิ (tester01 r6 #4: เดิมกล้องเด้งตั้งตรงในเฟรมเดียว และรถจุ่มลง 0.24 ม.)
      const u = Math.min(1, (this.fallT - 1.8) / 0.6), e = u * u * (3 - 2 * u);
      if (this._rise0 == null) this._rise0 = { phi: this.phi, y: this.lean.position.y };
      this.phi = this._rise0.phi * (1 - e);
      this.syncPlayer();
      this.lean.position.y = this._rise0.y * (1 - e);
      if (u < 1) return;
      this._rise0 = null;
      this._fallLift = null;
      this.lean.position.y = 0;
      // ยกรถขึ้น ขี่ต่อจากจุดเดิม
      this.phi = 0;
      this.heading = 0;
      this.v = 1.5;
      this.invuln = 1.5;
      this.input.recenter();
      this.state = 'drive';
    }
  }

  // ---------- รถคันอื่น ----------

  laneCenters(Y) {
    const r = this.rightEdge(Y);
    const n = r - this.L.ROAD_L > 10 ? 3 : 2;
    const w = (r - this.L.ROAD_L) / n;
    return Array.from({ length: n }, (_, i) => this.L.ROAD_L + w * (i + 0.5));
  }

  spawnTraffic(dt) {
    this.spawnCd -= dt;
    if (this.spawnCd > 0) return;
    this.spawnCd = THREE.MathUtils.randFloat(2.0, 3.6);
    // ทางเดียวกัน: เกิดข้างหน้า วิ่งช้ากว่าเล็กน้อย (ให้แซงได้) เฉพาะเลนซ้าย
    const Y = this.pos.Y + THREE.MathUtils.randFloat(55, 80);
    if (Y < -70) {
      const lanes = this.laneCenters(Y).slice(0, -1);
      const X = lanes[Math.floor(Math.random() * lanes.length)];
      const busy = this.npcs.some((n) => n.dir > 0 && Math.abs(n.X - X) < 1.5 && Math.abs(n.Y - Y) < 18);
      if (!busy) this.addNpc(X, Y, +1, THREE.MathUtils.randFloat(...PHYS.NPC_SPEED));
    }
    // ฝั่งตรงข้าม: วิ่งสวน
    // v11: ฝั่งตรงข้าม 2 เลนตาม OSM (โอห์มยืนยัน 5 ธ.ค. "อิงตามของจริง") — เดิม 3 เลน
    const X2 = this.L.MED_R + 1.9 + Math.floor(Math.random() * 2) * 3.6;
    this.addNpc(X2, this.pos.Y + 120, -1, THREE.MathUtils.randFloat(9, 13));
  }

  addNpc(X, Y, dir, speed) {
    const obj = makeRandomCar();
    obj.traverse((o) => { if (o.isMesh) o.castShadow = true; });
    addBlobShadow(obj);
    obj.position.copy(bl(X, Y, 0));
    obj.rotation.y = dir > 0 ? 0 : PI;
    this.scene.add(obj);
    this.npcs.push({ obj, X, Y, dir, speed, half: obj.userData.size.l / 2 });
  }

  updateNpcs(dt) {
    const L0 = this.L.ROAD_L + 2.0; // กลางเลนซ้ายสุด
    for (const n of this.npcs) {
      if (n.dir < 0) {
        n.Y -= n.speed * dt;
        n.obj.position.z = -n.Y;
        continue;
      }
      if (n.actor) {
        // รถในเหตุการณ์ (A, B): วิ่งมาจอดที่ตำแหน่งรอไฟแดง
        // ถ้าผู้เล่นอยู่ข้างหน้าในเลนเดียวกัน ให้จอดต่อท้ายผู้เล่นแทน (tester01 r6 #3: เดิมวิ่งทะลุผู้เล่น 0.92 ม.)
        let tgt = n.target;
        if (Math.abs(this.pos.X - n.X) < 1.4 && this.pos.Y > n.Y) tgt = Math.min(tgt, this.pos.Y - n.half - 1.4);
        const gap = tgt - n.Y;
        n.v = Math.min(n.speed, Math.max(0, gap) * 0.85, (n.v ?? n.speed) + 2 * dt);
        n.Y = Math.min(Math.max(n.Y, tgt), n.Y + n.v * dt);
        n.obj.position.set(n.X, 0, -n.Y);
        continue;
      }
      // รถทั่วไปทางเดียวกัน: ก่อนถึงแยกค่อยๆ เปลี่ยนเข้าเลนซ้าย แล้วเลี้ยวซ้ายเข้าซอย 32 (ไม่ไปจอดแย่งที่รถในเหตุการณ์)
      if (n.turn) {
        n.ang = Math.min(PI / 2, n.ang + (5 * dt) / 7);
        if (n.ang < PI / 2) { n.X = n.cx + 7 * Math.cos(n.ang); n.Y = n.cy + 7 * Math.sin(n.ang); } else n.X -= 5 * dt;
        n.obj.position.set(n.X, 0, -n.Y);
        n.obj.rotation.y = n.ang;
        continue;
      }
      // ชะลอตามคันหน้าในเลนเดียวกัน
      const ahead = this.npcs.filter((o) => o !== n && o.dir > 0 && Math.abs(o.X - n.X) < 1.6 && o.Y > n.Y).reduce((mm, o) => Math.min(mm, o.Y - o.half), Infinity);
      const gap = ahead - 2 - n.half - n.Y;
      let v = Math.min(n.speed, Math.max(0, gap) * 0.9);
      if (n.Y > -95) {
        const dx = L0 - n.X;
        n.X += Math.sign(dx) * Math.min(Math.abs(dx), 0.9 * dt);
        n.obj.rotation.y = -Math.sign(dx) * Math.min(0.12, Math.abs(dx) * 0.2);
        if (n.Y > -45) v = Math.min(v, 5.5);
        if (n.Y > -38 && Math.abs(dx) < 0.3) { n.turn = true; n.ang = 0; n.cx = n.X - 7; n.cy = n.Y; }
      }
      n.Y += v * dt;
      n.obj.position.set(n.X, 0, -n.Y);
    }
    this.npcs = this.npcs.filter((n) => {
      const keep = n.actor || (n.dir > 0 ? n.X > -32 && n.Y < 140 : n.Y > this.pos.Y - 40);
      if (!keep) this.scene.remove(n.obj);
      return keep;
    });
    // รถในเหตุการณ์ออกวิ่งตั้งแต่เริ่มขี่ อยู่ข้างหน้าเรา 65-80 ม. (เกินระยะที่เห็นรถโผล่ขึ้นมาเอง) แล้ววิ่งไปจอดรอไฟ
    if (!this.actorsOut && (this.state === 'drive' || this.state === 'fallen')) this.spawnActors();
  }

  spawnActors() {
    this.actorsOut = true;
    const S = this.actorStart();
    for (const [k, y0, sp] of [['carLeft', Math.min(S.carLeft.Y - 12, this.pos.Y + 66), 9], ['motoLeft', Math.min(S.motoLeft.Y - 12, this.pos.Y + 80), 8.5]]) {
      const a = this.actors[k];
      a.visible = true;
      a.rotation.set(0, 0, 0);
      this.npcs.push({ obj: a, actor: k, X: S[k].X, Y: y0, dir: 1, speed: sp, v: sp, target: S[k].Y, half: a.userData.size.l / 2 });
    }
  }

  checkCrash() {
    if (this.invuln > 0) return;
    for (const n of this.npcs) {
      if (n.dir < 0) continue;
      if (Math.abs(n.X - this.pos.X) < 1.25 && Math.abs(n.Y - this.pos.Y) < n.half + 0.9) {
        this.score -= CONFIG.SCORE_CRASH;
        this.invuln = 1.6;
        this.v = Math.min(this.v, Math.max(0, n.speed - 2));
        this.hud.warn(UI.crash, 1400);
        this.hud.flash(true);
        this.shake = 0.4;
        playSfx('bump');
        if (n.Y > this.pos.Y) this.pos.Y = n.Y - n.half - 1.0;
        this.phi += (Math.random() - 0.5) * 0.3;
        break;
      }
    }
  }

  // ---------- กล้อง ----------

  updateCamera(dt) {
    const cam = this.camera;
    const p = this.player.position;
    if (this.camMode === 'pov') {
      // ตาคนขี่: เอียงตามรถ (ไม่เต็มที่ ให้ไม่เวียนหัว) + สั่นเล็กน้อยตามความเร็ว
      const h = this.heading;
      const roll = this.phi * 0.55;
      const eye = new THREE.Vector3(0, PHYS.EYE, 0.02);
      eye.applyAxisAngle(new THREE.Vector3(0, 0, 1), -this.phi * 0.9);
      eye.applyAxisAngle(new THREE.Vector3(0, 1, 0), h);
      cam.position.copy(p).add(eye);
      const bob = Math.sin(this.t * 11) * 0.006 * Math.min(1, this.v / 8);
      cam.position.y += bob;
      // ความรู้สึกเร็ว (แบบเกมแข่งรถ): มุมกล้องกว้างขึ้นตามความเร็ว + สั่นเบาๆ จากถนน
      const spd = THREE.MathUtils.clamp(this.v / 16.7, 0, 1); // 1 = 60 กม./ชม.
      const fovW = (this.baseFov || 72) + 7 * spd * spd;
      cam.fov += (fovW - cam.fov) * Math.min(1, dt * 3);
      cam.updateProjectionMatrix();
      const jit = 0.0018 * spd;
      cam.rotation.set(-0.09 + Math.sin(this.t * 37.1) * jit, h + Math.sin(this.t * 29.3) * jit * 0.6, -roll, 'YXZ');
      if (this.speedLines) this.speedLines.style.opacity = String(Math.max(0, (spd - 0.55) / 0.45) * 0.8);
    } else if (this.camMode === 'chase') {
      // กล้องตั้งนิ่งข้างทาง (เหมือนกล้องวงจรปิด) หันตามรถเราแบบนุ่มนวล ให้เห็นรถทุกคันในเหตุการณ์
      // ตามรถเราห่างๆ ด้านหลัง-ซ้าย (ทิศคงที่ในโลก ไม่หมุนตามรถ ให้เห็นภาพรวม)
      const co = this.chaseOff || [3.0 * (this.chaseSide || 1), 3.4, 6.4];
      const want0 = p.clone().add(new THREE.Vector3(co[0], co[1], co[2])); // ฝั่งขวา-สูง: ไม่อยู่ในแนวที่รถเก๋ง A/B วิ่งผ่าน
      let camTgt = want0;
      if (this.chasePin) {
        // คลิป C: ถ้าตอม่อ/เสาจะบังรถเรา (มองล่วงหน้า 0.6 วิ) ให้กล้องเลื่อนเข้าไปตามหลังรถชั่วคราว แล้วกลับที่ตั้งเดิม (tester03 r5 G-58)
        this._occT = (this._occT || 0) - dt;
        if (this._occT <= 0) {
          this._occT = 0.1;
          if (!this._bakedMeshes) { this._bakedMeshes = []; this.scene.traverse((o) => { if (o.isMesh && o.material && /^BAKED_/.test(o.material.name || '')) this._bakedMeshes.push(o); }); }
          const vel = this._lastP ? p.clone().sub(this._lastP).divideScalar(Math.max(1e-3, this._lastPdt || dt)) : new THREE.Vector3();
          const fut = p.clone().addScaledVector(vel, 0.6).add(new THREE.Vector3(0, 0.8, 0));
          const rc = this._rc || (this._rc = new THREE.Raycaster());
          let blocked = false;
          for (const org of [this.chasePin, cam.position]) for (const tgt of [p.clone().add(new THREE.Vector3(0, 0.8, 0)), fut]) {
            if (blocked) break;
            const d = org.distanceTo(tgt);
            rc.set(org, tgt.clone().sub(org).normalize()); rc.far = Math.max(0.1, d - 0.8);
            if (rc.intersectObjects(this._bakedMeshes, false).length) blocked = true;
          }
          this._pinBlock = blocked;
          this._lastP = p.clone(); this._lastPdt = 0.1;
        }
        if (this._pinBlock) {
          // ตัดภาพครั้งเดียวไปกล้องตามหลังรถ แล้วตามไปจนจบคลิป (tester03 r5b G-66: การเลื่อนกล้องหลบแบบเร็วดูเหวี่ยง)
          this.chasePin = null;
          this.chaseFixed.copy(want0);
          this.chaseLookAt.copy(p).add(new THREE.Vector3(0, 0.9, 0));
        } else camTgt = this.chasePin;
      }
      this.chaseFixed.lerp(camTgt, Math.min(1, dt * 1.6));
      cam.position.copy(this.chaseFixed);
      // คลิป C กล้องตั้งนิ่งไกล: ซูมตามระยะให้รถเราสูงราว 15–20% ของจอเสมอ (tester03 r4 G-37: เดิมเล็ก 6–8%)
      let fovWant = this.baseFov || 72;
      if (this.chasePin || this._zoomC) {
        // ซูมตามระยะ (หลังตัดภาพไปกล้องตามหลัง ก็ยังซูมแต่ไม่แคบกว่า 40° ให้เห็นรถคันอื่นด้วย)
        const d = cam.position.distanceTo(p);
        fovWant = THREE.MathUtils.clamp(2 * THREE.MathUtils.radToDeg(Math.atan(4.5 / Math.max(1, d))), this.chasePin ? 22 : 56, fovWant);
      }
      cam.fov += (fovWant - cam.fov) * Math.min(1, dt * 2.5);
      cam.updateProjectionMatrix();
      const zoomK = cam.fov / (this.baseFov || 72);
      const want = p.clone().add(new THREE.Vector3(0, 0.9, 0)).lerp(this.chaseMid, 0.2 * zoomK);
      this.chaseLookAt.lerp(want, Math.min(1, dt * (this._zoomC && !this.chasePin ? 5 : 2.2)));
      cam.lookAt(this.chaseLookAt);
    }
    if (this.camMode !== 'chase' && this.camMode !== 'pov' && this.baseFov && cam.fov !== this.baseFov) { cam.fov = this.baseFov; cam.updateProjectionMatrix(); }
    if (this.camMode !== 'pov' && this.speedLines) this.speedLines.style.opacity = '0';
    if (this.shake > 0) {
      const s = this.shake * 0.05;
      cam.position.x += (Math.random() - 0.5) * s;
      cam.position.y += (Math.random() - 0.5) * s;
    }
  }

  // ---------- คำถามจุดเสี่ยง ----------

  /** หรี่จอดำ 0.35 วิ -> ทำ fn -> สว่างกลับ 0.35 วิ */
  fadeCut(fn) {
    let el = document.getElementById('fadecut');
    if (!el) {
      el = document.createElement('div');
      el.id = 'fadecut';
      el.style.cssText = 'position:fixed;inset:0;background:#000;opacity:0;pointer-events:none;transition:opacity .35s;z-index:40';
      document.body.appendChild(el);
    }
    el.style.opacity = '1';
    setTimeout(() => { fn(); setTimeout(() => { el.style.opacity = '0'; }, 120); }, 380);
  }

  /** วางจุดนำทางจากตำแหน่งปัจจุบันไปจุดจอด โดยไม่ผ่านกล่องรถคันอื่น (เผื่อ 1 ม.) */
  planBackup(tgt) {
    const p = { X: this.pos.X, Y: this.pos.Y };
    const boxes = [];
    for (const k of ['carLeft', 'motoLeft']) {
      const a = this.actors[k];
      if (!a || !a.visible) continue;
      const q = this.toBl ? this.toBl(a.position) : { X: a.position.x, Y: -a.position.z };
      const sz = a.userData.size;
      boxes.push({ x0: q.X - sz.w / 2 - 1, x1: q.X + sz.w / 2 + 1, y0: q.Y - sz.l / 2 - 1.3, y1: q.Y + sz.l / 2 + 1.3 });
    }
    const hits = (a, b) => boxes.some((r) => {
      for (let i = 0; i <= 20; i++) {
        const t = i / 20, x = a.X + (b.X - a.X) * t, y = a.Y + (b.Y - a.Y) * t;
        if (x > r.x0 && x < r.x1 && y > r.y0 && y < r.y1) return true;
      }
      return false;
    });
    const lat = Math.abs(tgt.X - p.X);
    if (lat < 0.3 && !hits(p, tgt)) return [{ ...tgt, back: tgt.Y < p.Y }];
    // ถอยตรงลงมาจนพ้นท้ายรถทุกคันที่ขวางทาง แล้วเดินหน้าเฉียง (หน้ารถเอียงได้ไม่เกิน ~50°) ใต้ท้ายรถ แล้วเดินหน้าเข้าที่จอด
    let midY = Math.min(p.Y, tgt.Y) - 1.0;
    for (const r of boxes) {
      const xa = Math.min(p.X, tgt.X), xb = Math.max(p.X, tgt.X);
      if (r.x1 > xa && r.x0 < xb && r.y0 < Math.max(p.Y, tgt.Y)) midY = Math.min(midY, r.y0 - 0.3);
    }
    const yB = midY - lat * 1.8; // ถอยลึกพอให้เดินหน้าเฉียง ~30° เข้าที่ได้โดยไม่ต้องไถลข้าง
    const mid = { X: tgt.X, Y: midY };
    const path = [];
    if (p.Y - yB > 0.05) path.push({ X: p.X, Y: yB, back: true });
    if (hits(p, { X: p.X, Y: yB })) path.blocked = true; // ขาถอยตรงผ่านรถคันอื่น
    path.push({ ...mid, back: false });
    path.push({ ...tgt, back: tgt.Y < mid.Y });
    return path;
  }

  beginQuestion() {
    // หยุดห่างเส้นเกินไป: ค่อยๆ เคลื่อนเข้าไปจอดใกล้เส้นก่อน (เหมือนขยับรถเข้าไปรอไฟ)
    if (this.pos.Y < -8) {
      this.state = 'creep';
      this.input.enabled = false;
      return;
    }
    const want = { X: THREE.MathUtils.clamp(this.pos.X, STOP_XMIN, STOP_XMAX), Y: Math.min(this.pos.Y, STOP_YMAX) };
    if (this.pos.Y > want.Y + 0.05 || Math.abs(want.X - this.pos.X) > 0.3) {
      this.state = 'backup';
      this.backupT = 0; this.backupWant = want;
      this.backupPath = this.planBackup(want);
      // ทางถอยยาวเกิน (เช่น เลยเส้นจากเลนซ้ายสุด ต้องอ้อมท้ายรถเก๋ง) หรือขาแรกผ่านรถคันอื่น
      // -> หรี่จอสั้นๆ แล้วจอดที่จุดจอด (ไม่ให้ผู้เล่นรอ 15–20 วิ และไม่วาร์ปให้เห็นกลางจอ)
      let len = 0, prev = { X: this.pos.X, Y: this.pos.Y };
      for (const w of this.backupPath) { len += Math.hypot(w.X - prev.X, w.Y - prev.Y); prev = w; }
      if (len > 12 || this.backupPath.blocked) {
        this.state = 'repos';
        this.backupPath = null;
        this.fadeCut(() => {
          this.pos.X = want.X; this.pos.Y = want.Y; this.v = 0; this.heading = 0; this.phi = 0;
          this.syncPlayer();
          this.hud.setSpeed(0, CONFIG.SPEED_LIMIT_KMH);
          this.beginQuestion();
        });
      }
      this.input.enabled = false;
      this.autoBrake = false;
      return;
    }
    this.state = 'question';
    this.autoBrake = false;
    this.v = 0;
    this.phi = 0;
    this.heading = 0;
    this.input.enabled = false;
    this.hud.showTouch(false);
    this.leanMeter.hidden = true;
    this.hud.setSpeed(0, CONFIG.SPEED_LIMIT_KMH);
    this.npcs.forEach((n) => { if (!n.actor) this.scene.remove(n.obj); });
    this.npcs = [];
    // เหตุการณ์ใน Storyboard เกิดในเลนขวา (เลนกลับรถ) จึงวางผู้เล่นในเลนนั้นเสมอ
    this.stopPos = { X: THREE.MathUtils.clamp(this.pos.X, STOP_XMIN, STOP_XMAX), Y: Math.min(this.pos.Y, STOP_YMAX) };
    this.pos = { ...this.stopPos };
    this.syncPlayer();
    this.placeActors();
    this.setSignal('opp', 'red');
    const el = document.getElementById('ask');
    const q = this.data.question;
    const cut = q.indexOf(' ');
    el.querySelector('.l1').textContent = cut > 0 ? q.slice(0, cut) : q;
    el.querySelector('.l2').textContent = cut > 0 ? q.slice(cut + 1) : '';
    el.querySelector('.winai').src = winaiUrl;
    el.hidden = false;
    this.hud.say(q);
    setTimeout(() => { el.hidden = true; this.startChoose(); }, 2800);
  }

  // ตำแหน่งตั้งต้นของรถในเหตุการณ์ (สัมพันธ์กับจุดที่ผู้เล่นหยุด)
  // ตำแหน่งรถในเหตุการณ์ (คงที่ ตามแยกจริง) — รถสองคันนี้วิ่งมาจอดรอไฟแดงพร้อมเราตั้งแต่ตอนขี่
  actorStart() {
    return {
      carLeft: { X: -1.4, Y: -1.6, a: 0 }, // A รถเก๋งเลนกลาง (ซ้ายของเรา) จอดที่เส้น จะเลี้ยวขวาเข้าช่องกลับรถตัดหน้า
      motoLeft: { X: -0.4, Y: 4.8, a: 0 }, // B มอเตอร์ไซค์เลนซ้าย จอดล้ำเส้นเล็กน้อย
      carOpposite: { X: this.L.MED_R + 1.9, Y: 29, a: PI } // C รถฝั่งตรงข้าม (ใกล้พอให้เห็นในวง C)
    };
  }

  placeActors() {
    const S = this.actorStart();
    for (const [k, a] of Object.entries(this.actors)) {
      const p = S[k];
      a.position.copy(bl(p.X, p.Y, 0));
      a.rotation.set(0, p.a, 0);
      if (a.userData.tilt) a.userData.tilt.rotation.set(0, 0, 0);
      a.visible = true;
    }
  }

  startChoose() {
    this.state = 'choose';
    document.getElementById('hud').classList.add('choosing');
    this.hud.showHotspots(true);
    // คืนมุมกล้องปกติก่อนวางวงกลม (tester01 r6 #2: กลับจากคลิป C ยังซูมอยู่ วง B ไปตกที่รถ A)
    if (this.baseFov && this.camera.fov !== this.baseFov) { this.camera.fov = this.baseFov; this.camera.updateProjectionMatrix(); }
    this.updateHotspots();
    if (!this.timedOut) {
      this.hud.showTimer(true);
      this.hud.setTimer(this.timerLeft, this.timerLeft / CONFIG.DECISION_TIME_SEC);
    }
    this.lastTick = Math.ceil(this.timerLeft);
  }

  updateHotspots() {
    const spots = [];
    const w = window.innerWidth, h = window.innerHeight;
    this.updateCamera(0);
    this.camera.updateMatrixWorld(true);
    for (const c of this.level.choices) {
      if (this.removed.has(c.key)) continue;
      const box = visibleBox(this.actors[c.actor]);
      let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
      for (const cx of [box.min.x, box.max.x]) for (const cy of [box.min.y, box.max.y]) for (const cz of [box.min.z, box.max.z]) {
        const v = new THREE.Vector3(cx, cy, cz).project(this.camera);
        if (v.z > 1) continue;
        const sx = (v.x * 0.5 + 0.5) * w, sy = (-v.y * 0.5 + 0.5) * h;
        x0 = Math.min(x0, sx); x1 = Math.max(x1, sx); y0 = Math.min(y0, sy); y1 = Math.max(y1, sy);
      }
      if (!Number.isFinite(x0)) { x0 = w * 0.05; x1 = w * 0.2; y0 = h * 0.45; y1 = h * 0.6; }
      x0 = Math.max(x0, w * 0.01); x1 = Math.min(x1, w * 0.99);
      // ส่วนล่างจอเป็นแขน/แฮนด์ของเรา -> วงไว้เฉพาะส่วนของรถที่เห็นเหนือแฮนด์ ไม่ให้วงหลุดขอบล่าง (tester03 G-40)
      y0 = Math.max(y0, h * 0.03); y1 = Math.min(y1, h * 0.78); if (y1 - y0 < 40) y0 = y1 - 40;
      const bw = THREE.MathUtils.clamp((x1 - x0) * 1.25, 88, w * 0.34), bh = THREE.MathUtils.clamp((y1 - y0) * 1.4, 88, h * 0.42); // อย่างน้อย 88 px ให้กดบนมือถือได้
      spots.push({ key: c.key, rect: { x: (x0 + x1) / 2 - bw / 2, y: (y0 + y1) / 2 - bh / 2, w: bw, h: bh } });
    }
    this.hud.setHotspots(spots, (key) => this.onChoose(key));
  }

  updateChoose(dt) {
    if (this.timedOut) return;
    this.timerLeft -= dt;
    const s = Math.ceil(this.timerLeft);
    if (s !== this.lastTick && s > 0) { playSfx(s <= 1 ? 'tickLast' : 'tick'); this.lastTick = s; }
    this.hud.setTimer(this.timerLeft, Math.max(0, this.timerLeft / CONFIG.DECISION_TIME_SEC));
    if (this.timerLeft <= 0) {
      this.timedOut = true;
      this.hud.showTimer(false);
      this.state = 'modal';
      this.hud.modal({ variant: 'info', main: UI.timeout, button: UI.ok }).then(() => { this.state = 'choose'; });
    }
  }

  onChoose(key) {
    if (this.state !== 'choose') return;
    const choice = this.level.choices.find((c) => c.key === key);
    if (!choice || this.removed.has(key)) return;
    this.chosen = choice;
    this.hud.showTimer(false);
    if (choice.correct) { this.hud.hotspotState(key, 'correct'); playSfx('correct'); } else playSfx('wrong');
    this.state = 'animWait';
    setTimeout(() => { this.hud.showHotspots(false); this.playAnim(key); }, choice.correct ? 600 : 250);
  }

  // เส้นทางในพิกัด three (Path ใช้ x/z, มุม a = rotation.y)
  pathFromBl(X, Y, a) {
    const p = bl(X, Y, 0);
    return new Path(p.x, p.z, a);
  }

  buildAnim(kind) {
    const S = this.actorStart();
    const A = this.actors;
    const pl = this.player;
    const s = this.stopPos;
    const uY = (this.L.UTURN[0] + this.L.UTURN[1]) / 2;
    // ผู้เล่น: ออกตัวจากเส้นหยุด ตรงไปถึงช่องกลับรถ แล้วเลี้ยวขวากลับรถไปฝั่งตรงข้าม (เลนใน)
    const R = Math.max(4.2, ((this.L.MED_R + 1.9) - s.X) / 2);
    const playerPath = () => this.pathFromBl(s.X, s.Y, 0).straight(Math.max(2, uY - R * 0.3 - s.Y - 3)).arc(R, PI, 'right').straight(40);
    const mk = (obj, path, o) => new SmoothMover(obj, path, o);
    const player = (o = {}) => mk(pl, playerPath(), { speed: 4.2, accel: 1.6, decel: 2.5, aLat: 1.8, twoWheel: true, ...o });
    // A: รถเก๋งเลนซ้ายเลี้ยวขวาเข้าช่องกลับรถ ตัดหน้ารถเรา
    // (เลี้ยวขวาข้ามเลนเราก่อนถึงช่องกลับรถ แล้วเลี้ยวขวาอีกครั้งเข้าฝั่งตรงข้าม)
    const carLeft = (o = {}) => mk(A.carLeft, this.pathFromBl(S.carLeft.X, S.carLeft.Y, 0).straight(Math.max(1, uY - 7 - S.carLeft.Y)).arc(4, PI / 2, 'right').straight(Math.max(1, this.L.MED_R - 4 - (S.carLeft.X + 4))).arc(4.5, PI / 2, 'right').straight(40), { speed: 7, accel: 2.4, aLat: 2.8, ...o });
    // B: มอเตอร์ไซค์ด้านซ้ายเลี้ยวขวาตัดหน้า (กลับรถเหมือนกัน)
    const motoLeft = (o = {}) => mk(A.motoLeft, this.pathFromBl(S.motoLeft.X, S.motoLeft.Y, 0).straight(Math.max(1, uY - 6 - S.motoLeft.Y)).arc(3.5, PI / 2, 'right').straight(Math.max(1, this.L.MED_R - 3.5 - (S.motoLeft.X + 3.5))).arc(4, PI / 2, 'right').straight(40), { speed: 5.5, accel: 2.2, aLat: 2.4, twoWheel: true, ...o });
    // C: รถฝั่งตรงข้ามวิ่งตรงฝ่าไฟแดงด้วยความเร็ว
    const carOpp = (o = {}) => mk(A.carOpposite, this.pathFromBl(S.carOpposite.X, S.carOpposite.Y + 40, PI).straight(160), { speed: 15, v0: 15, accel: 1, ...o });
    const oppSlow = () => mk(A.carOpposite, this.pathFromBl(S.carOpposite.X, S.carOpposite.Y, PI).straight(120), { speed: 9, v0: 6 });
    const motoStraight = () => mk(A.motoLeft, this.pathFromBl(S.motoLeft.X, S.motoLeft.Y, 0).straight(80), { speed: 6, accel: 2, twoWheel: true });
    const carStraight = () => mk(A.carLeft, this.pathFromBl(S.carLeft.X, S.carLeft.Y, 0).straight(80), { speed: 7, accel: 2.2 });
    const onHit = (effect) => {
      playSfx(effect === 'fall' ? 'crash' : 'bump');
      this.hud.flash(effect === 'fall');
      this.shake = effect === 'fall' ? 0.8 : 0.45;
    };
    const caption = (t) => this.hud.caption(t);
    const captions = this.level.anim_caption || [];
    const wrong = (other, rest, effect, events = [], win = [3, 8], lead = 0, po = {}) => {
      const p = player({ delay: 0.6, ...po });
      const hit = timeCollision(p, other, { tMin: win[0], tMax: win[1], T: win[1] + 2, delays: [0, win[1]], lead });
      if (!hit) console.warn('[anim] หาจังหวะชนไม่เจอ', kind);
      keepApart([p, other, ...rest], [[p, other]]);
      if (typeof events === 'function') events = events(hit ? hit.t : 4);
      return new RealAnim({ movers: [p, other, ...rest], hit: { player: p, other, effect, margin: HIT_MARGIN[kind] }, events, duration: Math.max(12, win[1] + 3), holdAfterHit: effect === 'fall' ? 2.4 : 1.8, onHit });
    };
    if (kind === 'B') return wrong(motoLeft(), [oppSlow(), carStraight()], 'graze', [], [2.5, 9], 12);
    if (kind === 'C') return wrong(carOpp(), [motoStraight(), carStraight()], 'fall', [], [4, 12], 0, { delay: 0, v0: 1.5, speed: 6.5, accel: 2.5, aLat: 3 });
    if (kind === 'A') return wrong(carLeft(), [oppSlow(), motoStraight()], 'fall', (ht) => [{ t: 0, fn: () => caption(captions[0]) }, { t: Math.max(0.5, ht - 0.3), fn: () => caption(captions[1]) }]); // คำบรรยายที่ 2 ขึ้นพร้อมจังหวะชน
    // ปลอดภัย: รอให้รถทางซ้ายไปก่อน ไฟเขียวแล้วค่อยกลับรถช้าๆ
    // มอเตอร์ไซค์ B จอดอยู่หน้ารถเก๋ง A จึงออกตัวก่อน รถเก๋งตามหลัง (keepApart หน่วงคันหลังให้เอง)
    const safe = [motoLeft({ delay: 0.4 }), carLeft({ delay: 1.2 }), oppSlow(), player({ delay: 6.2, speed: 3.4 })];
    keepApart(safe, [], 22);
    return new RealAnim({
      movers: safe,
      events: [{ t: 0, fn: () => caption(UI.safeReplay) }, { t: 5.4, fn: () => this.setSignal('ours', 'green') }],
      duration: 15
    });
  }

  playAnim(kind) {
    // คลิป C: เสาสะพานกลางช่องกลับรถอยู่ขวา -> กล้องไปฝั่งซ้าย ไม่ให้เสาบังรถเรา (tester03 G-37)
    this.chaseSide = 1;
    // คลิป C: ตั้งกล้องนิ่งฝั่งถนนขาเข้า (ขวาไกล) มองเข้าหาจุดชน — แนวสายตาไม่ผ่านเสากลางช่องกลับรถ (tester03 G-37)
    this.chasePin = kind === 'C' ? bl(this.L.MED_R + 5.0, this.L.UTURN[0] - 2, 3.2) : null;
    this._pinBlend = 0; this._pinBlock = false; this._lastP = null; this._occT = 0; this._zoomC = kind === 'C';
    document.getElementById('hud').classList.remove('choosing');
    this.hud.caption(null); // ไม่ให้คำบรรยายคลิปก่อนค้างเฟรมแรก (tester03 G-48)
    this.anim = this.buildAnim(kind);
    this.animKind = kind;
    // มุมกล้องด้านหลังซ้าย สูง เห็นทั้งรถเราและรถที่เข้ามา
    this.camMode = 'chase';
    this.setRiderVisible(true);
    const s = this.stopPos;
    this.chaseFixed = this.chasePin ? this.chasePin.clone() : bl(s.X + 3.2, s.Y - 4.0, 3.4);
    this.chaseMid = bl(s.X + 3, s.Y + 15, 0.8);
    this.chaseLookAt = this.player.position.clone().add(new THREE.Vector3(0, 0.9, 0)).lerp(this.chaseMid, 0.35);
    this.camera.position.copy(this.chaseFixed);
    this.state = 'anim';
  }

  resetToChoice() {
    this.setSignal('ours', 'red');
    this.pos = { ...this.stopPos };
    this.heading = 0;
    this.phi = 0;
    this.lean.rotation.set(0, 0, 0);
    this.lean.position.y = 0;
    this.syncPlayer();
    this.placeActors();
    this.camMode = 'pov';
    this.setRiderVisible(false);
  }

  async onAnimDone() {
    const kind = this.animKind;
    this.state = 'modal';
    this.hud.caption(null);
    if (kind === 'safe') return this.showComplete();
    if (this.chosen.correct) {
      await this.showLesson();
      this.resetToChoice();
      this.playAnim('safe');
      return;
    }
    this.wrongCount += 1;
    this.hearts = Math.max(0, this.hearts - 1);
    this.hud.setHearts(this.hearts, CONFIG.MAX_HEARTS, true);
    await this.hud.modal({ variant: 'wrong', mascot: false, main: this.chosen.popup, extraHtml: `<div class="heart-lost">${esc(UI.heartLost)}</div>`, button: UI.retry });
    if (this.hearts <= 0) {
      await this.hud.modal({ variant: 'over', title: UI.gameOver, main: UI.gameOverSub, button: UI.restart });
      this.hearts = CONFIG.MAX_HEARTS;
      this.resetLevel();
      this.showTopic();
      return;
    }
    this.removed.add(this.chosen.key);
    this.hud.hotspotState(this.chosen.key, 'gone');
    this.resetToChoice();
    this.startChoose();
  }

  /** ภาพมุมบนของแยกในเกม (ตำแหน่งรถตามเหตุการณ์ข้อที่ถูก) + เส้นประแดงทางวิ่งของรถเก๋ง + ป้ายเตือน */
  renderLessonDiagram() {
    const W = 524, H = 660;
    const S = this.actorStart();
    const s = this.stopPos;
    this.resetToChoice();
    for (const k of ['carOpposite']) this.actors[k].visible = false;
    this.setRiderVisible(true);
    const cam = new THREE.PerspectiveCamera(38, W / H, 1, 200);
    const c = bl(3.0, 10.5, 0); // เห็นตั้งแต่จุดจอดถึงช่องกลับรถ
    cam.position.set(c.x, 52, c.z);
    cam.up.set(0, 0, -1);
    cam.lookAt(c);
    cam.updateMatrixWorld(true);
    const rt = new THREE.WebGLRenderTarget(W, H, { colorSpace: THREE.SRGBColorSpace });
    const r = this.renderer;
    const prevClip = r.clippingPlanes;
    r.clippingPlanes = [new THREE.Plane(new THREE.Vector3(0, -1, 0), 6.5)]; // ตัดทางยกระดับออก ให้เห็นถนนด้านล่าง
    r.setRenderTarget(rt);
    r.render(this.scene, cam);
    r.setRenderTarget(null);
    r.clippingPlanes = prevClip;
    const px = new Uint8Array(W * H * 4);
    r.readRenderTargetPixels(rt, 0, 0, W, H, px);
    rt.dispose();
    const cv = document.createElement('canvas');
    cv.width = W; cv.height = H;
    const g = cv.getContext('2d');
    const img = g.createImageData(W, H);
    for (let y = 0; y < H; y++) img.data.set(px.subarray((H - 1 - y) * W * 4, (H - y) * W * 4), y * W * 4);
    g.putImageData(img, 0, 0);
    const proj = (X, Y) => { const v = bl(X, Y, 0).project(cam); return [(v.x * 0.5 + 0.5) * W, (-v.y * 0.5 + 0.5) * H]; };
    // เส้นทางรถเก๋ง (A) ที่เลี้ยวขวาตัดหน้า
    const uY = (this.L.UTURN[0] + this.L.UTURN[1]) / 2;
    const p = this.pathFromBl(S.carLeft.X, S.carLeft.Y, 0).straight(Math.max(1, uY - 7 - S.carLeft.Y)).arc(4, PI / 2, 'right').straight(Math.max(1, this.L.MED_R - 4 - (S.carLeft.X + 4)));
    g.strokeStyle = '#e8262a'; g.lineWidth = 8; g.setLineDash([3, 14]); g.lineCap = 'round';
    g.beginPath();
    for (let d = 2.2; d <= p.length; d += 0.5) {
      const q = p.at(d); const v = new THREE.Vector3(q.x, 0, q.z).project(cam);
      const sx = (v.x * 0.5 + 0.5) * W, sy = (-v.y * 0.5 + 0.5) * H;
      if (d === 2.2) g.moveTo(sx, sy); else g.lineTo(sx, sy);
    }
    g.stroke();
    // ลูกศรทางกลับรถของเรา: เส้นทางเดียวกับในคลิป (ตรงไปถึงช่องกลับรถ แล้วเลี้ยวขวา) + ป้ายเตือน
    const R = Math.max(4.2, ((this.L.MED_R + 1.9) - s.X) / 2);
    const st = Math.max(2, uY - R * 0.3 - s.Y - 3);
    const pp = this.pathFromBl(s.X, s.Y, 0).straight(st).arc(R, PI, 'right');
    const end = st + PI * R * 0.62;
    const pts = [];
    for (let d = 1.6; d <= end; d += 0.4) { const q = pp.at(d); const v = new THREE.Vector3(q.x, 0, q.z).project(cam); pts.push([(v.x * 0.5 + 0.5) * W, (-v.y * 0.5 + 0.5) * H]); }
    g.setLineDash([]); g.lineJoin = 'round';
    for (const [col, lw] of [['#ffffff', 11], ['#e8262a', 6]]) {
      g.strokeStyle = col; g.lineWidth = lw; g.beginPath();
      pts.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y)));
      g.stroke();
    }
    const [ex, ey] = pts[pts.length - 1], [fx, fy] = pts[pts.length - 4];
    const ang = Math.atan2(ey - fy, ex - fx);
    g.beginPath(); g.moveTo(ex + Math.cos(ang) * 16, ey + Math.sin(ang) * 16);
    g.lineTo(ex + Math.cos(ang + 2.4) * 16, ey + Math.sin(ang + 2.4) * 16);
    g.lineTo(ex + Math.cos(ang - 2.4) * 16, ey + Math.sin(ang - 2.4) * 16); g.closePath();
    g.fillStyle = '#e8262a'; g.fill(); g.strokeStyle = '#fff'; g.lineWidth = 2; g.stroke();
    const [wx, wy] = proj(s.X + 3.2, s.Y + 6);
    g.beginPath(); g.moveTo(wx, wy - 20); g.lineTo(wx + 19, wy + 13); g.lineTo(wx - 19, wy + 13); g.closePath();
    g.fillStyle = '#e8262a'; g.fill(); g.strokeStyle = '#fff'; g.lineWidth = 3; g.stroke();
    g.fillStyle = '#fff'; g.font = 'bold 22px sans-serif'; g.textAlign = 'center'; g.fillText('!', wx, wy + 10);
    this.setRiderVisible(false);
    return cv.toDataURL('image/jpeg', 0.9);
  }

  showLesson() {
    return new Promise((resolve) => {
      const el = document.getElementById('lesson');
      el.querySelector('img').src = lessonUrl;
      try { el.querySelector('.ldiag').src = this.renderLessonDiagram(); } catch (e) { console.warn('[lesson]', e); }
      el.querySelector('.ltext').textContent = this.level.lesson_text;
      el.hidden = false;
      this.hud.say(this.level.lesson_text);
      const btn = el.querySelector('.next');
      const done = () => { btn.removeEventListener('click', done); el.hidden = true; resolve(); };
      btn.addEventListener('click', done);
    });
  }

  async showComplete() {
    const stat = (label, value, unit = '') => `<div class="stat"><small>${esc(label)}</small><b>${esc(value)}${unit ? ` <span class="unit">${esc(unit)}</span>` : ''}</b></div>`;
    const credits = CREDITS.map((c) => `<li>${esc(c.what)} — ${esc(c.by)}</li>`).join('');
    const html = `<div class="stats">
      ${stat(UI.heartsLeft, `${this.hearts}/${CONFIG.MAX_HEARTS}`)}
      ${stat(UI.wrongCount, `${this.wrongCount}`, UI.times)}
      ${stat(UI.drivingScore, `${Math.max(0, Math.round(this.score))}`)}
      ${stat(UI.timeUsed, `${Math.round(this.levelTime)}`, UI.seconds)}
    </div><details class="credits"><summary>${esc(UI.credits)}</summary><ul>${credits}</ul><small>${esc(LICENSE_NOTE)}</small></details>`;
    playSfx('correct');
    await this.hud.modal({ variant: 'done', title: UI.levelComplete, extraHtml: html, button: UI.playAgain });
    this.hearts = CONFIG.MAX_HEARTS;
    this.resetLevel();
    this.showTopic();
  }
}

document.documentElement.style.setProperty('--winai', `url(${winaiUrl})`); // ภาพพี่วินัยในการ์ด (หน้าจบด่านเคยว่าง)
window.__game = new Game();
window.__THREE = THREE;

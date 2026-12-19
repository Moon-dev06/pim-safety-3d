import * as THREE from 'three';
import { pbr } from './pbr.js';

// ฉากด่าน 1 สร้างตามภาพอ้างอิงจาก Google Street View (ใช้ดูเป็นแบบเท่านั้น ไม่ได้นำภาพมาใช้)
// จุดจริง: ถนนแจ้งวัฒนะ ขาไปทางทิศตะวันตก แยกซอยแจ้งวัฒนะ-ปากเกร็ด 32 (ซ้าย) / 33 ทางเข้าเมืองทอง (ฝั่งตรงข้าม)
//   - เกาะกลางมีทางยกระดับขนาดใหญ่ + เสาคอนกรีต ป้อมตำรวจอยู่ใต้ทางยกระดับ ขอบเกาะทาสีขาวดำ
//   - ฝั่งซ้ายเป็นตึกแถว 4–5 ชั้น ป้ายร้าน เสาไฟฟ้าและสายไฟระโยงระยาง ขอบทางเท้าทาสีแดงขาว
//   - หัวมุมซ้ายก่อนถึงซอยเป็นโกดัง/โชว์รูมให้เช่า  ฝั่งตรงข้ามมีร้านยางตึกสีเขียว
// พิกัดเกม: ผู้เล่นขับไปทาง -z ชิดซ้าย (x < 0), ฝั่งตรงข้ามอยู่ x > 0

export const LAYOUT = {
  laneW: 3.5,
  medianHalf: 1.5,
  roadHalf: 12,
  sidewalk: 4,
  lanesX: [-10.25, -6.75, -3.25],
  oppLanesX: [3.25, 6.75, 10.25],
  stopLineZ: -272,
  junctionZ: -285,
  junctionHalf: 5, // ซอย 32 ด้านซ้าย กว้างประมาณ 10 ม.
  oppJunctionHalf: 7, // ซอย 33 ทางเข้าเมืองทอง ฝั่งตรงข้าม กว้างกว่า
  sideLanesZ: { toMain: -287.5, fromMain: -282.5 },
  uturnZ: [-276, -296],
  startZ: 0,
  roadStartZ: 60,
  roadEndZ: -620
};

const L = LAYOUT;

// ---------- texture จาก canvas ----------
function canvasTex(w, h, draw, repeat = null) {
  const c = document.createElement('canvas');
  c.width = w;
  c.height = h;
  draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 4;
  if (repeat) {
    t.wrapS = t.wrapT = THREE.RepeatWrapping;
    t.repeat.set(repeat[0], repeat[1]);
  }
  return t;
}

let seed = 7;
const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
const pick = (a) => a[Math.floor(rnd() * a.length)];

function asphaltTex(rep) {
  return canvasTex(256, 256, (g, w, h) => {
    g.fillStyle = '#4a4d52';
    g.fillRect(0, 0, w, h);
    for (let i = 0; i < 2600; i++) {
      const v = 60 + Math.floor(rnd() * 40);
      g.fillStyle = `rgba(${v},${v + 2},${v + 6},${0.35 + rnd() * 0.4})`;
      g.fillRect(rnd() * w, rnd() * h, 1 + rnd() * 2, 1 + rnd() * 2);
    }
    for (let i = 0; i < 6; i++) {
      g.fillStyle = `rgba(30,32,35,${0.08 + rnd() * 0.1})`;
      g.beginPath();
      g.ellipse(rnd() * w, rnd() * h, 20 + rnd() * 50, 8 + rnd() * 20, rnd() * 3, 0, Math.PI * 2);
      g.fill();
    }
  }, rep);
}

/** ลายทางตามแนวยาว (ใช้กับขอบทางเท้าแดงขาว / ขอบเกาะขาวดำ) */
function stripeTex(c1, c2) {
  return canvasTex(8, 64, (g, w, h) => {
    g.fillStyle = c1;
    g.fillRect(0, 0, w, h / 2);
    g.fillStyle = c2;
    g.fillRect(0, h / 2, w, h / 2);
  });
}

function concreteTex(base = '#c8c4bb', rep = [1, 1]) {
  return canvasTex(128, 128, (g, w, h) => {
    g.fillStyle = base;
    g.fillRect(0, 0, w, h);
    for (let i = 0; i < 900; i++) {
      const a = rnd() * 0.12;
      g.fillStyle = rnd() > 0.5 ? `rgba(0,0,0,${a})` : `rgba(255,255,255,${a})`;
      g.fillRect(rnd() * w, rnd() * h, 2, 2);
    }
    g.strokeStyle = 'rgba(0,0,0,0.12)';
    g.strokeRect(0, 0, w, h);
  }, rep);
}

// ป้ายร้านภาษาไทยทั่วไป (ไม่ใช่ชื่อร้านจริง)
const SIGN_WORDS = ['ร้านค้า', 'อะไหล่', 'ซ่อมรถ', 'ก๋วยเตี๋ยว', 'ข้าวมันไก่', 'เครื่องดื่ม', 'จักรยาน', 'ร้านยา', 'เสริมสวย', 'ประตูม้วน', 'ร้านอาหาร', 'โทรศัพท์', 'รับซื้อ', 'วัสดุก่อสร้าง'];
const SIGN_COLORS = [['#c0392b', '#fff'], ['#1f5fa8', '#fff'], ['#f1c40f', '#222'], ['#ffffff', '#c0392b'], ['#1e8449', '#fff'], ['#e67e22', '#fff'], ['#6c3483', '#fff']];
const WALL_COLORS = ['#d9d2c5', '#cfd6d9', '#e8dfcf', '#c9c3b8', '#ddd5bf', '#bfc8c4', '#e3d6c3', '#d0c8d0'];

/** ตึกแถว 1 คูหา: texture ด้านหน้า */
function shophouseFacade(floors) {
  const W = 128;
  const H = 64 * floors + 40;
  const wall = pick(WALL_COLORS);
  const [sb, sf] = pick(SIGN_COLORS);
  const word = pick(SIGN_WORDS);
  const tex = canvasTex(W, H, (g) => {
    g.fillStyle = wall;
    g.fillRect(0, 0, W, H);
    const grad = g.createLinearGradient(0, 0, 0, H);
    grad.addColorStop(0, 'rgba(0,0,0,0.12)');
    grad.addColorStop(0.5, 'rgba(0,0,0,0)');
    g.fillStyle = grad;
    g.fillRect(0, 0, W, H);
    for (let f = 0; f < floors - 1; f++) {
      const y = 14 + f * 64;
      g.fillStyle = '#2f3a44';
      g.fillRect(14, y, 100, 38);
      g.strokeStyle = '#9aa3a8';
      g.lineWidth = 2;
      for (let x = 18; x < 114; x += 8) {
        g.beginPath();
        g.moveTo(x, y);
        g.lineTo(x, y + 38);
        g.stroke();
      }
      g.fillStyle = 'rgba(255,255,255,0.25)';
      g.fillRect(14, y + 18, 100, 2);
      if (rnd() > 0.4) {
        const ax = rnd() > 0.5 ? 16 : 80;
        g.fillStyle = '#e8e8e8';
        g.fillRect(ax, y + 40, 30, 16);
        g.fillStyle = '#999';
        g.fillRect(ax + 4, y + 44, 20, 8);
      }
      g.fillStyle = 'rgba(0,0,0,0.25)';
      g.fillRect(8, y + 56, 112, 4);
    }
    const sy = 64 * (floors - 1) + 6;
    g.fillStyle = sb;
    g.fillRect(4, sy, W - 8, 26);
    g.fillStyle = sf;
    g.font = 'bold 18px Prompt, Sarabun, sans-serif';
    g.textAlign = 'center';
    g.textBaseline = 'middle';
    g.fillText(word, W / 2, sy + 14);
    const gy = sy + 30;
    if (rnd() > 0.35) {
      g.fillStyle = '#1c1f24';
      g.fillRect(6, gy, W - 12, H - gy);
      for (let i = 0; i < 10; i++) {
        g.fillStyle = pick(['#c0392b', '#2980b9', '#f1c40f', '#27ae60', '#ecf0f1', '#8e44ad']);
        g.fillRect(10 + rnd() * 100, gy + 10 + rnd() * (H - gy - 20), 6 + rnd() * 14, 6 + rnd() * 10);
      }
    } else {
      g.fillStyle = '#9ca3a8';
      g.fillRect(6, gy, W - 12, H - gy);
      g.strokeStyle = '#7f868b';
      for (let y = gy; y < H; y += 4) {
        g.beginPath();
        g.moveTo(6, y);
        g.lineTo(W - 6, y);
        g.stroke();
      }
    }
  });
  tex.userData = { floors };
  return tex;
}

function addBox(scene, w, h, d, material, x, y, z, { cast = true, receive = true } = {}) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), material);
  m.position.set(x, y, z);
  m.castShadow = cast;
  m.receiveShadow = receive;
  scene.add(m);
  return m;
}

const std = (color, rough = 0.9, extra = {}) => new THREE.MeshStandardMaterial({ color, roughness: rough, metalness: 0, ...extra });

// ---------- ส่วนประกอบ ----------

function buildSky(scene) {
  scene.background = new THREE.Color(0xcfe3f3);
  scene.fog = new THREE.Fog(0xc9d8e4, 90, 360);
  const geo = new THREE.SphereGeometry(500, 24, 12);
  const colors = [];
  const pos = geo.attributes.position;
  const top = new THREE.Color(0x6fa8dc);
  const hor = new THREE.Color(0xe4eef5);
  for (let i = 0; i < pos.count; i++) {
    const t = THREE.MathUtils.clamp(pos.getY(i) / 500, 0, 1);
    const c = hor.clone().lerp(top, Math.pow(t, 0.6));
    colors.push(c.r, c.g, c.b);
  }
  geo.setAttribute('color', new THREE.Float32BufferAttribute(colors, 3));
  // ท้องฟ้าจริงมาจาก HDRI (pbr.js: loadSky) — โดมนี้ใช้แค่ระหว่างโหลด
  const sky = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.BackSide, fog: false }));
  sky.name = 'fallbackSky';
  scene.add(sky);
  return sky;
}

function buildLights(scene) {
  scene.add(new THREE.HemisphereLight(0xdfeeff, 0x6f675a, 0.75));
  const sun = new THREE.DirectionalLight(0xfff1d6, 2.6);
  sun.position.set(-40, 70, 25);
  sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  const s = sun.shadow.camera;
  s.left = -45;
  s.right = 45;
  s.top = 45;
  s.bottom = -45;
  s.near = 1;
  s.far = 200;
  sun.shadow.bias = -0.0005;
  sun.shadow.normalBias = 0.03;
  scene.add(sun, sun.target);
  return sun;
}

function buildRoad(scene) {
  const len = L.roadStartZ - L.roadEndZ;
  const midZ = (L.roadStartZ + L.roadEndZ) / 2;
  const plane = (w, d, material, x, z, y = 0) => {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, d), material);
    m.rotation.x = -Math.PI / 2;
    m.position.set(x, y, z);
    m.receiveShadow = true;
    scene.add(m);
    return m;
  };
  const asphalt = pbr('asphalt', [L.roadHalf * 2 / 5, len / 5], { color: 0xb8b8b8, normalScale: 0.8 });
  plane(400, len + 200, pbr('pavement', [80, (len + 200) / 5], { color: 0xbdb6a8 }), 0, midZ, -0.03);
  plane(L.roadHalf * 2, len, asphalt, 0, midZ, 0);
  // ซอย 32 (ซ้าย) และ ซอย 33 ทางเข้าเมืองทอง (ขวา)
  plane(120, L.junctionHalf * 2, pbr('asphalt', [24, 2], { color: 0xb0b0b0 }), -L.roadHalf - 60, L.junctionZ, 0.002);
  plane(140, L.oppJunctionHalf * 2, pbr('asphalt', [28, 3], { color: 0xb0b0b0 }), L.roadHalf + 70, L.junctionZ, 0.002);

  const white = new THREE.MeshBasicMaterial({ color: 0xf0f0f0 });
  const yellow = new THREE.MeshBasicMaterial({ color: 0xf2c200 });
  const jA = L.stopLineZ;
  const jB = L.junctionZ - L.oppJunctionHalf - 2;
  const dashes = [];
  for (let z = L.roadStartZ; z > L.roadEndZ; z -= 9) {
    if (z < jA + 32 && z > jB - 32) continue; // ช่วงใกล้แยก/ในแยก: ไม่มีเส้นประ
    for (const x of [-8.5, -5, 5, 8.5]) dashes.push([x, z]);
  }
  const inst = new THREE.InstancedMesh(new THREE.PlaneGeometry(0.15, 3), white, dashes.length);
  const m4 = new THREE.Matrix4();
  const rx = new THREE.Matrix4().makeRotationX(-Math.PI / 2);
  dashes.forEach(([x, z], i) => inst.setMatrixAt(i, m4.makeTranslation(x, 0.01, z).multiply(rx)));
  scene.add(inst);
  const line = (x, z0, z1, mat, w = 0.15) => plane(w, Math.abs(z0 - z1), mat, x, (z0 + z1) / 2, 0.011);
  line(-11.7, L.roadStartZ, L.junctionZ + L.junctionHalf, white);
  line(-11.7, L.junctionZ - L.junctionHalf, L.roadEndZ, white);
  line(11.7, L.roadStartZ, L.junctionZ + L.oppJunctionHalf, white);
  line(11.7, L.junctionZ - L.oppJunctionHalf, L.roadEndZ, white);
  for (const x of [-1.7, 1.7]) {
    line(x, L.roadStartZ, L.uturnZ[0], yellow);
    line(x, L.uturnZ[1], L.roadEndZ, yellow);
  }
  for (const x of [-8.5, -5]) line(x, jA + 32, jA, white); // เส้นทึบก่อนแยก
  for (const x of [5, 8.5]) line(x, jB, jB - 32, white);
  // เส้นหยุด + ทางม้าลาย (ตามภาพจริง: ทางม้าลายอยู่ถัดจากเส้นหยุด)
  plane(10.3, 0.45, white, -6.85, jA, 0.012);
  for (let x = -11.3; x < -1.8; x += 1.25) plane(0.6, 3.4, white, x, jA - 2.4, 0.012);
  plane(10.3, 0.45, white, 6.85, jB, 0.012);
  for (const z of [jA + 12, jA + 40]) {
    addUturnArrow(scene, L.lanesX[2], z, white);
    addStraightArrow(scene, L.lanesX[1], z, white);
    addStraightArrow(scene, L.lanesX[0], z, white);
  }
}

function addUturnArrow(scene, x, z, material) {
  const s = new THREE.Shape();
  s.moveTo(-0.15, 2.2);
  s.lineTo(0.15, 2.2);
  s.lineTo(0.15, 0.2);
  s.quadraticCurveTo(0.15, -0.35, 0.7, -0.35);
  s.lineTo(0.7, -0.75);
  s.lineTo(1.35, -0.2);
  s.lineTo(0.7, 0.35);
  s.lineTo(0.7, -0.05);
  s.quadraticCurveTo(-0.15, -0.05, -0.15, 0.2);
  s.closePath();
  const m = new THREE.Mesh(new THREE.ShapeGeometry(s), material);
  m.rotation.x = -Math.PI / 2;
  m.position.set(x - 0.4, 0.013, z);
  scene.add(m);
}

function addStraightArrow(scene, x, z, material) {
  const s = new THREE.Shape();
  s.moveTo(-0.15, 2.2);
  s.lineTo(0.15, 2.2);
  s.lineTo(0.15, 0.4);
  s.lineTo(0.5, 0.4);
  s.lineTo(0, -0.5);
  s.lineTo(-0.5, 0.4);
  s.lineTo(-0.15, 0.4);
  s.closePath();
  const m = new THREE.Mesh(new THREE.ShapeGeometry(s), material);
  m.rotation.x = -Math.PI / 2;
  m.position.set(x, 0.013, z);
  scene.add(m);
}

function buildCurbsAndSidewalks(scene) {
  const stripes = (c1, c2, len) => {
    const t = stripeTex(c1, c2);
    t.wrapS = t.wrapT = THREE.RepeatWrapping;
    t.repeat.set(1, len / 2); // ช่วงละ 1 ม.
    return std(0xffffff, 0.8, { map: t });
  };
  const curb = (x, z0, z1, c1, c2, w = 0.3, h = 0.22) => {
    const len = Math.abs(z1 - z0);
    addBox(scene, w, h, len, stripes(c1, c2, len), x, h / 2, (z0 + z1) / 2, { cast: false });
  };
  const sw = (x, z0, z1) => {
    const len = Math.abs(z1 - z0);
    addBox(scene, L.sidewalk, 0.2, len, pbr('pavement', [L.sidewalk / 2, len / 2], { color: 0xd8d2c6 }), x, 0.1, (z0 + z1) / 2, { cast: false });
  };
  const xl = -L.roadHalf - L.sidewalk / 2;
  const xr = L.roadHalf + L.sidewalk / 2;
  sw(xl, L.roadStartZ, L.junctionZ + L.junctionHalf);
  sw(xl, L.junctionZ - L.junctionHalf, L.roadEndZ);
  sw(xr, L.roadStartZ, L.junctionZ + L.oppJunctionHalf);
  sw(xr, L.junctionZ - L.oppJunctionHalf, L.roadEndZ);
  const R = '#c62828';
  const W = '#f2f2f2';
  curb(-L.roadHalf - 0.15, L.roadStartZ, L.junctionZ + L.junctionHalf, R, W);
  curb(-L.roadHalf - 0.15, L.junctionZ - L.junctionHalf, L.roadEndZ, R, W);
  curb(L.roadHalf + 0.15, L.roadStartZ, L.junctionZ + L.oppJunctionHalf, R, W);
  curb(L.roadHalf + 0.15, L.junctionZ - L.oppJunctionHalf, L.roadEndZ, R, W);
  const med = (z0, z1) => {
    const len = Math.abs(z1 - z0);
    addBox(scene, L.medianHalf * 2 - 0.6, 0.2, len, pbr('concrete', [1, len / 3], { color: 0xa8a59d }), 0, 0.1, (z0 + z1) / 2, { cast: false });
    curb(-L.medianHalf + 0.15, z0, z1, '#1b1b1b', W, 0.3, 0.25);
    curb(L.medianHalf - 0.15, z0, z1, '#1b1b1b', W, 0.3, 0.25);
  };
  med(L.roadStartZ, L.uturnZ[0]);
  med(L.uturnZ[1], L.roadEndZ);
}

function buildElevated(scene) {
  // ทางยกระดับกว้าง (คร่อมเกาะกลางและบางเลน) + คานใต้ทางหลายแนว + เสาหัวค้อน
  const len = L.roadStartZ - L.roadEndZ;
  const midZ = (L.roadStartZ + L.roadEndZ) / 2;
  const deckMat = pbr('concrete', [3, len / 6], { color: 0xd0d0cc });
  const under = pbr('concrete', [1, len / 4], { color: 0xa2a4a4 });
  const deckY = 10.5;
  const deckW = 17;
  const deckX = 1.5;
  addBox(scene, deckW, 0.6, len, deckMat, deckX, deckY + 0.8, midZ);
  addBox(scene, 0.35, 1.1, len, deckMat, deckX - deckW / 2 + 0.17, deckY + 1.6, midZ);
  addBox(scene, 0.35, 1.1, len, deckMat, deckX + deckW / 2 - 0.17, deckY + 1.6, midZ);
  for (let x = deckX - deckW / 2 + 1; x < deckX + deckW / 2 - 0.5; x += 2.1) {
    addBox(scene, 0.5, 1.0, len, under, x, deckY, midZ);
  }
  const pillarMat = pbr('concrete', [1, 3], { color: 0xc6c7c4 });
  const capGeo = new THREE.BoxGeometry(deckW - 2, 1.4, 2.4);
  const colGeo = new THREE.BoxGeometry(1.8, deckY - 0.6, 1.8);
  for (let z = L.roadStartZ - 8; z > L.roadEndZ; z -= 30) {
    if (z < L.stopLineZ + 10 && z > L.uturnZ[1] - 4) continue; // ไม่ให้เสาบังมุมมองช่วงกลับรถ
    const col = new THREE.Mesh(colGeo, pillarMat);
    col.position.set(0, (deckY - 0.6) / 2, z);
    col.castShadow = col.receiveShadow = true;
    scene.add(col);
    const cap = new THREE.Mesh(capGeo, pillarMat);
    cap.position.set(deckX, deckY - 1.1, z);
    cap.castShadow = true;
    scene.add(cap);
  }
}

function buildShophouses(scene) {
  const facades = Array.from({ length: 10 }, (_, i) => shophouseFacade(4 + (i % 3 === 0 ? 1 : 0)));
  const sideMat = pbr('plaster', [3, 4], { color: 0xc9c1b4 });
  const roofMat = pbr('concrete', [3, 1], { color: 0x8a867e });
  const plasterNormal = pbr('plaster', [1, 4]).normalMap;
  const unitW = 4.2;
  const depth = 14;
  // dir = ทิศที่ตึกถอยห่างจากถนน (-1 ฝั่งซ้าย, +1 ฝั่งขวา)
  const placeRow = (z0, z1, x0, dir) => {
    for (let z = z0; z - unitW > z1; z -= unitW) {
      const tex = pick(facades);
      const h = tex.userData.floors * 3.4 + 0.6;
      const faceMat = std(0xffffff, 0.9, { map: tex, normalMap: plasterNormal, normalScale: new THREE.Vector2(0.6, 0.6) });
      // BoxGeometry: [+x, -x, +y, -y, +z, -z] — หน้าตึกหันเข้าหาถนน
      const mats = dir < 0 ? [faceMat, sideMat, roofMat, roofMat, sideMat, sideMat] : [sideMat, faceMat, roofMat, roofMat, sideMat, sideMat];
      const b = new THREE.Mesh(new THREE.BoxGeometry(depth, h, unitW - 0.05), mats);
      b.position.set(x0 + (dir * depth) / 2, h / 2, z - unitW / 2);
      b.castShadow = b.receiveShadow = true;
      scene.add(b);
      if (rnd() > 0.3) {
        const aw = addBox(scene, 1.6, 0.08, unitW - 0.1, std(pick([0x2e86c1, 0xc0392b, 0x7f8c8d, 0x1e8449, 0xd4ac0d]), 0.7), x0 - dir * 0.8, 3.3, z - unitW / 2);
        aw.rotation.z = dir * 0.18;
      }
    }
  };
  const front = -L.roadHalf - L.sidewalk;
  placeRow(L.roadStartZ, -130, front, -1);
  placeRow(-138, -228, front, -1);
  buildWarehouse(scene, front, -230, L.junctionZ + L.junctionHalf + 1);
  placeRow(L.junctionZ - L.junctionHalf - 2, L.roadEndZ, front, -1);

  const oFront = L.roadHalf + L.sidewalk;
  placeRow(L.roadStartZ, -180, oFront, 1);
  placeRow(-190, L.junctionZ + L.oppJunctionHalf + 16, oFront, 1);
  buildTyreShop(scene, oFront, L.junctionZ + L.oppJunctionHalf + 15, L.junctionZ + L.oppJunctionHalf + 1);
  placeRow(L.junctionZ - L.oppJunctionHalf - 2, L.roadEndZ, oFront, 1);

  // อาคารสูงด้านหลัง
  for (let i = 0; i < 10; i++) {
    const h = 25 + rnd() * 35;
    const tex = canvasTex(64, 128, (g, w, hh) => {
      g.fillStyle = pick(['#dfe4e8', '#cfd5d9', '#e6e1d8']);
      g.fillRect(0, 0, w, hh);
      g.fillStyle = '#5c7385';
      for (let y = 6; y < hh; y += 9) for (let x = 4; x < w; x += 10) g.fillRect(x, y, 6, 5);
    });
    const side = i % 2 ? 1 : -1;
    const b = addBox(scene, 16, h, 18, std(0xffffff, 0.9, { map: tex }), side * (45 + rnd() * 30), h / 2, -60 - i * 60 - rnd() * 20);
    b.castShadow = false;
  }
}

function buildWarehouse(scene, front, z0, z1) {
  // โกดัง/โชว์รูมหลังคาเหล็ก ด้านหน้าเปิดโล่ง มีลานจอดรถ และป้ายสีแดง "ให้เช่า"
  const len = Math.abs(z0 - z1);
  const zc = (z0 + z1) / 2;
  addBox(scene, 28, 0.08, len, pbr('concrete', [7, len / 4], { color: 0xc4beb2 }), front - 14, 0.04, zc, { cast: false });
  addBox(scene, 20, 8, len - 4, pbr('plaster', [5, 2], { color: 0xe0dcd3 }), front - 26, 4, zc);
  const roof = addBox(scene, 26, 0.3, len, pbr('iron', [6, len / 3], { color: 0xc7ccd0 }), front - 22, 8.6, zc);
  roof.rotation.z = 0.05;
  for (let z = z0 - 2; z > z1 + 1; z -= 7) addBox(scene, 0.4, 8.4, 0.4, std(0x3a3d40, 0.7), front - 9, 4.2, z);
  const banner = canvasTex(256, 64, (g, w, h) => {
    g.fillStyle = '#d32f2f';
    g.fillRect(0, 0, w, h);
    g.fillStyle = '#fff';
    g.font = 'bold 40px Prompt, Sarabun, sans-serif';
    g.textAlign = 'center';
    g.textBaseline = 'middle';
    g.fillText('ให้เช่า', w / 2, h / 2 + 2);
  });
  const bm = std(0xffffff, 0.8, { map: banner, side: THREE.DoubleSide });
  for (const z of [zc + 8, zc - 8]) {
    const b = new THREE.Mesh(new THREE.PlaneGeometry(4, 1), bm);
    b.position.set(front - 9.3, 5.6, z);
    b.rotation.y = Math.PI / 2;
    scene.add(b);
  }
  addBox(scene, 0.06, 1.1, 6, std(0x8a2a2a, 0.6), front - 0.3, 0.75, z1 + 4, { cast: false });
}

function buildTyreShop(scene, front, z0, z1) {
  // อาคารสีเขียว (ร้านยาง) หัวมุมซอย 33 ตรงข้ามจุดกลับรถ
  const len = Math.abs(z0 - z1);
  const zc = (z0 + z1) / 2;
  const tex = canvasTex(256, 128, (g, w, h) => {
    g.fillStyle = '#2e9e4a';
    g.fillRect(0, 0, w, h);
    g.fillStyle = '#1f7a37';
    g.fillRect(0, h * 0.55, w, h * 0.45);
    g.fillStyle = '#fff';
    g.font = 'bold 34px Prompt, Sarabun, sans-serif';
    g.textAlign = 'center';
    g.fillText('ยางรถยนต์', w / 2, h * 0.38);
    g.fillStyle = '#163d22';
    for (let i = 0; i < 5; i++) g.fillRect(12 + i * 48, h * 0.62, 38, h * 0.36);
  });
  const face = std(0xffffff, 0.8, { map: tex });
  const side = std(0x2e9e4a, 0.8);
  const b = new THREE.Mesh(new THREE.BoxGeometry(12, 8, len), [side, face, std(0x777777), std(0x777777), side, side]);
  b.position.set(front + 10, 4, zc);
  b.castShadow = b.receiveShadow = true;
  scene.add(b);
  addBox(scene, 4, 0.08, len, std(0xbab4a8, 0.95), front + 2, 0.04, zc, { cast: false });
}

function buildPolesAndWires(scene) {
  // เสาไฟฟ้าคอนกรีตริมทางเท้า + สายไฟหลายเส้นห้อยตกท้องช้าง
  const poleMat = std(0xb5b1a8, 0.9);
  const armMat = std(0x6d6a64, 0.8);
  const wireMat = new THREE.LineBasicMaterial({ color: 0x1a1a1a, transparent: true, opacity: 0.75 });
  const poleGeo = new THREE.CylinderGeometry(0.14, 0.2, 10, 8);
  const makeSide = (x, dir) => {
    const tops = [];
    for (let z = L.roadStartZ - 4; z > L.roadEndZ; z -= 26) {
      if (Math.abs(z - L.junctionZ) < 9) continue;
      const p = new THREE.Mesh(poleGeo, poleMat);
      p.position.set(x, 5, z);
      p.castShadow = true;
      scene.add(p);
      for (const y of [8.6, 9.4]) addBox(scene, 1.8, 0.12, 0.12, armMat, x - dir * 0.3, y, z, { receive: false });
      if (rnd() > 0.6) addBox(scene, 0.7, 1.1, 0.6, std(0x8d8f8a, 0.6), x - dir * 0.6, 7.6, z);
      tops.push(z);
    }
    for (let i = 0; i < tops.length - 1; i++) {
      for (let k = 0; k < 7; k++) {
        const y = 7.2 + k * 0.32 + (k > 4 ? 0.8 : 0);
        const ox = x - dir * (-0.7 + (k % 4) * 0.45);
        const sag = 0.5 + (k % 3) * 0.25;
        const pts = [];
        for (let t = 0; t <= 8; t++) {
          const u = t / 8;
          pts.push(new THREE.Vector3(ox, y - sag * 4 * u * (1 - u), tops[i] + (tops[i + 1] - tops[i]) * u));
        }
        scene.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts), wireMat));
      }
    }
  };
  makeSide(-L.roadHalf - 0.9, -1);
  makeSide(L.roadHalf + 0.9, 1);
}

function makeSignalHead() {
  const g = new THREE.Group();
  const housing = std(0x1b1b1b, 0.6);
  g.add(new THREE.Mesh(new THREE.BoxGeometry(0.45, 1.35, 0.32), housing));
  const lamps = {};
  [['red', 0xff2020, 0.42], ['yellow', 0xffc400, 0], ['green', 0x20e060, -0.42]].forEach(([k, c, y]) => {
    const m = new THREE.Mesh(new THREE.CircleGeometry(0.15, 18), new THREE.MeshBasicMaterial({ color: 0x2a2a2a }));
    m.position.set(0, y, 0.17);
    m.userData.on = c;
    g.add(m);
    lamps[k] = m;
  });
  const cd = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.4, 0.2), housing);
  cd.position.set(0.55, 0.42, 0);
  g.add(cd);
  g.userData.set = (state) => {
    for (const [k, m] of Object.entries(lamps)) m.material.color.setHex(k === state ? m.userData.on : 0x2a2a2a);
  };
  g.userData.set('red');
  return g;
}

function makeSignalPole(arm, facing = 0) {
  // เสาไฟจราจรแบบมีแขนยื่นข้ามเลน (ไฟหันไปทาง +z หาผู้ขับที่วิ่งมาทาง -z)
  const g = new THREE.Group();
  const mat = std(0x6f7377, 0.6, { metalness: 0.4 });
  const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.16, 6.2, 10), mat);
  pole.position.y = 3.1;
  pole.castShadow = true;
  g.add(pole);
  const heads = [];
  if (arm !== 0) {
    const a = new THREE.Mesh(new THREE.BoxGeometry(Math.abs(arm), 0.14, 0.14), mat);
    a.position.set(arm / 2, 5.9, 0);
    g.add(a);
    const h = makeSignalHead();
    h.position.set(arm * 0.85, 5.1, 0);
    g.add(h);
    heads.push(h);
  }
  const h2 = makeSignalHead();
  h2.position.set(0, 3.6, 0.2);
  g.add(h2);
  heads.push(h2);
  g.rotation.y = facing;
  g.userData.set = (s) => heads.forEach((h) => h.userData.set(s));
  return g;
}

function makePoliceBox() {
  // ป้อมตำรวจใต้ทางยกระดับ: ตัวป้อมสีขาว แถบสีน้ำเงิน กระจกรอบด้าน
  const g = new THREE.Group();
  const white = std(0xf4f5f7, 0.7);
  const blue = std(0x1f4e9c, 0.6);
  const glass = new THREE.MeshStandardMaterial({ color: 0x2b4256, metalness: 0.5, roughness: 0.1 });
  const add = (w, h, d, m, x, y, z) => {
    const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m);
    b.position.set(x, y, z);
    b.castShadow = b.receiveShadow = true;
    g.add(b);
  };
  add(2.6, 1.0, 3.6, white, 0, 0.5, 0);
  add(2.5, 1.1, 3.5, glass, 0, 1.55, 0);
  add(2.7, 0.35, 3.7, blue, 0, 2.28, 0);
  add(3.0, 0.2, 4.0, white, 0, 2.55, 0);
  for (const [x, z] of [[1.25, 1.75], [-1.25, 1.75], [1.25, -1.75], [-1.25, -1.75]]) add(0.12, 1.1, 0.12, white, x, 1.55, z);
  const lamp = new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.15, 0.3, 12), new THREE.MeshStandardMaterial({ color: 0xff2a2a, emissive: 0x660000 }));
  lamp.position.y = 2.8;
  g.add(lamp);
  return g;
}

function buildBillboards(scene) {
  const tex = canvasTex(256, 128, (g, w, h) => {
    const gr = g.createLinearGradient(0, 0, w, h);
    gr.addColorStop(0, '#2c6fbb');
    gr.addColorStop(1, '#7cc4f0');
    g.fillStyle = gr;
    g.fillRect(0, 0, w, h);
    g.fillStyle = '#ffffff';
    g.beginPath();
    g.arc(70, 64, 38, 0, Math.PI * 2);
    g.fill();
    g.fillRect(130, 40, 100, 14);
    g.fillRect(130, 64, 80, 10);
  });
  for (const z of [-60, -205]) {
    const x = -L.roadHalf - L.sidewalk - 3;
    addBox(scene, 0.3, 4, 8, std(0x555555, 0.6), x, 21, z);
    const panel = new THREE.Mesh(new THREE.PlaneGeometry(8, 4), std(0xffffff, 0.7, { map: tex }));
    panel.position.set(x + 0.2, 21, z);
    panel.rotation.y = Math.PI / 2;
    scene.add(panel);
    addBox(scene, 0.3, 4, 0.3, std(0x555555, 0.6), x, 17.5, z);
  }
}

function buildTrees(scene) {
  const trunk = std(0x6b4f2a, 0.9);
  const leaf = std(0x4f8a3c, 0.9, { flatShading: true });
  const add = (x, z, s) => {
    const t = new THREE.Mesh(new THREE.CylinderGeometry(0.15 * s, 0.2 * s, 2.5 * s, 7), trunk);
    t.position.set(x, 1.25 * s, z);
    t.castShadow = true;
    scene.add(t);
    for (let i = 0; i < 3; i++) {
      const c = new THREE.Mesh(new THREE.IcosahedronGeometry(1.1 * s, 1), leaf);
      c.position.set(x + (rnd() - 0.5) * s, (2.8 + rnd() * 0.8) * s, z + (rnd() - 0.5) * s);
      c.castShadow = true;
      scene.add(c);
    }
  };
  for (let z = L.roadStartZ - 12; z > L.roadEndZ; z -= 47) {
    if (Math.abs(z - L.junctionZ) < 14) continue;
    add(L.roadHalf + 2.6, z, 0.9 + rnd() * 0.3);
  }
}

export function buildWorld(scene) {
  seed = 7;
  buildSky(scene);
  const sun = buildLights(scene);
  buildRoad(scene);
  buildCurbsAndSidewalks(scene);
  buildElevated(scene);
  buildShophouses(scene);
  buildPolesAndWires(scene);
  buildBillboards(scene);
  buildTrees(scene);

  const sigLeft = makeSignalPole(5.5);
  sigLeft.position.set(-L.roadHalf - 0.8, 0.2, L.stopLineZ - 1);
  scene.add(sigLeft);
  const sigFar = makeSignalPole(-5);
  sigFar.position.set(-L.medianHalf + 0.3, 0.25, L.junctionZ - L.oppJunctionHalf - 3);
  scene.add(sigFar);
  const sigOpp = makeSignalPole(5.5, Math.PI); // หมุน 180° แขนจึงยื่นไปทาง -x (เหนือเลนฝั่งตรงข้าม)
  sigOpp.position.set(L.roadHalf + 0.8, 0.2, L.junctionZ - L.oppJunctionHalf - 2.5);
  scene.add(sigOpp);

  const police = makePoliceBox();
  police.position.set(0, 0.2, L.uturnZ[1] - 4.5);
  scene.add(police);

  return {
    sun,
    setOurLight(state) {
      sigLeft.userData.set(state);
      sigFar.userData.set(state);
    },
    setOppositeLight(state) {
      sigOpp.userData.set(state);
    },
    /** ให้ shadow map ตามผู้เล่น (ครอบคลุมเฉพาะรอบตัว) */
    followShadow(x, z) {
      sun.position.set(x - 40, 70, z + 25);
      sun.target.position.set(x, 0, z - 10);
    }
  };
}

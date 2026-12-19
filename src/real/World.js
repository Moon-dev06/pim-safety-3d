import * as THREE from 'three';
import { horizonColor, makeGlow } from './look.js';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js';

// ฉากจริง แยกแจ้งวัฒนะ-ปากเกร็ด 32/33 (หน้าร้านยาง ช่องกลับรถใต้ทางยกระดับ)
// สร้างใน Blender แล้วอบแสงลงภาพ (lightmap) -> ในเกมใช้วัสดุแบบไม่คำนวณแสง ภาพจึงเหมือนภาพเรนเดอร์
// พิกัด Blender (X ขวา, Y ไปข้างหน้า, Z บน) -> three (x = X, y = Z, z = -Y)
export const bl = (X, Y, Z = 0) => new THREE.Vector3(X, Z, -Y);

const BASE = './level1/';

function loader() {
  const l = new GLTFLoader();
  l.setMeshoptDecoder(MeshoptDecoder);
  return l;
}

export async function loadWorld(renderer, scene, onProgress = () => {}) {
  const manifest = await (await fetch(BASE + 'manifest.json')).json();
  const gl = loader();
  let done = 0;
  // รถ/สกู๊ตเตอร์ใช้โมเดลชุดเดียวกับในเกม (มีวัสดุที่ตั้งไว้แล้ว) -> ส่งให้เกมวางเอง
  const SPECIAL = /^(city|dmax|hiace|dio)\.glb$/;
  const special = (manifest.props || []).filter((p) => SPECIAL.test(p.file));
  const files = [...new Set((manifest.props || []).filter((p) => !SPECIAL.test(p.file)).map((p) => p.file))];
  const total = 2 + files.length;
  const tick = () => onProgress(++done / total);

  // ท้องฟ้า (ภาพ HDR เดียวกับที่ใช้เรนเดอร์)
  // ภาพท้องฟ้า (แปลงจาก HDR ที่ใช้เรนเดอร์ เป็น JPG ผ่านโทน AgX แล้ว)
  const sky = new THREE.TextureLoader().loadAsync(BASE + 'sky_2k.jpg').then((t) => {
    t.mapping = THREE.EquirectangularReflectionMapping;
    t.colorSpace = THREE.SRGBColorSpace;
    // ภาพผ่านโทนแมปแล้ว จึงวาดเป็นทรงกลมแบบไม่ผ่านโทนแมปซ้ำ
    const dome = new THREE.Mesh(new THREE.SphereGeometry(850, 48, 24), new THREE.MeshBasicMaterial({ map: t, side: THREE.BackSide, toneMapped: false, depthWrite: false, fog: false }));
    dome.rotation.y = THREE.MathUtils.degToRad(manifest.sky_rot_deg ?? 110);
    dome.renderOrder = -1;
    // ทรงกลมฟ้าตามกล้องในเฟรมเดียวกัน (อัปเดต matrixWorld ก่อนวาด) และย่อให้อยู่ในระยะ far ของกล้องนั้นเสมอ
    // (กล้องกระจกมองหลัง far 300) ไม่งั้นด้านไกลของทรงกลมถูกตัดเป็นวงกลมดำที่ปลายถนน
    dome.frustumCulled = false;
    dome.onBeforeRender = (r, s2, cam) => {
      dome.position.setFromMatrixPosition(cam.matrixWorld);
      dome.scale.setScalar(Math.min(1, (cam.far * 0.8) / 850));
      dome.updateMatrixWorld();
    };
    scene.add(dome);
    scene.backgroundRotation = new THREE.Euler(0, dome.rotation.y, 0);
    const pm = new THREE.PMREMGenerator(renderer);
    scene.environment = pm.fromEquirectangular(t).texture;
    scene.environmentRotation = scene.backgroundRotation;
    scene.environmentIntensity = 0.8; // ตัวถัง/กระจกรถสะท้อนฟ้าชัดขึ้น (เดิม 0.55 ดูแบน)
    // หมอกสีขอบฟ้า: ขอบฉากไกลกลืนกับท้องฟ้า มีมิติความลึก (~15% ที่ 150 ม., ~45% ที่ 350 ม.)
    scene.fog = new THREE.FogExp2(horizonColor(t), 0.003); // 0.0022 แทบมองไม่เห็น (tester03 r5)
    tick();
  });

  // ฉากอบแสง
  const level = gl.loadAsync(BASE + 'level.glb').then((g) => {
    g.scene.traverse((o) => {
      if (!o.isMesh) return;
      const src = o.material;
      if (src && /^BAKED_/.test(src.name || '')) {
        const map = src.map;
        if (map) { map.colorSpace = THREE.SRGBColorSpace; map.anisotropy = renderer.capabilities.getMaxAnisotropy(); }
        o.material = new THREE.MeshBasicMaterial({ map, toneMapped: false });
        o.material.name = src.name;
        // ส่งภาพเข้า GPU แล้วคืนหน่วยความจำฝั่ง CPU (ภาพอบแสงมีหลายสิบภาพ มือถือแรมน้อย)
        if (map) map.onUpdate = () => { const im = map.image; if (im && im.close) im.close(); };
      } else if (src && /^SIGN_/.test(src.name || '')) {
        // แผ่นป้ายภาพ (ไม่ได้อบแสง เพื่อให้ตัวหนังสือคมชัด): แสดงภาพตรงๆ ลดความสว่างให้เข้ากับผนังที่อบแสง
        const map = src.map;
        if (map) { map.colorSpace = THREE.SRGBColorSpace; map.anisotropy = renderer.capabilities.getMaxAnisotropy(); }
        o.material = new THREE.MeshBasicMaterial({ map, color: 0xd2d2d2, toneMapped: false, side: THREE.DoubleSide });
        o.material.name = src.name;
      }
      o.matrixAutoUpdate = false;
      o.updateMatrix();
    });
    scene.add(g.scene);
    tick();
    return g.scene;
  });

  // ของประกอบฉาก (ต้นไม้ แผงกั้น รถจอด) โหลดไฟล์ละครั้ง แล้ววางซ้ำตามตำแหน่งจาก Blender
  const tmpl = {};
  const props = Promise.all(
    files.map(async (f) => {
      try {
        const g = await gl.loadAsync(BASE + 'props/' + f);
        tmpl[f] = g.scene;
      } catch (e) {
        console.warn('[world] โหลดไม่สำเร็จ', f, e);
      }
      tick();
    })
  ).then(() => {
    const grp = new THREE.Group();
    grp.name = 'props';
    for (const p of manifest.props || []) {
      if (SPECIAL.test(p.file)) continue;
      const t = tmpl[p.file];
      if (!t) continue;
      const o = t.clone(true);
      // Blender: quat (w,x,y,z) ในระบบ Z-up -> แปลงเป็น Y-up
      const q = new THREE.Quaternion(p.quat[1], p.quat[3], -p.quat[2], p.quat[0]);
      const holder = new THREE.Group();
      holder.position.copy(bl(p.pos[0], p.pos[1], p.pos[2]));
      holder.quaternion.copy(q);
      holder.scale.setScalar(p.scale);
      // ไฟล์ glb ต้นฉบับเป็น Y-up อยู่แล้ว แต่ตอนนำเข้า Blender ถูกหมุนเป็น Z-up (+90° รอบ X) จึงหมุนกลับ
      o.rotation.x = 0;
      holder.add(o);
      if (p.hide && p.hide.length) {
        // ชื่อชิ้นอาจถูกเปลี่ยนตอนบีบอัด -> เทียบทั้งชื่อชิ้นและชื่อกลุ่มแม่ (เช่น Ground_Material_0 อยู่ใต้กลุ่ม Ground)
        const match = (n) => !!n && p.hide.some((h) => n.startsWith(h) || h.startsWith(n + '_'));
        o.traverse((c) => { if (c.isMesh && (match(c.name) || match(c.parent && c.parent.name))) c.visible = false; });
      }
      o.traverse((c) => {
        if (c.isMesh) {
          c.castShadow = false;
          c.receiveShadow = false;
          // ต้นไม้ env_tree44 (ต้นสนหัวโล้น) มีมอสกับเถาห้อยเป็นเส้นเทาขาว ต้นไม้ริมถนนจริงไม่มี -> ซ่อน
          if (c.material && /mousse|^Vine01/i.test(c.material.name || '')) c.visible = false;
          if (c.material && c.material.transparent && c.material.alphaTest === 0) c.material.alphaTest = 0.55; // 0.4 ทำให้ขอบใบไม้เป็นเส้นขาว
        }
      });
      grp.add(holder);
    }
    scene.add(grp);
    return grp;
  });

  // ไฟเปล่งแสง (โอห์มเลือกตัวเลือก C, 10 ธ.ค.) — จุดไฟจาก manifest.lights (dev02 r7, v11c)
  // ฉากเป็นแดดบ่าย: โคมไฟถนนกลางวันปิดอยู่จริง จึงไม่ใส่แสงเรือง (ตัวโคมยังอยู่ในฉาก)
  // หลอดหน้าร้าน/ไฟป้าย/ป้อม/สถานี เปิดกลางวันได้ -> แสงเรืองแบบนุ่ม ความแรงต่ำ
  const GLOW_BY_TYPE = { shop_tube: [0.55, 0.9], sign_light: [0.5, 0.8], booth: [0.3, 0.6] }; // t03r6: station ตัดออก (พื้นสะพานบัง มองไม่เห็นจากเส้นทาง ลดภาระมือถือ) // [ความทึบ, คูณขนาด]
  if (Array.isArray(manifest.lights) && manifest.lights.length) {
    const lg = new THREE.Group();
    lg.name = 'light_glows';
    for (const L of manifest.lights) {
      const cfg = GLOW_BY_TYPE[L.type];
      if (!cfg) continue;
      const s = makeGlow(new THREE.Color(L.color || '#fff2d8'), (L.size || 1) * cfg[1]);
      s.material.opacity = cfg[0];
      // ขยับออกจากผนังตามทิศที่หลอดหัน 5 ซม. กันสไปรต์จมในผนัง
      const n = L.n ? bl(L.n[0], L.n[1], L.n[2]) : new THREE.Vector3();
      s.position.copy(bl(L.x, L.y, L.z)).addScaledVector(n, 0.05);
      lg.add(s);
    }
    scene.add(lg);
  }

  // แสงสำหรับวัตถุที่เคลื่อนที่ (รถ ผู้เล่น) ให้เข้ากับแดดที่อบไว้
  const sunDir = manifest.sun ? bl(manifest.sun[0], manifest.sun[1], manifest.sun[2]).normalize() : new THREE.Vector3(-0.5, -0.8, 0.2);
  const sun = new THREE.DirectionalLight(0xffdbb3, 2.7); // แดดบ่ายอุ่น ให้ตรงกับฉากอบ v10 (สีแดด 1.0,0.86,0.70)
  sun.position.copy(sunDir.clone().multiplyScalar(-60));
  sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  const sc = sun.shadow.camera;
  sc.left = -28; sc.right = 28; sc.top = 28; sc.bottom = -28; sc.near = 1; sc.far = 140;
  sun.shadow.bias = -0.0006;
  scene.add(sun, sun.target);
  scene.add(new THREE.HemisphereLight(0xcfe3ff, 0x6d6a63, 0.9));

  // พื้นรับเงา (โปร่งใส) ให้รถมีเงาบนถนนที่อบแสงไว้
  const shadowFloor = new THREE.Mesh(new THREE.PlaneGeometry(80, 80), new THREE.ShadowMaterial({ opacity: 0.32 }));
  shadowFloor.rotation.x = -Math.PI / 2;
  shadowFloor.position.y = 0.012;
  shadowFloor.receiveShadow = true;
  scene.add(shadowFloor);

  await Promise.all([sky, level, props]);
  return {
    manifest,
    special,
    sun,
    /** ให้เงาตามผู้เล่น */
    follow(p) {
      sun.target.position.copy(p);
      sun.position.copy(p).addScaledVector(sunDir, -60);
      shadowFloor.position.x = p.x;
      shadowFloor.position.z = p.z;
    }
  };
}

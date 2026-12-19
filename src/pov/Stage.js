import * as THREE from 'three';
import { pbr } from '../world/pbr.js';

/**
 * ฉากมุมคนขี่ (POV) บนภาพถ่ายจริง
 * - ภาพจาก Storyboard วางเป็นแผ่นใหญ่ (plate) ข้างหน้ากล้องในโลก 3D
 * - กล้องตั้งให้เส้นขอบฟ้าของโลก 3D ตรงกับเส้นขอบฟ้าในภาพ รถ 3D จึงวางบนถนนในภาพได้
 * - ขับไปข้างหน้า = กล้องเข้าใกล้แผ่นภาพ (ภาพขยายขึ้นเอง) / เปลี่ยนเลน = เลื่อนกล้องซ้ายขวา
 * - ตัวรถผู้เล่น (สกู๊ตเตอร์ + มือ) ผูกกับกล้อง
 *
 * พิกัด: ผู้เล่นมองไปทาง -z, พื้นถนน y = 0, หน่วยเมตร
 */
export class PovStage {
  constructor(scene) {
    this.scene = scene;
    this.bike = new THREE.Group(); // ตำแหน่งรถผู้เล่นบนพื้น (ไม่เอียงตามกล้อง)
    this.lean = new THREE.Group(); // เอียงตอนเลี้ยว
    this.bike.add(this.lean);
    this.camera = new THREE.PerspectiveCamera(50, 16 / 9, 0.05, 800);
    this.camera.rotation.order = 'YXZ';
    this.bike.userData.tilt = this.lean; // ใช้กับ ScriptedAnim (ล้ม/เฉี่ยว)
    this.bike.userData.fallRoll = -0.42;
    this.bike.userData.fallDrop = 0.55;
    this.lean.add(this.camera);
    scene.add(this.bike);

    this.plateGroup = new THREE.Group();
    scene.add(this.plateGroup);
    this.plate = null;
    this.calib = null;

    // พื้นรับเงา (มองไม่เห็นพื้น เห็นแต่เงาของรถ 3D บนภาพ)
    this.ground = new THREE.Mesh(
      new THREE.PlaneGeometry(400, 400),
      new THREE.ShadowMaterial({ opacity: 0.38 })
    );
    this.ground.rotation.x = -Math.PI / 2;
    this.ground.receiveShadow = true;
    this.ground.renderOrder = 1;
    scene.add(this.ground);
    this.screenAspect = 16 / 9;

    // ตัวรถผู้เล่น (แฮนด์ + มือ) วาดแยกอีกรอบด้วยกล้องของตัวเอง แบบ "view model" ของเกม FPS
    // ทำให้แฮนด์อยู่ตำแหน่งเดียวกับใน Storyboard เสมอ ไม่ขึ้นกับมุมของภาพถ่าย
    this.rigScene = new THREE.Scene();
    this.rigCam = new THREE.PerspectiveCamera(62, 16 / 9, 0.02, 20);
    this.rig = new THREE.Group();
    this.rigScene.add(this.rig);
    this.rigScene.add(new THREE.HemisphereLight(0xeef3fb, 0x6b6458, 1.1));
    const key = new THREE.DirectionalLight(0xfff1dc, 2.0);
    key.position.set(-1.5, 3, 1.2);
    this.rigScene.add(key);
    this.setRigView({});
  }

  /** มุมกล้องของ view model: eyeH ความสูงตา, eyeZ ระยะตาจากกลางรถ, pitch ก้มกี่องศา, fov */
  setRigView({ eyeH = 1.38, eyeZ = 0.42, pitch = -17, fov = 66 }) {
    this.rigCam.position.set(0, eyeH, eyeZ);
    this.rigCam.rotation.set(THREE.MathUtils.degToRad(pitch), 0, 0);
    this.rigCam.fov = fov;
    this.rigCam.updateProjectionMatrix();
  }

  /** ให้แผ่นภาพเลื่อนตามรถ (ใช้ช่วงขับทางตรง: ฉากไกลไม่ขยับ) */
  followPlate(fx = 1, fz = 1) {
    this.plateGroup.position.set(this.bike.position.x * fx, 0, this.bike.position.z * fz);
  }

  /** หันกล้อง: หันตามรถบางส่วน (กันหันจนพ้นภาพ) + ส่ายเล็กน้อยตอนชน */
  updateCamera(shake = 0, t = 0) {
    const heading = this.bike.rotation.y;
    // มองไปทางเดียวกับรถได้ไม่เกิน ~26° (เกินกว่านั้นจะพ้นภาพถ่าย)
    const look = THREE.MathUtils.clamp(heading * 0.35, -0.45, 0.45);
    this.camera.rotation.y = -heading + look + Math.sin(t * 47) * shake * 0.02;
    this.camera.rotation.x = this.pitch + Math.sin(t * 61) * shake * 0.02;
    this.camera.position.y = this.calib.eyeH + Math.sin(t * 9) * 0.004;
  }

  render(renderer) {
    renderer.autoClear = false;
    renderer.clear();
    renderer.render(this.scene, this.camera);
    renderer.clearDepth();
    // แฮนด์ส่ายตามการเอียง/เลี้ยวของรถ
    this.rig.rotation.z = this.lean.rotation.z * 0.6;
    this.rig.rotation.y = this.steer || 0;
    renderer.render(this.rigScene, this.rigCam);
  }

  /**
   * ใส่ภาพฉาก
   * calib: { hfov: องศาแนวนอนของภาพ, horizon: ตำแหน่งขอบฟ้า (สัดส่วนจากด้านบน 0..1), eyeH: ความสูงตา (ม.), dist: ระยะวางแผ่นภาพ (ม.) }
   */
  setPlate(texture, calib) {
    this.calib = { hfov: 90, horizon: 0.455, eyeH: 1.38, dist: 90, cut: 0.7, fade: 0.06, road: 0xb9bdc0, lanes: [], ...calib };
    const c = this.calib;
    const img = texture.image;
    this.imgAspect = img.width / img.height;
    const w = 2 * c.dist * Math.tan(THREE.MathUtils.degToRad(c.hfov / 2));
    const h = w / this.imgAspect;
    this.plateW = w;
    this.plateH = h;
    texture.colorSpace = THREE.SRGBColorSpace;
    const mat = new THREE.MeshBasicMaterial({ map: texture, alphaMap: fadeMap(c.cut, c.fade), transparent: true, depthWrite: false, toneMapped: false, fog: false });
    if (this.plate) {
      this.plate.geometry.dispose();
      this.plate.material.dispose();
      this.plateGroup.remove(this.plate);
    }
    // แผ่นภาพกว้างกว่าภาพจริง (ส่วนเกินสะท้อนกลับแบบกระจก) กันขอบดำตอนหันกล้อง/เลี้ยว
    const EXT = 2.4;
    const EXT_V = 1.8;
    const geo = new THREE.PlaneGeometry(w * EXT, h * EXT_V);
    const uv = geo.attributes.uv;
    for (let i = 0; i < uv.count; i++) {
      uv.setX(i, (uv.getX(i) - 0.5) * EXT + 0.5);
      uv.setY(i, (uv.getY(i) - 0.5) * EXT_V + 0.5);
    }
    texture.wrapS = THREE.MirroredRepeatWrapping;
    texture.wrapT = THREE.MirroredRepeatWrapping;
    texture.needsUpdate = true;
    this.plate = new THREE.Mesh(geo, mat);
    this.plate.renderOrder = -10;
    // ก้มกล้องลงให้ขอบฟ้าจริงตรงกับขอบฟ้าในภาพ
    this.pitch = -Math.atan(((0.5 - c.horizon) * h) / c.dist);
    this.camera.rotation.set(this.pitch, 0, 0, 'YXZ');
    // แผ่นภาพตั้งฉากกับแนวสายตาของกล้องที่จุดเริ่ม (บ้านตา = (0, eyeH, 0))
    const dir = new THREE.Vector3(0, Math.sin(this.pitch), -Math.cos(this.pitch));
    this.plate.position.set(0, c.eyeH, 0).addScaledVector(dir, c.dist);
    this.plate.rotation.set(this.pitch, 0, 0);
    this.plateGroup.add(this.plate);
    this.camera.position.set(0, c.eyeH, 0);
    this.buildNearGround();
    this.resize(this.screenAspect);
  }

  /**
   * พื้นถนนใกล้ตัว (ส่วนล่างของภาพถ่ายมีแฮนด์รถติดมา จึงตัดทิ้งแล้วใช้พื้น 3D แทน)
   * พื้นนี้เลื่อนตามรถ และเลื่อนลายพื้นตามระยะที่ขับ ทำให้รู้สึกว่ารถวิ่งจริง
   */
  buildNearGround() {
    const c = this.calib;
    const img = this.plate.material.map.image;
    const seam = this.imageToGround(img.width / 2, img.height * (c.cut - c.fade * 0.5));
    const far = seam ? -seam.z + 1.5 : 12;
    this.seamDist = far;
    if (this.near) {
      this.bike.remove(this.near);
      this.near.geometry.dispose();
    }
    const len = far + 4;
    const mat = pbr('concrete', [7, len / 4], { color: c.road, roughness: 0.95, normalScale: 0.35 });
    mat.alphaMap = fadeMap(0.0, 0.0, true, 2.5 / len);
    mat.transparent = true;
    mat.depthWrite = false;
    this.nearMat = mat;
    this.near = new THREE.Mesh(new THREE.PlaneGeometry(28, len), mat);
    this.near.rotation.x = -Math.PI / 2;
    this.near.position.set(0, 0.002, 4 - len / 2);
    this.near.receiveShadow = true;
    this.near.renderOrder = -5;
    this.bike.add(this.near);
    // เส้นแบ่งเลน (ตำแหน่งวัดจากภาพ)
    if (this.laneGroup) this.scene.remove(this.laneGroup);
    this.laneGroup = new THREE.Group();
    const dashMat = new THREE.MeshStandardMaterial({ color: 0xf2f2ee, roughness: 0.6, transparent: true, depthWrite: false });
    this.dashMat = dashMat;
    for (const x of c.lanes) {
      for (let k = 0; k < 8; k++) {
        const d = new THREE.Mesh(new THREE.PlaneGeometry(0.15, 3), dashMat);
        d.rotation.x = -Math.PI / 2;
        d.position.set(x, 0.004, 2 - k * 9);
        d.renderOrder = -4;
        this.laneGroup.add(d);
      }
    }
    this.scene.add(this.laneGroup);
  }

  /** เรียกทุกเฟรมหลังขยับรถ: เลื่อนลายพื้นและเส้นเลนให้วนต่อเนื่อง */
  updateGround() {
    if (!this.near) return;
    const z = this.bike.position.z;
    for (const m of ['map', 'normalMap', 'roughnessMap']) {
      const t = this.nearMat[m];
      if (t) t.offset.y = -z / 4;
    }
    if (this.laneGroup) {
      for (const d of this.laneGroup.children) {
        const rel = d.position.z - z;
        if (rel > 3) d.position.z -= 72;
        if (rel < -69) d.position.z += 72;
      }
      // เส้นเลนจางหายตรงรอยต่อกับภาพ
    }
  }

  /** ภาพเต็มจอแบบ cover */
  resize(aspect) {
    this.screenAspect = aspect;
    this.camera.aspect = aspect;
    this.rigCam.aspect = aspect;
    this.rigCam.updateProjectionMatrix();
    if (this.calib) {
      const d = this.calib.dist;
      const halfH = aspect >= this.imgAspect ? this.plateW / aspect / 2 : this.plateH / 2;
      this.camera.fov = THREE.MathUtils.radToDeg(2 * Math.atan(halfH / d));
    }
    this.camera.updateProjectionMatrix();
  }

  /** แปลงพิกัดภาพ (px ของภาพ Storyboard) → จุดบนพื้นถนนในโลก 3D (ตอนกล้องอยู่จุดเริ่ม) */
  imageToGround(px, py) {
    const c = this.calib;
    const img = this.plate.material.map.image;
    const u = px / img.width - 0.5;
    const v = 0.5 - py / img.height;
    // จุดบนแผ่นภาพ (พิกัดโลก)
    const p = new THREE.Vector3(u * this.plateW, v * this.plateH, 0).applyEuler(this.plate.rotation).add(this.plate.position);
    const eye = new THREE.Vector3(0, c.eyeH, 0);
    const ray = p.sub(eye);
    if (ray.y >= 0) return null;
    const t = -eye.y / ray.y;
    return eye.addScaledVector(ray, t);
  }
}

/** alphaMap ไล่ระดับแนวตั้ง: ภาพทึบจนถึง cut แล้วค่อยๆ จางใน fade (สัดส่วนความสูง)
 * farFade=true: ใช้กับพื้น (ทึบด้านใกล้ จางที่ขอบไกล) */
function fadeMap(cut, fade, farFade = false, farLen = 0.1) {
  const cv = document.createElement('canvas');
  cv.width = 4;
  cv.height = 256;
  const g = cv.getContext('2d');
  const gr = g.createLinearGradient(0, 0, 0, 256);
  if (farFade) {
    // แกน v ของ PlaneGeometry: ด้านบนของ canvas = ขอบไกล
    gr.addColorStop(0, '#000');
    gr.addColorStop(Math.min(1, farLen), '#fff');
    gr.addColorStop(1, '#fff');
  } else {
    gr.addColorStop(0, '#fff');
    gr.addColorStop(Math.max(0, cut - fade), '#fff');
    gr.addColorStop(cut, '#000');
    gr.addColorStop(1, '#000');
  }
  g.fillStyle = gr;
  g.fillRect(0, 0, 4, 256);
  const t = new THREE.CanvasTexture(cv);
  return t;
}

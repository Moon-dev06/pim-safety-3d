import * as THREE from 'three';
import { HDRLoader } from 'three/examples/jsm/loaders/HDRLoader.js';

// Texture PBR จาก Poly Haven (CC0 — ใช้ได้ฟรี ไม่ต้องใส่เครดิต) แปลงเป็น WebP ให้ไฟล์เล็ก
import asphaltDiff from '../assets/tex/clean_asphalt_diff.webp';
import asphaltNor from '../assets/tex/clean_asphalt_nor.webp';
import asphaltRough from '../assets/tex/clean_asphalt_rough.webp';
import paveDiff from '../assets/tex/concrete_pavement_diff.webp';
import paveNor from '../assets/tex/concrete_pavement_nor.webp';
import paveRough from '../assets/tex/concrete_pavement_rough.webp';
import concDiff from '../assets/tex/concrete_wall_008_diff.webp';
import concNor from '../assets/tex/concrete_wall_008_nor.webp';
import concRough from '../assets/tex/concrete_wall_008_rough.webp';
import plasterDiff from '../assets/tex/painted_plaster_wall_diff.webp';
import plasterNor from '../assets/tex/painted_plaster_wall_nor.webp';
import plasterRough from '../assets/tex/painted_plaster_wall_rough.webp';
import ironDiff from '../assets/tex/corrugated_iron_02_diff.webp';
import ironNor from '../assets/tex/corrugated_iron_02_nor.webp';
import ironRough from '../assets/tex/corrugated_iron_02_rough.webp';
import skyHdr from '../assets/sky_2k.hdr';

const loader = new THREE.TextureLoader();
const SETS = {
  asphalt: [asphaltDiff, asphaltNor, asphaltRough],
  pavement: [paveDiff, paveNor, paveRough],
  concrete: [concDiff, concNor, concRough],
  plaster: [plasterDiff, plasterNor, plasterRough],
  iron: [ironDiff, ironNor, ironRough]
};
const base = {};
for (const [k, [d, n, r]] of Object.entries(SETS)) {
  const t = (url, srgb) => {
    const tex = loader.load(url);
    tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
    tex.anisotropy = 8;
    if (srgb) tex.colorSpace = THREE.SRGBColorSpace;
    return tex;
  };
  base[k] = { map: t(d, true), normalMap: t(n, false), roughnessMap: t(r, false) };
}

/**
 * วัสดุ PBR ที่ทำซ้ำลายตามขนาดจริง
 * kind: asphalt | pavement | concrete | plaster | iron
 * repeat: [u, v] จำนวนครั้งที่ลายซ้ำบนพื้นผิว
 */
export function pbr(kind, repeat = [1, 1], { color = 0xffffff, normalScale = 1, roughness = 1, rotation = 0 } = {}) {
  const src = base[kind];
  const clone = (t) => {
    const c = t.clone();
    c.repeat.set(repeat[0], repeat[1]);
    c.rotation = rotation;
    c.needsUpdate = true;
    return c;
  };
  return new THREE.MeshStandardMaterial({
    color,
    map: clone(src.map),
    normalMap: clone(src.normalMap),
    normalScale: new THREE.Vector2(normalScale, normalScale),
    roughnessMap: clone(src.roughnessMap),
    roughness,
    metalness: kind === 'iron' ? 0.35 : 0
  });
}

/** ท้องฟ้า HDRI (Poly Haven: kloofendal_48d_partly_cloudy_puresky, CC0) ใช้ทั้งพื้นหลังและแสงสะท้อน */
export function loadSky(renderer, scene, onReady) {
  new HDRLoader().load(skyHdr, (tex) => {
    tex.mapping = THREE.EquirectangularReflectionMapping;
    scene.background = tex;
    scene.backgroundIntensity = 0.85;
    const pmrem = new THREE.PMREMGenerator(renderer);
    scene.environment = pmrem.fromEquirectangular(tex).texture;
    scene.environmentIntensity = 0.7;
    pmrem.dispose();
    onReady && onReady();
  });
}

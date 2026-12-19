// โทนภาพรวมของเกม (ทิศทาง A+B ที่โอห์มเลือก 4 ธ.ค.): ฉากเหมือนจริงแต่สีอิ่ม อุ่น มีมิติแบบเกมแข่งรถ
// ทำในขั้นสุดท้ายของทุกวัสดุ (ShaderChunk.opaque_fragment) จึงไม่ต้องเรนเดอร์เพิ่มทั้งจอ — ไม่กินแรงบนมือถือ
import * as THREE from 'three';

export const LOOK = {
  saturation: 1.16, // ความอิ่มสี
  contrast: 1.04, // คอนทราสต์รอบกลางโทน (จุดหมุน 0.25)
  gain: 1.07, // ยกความสว่างรวม ชดเชยคอนทราสต์ ไม่ให้ภาพทึม
  warm: [1.05, 1.01, 0.95], // แสงอุ่นเล็กน้อย (แดดบ่าย)
  shadowTint: [0.99, 1.0, 1.015], // เงาออกฟ้าเย็นนิดเดียว (มากกว่านี้ถนนในเงากลายเป็นสีกรม)
};

let installed = false;
/** ต้องเรียกก่อนคอมไพล์ shader ตัวแรก */
export function installLook() {
  if (installed) return;
  installed = true;
  const L = LOOK, v3 = (a) => `vec3(${a.map((x) => x.toFixed(3)).join(',')})`;
  const grade = `
  {
    vec3 c = max(outgoingLight, vec3(0.0));
    float lum = dot(c, vec3(0.2126, 0.7152, 0.0722));
    c = mix(vec3(lum), c, ${L.saturation.toFixed(3)});
    c *= mix(${v3(L.shadowTint)}, ${v3(L.warm)}, smoothstep(0.05, 0.6, lum));
    c = ((c - 0.25) * ${L.contrast.toFixed(3)} + 0.25) * ${L.gain.toFixed(3)};
    c += 0.014 * (1.0 - smoothstep(0.0, 0.22, lum)); // ยกเงาเข้มเล็กน้อย ให้ถนนในเงายังเห็นรายละเอียด
#ifndef TONE_MAPPING
    // เฉพาะฉากอบแสง (วัสดุไม่ผ่าน tone mapping): ยกโซนมืดมากใต้สะพานให้ใกล้ของจริง (tester02 r6 R-09: มืดกว่าจริง 34–53%)
    c *= mix(1.6, 1.0, smoothstep(0.015, 0.15, lum)); // 1.9 ทำให้เงาสะพานบนถนนจางจนภาพแบน (tester03 r5) — 1.6 ยังผ่าน R-09 ที่ sv_uturn
#endif
    outgoingLight = max(c, vec3(0.0));
  }
`;
  THREE.ShaderChunk.opaque_fragment = grade + THREE.ShaderChunk.opaque_fragment;
}

/** สีขอบฟ้าเฉลี่ยจากภาพท้องฟ้า (ใช้เป็นสีหมอกให้ขอบฉากกลืนกับฟ้า) */
export function horizonColor(tex) {
  try {
    const img = tex.image, w = 256, h = 128;
    const cv = document.createElement('canvas'); cv.width = w; cv.height = h;
    const g = cv.getContext('2d'); g.drawImage(img, 0, 0, w, h);
    const d = g.getImageData(0, Math.floor(h * 0.47), w, 3).data;
    let r = 0, gg = 0, b = 0, n = 0;
    for (let i = 0; i < d.length; i += 4) { r += d[i]; gg += d[i + 1]; b += d[i + 2]; n++; }
    return new THREE.Color().setRGB(r / n / 255, gg / n / 255, b / n / 255, THREE.SRGBColorSpace);
  } catch (e) { return new THREE.Color(0xc8d6e4); }
}

/** แสงเรืองรอบดวงไฟ (สไปรต์บวกแสง) — แทน bloom ที่ต้องเรนเดอร์ทั้งจอ */
let GLOW_TEX = null;
export function makeGlow(color, size = 0.9) {
  if (!GLOW_TEX) {
    const cv = document.createElement('canvas'); cv.width = cv.height = 128;
    const g = cv.getContext('2d'); const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64);
    gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.18, 'rgba(255,255,255,0.75)'); gr.addColorStop(0.45, 'rgba(255,255,255,0.18)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
    g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
    GLOW_TEX = new THREE.CanvasTexture(cv); GLOW_TEX.colorSpace = THREE.SRGBColorSpace;
  }
  const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: GLOW_TEX, color, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, toneMapped: false, fog: false }));
  s.scale.setScalar(size);
  s.renderOrder = 5;
  return s;
}

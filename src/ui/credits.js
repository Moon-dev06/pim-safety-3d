// หน้าเครดิต (dev03 r2) เปิดจากลิงก์เล็ก "เครดิต" มุมล่างขวาของหน้าเริ่มเกม
// ข้อความทั้งหน้านี้ทีมเขียนเอง (ไม่มีใน Storyboard) — [ข้อความที่ทีมเขียนเอง — รอโอห์มยืนยัน]
// ชื่อโมเดล/ผู้สร้าง/สัญญาอนุญาตคัดจากหน้าโมเดลและ src/world/assets.js (CREDITS) — ห้ามเติมข้อมูลที่ไม่ได้ตรวจ
import { esc } from './Hud.js';

const TXT = {
  link: 'เครดิต', // [ข้อความที่ทีมเขียนเอง — รอโอห์มยืนยัน]
  title: 'เครดิต', // [ข้อความที่ทีมเขียนเอง — รอโอห์มยืนยัน]
  models: 'โมเดล 3D', // [ข้อความที่ทีมเขียนเอง — รอโอห์มยืนยัน]
  data: 'ข้อมูลแผนที่ ภาพ และพื้นผิว', // [ข้อความที่ทีมเขียนเอง — รอโอห์มยืนยัน]
  by: 'โดย', // [ข้อความที่ทีมเขียนเอง — รอโอห์มยืนยัน]
  close: 'ปิด'
};

// รถผู้เล่น + คนขี่ (dev03 r2)
const PLAYER = [
  {
    what: '"Vespa / scooter"', by: 'henriid (Sketchfab)',
    lic: 'CC BY-NC 4.0 — ใช้ได้เฉพาะงานที่ไม่ใช่เชิงพาณิชย์ ต้องระบุชื่อผู้สร้าง', // [ข้อความที่ทีมเขียนเอง — รอโอห์มยืนยัน]
    note: 'ดัดแปลง: ลบตัวหนังสือ ตรา และตัวอักษรป้ายทะเบียน ลดขนาดไฟล์' // [ข้อความที่ทีมเขียนเอง — รอโอห์มยืนยัน]
  },
  {
    what: 'Remy', by: 'Mixamo (Adobe)',
    lic: '', note: 'จัดท่านั่งขี่ แต่งสีชุด และใส่หมวกกันน็อกในเกม' // [ข้อความที่ทีมเขียนเอง — รอโอห์มยืนยัน]
  }
];
// โมเดลรถ/คนขี่อื่นที่ยังใช้ในเกม (CC BY 4.0 ตาม LICENSE_NOTE เดิมใน assets.js)
const OTHER_MODELS = [
  { what: 'Honda City 2017', by: 'dewa', url: 'https://sketchfab.com/3d-models/75671276d4da476294202a5dc050a99e' },
  { what: '2020 Isuzu D-max Twin Turbo Tuned', by: 'Ayo850850', url: 'https://sketchfab.com/3d-models/fa65c20c388d4fcabf179c7558606b84' },
  { what: 'Low Poly 2013 Toyota HiAce', by: 'Alvin.Woodly', url: 'https://sketchfab.com/3d-models/f83b4ed4d8534efb81def77b6c1b642d' },
  { what: 'honda-smart-dio-z4-2006', by: 'PhotoCanon', url: 'https://sketchfab.com/3d-models/ef6060608fe04cacbf6d4c817f494d6c' },
  { what: 'Eric Rigged 001', by: 'Renderpeople', url: 'https://sketchfab.com/3d-models/a46bc9f67aaa415bb4f3241eef900e7f' }
];
const OTHER_LIC = 'CC BY 4.0'; // จาก LICENSE_NOTE เดิม
const DATA = [
  '© OpenStreetMap contributors — ข้อมูลถนนและอาคารของฉาก', // [ข้อความที่ทีมเขียนเอง — รอโอห์มยืนยัน]
  'Overture Maps Foundation — รูปทรงอาคาร', // [ข้อความที่ทีมเขียนเอง — รอโอห์มยืนยัน]
  'Texture จาก Poly Haven (CC0)', // จาก LICENSE_NOTE เดิม
  'ภาพฉาก ตัวละครพี่วินัย และภาพหน้าเริ่มเกมจาก Storyboard PIM Safety Challenge' // จาก LICENSE_NOTE เดิม
];

function build() {
  const box = document.createElement('div');
  box.id = 'creditsReal';
  box.hidden = true;
  const li = (c) => `<li><b>${esc(c.what)}</b> — ${esc(TXT.by)} ${esc(c.by)}${c.lic ? `<br><span>${esc(c.lic)}</span>` : ''}${c.note ? `<br><span>${esc(c.note)}</span>` : ''}${c.url ? `<br><span class="u">${esc(c.url)}</span>` : ''}</li>`;
  box.innerHTML = `<div class="cr-card" role="dialog" aria-modal="true" aria-label="${esc(TXT.title)}">
    <h2>${esc(TXT.title)}</h2>
    <h3>${esc(TXT.models)}</h3>
    <ul>${PLAYER.map(li).join('')}${OTHER_MODELS.map((c) => li({ ...c, lic: OTHER_LIC })).join('')}</ul>
    <h3>${esc(TXT.data)}</h3>
    <ul>${DATA.map((d) => `<li>${esc(d)}</li>`).join('')}</ul>
    <button type="button" class="btn" data-close>${esc(TXT.close)}</button></div>`;
  box.addEventListener('click', (e) => {
    if (e.target === box || e.target.closest('[data-close]')) box.hidden = true;
    e.stopPropagation();
  });
  // t01r7: กด Esc ปิดได้
  window.addEventListener('keydown', (e) => { if (e.key === 'Escape' && !box.hidden) box.hidden = true; });
  document.getElementById('app').appendChild(box);
  return box;
}

/** ใส่ลิงก์ "เครดิต" ในหน้าเริ่มเกม (เรียกครั้งเดียว) */
export function addCreditsLink(intro) {
  if (!intro || intro.querySelector('.intro-credit')) return;
  const box = build();
  const a = document.createElement('button');
  a.type = 'button';
  a.className = 'intro-credit';
  a.textContent = TXT.link;
  a.addEventListener('click', (e) => { e.preventDefault(); e.stopPropagation(); box.hidden = false; });
  intro.appendChild(a);
}

// ค่าตั้งค่าเกม — เปลี่ยนได้จากไฟล์นี้ไฟล์เดียว
export const CONFIG = {
  DECISION_TIME_SEC: 5, // เวลาตัดสินใจเลือกจุดเสี่ยง (กำลังพิจารณา 3 หรือ 5) เปลี่ยนจาก URL ได้: ?time=3
  MAX_HEARTS: 5, // หัวใจรวมทั้งเกม ตอบผิด -1 หมดแล้วเริ่มด่าน 1 ใหม่
  SPEED_LIMIT_KMH: 60, // [รอยืนยันจากเจ้าของเนื้อหา] ความเร็วที่กำหนดบนถนน
  MAX_SPEED_KMH: 90,
  START_SPEED_KMH: 35,
  LANES: 3,
  SCORE_START: 100, // คะแนนขับขี่ปลอดภัยเริ่มต้นต่อด่าน
  SCORE_SPEEDING_PER_SEC: 5, // หักต่อวินาทีที่ขับเกินกำหนด
  SCORE_CRASH: 20, // หักต่อครั้งที่ขับชนระหว่างทาง
  DEBUG: false // หรือ ?debug=1
};

export const UI = {
  start: 'เริ่มขับ',
  level: 'ด่าน',
  score: 'คะแนน',
  speedUnit: 'km/h',
  limit: 'กำหนด',
  overSpeed: 'เกินความเร็วที่กำหนด!', // [ข้อความที่ทีมเขียนเอง ไม่มีใน Storyboard — รอโอห์มยืนยัน]
  crash: 'ระวังชน!', // [ข้อความที่ทีมเขียนเอง ไม่มีใน Storyboard — รอโอห์มยืนยัน]
  navKeepRight: 'ชิดขวา เตรียมกลับรถ', // [ข้อความนำทางของเกม ไม่มีใน Storyboard]
  navDistance: (m) => `ถึงจุดกลับรถ ${m} ม.`, // [ข้อความที่ทีมเขียนเอง — รอโอห์มยืนยัน]
  timeout: 'กรุณาเลือกจุดที่คิดว่าเสี่ยงที่สุด', // [ข้อความที่ทีมเขียนเอง ไม่มีใน Storyboard — รอโอห์มยืนยัน]
  ok: 'ตกลง',
  retry: 'ลองใหม่',
  next: 'ถัดไป ▸▸',
  heartLost: '-1 ♥',
  safeReplay: 'ขับผ่านอย่างปลอดภัย', // [ข้อความที่ทีมเขียนเอง ไม่มีใน Storyboard — รอโอห์มยืนยัน]
  credits: 'เครดิตโมเดล 3D',
  close: 'ปิด',
  levelComplete: 'ผ่านด่าน!', // [ข้อความที่ทีมเขียนเอง ไม่มีใน Storyboard — รอโอห์มยืนยัน]
  heartsLeft: 'หัวใจที่เหลือ',
  wrongCount: 'เลือกผิด',
  drivingScore: 'คะแนนขับขี่',
  timeUsed: 'เวลา',
  seconds: 'วินาที',
  times: 'ครั้ง',
  playAgain: 'เล่นอีกครั้ง',
  gameOver: 'หัวใจหมดแล้ว', // [ข้อความที่ทีมเขียนเอง — รอโอห์มยืนยัน]
  gameOverSub: 'กลับไปเริ่มด่าน 1 ใหม่', // [ข้อความที่ทีมเขียนเอง — รอโอห์มยืนยัน]
  restart: 'เริ่มใหม่',
  mascot: 'พี่วินัย',
  rotate: 'กรุณาหมุนเครื่องเป็นแนวนอน',
  controlButtons: 'ควบคุม: ปุ่มกด',
  controlTilt: 'ควบคุม: เอียงเครื่อง',
  tiltDenied: 'ไม่ได้รับอนุญาตให้ใช้การเอียงเครื่อง ใช้ปุ่มกดแทน',
  tiltUnsupported: 'อุปกรณ์นี้ไม่รองรับการเอียงเครื่อง ใช้ปุ่มกดแทน',
  keyboardHint: '← → เปลี่ยนเลน   ↑ เร่ง   ↓ เบรก',
  accel: 'เร่ง',
  brake: 'เบรก'
};

(function applyUrl() {
  let p;
  try {
    p = new URLSearchParams(window.location.search);
  } catch {
    return;
  }
  const t = Number(p.get('time'));
  if (Number.isFinite(t) && t > 0 && t <= 60) CONFIG.DECISION_TIME_SEC = t;
  if (p.get('debug') === '1') CONFIG.DEBUG = true;
})();

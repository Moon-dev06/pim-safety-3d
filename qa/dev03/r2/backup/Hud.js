import { UI } from '../config.js';

// Hud — ส่วนแสดงผล DOM ทั้งหมด (ไม่มี logic เกม)
const $ = (id) => document.getElementById(id);
const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);

// แยกส่วนท้ายของข้อความตอบผิด (สีเทา) ตามแบบ ref_popup — แยกการแสดงผลเท่านั้น ไม่เปลี่ยนถ้อยคำ
const SECONDARY_MARKER = 'ยังมีจุดที่ต้องระวัง';

export default class Hud {
  constructor() {
    this.el = {
      hud: $('hud'), speedVal: $('speedVal'), gauge: document.querySelector('.gauge'), limitVal: $('limitVal'),
      levelTitle: $('levelTitle'), nav: $('nav'), hearts: $('hearts'), score: $('score'), warning: $('warning'), hint: $('hint'),
      touch: $('touch'), modeBtn: $('modeBtn'), hotspots: $('hotspots'), timer: $('timer'), timerArc: $('timerArc'),
      timerVal: $('timerVal'), question: $('question'), questionText: $('questionText'), caption: $('caption'),
      flash: $('flash'), modal: $('modal'), toast: $('toast'), debug: $('debug'), sr: $('sr')
    };
    document.querySelector('#question .mascot span').textContent = UI.mascot;
    document.querySelector('#rotate p').textContent = UI.rotate;
    $('btnAccel').textContent = UI.accel;
    $('btnBrake').textContent = UI.brake;
    this.warnTimer = null;
    this.hotspotEls = new Map();
  }

  showHud(on) {
    this.el.hud.hidden = !on;
  }

  setLevelTitle(n, title) {
    this.el.levelTitle.textContent = `${UI.level} ${n}: ${title}`;
  }

  setSpeed(kmh, limit) {
    this.el.speedVal.textContent = Math.round(kmh);
    this.el.limitVal.textContent = limit;
    this.el.gauge.classList.toggle('over', kmh > limit + 0.5);
  }

  setHearts(n, max, lostAnim = false) {
    let html = '';
    for (let i = 0; i < max; i++) {
      const cls = i >= n ? (lostAnim && i === n ? 'lost pop' : 'lost') : '';
      html += `<span class="${cls}">❤️</span>`;
    }
    this.el.hearts.innerHTML = html;
  }

  setScore(n) {
    this.el.score.textContent = `${UI.score} ${Math.max(0, Math.round(n))}`;
  }

  setNav(text) {
    this.el.nav.hidden = !text;
    if (text) this.el.nav.textContent = text;
  }

  warn(text, ms = 1200) {
    // คำเตือนกับคำแนะนำอยู่ตำแหน่งเดียวกันด้านบน: มีคำเตือนเมื่อไรซ่อนคำแนะนำทันที (tester03 r5 G-65)
    if (this.el.hint && !this.el.hint.hidden) {
      this.el.hint.style.opacity = 0; this.el.hint.hidden = true;
      // คำเตือนหายแล้วให้คำแนะนำกลับมาถ้ายังไม่หมดเวลา (tester03 r5b G-67)
      setTimeout(() => { if (performance.now() < (this.hintUntil || 0) - 300) { this.el.hint.hidden = false; this.el.hint.style.opacity = 1; } }, ms + 100);
    }
    // ไม่ตัดคำกลางคำประสม (เช่น "เอียง / เครื่อง")
    this.el.warning.innerHTML = esc(text).replace(/(เร่งเครื่อง|เอียงเครื่อง|ทรงตัว|ขอบทาง)/g, '<span style="white-space:nowrap">$1</span>');
    this.el.warning.hidden = false;
    clearTimeout(this.warnTimer);
    this.warnTimer = setTimeout(() => (this.el.warning.hidden = true), ms);
  }

  hint(text, ms = 5000) {
    this.el.hint.textContent = text;
    this.el.hint.hidden = false;
    this.el.hint.style.opacity = 1;
    this.hintUntil = performance.now() + ms;
    setTimeout(() => (this.el.hint.style.opacity = 0), ms);
    setTimeout(() => (this.el.hint.hidden = true), ms + 700);
  }

  showTouch(on, tilt = false) {
    this.el.touch.hidden = !on;
    this.el.touch.classList.toggle('tilt', tilt);
    this.el.modeBtn.textContent = tilt ? UI.controlTilt : UI.controlButtons;
  }

  // ---------- ช่วงเลือกจุดเสี่ยง ----------

  showQuestion(text) {
    this.el.questionText.textContent = text;
    this.el.question.hidden = false;
    this.say(text);
  }

  hideQuestion() {
    this.el.question.hidden = true;
  }

  /** spots: [{key, rect:{x,y,w,h}}] ในพิกัดพิกเซลของหน้าจอ */
  setHotspots(spots, onClick) {
    for (const s of spots) {
      let el = this.hotspotEls.get(s.key);
      if (!el) {
        el = document.createElement('button');
        el.className = 'hotspot';
        el.innerHTML = `<b>${esc(s.key)}</b>`;
        el.setAttribute('aria-label', `ตัวเลือก ${s.key}`);
        el.addEventListener('click', () => onClick(s.key));
        this.el.hotspots.appendChild(el);
        this.hotspotEls.set(s.key, el);
      }
      el.style.left = `${s.rect.x}px`;
      el.style.top = `${s.rect.y}px`;
      el.style.width = `${s.rect.w}px`;
      el.style.height = `${s.rect.h}px`;
    }
  }

  hotspotState(key, state) {
    const el = this.hotspotEls.get(key);
    if (el) el.classList.add(state);
  }

  showHotspots(on) {
    this.el.hotspots.hidden = !on;
  }

  clearHotspots() {
    this.el.hotspots.innerHTML = '';
    this.hotspotEls.clear();
  }

  showTimer(on) {
    this.el.timer.hidden = !on;
    this.el.timer.style.opacity = 1;
  }

  setTimer(secondsLeft, progress) {
    this.el.timerVal.textContent = Math.max(0, Math.ceil(secondsLeft));
    const c = 276.5;
    this.el.timerArc.style.strokeDashoffset = `${c * (1 - progress)}`;
    this.el.timerArc.style.stroke = progress > 0.6 ? '#2ecc71' : progress > 0.3 ? '#f1c40f' : '#e74c3c';
  }

  caption(text) {
    this.el.caption.hidden = !text;
    if (text) {
      // ไม่ตัดคำไทยกลางคำ: คำที่ตัดผิดบ่อยห่อด้วย nowrap (เช่น "ยูเทิร์น" เคยขาดเป็น "ยู / เทิร์น")
      const esc = (t) => t.replace(/[&<>]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]));
      this.el.caption.innerHTML = esc(text).replace(/(ยูเทิร์น|กลับรถ|รถจักรยานยนต์|รถยนต์|สัญญาณไฟ)/g, '<span style="white-space:nowrap">$1</span>');
      this.say(text);
    }
  }

  flash(red = false) {
    const f = this.el.flash;
    f.classList.remove('go', 'red');
    void f.offsetWidth; // เริ่มแอนิเมชันใหม่
    if (red) f.classList.add('red');
    f.classList.add('go');
  }

  toast(text, ms = 2600) {
    this.el.toast.textContent = text;
    this.el.toast.hidden = false;
    clearTimeout(this.toastTimer);
    this.toastTimer = setTimeout(() => (this.el.toast.hidden = true), ms);
  }

  say(text) {
    this.el.sr.textContent = text || '';
  }

  // ---------- Modal ----------

  /**
   * variant: 'wrong' | 'info' | 'lesson' | 'done' | 'over' | 'title'
   * คืน Promise ที่ resolve เมื่อกดปุ่ม
   */
  modal({ variant = 'info', title = '', main = '', secondary = '', extraHtml = '', button = UI.ok, mascot = true }) {
    return new Promise((resolve) => {
      let mainText = main && main.trim() ? main : variant === 'wrong' ? '[รอเนื้อหา]' : main;
      let sec = secondary;
      if (variant === 'wrong' && !sec) {
        const cut = mainText.indexOf(SECONDARY_MARKER);
        if (cut > 0) {
          sec = mainText.slice(cut).trim();
          mainText = mainText.slice(0, cut).trim();
        }
      }
      const cls = variant === 'title' ? 'info title-card' : variant;
      this.el.modal.innerHTML = `
        <div class="card ${cls}" role="dialog" aria-modal="true">
          ${mascot ? `<div class="mascot"><span>${esc(UI.mascot)}</span></div>` : ''}
          <div class="body">
            ${title ? `<h2>${esc(title)}</h2>` : ''}
            ${mainText ? `<div class="main">${esc(mainText)}</div>` : ''}
            ${sec ? `<div class="sec">${esc(sec)}</div>` : ''}
            ${extraHtml}
            <button class="btn">${esc(button)}</button>
          </div>
        </div>`;
      this.el.modal.hidden = false;
      this.say([title, mainText, sec].filter(Boolean).join(' '));
      const btn = this.el.modal.querySelector('.btn');
      const done = () => {
        btn.disabled = true;
        this.el.modal.hidden = true;
        this.el.modal.innerHTML = '';
        resolve();
      };
      btn.addEventListener('click', done, { once: true });
      setTimeout(() => btn.focus({ preventScroll: true }), 50);
    });
  }

  debug(text) {
    if (text === null) {
      this.el.debug.hidden = true;
      return;
    }
    this.el.debug.hidden = false;
    const info = this.el.debug.querySelector('.info');
    if (info) info.textContent = text;
  }
}

export { esc };

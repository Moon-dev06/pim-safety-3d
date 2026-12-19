import * as THREE from 'three';
import { CONFIG, UI } from './config.js';
import { loadModels, visibleBox, CREDITS, LICENSE_NOTE } from './world/assets.js';
import { makeRandomCar } from './world/vehicles.js';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import Input, { isTouchDevice, requestTiltPermission, loadControlMode, saveControlMode } from './systems/Input.js';
import { playSfx, unlockAudio } from './systems/Audio.js';
import Hud, { esc } from './ui/Hud.js';
import { PovStage } from './pov/Stage.js';
import { buildRig } from './pov/rig.js';
import { createLevel1Pov, LEVEL1POV } from './levels/level1pov.js';
import introUrl from './assets/photos/intro.jpg';
import winaiUrl from './assets/photos/winai_open.webp';
// รวมข้อมูลด่านเข้าไปในไฟล์เกม (เปิดไฟล์ HTML ตรงๆ ได้โดยไม่ต้องมีเซิร์ฟเวอร์)
import levelData from './data/levels.json';

const KMH = 3.6;
const LV = LEVEL1POV;

// ---------- ค่าการขับ ----------
const DRIVE = {
  ACCEL: 4.2, // m/s² ตอนกดเร่ง
  BRAKE: 8, // m/s² ตอนกดเบรก
  LANE_EASE: 5,
  NPC_SPAWN_AHEAD: 90,
  NPC_SPEED: [6.5, 9.5], // m/s รถทางเดียวกันที่ให้แซง
  CRASH_INVULN: 1.6,
  SPEED_WARN_EVERY: 1.6
};

const texLoader = new THREE.TextureLoader();
const loadTex = (url) => texLoader.loadAsync(url);

class Game {
  constructor(data, tex) {
    this.data = data;
    this.level = data.levels[0];
    this.tex = tex;
    this.hud = new Hud();
    this.touch = isTouchDevice();
    this.lastT = performance.now();
    this.hearts = CONFIG.MAX_HEARTS;
    this.paused = true;
    this.shake = 0;
    this.t = 0;

    this.initRenderer();
    this.stage = new PovStage(this.scene);
    this.stage.setPlate(tex.story, LV.story.calib);
    this.rig = buildRig(this.stage, tex.story);
    this.lvl = createLevel1Pov(this.scene);
    this.input = new Input({ lanes: CONFIG.LANES, startLane: 1 });
    this.npcs = [];

    this.bindTouch();
    this.setupOrientationGuard();
    if (CONFIG.DEBUG) this.buildDebug();
    this.resize();

    this.resetLevel();
    this.loop();
    this.showIntro();
  }

  // ---------- เรนเดอร์ ----------

  initRenderer() {
    const dpr = Math.min(window.devicePixelRatio || 1, 1.75);
    this.renderer = new THREE.WebGLRenderer({ antialias: dpr < 2, powerPreference: 'high-performance' });
    this.renderer.setPixelRatio(dpr);
    this.renderer.outputColorSpace = THREE.SRGBColorSpace;
    this.renderer.toneMapping = THREE.ACESFilmicToneMapping;
    this.renderer.toneMappingExposure = 1.0;
    this.renderer.shadowMap.enabled = true;
    this.renderer.shadowMap.type = THREE.PCFShadowMap;
    document.getElementById('stage').appendChild(this.renderer.domElement);
    this.scene = new THREE.Scene();
    const pmrem = new THREE.PMREMGenerator(this.renderer);
    this.scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
    this.scene.environmentIntensity = 0.7;
    this.scene.add(new THREE.HemisphereLight(0xdfe8f5, 0x8a8478, 0.9));
    // แดดตามภาพถ่าย (ส่องจากด้านหน้าซ้าย เงาทอดมาทางผู้ขับ)
    this.sun = new THREE.DirectionalLight(0xfff2dd, 2.2);
    this.sun.castShadow = true;
    const sm = this.touch ? 1024 : 2048;
    this.sun.shadow.mapSize.set(sm, sm);
    Object.assign(this.sun.shadow.camera, { left: -30, right: 30, top: 30, bottom: -30, near: 1, far: 160 });
    this.sun.shadow.bias = -0.0004;
    this.scene.add(this.sun, this.sun.target);
    window.addEventListener('resize', () => this.resize());
  }

  resize() {
    const w = window.innerWidth;
    const h = window.innerHeight;
    this.renderer.setSize(w, h, false);
    if (this.stage) this.stage.resize(w / h);
    if (this.state === 'choose') this.updateHotspots();
  }

  setupOrientationGuard() {
    const check = () => {
      const block = this.touch && window.innerHeight > window.innerWidth;
      document.body.classList.toggle('is-portrait', block);
      this.portraitBlock = block;
    };
    window.addEventListener('resize', check);
    window.addEventListener('orientationchange', () => setTimeout(check, 200));
    check();
  }

  // ---------- สถานะด่าน ----------

  /** ใช้ภาพฉากไหน (story = ช่วงขับ, choice = ทางแยก) */
  usePlate(which) {
    this.plateName = which;
    this.stage.setPlate(this.tex[which], LV[which].calib);
    this.lanesX = LV[which].lanesX;
    this.stage.plateGroup.position.set(0, 0, 0);
  }

  resetLevel() {
    this.state = 'title';
    this.usePlate('story');
    this.v = CONFIG.START_SPEED_KMH / KMH;
    this.lane = 1;
    this.input.laneTarget = 1;
    const b = this.stage.bike;
    b.position.set(this.lanesX[1], 0, 0);
    b.rotation.set(0, 0, 0);
    this.stage.lean.rotation.set(0, 0, 0);
    this.stage.lean.position.y = 0;
    this.startZ = 0;
    this.score = CONFIG.SCORE_START;
    this.wrongCount = 0;
    this.removed = new Set();
    this.levelTime = 0;
    this.invuln = 0;
    this.speedWarnCd = 0;
    this.timerLeft = CONFIG.DECISION_TIME_SEC;
    this.timedOut = false;
    this.anim = null;
    this.npcs.forEach((n) => this.scene.remove(n.obj));
    this.npcs = [];
    this.spawnCd = 0.5;
    this.lvl.hideActors();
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

  /** ฉาก 1: หน้าเริ่มเกมจาก Storyboard */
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
        this.tiltPermission = await requestTiltPermission();
        const saved = loadControlMode();
        if (saved === 'tilt' && this.tiltPermission === 'granted') await this.setControlMode('tilt', true);
        else this.setControlMode('buttons');
      }
      el.hidden = true;
      this.showTopic();
    };
    btn.addEventListener('click', go);
    setTimeout(() => btn.focus({ preventScroll: true }), 50);
  }

  /** ฉาก 2: กรอบหัวข้อ PIM แล้วเริ่มขับ (ฉาก 3) */
  showTopic() {
    const board = document.getElementById('board');
    board.querySelector('.txt').textContent = this.level.title;
    board.hidden = false;
    this.hud.say(this.level.title);
    this.state = 'topic';
    this.paused = false;
    this.v = CONFIG.START_SPEED_KMH / KMH;
    setTimeout(() => {
      board.hidden = true;
      this.startDrive();
    }, 2600);
  }

  startDrive() {
    this.state = 'drive';
    this.paused = false;
    this.input.enabled = true;
    this.hud.showHud(true);
    this.hud.showTouch(this.touch, this.input.mode === 'tilt');
    if (!this.touch) this.hud.hint(UI.keyboardHint);
  }

  // ---------- ปุ่มบนจอ ----------

  bindTouch() {
    const hold = (id, down, up) => {
      const el = document.getElementById(id);
      const on = (e) => {
        e.preventDefault();
        el.classList.add('on');
        down();
      };
      const off = (e) => {
        e.preventDefault();
        el.classList.remove('on');
        up && up();
      };
      el.addEventListener('pointerdown', on);
      el.addEventListener('pointerup', off);
      el.addEventListener('pointercancel', off);
      el.addEventListener('pointerleave', off);
    };
    hold('btnLeft', () => this.input.pressLeft());
    hold('btnRight', () => this.input.pressRight());
    hold('btnAccel', () => this.input.setButtonThrottle(1), () => this.input.buttonThrottle === 1 && this.input.setButtonThrottle(0));
    hold('btnBrake', () => this.input.setButtonThrottle(-1), () => this.input.buttonThrottle === -1 && this.input.setButtonThrottle(0));
    document.getElementById('modeBtn').addEventListener('click', () => this.toggleControlMode());
  }

  async toggleControlMode() {
    if (this.input.mode === 'tilt') {
      this.setControlMode('buttons');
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
        saveControlMode('buttons');
        if (!silent) this.hud.toast(UI.tiltUnsupported);
      }
    } else {
      this.input.disableTilt();
    }
    const showing = this.touch && ['drive'].includes(this.state);
    this.hud.showTouch(showing, this.input.mode === 'tilt');
  }

  // ---------- วนทุกเฟรม ----------

  loop() {
    requestAnimationFrame(() => this.loop());
    const now = performance.now();
    const dt = Math.min((now - this.lastT) / 1000, 0.1);
    this.lastT = now;
    this.t += dt;
    if (!this.paused && !this.portraitBlock) this.update(dt);
    this.shake = Math.max(0, this.shake - dt);
    this.stage.updateCamera(this.shake * 10, this.t);
    this.stage.updateGround();
    // เงาตามรถผู้เล่น
    const b = this.stage.bike.position;
    this.sun.position.set(b.x - 18, 30, b.z - 22);
    this.sun.target.position.set(b.x, 0, b.z - 10);
    this.stage.render(this.renderer);
  }

  update(dt) {
    this.levelTime += dt;
    switch (this.state) {
      case 'topic':
        this.cruise(dt);
        break;
      case 'drive':
        this.updateDrive(dt);
        break;
      case 'approach':
        this.updateApproach(dt);
        break;
      case 'choose':
        this.updateChoose(dt);
        break;
      case 'anim':
        this.anim.update(dt);
        if (this.anim.done) this.onAnimDone();
        break;
      default:
        break;
    }
    if (['topic', 'drive', 'approach', 'anim'].includes(this.state)) this.updateNpcs(dt);
    if (this.dbgInfo) {
      const p = this.stage.bike.position;
      this.dbgInfo.textContent = `state ${this.state}  plate ${this.plateName}  x ${p.x.toFixed(1)} z ${p.z.toFixed(1)}  v ${(this.v * KMH).toFixed(0)}  score ${this.score.toFixed(0)}`;
    }
  }

  /** ระหว่างขึ้นชื่อหัวข้อ: รถวิ่งไปเองช้าๆ */
  cruise(dt) {
    const b = this.stage.bike;
    b.position.z -= this.v * dt;
    this.stage.followPlate(0.9, 1);
  }

  updateDrive(dt) {
    this.input.update();
    const th = this.input.throttle;
    if (th > 0) this.v += DRIVE.ACCEL * dt;
    else if (th < 0) this.v -= DRIVE.BRAKE * dt;
    this.v = THREE.MathUtils.clamp(this.v, 0, CONFIG.MAX_SPEED_KMH / KMH);

    this.lane = this.input.laneTarget;
    const b = this.stage.bike;
    const p = b.position;
    const tx = this.lanesX[this.lane];
    const prevX = p.x;
    p.x += (tx - p.x) * Math.min(1, dt * DRIVE.LANE_EASE);
    p.z -= this.v * dt;
    // เอียงตัว/หักแฮนด์ตามการเปลี่ยนเลน
    const vx = (p.x - prevX) / Math.max(dt, 1e-3);
    const lean = THREE.MathUtils.clamp(vx * -0.05, -0.22, 0.22);
    this.stage.lean.rotation.z += (lean - this.stage.lean.rotation.z) * Math.min(1, dt * 8);
    this.stage.steer = THREE.MathUtils.clamp(vx * -0.03, -0.12, 0.12);
    this.stage.followPlate(0.9, 1);

    // ความเร็วเกินกำหนด: เตือน + หักคะแนน
    const kmh = this.v * KMH;
    if (kmh > CONFIG.SPEED_LIMIT_KMH + 0.5) {
      this.score -= CONFIG.SCORE_SPEEDING_PER_SEC * dt;
      this.speedWarnCd -= dt;
      if (this.speedWarnCd <= 0) {
        this.hud.warn(UI.overSpeed, 1200);
        playSfx('tick');
        this.speedWarnCd = DRIVE.SPEED_WARN_EVERY;
      }
    } else {
      this.speedWarnCd = 0;
    }
    this.hud.setSpeed(kmh, CONFIG.SPEED_LIMIT_KMH);
    this.hud.setScore(this.score);

    this.invuln = Math.max(0, this.invuln - dt);
    this.spawnTraffic(dt);
    this.checkCrash();

    // ระยะถึงทางแยก
    const driven = this.startZ - p.z;
    const left = Math.max(0, Math.round(LV.driveLength - driven));
    if (left < 120) this.hud.setNav(UI.navDistance(left));
    if (driven >= LV.driveLength - LV.approachFrom) this.beginApproach();
  }

  // ---------- รถคันอื่น (ช่วงขับ) ----------

  spawnTraffic(dt) {
    const pz = this.stage.bike.position.z;
    this.spawnCd -= dt;
    const driven = this.startZ - pz;
    if (this.spawnCd <= 0 && driven < LV.driveLength - 60) {
      const z = pz - DRIVE.NPC_SPAWN_AHEAD;
      const used = new Set(this.npcs.filter((n) => Math.abs(n.obj.position.z - z) < 25).map((n) => n.lane));
      const free = [0, 1, 2].filter((l) => !used.has(l));
      if (free.length > 1) {
        const lane = free[Math.floor(Math.random() * free.length)];
        const obj = makeRandomCar();
        obj.position.set(this.lanesX[lane], 0, z);
        obj.traverse((o) => { if (o.isMesh) o.castShadow = true; });
        this.scene.add(obj);
        this.npcs.push({ obj, lane, speed: THREE.MathUtils.randFloat(...DRIVE.NPC_SPEED), half: obj.userData.size.l / 2 });
      }
      this.spawnCd = THREE.MathUtils.randFloat(2.2, 3.8);
    }
  }

  updateNpcs(dt) {
    const pz = this.stage.bike.position.z;
    for (const n of this.npcs) n.obj.position.z -= n.speed * dt;
    this.npcs = this.npcs.filter((n) => {
      const dz = n.obj.position.z - pz;
      const keep = dz < 15 && dz > -160;
      if (!keep) this.scene.remove(n.obj);
      return keep;
    });
  }

  checkCrash() {
    if (this.invuln > 0) return;
    const p = this.stage.bike.position;
    for (const n of this.npcs) {
      const dx = Math.abs(n.obj.position.x - p.x);
      const dz = Math.abs(n.obj.position.z - p.z);
      if (dx < 1.3 && dz < n.half + 0.9) {
        this.score -= CONFIG.SCORE_CRASH;
        this.invuln = DRIVE.CRASH_INVULN;
        this.v = Math.max(0, n.speed - 2);
        this.hud.warn(UI.crash, 1400);
        this.hud.flash(true);
        this.shake = 0.4;
        playSfx('bump');
        if (n.obj.position.z < p.z) p.z = n.obj.position.z + n.half + 1.0;
        break;
      }
    }
  }

  // ---------- เข้าทางแยก (เปลี่ยนเป็นภาพฉาก 5) ----------

  beginApproach() {
    this.state = 'approach';
    this.input.enabled = false;
    this.hud.showTouch(false);
    this.hud.setNav(null);
    this.invuln = 0;
    this.npcs.forEach((n) => this.scene.remove(n.obj));
    this.npcs = [];
    this.hud.flash(false);
    // ตำแหน่งใหม่บนภาพทางแยก: ห่างจุดหยุด approachFrom เมตร (ภาพจะขยายเข้ามาจนตรงกับภาพ Storyboard พอดี)
    const laneOffset = this.stage.bike.position.x;
    this.usePlate('choice');
    this.stage.bike.position.set(laneOffset, 0, LV.approachFrom);
    this.stage.lean.rotation.z = 0;
    this.stage.steer = 0;
    this.lvl.placeActors();
    this.approachFrom = { x: laneOffset, z: LV.approachFrom, v: Math.max(this.v, 6) };
  }

  updateApproach(dt) {
    const b = this.stage.bike;
    const p = b.position;
    const dist = p.z;
    // ชะลอแบบคงที่ให้หยุดพอดีจุดถ่ายภาพ: v² = 2 a d
    const a0 = (this.approachFrom.v * this.approachFrom.v) / (2 * this.approachFrom.z);
    this.v = Math.sqrt(Math.max(0, 2 * a0 * Math.max(0, dist)));
    p.z -= Math.min(Math.max(this.v, 0.6) * dt, Math.max(0, dist));
    p.x += (0 - p.x) * Math.min(1, dt * 2.4);
    this.hud.setSpeed(this.v * KMH, CONFIG.SPEED_LIMIT_KMH);
    if (dist < 0.03) {
      p.set(0, 0, 0);
      this.v = 0;
      this.hud.setSpeed(0, CONFIG.SPEED_LIMIT_KMH);
      this.askQuestion();
    }
  }

  /** ฉาก 4: พี่วินัยถาม */
  askQuestion() {
    this.state = 'question';
    const el = document.getElementById('ask');
    const q = this.data.question;
    // แบ่งบรรทัดตาม Storyboard: "จุดไหนเสี่ยง" / "เกิดอุบัติเหตุมากที่สุด"
    const cut = q.indexOf(' ');
    el.querySelector('.l1').textContent = cut > 0 ? q.slice(0, cut) : q;
    el.querySelector('.l2').textContent = cut > 0 ? q.slice(cut + 1) : '';
    el.querySelector('.winai').src = winaiUrl;
    el.hidden = false;
    document.getElementById('hud').classList.add('asking');
    this.hud.say(q);
    setTimeout(() => {
      el.hidden = true;
      document.getElementById('hud').classList.remove('asking');
      this.startChoose();
    }, 2800);
  }

  startChoose() {
    this.state = 'choose';
    document.getElementById('hud').classList.add('choosing');
    this.hud.showHotspots(true);
    this.updateHotspots();
    if (!this.timedOut) {
      this.hud.showTimer(true);
      this.hud.setTimer(this.timerLeft, this.timerLeft / CONFIG.DECISION_TIME_SEC);
    }
    this.lastTick = Math.ceil(this.timerLeft);
  }

  /** คำนวณวง A/B/C จากตำแหน่งรถในฉาก 3D → พิกเซลบนจอ */
  updateHotspots() {
    const spots = [];
    const w = window.innerWidth;
    const h = window.innerHeight;
    const cam = this.stage.camera;
    this.stage.updateCamera(0, this.t);
    this.stage.bike.updateMatrixWorld(true);
    for (const c of this.level.choices) {
      if (this.removed.has(c.key)) continue;
      const obj = this.lvl.actors[c.actor];
      const box = visibleBox(obj);
      let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
      for (const cx of [box.min.x, box.max.x]) {
        for (const cy of [box.min.y, box.max.y]) {
          for (const cz of [box.min.z, box.max.z]) {
            const v = new THREE.Vector3(cx, cy, cz).project(cam);
            const sx = (v.x * 0.5 + 0.5) * w;
            const sy = (-v.y * 0.5 + 0.5) * h;
            x0 = Math.min(x0, sx); x1 = Math.max(x1, sx);
            y0 = Math.min(y0, sy); y1 = Math.max(y1, sy);
          }
        }
      }
      x0 = Math.max(x0, w * 0.01);
      x1 = Math.min(x1, w * 0.99);
      const bw = (x1 - x0) * 1.3;
      const bh = (y1 - y0) * 1.5;
      spots.push({ key: c.key, rect: { x: (x0 + x1) / 2 - bw / 2, y: (y0 + y1) / 2 - bh / 2, w: bw, h: bh } });
    }
    this.hud.setHotspots(spots, (key) => this.onChoose(key));
  }

  updateChoose(dt) {
    if (this.timedOut) return;
    this.timerLeft -= dt;
    const s = Math.ceil(this.timerLeft);
    if (s !== this.lastTick && s > 0) {
      playSfx(s <= 1 ? 'tickLast' : 'tick');
      this.lastTick = s;
    }
    this.hud.setTimer(this.timerLeft, Math.max(0, this.timerLeft / CONFIG.DECISION_TIME_SEC));
    if (this.timerLeft <= 0) {
      this.timedOut = true;
      this.hud.showTimer(false);
      this.pauseFor(this.hud.modal({ variant: 'info', main: UI.timeout, button: UI.ok })).then(() => {
        this.state = 'choose';
      });
    }
  }

  async pauseFor(promise) {
    const prev = this.state;
    this.state = 'modal';
    await promise;
    return prev;
  }

  onChoose(key) {
    if (this.state !== 'choose') return;
    const choice = this.level.choices.find((c) => c.key === key);
    if (!choice || this.removed.has(key)) return;
    this.chosen = choice;
    this.hud.showTimer(false);
    if (choice.correct) {
      this.hud.hotspotState(key, 'correct');
      playSfx('correct');
    } else {
      playSfx('wrong');
    }
    // เลือกข้อไหนก็เล่นเหตุการณ์ของข้อนั้นให้เห็นก่อน (ตามที่ตกลงในวันรับ requirement)
    setTimeout(() => {
      this.hud.showHotspots(false);
      this.playAnim(key);
    }, choice.correct ? 600 : 250);
    this.state = 'animWait';
  }

  playAnim(kind) {
    document.getElementById('hud').classList.remove('choosing');
    this.anim = this.lvl.buildAnim(kind, {
      player: this.stage.bike,
      captions: this.level.anim_caption || [],
      safeLabel: UI.safeReplay,
      caption: (t) => this.hud.caption(t),
      onHit: (effect) => {
        playSfx(effect === 'fall' ? 'crash' : 'bump');
        this.hud.flash(effect === 'fall');
        this.shake = effect === 'fall' ? 0.8 : 0.45;
      }
    });
    this.animKind = kind;
    this.state = 'anim';
  }

  /** กลับไปท่าเริ่มของฉากทางแยก */
  resetToChoice() {
    const b = this.stage.bike;
    b.position.set(0, 0, 0);
    b.rotation.set(0, 0, 0);
    this.stage.lean.rotation.set(0, 0, 0);
    this.stage.lean.position.y = 0;
    this.lvl.placeActors();
  }

  async onAnimDone() {
    const kind = this.animKind;
    this.state = 'modal';
    this.hud.caption(null);

    if (kind === 'safe') {
      await this.showComplete();
      return;
    }

    if (this.chosen.correct) {
      await this.showLesson();
      // เล่นตัวอย่างการขับผ่านอย่างปลอดภัย (ผู้เล่นไม่ต้องทำอะไร)
      this.resetToChoice();
      this.playAnim('safe');
      return;
    }

    // ตอบผิด: เสียหัวใจ 1 ดวง
    this.wrongCount += 1;
    this.hearts = Math.max(0, this.hearts - 1);
    this.hud.setHearts(this.hearts, CONFIG.MAX_HEARTS, true);
    await this.hud.modal({
      variant: 'wrong',
      mascot: false,
      main: this.chosen.popup,
      extraHtml: `<div class="heart-lost">${esc(UI.heartLost)}</div>`,
      button: UI.retry
    });

    if (this.hearts <= 0) {
      await this.hud.modal({ variant: 'over', title: UI.gameOver, main: UI.gameOverSub, button: UI.restart });
      this.hearts = CONFIG.MAX_HEARTS;
      this.resetLevel();
      this.showTopic();
      return;
    }

    // กลับไปเลือกใหม่: ข้อที่เลือกผิดหายไป
    this.removed.add(this.chosen.key);
    this.hud.hotspotState(this.chosen.key, 'gone');
    this.resetToChoice();
    this.startChoose();
  }

  /** ฉาก 8: การ์ดความรู้ (ภาพพื้นหลังจาก Storyboard + ข้อความจากไฟล์ด่าน) */
  showLesson() {
    return new Promise((resolve) => {
      const el = document.getElementById('lesson');
      el.querySelector('img').src = LV.lesson.url;
      el.querySelector('.ltext').textContent = this.level.lesson_text;
      el.hidden = false;
      this.hud.say(this.level.lesson_text);
      const btn = el.querySelector('.next');
      const done = () => {
        btn.removeEventListener('click', done);
        el.hidden = true;
        resolve();
      };
      btn.addEventListener('click', done);
      setTimeout(() => btn.focus({ preventScroll: true }), 50);
    });
  }

  async showComplete() {
    const stat = (label, value) => `<div class="stat"><small>${esc(label)}</small><b>${esc(value)}</b></div>`;
    const html = `<div class="stats">
      ${stat(UI.heartsLeft, `${this.hearts}/${CONFIG.MAX_HEARTS}`)}
      ${stat(UI.wrongCount, `${this.wrongCount} ${UI.times}`)}
      ${stat(UI.drivingScore, `${Math.max(0, Math.round(this.score))}`)}
      ${stat(UI.timeUsed, `${Math.round(this.levelTime)} ${UI.seconds}`)}
    </div><button type="button" class="credit-link" data-credits>${esc(UI.credits)}</button>`;
    playSfx('correct');
    await this.hud.modal({ variant: 'done', title: UI.levelComplete, extraHtml: html, button: UI.playAgain });
    this.hearts = CONFIG.MAX_HEARTS;
    this.resetLevel();
    this.showTopic();
  }

  // ---------- Debug (?debug=1) ----------

  buildDebug() {
    const el = document.getElementById('debug');
    el.hidden = false;
    el.innerHTML = '<div class="info"></div>';
    this.dbgInfo = el.querySelector('.info');
    const btn = (label, fn) => {
      const b = document.createElement('button');
      b.textContent = label;
      b.addEventListener('click', fn);
      el.appendChild(b);
    };
    btn('ข้ามไปจุดเสี่ยง', () => {
      if (this.state !== 'drive') return;
      this.stage.bike.position.z = this.startZ - (LV.driveLength - LV.approachFrom) + 1;
    });
    btn('ล้างโหมดควบคุม', () => saveControlMode('buttons'));
    window.__game = this;
  }
}

/** หน้าเครดิตโมเดล (สัญญาอนุญาต CC BY ต้องระบุชื่อผู้สร้าง) */
function setupCredits() {
  const box = document.createElement('div');
  box.id = 'credits';
  box.hidden = true;
  const rows = CREDITS.map((c) => `<li><b>${esc(c.what)}</b> — โดย ${esc(c.by)}<br><span>${esc(c.url)}</span></li>`).join('');
  box.innerHTML = `<div class="cr-card" role="dialog" aria-modal="true"><h2>${esc(UI.credits)}</h2><ul>${rows}</ul><p>${esc(LICENSE_NOTE)}</p><button type="button" class="btn" data-close>${esc(UI.close)}</button></div>`;
  document.body.appendChild(box);
  document.addEventListener('click', (e) => {
    if (e.target.closest('[data-credits]')) box.hidden = false;
    else if (e.target.closest('#credits [data-close]') || e.target === box) box.hidden = true;
  });
}

async function boot() {
  setupCredits();
  document.documentElement.style.setProperty('--winai', `url(${winaiUrl})`);
  if (document.fonts && document.fonts.load) {
    await Promise.race([
      Promise.all(['600 20px Prompt', '700 20px Prompt', '400 20px Sarabun'].map((f) => document.fonts.load(f, 'ทดสอบ'))).catch(() => {}),
      new Promise((r) => setTimeout(r, 3000))
    ]);
  }
  const ld = document.createElement('div');
  ld.id = 'loading';
  ld.innerHTML = '<div class="ld-box"><div class="ld-title">PIM Safety Challenge</div><div class="ld-bar"><i></i></div><div class="ld-txt">กำลังโหลด…</div></div>';
  document.body.appendChild(ld);
  const bar = ld.querySelector('i');
  const [story, choice] = await Promise.all([loadTex(LV.story.url), loadTex(LV.choice.url)]);
  await loadModels((p) => { bar.style.width = `${Math.round(p * 100)}%`; }).catch((e) => console.warn(e));
  new Game(levelData, { story, choice });
  ld.classList.add('hide');
  setTimeout(() => ld.remove(), 500);
}

boot().catch((e) => {
  console.error(e);
  document.body.insertAdjacentHTML('beforeend', '<p style="position:fixed;inset:40% 0 auto;text-align:center">โหลดเกมไม่สำเร็จ กรุณารีเฟรช</p>');
});

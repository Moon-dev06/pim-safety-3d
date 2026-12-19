import * as THREE from 'three';
import { CONFIG, UI } from './config.js';
import { buildWorld, LAYOUT } from './world/World.js';
import { loadSky } from './world/pbr.js';
import { loadModels, visibleBox, CREDITS, LICENSE_NOTE } from './world/assets.js';
import { makeBike, makeRandomCar } from './world/vehicles.js';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import Input, { isTouchDevice, requestTiltPermission, loadControlMode, saveControlMode } from './systems/Input.js';
import { playSfx, unlockAudio } from './systems/Audio.js';
import Hud, { esc } from './ui/Hud.js';
import { createLevel1, LEVEL1 } from './levels/level1.js';
// รวมข้อมูลด่านเข้าไปในไฟล์เกม (เปิดไฟล์ HTML ตรงๆ ได้โดยไม่ต้องมีเซิร์ฟเวอร์)
import levelData from './data/levels.json';

const KMH = 3.6;
const L = LAYOUT;

// ---------- ค่าการขับ ----------
const DRIVE = {
  ACCEL: 4.2, // m/s² ตอนกดเร่ง
  BRAKE: 8, // m/s² ตอนกดเบรก
  LANE_EASE: 6,
  NPC_SPAWN_AHEAD: 140,
  NPC_SPEED: [7, 10], // m/s (25–36 km/h) รถทางเดียวกันที่ให้แซง
  OPP_SPEED: [11, 15],
  CRASH_INVULN: 1.6,
  SPEED_WARN_EVERY: 1.6
};

class Game {
  constructor(data) {
    this.data = data;
    this.level = data.levels[0];
    this.hud = new Hud();
    this.touch = isTouchDevice();
    this.lastT = performance.now();
    this.hearts = CONFIG.MAX_HEARTS;
    this.paused = true;

    this.initRenderer();
    this.world = buildWorld(this.scene);
    // มือถือ: ลดความละเอียดเงาเพื่อให้ลื่น
    if (this.touch) this.world.sun.shadow.mapSize.set(1024, 1024);
    this.player = makeBike();
    this.scene.add(this.player);
    this.lvl = createLevel1(this.scene);
    this.input = new Input({ lanes: CONFIG.LANES, startLane: 1 });
    this.npcs = [];

    this.bindTouch();
    this.setupOrientationGuard();
    if (CONFIG.DEBUG) this.buildDebug();

    this.resetLevel();
    this.loop();
    this.showTitle();
  }

  // ---------- เรนเดอร์ ----------

  initRenderer() {
    const dpr = Math.min(window.devicePixelRatio || 1, 1.75);
    this.renderer = new THREE.WebGLRenderer({ antialias: dpr < 2, powerPreference: 'high-performance' });
    this.renderer.setPixelRatio(dpr);
    this.renderer.outputColorSpace = THREE.SRGBColorSpace;
    this.renderer.toneMapping = THREE.ACESFilmicToneMapping;
    this.renderer.toneMappingExposure = 0.82;
    this.renderer.shadowMap.enabled = true;
    this.renderer.shadowMap.type = THREE.PCFShadowMap;
    document.getElementById('stage').appendChild(this.renderer.domElement);
    this.scene = new THREE.Scene();
    // แสงสะท้อนชั่วคราวระหว่างรอ HDRI โหลดเสร็จ
    const pmrem = new THREE.PMREMGenerator(this.renderer);
    this.scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
    this.scene.environmentIntensity = 0.55;
    loadSky(this.renderer, this.scene, () => {
      const fb = this.scene.getObjectByName('fallbackSky');
      if (fb) fb.visible = false;
    });
    this.camera = new THREE.PerspectiveCamera(58, 16 / 9, 0.1, 600);
    this.camPos = new THREE.Vector3();
    this.camLook = new THREE.Vector3();
    this.camTargetPos = new THREE.Vector3();
    this.camTargetLook = new THREE.Vector3();
    this.shake = 0;
    const resize = () => {
      const w = window.innerWidth;
      const h = window.innerHeight;
      this.renderer.setSize(w, h, false);
      this.camera.aspect = w / h;
      // จอแคบ: ขยายมุมกล้องให้เห็นทางแยกครบ
      this.camera.fov = w / h < 1.6 ? 66 : 58;
      this.camera.updateProjectionMatrix();
      if (this.state === 'choose') this.updateHotspots();
    };
    window.addEventListener('resize', resize);
    resize();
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

  resetLevel() {
    this.state = 'title';
    this.v = CONFIG.START_SPEED_KMH / KMH;
    this.lane = 1;
    this.input.laneTarget = 1;
    this.player.position.set(L.lanesX[1], 0, L.startZ);
    this.player.rotation.set(0, 0, 0);
    this.player.userData.tilt.rotation.set(0, 0, 0);
    this.player.visible = true;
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
    this.spawnCd = 0;
    this.oppCd = 0;
    this.lvl.hideActors();
    this.world.setOurLight('green');
    this.world.setOppositeLight('red');
    this.hud.clearHotspots();
    this.hud.showTimer(false);
    this.hud.hideQuestion();
    this.hud.caption(null);
    this.hud.setNav(null);
    this.hud.setLevelTitle(this.level.id, this.level.title);
    this.hud.setHearts(this.hearts, CONFIG.MAX_HEARTS);
    this.hud.setScore(this.score);
    this.hud.setSpeed(this.v * KMH, CONFIG.SPEED_LIMIT_KMH);
    this.setChaseCam(true);
  }

  async showTitle() {
    this.hud.showHud(false);
    this.hud.showTouch(false);
    const hint = this.touch ? '' : `<div class="hint">${esc(UI.keyboardHint)}</div>`;
    await this.hud.modal({
      variant: 'title',
      mascot: true,
      extraHtml: `<div class="level">${esc(UI.level)} ${this.level.id}</div><h1>${esc(this.level.title)}</h1>${hint}<button type="button" class="credit-link" data-credits>${esc(UI.credits)}</button>`,
      button: UI.start
    });
    // การแตะปุ่มเริ่ม = จังหวะปลดล็อกเสียง + ขออนุญาตเซนเซอร์บน iOS
    unlockAudio();
    if (this.touch) {
      this.tiltPermission = await requestTiltPermission();
      const saved = loadControlMode();
      if (saved === 'tilt' && this.tiltPermission === 'granted') await this.setControlMode('tilt', true);
      else this.setControlMode('buttons');
    }
    this.startDrive();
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
      this.hud.showTouch(this.touch && this.state !== 'title', true);
      const res = await this.input.enableTilt();
      if (res !== 'ok') {
        this.input.disableTilt();
        saveControlMode('buttons');
        if (!silent) this.hud.toast(UI.tiltUnsupported);
      }
    } else {
      this.input.disableTilt();
    }
    this.hud.showTouch(this.touch && this.state !== 'title', this.input.mode === 'tilt');
  }

  // ---------- วนทุกเฟรม ----------

  loop() {
    requestAnimationFrame(() => this.loop());
    const now = performance.now();
    const dt = Math.min((now - this.lastT) / 1000, 0.1);
    this.lastT = now;
    if (!this.paused && !this.portraitBlock) this.update(dt);
    this.updateCamera(dt);
    this.renderer.render(this.scene, this.camera);
  }

  update(dt) {
    this.levelTime += dt;
    switch (this.state) {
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
    // ระหว่างตั้งคำถาม/เลือก/ป๊อปอัป ภาพหยุดนิ่ง
    if (this.state === 'drive' || this.state === 'approach' || this.state === 'anim') this.updateNpcs(dt);
    if (this.dbgInfo) {
      this.dbgInfo.textContent = `state ${this.state}  z ${this.player.position.z.toFixed(1)}  v ${(this.v * KMH).toFixed(0)}  lane ${this.lane}  score ${this.score.toFixed(0)}`;
    }
  }

  updateDrive(dt) {
    this.input.update();
    const th = this.input.throttle;
    if (th > 0) this.v += DRIVE.ACCEL * dt;
    else if (th < 0) this.v -= DRIVE.BRAKE * dt;
    this.v = THREE.MathUtils.clamp(this.v, 0, CONFIG.MAX_SPEED_KMH / KMH);

    this.lane = this.input.laneTarget;
    const p = this.player.position;
    const tx = L.lanesX[this.lane];
    const prevX = p.x;
    p.x += (tx - p.x) * Math.min(1, dt * DRIVE.LANE_EASE);
    p.z -= this.v * dt;
    // เอียงตัวตามการเลี้ยว
    const lean = THREE.MathUtils.clamp(((p.x - prevX) / Math.max(dt, 1e-3)) * -0.09, -0.35, 0.35);
    this.player.userData.tilt.rotation.z += (lean - this.player.userData.tilt.rotation.z) * Math.min(1, dt * 10);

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

    // กระพริบหลังชน
    this.invuln = Math.max(0, this.invuln - dt);
    this.player.visible = this.invuln > 0 ? Math.floor(this.invuln * 10) % 2 === 0 : true;

    this.spawnTraffic(dt);
    this.checkCrash();

    // บอกทาง
    const toTurn = Math.max(0, Math.round(p.z - LEVEL1.freeze.z));
    if (p.z < LEVEL1.keepRightZ) this.hud.setNav(`${UI.navKeepRight} · ${toTurn} ม.`);
    else if (p.z < LEVEL1.navZ) this.hud.setNav(UI.navDistance(toTurn));

    if (p.z < LEVEL1.approachZ) this.beginApproach();
  }

  // ---------- รถคันอื่น ----------

  spawnTraffic(dt) {
    const pz = this.player.position.z;
    // รถทางเดียวกัน: ปล่อยข้างหน้าให้แซง (หยุดปล่อยเมื่อใกล้ทางแยก)
    this.spawnCd -= dt;
    if (this.spawnCd <= 0 && pz > -120) {
      const z = pz - DRIVE.NPC_SPAWN_AHEAD;
      const used = new Set(this.npcs.filter((n) => n.dir < 0 && Math.abs(n.obj.position.z - z) < 25).map((n) => n.lane));
      const free = [0, 1, 2].filter((l) => !used.has(l));
      if (free.length > 1) {
        const lane = free[Math.floor(Math.random() * free.length)];
        this.addNpc({ lane, z, dir: -1, speed: THREE.MathUtils.randFloat(...DRIVE.NPC_SPEED) });
      }
      this.spawnCd = THREE.MathUtils.randFloat(1.6, 3);
    }
    // รถฝั่งตรงข้าม (ประกอบฉาก)
    this.oppCd -= dt;
    if (this.oppCd <= 0) {
      const lane = Math.floor(Math.random() * 3);
      this.addNpc({ lane, z: pz - 200, dir: 1, speed: THREE.MathUtils.randFloat(...DRIVE.OPP_SPEED) });
      this.oppCd = THREE.MathUtils.randFloat(1.2, 2.6);
    }
  }

  addNpc({ lane, z, dir, speed }) {
    const obj = makeRandomCar();
    const x = dir < 0 ? L.lanesX[lane] : L.oppLanesX[lane];
    obj.position.set(x, 0, z);
    obj.rotation.y = dir < 0 ? 0 : Math.PI;
    this.scene.add(obj);
    this.npcs.push({ obj, lane, dir, speed, half: obj.userData.size.l / 2 });
  }

  updateNpcs(dt) {
    const pz = this.player.position.z;
    for (const n of this.npcs) {
      n.obj.position.z += n.dir < 0 ? -n.speed * dt : n.speed * dt;
    }
    this.npcs = this.npcs.filter((n) => {
      const dz = n.obj.position.z - pz;
      const keep = dz < 40 && dz > -260;
      if (!keep) this.scene.remove(n.obj);
      return keep;
    });
  }

  checkCrash() {
    if (this.invuln > 0) return;
    const p = this.player.position;
    for (const n of this.npcs) {
      if (n.dir > 0) continue;
      const dx = Math.abs(n.obj.position.x - p.x);
      const dz = Math.abs(n.obj.position.z - p.z);
      if (dx < 1.35 && dz < n.half + 0.8) {
        this.score -= CONFIG.SCORE_CRASH;
        this.invuln = DRIVE.CRASH_INVULN;
        this.v = Math.max(0, n.speed - 2);
        this.hud.warn(UI.crash, 1400);
        this.hud.flash(true);
        this.shake = 0.4;
        playSfx('bump');
        // ดันรถผู้เล่นถอยออกจากท้ายรถคันหน้า
        if (n.obj.position.z < p.z) p.z = n.obj.position.z + n.half + 0.85;
        break;
      }
    }
  }

  // ---------- เข้าจุดเสี่ยง ----------

  beginApproach() {
    this.state = 'approach';
    this.input.enabled = false;
    this.hud.showTouch(false);
    this.hud.setNav(null);
    this.player.visible = true;
    this.invuln = 0;
    // เอารถทางเดียวกันออก (ทางแยกต้องโล่งตาม Storyboard)
    this.npcs = this.npcs.filter((n) => {
      const keep = n.dir > 0 && n.obj.position.z > L.junctionZ + 40;
      if (!keep) this.scene.remove(n.obj);
      return keep;
    });
    this.world.setOurLight('red');
    this.lvl.placeActors();
    this.approachFrom = { x: this.player.position.x, z: this.player.position.z, v: Math.max(this.v, 6) };
  }

  updateApproach(dt) {
    const p = this.player.position;
    const target = LEVEL1.freeze;
    const dist = p.z - target.z;
    // ชะลอแบบคงที่ให้หยุดพอดีจุด: v² = 2 a d
    const a0 = (this.approachFrom.v * this.approachFrom.v) / (2 * Math.max(1, this.approachFrom.z - target.z));
    this.v = Math.sqrt(Math.max(0, 2 * a0 * Math.max(0, dist)));
    p.z -= Math.min(this.v * dt, Math.max(0, dist));
    p.x += (target.x - p.x) * Math.min(1, dt * 2.2);
    this.player.userData.tilt.rotation.z *= 0.9;
    this.hud.setSpeed(this.v * KMH, CONFIG.SPEED_LIMIT_KMH);
    if (dist < 0.05 || this.v < 0.15) {
      p.set(target.x, 0, target.z);
      this.v = 0;
      this.hud.setSpeed(0, CONFIG.SPEED_LIMIT_KMH);
      this.askQuestion();
    }
  }

  askQuestion() {
    this.state = 'question';
    this.hud.showQuestion(this.data.question);
    setTimeout(() => {
      this.hud.hideQuestion();
      this.startChoose();
    }, 2500);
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

  /** คำนวณกรอบ A/B/C จากตำแหน่งรถในฉาก 3D → พิกเซลบนจอ */
  updateHotspots() {
    const spots = [];
    const w = window.innerWidth;
    const h = window.innerHeight;
    this.camera.updateMatrixWorld();
    for (const c of this.level.choices) {
      if (this.removed.has(c.key)) continue;
      const obj = this.lvl.actors[c.actor];
      const box = visibleBox(obj);
      let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
      for (const cx of [box.min.x, box.max.x]) {
        for (const cy of [box.min.y, box.max.y]) {
          for (const cz of [box.min.z, box.max.z]) {
            const v = new THREE.Vector3(cx, cy, cz).project(this.camera);
            const sx = (v.x * 0.5 + 0.5) * w;
            const sy = (-v.y * 0.5 + 0.5) * h;
            x0 = Math.min(x0, sx); x1 = Math.max(x1, sx);
            y0 = Math.min(y0, sy); y1 = Math.max(y1, sy);
          }
        }
      }
      const pad = 0.22;
      const bw = (x1 - x0) * (1 + pad * 2);
      const bh = (y1 - y0) * (1 + pad * 2);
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
    this.setCineCam();
    this.anim = this.lvl.buildAnim(kind, {
      player: this.player,
      captions: this.level.anim_caption || [],
      safeLabel: UI.safeReplay,
      caption: (t) => this.hud.caption(t),
      setLights: (ours, opp) => {
        this.world.setOurLight(ours);
        this.world.setOppositeLight(opp);
      },
      onHit: (effect) => {
        playSfx(effect === 'fall' ? 'crash' : 'bump');
        this.hud.flash(effect === 'fall');
        this.shake = effect === 'fall' ? 0.8 : 0.45;
      }
    });
    this.animKind = kind;
    this.state = 'anim';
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
      await this.hud.modal({ variant: 'lesson', main: this.level.lesson_text, button: UI.next });
      // เล่นตัวอย่างการขับผ่านอย่างปลอดภัย (ผู้เล่นไม่ต้องทำอะไร)
      this.lvl.placeActors();
      this.world.setOurLight('red');
      this.playAnim('safe');
      return;
    }

    // ตอบผิด: เสียหัวใจ 1 ดวง
    this.wrongCount += 1;
    this.hearts = Math.max(0, this.hearts - 1);
    this.hud.setHearts(this.hearts, CONFIG.MAX_HEARTS, true);
    await this.hud.modal({
      variant: 'wrong',
      main: this.chosen.popup,
      extraHtml: `<div class="heart-lost">${esc(UI.heartLost)}</div>`,
      button: UI.retry
    });

    if (this.hearts <= 0) {
      await this.hud.modal({ variant: 'over', title: UI.gameOver, main: UI.gameOverSub, button: UI.restart });
      this.hearts = CONFIG.MAX_HEARTS;
      this.resetLevel();
      this.startDrive();
      return;
    }

    // กลับไปเลือกใหม่: ข้อที่เลือกผิดหายไป
    this.removed.add(this.chosen.key);
    this.hud.hotspotState(this.chosen.key, 'gone');
    this.lvl.placeActors();
    this.lvl.place(this.player, LEVEL1.freeze);
    this.world.setOurLight('red');
    this.setChaseCam(true);
    this.startChoose();
  }

  async showComplete() {
    const stat = (label, value) => `<div class="stat"><small>${esc(label)}</small><b>${esc(value)}</b></div>`;
    const html = `<div class="stats">
      ${stat(UI.heartsLeft, `${this.hearts}/${CONFIG.MAX_HEARTS}`)}
      ${stat(UI.wrongCount, `${this.wrongCount} ${UI.times}`)}
      ${stat(UI.drivingScore, `${Math.max(0, Math.round(this.score))}`)}
      ${stat(UI.timeUsed, `${Math.round(this.levelTime)} ${UI.seconds}`)}
    </div>`;
    playSfx('correct');
    await this.hud.modal({ variant: 'done', title: UI.levelComplete, extraHtml: html, button: UI.playAgain });
    // ตัวอย่างนี้มีด่านเดียว: เล่นอีกครั้ง = เริ่มเกมใหม่ หัวใจเต็ม (เมื่อมีหลายด่าน หัวใจจะติดไปด่านถัดไป)
    this.hearts = CONFIG.MAX_HEARTS;
    this.resetLevel();
    this.startDrive();
  }

  // ---------- กล้อง ----------

  setChaseCam(snap = false) {
    this.camMode = 'chase';
    if (snap) {
      this.computeChase();
      this.camPos.copy(this.camTargetPos);
      this.camLook.copy(this.camTargetLook);
    }
  }

  setCineCam() {
    this.camMode = 'cine';
    this.camTargetPos.set(...LEVEL1.cineCam.pos);
    this.camTargetLook.set(...LEVEL1.cineCam.look);
  }

  computeChase() {
    const p = this.player.position;
    this.camTargetPos.set(p.x * 0.6 + L.lanesX[1] * 0.4, 3.2, p.z + 7.5);
    this.camTargetLook.set(p.x * 0.8 + L.lanesX[1] * 0.2, 1.3, p.z - 14);
  }

  updateCamera(dt) {
    if (this.camMode === 'chase') this.computeChase();
    const k = this.camMode === 'chase' ? Math.min(1, dt * 8) : Math.min(1, dt * 2.2);
    this.camPos.lerp(this.camTargetPos, k);
    this.camLook.lerp(this.camTargetLook, k);
    this.camera.position.copy(this.camPos);
    if (this.shake > 0) {
      this.shake = Math.max(0, this.shake - dt);
      const s = this.shake * 0.35;
      this.camera.position.x += (Math.random() - 0.5) * s;
      this.camera.position.y += (Math.random() - 0.5) * s;
    }
    this.camera.lookAt(this.camLook);
    this.world.followShadow(this.camLook.x, this.camLook.z + 6);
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
      this.player.position.z = LEVEL1.approachZ + 1;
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
  // รอฟอนต์ไม่เกิน 3 วินาที
  if (document.fonts && document.fonts.load) {
    await Promise.race([
      Promise.all(['600 20px Prompt', '700 20px Prompt', '400 20px Sarabun'].map((f) => document.fonts.load(f, 'ทดสอบ'))).catch(() => {}),
      new Promise((r) => setTimeout(r, 3000))
    ]);
  }
  // โหลดโมเดลรถ/คนก่อนเริ่มเกม (ถ้าโหลดไม่สำเร็จจะใช้แบบจำลองกล่องแทน)
  const ld = document.createElement('div');
  ld.id = 'loading';
  ld.innerHTML = '<div class="ld-box"><div class="ld-title">PIM Safety Challenge</div><div class="ld-bar"><i></i></div><div class="ld-txt">กำลังโหลด…</div></div>';
  document.body.appendChild(ld);
  const bar = ld.querySelector('i');
  await loadModels((p) => { bar.style.width = `${Math.round(p * 100)}%`; }).catch((e) => console.warn(e));
  new Game(levelData);
  ld.classList.add('hide');
  setTimeout(() => ld.remove(), 500);
}

boot().catch((e) => {
  console.error(e);
  document.body.insertAdjacentHTML('beforeend', '<p style="position:fixed;inset:40% 0 auto;text-align:center">โหลดเกมไม่สำเร็จ กรุณารีเฟรช</p>');
});

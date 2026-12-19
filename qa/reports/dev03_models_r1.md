# dev03 — ตัวเลือกโมเดลฟรี: สกูตเตอร์ / คนขี่ / มือ POV (รอบ 1)

วันที่: 5 ธ.ค. 2026 · ผู้ทำ: dev03 (กราฟิก)
ที่มา: โอห์มบอกว่าโมเดลมอเตอร์ไซค์และคนขี่ตอนนี้ "แย่" ให้ใช้โมเดลฟรีที่ใช้ได้เลย ไม่ต้องตรง Storyboard ไม่ต้องปั้นเอง

## วิธีหาและขอบเขตที่ตรวจได้จริง
- ค้นด้วย WebSearch แล้วเปิดหน้าโมเดลด้วย WebFetch **ทุกลิงก์ในตารางเปิดดูแล้วจริง** ค่าไลเซนส์และจำนวนสามเหลี่ยม (tris) คัดมาจากหน้าโมเดลเอง
- **ยังไม่ได้ดาวน์โหลดหรือเปิดไฟล์จริงสักตัว** (shell เครื่องนี้เข้าเว็บภายนอกไม่ได้) จึงยังไม่รู้ว่า: ล้อแยกชิ้นไหม, ในเท็กซ์เจอร์มีโลโก้หรือไม่, สเกลและแกนถูกไหม ถ้าหน้าเว็บไม่ได้บอก ผมเขียนว่า "หน้าไม่ระบุ" ไว้ ไม่ได้เดาเอง
- WebFetch อ่านหน้า Sketchfab บางหน้าไม่ออก (ได้หน้าว่าง) จึงตัดออกจากตารางหลัก แล้วไปไว้ในหัวข้อ "ยังไม่ยืนยัน" แทน
- **Sketchfab ต้องมีบัญชีฟรีและล็อกอินก่อนกดดาวน์โหลด** (เป็นกติกาทั่วไปของเว็บนี้ ไม่ได้อ่านจากหน้าโมเดล) ส่วน Sloyd หน้าเว็บบอกว่าไม่ต้องล็อกอิน
- ข้อความเครดิต CC BY 4.0 แบบมาตรฐานที่ต้องใส่ในหน้าเครดิตของเกม:
  `"<ชื่อโมเดล>" (<ลิงก์>) by <ผู้สร้าง> is licensed under CC BY 4.0 (http://creativecommons.org/licenses/by/4.0/)`
  ถ้าแก้โมเดล (ลดโพลี เปลี่ยนสี ลบโลโก้) ให้เติม "— modified" ต่อท้าย

---

## (A) สกูตเตอร์ออโตเมติก

เกณฑ์ที่ใช้เรียง: ไลเซนส์ใช้ในเกมได้ > tris ไม่เกินราว 50k > ดูสมจริง > ทรงใกล้รถที่คนไทยขี่

| อันดับ | โมเดล (ลิงก์) | ไลเซนส์ / ข้อความเครดิต | ไฟล์ | Tris | ความสมจริง | ล็อกอิน |
|---|---|---|---|---|---|---|
| **1 (แนะนำ)** | [Vespa 50 Special scooter — AlessioPassera](https://sketchfab.com/3d-models/vespa-50-special-scooter-dcaddcc9fdb54ebe88785c425069044e) | CC BY 4.0 · `"Vespa 50 Special scooter" (https://sketchfab.com/3d-models/vespa-50-special-scooter-dcaddcc9fdb54ebe88785c425069044e) by AlessioPassera is licensed under CC BY 4.0` | Sketchfab มี glTF/GLB ให้ทุกโมเดลที่ดาวน์โหลดได้ | 24.8k (13.1k verts) | วัสดุ PBR ทำใน Blender ใช้วัสดุ CC0 จาก ambientCG | Sketchfab |
| **2** | [Vespa Scooter — The Salty Popeye](https://sketchfab.com/3d-models/vespa-scooter-cbbceaccc1d24bbb8c7c060542ac20ad) | CC BY 4.0 · `"Vespa Scooter" (https://sketchfab.com/3d-models/vespa-scooter-cbbceaccc1d24bbb8c7c060542ac20ad) by The Salty Popeye is licensed under CC BY 4.0` (มีป้าย NoAI = ห้ามเอาไปเทรน AI ไม่มีผลกับการใช้ในเกม) | OBJ, GLB, GLTF, FBX + เท็กซ์เจอร์ 2048 | 26.1k (13k verts) | ทำตามสเกลจริง ทำมาให้เป็นชิ้นหลักของฉากเรียลไทม์ เมชเป็น quad | Sketchfab |
| **3** | [Vespa — Rockblade_](https://sketchfab.com/3d-models/vespa-ceef43451f02438cad0db630930c22d7) | CC BY 4.0 · `"Vespa" (https://sketchfab.com/3d-models/vespa-ceef43451f02438cad0db630930c22d7) by Rockblade_ is licensed under CC BY 4.0` | glTF/GLB (จาก Sketchfab) | 30.5k (15.9k verts) | หน้าไม่ระบุ (ทำใน Maya 2020) | Sketchfab |
| **4 (ทรงไทยที่สุด แต่หนัก)** | [Honda click 110 — tkkjee](https://sketchfab.com/3d-models/honda-click-110-64dc76a417b44033ac9b43e3ed4f41fc) | CC BY 4.0 · `"Honda click 110" (https://sketchfab.com/3d-models/honda-click-110-64dc76a417b44033ac9b43e3ed4f41fc) by tkkjee is licensed under CC BY 4.0` | glTF/GLB (จาก Sketchfab) | **105.4k** (53.2k verts) | หน้าไม่ระบุ (คำอธิบายบอกว่า "My bike") | Sketchfab |

**ข้อดี/ข้อเสียเทียบกับเกมนี้**

1. **Vespa 50 Special (AlessioPassera)**
   - ข้อดี: tris อยู่ในงบ (24.8k) ไม่ต้องลด, วัสดุ PBR เข้ากับ MeshStandardMaterial ของ three.js, ทรงสกูตเตอร์คลาสสิกใกล้ "น้องเหลือง" เดิม (กระจกกลม บังลมหน้า) เปลี่ยนสีตัวถังเป็นเหลืองได้ มุมคลิปที่เห็นทั้งคันน่าจะดูดี
   - ข้อเสีย: เป็น Vespa รุ่นเก่า ตัวเล็ก ไม่เหมือน Click/Scoopy ที่คนไทยขี่ทุกวัน, หน้าไม่บอกว่าล้อหรือแฮนด์แยกชิ้นไหม (ถ้าไม่แยกต้องแยกเองใน Blender ก่อนทำล้อหมุนหรือหักแฮนด์), ต้องเปิดดูเท็กซ์เจอร์ว่ามีตัวหนังสือ "Vespa" หรือไม่ (หน้าเว็บไม่ได้พูดถึงโลโก้)
   - มุม POV: เห็นแฮนด์และหน้ากากแบบ Vespa (มีไฟหน้ากลมกลางแฮนด์) ต้องดูว่ามีเรือนไมล์ไหม
2. **Vespa Scooter (The Salty Popeye)**
   - ข้อดี: ได้ทั้ง GLB/FBX ตรงๆ, UV ทำมาดี (ทับกันเฉพาะชิ้นที่ซ้ำ) เปลี่ยนสีง่าย, ทำตามสเกลจริง ลดงานปรับสเกล
   - ข้อเสีย: เหมือนข้อ 1 คือทรง Vespa ไม่ใช่ทรงไทย, ภาพอ้างอิงมาจาก Pinterest จึงต้องตรวจตอนเปิดไฟล์ว่าไม่มีโลโก้ติดมา, หน้าไม่บอกว่าล้อแยกชิ้นไหม
3. **Vespa (Rockblade_)**
   - ข้อดี: tris อยู่ในงบ ไลเซนส์ชัดเจน
   - ข้อเสีย: หน้าเว็บให้ข้อมูลน้อยมาก (ไม่มีภาพ wireframe หรือรายละเอียดวัสดุ) ต้องเปิดดูก่อนถึงจะตัดสินได้ ใช้เป็นตัวสำรอง
4. **Honda click 110 (tkkjee)**
   - ข้อดี: **ทรงเดียวกับรถที่คนไทยขี่จริง** มุม POV จะเห็นหน้ากากและแฮนด์แบบ Click ที่เพื่อนๆ คุ้นตา
   - ข้อเสีย: 105k tris เกินงบราว 2 เท่า ต้องลดด้วย `gltf-transform simplify` หรือ Decimate ใน Blender (ลดได้ แต่ขอบโค้งอาจแตก), **เป็นรุ่นจริงของ Honda จึงมีโอกาสสูงที่ตราหรือตัวหนังสือ Honda/Click อยู่บนตัวรถหรือในเท็กซ์เจอร์** ขัดกับกฎข้อ 13 ของทีม ต้องลบให้หมดก่อนใช้ ถ้าลบไม่ได้ง่ายๆ ให้ตัดตัวนี้ทิ้ง

**ตัวสำรองที่ตรวจแล้ว (ไม่ติดอันดับเพราะเหตุผลในวงเล็บ)**
- [GAME READY SCOOTER — styloo (itch.io)](https://styloo.itch.io/scooter): **CC0** (ไม่ต้องใส่เครดิต), FBX + glTF, 3002 verts, เท็กซ์เจอร์ 2048 ครบชุด (diffuse/normal/roughness/metallic), มีหลายสี — เบามาก เหมาะกับมือถือ แต่เป็น low-poly (หน้าไม่ได้บอกว่าสมจริงหรือการ์ตูน) จึงอาจไม่ถึงระดับที่โอห์มต้องการ ใช้ได้ถ้าเครื่องช้าเกิน · ให้ใส่ราคาเองได้ ส่วนไฟล์ .blend ต้องจ่ายอย่างน้อย $0.80
- [Scooter — Sloyd](https://www.sloyd.ai/free-3d-models/model/scooter-cofgx): CC BY 4.0, เครดิต `"Scooter" by SloydGuy, generated with Sloyd, licensed under CC BY 4.0.`, มี GLB/FBX/OBJ/BLEND, ไม่ต้องล็อกอิน — แต่ไม่บอก tris และสไตล์ (โมเดลของ Sloyd มักเป็นแบบเรขาคณิตเรียบๆ)
- [Low-Poly Scooter — Zenodo (simonustal)](https://zenodo.org/records/10341597): CC BY 4.0, GLB 1.4 MB, มี LOD — ไม่บอก tris/สไตล์
- [Scooter (free, CGTrader) — m-asad-n](https://www.cgtrader.com/free-3d-models/vehicle/motorcycle/scooter-f9f112e4-aa51-43a0-b4b6-cd501309349f): Royalty Free (no AI), C4D/OBJ/FBX/3DS, 2,836 polygons, ชิ้นส่วนแยกและตั้งจุดหมุนไว้แล้วสำหรับแอนิเมชัน (ผู้สร้างบอกว่าสมจริง) — ข้อเสีย: แท็กเป็น "piaggio/vespa" ต้องตรวจโลโก้, CGTrader ต้องล็อกอิน
- [SM Vintage Scooter 01 A — sanyabeast](https://sketchfab.com/3d-models/archive-sm-vintage-scooter-01-a-91b031e0cc1b438b8c94bcb6e87aa381): CC BY 4.0, 115.8k tris (หนักเกิน)

**ตัดทิ้ง (อย่าใช้)**
- [Scooter — Vincent Decc](https://sketchfab.com/3d-models/scooter-f413be69b5c047bc94d6f4c5f5a88372): โครงสร้างดี (แฮนด์และล้อแยกชิ้น 2.7k tris) แต่หน้าไม่บอกไลเซนส์และไม่มีปุ่มดาวน์โหลด
- [Scoopy — mkautsar292004](https://sketchfab.com/3d-models/scoopy-f9b2c3e3fa5241779c8a15c468e41e71) (433k tris ผู้สร้างเพิ่งหัด Blender ได้ 1 สัปดาห์), [Moped — poweredbygeeko](https://sketchfab.com/3d-models/moped-26810825bd2442bb81797efb70f1c0ea) (1.5M tris), [Vespa Scooter — Thanh Phuc](https://sketchfab.com/3d-models/vespa-scooter-be9a6c9efd5a4a2ea152fa6f76a595b5) (2.4M tris), [VESPA — sa3d](https://sketchfab.com/3d-models/vespa-bf3699774a564ecb9671146281859b41) (342k tris): หนักเกินไปสำหรับเว็บ/มือถือ
- [Orange Vespa — alban](https://sketchfab.com/3d-models/orange-vespa-32f1cf6a13a64742883282e90ef68c8a), [MOPED Derbi DS-50 (Zenodo)](https://zenodo.org/records/10328546): เป็นโมเดลสแกนจากรถจริง ตราจะติดอยู่ในเท็กซ์เจอร์ และชิ้นส่วนแยกไม่ได้
- [Vespa Vehicle — The Wox Polygons](https://www.sketchfab.com/3d-models/vespa-vehicle-1fbfc42bf0aa4a29b04bdfb6eb9db5bd): ขายใน Store ไม่ฟรี
- [Scooter — Free3D/SkabStudio](https://free3d.com/3d-model/scooter-925.html): ขาย $48

**ยังไม่ยืนยัน** (ผลค้นหาขึ้นว่า "Download Free" แต่ WebFetch อ่านรายละเอียดไม่ได้ ถ้าโอห์มอยากได้ทรงไทยแบบ PCX ให้เปิดดูเองว่าไลเซนส์และ tris เป็นเท่าไร)
- [Honda PCX — DevanirGrau](https://sketchfab.com/3d-models/honda-pcx-cb4b2c153e204b88bd3848af1157eb47)
- [Retro Vespa Scooter — annaandrei](https://sketchfab.com/3d-models/retro-vespa-scooter-d2841db11a87440b990a595c3a3f46d1)
- ทั้งสองตัวเป็นรถยี่ห้อจริง ต้องตรวจเรื่องโลโก้ด้วย

---

## (B) คนขี่ / ชุดสกูตเตอร์พร้อมคนขี่

| อันดับ | โมเดล (ลิงก์) | ไลเซนส์ / เครดิต | ไฟล์ | Tris | Rig / ท่า | ล็อกอิน |
|---|---|---|---|---|---|---|
| **1 (แนะนำ)** | [Quaternius — Universal Base Characters](https://quaternius.com/packs/universalbasecharacters.html) + [Universal Animation Library](https://quaternius.com/packs/universalanimationlibrary.html) | **CC0** ไม่ต้องใส่เครดิต (ใส่ "Quaternius" ได้ถ้าอยากใส่) | FBX, glTF (.blend อยู่ในชุด Source ที่ต้องจ่าย) | เฉลี่ยราว 13k | rig แบบ Humanoid ใช้ท่าข้ามโมเดลได้ · ชุดท่ามีท่า **นั่ง (sitting)** แต่ไม่มีท่าขับ | ไม่ต้อง (เวอร์ชันฟรีเป็นแค่ส่วนหนึ่งของชุด) |
| **2** | ตัวละคร + ท่าจาก [Mixamo](https://helpx.adobe.com/creative-cloud/faq/mixamo-faq.html) | ใช้ได้ฟรีไม่ต้องจ่ายค่าลิขสิทธิ์ ทั้งงานส่วนตัว งานเชิงพาณิชย์ และการทำวิดีโอเกม · ไม่บังคับใส่เครดิต | FBX (หรือ DAE) | แล้วแต่ตัว | rig มาตรฐาน Mixamo · ต้องค้นท่านั่งเอง (ยังไม่ได้ยืนยันชื่อท่าแบบ driving/riding จากหน้าเว็บ) | **ต้องมี Adobe ID** (บัญชีองค์กร/Enterprise ใช้ไม่ได้) |
| **3** | [Rider — PropShop™](https://sketchfab.com/3d-models/rider-7c5da195bf6a4323a37390b299efba0c) | CC BY 4.0 · `"Rider" (https://sketchfab.com/3d-models/rider-7c5da195bf6a4323a37390b299efba0c) by PropShop™ is licensed under CC BY 4.0` | glTF/GLB | 14.5k | หน้าไม่บอกว่ามี rig หรือเป็นท่าอะไร · ติดแท็ก low-poly/game-ready | Sketchfab |
| **4** | [Quadbike rider — Jungle Jim](https://sketchfab.com/3d-models/quadbike-rider-550da710f41f40e180066c58c2e7e5a7) | CC BY 4.0 · `"Quadbike rider" (https://sketchfab.com/3d-models/quadbike-rider-550da710f41f40e180066c58c2e7e5a7) by Jungle Jim is licensed under CC BY 4.0` | glTF/GLB | 45.2k | หน้าไม่บอกว่ามี rig · มีแท็ก helmet ("Simple model of a motorcycle or quadbike rider") | Sketchfab |

**ข้อดี/ข้อเสีย**
1. **Quaternius (CC0)**: ไลเซนส์ปลอดภัยที่สุด, เบา, rig มาตรฐานจับท่านั่งแล้วจัดมือให้จับแฮนด์ได้ใน Blender (ต้องปรับ IK เอง เพราะไม่มีท่าขี่มาให้ตรงๆ), เปลี่ยนเสื้อเป็นขาว กางเกงเป็นดำได้ — **ข้อเสีย**: ไม่มีหมวกกันน็อก (ต้องใส่หมวกจากหัวข้อด้านล่าง), หน้าไม่ได้บอกว่าสไตล์สมจริงแค่ไหน (มีสัดส่วน Superhero/Regular/Teen ให้เลือก ควรเลือก Regular)
2. **Mixamo**: ตัวละครสมจริงกว่า และมีท่าให้เลือกเยอะมาก — **ข้อเสีย**: โอห์มต้องล็อกอิน Adobe เอง, หน้า FAQ ไม่ได้พูดเรื่องการแจกไฟล์ดิบต่อ (อย่าแจกไฟล์ .fbx ดิบในรีโป แจกได้แค่ไฟล์ที่ฝังอยู่ในเกม)
3. **Rider (PropShop)**: เบา ใช้ได้ทันทีถ้าท่าที่ติดมาเป็นท่านั่งขี่ — **ข้อเสีย**: ไม่รู้ว่าเป็นท่าอะไร/มี rig ไหม · **ข้อควรระวัง**: [bike rider 3d — Atrikumar Das](https://sketchfab.com/3d-models/bike-rider-3d-53590579378a4e83a4597b28a9f43149) มีจำนวน tris/verts ตรงกันพอดี (14.5k/7.6k) และหน้านั้นติดป้าย "Generated with AI" สองตัวนี้อาจเป็นไฟล์เดียวกันที่ถูกอัปโหลดซ้ำ ที่มาของไลเซนส์จึงไม่แน่ชัด ต้องเปิดเทียบกันก่อนใช้
4. **Quadbike rider**: น่าจะมีหมวกมาด้วย อยู่ในงบ 50k — **ข้อเสีย**: ทำมาสำหรับ ATV ท่านั่งจึงอาจกางขามากกว่าสกูตเตอร์ (สกูตเตอร์วางเท้าบนพื้นราบ), หน้าไม่บอกว่ามี rig

**ชุดสกูตเตอร์+คนขี่ที่เจอ (ไม่แนะนำเป็นตัวหลัก)**
- [Scooter1 — tubuan](https://sketchfab.com/3d-models/scooter1-ca94ac7354044f5db4786ef676410675): CC BY 4.0, "scooter and rider" มาด้วยกัน แต่ 159.7k tris (หนักเกิน 3 เท่า) และเป็นงานปี 2017
- [DeliveryRider — Sloyd](https://www.sloyd.ai/free-3d-models/model/deliveryrider-ix6r0v3y): CC BY 4.0, เครดิต `"DeliveryRider" by ShaderLoop, generated with Sloyd, licensed under CC BY 4.0.`, GLB/FBX/BLEND, ไม่ต้องล็อกอิน, มีแท็ก Helmet/Motorcycle — หน้าไม่บอกสไตล์และ tris และไม่ยืนยันว่าเป็นสกูตเตอร์
- [Biker — 24light](https://sketchfab.com/3d-models/biker-1cbc1a48498349b6aa561a093755b7db): CC BY 4.0, rig ครบ ("fully rigged") แต่ 84.5k tris และหน้าไม่บอกว่ามีหมวกไหม
- [Bike With Rider — TK Officials](https://sketchfab.com/3d-models/bike-with-rider-925d8f92b5b043aeae75b954968cb781): CC BY 4.0 แต่ 315.6k tris เป็นรถแข่ง และมีโมเดลของคนอื่นปนอยู่ (รถเป็นของ Bandit.545 หมวกเป็นของ BaseOptimal) จึงต้องใส่เครดิตหลายต่อ — ไม่แนะนำ

**หมวกกันน็อก (สำหรับใส่ให้ตัวละครที่ไม่มีหมวก)**
- [Full-Face Racing Helmet — neofigurelab (CGTrader, ฟรี)](https://www.cgtrader.com/free-3d-models/sports/equipment/full-face-racing-helmet-low-poly-3d-model): Royalty Free (no AI), OBJ+MTL+PNG, 6,064 polygons, เปลือกกับชิลด์แยกชิ้น ชิลด์เป็นวัสดุโปร่งแสง — ข้อเสีย: เป็นหมวกเต็มใบ ส่วนแบบในเอกสารเป็นหมวกดำ (ยังไม่ได้เทียบว่าเปิดหน้าหรือเต็มใบ)
- [Low-poly racing helmet — flavio (OpenGameArt)](https://opengameart.org/content/low-poly-racing-helmet): CC-BY-SA 4.0 / OGA-BY 3.0 ฯลฯ (เลือก OGA-BY ได้ ไม่ติดเงื่อนไข share-alike), Blend + glTF, เท็กซ์เจอร์ PBR, ตั้งใจทำ base texture แบบเรียบให้ปรับเองได้
- ตัดทิ้ง: [Biker helmet — Danil_Loft](https://sketchfab.com/3d-models/biker-helmet-a8d156a2a4a342ca9524e6dc67f0b069) (CC BY-**NC**-SA ห้ามใช้เชิงพาณิชย์), [Motorcycle Helmet — WA7KVI](https://sketchfab.com/3d-models/motorcycle-helmet-ddf149ef6a5549e899ead34dba651f97) (ติดป้าย "Generated with AI" 49k tris)

---

## (C) มือ/แขนสวมถุงมือสำหรับ POV

| อันดับ | โมเดล (ลิงก์) | ไลเซนส์ / เครดิต | Tris | ถุงมือ / Rig | ล็อกอิน |
|---|---|---|---|---|---|
| **1 (แนะนำ)** | [First Person hands rigged — David Fischer](https://sketchfab.com/3d-models/first-person-hands-rigged-547a45535f0c4fe787948f7a7a6a88db) | CC BY 4.0 · `"First Person hands rigged" (https://sketchfab.com/3d-models/first-person-hands-rigged-547a45535f0c4fe787948f7a7a6a88db) by David Fischer is licensed under CC BY 4.0` | 8.2k | **rig แล้ว** พร้อมทำแอนิเมชัน (.blend + .fbx) · หน้าไม่ได้บอกว่ามีถุงมือ → เปลี่ยนวัสดุมือเป็นถุงมือหนังดำเองได้ | Sketchfab |
| **2** | [Hands first person view FPS arms — GoldGryphon](https://sketchfab.com/3d-models/hands-first-person-view-fps-arms-50898e9112c54ff38fcdfb0827b27397) | CC BY 4.0 · `"Hands first person view FPS arms" (…/hands-first-person-view-fps-arms-50898e9112c54ff38fcdfb0827b27397) by GoldGryphon is licensed under CC BY 4.0` | 8.7k | **มีถุงมือ** ("very old gloves") · หน้าไม่บอกว่ามี rig | Sketchfab |
| **3** | [fps arms (rigged only) — para (OpenGameArt)](https://opengameart.org/content/fps-arms-rigged-only) | **CC0** | ราว 8k | rig แบบ IK + bone สำหรับงอนิ้ว (.blend/.fbx) · ทำจาก MakeHuman เป็นมือเปล่า เท็กซ์เจอร์ 1024 | ไม่ต้อง |
| **4** | [FPS ARM IK RIGGED — socklessnight](https://sketchfab.com/3d-models/fps-arm-ik-rigged-7b2bb0fae3554e99a50a3e8c4a9bbabb) | CC BY 4.0 · `"FPS ARM IK RIGGED" (…/fps-arm-ik-rigged-7b2bb0fae3554e99a50a3e8c4a9bbabb) by socklessnight is licensed under CC BY 4.0` | 13.5k | rig แบบ IK · หน้าไม่บอกว่ามีถุงมือ | Sketchfab |

**ข้อดี/ข้อเสีย (มุม POV เห็นมือจับแฮนด์ตลอดเวลา)**
1. **David Fischer**: มีคนดาวน์โหลดไปแล้วกว่า 42k ครั้ง แปลว่าคนใช้กันเยอะ, rig แล้ว งอนิ้วให้กำแฮนด์ได้, เบา — ข้อเสีย: ต้องทำถุงมือเอง (แค่เปลี่ยนสี/roughness ก็ดูเป็นถุงมือหนังได้), ทำมาสำหรับเกมยิง ต้องหมุนแขนให้เข้าท่าจับแฮนด์
2. **GoldGryphon**: มีถุงมือมาในตัว ตรงกับที่ขอ — ข้อเสีย: เป็นถุงมือ "เก่าๆ" อาจดูมอซอ, ถ้าไม่มี rig ต้อง rig เองหรือใช้ท่าตายตัว (ท่ากำแฮนด์ตายตัวก็พอสำหรับเกมนี้ ถ้าท่าที่ติดมาเหมาะ)
3. **para (CC0)**: ไลเซนส์ปลอดภัยที่สุด — ข้อเสีย: ผู้สร้างเองบอกว่าเป็น "งานลองครั้งแรกแบบหยาบๆ" คุณภาพน่าจะต่ำสุดในกลุ่ม
4. **socklessnight**: rig แบบ IK — ข้อเสีย: tris สูงกว่าตัวอื่น ไม่มีข้อมูลถุงมือ
- ตัดทิ้ง: [Low-poly FPS Arms (Rigged) — INKXO](https://sketchfab.com/3d-models/low-poly-fps-arms-rigged-ae2aab6803334a52b0ad517c3489b5a3) (CC BY-**NC**), [Rigged Low Poly FPS Hands — hvarley](https://sketchfab.com/3d-models/rigged-low-poly-fps-hands-c0d32b85e1ff4c4aa710d416545104b1) (สไตล์ CS 1.6/PS1 ไม่สมจริง), [Tactical Combat Gloves — Exactly](https://sketchfab.com/3d-models/tactical-combat-gloves-game-ready-5e8f53fcba864163a199fa22baa653cb) (CC BY 4.0, 4k tris แต่เป็นถุงมือทหาร หน้าไม่บอกว่ามีแขนหรือ rig — ใช้ได้ถ้าจะสวมทับมือของข้อ 1)

---

## ชุดที่ dev03 แนะนำให้โอห์มกดดาวน์โหลดก่อน (รอบแรก)
1. รถ: **Vespa 50 Special (AlessioPassera)** — ถ้าโอห์มอยากได้ทรงไทยมากกว่า ให้โหลด **Honda click 110 (tkkjee)** มาเทียบด้วย (dev03 จะลดโพลีและลบตราให้ ถ้าลบไม่ได้จะตัดทิ้ง)
2. คนขี่: **Quaternius Universal Base Characters + Universal Animation Library** (CC0) แล้วใส่ **Full-Face Racing Helmet (CGTrader)** — หรือถ้าโอห์มสะดวกล็อกอิน Adobe ให้ใช้ Mixamo แทน
3. มือ POV: **First Person hands rigged (David Fischer)** แล้ว dev03 ทำวัสดุถุงมือให้ · ถ้าอยากได้ถุงมือจากต้นฉบับเลยใช้ **GoldGryphon**

วิธีส่งไฟล์ให้ทีม: บน Sketchfab ให้เลือกดาวน์โหลดแบบ **glTF (.glb)** แล้วส่ง .zip มาในแชท dev03 จะตรวจ tris จริง, ล้อแยกชิ้นไหม, โลโก้ในเท็กซ์เจอร์, สเกล แล้วรายงานใน dev03_models_r2.md ก่อนนำเข้า src/assets/models (สำรองไฟล์เดิมไว้ใน /tmp ก่อน)

## สิ่งที่ต้องให้โอห์มตัดสิน
- เอาทรง **Vespa คลาสสิก** (ข้อ 1–3: เบา ปลอดภัยเรื่องตรา ใกล้ "น้องเหลือง" เดิม) หรือ **Honda Click ทรงไทย** (ข้อ 4: คนเห็นแล้วรู้ทันทีว่าเป็นรถไทย แต่หนักและเสี่ยงเรื่องตรา)
- ยอมล็อกอิน Adobe (Mixamo) ได้ไหม
- ทุกโมเดล CC BY ต้องมีหน้า "เครดิต" ในเกมหรือใน README — ต้องเพิ่มหน้าจอเครดิตในเกม (งานของ dev01)

## จุดที่อาจกระทบ
- ไม่ได้แก้ src หรือไฟล์ใดในเกม รายงานนี้เป็นเอกสารอย่างเดียว
- เมื่อเปลี่ยนโมเดลรถ จุดยึดมือ/กล้อง POV และจุดหมุนแฮนด์ (view-model ใน main.js / real/World.js) ต้องปรับตำแหน่งใหม่ทั้งหมด และต้องตรวจ regression เรื่อง "คอรถหัก", "กระจกแปลก", "หมวกหันผิดด้าน" ซ้ำ

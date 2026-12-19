// ย่อภาพ lightmap ตามระยะจากเส้นทางขี่ (v11: มีแถบไกล LL/RR และปลาย N/S ด้วย)
// ใช้: node qa/tools/lmresize.mjs in.glb out.glb
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS, EXTTextureWebP } from '@gltf-transform/extensions';
import sharp from 'sharp';
const [,, inp, out] = process.argv;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS);
const doc = await io.read(inp);
const sizeFor = new Map(); const unk = [];
for (const m of doc.getRoot().listMaterials()) {
  const n = m.getName(); const t = m.getBaseColorTexture();
  if (!n.startsWith('BAKED_chunk_') || !t) continue;
  const id = n.slice('BAKED_chunk_'.length).split('.')[0];
  let sz;
  let r = /^([LCR])(-?\d+)$/.exec(id);
  if (r) { const k = +r[2]; sz = (k >= -6 && k <= 4) ? (r[1] === 'R' ? 1024 : 2048) : (k >= -9 && k <= 7) ? 512 : 256; }
  else if ((r = /^(LL|RR)(-?\d+)$/.exec(id))) { const k = +r[2]; sz = (k >= -6 && k <= 4) ? 512 : 256; }
  else if (/^(L|C|R|LL|RR)(N|S)$/.test(id)) sz = 256;
  else { sz = 512; unk.push(id); }
  sizeFor.set(t, Math.min(t.getSize()[0], sz));
}
const cnt = {};
for (const [t, sz] of sizeFor) {
  const buf = await sharp(Buffer.from(t.getImage())).resize(sz, sz).webp({ quality: 88 }).toBuffer();
  t.setImage(new Uint8Array(buf)); t.setMimeType('image/webp');
  cnt[sz] = (cnt[sz] || 0) + 1;
}
doc.createExtension(EXTTextureWebP).setRequired(true);
console.log('sizes', cnt, 'unknown', unk);
await io.write(out, doc);

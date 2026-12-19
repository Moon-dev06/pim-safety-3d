// dev03: แทนภาพล้อ (Image_3) ใน city.glb ด้วยภาพที่ลบตราดุมล้อแล้ว คงการบีบอัด meshopt เดิม
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { MeshoptDecoder, MeshoptEncoder } from 'meshoptimizer';
import fs from 'fs';
const [, , inp, img, out] = process.argv;
await MeshoptDecoder.ready; await MeshoptEncoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder, 'meshopt.encoder': MeshoptEncoder });
const doc = await io.read(inp);
let n = 0;
for (const t of doc.getRoot().listTextures()) if (t.getName() === 'Image_3') { t.setImage(new Uint8Array(fs.readFileSync(img))); t.setMimeType('image/webp'); n++; }
console.log('replaced', n);
await io.write(out, doc);

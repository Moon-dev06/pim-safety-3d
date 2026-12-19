// dev03 r2: บีบอัดโมเดลสำหรับเกม: ตัด extension ที่หนัก (transmission ทำให้ three.js เรนเดอร์ฉากซ้ำอีกรอบ), texture <= SIZE webp, meshopt
// usage: node pack.mjs in.glb out.glb [size=1024] [--keep-normal-glass]
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { prune, dedup, textureCompress, meshopt, weld } from '@gltf-transform/functions';
import { MeshoptEncoder, MeshoptDecoder } from 'meshoptimizer';
import sharp from 'sharp';
const [,, IN, OUT, SZ = '1024', SMALL = ''] = process.argv; // SMALL: regex ชื่อ texture ที่ย่อเหลือ 512
const size = +SZ;
await MeshoptEncoder.ready; await MeshoptDecoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder });
const doc = await io.read(IN);
const root = doc.getRoot();
for (const m of root.listMaterials()) {
  for (const ext of m.listExtensions()) {
    const n = ext.extensionName;
    if (/transmission|clearcoat|volume|ior|specular|sheen/.test(n)) { m.setExtension(n, null); console.log('drop', n, 'on', m.getName()); }
  }
  if (/Glass/i.test(m.getName()) && m.getNormalTexture()) { m.setNormalTexture(null); console.log('drop normal on', m.getName()); }
}
for (const e of root.listExtensionsUsed()) if (/transmission|clearcoat|volume|ior|specular|sheen/.test(e.extensionName)) e.dispose();
await doc.transform(
  prune({ keepLeaves: true, keepAttributes: true }), dedup(), weld(),
  textureCompress({ encoder: sharp, targetFormat: 'webp', resize: [size, size], quality: 82 }),
  ...(SMALL ? [textureCompress({ encoder: sharp, targetFormat: 'webp', resize: [512, 512], quality: 82, pattern: new RegExp(SMALL) })] : []),
  meshopt({ encoder: MeshoptEncoder, level: 'high' }),
  prune({ keepLeaves: true, keepAttributes: true })
);
for (const t of root.listTextures()) console.log('tex', t.getName(), t.getMimeType(), t.getSize(), (t.getImage().byteLength / 1024).toFixed(0) + ' KB');
await io.write(OUT, doc);

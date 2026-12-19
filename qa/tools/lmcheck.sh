#!/bin/bash
# ตรวจ level.glb ก่อนติดตั้ง: ทุกวัสดุ BAKED_ ต้องมีภาพ (กันกรณี GPU crash ทำให้ภาพเสีย) ใช้: bash qa/tools/lmcheck.sh path/level.glb
set -e; cd "$(dirname "$0")/../.."
cat > lmx2.tmp.mjs <<'J'
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { MeshoptDecoder } from 'meshoptimizer';
await MeshoptDecoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.decoder': MeshoptDecoder});
const doc = await io.read(process.argv[2]); let bad=0,n=0;
for (const m of doc.getRoot().listMaterials()) { if (!m.getName().startsWith('BAKED_')) continue; n++;
  const t=m.getBaseColorTexture(); if(!t||!t.getImage()||t.getImage().byteLength<200){console.log('NOIMG',m.getName());bad++;} }
console.log(`BAKED ${n} ภาพหาย ${bad}`); process.exit(bad?1:0);
J
node lmx2.tmp.mjs "$1"; r=$?; rm -f lmx2.tmp.mjs; exit $r

import { defineConfig } from 'vite';

// เกมฉากจริง (real.html) -> dist-real/  ไฟล์ฉาก (public/level1) คัดลอกไปด้วย
export default defineConfig({
  base: './',
  build: { outDir: 'dist-real', chunkSizeWarningLimit: 2000, rollupOptions: { input: 'real.html' } },
  assetsInclude: ['**/*.hdr', '**/*.glb']
});

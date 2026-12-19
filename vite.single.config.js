import { defineConfig } from 'vite';
import { viteSingleFile } from 'vite-plugin-singlefile';

// สร้างเกมเป็นไฟล์ HTML ไฟล์เดียว (ดับเบิลคลิกเปิดได้ ไม่ต้องมีเซิร์ฟเวอร์)
export default defineConfig({
  base: './',
  plugins: [viteSingleFile()],
  build: { outDir: 'dist-single', chunkSizeWarningLimit: 2000, assetsInlineLimit: 100000000 },
  assetsInclude: ['**/*.hdr', '**/*.glb']
});

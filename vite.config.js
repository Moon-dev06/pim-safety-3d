import { defineConfig } from 'vite';

export default defineConfig({
  base: '/pim-safety-3d/',
  build: { outDir: 'dist', chunkSizeWarningLimit: 1500 },
  assetsInclude: ['**/*.hdr', '**/*.glb']
});

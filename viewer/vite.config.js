import { defineConfig } from 'vite';

// Relative base so the same build works locally and at photographicode.github.io/project-tabernacle/
export default defineConfig({
  base: './',
  server: { host: '127.0.0.1', port: 5173, strictPort: true },
  build: { outDir: 'dist', assetsInlineLimit: 0, chunkSizeWarningLimit: 2000 },
});

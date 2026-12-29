import { defineConfig } from 'vite';

export default defineConfig({
  server: { host: '127.0.0.1', port: 5173, strictPort: true },
  preview: { host: '127.0.0.1', port: 4173, strictPort: true },
  build: {
    target: 'es2022', chunkSizeWarningLimit: 650,
    rollupOptions: { output: {
      manualChunks(id) {
        if (id.includes('/node_modules/three/build/')) return 'three';
      },
    } },
  },
});

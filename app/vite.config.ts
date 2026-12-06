import { svelte } from '@sveltejs/vite-plugin-svelte'
import { defineConfig } from 'vite'

// https://vite.dev/config/
export default defineConfig({
  plugins: [svelte()],
  build: { chunkSizeWarningLimit: 1500 },
  server: { port: 5173, strictPort: true }, // Tauri erwartet genau diesen Port // three.js allein ist ca. 700 kB
})

import { svelte } from '@sveltejs/vite-plugin-svelte'
import { defineConfig } from 'vite'

export default defineConfig({
  plugins: [svelte()],
  // three.js allein ist ca. 700 kB
  build: { chunkSizeWarningLimit: 1500 },
  // Tauri erwartet genau diesen Port; den Rust-Bauordner nicht beobachten
  server: { port: 5173, strictPort: true, watch: { ignored: ['**/src-tauri/**'] } },
})

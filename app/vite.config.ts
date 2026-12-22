import { svelte } from '@sveltejs/vite-plugin-svelte'
// defineConfig aus vitest/config kennt zusätzlich den Abschnitt «test»
import { defineConfig } from 'vitest/config'

export default defineConfig({
  plugins: [svelte()],
  // three.js allein ist ca. 700 kB
  build: { chunkSizeWarningLimit: 1500 },
  // Tauri erwartet genau diesen Port; den Rust-Bauordner nicht beobachten
  server: { port: 5173, strictPort: true, watch: { ignored: ['**/src-tauri/**'] } },
  // Vitest: nur Rechen- und Logiktests; die Oberflächentests in tests/e2e laufen mit Playwright
  // Zeitgrenze: Die Regal-Simulation braucht allein 2 s, neben den Oberflächentests deutlich mehr
  test: { include: ['tests/*.test.ts'], testTimeout: 20_000 },
})

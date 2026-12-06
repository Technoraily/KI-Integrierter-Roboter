import { defineConfig } from '@playwright/test'

// Oberflächentests (Planung 16.2).
// Projekt «app»: testet im echten App-Fenster (Tauri, WebView2, echte Grafikkarte und Plugins).
//   Playwright hängt sich über den Debug-Anschluss von WebView2 an, siehe tests/e2e/fixture.ts.
// Projekt «browser»: nur, was im App-Fenster nicht automatisch geht (Ordnerdialog von Windows),
//   in Edge mit nachgebildeter Ordnerwahl.
export default defineConfig({
  testDir: 'tests/e2e',
  workers: 1, // es gibt nur ein App-Fenster
  use: {
    baseURL: 'http://localhost:5173',
    channel: 'msedge',
    viewport: { width: 1440, height: 900 },
    launchOptions: { args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] },
  },
  projects: [
    { name: 'app', testIgnore: /speichern\.spec/ },
    { name: 'browser', testMatch: /speichern\.spec/ },
  ],
  webServer: { command: 'npm run dev', url: 'http://localhost:5173', reuseExistingServer: true },
})

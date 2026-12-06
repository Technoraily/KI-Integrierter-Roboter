// Kleiner MCP-Client zum Prüfen der KI-Schnittstelle (Planung 12.5.6, Ende zu Ende).
// Liest Port und Schlüssel aus mcp.json im App-Datenordner (zeigt den Schlüssel nie an).
//   node tools/mcp-aufruf.mjs liste
//   node tools/mcp-aufruf.mjs <werkzeug> '<json-eingabe>'
//   node tools/mcp-aufruf.mjs <werkzeug> @datei.json
import { readFileSync } from 'node:fs'
import path from 'node:path'

const ordner = path.join(process.env.APPDATA ?? '', 'io.github.technoraily.roboterstudio')
const { port, schluessel } = JSON.parse(readFileSync(path.join(ordner, 'mcp.json'), 'utf8'))
const url = `http://127.0.0.1:${port}/mcp`
let id = 0

async function rpc(method, params) {
  const r = await fetch(url, {
    method: 'POST',
    headers: {
      authorization: `Bearer ${schluessel}`,
      'content-type': 'application/json',
      accept: 'application/json, text/event-stream',
      'mcp-protocol-version': '2025-06-18',
    },
    body: JSON.stringify({ jsonrpc: '2.0', id: ++id, method, params }),
  })
  const text = await r.text()
  if (!r.ok) throw new Error(`HTTP ${r.status}: ${text.slice(0, 300)}`)
  const roh = text.trim().startsWith('{') ? text : text.split('\n').filter((z) => z.startsWith('data:')).map((z) => z.slice(5)).at(-1)
  return JSON.parse(roh)
}

const [werkzeug, eingabe = '{}'] = process.argv.slice(2)
await rpc('initialize', { protocolVersion: '2025-06-18', capabilities: {}, clientInfo: { name: 'mcp-aufruf (Prüfskript)', version: '1' } })
if (!werkzeug || werkzeug === 'liste') {
  const r = await rpc('tools/list', {})
  console.log(r.result.tools.map((t) => t.name).join('\n'))
} else {
  const args = JSON.parse(eingabe.startsWith('@') ? readFileSync(eingabe.slice(1), 'utf8') : eingabe)
  const r = await rpc('tools/call', { name: werkzeug, arguments: args })
  if (r.error) {
    console.log('PROTOKOLLFEHLER', JSON.stringify(r.error))
    process.exit(2)
  }
  console.log(r.result.isError ? 'FEHLER: ' : '', r.result.content.map((c) => c.text).join('\n'))
  if (r.result.isError) process.exit(1)
}

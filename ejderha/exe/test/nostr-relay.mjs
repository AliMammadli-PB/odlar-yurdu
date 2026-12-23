// Small local Nostr relay (NIP-01, ephemeral events only) for tests. It checks ids and signatures like a real relay.
import {WebSocketServer} from 'ws'
import {createHash} from 'node:crypto'
import {schnorr} from '@noble/secp256k1'
const un = h => Uint8Array.from(h.match(/../g), x => parseInt(x, 16))
export function startRelay(port) {
  const wss = new WebSocketServer({port, host: '127.0.0.1'}), subs = new Map(), log = {events: 0, bad: 0, plainSdp: 0, bytes: 0, kinds: new Set()}
  wss.on('connection', ws => {
    subs.set(ws, new Map())
    ws.on('close', () => subs.delete(ws))
    ws.on('message', async raw => {
      const m = JSON.parse(String(raw))
      if (m[0] === 'REQ') { subs.get(ws)?.set(m[1], m.slice(2)); ws.send(JSON.stringify(['EOSE', m[1]])) }
      else if (m[0] === 'CLOSE') subs.get(ws)?.delete(m[1])
      else if (m[0] === 'EVENT') {
        const e = m[1], id = createHash('sha256').update(JSON.stringify([0, e.pubkey, e.created_at, e.kind, e.tags, e.content])).digest('hex')
        const ok = id === e.id && e.kind >= 20000 && e.kind < 30000 && await schnorr.verifyAsync(un(e.sig), un(e.id), un(e.pubkey))
        log.events++; log.bytes += raw.length; if (!ok) log.bad++; if (/ice-ufrag|candidate:/.test(e.content)) log.plainSdp++
        ws.send(JSON.stringify(['OK', e.id, ok, ok ? '' : 'invalid: bad event']))
        if (ok) for (const [c, map] of subs) for (const [sub, fs] of map)
          if (fs.some(f => (!f.kinds || f.kinds.includes(e.kind)) && Object.entries(f).every(([k, v]) => k[0] !== '#' || e.tags.some(t => t[0] === k[1] && v.includes(t[1])))))
            c.send(JSON.stringify(['EVENT', sub, e]))
      }
    })
  })
  return {log, close: () => { for (const c of wss.clients) c.terminate(); wss.close() }, drop: () => { for (const c of wss.clients) c.terminate() }}
}
if (process.argv[1]?.endsWith('nostr-relay.mjs')) { startRelay(+process.argv[2]); console.log('relay ws://127.0.0.1:' + process.argv[2]) }

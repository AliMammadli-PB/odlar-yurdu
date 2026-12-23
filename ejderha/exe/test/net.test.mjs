// Real two-browser test of src/net.js.   node net.test.mjs [nostr|lan]   (lan needs the linux build: ../dist/odlar-server)
import http from 'node:http'
import fs from 'node:fs'
import os from 'node:os'
import {createRequire} from 'node:module'
import {execSync, spawn} from 'node:child_process'
import {startRelay} from './nostr-relay.mjs'
const {chromium} = createRequire(execSync('npm root -g').toString().trim() + '/')('playwright')
const mode = process.argv[2] || 'nostr', here = new URL('.', import.meta.url).pathname
let bad = 0, exe
process.on('exit', () => exe?.kill())
process.on('uncaughtException', e => { console.log('FAIL', e.message); process.exit(1) })
const ok = (c, name, extra = '') => { console.log((c ? 'PASS ' : 'FAIL ') + name + (extra !== '' ? '  [' + extra + ']' : '')); if (!c) bad++ }
const sleep = ms => new Promise(r => setTimeout(r, ms))
const page = fs.readFileSync(here + 'page.html', 'utf8').replace('/*NET*/', () => fs.readFileSync(here + '../../src/net.js', 'utf8'))
const lib = fs.readFileSync(here + '../vendor/net-lib.js')
const srv = http.createServer((q, r) => { const l = q.url === '/net-lib.js'; r.writeHead(200, {'content-type': l ? 'text/javascript' : 'text/html; charset=utf-8'}); r.end(l ? lib : page) }).listen(8791, '127.0.0.1')
let base = 'http://127.0.0.1:8791/', relays = []
if (mode === 'nostr') relays = [startRelay(8801), startRelay(8802)]
if (mode === 'lan') {
  const dir = fs.mkdtempSync('/tmp/odlar-lan-'); fs.writeFileSync(dir + '/test.html', page); fs.writeFileSync(dir + '/net-lib.js', lib)
  exe = spawn(here + '../dist/odlar-server', ['-server', '-dir', dir], {stdio: 'inherit'}); await sleep(900); base = 'http://127.0.0.1:28471/test.html'
}
// only this machine's own LAN address goes around the proxy of the test machine
const own = Object.values(os.networkInterfaces()).flat().filter(a => a.family === 'IPv4').map(a => a.address).join(','), env = {...process.env, no_proxy: (process.env.no_proxy || 'localhost') + ',' + own}
const br = await chromium.launch({env, args: ['--use-fake-device-for-media-stream', '--use-fake-ui-for-media-stream', '--autoplay-policy=no-user-gesture-required', '--disable-features=WebRtcHideLocalIpsWithMdns']})
const open = async (name, perms = ['microphone'], b = br) => {
  const c = await b.newContext({permissions: perms}), p = await c.newPage()
  p.on('pageerror', e => console.log(name, 'PAGEERROR', e.message)); p.on('console', m => { if (m.type() === 'error' || m.type() === 'warning') console.log(name, m.type(), m.text()) })
  await p.goto(base); if (mode === 'nostr') await p.evaluate(() => { N.relays = ['ws://127.0.0.1:8801', 'ws://127.0.0.1:8802'] })
  return p
}
const st = p => p.evaluate(() => [N.state, N.text])
const until = async (p, f, ms, arg) => { const t = Date.now(); try { await p.waitForFunction(f, arg, {timeout: ms, polling: 50}); return Date.now() - t } catch { return -1 } }
const energy = p => p.evaluate(async () => (await N.stats())?.audioEnergy ?? -1)

const A = await open('A'), B = await open('B'), C = await open('C')
ok((await st(A))[0] === 'off', 'starts off')
const h = await A.evaluate(lan => N.host({lan}), mode === 'lan')
console.log('host ->', h, await st(A))
ok(mode === 'lan' ? /^\d+\.\d+\.\d+\.\d+/.test(h.code) && h.lanAddresses.length > 0 : /^[A-Z0-9]{6}$/.test(h.code), 'code / address', h.code)
ok((await st(A))[0] === 'waiting' && await A.evaluate(() => N.isHost), 'host waiting')
if (mode === 'nostr') {
  const e = await B.evaluate(() => N.join('12').catch(e => e.message)); ok(/6 işarə/.test(e), 'bad code refused', e)
}
const typed = mode === 'nostr' ? ' ' + h.code.slice(0, 3).toLowerCase() + '-' + h.code.slice(3) : h.code
const t0 = Date.now(); await B.evaluate(c => N.join(c), typed); const dt = Date.now() - t0
ok((await st(B))[0] === 'on', 'guest on', dt + ' ms'); ok(await until(A, () => N.state === 'on', 3000) >= 0, 'host on', (await st(A))[1])
ok(!(await B.evaluate(() => N.isHost)), 'guest is not host')
console.log('path', await A.evaluate(() => N.stats()))

const quick = process.argv[3] === 'cut'
let t1 = Date.now(), e1 = 0, e2 = 0
const pump = p => p.evaluate(() => new Promise(r => { let n = 0; const f = new Float32Array(48), i = setInterval(() => { f[0] = ++n; f[1] = performance.timeOrigin + performance.now() - 1.7e12; N.sendState(f); if (n >= 90) { clearInterval(i); r(n) } }, 33) }))
if (!quick) {
// events: order, both directions, right after connecting
await A.evaluate(() => { for (let i = 0; i < 200; i++) N.sendEvent({i, a: 'ə' }) }); await B.evaluate(() => { for (let i = 0; i < 200; i++) N.sendEvent({i, b: [1, 2]}) })
ok(await until(B, () => events.length === 200, 3000) >= 0 && await B.evaluate(() => events.every((e, i) => e.i === i && e.a === 'ə')), '200 events A->B in order')
ok(await until(A, () => events.length === 200, 3000) >= 0 && await A.evaluate(() => events.every((e, i) => e.i === i)), '200 events B->A in order')
ok(await A.evaluate(() => N.sendEvent({x: 'y'.repeat(300000)})) === false, 'too large event returns false')
// state 30/s for 3 s both ways
await sleep(700); await Promise.all([pump(A), pump(B)]); await sleep(200)
for (const [n, p] of [['A', A], ['B', B]]) {
  const r = await p.evaluate(() => ({n: recv.length, mono: recv.every((x, i) => !i || x[0] > recv[i - 1][0]), max: Math.max(...recv.map(x => x[2])), avg: recv.reduce((s, x) => s + x[2], 0) / recv.length, ping: N.ping}))
  ok(r.n >= 85 && r.mono && r.avg < 30, 'state at ' + n, `${r.n}/90, age avg ${r.avg.toFixed(2)} max ${r.max.toFixed(1)} ms, ping ${r.ping} ms`)
}
// voice
ok(await A.evaluate(() => N.micInit === undefined ? 0 : 1) && (await energy(B)) === 0, 'no audio before the first talk')
await A.evaluate(() => N.talk(true)); ok(await until(A, () => N.talking, 3000) >= 0, 'A talking (mic opened on first press)')
ok(await until(B, () => N.peerTalking, 2000) >= 0, 'B sees peerTalking'); await sleep(2500)
e1 = await energy(B); ok(e1 > 0.0005, 'energy arrives while held', e1.toFixed(5))
const lv = await B.evaluate(async () => { let m = 0; for (let i = 0; i < 40; i++) { m = Math.max(m, N.peerLevel); await new Promise(r => setTimeout(r, 50)) } return m }); ok(lv > 0.02, 'peerLevel moves', lv.toFixed(3))
const played = await B.evaluate(() => N.stats()); console.log('   audio', played)
await A.evaluate(() => N.talk(false)); await sleep(600); e1 = await energy(B); await sleep(2500); e2 = await energy(B)
ok(e2 - e1 < 1e-6 && !(await B.evaluate(() => N.peerTalking)) && await B.evaluate(() => N.peerLevel) < 0.01, 'silent after release', (e2 - e1).toExponential(1))
await A.evaluate(() => N.talk(true)); await sleep(2000); e1 = await energy(B); ok(e1 - e2 > 0.0005, 'second press works', (e1 - e2).toFixed(5))
await A.evaluate(() => dispatchEvent(new Event('blur'))); ok(!(await A.evaluate(() => N.talking)), 'window blur releases the microphone')
await B.evaluate(() => N.talk(true)); await sleep(2000); ok((await energy(A)) > 0.0005, 'B -> A voice', (await energy(A)).toFixed(5)); await B.evaluate(() => N.talk(false))
await B.evaluate(() => { N.voiceVolume = .4 }); ok(await B.evaluate(() => N.voiceVolume) === .4, 'voiceVolume')
// third player
const r3 = await C.evaluate(c => N.join(c).then(() => 'joined', e => e.message), h.code); ok(/iki nəfər/.test(r3), 'third refused', r3)
ok((await st(C))[0] === 'off' && (await st(A))[0] === 'on' && (await st(B))[0] === 'on', 'game goes on for the two')
await A.evaluate(() => { events.length = 0 }); await B.evaluate(() => { events.length = 0; N.sendEvent('hələ var') }); ok(await until(A, () => events[0] === 'hələ var', 2000) >= 0, 'events still flow')
// guest leaves and rejoins
await B.evaluate(() => N.leave()); ok((await st(B))[0] === 'off', 'guest off'); ok(await until(A, () => N.state === 'waiting', 3000) >= 0, 'host waiting again', (await st(A))[1])
t1 = Date.now(); await B.evaluate(c => N.join(c), h.code); ok((await st(B))[0] === 'on' && await until(A, () => N.state === 'on', 3000) >= 0, 'rejoin', Date.now() - t1 + ' ms')
await B.evaluate(() => { recv.length = 0 }); await A.evaluate(() => N.talk(true)); await sleep(2200); ok((await energy(B)) > 0.0005, 'voice after rejoin', (await energy(B)).toFixed(5)); await A.evaluate(() => N.talk(false))
await pump(A); ok(await B.evaluate(() => recv.length) > 80, 'state after rejoin')
// guest reloads the page without a goodbye
await B.evaluate(() => { window.dispatchEvent = () => {} }); t1 = Date.now(); await B.reload(); if (mode === 'nostr') await B.evaluate(() => { N.relays = ['ws://127.0.0.1:8801', 'ws://127.0.0.1:8802'] })
await B.evaluate(c => N.join(c), h.code); ok((await st(B))[0] === 'on' && await until(A, () => N.state === 'on', 3000) >= 0, 'join again after page reload', Date.now() - t1 + ' ms')
}
// real network cut: drop the UDP packets between the two for 9 s
const cut = async (sec) => {
  const s = await A.evaluate(() => N.stats()), ports = [s.local, s.remote].map(x => x.split(' ')[2])
  const rule = (op, p) => execSync(`iptables -${op} INPUT -p udp --dport ${p} -j DROP`)
  ports.forEach(p => rule('I', p)); await A.evaluate(() => { states.length = 0 }); await B.evaluate(() => { states.length = 0 })
  try { const l = await until(A, () => N.state === 'lost', 9000); ok(l >= 0, 'cut noticed', l + ' ms'); await A.evaluate(() => N.sendEvent({kept: 1})); await sleep(sec * 1000 - Math.max(l, 0)) } finally { ports.forEach(p => rule('D', p)) }
}
if (process.getuid() === 0) {
  await B.evaluate(() => { events.length = 0 })
  await cut(quick ? 15 : 9); const a = await until(A, () => N.state === 'on', 16000), b = await until(B, () => N.state === 'on', 6000)
  ok(a >= 0 && b >= 0, 'reconnected after the cut', a + ' ms after the network came back'); console.log('   A', await A.evaluate(() => states), '\n   B', await B.evaluate(() => states))
  ok(await until(B, () => events.some(e => e.kept), 2000) >= 0, 'event sent during the cut arrived')
  await B.evaluate(() => { recv.length = 0 }); await pump(A); ok(await B.evaluate(() => recv.length) > 80, 'state after reconnect')
}
if (quick) {
  await A.evaluate(() => N.talk(true)); await sleep(2000); ok((await energy(B)) > 0.0005, 'voice after a new connection', (await energy(B)).toFixed(5))
  await br.close(); exe?.kill(); console.log(bad ? bad + ' FAILED' : 'ALL PASSED'); process.exit(bad ? 1 : 0)
}
// hidden window
await B.evaluate(() => { Object.defineProperty(document, 'hidden', {configurable: true, get: () => true}); document.dispatchEvent(new Event('visibilitychange')) })
ok(await until(A, () => N.peerHidden && N.state === 'on', 2000) >= 0, 'friend hid the window', (await st(A))[1]); await sleep(6000)
await B.evaluate(() => { delete document.hidden; document.dispatchEvent(new Event('visibilitychange')) }); ok(await until(A, () => !N.peerHidden && N.state === 'on', 2000) >= 0, 'friend is back', (await st(A))[1])
// guest disappears for good (browser killed: no goodbye)
await B.context().close(); const gone = await until(A, () => N.state !== 'on', 12000); ok(gone >= 0, 'guest vanished', (await st(A)).join(': ') + ' ' + gone + ' ms')
ok(await until(A, () => N.state === 'waiting', 30000) >= 0, 'back to waiting', (await st(A))[1])
// host closes the room
const br2 = await chromium.launch({env, args: ['--disable-features=WebRtcHideLocalIpsWithMdns']}), D = await open('D', [], br2); await D.evaluate(c => N.join(c), h.code); ok((await st(D))[0] === 'on', 'new guest gets the free place')
await D.evaluate(() => N.talk(true)); await sleep(700); ok(!(await D.evaluate(() => N.talking)) && /ikrofon/.test((await st(D))[1]) && (await st(D))[0] === 'on', 'no microphone: message, game goes on', (await st(D))[1]); await D.evaluate(() => N.talk(false))
await A.evaluate(() => N.leave()); ok(await until(D, () => N.state === 'off', 3000) >= 0, 'host left', (await st(D))[1])
if (mode === 'nostr') {
  t1 = Date.now(); const e = await D.evaluate(() => N.join('ACDEFG').catch(e => e.message)); ok(/tapılmadı/.test(e), 'unknown code', e.slice(0, 40) + ' ' + (Date.now() - t1) + ' ms')
  const e4 = await D.evaluate(() => { N.relays = ['ws://127.0.0.1:8899']; return N.host().catch(e => e.message) }); ok(/serverlərinə/.test(e4), 'no relay', e4)
  const e5 = await D.evaluate(() => N.host({lan: true}).catch(e => e.message)); ok(/exe/.test(e5), 'lan outside the exe', e5)
  console.log('relay log', relays.map(r => ({...r.log, kinds: r.log.kinds.size}))); ok(relays.every(r => !r.log.bad && !r.log.plainSdp && r.log.events > 0), 'relay saw only valid signed events and no readable SDP')
}
await br.close(); await br2.close(); srv.close(); relays.forEach(r => r.close()); exe?.kill(); console.log(bad ? bad + ' FAILED' : 'ALL PASSED'); process.exit(bad ? 1 : 0)

// The guest finds the room but no direct UDP path exists (like a strict NAT or a blocking VPN).
import http from 'node:http'
import fs from 'node:fs'
import {createRequire} from 'node:module'
import {execSync} from 'node:child_process'
import {startRelay} from './nostr-relay.mjs'
const {chromium} = createRequire(execSync('npm root -g').toString().trim() + '/')('playwright'), here = new URL('.', import.meta.url).pathname
const page = fs.readFileSync(here + 'page.html', 'utf8').replace('/*NET*/', () => fs.readFileSync(here + '../../src/net.js', 'utf8')), lib = fs.readFileSync(here + '../vendor/net-lib.js')
http.createServer((q, r) => { const l = q.url === '/net-lib.js'; r.writeHead(200, {'content-type': l ? 'text/javascript' : 'text/html; charset=utf-8'}); r.end(l ? lib : page) }).listen(8792, '127.0.0.1')
startRelay(8803)
const mk = async a => { const b = await chromium.launch({args: ['--disable-features=WebRtcHideLocalIpsWithMdns', ...a]}), p = await b.newPage(); await p.goto('http://127.0.0.1:8792/'); await p.evaluate(() => { N.relays = ['ws://127.0.0.1:8803'] }); return p }
const A = await mk([]), B = await mk(['--force-webrtc-ip-handling-policy=disable_non_proxied_udp', '--proxy-server=http://127.0.0.1:1', '--proxy-bypass-list=127.0.0.1'])
const {code} = await A.evaluate(() => N.host()), t = Date.now()
console.log('guest:', await B.evaluate(c => N.join(c).then(() => 'joined', e => e.message), code), Date.now() - t, 'ms')
console.log(await B.evaluate(() => states), await A.evaluate(() => [N.state, states])); process.exit()

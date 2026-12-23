// Tests of the launcher's server on Linux: node server.test.mjs   (needs ../dist/odlar-server)
import http from 'node:http'
import fs from 'node:fs'
import os from 'node:os'
import path from 'node:path'
import zlib from 'node:zlib'
import {spawn, execSync} from 'node:child_process'
import WebSocket from 'ws'
let bad = 0
const ok = (c, name, extra = '') => { console.log((c ? 'PASS ' : 'FAIL ') + name + (extra !== '' ? '  [' + extra + ']' : '')); if (!c) bad++ }
const sleep = ms => new Promise(r => setTimeout(r, ms))
const tmp = fs.mkdtempSync(os.tmpdir() + '/odlar-'), bin = tmp + '/prog/odlar-server', site = tmp + '/site', mus = tmp + '/prog/musiqi'
fs.mkdirSync(tmp + '/prog'); fs.copyFileSync(new URL('../dist/odlar-server', import.meta.url), bin); fs.chmodSync(bin, 0o755)
fs.mkdirSync(site + '/data', {recursive: true}); fs.writeFileSync(site + '/index.html', '<!DOCTYPE html><head></head>salam'); fs.writeFileSync(site + '/a.js', 'let a=1')
const blob = Buffer.from(Array.from({length: 100000}, (_, i) => i * 7 & 255)), gz = zlib.gzipSync(blob); fs.writeFileSync(site + '/data/şəhər 1.bin', blob); fs.writeFileSync(site + '/data/x.bin.gz', gz); fs.writeFileSync(site + '/t.webp', 'x'); fs.writeFileSync(tmp + '/secret.txt', 'SECRET')
const env = {...process.env, LOCALAPPDATA: tmp + '/local'}
let p = spawn(bin, ['-server', '-dir', site], {env, stdio: ['ignore', 'pipe', 'ignore']}); await sleep(700)
const O = 'http://127.0.0.1:28471'
const req = (method, url, headers = {}, port = 28471, host = '127.0.0.1') => new Promise((res, rej) => { const r = http.request({host, port, method, path: url, headers}, x => { const b = []; x.on('data', d => b.push(d)); x.on('end', () => res({s: x.statusCode, h: x.headers, b: Buffer.concat(b), t: Buffer.concat(b).toString()})) }); r.on('error', rej); r.end() })
let r = await req('GET', '/')
ok(r.s === 200 && /salam/.test(r.t) && r.h['content-type'].startsWith('text/html') && r.h['cache-control'] === 'no-cache', 'index', r.h['content-type'])
r = await req('GET', '/a.js'); ok(r.h['content-type'].startsWith('text/javascript'), 'js mime'); r = await req('GET', '/t.webp'); ok(r.h['content-type'] === 'image/webp', 'webp mime')
r = await req('GET', '/data/' + encodeURIComponent('şəhər 1.bin')); ok(r.b.equals(blob), 'binary with az name')
r = await req('GET', '/data/x.bin.gz', {'accept-encoding': 'gzip'}); ok(r.b.equals(gz) && !r.h['content-encoding'] && r.h['content-type'] === 'application/gzip', 'pre-compressed file as is')
r = await req('GET', '/data/' + encodeURIComponent('şəhər 1.bin'), {range: 'bytes=1000-1999'}); ok(r.s === 206 && r.b.equals(blob.subarray(1000, 2000)) && r.h['content-range'] === 'bytes 1000-1999/100000', 'range')
r = await req('GET', '/yox.txt'); ok(r.s === 404, '404'); r = await req('GET', '/data'); ok(r.s === 404, 'no folder listing'); r = await req('POST', '/'); ok(r.s === 405, 'POST to a file refused')
const trav = ['/../secret.txt', '/..%2fsecret.txt', '/%2e%2e/secret.txt', '/data/../../secret.txt', '/..\\secret.txt', '/..%5csecret.txt', '//etc/passwd', '/%2fetc/passwd', '/data/%00', '/C:/Windows/win.ini', '/./../secret.txt']
const tr = await Promise.all(trav.map(u => req('GET', u))); ok(tr.every(x => !/SECRET|root:/.test(x.t) && x.s >= 300), 'traversal in files', tr.map(x => x.s).join(' '))
// music
ok(fs.existsSync(mus + '/oxu.txt') && fs.readFileSync(mus + '/oxu.txt', 'utf8').includes('mahnı'), 'musiqi folder and oxu.txt made next to the program')
r = await req('GET', '/api/musiqi'); ok(r.t.trim() === '[]', 'empty list', r.t.trim())
for (const [n, d] of [['Bakı gecələri.mp3', blob], ['b.OGG', 'oo'], ['c.m4a', 'x'], ['d.wav', 'x'], ['e.exe', 'x'], ['f.txt', 'x'], ['.gizli.mp3', 'x']]) fs.writeFileSync(mus + '/' + n, d)
fs.mkdirSync(mus + '/papka.mp3'); fs.symlinkSync(tmp + '/secret.txt', mus + '/link.mp3'); fs.copyFileSync(tmp + '/secret.txt', tmp + '/secret.mp3')
r = await req('GET', '/api/musiqi'); ok(JSON.stringify(JSON.parse(r.t).sort()) === JSON.stringify(['Bakı gecələri.mp3', 'b.OGG', 'c.m4a', 'd.wav'].sort()), 'music list', r.t.trim())
r = await req('GET', '/musiqi/' + encodeURIComponent('Bakı gecələri.mp3'), {range: 'bytes=0-9'}); ok(r.s === 206 && r.b.length === 10 && r.h['content-type'] === 'audio/mpeg', 'music file with range')
const mt = await Promise.all(['../secret.mp3', '..%2fsecret.mp3', '..%5csecret.mp3', '%2e%2e%2fsecret.mp3', 'link.mp3', 'e.exe', 'oxu.txt', 'papka.mp3', '.gizli.mp3', 'c.m4a:x.mp3', '%2ftmp%2fx.mp3', ''].map(u => req('GET', '/musiqi/' + u)))
ok(mt.every(x => !/SECRET/.test(x.t) && x.s >= 300), 'traversal in music', mt.map(x => x.s).join(' '))
// origin and host
const chk = async (m, u, h, want, name) => { const x = await req(m, u, h); ok(x.s === want, name, x.s) }
await chk('GET', '/', {host: 'evil.com'}, 403, 'foreign Host (DNS rebinding)'); await chk('GET', '/api/musiqi', {host: 'evil.com:28471'}, 403, 'foreign Host on api')
await chk('POST', '/api/lan/start', {origin: 'https://evil.com'}, 403, 'foreign Origin'); await chk('POST', '/api/lan/start', {}, 403, 'POST without Origin'); await chk('POST', '/api/lan/start', {origin: 'null'}, 403, 'Origin null')
await chk('GET', '/api/lan', {'sec-fetch-site': 'cross-site'}, 403, 'cross-site GET'); await chk('GET', '/api/lan/start', {}, 404, 'GET cannot start'); await chk('GET', '/musiqi/c.m4a', {'sec-fetch-site': 'cross-site', 'sec-fetch-mode': 'no-cors'}, 403, 'other site cannot embed music')
ok(!(await req('GET', '/api/lan', {origin: O})).h['access-control-allow-origin'], 'no CORS header')
// LAN relay
r = await req('GET', '/api/lan', {origin: O}); let j = JSON.parse(r.t); ok(j.on === false && j.port === 0 && j.addresses.length > 0, 'lan off', r.t.trim())
ok(await req('GET', '/', {}, 28470).then(() => false, () => true), 'nothing listens for LAN before start')
r = await req('POST', '/api/lan/start', {origin: O}); j = JSON.parse(r.t); ok(r.s === 200 && j.on && j.port === 28470, 'lan started', r.t.trim())
r = await req('POST', '/api/lan/start', {origin: O}); ok(JSON.parse(r.t).port === 28470, 'second start is harmless')
const ip = j.addresses[0]; r = await Promise.all(['/', '/api/musiqi', '/api/lan/stop', '/musiqi/c.m4a', '/oda', '/data/x.bin.gz'].map(u => req('GET', u, {}, 28470, ip))); ok(r.every(x => x.s === 404 && !/salam/.test(x.t)), 'LAN port shows nothing else', r.map(x => x.s).join(' '))
ok(await req('GET', '/', {}, 28471, ip).then(() => false, () => true), 'game server not reachable from the LAN address')
const ws = (origin = O, h = ip) => new Promise((res, rej) => { const w = new WebSocket(`ws://${h}:28470/oda`, {origin}); w.got = []; w.on('message', d => w.got.push(JSON.parse(d))); w.on('open', () => res(w)); w.on('error', rej); w.on('unexpected-response', (_, x) => rej(new Error('' + x.statusCode))) })
ok(await ws('https://evil.com').then(() => '', e => e.message) === '403', 'relay refuses foreign pages'); const a = await ws(), b = await ws('http://127.0.0.1:17843'), S = (w, ...m) => w.send(JSON.stringify(m))
S(b, 's', 'T1'); await sleep(50); S(a, 'p', 'T1', 'salam ə'); S(a, 'p', 'T2', 'başqa'); await sleep(100); ok(JSON.stringify(b.got) === '[["m","T1","salam ə"]]' && a.got.length === 0, 'relay passes only listened topics', JSON.stringify(b.got))
S(b, 'u', 'T1'); await sleep(50); S(a, 'p', 'T1', 'x'); a.send('garbage'); a.send('{"a":1}'); a.send('["p"]'); await sleep(100); ok(b.got.length === 1 && a.readyState === 1, 'stop listening, garbage ignored')
const more = []; for (let i = 0; i < 4; i++) more.push(await ws()); ok(await ws().then(() => '', e => e.message) === '503', 'connection limit')
let closed = false; a.on('close', () => closed = true); a.on('error', () => {}); a.send('x'.repeat(300000)); await sleep(200); ok(closed, 'huge message closes the client')
closed = false; more[0].on('close', () => closed = true); for (let i = 0; i < 200; i++) S(more[0], 'p', 'T9', 'x'); await sleep(200); ok(closed, 'flood closes the client')
closed = false; b.on('close', () => closed = true); r = await req('POST', '/api/lan/stop', {origin: O}); await sleep(200); ok(!JSON.parse(r.t).on && closed && await req('GET', '/', {}, 28470).then(() => false, () => true), 'lan stopped, clients closed')
// port taken: next one; embedded files; etag
const p2 = spawn(bin, ['-server'], {env, stdio: ['ignore', 'pipe', 'ignore']}); let out = ''; p2.stdout.on('data', d => out += d); await sleep(700); ok(out.trim() === 'http://127.0.0.1:17843', 'port taken: next one', out.trim())
r = await req('GET', '/', {}, 17843); ok(r.s === 200 && r.h.etag, 'embedded files', r.h.etag); r = await req('GET', '/', {'if-none-match': r.h.etag}, 17843); ok(r.s === 304, 'unchanged: 304')
p.kill(); p2.kill(); fs.rmSync(tmp, {recursive: true}); console.log(bad ? bad + ' FAILED' : 'ALL PASSED'); process.exit(bad ? 1 : 0)

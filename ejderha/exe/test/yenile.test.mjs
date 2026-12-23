// Tests of the in-game update on Linux: node yenile.test.mjs   (builds two small versions of the server)
import http from 'node:http'
import fs from 'node:fs'
import os from 'node:os'
import crypto from 'node:crypto'
import {spawn, execSync} from 'node:child_process'
let bad = 0
const ok = (c, name, extra = '') => { console.log((c ? 'PASS ' : 'FAIL ') + name + (extra !== '' ? '  [' + extra + ']' : '')); if (!c) bad++ }
const sleep = ms => new Promise(r => setTimeout(r, ms)), tmp = fs.mkdtempSync(os.tmpdir() + '/odlar-yen-'), cwd = new URL('..', import.meta.url).pathname
const env = {...process.env, GOFLAGS: '-mod=mod', CGO_ENABLED: '0', LOCALAPPDATA: tmp + '/local'}
for (const v of ['2.9.0', '2.10.0']) execSync(`go build -p 2 -ldflags "-s -w -X main.version=${v}-abc" -o ${tmp}/s${v} .`, {cwd, env})
const next = fs.readFileSync(tmp + '/s2.10.0'), sha = b => crypto.createHash('sha256').update(b).digest('hex')
let man = {}, mode = 'ok', hits = []
const up = http.createServer((q, r) => { hits.push(q.url)
  if (q.url === '/r/versiya.json') { if (mode === '404') { r.statusCode = 404; return r.end('x') } if (mode === 'junk') return r.end('<html>'); return r.end(JSON.stringify(man)) }
  if (q.url === '/r/oyun.bin') { if (mode === 'redir') { r.writeHead(302, {location: '/cdn/oyun.bin'}); return r.end() } if (mode === 'cut') { r.writeHead(200, {'content-length': next.length}); r.write(next.subarray(0, 1e6)); return setTimeout(() => r.destroy(), 100) } return r.end(next) }
  if (q.url === '/cdn/oyun.bin') return r.end(next)
  if (q.url === '/r/html.bin') return r.end('<html>x</html>')
  r.statusCode = 404; r.end() }).listen(28999, '127.0.0.1')
const O = 'http://127.0.0.1:28473', j = async (m, u, h = {}) => { const r = await fetch(O + u, {method: m, headers: m === 'POST' ? {origin: O, ...h} : h}); return r.ok ? r.json() : r.status }
const run = async (src = 'http://127.0.0.1:28999/r/versiya.json') => { const d = fs.mkdtempSync(tmp + '/p-'), exe = d + '/oyun'; fs.copyFileSync(tmp + '/s2.9.0', exe); fs.chmodSync(exe, 0o755); const p = spawn(exe, ['-server', '-port', '28473', '-yenile', src], {env, stdio: 'ignore'}); await sleep(500); return {d, exe, p, end: async () => { p.kill('SIGKILL'); await sleep(150) }} }
const wait = async (f, ms = 15000) => { const t = Date.now(); let i; while (Date.now() - t < ms) { try { i = await j('GET', '/api/yenile'); if (f(i)) return i } catch {} await sleep(80) } return i }
const settled = i => !['', 'yoxlanir', 'endirilir'].includes(i.hal), good = () => ({surum: '2.10.0', fayl: 'oyun.bin', sha256: sha(next), olcu: next.length, qeyd: ['bir', 'iki']})
let s = await run(), i
ok((await j('GET', '/api/yenile')).cari === '2.9.0', 'current version')
ok(await j('POST', '/api/yenile/qur', {origin: 'http://evil.com'}) === 403, 'another site cannot start an update')
man = good(); mode = '404'; await j('POST', '/api/yenile/yoxla'); i = await wait(settled); ok(i.hal === 'son' && !!i.mesaj, 'no release yet', i.mesaj)
mode = 'junk'; await j('POST', '/api/yenile/yoxla'); i = await wait(q => q.hal === 'xeta'); ok(i.hal === 'xeta', 'broken information refused', i.mesaj)
mode = 'ok'; man = {...good(), surum: '2.9.0'}; await j('POST', '/api/yenile/yoxla'); i = await wait(q => q.hal === 'son'); ok(i.hal === 'son', 'same version: nothing to do', i.mesaj)
man = {...good(), surum: '2.8.9'}; await j('POST', '/api/yenile/yoxla'); await sleep(300); await j('POST', '/api/yenile/qur'); await sleep(300); i = await j('GET', '/api/yenile'); ok(i.hal === 'son', 'older version is not installed', i.hal)
for (const f of ['../x.exe', 'http://evil.com/x.exe', '//evil.com/x', 'a/b', '', '.x', '%2e%2e%2fx']) { man = {...good(), fayl: f}; await j('POST', '/api/yenile/yoxla'); await sleep(150); i = await wait(settled); ok(i.hal === 'xeta', 'file name refused: ' + JSON.stringify(f)) }
man = {...good(), sha256: 'a'.repeat(64)}; await j('POST', '/api/yenile/yoxla'); await wait(q => q.hal === 'yeni'); await j('POST', '/api/yenile/qur'); i = await wait(q => q.hal === 'xeta'); ok(i.hal === 'xeta' && sha(fs.readFileSync(s.exe)) === sha(fs.readFileSync(tmp + '/s2.9.0')) && !fs.existsSync(s.exe + '.yeni'), 'wrong checksum: old game untouched', i.mesaj)
man = {...good(), olcu: 5000}; await j('POST', '/api/yenile/yoxla'); await wait(q => q.hal === 'yeni'); await j('POST', '/api/yenile/qur'); i = await wait(q => q.hal === 'xeta'); ok(i.hal === 'xeta', 'larger than announced: stopped', i.mesaj)
const ht = '<html>x</html>'; man = {...good(), fayl: 'html.bin', sha256: sha(ht), olcu: ht.length}; await j('POST', '/api/yenile/yoxla'); await wait(q => q.hal === 'yeni'); await j('POST', '/api/yenile/qur'); i = await wait(q => q.hal === 'xeta'); ok(i.hal === 'xeta', 'not a program: refused', i.mesaj)
man = good(); mode = 'cut'; await j('POST', '/api/yenile/yoxla'); await wait(q => q.hal === 'yeni'); await j('POST', '/api/yenile/qur'); i = await wait(q => q.hal === 'xeta'); ok(i.hal === 'xeta' && fs.existsSync(s.exe), 'connection cut: old game stays', i.mesaj)
mode = 'redir'; await j('POST', '/api/yenile/yoxla'); i = await wait(q => q.hal === 'yeni'); ok(i.yeni === '2.10.0' && i.qeyd.length === 2, 'new version found: 2.10 > 2.9'); await j('POST', '/api/yenile/qur')
i = await wait(q => q.cari === '2.10.0'); ok(i && i.cari === '2.10.0', 'updated through a redirect and started again', i && i.cari); ok(sha(fs.readFileSync(s.exe)) === sha(next), 'new file in place'); await sleep(200); ok(!fs.existsSync(s.exe + '.kohne') && !fs.existsSync(s.exe + '.yeni'), 'no leftovers after the restart'); await s.end()
s = await run(''); i = await j('GET', '/api/yenile'); ok(i.var === false, 'no source: button can explain it'); await j('POST', '/api/yenile/yoxla'); await sleep(200); ok((await j('GET', '/api/yenile')).hal === '', 'no source: no request'); await s.end()
up.close(); fs.rmSync(tmp, {recursive: true, force: true}); console.log(bad ? bad + ' FAILED' : 'ALL PASS'); process.exit(bad ? 1 : 0)

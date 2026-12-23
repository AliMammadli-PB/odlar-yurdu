// ===================== ŞƏBƏKƏ: iki nəfərlik oyun və bas-danış =====================
// Needs NETLIB (exe/vendor/net-lib.js) loaded before the game source.
// Signalling: internet = public Nostr relays (SDP encrypted with a key made from the room code);
// LAN = the WebSocket relay inside the .exe. Game data and voice then go directly between the two players.
const NET=(()=>{
  const VER=2;                                   // protocol version, both players must have the same
  const RELAYS=['wss://relay.primal.net','wss://relay.snort.social','wss://relay.nostr.net','wss://nostr-pub.wellorder.net','wss://nostr.data.haus','wss://relay.ditto.pub','wss://nostr.azzamo.net','wss://nostrelay.circum.space'];
  const STUN=['stun:stun.l.google.com:19302','stun:stun1.l.google.com:19302','stun:stun.cloudflare.com:3478'];
  const ABC='ACDEFGHJKMNPQRTUXY346789';          // no 0/O, 1/I/L, 2/Z, 5/S, 8/B pairs, no W and V (not on az keyboards / sounds alike)
  const LAN_PORT=28470, SILENT=5000, LOST=22000, FIND=25000, HARD=60000, EVMAX=200000;
  const T={
    opening:'Otaq açılır…',finding:'Otaq axtarılır…',found:'Yoldaş tapıldı, qoşulur…',on:'Yoldaş qoşuldu',back:'Əlaqə bərpa olundu',
    lost:'Əlaqə kəsildi, yenidən qoşulur…',lostEnd:'Əlaqə bərpa olunmadı',left:'Otaqdan çıxdın',
    peerLeft:'Yoldaş çıxdı. Otaq hələ açıqdır',hostLeft:'Ev sahibi otağı bağladı',full:'Otaq doludur: burada artıq iki nəfər oynayır',
    noRoom:'Otaq tapılmadı. Kodu, yoldaşının otağı açıq saxladığını və hər iki kompüterin saatını yoxla',badCode:'Kod 6 işarədən ibarət olmalıdır',
    noRelay:'Əlaqə serverlərinə qoşulmaq olmadı. İnterneti yoxla və ya LAN rejimini seç',relayGone:'Əlaqə serverləri cavab vermir, yenidən cəhd edilir…',
    noDirect:'Birbaşa əlaqə qurmaq mümkün olmadı: modem, mobil internet və ya VPN bunu bloklayır. Eyni şəbəkədə (Wi‑Fi, Radmin VPN) LAN rejimini seçin',
    retry:'Birbaşa əlaqə alınmadı, bir də yoxlanır…',lanExe:'LAN rejimi yalnız oyunun .exe versiyasında işləyir',
    noLan:'Bu kompüter heç bir şəbəkəyə qoşulmayıb',
    lanNone:'Bu ünvanda otaq tapılmadı. IP ünvanını və Windows Firewall icazəsini yoxla',ver:'Oyunun versiyaları fərqlidir. Hər iki kompüterdə eyni versiya olmalıdır',
    noRtc:'Bu pəncərədə WebRTC işləmir',away:'Yoldaş pəncərəni gizlədib',here:'Yoldaş oyuna qayıtdı',
    micNo:'Mikrofona icazə verilmədi. Windows: Parametrlər → Məxfilik → Mikrofon',micNone:'Mikrofon tapılmadı',micBusy:'Mikrofonu açmaq olmadı, başqa proqram işlədə bilər'};

  const now=()=>performance.now(),sleep=ms=>new Promise(r=>setTimeout(r,ms));
  const lib=()=>typeof NETLIB!=='undefined'?NETLIB:globalThis.NETLIB;
  const hex=b=>Array.from(b,x=>x.toString(16).padStart(2,'0')).join('');
  const call=(f,...a)=>{if(typeof f==='function')try{f(...a)}catch(e){console.error('NET callback',e)}};
  // stays the same after a page reload, so a returning player replaces their own dead connection
  const rnd=()=>hex(crypto.getRandomValues(new Uint8Array(8)));
  const GID=(()=>{try{return sessionStorage.getItem('odlar.gid')||(g=>(sessionStorage.setItem('odlar.gid',g),g))(rnd())}catch(_){return rnd()}})();

  let S=null,gen=0,state='off',text='';
  const set=(st,tx)=>{if(st===state&&tx===text)return;state=st;text=tx||'';call(api.onState,state,text)};
  const say=tx=>{text=tx;call(api.onState,state,tx)};           // a message without a change of state
  const fail=tx=>Object.assign(new Error(tx),{net:true});

  // ---------- room codes ----------
  const newCode=()=>{let c='';const b=new Uint8Array(1);while(c.length<6){crypto.getRandomValues(b);if(b[0]<240)c+=ABC[b[0]%ABC.length]}return c};
  const cleanCode=t=>[...String(t).toUpperCase().replace(/B/g,'8').replace(/V/g,'U')].filter(c=>ABC.includes(c)).join('');
  const address=t=>{const m=String(t).trim().replace(/^\w+:\/\//,'').replace(/\/.*$/,'').match(/^(localhost|[a-z0-9-]+(?:\.[a-z0-9-]+)+)(?::(\d{2,5}))?$/i);return m&&{ip:m[1],port:+(m[2]||LAN_PORT)}};
  // slow on purpose: the relays see only values made from the code, and guessing codes against them must be expensive
  const secrets=async code=>{const e=new TextEncoder(),k=await crypto.subtle.importKey('raw',e.encode(code),'PBKDF2',false,['deriveBits']);
    const b=new Uint8Array(await crypto.subtle.deriveBits({name:'PBKDF2',hash:'SHA-256',salt:e.encode('odlar-yurdu/net/'+VER),iterations:250000},k,384));return{room:hex(b.subarray(0,16)),pass:hex(b.subarray(16))}};
  const exeApi=async(method,path)=>{const r=await fetch(path,{method,cache:'no-store'});if(!r.ok)throw new Error(path+' '+r.status);return r.json()};

  // ---------- a session: one Trystero room, at most one accepted player ----------
  function open(o){                                              // o: {host,lan,urls,room,pass}
    const s={...o,links:new Map(),peer:null,found:false,fails:0,lostAt:0,t0:now(),relayOk:now(),sid:rnd(),psid:'',out:[],outN:0,got:0,dead:false};
    // only to notice that the other side answered, for exact messages
    class PC extends RTCPeerConnection{setRemoteDescription(d){if(!s.dead&&!s.found){s.found=true;s.foundAt=now();if(S===s&&(state==='waiting'||state==='connecting'))set('connecting',T.found)}return super.setRemoteDescription(d)}}
    enter(s,PC);s.PC=PC;s.timer=setInterval(()=>tick(s),500);s.tickAt=now();return s}
  function enter(s,PC){
    const L=lib(),cfg={appId:'odlar-yurdu-baku',identity:'none',password:s.pass,rtcPolyfill:PC,relayConfig:{urls:s.urls,warnOnRelayFailure:false},
      trickleIce:false,                                          // one message per side: public relays limit the rate
      rtcConfig:{iceServers:s.lan?[]:[{urls:STUN}]}};
    const room=s.room_=(s.lan?L.joinLan:L.joinNet)(cfg,s.room);
    s.hello=room.makeAction('salam');
    s.hello.onMessage((d,{peerId})=>{if(!s.dead&&d)greeted(s,s.links.get(peerId)||link(s,peerId),d)});
    room.onPeerJoin(({peerId})=>{if(!s.dead)link(s,peerId)});
    room.onPeerLeave(({peerId})=>{const k=s.links.get(peerId);if(k)unlink(s,k)});
    room.onPeerStream((st,{peerId})=>{const k=s.links.get(peerId);if(k&&!s.dead){k.stream=st;if(k===s.peer)hear(k)}});
    room.onError(e=>{if(!s.dead)trouble(s,e)})}
  function link(s,id){
    const pc=s.room_.getPeers()[id]?.connection;if(!pc)return null;
    const old=s.links.get(id);if(old){if(old.pc===pc)return old;unlink(s,old)}
    const k={id,pc,q:[],rx:now(),seq:0,rseq:-1,clock:[],rtt:0,off:null,talk:false,away:false};s.links.set(id,k);
    k.st=pc.createDataChannel('hal',{negotiated:true,id:200,ordered:false,maxRetransmits:0});k.st.binaryType='arraybuffer';
    k.ev=pc.createDataChannel('is',{negotiated:true,id:201});
    k.st.onmessage=e=>{if(!s.dead)packet(s,k,e.data)};
    k.ev.onmessage=e=>{if(s.dead)return;k.rx=now();let m;try{m=JSON.parse(e.data)}catch(_){return}control(s,k,m)};
    k.ev.onopen=()=>{for(const m of k.q.splice(0))k.ev.send(m)};
    s.hello.send({h:s.host?1:0,v:VER,g:GID,i:s.sid,p:s.psid,n:s.got},{target:id}).catch(()=>{});   // our channels exist now, so the other side may use them
    return k}
  function unlink(s,k){
    if(s.links.get(k.id)===k)s.links.delete(k.id);for(const c of[k.st,k.ev]){c.onmessage=c.onopen=null;try{c.close()}catch(_){}}
    if(k.el){k.el.srcObject=null;k.el=null}
    if(k===s.peer){s.peer=null;if(!s.dead)k.bye?gone(s):lose(s)}}
  const ctl=(k,m)=>{if(!k)return false;const j=JSON.stringify(m);if(k.ev.readyState==='open'){try{k.ev.send(j);return true}catch(_){return false}}if(k.ev.readyState==='connecting'){k.q.push(j);return true}return false};

  function greeted(s,k,d){
    if(!k)return;
    if(!s.host){if(d.h&&d.v!==VER)end(s,T.ver);return}           // the guest then waits for 'ok' from the host
    if(d.h)return;
    if(d.v!==VER)return void ctl(k,{t:'ver'});
    const p=s.peer;
    if(p&&p!==k){const free=p.gid===d.g||state!=='on'||now()-p.rx>2500||p.pc.connectionState!=='connected';
      if(!free)return void ctl(k,{t:'dolu'});
      s.peer=null;p.bye=true;unlink(s,p)}
    k.gid=d.g;const a=s.psid===d.i&&d.p===s.sid?1:0;ctl(k,{t:'ok',a,i:s.sid,n:s.got});up(s,k,{a,i:d.i,n:d.n})}
  function control(s,k,m){
    if(m.t==='ok'&&!s.host)return up(s,k,m);
    if((m.t==='dolu'||m.t==='ver')&&!s.host&&s.peer!==k)return end(s,m.t==='dolu'?T.full:T.ver);
    if(m.t==='bye'){k.bye=true;if(k===s.peer){s.peer=null;gone(s)}return}
    if(k!==s.peer)return;
    if(m.t==='e'){if(m.n>s.got){s.got=m.n;call(api.onEvent,m.d)}}
    else if(m.t==='k')k.talk=!!m.v;
    else if(m.t==='g'){k.away=!!m.v;if(state==='on')set('on',k.away?T.away:T.here)}}
  // d: {a: 1 = the same game goes on (the host decides), i: id of the other side's session, n: number of the last event it got}
  function up(s,k,d){
    if(s.peer===k&&state==='on')return;
    const again=!!d.a;if(again)acked(s,d.n);else{s.psid=d.i;s.out=[];s.outN=s.got=0}
    s.peer=k;s.lostAt=0;k.rx=now();set('on',again?T.back:T.on);
    if(document.hidden)ctl(k,{t:'g',v:1});
    for(const[n,e]of s.out)ctl(k,{t:'e',n,d:e});                 // same session: send what was lost with the old connection
    k.s=s;for(let i=0;i<6;i++)setTimeout(()=>ping(k),i*120);
    if(k.stream)hear(k);if(mic)giveMic(s,k);applyTalk();
    if(s.ok){s.ok();s.ok=s.no=null}}
  const acked=(s,n)=>{while(s.out.length&&s.out[0][0]<=n)s.out.shift()};
  const forget=s=>{s.psid='';s.out=[];s.lostAt=0};
  function lose(s){if(!s.lostAt)s.lostAt=now();s.found=false;set('lost',T.lost);applyTalk()}
  function gone(s){                                              // the other player left on purpose
    forget(s);s.found=false;if(s.host){set('waiting',T.peerLeft);applyTalk()}else end(s,T.hostLeft)}
  function end(s,tx){if(s.dead)return;const no=s.no;s.ok=s.no=null;close(s);if(S===s){S=null;dropMic()}set('off',tx);if(no)no(fail(tx))}
  async function close(s,wait=90){
    if(s.dead)return s.closing;s.dead=true;clearInterval(s.timer);
    return s.closing=(async()=>{let any=false;for(const k of s.links.values()){any=true;ctl(k,{t:'bye'});if(k.el){k.el.srcObject=null;k.el=null}}
      if(any&&wait)await sleep(wait);await Promise.race([Promise.resolve(s.room_.leave()).catch(()=>{}),sleep(1500)]);
      if(s.host&&s.lan)await exeApi('POST','/api/lan/stop').catch(()=>{})})()}
  async function trouble(s,e){
    if(e.code!=='peer-connect-failed'||s.peer||S!==s)return;
    if(s.host){s.found=false;set(s.lostAt?'lost':'waiting',T.noDirect);return}
    if(s.lostAt)return;
    if(++s.fails>1)return end(s,T.noDirect);
    set('connecting',T.retry);s.found=false;s.t0=now();const r=s.room_;await Promise.race([r.leave().catch(()=>{}),sleep(1500)]);if(!s.dead)enter(s,s.PC)}
  const socketsUp=s=>{const m=lib().sockets();return s.urls.some(u=>m[u]?.readyState===1)};
  async function relaysUp(s,ms){for(const t=now();now()-t<ms;await sleep(60)){if(s.dead)return false;if(socketsUp(s))return true}return false}

  function tick(s){
    const t=now(),late=t-s.tickAt>2500;s.tickAt=t;const k=s.peer;
    if(k){
      if(late)k.rx=t;                                            // we were frozen (loading, breakpoint), not the friend
      if((s.n=(s.n||0)+1)%2===0)ping(k);
      if(t-k.rx>SILENT){if(state==='on')lose(s)}
      else if(state==='lost'){s.lostAt=0;set('on',T.back);applyTalk()}}
    if(s.lostAt&&t-s.lostAt>LOST){
      if(!s.host)return end(s,T.lostEnd);
      forget(s);if(k){s.peer=null;unlink(s,k)}set('waiting',T.lostEnd+'. Otaq hələ açıqdır');applyTalk()}
    if(!s.host&&s.ok){                                           // guest still joining
      if(!s.found&&t-s.t0>FIND)return end(s,s.lan?T.lanNone:T.noRoom);
      if(t-s.t0>HARD)return end(s,T.noDirect)}
    if(state!=='on'){if(socketsUp(s)){s.relayOk=t;if(s.relayBad){s.relayBad=false;if(state==='waiting')set('waiting',s.hint)}}
      else if(state==='waiting'&&t-s.relayOk>9000&&!s.relayBad){s.relayBad=true;set('waiting',T.relayGone)}}}

  // ---------- fast packets: [kind u32][seq u32][time f64] + body ----------
  const head=(kind,seq,extra)=>{const b=new ArrayBuffer(16+extra);new Uint32Array(b,0,2).set([kind,seq]);new Float64Array(b,8,1)[0]=now();return b};
  const shoot=(k,b)=>{if(k&&k.st.readyState==='open'&&k.st.bufferedAmount<65536)try{k.st.send(b);return true}catch(_){}return false};
  const ping=k=>shoot(k,head(1,k.s.got,0));                    // pings also carry the number of the last event received
  function packet(s,k,b){
    if(!(b instanceof ArrayBuffer)||b.byteLength<16)return;const t=now(),[kind,seq]=new Uint32Array(b,0,2),sent=new Float64Array(b,8,1)[0];k.rx=t;
    if(k===s.peer&&kind===1)acked(s,seq);
    if(kind===1){const r=head(2,0,8);new Float64Array(r,16,1)[0]=sent;shoot(k,r)}
    else if(kind===2&&b.byteLength>=24){const rtt=t-new Float64Array(b,16,1)[0];if(!(rtt>=0&&rtt<20000))return;
      k.clock.push({rtt,off:sent+rtt/2-t});if(k.clock.length>16)k.clock.shift();
      const c=[...k.clock].sort((a,b)=>a.rtt-b.rtt);k.off=c[0].off;const l=k.clock.slice(-5).map(x=>x.rtt).sort((a,b)=>a-b);k.rtt=l[l.length>>1]}
    else if(kind===0&&k===s.peer){if(seq<=k.rseq)return;k.rseq=seq;        // late packet: a newer one was already used
      call(api.onPeerState,new Float32Array(b,16,(b.byteLength-16)>>2),k.off===null?k.rtt/2:Math.min(5000,Math.max(0,t+k.off-sent)))}}

  // ---------- voice ----------
  let mic=null,micP=null,micGen=0,held=false,talking=false,volume=1,micFailAt=-1e9;
  function micInit(){
    if(mic&&mic.track.readyState==='live')return Promise.resolve(true);if(micP)return micP;const g=micGen;
    const md=navigator.mediaDevices,p=micP=(async()=>{try{
      if(!md||!md.getUserMedia)throw{name:'NotFoundError'};
      const st=await md.getUserMedia({audio:{echoCancellation:true,noiseSuppression:true,autoGainControl:true,channelCount:1},video:false}),track=st.getAudioTracks()[0];
      if(g!==micGen){st.getTracks().forEach(t=>t.stop());return false}
      track.enabled=false;mic={st,track};track.onended=()=>{if(mic&&mic.track===track){mic=null;applyTalk()}};
      if(S&&S.peer)giveMic(S,S.peer);return true}
      catch(e){micFailAt=now();if(g===micGen)say(e.name==='NotAllowedError'||e.name==='SecurityError'?T.micNo:e.name==='NotFoundError'||e.name==='OverconstrainedError'?T.micNone:T.micBusy);return false}
      finally{if(micP===p)micP=null}})();
    return p.then(ok=>{applyTalk();return ok})}
  function dropMic(){micGen++;micP=null;held=talking=false;if(mic){mic.track.onended=null;mic.st.getTracks().forEach(t=>t.stop());mic=null}}
  function giveMic(s,k){if(!mic||k.micTrack===mic.track)return;const old=k.micTrack;k.micTrack=mic.track;
    (old?s.room_.replaceTrack(old,mic.track,{target:k.id}):s.room_.addStream(mic.st,{target:k.id})).catch(e=>{k.micTrack=null;console.warn('NET mic',e)})}
  function applyTalk(){
    const want=held&&state==='on'&&!!(S&&S.peer);
    if(want&&!mic&&!micP&&now()-micFailAt>1500)micInit();
    const t=want&&!!mic;if(mic)mic.track.enabled=t;
    if(t!==talking){talking=t;if(S&&S.peer)ctl(S.peer,{t:'k',v:t?1:0})}return talking}
  function hear(k){const a=k.el||(k.el=new Audio());a.autoplay=true;a.volume=volume;if(a.srcObject!==k.stream)a.srcObject=k.stream;
    a.play().catch(()=>{const go=()=>{removeEventListener('pointerdown',go);removeEventListener('keydown',go);if(k.el)k.el.play().catch(()=>{})};addEventListener('pointerdown',go);addEventListener('keydown',go)})}
  const inbound=k=>k&&k.pc.getReceivers().find(r=>r.track&&r.track.kind==='audio');
  let lvl=0,lvlAt=0;
  function peerLevel(){const t=now();if(t-lvlAt<25)return lvl;const dt=Math.min(500,t-lvlAt);lvlAt=t;let v=0;const k=S&&S.peer;
    if(k&&k.talk&&state==='on')try{const c=inbound(k)?.getSynchronizationSources()[0];if(c&&performance.timeOrigin+t-c.timestamp<600)v=Math.min(1,(c.audioLevel||0)*2.5)}catch(_){}
    return lvl=v>lvl?v:Math.max(v,lvl-dt/300)}

  // ---------- public API ----------
  async function begin(g,o){const s=S=open(o);
    if(!await relaysUp(s,s.lan?6000:12000)){if(g===gen)end(s,s.lan?T.lanNone:T.noRelay);throw fail(s.lan?T.lanNone:T.noRelay)}
    if(g!==gen)throw fail(T.left);s.relayOk=now();return s}
  const ready=()=>{if(typeof RTCPeerConnection==='undefined'||!lib()||!crypto.subtle){set('off',T.noRtc);throw fail(T.noRtc)}};
  const wrong=tx=>{set('off',tx);throw fail(tx)};
  async function host({lan=false}={}){
    await leave(true);const g=++gen;ready();set('connecting',T.opening);let code,o,addrs;
    if(lan){let r;try{r=await exeApi('POST','/api/lan/start')}catch(_){return wrong(T.lanExe)}
      addrs=(r.addresses||[]).map(a=>r.port===LAN_PORT?a:a+':'+r.port);code=addrs[0];if(!code){exeApi('POST','/api/lan/stop').catch(()=>{});return wrong(T.noLan)}
      o={host:true,lan:true,urls:[`ws://127.0.0.1:${r.port}/oda`],room:'lan',pass:'lan'}}
    else{code=newCode();o={host:true,lan:false,urls:api.relays||RELAYS,...await secrets(code)}}
    if(g!==gen)throw fail(T.left);
    const s=await begin(g,o);api.code=code;s.hint=lan?`Yoldaşın bu ünvanı yazsın: ${code}. Windows Firewall soruşsa, icazə ver`:`Yoldaşın bu kodu yazsın: ${code}`;if(state==='connecting'&&!s.found)set('waiting',s.hint);
    return lan?{code,lanAddresses:addrs}:{code}}
  async function join(where){
    await leave(true);const g=++gen;ready();const a=address(where),code=a?'':cleanCode(where);if(!a&&code.length!==6)return wrong(T.badCode);
    set('connecting',T.finding);
    const o=a?{host:false,lan:true,urls:[`ws://${a.ip}:${a.port}/oda`],room:'lan',pass:'lan'}:{host:false,lan:false,urls:api.relays||RELAYS,...await secrets(code)};
    if(g!==gen)throw fail(T.left);
    let s;const done=new Promise((ok,no)=>{o.ok=ok;o.no=no});done.catch(()=>{});
    s=await begin(g,o);s.t0=now();api.code=a?a.ip+(a.port===LAN_PORT?'':':'+a.port):code;await done}
  async function leave(quiet){gen++;const s=S;S=null;dropMic();
    if(s){const no=s.no;s.ok=s.no=null;const c=close(s);if(no)no(fail(T.left));if(quiet!==true)set('off',T.left);else state='off';await c}
    else if(quiet!==true&&state!=='off')set('off',T.left)}
  async function stats(){const k=S&&S.peer;if(!k)return null;const o={rtt:k.rtt,audioEnergy:0,audioLevel:0,audioPackets:0,local:'',remote:''},m=new Map();(await k.pc.getStats()).forEach(r=>m.set(r.id,r));
    for(const r of m.values()){if(r.type==='inbound-rtp'&&r.kind==='audio'){o.audioEnergy=r.totalAudioEnergy||0;o.audioLevel=r.audioLevel||0;o.audioPackets=r.packetsReceived||0}
      if(r.type==='transport'&&r.selectedCandidatePairId){const p=m.get(r.selectedCandidatePairId),l=m.get(p?.localCandidateId),q=m.get(p?.remoteCandidateId);o.local=l?`${l.candidateType} ${l.protocol} ${l.port}`:'';o.remote=q?`${q.candidateType} ${q.protocol} ${q.port}`:''}}return o}

  const release=()=>{if(held){held=false;applyTalk()}};
  addEventListener('blur',release);                              // the key-up is lost with the focus: never leave the microphone open
  document.addEventListener('visibilitychange',()=>{if(document.hidden)release();if(S&&S.peer)ctl(S.peer,{t:'g',v:document.hidden?1:0})});
  const quit=()=>{const s=S;if(s){S=null;close(s,0)}};
  addEventListener('pagehide',quit);addEventListener('odlar-bagla',quit);   // the .exe sends 'odlar-bagla' just before its window closes

  const api={
    onState:null,onPeerState:null,onEvent:null,code:'',relays:null,
    host,join,leave:()=>leave(),stats,micInit,
    get state(){return state},get text(){return text},get isHost(){return!!(S&&S.host)},get ping(){return Math.round(S&&S.peer?S.peer.rtt:0)},
    sendState(f){const k=S&&S.peer;if(!k)return false;const b=head(0,++k.seq,f.length*4);new Float32Array(b,16).set(f);return shoot(k,b)},
    sendEvent(d){const s=S;if(!s||!s.psid||(state!=='on'&&state!=='lost'))return false;const j=JSON.stringify(d);if(j===undefined||j.length>EVMAX)return false;
      const n=++s.outN;s.out.push([n,JSON.parse(j)]);if(s.out.length>512)s.out.shift();if(s.peer)ctl(s.peer,{t:'e',n,d});return true},
    talk(v){held=!!v;return applyTalk()},
    get talking(){return talking},get peerTalking(){const k=S&&S.peer;return!!(k&&k.talk&&state==='on')},get peerHidden(){return!!(S&&S.peer&&S.peer.away)},get peerLevel(){return peerLevel()},
    get voiceVolume(){return volume},set voiceVolume(v){volume=Math.min(1,Math.max(0,+v||0));const k=S&&S.peer;if(k&&k.el)k.el.volume=volume}
  };
  return api;
})();

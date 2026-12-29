#!/usr/bin/env node
// Opens a page (the site, or the game at /play/) in a private headless Chrome with the real GPU. Plain node, nothing to install.
//   node tools/webtest.mjs <folder | http address> <out prefix> [options]
//   node tools/webtest.mjs build/site shots/site --sizes 360x800,768x1024,1440x900,2560x1440 --full
//   node tools/webtest.mjs build/site shots/play --path play/ --game --sizes 1280x720 --do "wait 2; circle .5 .5 .15 3; shot bloom; hold .5 .5 2; shot ball"
//   node tools/webtest.mjs https://nearbycoder.github.io/ten-thousand-starlings/play/ shots/live --game --touch --sizes 360x800,844x390
// Options
//   --sizes WxH,...   default 1440x900. Sizes under 900 wide (or --touch) are a phone: touch, 2x pixels, a phone's name
//   --mouse           a mouse and no phone, also on a small size (to compare the two hands on one picture)
//   --sub name        serve the folder below /name/, as Pages does (default ten-thousand-starlings)     --path play/   open this page of it
//   --full            a picture of every screenful, top to bottom (out-1440-01.png ...)     --game   wait for window.__starlings (up to --timeout 90)
//   --ready "<js>"    wait until this is true     --motion   ask for reduced motion     --nojs   no JavaScript     --nogl   no WebGL     --dsf 1   pixel ratio
//   --do "<steps>"    steps split by ;  x and y are fractions of the window, seconds last:
//        wait s | move x y [s] | flick x y x2 y2 | circle x y r [s] [turns] | hold x y [s] | click x y | tap x y | drag x y x2 y2 [s]
//        key Enter [s] | scroll px | top <css selector> | press <css selector> | js <expression> (printed) | shot name | size WxH | fps [s]
//        until s <js expression> (wait until it is true, at most s seconds)
//   --credits [min]   play itself from the title to the credits (?autoplay=1, --speed 8), say how far it is every 15 s, fail when it fails, stands still for 4 minutes or needs more than min (45)
//        node tools/webtest.mjs build/site shots/auto --path play/ --game --credits 45 --speed 16 --sizes 1280x720
//   --allow a,b       console errors holding this text are fine     --jpg   pictures as jpg
// Prints one JSON line per size. Exit 0 clean, 1 for any console error, exception, failed request or sideways overflow, 2 never ready, 3 no real GPU.
import fs from 'fs'; import path from 'path'; import { chrome, serve, sleep, PHONE_UA, GPU, isSoft } from './chrome.mjs';
const argv = process.argv.slice(2), opt = (n, d = null) => { const i = argv.indexOf('--' + n); return i < 0 ? d : (argv[i + 1] ?? ''); }, has = n => argv.includes('--' + n);
if (argv.length < 2) { console.log(fs.readFileSync(new URL(import.meta.url), 'utf8').split('\n').filter(l => l.startsWith('//')).map(l => l.slice(3)).join('\n')); process.exit(2); }
const out = path.resolve(argv[1]); fs.mkdirSync(path.dirname(out), { recursive: true });
const srv = /^(https?|file):/.test(argv[0]) ? null : await serve(argv[0], opt('sub', 'ten-thousand-starlings')), url = (srv?.url ?? argv[0]) + opt('path', '') + (has('credits') ? (/\?/.test(argv[0] + opt('path', '')) ? '&' : '?') + `autoplay=1&direct=1&speed=${+opt('speed', 8) || 8}` : '');
const sizes = opt('sizes', '1440x900').split(',').map(s => s.split('x').map(Number)), allow = opt('allow', '').split(',').filter(Boolean), ext = has('jpg') ? '.jpg' : '.png';
const ready = opt('ready') ?? (has('game') ? '!!window.__starlings' : 'document.readyState==="complete"'), LIMIT = +opt('timeout', has('game') ? 90 : 20);
const C = await chrome({ width: sizes[0][0], height: sizes[0][1] }), { send, js } = C; let errors = [], logs = [], bytes = 0, code = 0;
const bad = t => { if (!allow.some(a => t.includes(a))) errors.push(t.slice(0, 500)); }, reqs = new Map();
C.on('Runtime.consoleAPICalled', d => { const t = d.args.map(a => a.value ?? a.description ?? '').join(' '); logs.push(d.type + ': ' + t); if (d.type === 'error' || d.type === 'assert') bad('console: ' + t); });
C.on('Runtime.exceptionThrown', d => bad('exception: ' + (d.exceptionDetails.exception?.description ?? d.exceptionDetails.text)));
C.on('Log.entryAdded', d => { logs.push('browser ' + d.entry.level + ': ' + d.entry.text + ' ' + (d.entry.url ?? '')); if (d.entry.level === 'error') bad('browser: ' + d.entry.text + ' ' + (d.entry.url ?? '')); });
C.on('Network.requestWillBeSent', d => reqs.set(d.requestId, d.request.url)); C.on('Network.loadingFinished', d => bytes += d.encodedDataLength);
C.on('Network.responseReceived', d => { if (d.response.status >= 400) bad(`request: ${d.response.status} ${d.response.url}`); });
C.on('Network.loadingFailed', d => { if (!d.canceled && d.errorText !== 'net::ERR_ABORTED') bad(`request: ${d.errorText} ${reqs.get(d.requestId) ?? ''}`); });
C.on('Inspector.targetCrashed', () => bad('the page crashed'));
if (has('nojs')) await send('Emulation.setScriptExecutionDisabled', { value: true });
if (has('nogl')) await C.early('HTMLCanvasElement.prototype.getContext=(g=>function(t,...a){return /webgl/.test(t)?null:g.call(this,t,...a)})(HTMLCanvasElement.prototype.getContext)');
if (has('motion')) await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-reduced-motion', value: 'reduce' }] });
let gpu = null;
for (let [W, H] of sizes) {
  const phone = !has('mouse') && (has('touch') || Math.min(W, H) < 700 && Math.max(W, H) < 1000), tag = `${out}-${W}`, dsf = +opt('dsf', phone ? 2 : 1); errors = []; logs = []; bytes = 0;
  const size = (w, h) => { W = w; H = h; return send('Emulation.setDeviceMetricsOverride', { width: w, height: h, deviceScaleFactor: dsf, mobile: phone }); };
  await size(W, H); await send('Emulation.setTouchEmulationEnabled', { enabled: phone, maxTouchPoints: phone ? 5 : 1 }); await send('Network.setUserAgentOverride', { userAgent: phone ? PHONE_UA : '', platform: phone ? 'Android' : '' });
  const t0 = Date.now(); await send('Page.navigate', { url }); let ok = has('nojs'); if (ok) await sleep(1500);
  while (!ok && Date.now() - t0 < LIMIT * 1000) { await sleep(100); ok = await js(`!!(location.href!=='about:blank'&&(${ready}))`) === true; }
  const readyAt = (Date.now() - t0) / 1000; if (!ok) { code = 2; bad(`never ready after ${LIMIT} s: ${ready}`); } gpu ??= await js(GPU);
  let px = W / 2, py = H / 2, down = false;
  const pt = async (kind, x, y) => { px = x; py = y; if (phone) { if (kind !== 'move' || down) await send('Input.dispatchTouchEvent', { type: { down: 'touchStart', up: 'touchEnd', move: 'touchMove' }[kind], touchPoints: kind === 'up' ? [] : [{ x, y, id: 1 }] }); } else await send('Input.dispatchMouseEvent', { type: { down: 'mousePressed', up: 'mouseReleased', move: 'mouseMoved' }[kind], x, y, button: kind === 'move' ? 'none' : 'left', buttons: down || kind === 'down' ? 1 : 0, clickCount: 1 }); if (kind !== 'move') down = kind === 'down'; };
  const glide = async (f, s) => { const n = Math.max(3, Math.round(s * 60)), t = Date.now(); for (let i = 1; i <= n; i++) { await pt('move', ...f(i / n)); const w = t + i * 1000 * s / n - Date.now(); if (w > 0) await sleep(w); } };
  const finger = async f => { if (phone && !down) { await pt('down', px, py); await f(); await pt('up', px, py); } else await f(); }, line = (a, b, c, d) => t => [(a + (c - a) * t) * W, (b + (d - b) * t) * H];
  const KEY = c => ({ code: c, key: /^Key/.test(c) ? c[3].toLowerCase() : /^Digit/.test(c) ? c[5] : c === 'Space' ? ' ' : c, windowsVirtualKeyCode: /^Key|^Digit/.test(c) ? c.charCodeAt(c.length - 1) : { Enter: 13, Escape: 27, Space: 32, Tab: 9, ArrowLeft: 37, ArrowUp: 38, ArrowRight: 39, ArrowDown: 40, End: 35, Home: 36 }[c] ?? 0, ...(c === 'Enter' ? { text: '\r' } : {}) });
  const shot = n => C.shot(`${tag}-${n}${ext}`, has('jpg') ? { quality: 88 } : {});
  if (has('credits') && ok) {
    const W0 = Date.now(), end = W0 + (+opt('credits') || 45) * 60000; let s = {}, told = 0, mark = '', moved = Date.now();
    while (Date.now() < end) {
      s = await js('window.__starlings||{}') ?? {}; if (s.done || s.contextLost || errors.some(e => e.includes('page crashed'))) break;
      const m = [s.phase, s.act, Math.floor(s.flock ?? 0), s.evenings, s.autopilot].join(); if (m !== mark) { mark = m; moved = Date.now(); } else if (Date.now() - moved > 240000) { bad('autoplay stands still: ' + m); break; }
      if (Date.now() - told > 15000) { told = Date.now(); console.log(`${((told - W0) / 60000).toFixed(1)} min  ${s.act} ${s.phase}  ${Math.round(s.flock ?? 0)} birds  evening ${s.evenings}  ${s.fps} fps  errors ${s.errors}  ${s.autopilot ?? ''}`); }
      await sleep(1000);
    }
    console.log(`autoplay ${s.done ? s.ok ? 'PASS' : 'FAIL' : 'NOT FINISHED'} after ${((Date.now() - W0) / 60000).toFixed(1)} min: ${s.autopilot ?? ''}`); if (!s.done || !s.ok) bad('autoplay did not reach the credits cleanly: ' + (s.lastError || s.autopilot || s.phase)); await shot('credits');
  }
  for (const step of opt('do', '').split(';').map(s => s.trim()).filter(Boolean)) {
    const [v, ...a] = step.split(/\s+/), n = a.map(Number), rest = step.slice(v.length + 1);
    if (v === 'wait') await sleep(n[0] * 1000); else if (v === 'until') { const what = rest.slice(a[0].length + 1), end = Date.now() + n[0] * 1000; let yes = false; while (!(yes = await js(`!!(${what})`) === true) && Date.now() < end) await sleep(200); if (!yes) bad(`waited ${n[0]} s for ${what}`); } else if (v === 'shot') await shot(a[0]); else if (v === 'size') await size(...a[0].split('x').map(Number));
    else if (v === 'move') await finger(() => glide(line(px / W, py / H, n[0], n[1]), n[2] ?? .4)); else if (v === 'flick') { px = n[0] * W; py = n[1] * H; await finger(() => glide(line(...n), .12)); }
    else if (v === 'circle') { px = (n[0] + n[2]) * W; py = n[1] * H; await finger(() => glide(t => [n[0] * W + Math.cos(t * 6.2832 * (n[4] ?? 2)) * n[2] * W, n[1] * H + Math.sin(t * 6.2832 * (n[4] ?? 2)) * n[2] * W], n[3] ?? 2)); }
    else if (v === 'hold' || v === 'click' || v === 'tap') { await pt('move', n[0] * W, n[1] * H); await pt('down', px, py); await sleep((n[2] ?? (v === 'hold' ? 1.5 : .08)) * 1000); await pt('up', px, py); }
    else if (v === 'drag') { await pt('move', n[0] * W, n[1] * H); await pt('down', px, py); await glide(line(...n), n[4] ?? 1); await pt('up', px, py); }
    else if (v === 'key') { await send('Input.dispatchKeyEvent', { type: 'keyDown', ...KEY(a[0]) }); await sleep((n[1] || .06) * 1000); await send('Input.dispatchKeyEvent', { type: 'keyUp', ...KEY(a[0]) }); }
    else if (v === 'scroll') await js(`window.scrollTo({top:${n[0]},behavior:'instant'})`); else if (v === 'top') await js(`document.querySelector(${JSON.stringify(rest)}).scrollIntoView({behavior:'instant',block:'start'})`);
    else if (v === 'press') await js(`document.querySelector(${JSON.stringify(rest)}).click()`); else if (v === 'js') console.log(W, JSON.stringify(await js(rest)));
    else if (v === 'fps') console.log(W, 'fps', await js(`new Promise(r=>{const a=[];let l=0;const t0=performance.now(),f=t=>{if(l)a.push(t-l);l=t;if(t-t0<${(n[0] || 2) * 1000})requestAnimationFrame(f);else{a.sort((x,y)=>x-y);r({fps:+(1000*a.length/a.reduce((x,y)=>x+y,0)).toFixed(1),p50:+a[a.length>>1].toFixed(1),p95:+a[a.length*.95|0].toFixed(1)})}};requestAnimationFrame(f)})`));
    else bad('unknown step: ' + step);
  }
  const page = await js(`({h:document.documentElement.scrollHeight,w:document.documentElement.scrollWidth,vw:document.documentElement.clientWidth})`);
  if (has('full')) for (let y = 0, i = 1; y < (page.h ?? 0) - 40 && i < 60; y += H * .92, i++) { await js(`window.scrollTo({top:${y},behavior:'instant'})`); await sleep(+opt('pause', 900)); await shot(String(i).padStart(2, '0')); }
  if (page.w > page.vw + 1) bad(`the page is wider than the window: ${page.w} > ${page.vw}`);
  const uniq = [...new Set(errors)]; if (uniq.length && !code) code = 1; fs.writeFileSync(tag + '.log', logs.join('\n'));
  console.log(JSON.stringify({ size: `${W}x${H}`, phone, ready: +readyAt.toFixed(2), KB: Math.round(bytes / 1024), height: page.h, errors: uniq }));
}
if (srv?.missing.length) console.log('missing files:', [...new Set(srv.missing)].join(', ')); if (srv?.outside.length) console.log('asked outside the folder:', [...new Set(srv.outside)].join(', '));
if (isSoft(gpu)) { console.log('NOT THE REAL GPU:', gpu); code ||= 3; }
await C.close(); srv?.close(); process.exit(code);

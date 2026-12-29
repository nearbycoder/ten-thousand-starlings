import { Flock, Hand } from './flock.js';
import { Sky, hour } from './sky.js';

const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)], root = document.documentElement;
const clamp = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x, mix = (a, b, t) => a + (b - a) * t, ease = t => t * t * (3 - 2 * t), TAU = Math.PI * 2;
const still = matchMedia('(prefers-reduced-motion: reduce)').matches, commas = n => Math.round(n).toLocaleString('en-GB'), get = u => fetch(u).then(r => r.ok ? r.json() : null).catch(() => null);
root.classList.add('js');

// ---- where we are in the evening -------------------------------------------------------------------------------------------
const stage = $('.stage'), sections = $$('section[data-q]'), count = $('#n'), FIRST = 1200, LAST = 10000;
let marks = [], q = 0, travel = 0, now = $('#top'), birds = FIRST, W = innerWidth, H = innerHeight;
function measure() { marks = sections.filter(s => !s.hidden).map(s => { const r = s.getBoundingClientRect(); return { s, y: r.top + scrollY + r.height / 2 - innerHeight / 2, q: +s.dataset.q, x: +s.dataset.x }; }); marks[0].y = 0; const end = root.scrollHeight - innerHeight; marks.at(-1).y = Math.min(marks.at(-1).y, end); }
function read() {
  const y = scrollY; let i = 0; while (i < marks.length - 2 && y > marks[i + 1].y) i++; const a = marks[i], b = marks[i + 1] ?? a, t = clamp((y - a.y) / Math.max(1, b.y - a.y)), e = mix(t, ease(t), .7);
  q = mix(a.q, b.q, e); travel = mix(a.x, b.x, e); now = t > .5 ? b.s : a.s; const p = clamp(y / Math.max(1, marks.at(-1).y)); birds = Math.round(FIRST * Math.pow(LAST / FIRST, Math.min(1, p * 1.04)));
  root.classList.toggle('gone', y > innerHeight * .72); root.classList.toggle('light', q > .955); root.classList.toggle('end', p > .985); if (flock) manners();
}

// They fly round the words where the words are in ink, and at the bottom of the page they go to bed.
let words = [];
function manners() {
  if (still) return;
  flock.avoid = null; for (const e of words) { const r = e.getBoundingClientRect(); if (r.bottom > 0 && r.top < H) { flock.avoid = { x0: r.left - 60, x1: Math.min(r.right + 40, W < 900 ? W * 1.1 : W), y0: r.top - 40, y1: r.bottom + 34, side: e.classList.contains('hero-words') && W >= 900 ? 1 : 0 }; break; } }
  const f = $('.foot-in').getBoundingClientRect(), low = f.top < innerHeight * .93; if (low) { flock.roost ??= {}; flock.roost.x0 = f.left + 4; flock.roost.x1 = f.right - 4; flock.roost.y = f.top + 1; } else flock.roost = null;
}

// ---- the big flock ---------------------------------------------------------------------------------------------------------
let sky = null, flock = null, hand = null, cap = 10000, T = 0, pointerAt = -99, hero = false, shown = 1, hawk = null, dirty = true;
function boot() {
  const cv = $('#sky'); W = stage.clientWidth; H = stage.clientHeight; cap = Math.round(clamp(W * H / 1296000 * 14000, 2600, 10000));
  sky = new Sky(cv, cap); flock = new Flock(cap, { area: 44 }); hand = new Hand(flock); words = [$('.hero-words'), $('.dawn .words')]; fit(); flock.start(W * .74, H * (W < 900 ? .7 : .36)); measure(); read();
  cv.addEventListener('webglcontextlost', e => { e.preventDefault(); sky.lost = true; }); cv.addEventListener('webglcontextrestored', () => { sky.init(); fit(); });
}
function fit() { W = stage.clientWidth; H = stage.clientHeight; const d = Math.min(devicePixelRatio || 1, W * H > 2.2e6 ? 1.25 : 2); sky.resize(W, H, d); flock.resize(W, H); dirty = true; }
const birdSize = n => clamp(Math.sqrt(W * H) * .0082, 6.2, 13) * (1 + 2.6 / (1 + n / 26) + .5 / (1 + n / 900));

// With nobody at the page they fly themselves, and show what a hand can do: drift, flick, circle, drift.
function wander(t) {
  const left = now.id === 'tree', mid = now.id === 'end', small = W < 900, top = now.id === 'top', cx = small ? .5 : mid ? .74 : left ? .3 : top ? .73 : .69, cy = mid ? .4 : small ? (top ? .75 : .42) : top ? .42 : .36, R = Math.min(W, H), c = t % 19; let x = cx * W + Math.sin(t * .37) * W * (small ? .24 : top ? .1 : .15), y = cy * H + Math.sin(t * .53 + 1) * H * (small && top ? .035 : .13);
  if (c > 8 && c < 11.4) { const a = (c - 8) * 4.2, r = R * .15 * Math.min(1, (c - 8) * 3) * Math.min(1, (11.4 - c) * 3); x += Math.cos(a) * r; y += Math.sin(a) * r; }
  if (c > 15 && c < 15.5) { const s = Math.sin((c - 15) / .5 * Math.PI); x += s * W * .16; y -= s * H * .1; }
  return [x, y];
}
let paintAt = -1e4, last = 0, slow = 0, frames = 0, age = 0;
function frame(ms) {
  requestAnimationFrame(frame); const real = Math.min(.25, (ms - last) / 1000 || .016), dt = Math.min(.05, real); last = ms; if (document.hidden || sky.lost) return; T += dt; age += real;
  // a tired machine gets fewer birds, not a slideshow
  if (++frames > 40) { slow = mix(slow, dt, .03); if (frames > 160 && slow > .026 && cap > 1500) { cap = Math.round(cap * .72); frames = 60; slow = .016; } }
  const up = age < 1.1 ? 1 : age < 6 ? Math.round(Math.pow(birds, ease(clamp((age - 1.1) / 4.4)))) : birds; flock.want = Math.min(cap, up); flock.from = now.id === 'top' && W >= 900 ? 1 : .5; flock.low = now.id === 'top' && W < 900;
  if (T - pointerAt > 4) { const [x, y] = wander(T), k = Math.min(1, dt * 2.4 + (T - pointerAt > 5.5 ? 1 : 0)); hand.move(mix(flock.tx, x, k), mix(flock.ty, y, k), T); flock.gather = false; } flock.shy = T - pointerAt < 1.5 ? [flock.tx, flock.ty] : null;
  if (hawk) stoop(dt); flock.step(dt); shown += (up - shown) * Math.min(1, dt * 7); if (Math.abs(up - shown) < 1.5) shown = up; const say = commas(shown); if (count.textContent !== say) count.textContent = say;
  if (ms - paintAt > (dirty ? 33 : 95)) { paint(); paintAt = ms; dirty = false; }
  sky.show(flock, T, birdSize(flock.n), hawk);
}
function paint() { const y = scrollY / innerHeight; sky.paint(q, travel + (still ? 0 : Math.sin(T * .02) * .02), hero ? clamp((y - .12) / .8) : 1, still ? 0 : T); }
let hue = -1; function tint() { const k = Math.round(q * 40); if (k === hue) return; hue = k; const c = hour(q).c.slice(6, 9).map(v => Math.round(v * 255)); $('meta[name=theme-color]').content = `rgb(${c})`; }

// ---- him -------------------------------------------------------------------------------------------------------------------
const quips = ['Missed.', 'Missed again.', 'Close. No.', 'Nice form, though.', 'Missed.', 'He knows.']; let misses = 0;
function send() {
  if (!sky || hawk || still) return; const x = flock.hist[0] ?? W * .6, y = flock.hist[1] ?? H * .4, s = misses % 2 ? -1 : 1, off = 46 * flock.k;
  hawk = { t: 0, p: [[x + s * W * .34, -H * .16], [x + s * W * .16, y - H * .12], [x + s * off, y + off * .4], [x - s * W * .16, y + H * .3], [x - s * W * .62, -H * .1]], size: clamp(H * .062, 34, 74), hit: false, x: -99, y: -99, vx: 0, vy: 1 };
}
function stoop(dt) {
  const h = hawk; h.t += dt; const u = h.t / 3.1; if (u >= 1) { hawk = null; flock.hawk = null; return; }
  const v = u < .5 ? Math.pow(u * 2, 1.9) * .5 : .5 + (1 - Math.pow(1 - (u - .5) * 2, 1.5)) * .5, f = v * 4, i = Math.min(3, f | 0), t = f - i, P = h.p, a = P[Math.max(0, i - 1)], b = P[i], c = P[i + 1], d = P[Math.min(4, i + 2)], cr = k => .5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t ** 3);
  const x = cr(0), y = cr(1); h.vx = x - h.x; h.vy = y - h.y; h.x = x; h.y = y; flock.hawk = h;
  if (!h.hit && v > .49) { h.hit = true; flock.wave(x, y, 1); const e = document.createElement('p'); e.className = 'maud missed'; e.setAttribute('aria-hidden', 'true'); e.textContent = quips[misses++ % quips.length]; e.style.cssText = `left:${clamp(x + 70, 20, W - 210)}px;top:${clamp(y - 40, 90, H - 120)}px`; document.body.append(e); setTimeout(() => e.remove(), 2600); }
}

// ---- small helpers -----------------------------------------------------------------------------------------------------------
/** Calls draw(dt) every frame, but only while the thing is on screen and the tab is in front. */
function whileSeen(el, draw, margin = '0px') { let on = false, l = 0; const go = ms => { if (!on) return; if (!document.hidden) draw(Math.min(.04, (ms - l) / 1000 || .016)); l = ms; requestAnimationFrame(go); }; new IntersectionObserver(([e]) => { const was = on; on = e.isIntersecting; if (on && !was) { l = performance.now(); requestAnimationFrame(go); } }, { rootMargin: margin }).observe(el); }
function crisp(cv) { const d = Math.min(2, devicePixelRatio || 1), w = cv.clientWidth, h = cv.clientHeight, c = cv.getContext('2d'); if (cv.width !== Math.round(w * d) || cv.height !== Math.round(h * d)) { cv.width = Math.round(w * d); cv.height = Math.round(h * d); } c.setTransform(d, 0, 0, d, 0, 0); return [c, w, h]; }
/** One pen stroke of a bird: a body and two wings, added to the current path. */
function bird(c, x, y, a, s, f) { const cs = Math.cos(a), sn = Math.sin(a), p = (u, v, m) => c[m](x + u * cs - v * sn, y + u * sn + v * cs - Math.abs(v) * f * .45), w = s * (.55 + .45 * Math.abs(Math.cos(f))); p(.46 * s, 0, 'moveTo'); p(.12 * s, .4 * w, 'lineTo'); p(-.28 * s, 1.02 * w, 'lineTo'); p(-.12 * s, .3 * w, 'lineTo'); p(-.45 * s, .08 * s, 'lineTo'); p(-.45 * s, -.08 * s, 'lineTo'); p(-.12 * s, -.3 * w, 'lineTo'); p(-.28 * s, -1.02 * w, 'lineTo'); p(.12 * s, -.4 * w, 'lineTo'); c.closePath(); }

// ---- four sketches -----------------------------------------------------------------------------------------------------------
const demo = {   // where the pencil is at t, how long one go lasts, and which part of it is drawn
  slow: { n: 5.6, at: u => [.5 - .26 * Math.cos(u * TAU), .5 + .13 * Math.sin(u * TAU * 2)], pen: u => true },
  flick: { n: 3.4, at: u => { const k = u < .5 ? 0 : u < .58 ? ease((u - .5) / .08) : 1, back = u < .5 ? ease(u * 2) : 0, s = u < .5 ? 1 - back : k; return [.16 + .68 * s, .66 - .34 * s + .05 * Math.sin(s * 3)]; }, pen: u => u > .5 && u < .62 },
  circle: { n: 4.4, at: u => { const k = Math.min(1, u / .5), a = k * TAU * 1.9 - 1.2; const r = .2 * (u < .5 ? 1 : 1 - ease((u - .5) * 2)); return [.5 + Math.cos(a) * r, .5 + Math.sin(a) * r]; }, pen: u => u < .5 },
  hold: { n: 4.6, at: u => [.5 + .03 * Math.sin(u * TAU), .5 + .03 * Math.cos(u * TAU)], pen: u => u > .3 && u < .82, hold: u => u > .3 && u < .82 },
};
function sketch(cv) {
  const kind = demo[cv.dataset.sketch], f = new Flock(260, { area: cv.dataset.sketch === 'hold' ? 120 : 95, size: 1.12 }), h = new Hand(f); let ctx, w, hgt, t = 0, own = -9, trail = [], ready = false, down = false;
  const set = () => { [ctx, w, hgt] = crisp(cv); f.resize(w, hgt); if (!ready) { f.start(w * .5, hgt * .5); f.n = f.want = 230; f.scatter(); ready = true; } };
  const point = e => { const r = cv.getBoundingClientRect(); own = t; h.move(e.clientX - r.left, e.clientY - r.top, performance.now() / 1000); trail.push([e.clientX - r.left, e.clientY - r.top, t]); };
  cv.addEventListener('pointermove', point); cv.addEventListener('pointerdown', e => { down = true; f.gather = true; point(e); }); for (const n of ['pointerup', 'pointercancel', 'pointerleave']) cv.addEventListener(n, () => { down = false; f.gather = false; });
  const draw = dt => {
    if (!ready || cv.clientWidth !== w) set(); t += dt; const u = (t % kind.n) / kind.n; if (t - own > 2.4) { const [x, y] = kind.at(u); h.move(x * w, y * hgt, t); f.gather = !!kind.hold?.(u); if (kind.pen(u)) trail.push([x * w, y * hgt, t]); }
    f.step(dt); ctx.clearRect(0, 0, w, hgt); trail = trail.filter(p => t - p[2] < 1.5); ctx.lineCap = 'round'; ctx.lineWidth = 2.2; ctx.strokeStyle = '#8f3f22'; for (let i = 1; i < trail.length; i++) { const a = trail[i - 1], b = trail[i]; if (b[2] - a[2] > .12) continue; ctx.globalAlpha = .75 * (1 - (t - b[2]) / 1.5); ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.lineTo(b[0], b[1]); ctx.stroke(); }
    if (f.gather && t - own > 2.4 || down) { ctx.globalAlpha = .8; ctx.beginPath(); ctx.arc(f.tx, f.ty, 7 + Math.sin(t * 5), 0, TAU); ctx.stroke(); }
    ctx.globalAlpha = .92; ctx.fillStyle = '#17110f'; ctx.beginPath(); const s = Math.max(4.1, w * .0165); for (let i = 0; i < f.n; i++) bird(ctx, f.x[i], f.y[i], Math.atan2(f.vy[i], f.vx[i]), s * f.z[i] * (1 + f.dark[i] * .3), Math.sin(t * (13 + f.ph[i]) + f.ph[i] * 7)); ctx.fill();
  };
  if (still) { set(); if (cv.dataset.sketch === 'hold') f.gather = true; if (cv.dataset.sketch === 'circle') f.bloom = 1.2; for (let i = 0; i < 90; i++) { const u = cv.dataset.sketch === 'flick' ? .52 + i / 90 * .1 : cv.dataset.sketch === 'circle' ? i / 90 * .5 : cv.dataset.sketch === 'hold' ? .5 : i / 90; t = u * kind.n; const [x, y] = kind.at(u); h.move(x * w, y * hgt, t); trail.push([x * w, y * hgt, t]); f.step(1 / 60); } own = 1e9; t += .01; draw(.001); } else whileSeen(cv, draw);
}

// ---- the tree ----------------------------------------------------------------------------------------------------------------
function tree(cv) {
  let ctx, w, h, art = null, P = [], B = [], t = 0, W0 = 0; let sd = 5; const R = () => (sd = (sd * 16807) % 2147483647) / 2147483647;
  const grow = () => {
    [ctx, w, h] = crisp(cv); W0 = w; sd = 23; P = []; art = document.createElement('canvas'); art.width = cv.width; art.height = cv.height; const c = art.getContext('2d'), d = cv.width / w, S = Math.min(w, h * 1.1); c.scale(d, d); c.strokeStyle = c.fillStyle = '#2b2320'; c.lineCap = 'round';
    c.globalAlpha = .55; c.lineWidth = 1.2; for (let i = 0; i < 5; i++) { c.beginPath(); c.moveTo(w * .06 + R() * 20, h * (.945 + i * .008)); c.bezierCurveTo(w * .3, h * (.93 + R() * .03), w * .7, h * (.955 + R() * .02), w * .95 - R() * 30, h * (.94 + R() * .02)); c.stroke(); } c.globalAlpha = 1;
    const limb = (x, y, a, len, wd, dep) => {
      const n = 7; let px = x, py = y, turn = (R() - .5) * .16; for (let i = 0; i < n; i++) { a += turn + (R() - .5) * .2 + Math.cos(a) * -.018 * (dep > 1 ? 1 : 0); const nx = px + Math.cos(a) * len / n, ny = py + Math.sin(a) * len / n, w0 = wd * (1 - i / n * .5); c.lineWidth = Math.max(.7, w0); c.beginPath(); c.moveTo(px, py); c.lineTo(nx, ny); c.stroke(); if (dep > 1 && w0 < S * .02 && Math.abs(Math.cos(a)) > .3) P.push([nx, ny - w0 * .5 - 1]); px = nx; py = ny; if (dep > 0 && dep < 6 && i > 1 && R() < .34) limb(px, py, a + (R() < .5 ? -1 : 1) * (.5 + R() * .5), len * (.42 + R() * .25), w0 * .5, dep + 2); }
      if (dep < 6) { const k = dep === 0 ? 4 : 2; for (let i = 0; i < k; i++) limb(px, py, a + (k === 4 ? (i - 1.5) * .47 + (R() - .5) * .15 : (i ? 1 : -1) * (.24 + R() * .34)), len * (dep === 0 ? .86 : .74 + R() * .12), wd * (dep === 0 ? .5 : .56), dep + 1); }
    }; limb(w * .5, h * .955, -Math.PI / 2, S * .2, S * .044, 0); P = P.filter(p => p[0] > 8 && p[0] < w - 8 && p[1] > 10).sort(() => R() - .5).slice(0, 340); B = P.map((p, i) => ({ p, x: R() < .5 ? -20 : w + 20, y: h * R() * .5, vx: 0, vy: 0, st: 0, at: .3 + i * .014 + R() * .5, s: Math.max(4.2, S * .0098) * (.85 + R() * .4), f: R() < .5 ? -1 : 1, k: R(), ph: R() * 9 }));
  };
  const shoo = (x, y, r) => { for (const b of B) if (b.st === 2 && Math.hypot(b.x - x, b.y - y) < r) { b.st = 1; b.at = t + .8 + R() * 1.8; const a = Math.atan2(b.y - y, b.x - x) + (R() - .5); b.vx = Math.cos(a) * 160; b.vy = Math.sin(a) * 120 - 90; } };
  const pt = (e, r) => { const q = cv.getBoundingClientRect(); shoo(e.clientX - q.left, e.clientY - q.top, r); }; cv.addEventListener('pointermove', e => pt(e, w * .075)); cv.addEventListener('pointerdown', e => pt(e, w * .3));
  const tint = b => b.k > .986 ? '#a8adb2' : b.k > .95 ? '#b0683c' : b.k > .93 ? '#c59a2e' : '#17110f';
  const draw = dt => {
    if (cv.clientWidth !== W0) grow(); t += dt; ctx.clearRect(0, 0, w, h); ctx.drawImage(art, 0, 0, w, h);
    for (const b of B) {
      if (b.st === 0) { if (t > b.at) b.st = 1; else continue; } ctx.fillStyle = tint(b);
      if (b.st === 1) { const go = t > b.at, dx = b.p[0] - b.x, dy = b.p[1] - b.y - (go ? 0 : 50), d = Math.hypot(dx, dy) + .1; if (go) { const v = Math.min(210, 40 + d * 2.4); b.vx += (dx / d * v - b.vx) * dt * 5; b.vy += (dy / d * v - b.vy) * dt * 5; if (d < 4) { b.st = 2; b.x = b.p[0]; b.y = b.p[1]; b.hop = 1; } } else { b.vx += Math.sin(t * 3 + b.ph) * 200 * dt; b.vy += Math.cos(t * 2.6 + b.ph) * 160 * dt; } b.x += b.vx * dt; b.y += b.vy * dt; ctx.beginPath(); bird(ctx, b.x, b.y, Math.atan2(b.vy, b.vx), b.s * 1.25, Math.sin(t * 16 + b.ph * 7)); ctx.fill(); }
      else { b.hop *= .9; const s = b.s * (1 + b.hop * .3), y = b.y - Math.max(0, Math.sin(t * .8 + b.ph * 5) - .985) * 90, f = b.f; ctx.beginPath(); ctx.ellipse(b.x, y - s * .5, s * .5, s * .27, f * -.7, 0, TAU); ctx.moveTo(b.x + f * s * .5, y - s * .95); ctx.arc(b.x + f * s * .3, y - s * .95, s * .2, 0, TAU); ctx.moveTo(b.x + f * s * .45, y - s * 1.02); ctx.lineTo(b.x + f * s * .78, y - s * .98); ctx.lineTo(b.x + f * s * .45, y - s * .86); ctx.moveTo(b.x - f * s * .2, y - s * .3); ctx.lineTo(b.x - f * s * .72, y + s * .2); ctx.lineTo(b.x - f * s * .42, y - s * .02); ctx.fill(); }
    }
  };
  if (still) { grow(); for (const b of B) { b.st = 2; b.x = b.p[0]; b.y = b.p[1]; b.hop = 0; } draw(0); } else whileSeen(cv, draw);
}

// ---- before and after ----------------------------------------------------------------------------------------------------------
const LAB = [['01', 'Noise', 'Grain and grubbiness, everywhere. Without it the world has been hoovered.'], ['02', 'Brush ridges', 'Normal maps, made from the brushwork. The low sun catches the paint itself.'], ['03', 'Shine', 'Roughness. Wet mud and dry mud are different muds.'], ['04', 'Crevices', 'Ambient occlusion. The dark under the boards, where the string and the crabs are.'], ['05', 'Soft shadows', 'The sun is low, so shadows come a long way towards you and go soft doing it.'], ['06', 'Light through things', 'Subsurface scattering. Reeds, wings and curtains glow when the sun is behind them.'], ['07', 'Reflections', 'The whole scene again, upside down, in the water. The flock too.'], ['08', 'Caustics', 'The wobbling net of light that water throws up under a pier.'], ['09', 'Rim light', 'A thin bright edge, so a dark bird on a dark hill is still a bird.'], ['10', 'Mist', 'Volumetric fog. It lies on the water and gets into the reeds.'], ['11', 'Glow', 'Bloom, only round things that really are lamps.'], ['12', 'Film', 'ACES tone mapping. Keeps the sun from burning a hole in the picture.']];
function lab(list) {
  const items = LAB.filter(l => list.includes(l[0])); if (!items.length) return; $('#look').hidden = false; const ba = $('#ba'), on = $('.ba-on'), off = $('.ba-off'), range = $('input', ba), box = $('.ba-list'), say = $('.ba-say');
  const set = () => { ba.style.setProperty('--x', range.value + '%'); range.setAttribute('aria-valuetext', `${range.value} percent with it on`); }; range.addEventListener('input', set); set();
  const pick = i => { const [n, name, line] = items[i]; off.src = `assets/graphics/${n}-off.jpg`; on.src = `assets/graphics/${n}-on.jpg`; on.alt = `${name}: the picture with it on.`; off.alt = `${name}: the same picture with it off.`; say.textContent = line; $$('button', box).forEach((b, j) => b.setAttribute('aria-pressed', j === i)); };
  items.forEach(([n, name], i) => { const b = document.createElement('button'); b.type = 'button'; b.innerHTML = `<b>${+n}</b>${name}`; b.addEventListener('click', () => pick(i)); box.append(b); });
  new IntersectionObserver((e, o) => { if (e[0].isIntersecting) { pick(Math.max(0, items.findIndex(l => l[0] === '07'))); o.disconnect(); if (!still) nudge(); } }, { rootMargin: '400px' }).observe(ba);
  function nudge() { let t0 = 0, stop = false; for (const n of ['pointerdown', 'keydown']) range.addEventListener(n, () => stop = true, { once: true }); new IntersectionObserver((e, o) => { if (!e[0].isIntersecting) return; o.disconnect(); requestAnimationFrame(function go(ms) { t0 ||= ms; const u = (ms - t0) / 2200; if (stop || u > 1) return; range.value = 55 + Math.sin(u * TAU) * 26 * (1 - u); set(); requestAnimationFrame(go); }); }, { threshold: .6 }).observe(ba); }
}

// ---- downloads -----------------------------------------------------------------------------------------------------------------
async function files() {
  const d = await get('downloads.json'), ua = navigator.userAgent, plat = navigator.userAgentData?.platform ?? navigator.platform ?? '', touchMac = /Mac/.test(plat) && navigator.maxTouchPoints > 1;
  const os = /Android/i.test(ua) ? 'android' : /iPhone|iPad|iPod/.test(ua) || touchMac ? 'ios' : /Win/i.test(plat + ua) ? 'windows' : /Mac/i.test(plat) ? 'mac' : /Linux|X11|CrOS/i.test(plat + ua) ? 'linux' : '', names = { windows: 'Windows', mac: 'Mac', linux: 'Linux', android: 'Android' };
  const mb = b => b >= 1e6 ? (b / 1e6).toFixed(b < 1e7 ? 1 : 0) + ' MB' : Math.max(1, Math.round(b / 1e3)) + ' KB';
  for (const a of $$('.files a')) { const f = d?.files?.[a.dataset.os]; if (f?.url && f.bytes) { const s = $('small', a); a.href = f.url; $('span', a).textContent = `${f.url.split('.').pop()}, ${mb(f.bytes)}`; s.textContent = f.sha256 ? `SHA-256 ${f.sha256}` : ''; s.classList.toggle('sum', !!f.sha256); } if (a.dataset.os === os) a.classList.add('yours'); }
  const f = d?.files?.[os]; if (f?.url && f.bytes) { $('.mine').hidden = false; $('#mine').href = f.url; $('#mine span').textContent = `Download for ${names[os]}`; $('#mine-say').textContent = `Version ${d.version}, ${mb(f.bytes)}. Free.`; } else if (os === 'ios') { $('.mine').hidden = false; $('#mine').href = 'play/'; $('#mine span').textContent = 'Play it here'; $('#mine-say').textContent = 'There is no iPhone or iPad app. The browser version works, with a finger.'; }
  const how = $(`details[data-for="${os}"]`); if (how) how.open = true; measure();
}

// ---- go ------------------------------------------------------------------------------------------------------------------------
$$('.card:not(.secret)').forEach(c => c.addEventListener('click', () => c.setAttribute('aria-pressed', c.getAttribute('aria-pressed') !== 'true')));
try { boot(); } catch (e) { sky = null; root.classList.add('no-gl'); measure(); read(); }
if (sky) {
  const lead = (x, y) => { if (T - pointerAt > 4) hand.last = null; pointerAt = T; hand.move(x, y, performance.now() / 1000); if (!root.classList.contains('led') && T > 4) root.classList.add('led'); };
  if (!still) {
    addEventListener('pointermove', e => { if (e.pointerType !== 'touch') lead(e.clientX, e.clientY); }, { passive: true });
    for (const n of ['touchstart', 'touchmove']) addEventListener(n, e => { const t = e.touches[0]; if (t) { lead(t.clientX, t.clientY); if (n === 'touchstart') flock.gather = true; else flock.gather = e.touches.length > 1; } }, { passive: true });
    for (const n of ['touchend', 'touchcancel']) addEventListener(n, () => { flock.gather = false; }, { passive: true });
    addEventListener('pointerdown', e => { if (e.pointerType !== 'touch' && !e.target.closest('a,button,input,summary,video,canvas[data-sketch]')) { flock.gather = true; lead(e.clientX, e.clientY); } }); addEventListener('pointerup', () => { flock.gather = false; }); addEventListener('blur', () => { flock.gather = false; });
    $('#stoop').hidden = false; $('#stoop').addEventListener('click', send); new IntersectionObserver(([e]) => { if (e.isIntersecting) setTimeout(() => { if (now.id === 'falcon') send(); }, 1000); }, { threshold: .55 }).observe($('#falcon')); requestAnimationFrame(frame);
  } else {   // reduced motion: one good moment, held still
    words = []; flock.avoid = flock.roost = null; const cx = W * (W < 900 ? .5 : .74), cy = H * (W < 900 ? .6 : .38); flock.n = flock.want = cap; flock.start(cx, cy); flock.scatter(); for (let i = 0; i < 200; i++) flock.step(1 / 60); const bx = flock.x.slice(), by = flock.y.slice(); const once = () => { flock.n = Math.min(cap, birds); const k = Math.sqrt(flock.n / cap) * 1.1; for (let i = 0; i < flock.n; i++) { flock.x[i] = cx + (bx[i] - cx) * k; flock.y[i] = cy + (by[i] - cy) * k; } count.textContent = commas(birds); paint(); sky.show(flock, 0, birdSize(flock.n), null, 1); }; addEventListener('scroll', () => requestAnimationFrame(once), { passive: true }); addEventListener('resize', () => requestAnimationFrame(once)); once();
  }
}
addEventListener('scroll', () => { read(); tint(); dirty = true; }, { passive: true });
let rs = 0; new ResizeObserver(() => { clearTimeout(rs); rs = setTimeout(() => { if (sky && (stage.clientWidth !== W || stage.clientHeight !== H)) fit(); measure(); read(); }, 120); }).observe(document.body); document.fonts?.ready.then(() => { measure(); read(); }); tint();
$$('canvas[data-sketch]').forEach(sketch); tree($('#tree-cv')); files();
get('assets/media.json').then(m => {
  if (!m) return; const save = navigator.connection?.saveData;
  if (m.trailer) { $('#trailer').hidden = false; const v = $('#trailer-video'); v.poster = 'assets/trailer.jpg'; v.src = 'assets/trailer.mp4'; new IntersectionObserver(([e]) => { if (e.isIntersecting && v.preload === 'none' && !save) v.preload = 'metadata'; if (!e.isIntersecting && !v.paused) v.pause(); }, { rootMargin: '200px' }).observe(v); }
  if (m.loop) { const v = $('#loop'); v.src = 'assets/loop.mp4'; if (still || save) v.controls = true; else new IntersectionObserver(([e]) => { if (e.isIntersecting) v.play().catch(() => { v.controls = true; }); else v.pause(); }, { rootMargin: '100px' }).observe(v); }
  if (m.graphics?.length) lab(m.graphics); measure(); read(); dirty = true;
  if (m.hero && m.heroDark && !save && !still) root.classList.add('dusk');
  if (m.hero && !still && !save) { const v = $('#hero-video'), tall = m.heroTall && innerHeight > innerWidth * 1.2, start = () => { v.src = tall ? 'assets/hero-tall.mp4' : 'assets/hero.mp4'; v.preload = 'auto'; v.addEventListener('playing', () => { hero = true; dirty = true; }, { once: true }); const play = () => scrollY < innerHeight * 1.1 && !document.hidden ? v.play().catch(() => { }) : v.pause(); play(); addEventListener('scroll', play, { passive: true }); document.addEventListener('visibilitychange', play); }; if (document.readyState === 'complete') start(); else addEventListener('load', start, { once: true }); }
});
window.__page = { get flock() { return flock; }, get birds() { return birds; }, send, get cap() { return cap; } };

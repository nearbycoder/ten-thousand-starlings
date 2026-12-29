// The page's own flock. Same idea as the game's: birds read a coarse grid of density and heading instead of their neighbours, so ten thousand cost about as much as a sneeze.
const TAU = Math.PI * 2, clamp = (x, a, b) => x < a ? a : x > b ? b : x;

export class Flock {
  constructor(cap, o = {}) {
    this.cap = cap; this.n = 1; this.want = 1; this.o = { area: 46, size: 1, ...o };
    for (const k of ['x', 'y', 'vx', 'vy', 'z', 'z0', 'lag', 'ph', 'dark', 'fade', 'sx', 'sy', 'sz', 'up']) this[k] = new Float32Array(cap);
    for (let i = 0; i < cap; i++) {   // every bird has a loose place of its own in a cloud shaped like a thick saucer. The saucer turns, tips and folds; that is what makes the dark edges.
      const a = Math.random() * TAU, r = Math.pow(Math.random(), .62), b = (Math.random() + Math.random() + Math.random() - 1.5) * .6;
      this.sx[i] = Math.cos(a) * r; this.sz[i] = Math.sin(a) * r; this.sy[i] = b * (1.1 - r * .75); this.z0[i] = .8 + Math.random() * .36; this.z[i] = this.z0[i]; this.lag[i] = clamp(.5 - this.sx[i] * .5 + (Math.random() - .5) * .35, 0, 1); this.ph[i] = Math.random() * TAU;
    }
    this.t = 0; this.yaw = 0; this.tx = this.ty = 0; this.hold = 0; this.gather = false; this.bloom = 0; this.spin = 0; this.whip = 0; this.waves = []; this.hist = []; this.avoid = null; this.roost = null; this.roostT = 0; this.shy = null;
  }
  resize(w, h) {
    this.w = w; this.h = h; this.s = Math.sqrt(w * h / (1440 * 900)); this.k = clamp(this.s, .45, 1.6) * this.o.size;
    this.g = 22 * this.k; this.pad = 6; this.gw = Math.ceil(w / this.g) + this.pad * 2 + 1; this.gh = Math.ceil(h / this.g) + this.pad * 2 + 1;
    const c = this.gw * this.gh; this.d = new Float32Array(c); this.d2 = new Float32Array(c); this.mx = new Float32Array(c); this.my = new Float32Array(c);
  }
  start(x, y) { this.tx = x; this.ty = y; this.x[0] = x; this.y[0] = y; this.vx[0] = 60; this.hist.length = 0; }
  spawn(i) {   // newcomers arrive from beyond the edges, mostly from the sides, low
    const side = Math.random() < (this.from ?? .5) ? 1 : -1, up = Math.random();
    this.x[i] = side < 0 ? -30 - Math.random() * this.w * .12 : this.w + 30 + Math.random() * this.w * .12; this.y[i] = this.h * (this.low ? .62 + up * .2 : .15 + up * .6);
    const v = 260 * this.k; this.vx[i] = -side * v; this.vy[i] = (Math.random() - .5) * v; this.fade[i] = 0; this.dark[i] = 0;
  }
  scatter(r) { const R = r ?? this.radius(); for (let i = 0; i < this.cap; i++) { const a = Math.random() * TAU, q = Math.sqrt(Math.random()) * R; this.x[i] = this.tx + Math.cos(a) * q * 1.4; this.y[i] = this.ty + Math.sin(a) * q * .7; this.vx[i] = -Math.sin(a) * 90; this.vy[i] = Math.cos(a) * 60; this.fade[i] = 1; } }
  radius() { return Math.sqrt(this.n * this.o.area / Math.PI) * this.k + 14 * this.k; }
  wave(x, y, power = 1) { this.waves.push({ x, y, t: 0, p: power }); if (this.waves.length > 4) this.waves.shift(); }
  lead(x, y) { this.tx = x; this.ty = y; }
  step(dt) {
    const { g, gw, gh, pad, d, d2, mx, my, x, y, vx, vy, k, w, h } = this; dt = Math.min(dt, 1 / 30); this.t += dt; const T = this.t;
    // how many there should be
    if (this.n < this.want) { const m = Math.min(this.want, this.n + Math.max(1, Math.ceil((this.want - this.n) * dt * 1.6))); for (let i = this.n; i < m; i++) this.spawn(i); this.n = m; }
    else if (this.n > this.want) this.n = Math.max(this.want, this.n - Math.max(1, Math.ceil((this.n - this.want) * dt * 3)));
    const n = this.n; this.hist.unshift(this.tx, this.ty); if (this.hist.length > 150) this.hist.length = 150;
    this.hold += ((this.gather ? 1 : 0) - this.hold) * Math.min(1, dt * 4); this.bloom *= Math.exp(-dt * .9); this.spin *= Math.exp(-dt * .7); this.whip *= Math.exp(-dt * 2.2);
    for (const v of this.waves) v.t += dt; while (this.waves.length && this.waves[0].t > 2.6) this.waves.shift();
    if (this.roost) this.roostT += dt; else this.roostT = 0; const ro = this.roost, sit = ro ? Math.min(n, Math.round((ro.x1 - ro.x0) / (7.5 * k + 1.5))) : 0, av = this.avoid;
    d.fill(0); mx.fill(0); my.fill(0); const ig = 1 / g;
    for (let i = 0; i < n; i++) {
      const fx = clamp(x[i] * ig + pad, 1, gw - 3), fy = clamp(y[i] * ig + pad, 1, gh - 3), cx = fx | 0, cy = fy | 0, ax = fx - cx, ay = fy - cy, c = cy * gw + cx;
      const a = (1 - ax) * (1 - ay), b = ax * (1 - ay), e = (1 - ax) * ay, f = ax * ay, u = vx[i], v = vy[i];
      d[c] += a; d[c + 1] += b; d[c + gw] += e; d[c + gw + 1] += f; mx[c] += a * u; mx[c + 1] += b * u; mx[c + gw] += e * u; mx[c + gw + 1] += f * u; my[c] += a * v; my[c + 1] += b * v; my[c + gw] += e * v; my[c + gw + 1] += f * v;
    }
    for (let j = 1; j < gh - 1; j++) for (let i = 1, c = j * gw + 1; i < gw - 1; i++, c++) d2[c] = d[c] * .36 + (d[c - 1] + d[c + 1] + d[c - gw] + d[c + gw]) * .13 + (d[c - gw - 1] + d[c - gw + 1] + d[c + gw - 1] + d[c + gw + 1]) * .03;
    const R = this.radius() * (1 - this.hold * .46) * (1 + this.bloom * .8), full = g * g / (this.o.area * k * k) * (1 + this.hold * 2.4) / (1 + this.bloom * .9), HN = this.hist.length / 2 - 1, lagF = Math.min(HN, 34 + 22 * Math.min(1, n / 3000)) * (1 - this.hold * .7);
    const vmin = 78 * k, vmax = (340 + this.whip * 460) * k, f1 = .0046 / k, f2 = .013 / k, damp = Math.exp(-dt * 1.5), A = 300 * k;
    this.yaw += dt * (.34 + Math.sin(T * .17) * .16 + this.spin * 1.6); const cyw = Math.cos(this.yaw), syw = Math.sin(this.yaw), tilt = .42 + Math.sin(T * .23) * .5 + this.bloom * .5, ct = Math.cos(tilt), st = Math.sin(tilt), roll = Math.sin(T * .19 + 1) * .5, cr = Math.cos(roll), sr = Math.sin(roll), bend = Math.sin(T * .31) * .55, open = 1.5 + Math.sin(T * .27 + 2) * .25;
    const hx = this.hist[0] - this.hist[Math.min(this.hist.length - 2, 24)], hy = this.hist[1] - this.hist[Math.min(this.hist.length - 1, 25)], run = Math.min(1, Math.hypot(hx, hy) / (R * 1.6 + 40)), hl = Math.hypot(hx, hy) + .01, ex0 = hx / hl, ey0 = hy / hl;
    for (let i = 0; i < n; i++) {
      let px = x[i], py = y[i], u = vx[i], v = vy[i];
      if (ro && this.roostT > .6 + this.lag[i] * 3.2 + (i % 97) * .035) {   // home: the first of them along the top of the paper, everyone else down behind it
        const front = i < sit, gx = front ? ro.x0 + (i + .5 + Math.sin(i * 7.1) * .3) / sit * (ro.x1 - ro.x0) : ro.x0 + ((this.ph[i] * 53.7) % 1) * (ro.x1 - ro.x0), gy = front ? ro.y : ro.y + 70, near = this.shy && Math.hypot(px - this.shy[0], py - this.shy[1]) < 95 * k; if (near && this.up[i] <= 0 && front) { this.up[i] = 1.2 + this.lag[i] * 1.8; u = (px - this.shy[0]) * 3; v = -240 * k; }
        if (this.up[i] > 0) this.up[i] -= dt; else {
          const ex = gx - px, ey = gy - py, L = Math.hypot(ex, ey) + .001; if (L < 7 * k && front) { x[i] = gx; y[i] = gy; vx[i] = 0; vy[i] = 0; this.dark[i] = -1; continue; }
          const sp = Math.min(430 * k, 90 * k + L * 1.7), m1 = Math.min(1, dt * 3.4); this.dark[i] = 0; u += (ex / L * sp + Math.sin(T * 3 + this.ph[i]) * 60 * k - u) * m1; v += (ey / L * sp + Math.cos(T * 2.3 + this.ph[i] * 2) * 40 * k - v) * m1; vx[i] = u; vy[i] = v; x[i] = px + u * dt; y[i] = py + v * dt; if (this.fade[i] < 1) this.fade[i] = Math.min(1, this.fade[i] + dt * 2.5); continue;
        }
      }
      if (this.dark[i] < 0) { this.dark[i] = 0; v = -200 * k; u = Math.sin(this.ph[i]) * 140 * k; }
      const fx = clamp(px * ig + pad, 2, gw - 4), fy = clamp(py * ig + pad, 2, gh - 4), cx = fx | 0, cy = fy | 0, ax = fx - cx, ay = fy - cy, c = cy * gw + cx, a = (1 - ax) * (1 - ay), b = ax * (1 - ay), e = (1 - ax) * ay, f = ax * ay;
      const m = d[c] * a + d[c + 1] * b + d[c + gw] * e + d[c + gw + 1] * f + .001, ux = (mx[c] * a + mx[c + 1] * b + mx[c + gw] * e + mx[c + gw + 1] * f) / m, uy = (my[c] * a + my[c + 1] * b + my[c + gw] * e + my[c + gw + 1] * f) / m;
      const gx = (d2[c + 1] - d2[c - 1]) * (1 - ay) + (d2[c + gw + 1] - d2[c + gw - 1]) * ay, gy = (d2[c + gw] - d2[c - gw]) * (1 - ax) + (d2[c + gw + 1] - d2[c - gw + 1]) * ax;
      // where its place in the cloud is now
      const X = this.sx[i], Y0 = this.sy[i], Z = this.sz[i], X1 = X * cyw - Z * syw, Z1 = X * syw + Z * cyw, Y1 = Y0 + bend * (X1 * X1 - .3) + .22 * Math.sin(X1 * 3.1 + T * .8) * (1 - this.hold), Yt = Y1 * ct + Z1 * st, Zt = Z1 * ct - Y1 * st; let ox = (X1 * cr - Yt * sr) * open, oy = X1 * sr + Yt * cr;
      if (run > .02) { const al = ox * ex0 + oy * ey0, ac = -ox * ey0 + oy * ex0, l2 = al * (1 + run * .9), a2 = ac * (1 - run * .52); ox = l2 * ex0 - a2 * ey0; oy = l2 * ey0 + a2 * ex0; }   // on the move the cloud draws out into a ribbon
      const li = (this.lag[i] * lagF | 0) * 2, tx = this.hist[li] + ox * R, ty = this.hist[li + 1] + oy * R; this.z[i] += (this.z0[i] * (1 - Zt * .24) - this.z[i]) * Math.min(1, dt * 3);
      let dx = tx - px, dy = ty - py; const q = Math.hypot(dx, dy) + .001; dx /= q; dy /= q; const near = q / (70 * k), pull = near < 1 ? near * 1.5 : Math.min(4.6, 1.5 + (near - 1) * .55), press = m > full * .8 ? Math.min(2.4, (m / full - .8) * .9) : 0;
      const wob = Math.sin(px * f1 + T * .53) * 1.4 + Math.sin(py * f1 * 1.3 - T * .41 + 1.7) * 1.4 + Math.cos(px * f2 - T * .77) * .5 + this.ph[i] + Math.sin(T * (.7 + this.lag[i]) + this.ph[i] * 3) * 1.6, calm = 1 - this.hold * .6;
      let fx2 = dx * pull * A + (ux - u) * 1.9 - gx * press * A / (m + .6) + Math.cos(wob) * 130 * k * calm, fy2 = dy * pull * A + (uy - v) * 1.9 - gy * press * A / (m + .6) + Math.sin(wob) * 105 * k * calm;
            if (av && px > av.x0 && px < av.x1 && py > av.y0 && py < av.y1) { const ex = (px - (av.x0 + av.x1) / 2) / (av.x1 - av.x0), ey = (py - (av.y0 + av.y1) / 2) / (av.y1 - av.y0), p = 1 - Math.max(Math.abs(ex), Math.abs(ey)) * 1.4; fx2 += ((av.side || 0) * .5 + ex * 2.2) * p * 2100 * k; fy2 += (ey * 2.2 + (ey < 0 ? -.35 : .35)) * p * 1500 * k; if (this.low) fy2 += 1500 * k; }   // manners: go round the words
      let dk = this.dark[i] * damp;
      if (this.hawk) { const ex = px - this.hawk.x, ey = py - this.hawk.y, L = Math.hypot(ex, ey) + .01, rr = 120 * k; if (L < rr) { const p = 1 - L / rr; fx2 += ex / L * p * 3600 * k; fy2 += ey / L * p * 3600 * k; dk = Math.max(dk, p); } }
      for (const wv of this.waves) { const ex = px - wv.x, ey = py - wv.y, L = Math.hypot(ex, ey) + .01, z = (L - wv.t * 620 * k) / (46 * k); if (z > -1 && z < 1) { const p = (1 - z * z) * wv.p; dk = Math.max(dk, p); fx2 += ex / L * p * 1500 * k; fy2 += ey / L * p * 1300 * k; } }
      this.dark[i] = dk; u += fx2 * dt; v += fy2 * dt; const sp = Math.hypot(u, v) + .001, top = vmax * (.82 + this.lag[i] * .3); let sc = sp < vmin ? 1 + (vmin / sp - 1) * .2 : sp > top ? 1 + (top / sp - 1) * .16 : 1; u *= sc; v *= sc;
      vx[i] = u; vy[i] = v; x[i] = px + u * dt; y[i] = py + v * dt; if (this.fade[i] < 1) this.fade[i] = Math.min(1, this.fade[i] + dt * 2.5);
    }
  }
}

/** Reads a hand: slow, flick, circle, hold. Feed it positions, it leans on the flock. */
export class Hand {
  constructor(f) { this.f = f; this.last = null; this.turn = 0; this.ang = null; this.fast = 0; }
  move(x, y, t) {
    const f = this.f, l = this.last; f.lead(x, y); this.last = { x, y, t }; if (!l) return; const dt = Math.max(.004, t - l.t), dx = x - l.x, dy = y - l.y, L = Math.hypot(dx, dy), v = L / dt / f.k; if (dt > .3) { this.ang = null; this.turn = 0; return; }
    if (v > 1500 && this.fast < 1) { this.fast = 1; f.whip = Math.min(1.2, f.whip + .8); f.wave(l.x, l.y, .55); } else if (v < 700) this.fast = 0;
    if (L > 2) { const a = Math.atan2(dy, dx); if (this.ang !== null) { let q = a - this.ang; q -= TAU * Math.round(q / TAU); if (Math.abs(q) < 1.6) this.turn = this.turn * Math.exp(-dt * .8) + q; if (Math.abs(this.turn) > TAU * .85) { f.bloom = Math.min(1.25, f.bloom + .75); f.spin = clamp(f.spin + Math.sign(this.turn) * .8, -1.5, 1.5); this.turn *= .35; } } this.ang = a; }
  }
}

// The browser's side of Ten Thousand Starlings: saves that survive a closed tab, page life, a lost graphics context, and numbers for tests.
mergeInto(LibraryManager.library, {
  $tts: { busy: false, again: false, obj: '',
    sync: function () { if (tts.busy) { tts.again = true; return; } tts.busy = true; try { FS.syncfs(false, function () { tts.busy = false; if (tts.again) { tts.again = false; tts.sync(); } }); } catch (e) { tts.busy = false; } },
    say: function (m) { try { SendMessage(tts.obj, m); } catch (e) {} },
    str: function (s) { var n = lengthBytesUTF8(s) + 1, p = _malloc(n); stringToUTF8(s, p, n); return p; }
  },
  TtsWatch__deps: ['$tts', '$FS'],
  TtsWatch: function (o) {
    tts.obj = UTF8ToString(o); if (tts.on) return; tts.on = true;
    function wake() { try { var c = (typeof WEBAudio !== 'undefined' && WEBAudio.audioContext) || null; if (c && c.state !== 'running' && !document.hidden) c.resume(); } catch (e) {} }
    document.addEventListener('visibilitychange', function () { tts.say(document.hidden ? 'OnPageHide' : 'OnPageShow'); if (document.hidden) tts.sync(); wake(); });
    window.addEventListener('pagehide', function () { tts.say('OnPageHide'); tts.sync(); }); window.addEventListener('pageshow', function () { if (!document.hidden) tts.say('OnPageShow'); });
    ['pointerdown', 'pointerup', 'touchend', 'keydown'].forEach(function (e) { window.addEventListener(e, wake, { capture: true, passive: true }); });
    var cv = Module['canvas']; if (!cv) return; cv.addEventListener('contextmenu', function (e) { e.preventDefault(); });
    cv.addEventListener('webglcontextlost', function (e) {
      e.preventDefault(); tts.say('OnContextLost'); tts.sync(); if (window.__starlings) window.__starlings.contextLost = true;
      var d = document.createElement('div'); d.setAttribute('role', 'alertdialog');
      d.style.cssText = 'position:fixed;inset:0;z-index:99999;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:18px;background:#1b1a22;color:#f3dcc0;font:20px/1.5 Georgia,serif;text-align:center;padding:24px';
      var p = document.createElement('p'); p.style.cssText = 'margin:0;max-width:26em'; p.textContent = 'The light went out: the browser took the graphics card back. Your birds are safe in the notebook.';
      var b = document.createElement('button'); b.textContent = 'Light it again'; b.style.cssText = 'font:inherit;color:#1b1a22;background:#f0b277;border:0;border-radius:4px;padding:10px 26px;cursor:pointer'; b.onclick = function () { location.reload(); };
      d.appendChild(p); d.appendChild(b); document.body.appendChild(d); b.focus();
    }, false);
    cv.addEventListener('webglcontextrestored', function () { location.reload(); }, false);
  },
  TtsFlush__deps: ['$tts', '$FS'], TtsFlush: function () { tts.sync(); },
  TtsPut: function (k, v) { try { var s = UTF8ToString(v); if (s) localStorage.setItem(UTF8ToString(k), s); else localStorage.removeItem(UTF8ToString(k)); } catch (e) {} },
  TtsGet__deps: ['$tts', '$FS'], TtsGet: function (k) { var s = ''; try { s = localStorage.getItem(UTF8ToString(k)) || ''; } catch (e) {} return tts.str(s); },
  TtsCopy: function (t) { var s = UTF8ToString(t); function old() { var a = document.createElement('textarea'); a.value = s; a.style.position = 'fixed'; a.style.opacity = 0; document.body.appendChild(a); a.select(); try { document.execCommand('copy'); } catch (e) {} a.remove(); } try { navigator.clipboard.writeText(s).catch(old); } catch (e) { old(); } },
  // How wide the picture is on the page, in CSS pixels: what words must be measured in.
  TtsWide: function () { var c = Module['canvas']; return c && c.clientWidth || window.innerWidth || 0; },
  TtsCalm: function () { try { return matchMedia('(prefers-reduced-motion: reduce)').matches ? 1 : 0; } catch (e) { return 0; } },
  TtsMobile: function () { try { return (/Android|iPhone|iPad|iPod|Mobile/i.test(navigator.userAgent) || (navigator.maxTouchPoints > 1 && /Mac/.test(navigator.platform))) ? 1 : 0; } catch (e) { return 0; } },
  TtsMemory: function () { try { return navigator.deviceMemory || 4; } catch (e) { return 4; } },
  TtsStatus: function (phase, act, flock, fps, errors, last, evenings, pilot, done, cap) {
    var w = window.__starlings || (window.__starlings = {}); w.phase = UTF8ToString(phase); w.act = UTF8ToString(act); w.flock = flock; w.fps = Math.round(fps * 10) / 10; w.errors = errors; w.lastError = UTF8ToString(last);
    w.evenings = evenings; w.autopilot = UTF8ToString(pilot); w.done = done > 0; w.ok = done === 1; w.cap = cap;
  }
});

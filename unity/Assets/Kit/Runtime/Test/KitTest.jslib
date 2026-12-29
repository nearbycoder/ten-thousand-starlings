mergeInto(LibraryManager.library, {
  KitTestReady: function () { var w = window.__kitTest = window.__kitTest || {}; w.queue = w.queue || []; w.run = function (s) { w.queue.push(s); }; w.heap = function () { return Math.round(HEAPU8.length / 1048576); }; w.ready = true; },
  KitTestPoll: function () { var w = window.__kitTest; if (!w || !w.queue || !w.queue.length) return 0; var s = w.queue.shift(), n = lengthBytesUTF8(s) + 1, p = _malloc(n); stringToUTF8(s, p, n); return p; }
});

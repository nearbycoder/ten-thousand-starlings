mergeInto(LibraryManager.library, {
  // A browser only lets a page read the clipboard after asking. A plain prompt works everywhere, phones included.
  TtsUiPaste: function (ask) {
    var s = ""; try { s = window.prompt(UTF8ToString(ask), "") || ""; } catch (e) { s = ""; }
    var n = lengthBytesUTF8(s) + 1, p = _malloc(n); stringToUTF8(s, p, n); return p;
  }
});

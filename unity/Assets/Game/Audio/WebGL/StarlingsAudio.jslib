// Is the browser letting us be heard yet? Sound is held back until the first touch, click or key (the page wakes it).
mergeInto(LibraryManager.library, {
  TtsAudioRuns__deps: ['$WEBAudio'],
  TtsAudioRuns: function () { try { var c = WEBAudio.audioContext; return c ? (c.state === "running" ? 1 : 0) : 2; } catch (e) { return 1; } }
});

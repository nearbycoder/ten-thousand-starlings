#!/usr/bin/env python3
"""tools/savetest.py <page address> <out prefix>   plays for a moment in the browser, reloads, then damages every copy of the save (first torn, then all but gone) and looks whether the game still opens."""
import base64, subprocess, sys, os
url, out = sys.argv[1], sys.argv[2]; G = "until 60 !!(window.__starlings&&window.__starlings.phase)"; S = "js JSON.stringify(__starlings)"
def hurt(k):
    c = """(async()=>{const cut=v=>v.slice(0,v.length*%s|0);let n=0;for(const k of Object.keys(localStorage))if(/[.](a|b|backup)$/.test(k)&&localStorage[k]){localStorage[k]=cut(localStorage[k]);n++}
for(const d of await indexedDB.databases()){const db=await new Promise(r=>{const q=indexedDB.open(d.name);q.onsuccess=()=>r(q.result)});if(![...db.objectStoreNames].includes('FILE_DATA'))continue;const t=db.transaction('FILE_DATA','readwrite').objectStore('FILE_DATA');
t.openCursor().onsuccess=e=>{const c=e.target.result;if(!c)return;if(/flock-.*sav/.test(c.key)&&c.value.contents){c.update({...c.value,contents:cut(c.value.contents)});n++;window.__cut=n}c.continue()}}window.__cut=n})()""" % k
    return "js eval(atob('%s')),0; wait 1.5; js window.__cut" % base64.b64encode(c.encode()).decode()
again = "js location.reload(); wait 1.5; " + G + "; wait 4; shot %s; " + S
steps = ["wait 2", "click .6 .7", "wait 2", "circle .55 .4 .2 6", "circle .6 .5 .2 8", S, again % "reload", hurt(.6), again % "torn", hurt(.001), again % "gone"]
sys.exit(subprocess.call(["node", os.path.join(os.path.dirname(__file__), "webtest.mjs"), url, out, "--game", "--sizes", "1280x720", "--do", "; ".join(steps)]))

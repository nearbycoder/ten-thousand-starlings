using System;
using System.Collections.Generic;
using Starlings.Core;
using UnityEngine;
#if UNITY_WEBGL
using UnityEngine.Networking;
#endif
namespace Starlings
{
    /// Where pictures come from. Desktop and phone apps carry everything in Resources. The web page carries the marsh and what every act shares;
    /// each later act is a pack beside the page (StreamingAssets/acts, made by Editor/ActPacks.cs), fetched into the browser's store while the player is still busy in the act before.
    public static class Art
    {
        public static T Load<T>(string path) where T : UnityEngine.Object
        {
#if UNITY_WEBGL
            var p = Of(path); if (p != null) return p.Bundle ? p.Bundle.LoadAsset<T>(path.Substring(6)) : null;
#endif
            return Resources.Load<T>(path);
        }
        /// A stem of the music. On the web page those of a later act are in its pack: ask when Ready(act).
        public static ResourceRequest Song(string file)
        {
#if UNITY_WEBGL
            int e = file.IndexOf('_'); var p = e < 0 ? null : Find(file.Substring(0, e)); if (p != null) return p.Bundle ? p.Bundle.LoadAssetAsync<AudioClip>(file) : null;
#endif
            return Resources.LoadAsync<AudioClip>("Audio/music/" + file);
        }
        /// Height over width of a card. Builds carry pictures squeezed to powers of two (tools/fit.py) and their true sizes in cards.txt; in the editor the picture itself knows.
        public static float Aspect(string card, Texture2D t)
        {
            if (_true == null) { _true = new Dictionary<string, float>(StringComparer.Ordinal); var f = Resources.Load<TextAsset>("cards"); if (f) foreach (var l in f.text.Split('\n')) { var w = l.Split(' '); if (w.Length == 3 && int.TryParse(w[1], out int x) && int.TryParse(w[2], out int y) && x > 0) _true[w[0]] = (float)y / x; } }
            return _true.TryGetValue(card, out float a) ? a : t ? (float)t.height / t.width : 0.4f;
        }
        static Dictionary<string, float> _true;
#if !UNITY_WEBGL
        public static bool Ready(ActId a) => true; public static bool Failed(ActId a) => false; public static float Progress(ActId a) => 1; public static void Tick(ActId now, int open) { } public static void Need(ActId a) { }
#else
        sealed class Pack { public string Name, File; public AssetBundle Bundle; public UnityWebRequest Req; public AssetBundleCreateRequest Open; public bool Wanted, Warm; public int Tries; public float RetryAt, DropAt; }
        /// Throws the bytes away: only the browser's own store should have them.
        sealed class Sink : DownloadHandlerScript { public Sink() : base(new byte[1 << 16]) { } protected override bool ReceiveData(byte[] d, int n) => true; }
        static Dictionary<string, Pack> _packs; static Pack _warming; static UnityWebRequest _warmReq; static float _warmAt = 20;
        static string Name(ActId a) => a.ToString().ToLowerInvariant();
        static Pack Of(string path) { if (!path.StartsWith("Cards/", StringComparison.Ordinal)) return null; int e = path.IndexOf('/', 6); return e < 0 ? null : Find(path.Substring(6, e - 6)); }
        static Pack Find(string name)
        {
            if (_packs == null)
            {
                _packs = new Dictionary<string, Pack>(); var t = Resources.Load<TextAsset>("packs"); string kind = SystemInfo.SupportsTextureFormat(TextureFormat.DXT5) ? "dxt" : "astc";
                if (t != null) foreach (var l in t.text.Split('\n')) { var w = l.Trim().Split(' '); if (w.Length == 3 && w[0] == kind) _packs[w[1]] = new Pack { Name = w[1], File = w[2] }; }
                if (t != null && _packs.Count == 0) foreach (var l in t.text.Split('\n')) { var w = l.Trim().Split(' '); if (w.Length == 3) _packs[w[1]] = new Pack { Name = w[1], File = w[2] }; }      // a quick build has only one kind
            }
            return _packs.TryGetValue(name, out var p) ? p : null;
        }
        public static bool Ready(ActId a) { var p = Find(Name(a)); return p == null || p.Bundle; }
        /// Three tries and no luck: play on with what there is, and try again now and then.
        public static bool Failed(ActId a) { var p = Find(Name(a)); return p != null && !p.Bundle && p.Tries >= 3; }
        public static float Progress(ActId a) { var p = Find(Name(a)); return p == null || p.Bundle || p.Open != null ? 1 : p.Req != null ? Mathf.Clamp01(p.Req.downloadProgress) : 0; }
        static string Url(Pack p) => Application.streamingAssetsPath + "/acts/" + p.File;
        public static void Need(ActId a)
        {
            var p = Find(Name(a)); foreach (var q in _packs.Values) if (q != p) { if (q.Wanted) q.DropAt = Time.realtimeSinceStartup + 10; q.Wanted = false; }      // it goes a little later: its music is still fading (Tick)
            if (p != null) p.Wanted = true;
        }
        /// Every frame. now = the act being played, open = how many acts are open.
        public static void Tick(ActId now, int open)
        {
            Find(""); float t = Time.realtimeSinceStartup; bool busy = false;
            foreach (var p in _packs.Values)
            {
                if (!p.Wanted && p.Bundle && t >= p.DropAt) { p.Bundle.Unload(false); p.Bundle = null; }
                if (p.Open != null) { busy = true; if (!p.Open.isDone) continue; p.Bundle = p.Open.assetBundle; p.Open = null; if (!p.Bundle) { p.Tries++; p.RetryAt = t + 5; } else { p.Tries = 0; p.Warm = true; if (!p.Wanted) { p.Bundle.Unload(false); p.Bundle = null; } } continue; }
                if (p.Req != null)
                {
                    busy = true; if (!p.Req.isDone) continue; bool ok = p.Req.result == UnityWebRequest.Result.Success; var data = ok ? p.Req.downloadHandler.data : null; p.Req.Dispose(); p.Req = null;
                    if (data != null && data.Length > 0) p.Open = AssetBundle.LoadFromMemoryAsync(data); else { p.Tries++; p.RetryAt = t + (p.Tries < 3 ? 1.5f * p.Tries : 20f); } continue;
                }
                if (p.Wanted && !p.Bundle && t >= p.RetryAt) { busy = true; if (_warmReq != null && _warming == p) { _warmReq.Abort(); } p.Req = UnityWebRequest.Get(Url(p)); p.Req.SendWebRequest(); }
            }
            // While nothing is needed at once: fetch the next act, then the others that are open.
            if (_warmReq != null) { if (_warmReq.isDone) { if (_warmReq.result == UnityWebRequest.Result.Success) _warming.Warm = true; else _warmAt = t + 30; _warmReq.Dispose(); _warmReq = null; _warmAt = Mathf.Max(_warmAt, t + 4); } return; }
            if (busy || t < _warmAt) return;
            for (int k = 1; k <= 5; k++)
            {
                int i = ((int)now + k) % 5; if (i > open) continue; var p = Find(Name((ActId)i)); if (p == null || p.Warm || p.Bundle) continue;
                _warming = p; _warmReq = new UnityWebRequest(Url(p), "GET", new Sink(), null); _warmReq.SendWebRequest(); return;
            }
        }
#endif
    }
}

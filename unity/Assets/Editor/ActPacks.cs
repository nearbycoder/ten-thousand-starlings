using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;
namespace Starlings.EditorTools
{
    /// The pictures and the music of the later acts for the web page, one file per act (Game/Flow/Art.cs fetches them). Only ever runs in a copy of the project made for building:
    /// it takes the folders out of Resources, so that they are not in the first download as well.
    public static class ActPacks
    {
        static readonly string[] Acts = { "town", "coast", "city", "crossing" };
        public const string Home = "Assets/ActPacks", Out = "Assets/StreamingAssets/acts", List = "Assets/Resources/packs.txt";
        [InitializeOnLoadMethod] static void Hook() { Kit.EditorTools.Build.BeforeWeb = Make; Kit.EditorTools.Build.BeforeApp = Undo; }

        static void Make(bool phone)
        {
            OneGrain(); string kind = phone ? "astc" : "dxt"; if (!AssetDatabase.IsValidFolder(Home)) AssetDatabase.CreateFolder("Assets", "ActPacks");
            foreach (var a in Acts) { string from = "Assets/Resources/Cards/" + a, to = Home + "/" + a; if (AssetDatabase.IsValidFolder(from)) { if (AssetDatabase.IsValidFolder(to)) AssetDatabase.DeleteAsset(to); var e = AssetDatabase.MoveAsset(from, to); if (e != "") Debug.LogError("PACKS " + e); } }
            foreach (var a in Acts) foreach (var f in Songs("Assets/Resources/Audio/music", a)) { var e = AssetDatabase.MoveAsset(f, Home + "/" + a + "/" + Path.GetFileName(f)); if (e != "") Debug.LogError("PACKS " + e); }
            string tmp = "Temp/packs-" + kind, dir = Out + "/" + kind; if (Directory.Exists(tmp)) Directory.Delete(tmp, true); Directory.CreateDirectory(tmp); if (Directory.Exists(dir)) Directory.Delete(dir, true); Directory.CreateDirectory(dir);
            var defs = new List<AssetBundleBuild>();
            foreach (var a in Acts)
            {
                var files = Directory.GetFiles(Home + "/" + a, "*.png").Select(f => f.Replace('\\', '/')).OrderBy(f => f, System.StringComparer.Ordinal).ToArray(); if (files.Length == 0) continue; var songs = Songs(Home + "/" + a, a);
                defs.Add(new AssetBundleBuild { assetBundleName = a, assetNames = files.Concat(songs).ToArray(), addressableNames = files.Select(f => a + "/" + Path.GetFileNameWithoutExtension(f)).Concat(songs.Select(f => Path.GetFileNameWithoutExtension(f))).ToArray() });
            }
            var man = BuildPipeline.BuildAssetBundles(new BuildAssetBundlesParameters { outputPath = tmp, bundleDefinitions = defs.ToArray(), options = BuildAssetBundleOptions.ChunkBasedCompression | BuildAssetBundleOptions.StrictMode, targetPlatform = BuildTarget.WebGL, subtarget = (int)EditorUserBuildSettings.webGLBuildSubtarget });
            if (!man) { Debug.LogError("BUILD act packs failed"); EditorApplication.Exit(5); return; }
            var lines = File.Exists(List) ? File.ReadAllLines(List).Where(l => l.Length > 0 && !l.StartsWith(kind + " ")).ToList() : new List<string>();
            foreach (var d in defs)
            {
                string name = d.assetBundleName + "-" + man.GetAssetBundleHash(d.assetBundleName).ToString().Substring(0, 10) + ".bin"; File.Copy(tmp + "/" + d.assetBundleName, dir + "/" + name); lines.Add(kind + " " + d.assetBundleName + " " + kind + "/" + name);
                Debug.Log("BUILD act pack " + kind + " " + d.assetBundleName + " " + (new FileInfo(dir + "/" + name).Length / 1048576f).ToString("0.0") + " MB, " + d.assetNames.Length + " pictures and stems");
            }
            File.WriteAllText(List, string.Join("\n", lines) + "\n"); AssetDatabase.Refresh();
        }
        /// The pipeline ships ten film grain pictures (2.5 MB that do not pack) and the game uses the first. The other nine places get the first one too.
        static void OneGrain()
        {
            try
            {
                var t = typeof(UnityEngine.Rendering.Universal.UniversalRenderPipelineAsset).Assembly.GetType("UnityEngine.Rendering.Universal.UniversalRenderPipelineFilmGrainResources");
                var get = typeof(UnityEngine.Rendering.GraphicsSettings).GetMethods().First(m => m.Name == "GetRenderPipelineSettings" && m.IsGenericMethod && m.GetParameters().Length == 0); var o = get.MakeGenericMethod(t).Invoke(null, null);
                var p = t.GetProperty("textures"); var a = (Texture2D[])p.GetValue(o); if (a == null || a.Length < 2 || !a[0]) { Debug.LogWarning("PACKS no grain list"); return; }
                p.SetValue(o, Enumerable.Repeat(a[0], a.Length).ToArray()); foreach (var g in Resources.FindObjectsOfTypeAll<UnityEngine.Rendering.RenderPipelineGlobalSettings>()) EditorUtility.SetDirty(g); AssetDatabase.SaveAssets(); Debug.Log("PACKS one grain picture instead of " + a.Length);
            }
            catch (System.Exception e) { Debug.LogWarning("PACKS grain: " + e.Message); }
        }
        static string[] Songs(string dir, string act) => Directory.GetFiles(dir, act + "_*.ogg").Select(f => f.Replace('\\', '/')).OrderBy(f => f, System.StringComparer.Ordinal).ToArray();
        /// Apps carry everything: put back what a web build in the same copy took away.
        static void Undo()
        {
            foreach (var a in Acts) if (Directory.Exists(Home + "/" + a)) foreach (var f in Songs(Home + "/" + a, a)) AssetDatabase.MoveAsset(f, "Assets/Resources/Audio/music/" + Path.GetFileName(f));
            foreach (var a in Acts) { string from = Home + "/" + a, to = "Assets/Resources/Cards/" + a; if (AssetDatabase.IsValidFolder(from) && !AssetDatabase.IsValidFolder(to)) AssetDatabase.MoveAsset(from, to); }
            AssetDatabase.DeleteAsset(Out); AssetDatabase.DeleteAsset(List); if (AssetDatabase.IsValidFolder(Home)) AssetDatabase.DeleteAsset(Home); AssetDatabase.Refresh();
        }
    }
}

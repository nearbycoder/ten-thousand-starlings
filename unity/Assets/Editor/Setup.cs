using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.Build;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using Object = UnityEngine.Object;
namespace Starlings.EditorTools
{
    /// Everything about the project that is not a file somebody wrote: scene, pipelines for the four tiers, quality levels, player settings, shaders to include.
    /// Safe to run again: PROJ=<copy> tools/unity.sh Starlings.EditorTools.Setup.Run      (after the shared kit's setup, if that is used: this one wins)
    public static class Setup
    {
        public static readonly string[] Tiers = { "Low", "Medium", "High", "Ultra" };
        const string Dir = "Assets/Settings";

        /// The shared kit's setup (tools/build.sh runs it before every build) calls this last, so what we need here wins.
        [Kit.EditorTools.SetupStep(50)] public static void Run()
        {
            Directory.CreateDirectory(Dir); AssetDatabase.Refresh(); var pipes = Tiers.Select((n, i) => Pipeline(n, i)).ToArray();
            Step("quality", () => Levels(pipes)); Step("player", Player); Step("layers", Layers); Step("shaders", Shaders); Step("scene", Scene);
            AssetDatabase.SaveAssets(); Debug.Log("SETUP ok");
        }
        static void Step(string what, Action a) { try { a(); } catch (Exception e) { Debug.LogError("SETUP " + what + " failed: " + e); } }

        static T Asset<T>(string path, Func<T> make) where T : Object { var a = AssetDatabase.LoadAssetAtPath<T>(path); if (!a) { a = make(); AssetDatabase.CreateAsset(a, path); } return a; }
        static void Set(SerializedObject o, string n, object v)
        {
            var p = o.FindProperty(n); if (p == null) { Debug.LogWarning("SETUP no property " + n + " on " + o.targetObject.GetType().Name); return; }
            switch (v) { case bool b: p.boolValue = b; break; case int i: p.intValue = i; break; case float f: p.floatValue = f; break; case Object x: p.objectReferenceValue = x; break; }
        }

        static UniversalRenderPipelineAsset Pipeline(string name, int t)
        {
            var post = AssetDatabase.LoadAssetAtPath<PostProcessData>("Packages/com.unity.render-pipelines.universal/Runtime/Data/PostProcessData.asset");
            var rd = Asset($"{Dir}/{name}Renderer.asset", () => ScriptableObject.CreateInstance<UniversalRendererData>()); rd.postProcessData = post; rd.renderingMode = RenderingMode.Forward;
            { var ro = new SerializedObject(rd); Set(ro, "m_IntermediateTextureMode", 0); ro.ApplyModifiedPropertiesWithoutUndo(); }
            // Every renderer feature written in this game (namespace Starlings) is added to all four tiers.
            foreach (var ty in TypeCache.GetTypesDerivedFrom<ScriptableRendererFeature>().Where(x => !x.IsAbstract && (x.Namespace ?? "").StartsWith("Starlings", StringComparison.Ordinal)).OrderBy(x => x.Name, StringComparer.Ordinal)) Feature(rd, ty);
            EditorUtility.SetDirty(rd);
            // Renderer 1 is plain: the mirrored camera under the water uses it.
            var pm = Asset($"{Dir}/MirrorRenderer.asset", () => ScriptableObject.CreateInstance<UniversalRendererData>()); pm.postProcessData = post; pm.renderingMode = RenderingMode.Forward; EditorUtility.SetDirty(pm);

            var a = Asset($"{Dir}/{name}.asset", () => UniversalRenderPipelineAsset.Create(rd)); var o = new SerializedObject(a);
            { var l = o.FindProperty("m_RendererDataList"); l.arraySize = 2; l.GetArrayElementAtIndex(0).objectReferenceValue = rd; l.GetArrayElementAtIndex(1).objectReferenceValue = pm; }
            Set(o, "m_RequireDepthTexture", true); Set(o, "m_RequireOpaqueTexture", true); Set(o, "m_SupportsHDR", true); Set(o, "m_MSAA", new[] { 1, 2, 4, 4 }[t]); Set(o, "m_RenderScale", 1f);
            Set(o, "m_MainLightRenderingMode", 1); Set(o, "m_MainLightShadowsSupported", true); Set(o, "m_MainLightShadowmapResolution", new[] { 1024, 2048, 4096, 4096 }[t]);
            Set(o, "m_AdditionalLightsRenderingMode", 1); Set(o, "m_AdditionalLightsPerObjectLimit", new[] { 4, 6, 8, 8 }[t]); Set(o, "m_AdditionalLightShadowsSupported", false);
            Set(o, "m_ShadowDepthBias", 1f); Set(o, "m_ShadowNormalBias", .6f); Set(o, "m_SoftShadowsSupported", true); Set(o, "m_SoftShadowQuality", new[] { 1, 2, 3, 3 }[t]);
            Set(o, "m_ColorGradingMode", 1); Set(o, "m_ColorGradingLutSize", 32); Set(o, "m_UseSRPBatcher", true); Set(o, "m_SupportsDynamicBatching", false); o.ApplyModifiedPropertiesWithoutUndo();
            // Unity 7 keeps shadow distance and cascades in a volume component. The camera stands up to 110 units back, so shadows reach far.
            var vp = Asset($"{Dir}/{name}Volume.asset", () => ScriptableObject.CreateInstance<VolumeProfile>()); if (!vp.TryGet<ShadowsVolumeOverride>(out var sv)) { sv = vp.Add<ShadowsVolumeOverride>(false); sv.name = "Shadows"; AssetDatabase.AddObjectToAsset(sv, vp); }
            sv.maxShadowDistance.Override(new[] { 140f, 170f, 200f, 220f }[t]); sv.cascadeCount.Override(new[] { 1, 2, 2, 4 }[t]); sv.cascadeSplit0.Override(t == 3 ? .2f : .4f); sv.cascadeSplit1.Override(.4f); sv.cascadeSplit2.Override(.65f); sv.lastCascadeBorder.Override(.15f); EditorUtility.SetDirty(sv); EditorUtility.SetDirty(vp);
            a.volumeProfile = vp; EditorUtility.SetDirty(a); return a;
        }
        static void Feature(UniversalRendererData rd, Type ty)
        {
            if (rd.rendererFeatures.Any(x => x && x.GetType() == ty)) return;
            var f = (ScriptableRendererFeature)ScriptableObject.CreateInstance(ty); f.name = ty.Name; AssetDatabase.AddObjectToAsset(f, rd); AssetDatabase.TryGetGUIDAndLocalFileIdentifier(f, out _, out long id);
            var o = new SerializedObject(rd); var l = o.FindProperty("m_RendererFeatures"); var map = o.FindProperty("m_RendererFeatureMap"); l.arraySize++; l.GetArrayElementAtIndex(l.arraySize - 1).objectReferenceValue = f;
            if (map != null) { map.arraySize = l.arraySize; map.GetArrayElementAtIndex(l.arraySize - 1).longValue = id; }
            o.ApplyModifiedPropertiesWithoutUndo();
        }

        static void Levels(RenderPipelineAsset[] pipes)
        {
            GraphicsSettings.defaultRenderPipeline = pipes[2]; var q = new SerializedObject(AssetDatabase.LoadAllAssetsAtPath("ProjectSettings/QualitySettings.asset")[0]); var l = q.FindProperty("m_QualitySettings"); l.arraySize = 4;
            for (int i = 0; i < 4; i++)
            {
                var e = l.GetArrayElementAtIndex(i); void I(string n, int v) { var p = e.FindPropertyRelative(n); if (p != null) p.intValue = v; } void F(string n, float v) { var p = e.FindPropertyRelative(n); if (p != null) p.floatValue = v; }
                e.FindPropertyRelative("name").stringValue = Tiers[i]; e.FindPropertyRelative("customRenderPipeline").objectReferenceValue = pipes[i]; I("vSyncCount", 1); I("anisotropicTextures", i == 0 ? 0 : 1); I("globalTextureMipmapLimit", 0); F("lodBias", new[] { 1f, 1.5f, 2f, 3f }[i]);
                e.FindPropertyRelative("excludedTargetPlatforms")?.ClearArray();
            }
            q.FindProperty("m_CurrentQuality").intValue = 2; var per = q.FindProperty("m_PerPlatformDefaultQuality"); per.ClearArray(); int k = 0;
            foreach (var (n, v) in new[] { ("Android", 0), ("iPhone", 1), ("Standalone", 2), ("WebGL", 1) }) { per.InsertArrayElementAtIndex(k); var e = per.GetArrayElementAtIndex(k++); e.FindPropertyRelative("first").stringValue = n; e.FindPropertyRelative("second").intValue = v; }
            q.ApplyModifiedPropertiesWithoutUndo();
        }

        static void Player()
        {
            PlayerSettings.companyName = "nearbycoder"; PlayerSettings.productName = "Ten Thousand Starlings"; PlayerSettings.colorSpace = ColorSpace.Linear; PlayerSettings.runInBackground = true; PlayerSettings.gcIncremental = true;
            Try("splash", () => { PlayerSettings.SplashScreen.show = false; PlayerSettings.SplashScreen.showUnityLogo = false; PlayerSettings.SplashScreen.backgroundColor = new Color(0.08f, 0.066f, 0.07f); });
            PlayerSettings.defaultScreenWidth = 1600; PlayerSettings.defaultScreenHeight = 900; PlayerSettings.fullScreenMode = FullScreenMode.FullScreenWindow; PlayerSettings.resizableWindow = true;
            PlayerSettings.defaultInterfaceOrientation = UIOrientation.AutoRotation; PlayerSettings.allowedAutorotateToPortrait = PlayerSettings.allowedAutorotateToLandscapeLeft = PlayerSettings.allowedAutorotateToLandscapeRight = true; PlayerSettings.allowedAutorotateToPortraitUpsideDown = false; PlayerSettings.statusBarHidden = true;
            foreach (var t in new[] { NamedBuildTarget.Standalone, NamedBuildTarget.Android }) PlayerSettings.SetApplicationIdentifier(t, "com.nearbycoder.tenthousandstarlings");
            Try("CoreCLR", () => PlayerSettings.SetScriptingBackend(NamedBuildTarget.Standalone, ScriptingImplementation.CoreCLR));
            Try("Android", () =>
            {
                PlayerSettings.SetScriptingBackend(NamedBuildTarget.Android, ScriptingImplementation.IL2CPP); PlayerSettings.SetManagedStrippingLevel(NamedBuildTarget.Android, ManagedStrippingLevel.Medium);
                PlayerSettings.Android.targetArchitectures = AndroidArchitecture.ARM64; PlayerSettings.Android.targetSdkVersion = AndroidSdkVersions.AndroidApiLevelAuto; PlayerSettings.Android.renderOutsideSafeArea = true; PlayerSettings.Android.useCustomKeystore = false;
            });
            Try("Web", () =>
            {
                PlayerSettings.WebGL.exceptionSupport = WebGLExceptionSupport.ExplicitlyThrownExceptionsOnly; PlayerSettings.WebGL.initialMemorySize = 256; PlayerSettings.WebGL.maximumMemorySize = 2048; PlayerSettings.WebGL.threadsSupport = false; PlayerSettings.WebGL.powerPreference = WebGLPowerPreference.HighPerformance;
                PlayerSettings.WebGL.showDiagnostics = false; PlayerSettings.WebGL.debugSymbolMode = WebGLDebugSymbolMode.Off; PlayerSettings.WebGL.dataCaching = false; PlayerSettings.SetManagedStrippingLevel(NamedBuildTarget.WebGL, ManagedStrippingLevel.Medium);
            });
            var ps = new SerializedObject(AssetDatabase.LoadAllAssetsAtPath("ProjectSettings/ProjectSettings.asset")[0]); Set(ps, "activeInputHandler", 1); ps.ApplyModifiedPropertiesWithoutUndo(); EditorSettings.serializationMode = SerializationMode.ForceText;
        }
        static void Try(string what, Action a) { try { a(); } catch (Exception e) { Debug.LogWarning("SETUP " + what + " skipped: " + e.Message); } }

        static void Layers()
        {
            var tm = new SerializedObject(AssetDatabase.LoadAllAssetsAtPath("ProjectSettings/TagManager.asset")[0]); var l = tm.FindProperty("layers");
            // 4 is Unity's built-in Water layer: here it means "not in the mirror". Its name cannot be changed, so code uses the number.
            var six = l.GetArrayElementAtIndex(6); if (string.IsNullOrEmpty(six.stringValue)) six.stringValue = "NoReflect"; tm.ApplyModifiedPropertiesWithoutUndo();
        }

        /// Shaders that only code asks for (Shader.Find) are left out of builds unless they are listed.
        public static void Shaders()
        {
            var gs = new SerializedObject(AssetDatabase.LoadAllAssetsAtPath("ProjectSettings/GraphicsSettings.asset")[0]); var inc = gs.FindProperty("m_AlwaysIncludedShaders");
            for (int i = inc.arraySize - 1; i >= 0; i--) if (!inc.GetArrayElementAtIndex(i).objectReferenceValue) inc.DeleteArrayElementAtIndex(i);
            var dirs = new[] { "Assets/Shaders", "Assets/Game" }.Where(AssetDatabase.IsValidFolder).ToArray();
            foreach (var g in AssetDatabase.FindAssets("t:Shader", dirs))
            {
                var s = AssetDatabase.LoadAssetAtPath<Shader>(AssetDatabase.GUIDToAssetPath(g)); if (!s) continue; bool have = false; for (int i = 0; i < inc.arraySize; i++) have |= inc.GetArrayElementAtIndex(i).objectReferenceValue == s;
                if (!have) { inc.InsertArrayElementAtIndex(inc.arraySize); inc.GetArrayElementAtIndex(inc.arraySize - 1).objectReferenceValue = s; }
            }
            gs.ApplyModifiedPropertiesWithoutUndo();
        }

        static void Scene()
        {
            EditorBuildSettings.scenes = new[] { new EditorBuildSettingsScene("Assets/Main.unity", true) }; if (File.Exists("Assets/Main.unity")) return;
            var s = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single); new GameObject("Director").AddComponent<Director>();
            RenderSettings.skybox = null; RenderSettings.ambientMode = AmbientMode.Flat; RenderSettings.ambientLight = Color.black; RenderSettings.fog = false; RenderSettings.defaultReflectionMode = DefaultReflectionMode.Custom;
            EditorSceneManager.SaveScene(s, "Assets/Main.unity");
        }
    }

    /// How pictures come in. Cards: _col is colour with alpha, _nrm and _ext are data. Grounds repeat, everything else is clamped.
    public sealed class TextureRules : AssetPostprocessor
    {
        static readonly bool Draft = Environment.GetEnvironmentVariable("TTS_DRAFT") == "1";    // the capture copies: no slow compression
        public override uint GetVersion() => 6;
        void OnPreprocessTexture()
        {
            string p = assetPath; if (!p.StartsWith("Assets/Resources/", StringComparison.Ordinal) && !p.StartsWith(ActPacks.Home + "/", StringComparison.Ordinal)) return; bool card = p.Contains("/Cards/") || p.StartsWith(ActPacks.Home), bird = p.Contains("/Birds/"); if (!card && !bird) return;
            var ti = (TextureImporter)assetImporter; string n = Path.GetFileNameWithoutExtension(p); bool data = n.EndsWith("_nrm") || n.EndsWith("_ext") || n.EndsWith("_normal") || n.EndsWith("_orm"), col = !data;
            ti.textureType = TextureImporterType.Default; ti.sRGBTexture = col; ti.alphaSource = TextureImporterAlphaSource.FromInput; ti.alphaIsTransparency = false; ti.mipmapEnabled = true; ti.streamingMipmaps = false; ti.isReadable = false; ti.npotScale = TextureImporterNPOTScale.None;
            ti.mipmapFilter = TextureImporterMipFilter.KaiserFilter; ti.filterMode = FilterMode.Trilinear; ti.anisoLevel = 2;
            ti.wrapMode = card && IsGround(p, n) || bird ? TextureWrapMode.Repeat : TextureWrapMode.Clamp; if (ti.wrapMode == TextureWrapMode.Repeat && card) ti.anisoLevel = 8;
            if (col && card && ti.wrapMode == TextureWrapMode.Clamp) { ti.mipMapsPreserveCoverage = true; ti.alphaTestReferenceValue = 0.45f; } else ti.mipMapsPreserveCoverage = false;
            ti.maxTextureSize = 2048; ti.textureCompression = Draft ? TextureImporterCompression.Uncompressed : TextureImporterCompression.CompressedHQ;
            if (Draft) return; bool nrm = n.EndsWith("_nrm") || n.EndsWith("_normal"); bool ext = n.EndsWith("_ext");
            // Desktop BC7. Web: crunched DXT for computers, ASTC for phones (Kit/Editor/Build.cs writes ASTC into the settings and imports again; the build subtarget is ignored by BuildPlayer). Relief and extras need fewer pixels than colour: the picture lives in the colour.
            int small = card ? nrm ? 512 : ext ? 256 : 1024 : col ? 512 : 256; var web = ti.GetPlatformTextureSettings("WebGL"); bool phone = web.overridden && web.format.ToString().StartsWith("ASTC", StringComparison.Ordinal); if (p.Contains("/tree/oak") && !ext) small *= 2;    // same limits as tools/fit.py, which makes the final size
            ti.SetPlatformTextureSettings(new TextureImporterPlatformSettings { name = "Standalone", overridden = true, maxTextureSize = 2048, format = ext ? TextureImporterFormat.DXT1 : TextureImporterFormat.BC7, compressionQuality = 50 });
            ti.SetPlatformTextureSettings(phone ? new TextureImporterPlatformSettings { name = "WebGL", overridden = true, maxTextureSize = small, format = p.Contains("/tree/") || bird && col ? TextureImporterFormat.ASTC_6x6 : TextureImporterFormat.ASTC_8x8, compressionQuality = 50 }
                : new TextureImporterPlatformSettings { name = "WebGL", overridden = true, maxTextureSize = small, format = ext ? TextureImporterFormat.DXT1Crunched : TextureImporterFormat.DXT5Crunched, crunchedCompression = true, compressionQuality = col ? 60 : 50 });
            ti.SetPlatformTextureSettings(new TextureImporterPlatformSettings { name = "Android", overridden = true, maxTextureSize = small, format = col ? TextureImporterFormat.ASTC_5x5 : ext ? TextureImporterFormat.ASTC_8x8 : TextureImporterFormat.ASTC_6x6, compressionQuality = 50 });
        }
        /// A ground is a square tile named in a composition's "grounds", or simply a card file whose name says so.
        static bool IsGround(string path, string n)
        {
            string b = n; foreach (var x in new[] { "_col", "_nrm", "_ext" }) if (b.EndsWith(x)) b = b.Substring(0, b.Length - 4);
            string act = Path.GetFileName(Path.GetDirectoryName(path)); string key = "\"" + act + "/" + b + "\""; string dir = "Assets/Resources/Acts";
            if (Directory.Exists(dir)) foreach (var f in Directory.GetFiles(dir, "*.json"))
            { string t = File.ReadAllText(f); int g = t.IndexOf("\"grounds\"", StringComparison.Ordinal); if (g < 0) continue; int e = t.IndexOf(']', g); int k = t.IndexOf(key, g, StringComparison.Ordinal); if (k > 0 && (e < 0 || k < e)) return true; }
            foreach (var w in new[] { "ground", "mud", "sand", "grass_tile", "cobble", "paving", "asphalt", "road", "shingle", "deck_tile", "street", "tile", "quay_top", "roof_felt" }) if (b == w || b.StartsWith("gr_") || b.EndsWith("_" + w) || b.EndsWith("_ground")) return true;
            return false;
        }
        void OnPreprocessModel()
        {
            if (!assetPath.StartsWith("Assets/Resources/Birds/", StringComparison.Ordinal) || !(assetImporter is ModelImporter mi)) return; mi.isReadable = true; mi.importCameras = mi.importLights = false; mi.animationType = ModelImporterAnimationType.None;
        }
    }
}

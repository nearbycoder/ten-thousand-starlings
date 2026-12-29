using System;
using UnityEditor;
using UnityEngine;
namespace Starlings.EditorTools
{
    /// How the sound files in Resources/Audio come in. Desktop: music streams from disk, long textures stay compressed, short effects are ready to play.
    /// Browsers and phones: the slow stems stay compressed; the ones that carry the beat are unpacked, because a browser starts packed sound a few hundredths of a second late.
    public sealed class AudioImport : AssetPostprocessor
    {
        const string Root = "Assets/Resources/Audio/";
        public override uint GetVersion() => 5;
        void OnPreprocessAudio()
        {
            bool pack = assetPath.StartsWith(ActPacks.Home + "/", StringComparison.Ordinal); if (!pack && !assetPath.StartsWith(Root, StringComparison.Ordinal)) return; var a = (AudioImporter)assetImporter; string p = pack ? "music/" + System.IO.Path.GetFileName(assetPath) : assetPath.Substring(Root.Length); bool music = p.StartsWith("music/", StringComparison.Ordinal), amb = p.StartsWith("amb/", StringComparison.Ordinal);
            bool flock = amb && p.StartsWith("amb/flock", StringComparison.Ordinal), beat = music && (p.Contains("_pulse") || p.Contains("_melody") || p.Contains("_harmony"));
            a.forceToMono = false; a.loadInBackground = true;   // nobody waits for a sound: AudioView only plays what is ready a.ambisonic = false;
            var s = a.defaultSampleSettings; s.compressionFormat = AudioCompressionFormat.Vorbis; s.quality = music ? 0.62f : amb ? 0.5f : 0.6f; s.sampleRateSetting = AudioSampleRateSetting.PreserveSampleRate; s.preloadAudioData = amb;   // AudioView fetches the rest itself
            s.loadType = music ? AudioClipLoadType.Streaming : amb ? AudioClipLoadType.CompressedInMemory : AudioClipLoadType.DecompressOnLoad; a.defaultSampleSettings = s;
            var w = s; w.compressionFormat = AudioCompressionFormat.AAC; w.loadType = (music && !beat) || (amb && !flock) ? AudioClipLoadType.CompressedInMemory : AudioClipLoadType.DecompressOnLoad; w.quality = music ? 0.30f : 0.28f; a.SetOverrideSampleSettings("WebGL", w);
            var m = s; m.loadType = music || amb ? AudioClipLoadType.CompressedInMemory : AudioClipLoadType.DecompressOnLoad; m.quality = music ? 0.40f : 0.35f; a.SetOverrideSampleSettings("Android", m); a.SetOverrideSampleSettings("iOS", m);
        }
    }
}

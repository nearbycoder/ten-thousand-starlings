using System;
using System.Collections;
using System.Diagnostics;
using System.IO;
using Unity.Collections;
using UnityEngine;

namespace Kit.Test
{
    /// <summary>
    /// Records what the player shows and plays, frame by frame. Time moves by exactly 1/fps for each picture, so the film is smooth however slow the machine is,
    /// and the sound is the game's own mix, sample for sample. Needs ffmpeg. Desktop players only.
    /// </summary>
    public sealed class Recorder : MonoBehaviour
    {
        public string File { get; private set; } public int Frames { get; private set; } Process ff; Stream video; FileStream audio; byte[] bytes; string raw, silent; int rate, channels, oldVsync, oldTarget; bool sound;
#if UNITY_STANDALONE && !UNITY_EDITOR
        public static Recorder Begin(string dir, string name, int fps)
        {
            Directory.CreateDirectory(dir); var r = new GameObject("Recorder").AddComponent<Recorder>(); DontDestroyOnLoad(r.gameObject); r.File = Path.Combine(dir, name + ".mp4"); r.silent = Path.Combine(dir, name + ".video.mp4"); r.raw = Path.Combine(dir, name + ".f32"); int w = Screen.width & ~1, h = Screen.height & ~1;
            r.ff = Process.Start(new ProcessStartInfo("ffmpeg", $"-y -loglevel error -f rawvideo -pix_fmt rgba -s {Screen.width}x{Screen.height} -r {fps} -i - -vf \"vflip,crop={w}:{h}:0:0,scale=out_color_matrix=bt709:out_range=tv\" -c:v libx264 -preset veryfast -crf 14 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \"{r.silent}\"") { UseShellExecute = false, RedirectStandardInput = true, CreateNoWindow = true });
            r.video = r.ff.StandardInput.BaseStream; r.audio = new FileStream(r.raw, FileMode.Create); r.rate = AudioSettings.outputSampleRate; r.channels = AudioSettings.speakerMode switch { AudioSpeakerMode.Mono => 1, AudioSpeakerMode.Quad => 4, AudioSpeakerMode.Surround => 5, AudioSpeakerMode.Mode5point1 => 6, AudioSpeakerMode.Mode7point1 => 8, _ => 2 };
            r.oldVsync = QualitySettings.vSyncCount; r.oldTarget = Application.targetFrameRate; QualitySettings.vSyncCount = 0; Application.targetFrameRate = -1; Time.captureDeltaTime = 1f / fps; r.sound = AudioRenderer.Start(); r.StartCoroutine(r.Film()); return r;
        }
        IEnumerator Film()
        {
            var end = new WaitForEndOfFrame(); while (video != null)
            {
                yield return end; if (video == null) yield break;
                if (sound) { int n = AudioRenderer.GetSampleCountForCaptureFrame() * channels; if (n > 0) { using var s = new NativeArray<float>(n, Allocator.Temp); AudioRenderer.Render(s); var b = s.Reinterpret<byte>(4).ToArray(); audio.Write(b, 0, b.Length); } }
                var t = ScreenCapture.CaptureScreenshotAsTexture(); var d = t.GetRawTextureData<byte>(); if (bytes == null || bytes.Length != d.Length) bytes = new byte[d.Length]; d.CopyTo(bytes); Destroy(t); video.Write(bytes, 0, bytes.Length); Frames++;
            }
        }
        public void Finish()
        {
            if (video == null) return; if (sound) AudioRenderer.Stop(); long heard = audio.Length; audio.Dispose(); video.Flush(); video.Dispose(); video = null; ff.WaitForExit(300000); Time.captureDeltaTime = 0; QualitySettings.vSyncCount = oldVsync; Application.targetFrameRate = oldTarget;
            string a = heard > 0 ? $"-f f32le -ar {rate} -ac {channels} -i \"{raw}\" -map 0:v -map 1:a -c:a aac -b:a 256k -ac 2 " : ""; var p = Process.Start(new ProcessStartInfo("ffmpeg", $"-y -loglevel error -i \"{silent}\" {a}-c:v copy -movflags +faststart \"{File}\"") { UseShellExecute = false }); p.WaitForExit(300000);
            if (p.ExitCode == 0) { System.IO.File.Delete(silent); System.IO.File.Delete(raw); } else UnityEngine.Debug.LogError("ffmpeg could not join picture and sound"); if (heard == 0) UnityEngine.Debug.LogWarning("recorded without sound"); Destroy(gameObject);
        }
#else
        public static Recorder Begin(string dir, string name, int fps) => null; public void Finish() { }
#endif
    }
}

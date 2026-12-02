"""Voice every slide with edge-tts, build a narrated mp4 (each frame on screen for its audio plus a pad) and chapters.json; optionally add the audio to a PowerPoint.

Usage: python narrate_video.py script.json --out OUTDIR [--name "Training Name"] [--fresh] [--pptx deck.pptx]
script.json: {"voice": "en-US-AndrewNeural", "rate": "-5%", "pad": 1.0,
              "slides": [{"id": "title", "title": "...", "image": "frames/f00.png", "say": "..."}]}
Image paths are relative to script.json. Needs: pip install edge-tts imageio-ffmpeg mutagen (pywin32 + PowerPoint for --pptx).
"""
import argparse, asyncio, json, os, re, shutil, subprocess, sys

import edge_tts, imageio_ffmpeg
from mutagen.mp3 import MP3

FF = imageio_ffmpeg.get_ffmpeg_exe()


def spoken(t):
    """plain speech: dashes become pauses, symbols become words"""
    for dash in (chr(0x2014), chr(0x2013), " - "):   # long dash, short dash, spaced hyphen
        t = t.replace(dash, ", ")
    t = t.replace("&", " and ").replace("+", " plus ").replace("%", " percent")
    return re.sub(r"\s+", " ", t).strip()


async def tts(text, path, voice, rate):
    for k in range(6):   # the free service drops a request now and then; retry, then fail loudly
        try:
            await edge_tts.Communicate(spoken(text), voice, rate=rate).save(path)
            if os.path.getsize(path) > 1000:
                return
        except edge_tts.exceptions.NoAudioReceived:
            pass
        await asyncio.sleep(2 + 2 * k)
    raise RuntimeError(f"voice failed after 6 tries: {path}")


def ff(*a):
    subprocess.run([FF, "-y", "-loglevel", "error", *a], check=True)


def build_mp4(frames, audios, durs, seg_dir, mp4):
    lst = os.path.join(seg_dir, "list.txt")
    with open(lst, "w", encoding="utf-8") as f:
        for i, (fr, au, d) in enumerate(zip(frames, audios, durs)):
            seg = os.path.abspath(os.path.join(seg_dir, f"s{i:02}.mp4"))   # concat reads paths relative to list.txt, so absolute
            ff("-loop", "1", "-framerate", "30", "-i", fr, "-i", au,
               "-filter_complex", f"[1:a]aresample=48000,apad=whole_dur={d:.3f}[a]", "-map", "0:v", "-map", "[a]",
               "-t", f"{d:.3f}", "-vf", "scale=1920:1080,format=yuv420p", "-c:v", "libx264", "-crf", "20", "-tune", "stillimage",
               "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "2", seg)
            f.write(f"file '{seg.replace(os.sep, '/')}'\n")
    ff("-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", "-movflags", "+faststart", mp4)


def add_pptx_audio(src, dst, audios, durs):
    """copy the deck and put each slide's audio on it: plays on entry, hidden, slide advances when it ends"""
    import win32com.client
    shutil.copyfile(src, dst)
    app = win32com.client.Dispatch("PowerPoint.Application")
    pres = app.Presentations.Open(os.path.abspath(dst), ReadOnly=False, Untitled=False, WithWindow=False)
    try:
        if pres.Slides.Count != len(audios):
            raise SystemExit(f"deck has {pres.Slides.Count} slides, script has {len(audios)}")
        w = pres.PageSetup.SlideWidth; h = pres.PageSetup.SlideHeight
        for i, s in enumerate(pres.Slides):
            sh = s.Shapes.AddMediaObject2(os.path.abspath(audios[i]), False, True, w - 40, h - 40, 24, 24)
            ps = sh.AnimationSettings.PlaySettings
            ps.PlayOnEntry = True; ps.HideWhileNotPlaying = True
            t = s.SlideShowTransition; t.AdvanceOnTime = True; t.AdvanceTime = round(durs[i], 1)
        pres.Save()
    finally:
        pres.Close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("script"); ap.add_argument("--out", required=True)
    ap.add_argument("--name", default="Training Narrated"); ap.add_argument("--fresh", action="store_true")
    ap.add_argument("--pptx")
    a = ap.parse_args()
    cfg = json.load(open(a.script, encoding="utf-8"))
    base = os.path.dirname(os.path.abspath(a.script))
    voice, rate, pad = cfg.get("voice", "en-US-AndrewNeural"), cfg.get("rate", "-5%"), float(cfg.get("pad", 1.0))
    slides = cfg["slides"]
    aud, seg = os.path.join(a.out, "audio"), os.path.join(a.out, "segments")
    for d in (aud, seg):
        os.makedirs(d, exist_ok=True)
    frames, audios = [], []
    for i, s in enumerate(slides):
        fr = os.path.join(base, s["image"])
        if not os.path.exists(fr):
            raise SystemExit(f"missing image for slide {i}: {fr}")
        frames.append(fr)
        p = os.path.join(aud, f"a{i:02}.mp3"); audios.append(p)
        if a.fresh or not os.path.exists(p) or os.path.getsize(p) < 1000:
            asyncio.run(tts(s["say"], p, voice, rate))
    durs = [MP3(p).info.length + pad for p in audios]
    mp4 = os.path.join(a.out, a.name + ".mp4")
    build_mp4(frames, audios, durs, seg, mp4)
    t, chaps = 0.0, []
    for s, d in zip(slides, durs):
        chaps.append({"id": s.get("id", ""), "title": s.get("title", ""), "start": round(t, 2), "dur": round(d, 2)}); t += d
    json.dump({"voice": voice, "total": round(t, 2), "chapters": chaps},
              open(os.path.join(a.out, "chapters.json"), "w", encoding="utf-8"), indent=1)
    if a.pptx:
        add_pptx_audio(a.pptx, os.path.join(a.out, a.name + ".pptx"), audios, durs)
    print(f"{mp4}  {len(slides)} slides, {t / 60:.1f} min, voice {voice}")
    for c in chaps:
        print(f"{c['start']:7.2f}  {c['dur']:5.2f}  {c['title']}")


if __name__ == "__main__":
    main()

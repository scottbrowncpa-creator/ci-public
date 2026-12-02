"""Spot-check a narrated mp4: at chosen chapters the picture matches that slide's frame, speech starts there and the second before is quiet; total length matches the chapters.

Usage: python sync_check.py --video out.mp4 --chapters chapters.json --frames FRAMEDIR [chapter numbers, default 1 2 3]
Frames are matched in sorted name order to the chapters. Exit 0 = OK, 1 = a check failed.
"""
import argparse, glob, json, os, re, subprocess, sys, tempfile

import imageio_ffmpeg
import numpy as np
from PIL import Image

FF = imageio_ffmpeg.get_ffmpeg_exe()


def gray(path):
    return np.asarray(Image.open(path).convert("L").resize((480, 270)), dtype=float)


def frame_at(video, t, tmp):
    out = os.path.join(tmp, "probe.png")
    subprocess.run([FF, "-y", "-loglevel", "error", "-ss", f"{t:.2f}", "-i", video, "-frames:v", "1", out], check=True)
    return gray(out)


def peak_db(video, t, d):
    r = subprocess.run([FF, "-hide_banner", "-ss", f"{max(t, 0):.2f}", "-t", f"{d:.2f}", "-i", video, "-vn", "-af", "volumedetect",
                        "-f", "null", "-"], capture_output=True, text=True).stderr
    m = re.search(r"max_volume: (-?[\d.]+|-inf) dB", r)
    return float(m.group(1)) if m and m.group(1) != "-inf" else -99.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", required=True); ap.add_argument("--chapters", required=True); ap.add_argument("--frames", required=True)
    ap.add_argument("picks", nargs="*", type=int)
    a = ap.parse_args()
    ch = json.load(open(a.chapters, encoding="utf-8"))["chapters"]
    frames = sorted(glob.glob(os.path.join(a.frames, "*.png")) + glob.glob(os.path.join(a.frames, "*.jpg")))
    if len(frames) != len(ch):
        sys.exit(f"{len(frames)} frames vs {len(ch)} chapters")
    refs = [gray(f) for f in frames]
    r = subprocess.run([FF, "-hide_banner", "-i", a.video], capture_output=True, text=True).stderr
    h, m, s = re.search(r"Duration: (\d+):(\d+):([\d.]+)", r).groups()
    total, want = int(h) * 3600 + int(m) * 60 + float(s), ch[-1]["start"] + ch[-1]["dur"]
    ok = abs(total - want) < 0.5
    print(f"length {total:.2f}s vs chapters {want:.2f}s  diff {total - want:+.2f}s  {'OK' if ok else 'FAIL'}")
    with tempfile.TemporaryDirectory() as tmp:
        for i in (a.picks or [1, 2, 3]):
            c = ch[i]
            pic = frame_at(a.video, c["start"] + 0.6, tmp)
            best = int(np.argmin([np.abs(pic - f).mean() for f in refs]))
            speech, gap = peak_db(a.video, c["start"] + 0.2, 2.0), peak_db(a.video, c["start"] - 0.8, 0.6)
            good = best == i and speech > -30 and (i == 0 or gap < -50)
            ok &= good
            print(f"{c['title'][:24]:<24} at {c['start']:7.2f}s  picture=frame {best} (want {i})  speech {speech:.1f} dB  "
                  f"quiet before {gap:.1f} dB  {'OK' if good else 'FAIL'}")
    print("SYNC CHECK", "OK" if ok else "FAIL")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()

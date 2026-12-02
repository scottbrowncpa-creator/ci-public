"""build_scorm.py - wrap a narrated training mp4 (plus optional slide PDF) as a SCORM 1.2 zip any LMS can import; marks complete when the video is watched to the end.

Usage:
  python build_scorm.py --video v.mp4 --title "Course" --out course.zip
      [--pdf slides.pdf] [--chapters chapters.json] [--id course-id] [--complete-at 0.95]
      [--band 34495E] [--accent E0A100]   header colors, hex without #

--chapters: a JSON list of [seconds, "label"] pairs, or the chapters.json narrate_video.py writes. Shown as jump buttons.
Resume: the player saves the playback spot in cmi.core.lesson_location and picks up there.
No LMS found (opened as a plain file): the page still plays, it just tracks nothing.
"""
import argparse
import html
import json
import re
import sys
import zipfile
from pathlib import Path

MANIFEST = """<?xml version="1.0" encoding="UTF-8"?>
<manifest identifier="{id}" version="1.0"
  xmlns="http://www.imsproject.org/xsd/imscp_rootv1p1p2"
  xmlns:adlcp="http://www.adlnet.org/xsd/adlcp_rootv1p2"
  xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
  xsi:schemaLocation="http://www.imsproject.org/xsd/imscp_rootv1p1p2 imscp_rootv1p1p2.xsd http://www.imsglobal.org/xsd/imsmd_rootv1p2p1 imsmd_rootv1p2p1.xsd http://www.adlnet.org/xsd/adlcp_rootv1p2 adlcp_rootv1p2.xsd">
  <metadata>
    <schema>ADL SCORM</schema>
    <schemaversion>1.2</schemaversion>
  </metadata>
  <organizations default="org1">
    <organization identifier="org1">
      <title>{title}</title>
      <item identifier="item1" identifierref="res1" isvisible="true">
        <title>{title}</title>
        <adlcp:masteryscore>100</adlcp:masteryscore>
      </item>
    </organization>
  </organizations>
  <resources>
    <resource identifier="res1" type="webcontent" adlcp:scormtype="sco" href="index.html">
{files}
    </resource>
  </resources>
</manifest>
"""

PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<style>
body{{margin:0;font-family:Segoe UI,Arial,sans-serif;background:#f4f5f6;color:#222}}
header{{background:#{band};color:#fff;padding:14px 20px;border-bottom:4px solid #{accent}}}
header h1{{margin:0;font-size:20px;font-weight:600}}
main{{max-width:1100px;margin:0 auto;padding:16px}}
video{{width:100%;background:#000;border-radius:6px}}
.chapters{{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0}}
.chapters button{{border:1px solid #{band};background:#fff;color:#{band};border-radius:4px;padding:6px 10px;cursor:pointer;font-size:14px}}
.chapters button:hover{{background:#{band};color:#fff}}
.status{{font-size:14px;color:#444755;margin:8px 0}}
a.pdf{{color:#{band}}}
</style></head>
<body>
<header><h1>{title}</h1></header>
<main>
<video id="vid" controls preload="metadata" src="{video}"></video>
<div class="chapters">{buttons}</div>
<p class="status" id="status">Watch to the end to complete this course.</p>
{pdf_link}
</main>
<script>
var COMPLETE_AT = {complete_at};
var full = null;
function canSeek(t) {{
  for (var i = 0; i < vid.seekable.length; i++) if (vid.seekable.start(i) <= t && t <= vid.seekable.end(i)) return true;
  return false;
}}
// Some LMS servers send no byte ranges, so the player cannot jump. Load the whole file once, then jump.
async function seekTo(t, play) {{
  if (!canSeek(t) && !full) {{
    statusEl.textContent = "Loading the video so chapters can jump...";
    try {{
      var r = await fetch(vid.currentSrc || vid.src);
      full = URL.createObjectURL(await r.blob());
      vid.src = full;
      await new Promise(function (ok) {{ vid.addEventListener("loadedmetadata", ok, {{once: true}}); }});
    }} catch (e) {{}}
    statusEl.textContent = done ? "Completed." : "Watch to the end to complete this course.";
  }}
  vid.currentTime = t;
  if (play) vid.play();
}}
function findAPI(w) {{
  var n = 0;
  while (w && n < 12) {{
    if (w.API) return w.API;
    if (w.parent && w.parent !== w) {{ w = w.parent; n++; continue; }}
    break;
  }}
  return null;
}}
var api = findAPI(window) || (window.opener ? findAPI(window.opener) : null);
var vid = document.getElementById("vid"), statusEl = document.getElementById("status");
var done = false, started = new Date(), lastSave = 0, finished = false;
function get(k) {{ try {{ return api ? api.LMSGetValue(k) : ""; }} catch (e) {{ return ""; }} }}
function set(k, v) {{ try {{ if (api) api.LMSSetValue(k, String(v)); }} catch (e) {{}} }}
function commit() {{ try {{ if (api) api.LMSCommit(""); }} catch (e) {{}} }}
if (api) {{
  try {{ api.LMSInitialize(""); }} catch (e) {{}}
  var st = get("cmi.core.lesson_status");
  if (st === "completed" || st === "passed") {{ done = true; statusEl.textContent = "Completed. You can rewatch any part."; }}
  else {{ set("cmi.core.lesson_status", "incomplete"); commit(); }}
  var loc = parseFloat(get("cmi.core.lesson_location"));
  if (loc > 5) vid.addEventListener("loadedmetadata", function () {{
    if (loc < vid.duration - 5) {{ seekTo(loc, false); statusEl.textContent = "Picked up where you left off."; }}
  }}, {{once: true}});
}}
function markDone() {{
  if (done) return;
  done = true;
  set("cmi.core.lesson_status", "completed");
  set("cmi.core.score.raw", "100");
  commit();
  statusEl.textContent = "Completed.";
}}
vid.addEventListener("timeupdate", function () {{
  if (!vid.duration) return;
  if (vid.currentTime / vid.duration >= COMPLETE_AT) markDone();
  if (Math.abs(vid.currentTime - lastSave) >= 15) {{
    lastSave = vid.currentTime;
    set("cmi.core.lesson_location", Math.floor(vid.currentTime));
    commit();
  }}
}});
vid.addEventListener("ended", markDone);
document.querySelectorAll(".chapters button").forEach(function (b) {{
  b.onclick = function () {{ seekTo(+b.dataset.t, true); }};
}});
function hhmmss(s) {{
  s = Math.floor(s);
  var h = Math.floor(s / 3600), m = Math.floor(s % 3600 / 60), x = s % 60;
  return (h < 10 ? "0" : "") + h + ":" + (m < 10 ? "0" : "") + m + ":" + (x < 10 ? "0" : "") + x;
}}
function finish() {{
  if (finished || !api) return;
  finished = true;
  set("cmi.core.lesson_location", Math.floor(vid.currentTime || 0));
  set("cmi.core.session_time", hhmmss((new Date() - started) / 1000));
  set("cmi.core.exit", done ? "" : "suspend");
  commit();
  try {{ api.LMSFinish(""); }} catch (e) {{}}
}}
window.addEventListener("pagehide", finish);
window.addEventListener("beforeunload", finish);
</script>
</body></html>
"""


def mmss(t):
    t = int(t)
    return f"{t // 60}:{t % 60:02d}"


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--video", required=True)
    ap.add_argument("--title", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--pdf")
    ap.add_argument("--chapters")
    ap.add_argument("--id")
    ap.add_argument("--complete-at", type=float, default=0.95)
    ap.add_argument("--band", default="34495E")
    ap.add_argument("--accent", default="E0A100")
    a = ap.parse_args()

    video = Path(a.video)
    if not video.is_file():
        sys.exit(f"video not found: {video}")
    pdf = Path(a.pdf) if a.pdf else None
    if pdf and not pdf.is_file():
        sys.exit(f"pdf not found: {pdf}")
    if not 0.5 <= a.complete_at <= 1.0:
        sys.exit("--complete-at must be between 0.5 and 1.0")

    chapters = json.loads(Path(a.chapters).read_text(encoding="utf-8")) if a.chapters else []
    if isinstance(chapters, dict):  # chapters.json from narrate_video.py: {"chapters": [{"title", "start", ...}]}
        chapters = [[c["start"], c["title"]] for c in chapters.get("chapters", [])]
    buttons = "".join(
        f'<button type="button" data-t="{float(t)}">{html.escape(lbl)} ({mmss(t)})</button>'
        for t, lbl in chapters)
    cid = a.id or re.sub(r"[^A-Za-z0-9-]+", "-", a.title).strip("-").lower() or "course"
    title = html.escape(a.title)

    files = {"index.html": None, "video.mp4": video}
    pdf_link = ""
    if pdf:
        files["slides.pdf"] = pdf
        pdf_link = '<p><a class="pdf" href="slides.pdf" target="_blank" rel="noopener">Open the slides (PDF)</a></p>'

    page = PAGE.format(title=title, video="video.mp4", buttons=buttons,
                       pdf_link=pdf_link, complete_at=a.complete_at,
                       band=a.band.lstrip("#"), accent=a.accent.lstrip("#"))
    manifest = MANIFEST.format(
        id=cid, title=title,
        files="\n".join(f'      <file href="{n}"/>' for n in files))

    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("imsmanifest.xml", manifest)
        z.writestr("index.html", page)
        for name, src in files.items():
            if src is not None:
                z.write(src, name, compress_type=zipfile.ZIP_STORED)
    print(f"wrote {out} ({out.stat().st_size / 1e6:.1f} MB), {len(chapters)} chapters, files: {', '.join(files)}")


if __name__ == "__main__":
    main()

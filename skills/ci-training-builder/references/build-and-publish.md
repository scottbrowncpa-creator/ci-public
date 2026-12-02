# Build and publish

## Tools to install once

```
pip install edge-tts imageio-ffmpeg mutagen pillow numpy python-pptx rapidocr-onnxruntime
pip install pywin32      # Windows only, for --pptx audio and the PDF
python -m playwright install chromium
```

ffmpeg comes with imageio-ffmpeg, no separate install. python-pptx is for building your deck. PowerPoint on Windows is needed only to add audio to the deck and print the PDF. Everything else runs anywhere.

## Frames

scripts/make_frames.py builds 1920x1080 frames: a colored band with a small kicker ("STEP 3 OF 12"), the title, a one or two line caption, and the screenshot below with gold callout boxes. The title and end frames use the same band. Use the team's shared design system (SKILL.md, The look).

Look at every frame. A 2x2 contact sheet of four frames at a time is quick to scan.

## The deck

- One slide per step: title, the frame image or the cropped screenshot, 2 to 4 bullets.
- The narration goes in the speaker notes, so a live presenter can read it.
- Bullets that wrap need a hanging indent (in python-pptx set marL and indent on the paragraph and a buChar bullet).
- Print the PDF from PowerPoint, then look at each page. No near-empty last page.

## The voice

scripts/narrate_video.py reads a script.json:

```
{"voice": "en-US-AndrewNeural", "rate": "-5%", "pad": 1.0,
 "slides": [{"id": "title", "title": "Edstruments Basics", "image": "frames/f00.png", "say": "..."}, ...]}
```

- edge-tts is free and needs no account. AndrewNeural at -5% reads calm and clear. Try two or three voices on one paragraph before picking.
- Each slide stays up for its audio plus one second of quiet.
- Dashes and symbols are turned into words or commas before voicing so the voice does not read them out.
- It writes audio/aNN.mp3, a narrated mp4 and chapters.json (title, start, length for each slide). Run with --fresh to re-voice after a script change.
- --pptx <deck> copies the deck to "<name>.pptx" (so pass a --name ending in "Narrated") and puts each slide's audio on it, set to play on entry and move to the next slide when the audio ends. Windows with PowerPoint only.

Captions: the page shows the narration text under the player, so viewers who cannot play sound still get every word.

## The page

One HTML file, built from the same script. Top to bottom:

1. Title, one-line purpose, credit line ("Screens from <vendor>. Names and amounts changed.").
2. Watch the video: the player, then a row of chapter buttons, then the Downloads row.
3. Table of contents.
4. One section per step: title, annotated screenshot, bullets, a "What to say" fold with the narration, source links.
5. Where to go next.

Publish it as a claude.ai Artifact. Declare the assets and downloads capabilities. Upload the mp4 and PDF as assets; ship each PowerPoint as base64 text in a supporting file.

### Chapter jumps

The asset server does not answer range requests, so seeking fails. Fetch the whole video once, swap the player to the blob, then seek:

```js
let full = null;
async function loadFull() {
  if (full) return full;
  const r = await fetch(vid.currentSrc || vid.src);
  full = URL.createObjectURL(await r.blob());
  const t = vid.currentTime; vid.src = full; vid.currentTime = t;
  return full;
}
document.querySelectorAll(".chapters button").forEach(b => b.onclick = async () => {
  await loadFull(); vid.currentTime = +b.dataset.t; vid.play();
});
```

### Downloads

```js
(async () => {
  const dl = await claude.use("downloads");
  const btns = document.querySelectorAll("button.dl");
  if (!dl) { btns.forEach(b => b.disabled = true); note.textContent = "Downloads are not available in this view."; return; }
  btns.forEach(b => b.onclick = async () => {
    const r = await fetch(b.dataset.src);
    let data = await r.blob();
    if (b.dataset.b64) {                      // a PowerPoint shipped as base64 text
      const s = atob((await data.text()).trim());
      const u = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) u[i] = s.charCodeAt(i);
      data = u;
    }
    try { await dl.save({filename: b.dataset.name, data}); note.textContent = "Saved " + b.dataset.name; }
    catch (e) { note.textContent = e.code === "declined" ? "Download canceled." : "Could not download " + b.dataset.name; }
  });
})();
```

The viewer gets a prompt with the file name and size and has to say yes. Signed-out viewers get no downloads; the page says so.

### Where to publish from

The publish tool only reads files under the working folder. Stage the page's files in a folder there, not a temp folder.

## Sharing

The page starts private. The person who owns the training decides who gets the link. A public link means anyone with it can watch; downloads still need a sign-in.


## The LMS package (SCORM)

Most learning systems import a SCORM 1.2 zip as a course and track who finished it. scripts/build_scorm.py builds one from the narrated mp4:

```
python scripts/build_scorm.py --video "out/X Narrated.mp4" --pdf "X.pdf" --chapters out/chapters.json --title "X" --out "X SCORM.zip"
```

- The zip holds imsmanifest.xml, index.html (player, chapter buttons, slide PDF link), video.mp4 and slides.pdf.
- Complete when 95% is watched (--complete-at to change). Score 100 on complete. The spot is saved every 15 seconds so a viewer picks up where they left off.
- Opened outside an LMS it still plays; it just tracks nothing.
- Some LMS servers send no byte ranges. The player loads the whole video once before a chapter jump, same as the Artifact page.

Test before upload: unzip into a folder next to a small lms.html that defines window.API (LMSInitialize, LMSGetValue, LMSSetValue, LMSCommit, LMSFinish, LMSGetLastError returning "0") and iframes course/index.html. Serve the folder over http, jump a chapter, seek to the end, and check cmi.core.lesson_status reads "completed". Pick SCORM 1.2 if the LMS asks for a version.

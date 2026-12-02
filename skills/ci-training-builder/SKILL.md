---
name: ci-training-builder
description: "Build a shareable training: a page, a deck (PowerPoint and PDF) and a narrated video with chapters, from one script. Two kinds: a software walkthrough (screens from a live system like Edstruments, Intacct or Skyward, names masked) and a school finance lesson (how a school is funded, the budget, fund balance, for a board, staff or community). Use for 'make a training', 'walkthrough video', 'how-to for staff', 'board finance lesson', 'narrate the slides', 'training page'. Also: tutorial, onboarding video, explainer, voiceover, lesson page. Typos: trianing, traning, walkthru, narate, tutorail."
---

# Training builder

One script, five outputs: a page people open from a link, a PowerPoint (plain for a live presenter, and a narrated one that runs itself), a PDF, a narrated mp4 with chapters, and a SCORM zip for the LMS. Build them all from the same text so they never drift.

Two kinds of training use the same pipeline. Pick the recipe first.

| Kind | What it shows | Recipe |
|---|---|---|
| Software walkthrough | Real screens from a live system, step by step | references/software-walkthrough.md |
| School finance lesson | A school's own numbers, explained in plain words | references/finance-lesson.md |

Write the narration by references/narration.md. Then follow references/build-and-publish.md for the voice, the video, the deck and the page, and references/scrub-and-checks.md before anything is shared.

## The look

Use the team's shared design system in Claude for every deck, page and frame, if your team has one (in claude.ai: Artifacts, Design System; use the one marked default). Set --band and --accent on make_frames.py and build_scorm.py to its colors. Same colors, fonts and title band on every training, live or recorded, whoever builds it. No shared system yet: use the brand colors and logo, and say so in the plan line.

## The order

1. **Plan in one line.** Audience, kind, number of steps or lessons, where it will be shared. Example: "School staff, software walkthrough, 12 steps, page link sent to the team."
2. **Write the script first.** One file (content.py or script.json) holds every step: title, one-line caption, the narration, the screenshot or chart, and the source for each claim. Everything else is built from it.
3. **Capture or chart.** Walkthrough: screenshots with the masking script running (scrub-and-checks.md). Lesson: charts from the source workbook, read by header text, never by column position.
4. **Build.** Frames, deck, PDF, page from the script. Then the voice and the narrated video (scripts/narrate_video.py).
5. **Check.** OCR scrub scan at 0 hits, sync check, click-test the page, look at every rendered page and slide. A blind reviewer reads the steps against the source (help guide or workbook) with no other context.
6. **LMS package.** Wrap the narrated mp4 as SCORM 1.2 with scripts/build_scorm.py, chapters from chapters.json and the PDF as the slide download. Test it in a mock LMS (references/build-and-publish.md) before upload. Upload the zip to the LMS as a SCORM course; the plain mp4 is the fallback for an LMS without SCORM.
7. **Publish.** Page as a private Artifact first. The person who owns the training decides who gets the link.

## Rules that do not bend

- **Read-only in the live system.** Never save, approve, post or submit anything while capturing. Look and screenshot only.
- **No real names on anything shared.** People, vendors, schools, emails, phone numbers: masked before the screenshot, then checked by OCR after. Dollar amounts scaled by one factor so totals still tie to each other.
- **Credit the vendor.** "Screens from Edstruments. Steps checked against the Edstruments help guide." Link the guide articles each step came from.
- **Every claim has a source.** Walkthrough: the help guide article. Lesson: the workbook cell, statute or agency page. Sources go in the speaker notes and under each step on the page.
- **The voice says what the screen shows.** A figure on the slide is said exactly as shown, never rounded to something else.
- **Plain words.** Short sentences. No jargon without a one-line meaning. Write it the way you would say it to a new hire.

## Hard-won traps

- A PowerPoint file cannot be uploaded as an Artifact asset or supporting file. Ship the deck as base64 text and decode it in the page on click (build-and-publish.md has the code).
- The Artifact asset server does not serve byte ranges, so a video cannot seek. Load the whole file into a blob first, then jump to a chapter.
- Downloads from an Artifact page only work for signed-in viewers. Signed-out viewers see the video but not the download buttons. Say so on the page.
- The free voice service (edge-tts) drops a request now and then. When the voice comes back empty the script retries six times; any other network error stops the run, so just run it again.
- Narration timing comes from the real audio length plus one second, never a fixed seconds-per-slide.
- Wrapped bullets in a deck need a hanging indent or the second line starts under the bullet.

## Files

- references/software-walkthrough.md: capture, masking, step writing, help guide checks
- references/finance-lesson.md: lesson shape, number speech, tone for a public audience
- references/narration.md: how to write the narration, say numbers right, and check the audio
- references/build-and-publish.md: voice, video, deck, page, downloads
- references/scrub-and-checks.md: deny lists, OCR scan, sync check, click-test, blind review
- scripts/narrate_video.py: voice every slide, build the narrated mp4 and chapters, add audio to a deck
- scripts/sync_check.py: picture and speech line up at each chapter
- scripts/scrub_scan.py: OCR every image against the deny list, exit 1 on any hit
- scripts/mask.js and scripts/build_mask.py: on-screen masking for browser captures
- scripts/build_scorm.py: narrated mp4 (plus PDF and chapters) to a SCORM 1.2 zip; complete at 95% watched, resumes where the viewer left off
- scripts/make_frames.py: 1920x1080 frames with a title band and gold callout boxes
- scripts/example_script.json and scripts/example_names.json: starting files to copy

Quick run, from a folder holding script.json and the screenshots (scripts/ means the full path to this skill's scripts folder):

```
python scripts/make_frames.py script.json --out frames --logo logo.png
python scripts/narrate_video.py script.json --out out --name "My Training Narrated" --pptx "My Training.pptx"
python scripts/sync_check.py --video "out/My Training Narrated.mp4" --chapters out/chapters.json --frames frames 1 2
python scripts/scrub_scan.py --deny deny_names.txt frames
python scripts/build_scorm.py --video "out/My Training Narrated.mp4" --pdf "My Training.pdf" --chapters out/chapters.json --title "My Training" --out "My Training SCORM.zip"
```

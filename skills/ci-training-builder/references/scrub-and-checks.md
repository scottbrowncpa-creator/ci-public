# Scrub and checks

Nothing goes out until every check here has run and passed. "The script exited 0" is not proof: look at the output.

## Deny lists

Two plain text files, one name per line, # for comments:

- deny_names.txt: every person who could show on screen (staff roster, approvers, board members), every vendor (from the vendor list or AP report), the school, district and foundation names, street and city names that point to the school, email domains.
- Add the short forms people actually see: the school name cut short, first name plus last initial, a vendor name cut off in a narrow column.

The same lists feed the masking script (build_mask.py) and the OCR scan (scrub_scan.py), so a name masked on screen is also checked in the images.

## Masking (walkthroughs)

- scripts/build_mask.py reads names.json (people, vendors, places with their fakes, the dollar factor) and writes mask.js.
- Paste or inject mask.js into the browser tab before each capture. It replaces text, scales amounts, and keeps watching the page for new rows.
- It only scales amounts written with cents (1,234.56). Whole-dollar, K or M figures ($12,000, $1.2M) stay real: crop them out or mask them by hand, and check every frame for them.
- Clear it when done: reload the tab. Nothing is saved in the system.

## OCR scrub scan

```
python scripts/scrub_scan.py --deny deny_names.txt frames slides
```

OCRs every png and jpg in the folders and looks for any deny-list name. Exit 1 on any hit, with the file and the text it read. Run it on the frames, the slide images and the page screenshots. The target is 0 hits, every build.

Also search the text itself (script, notes, page HTML) for the same names. OCR misses small text; a plain text search does not.

## Amount check

Pick three amounts and prove the factor on each: real amount times the factor equals what the screen shows. Write the three down in the hand-over note.

## Sync check (narrated video)

```
python scripts/sync_check.py --video out.mp4 --chapters chapters.json --frames frames 1 8 10
```

At each chapter picked: the picture matches that slide's frame, speech starts within a second, and the second before is the quiet pad. Also checks total length against the chapters.

## Page click-test

- Every image loads, every table of contents link lands on its section, the folds open.
- At phone width (390 px) nothing scrolls sideways.
- On the published page: two chapter buttons jump to the right time, and each download opens its save prompt with the right name and size (cancel it). Test downloads signed in.

## Blind review

Give a fresh reviewer only the page (or the deck) and the sources: help guide links, or the workbook and statutes. No chat, no notes, no brief. Ask it to check each step or figure against the source and to list any name that looks real. Fix what it finds, then rerun the scrub scan.

## Voice and wording

- Read the narration out loud once. Anything you stumble on, rewrite.
- No em-dashes, no jargon left unexplained, no filler openers.

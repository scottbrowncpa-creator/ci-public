# Narration

The narration is the training. People listen more than they read, so write it like a person talking to a new hire next to them, then make the voice say it exactly that way.

## Writing it

- **Say what the screen shows, in the order the eye lands on it.** Top to bottom, left to right. Name the button or menu by the words on it: "Go to Purchasing, then Purchase Orders."
- **One slide, one job.** 2 to 5 sentences, about 20 to 40 seconds. A slide that needs more is two slides.
- **First slide says what they will be able to do** and, for a walkthrough, that names and amounts are changed. Last slide says where to get help, then "Thanks for watching."
- **Plain words, short sentences.** Contractions are fine ("you'll", "that's"). A term the viewer may not know gets one short meaning right after it.
- **Point, don't describe.** "Click the blue Purchase Order button," not "the user may then initiate a new purchase order."
- **Tell them why when it matters.** "Anything with a red star is required, so the save fails without it."
- **No filler.** Cut "as you can see", "simply", "basically", "go ahead and", "in this section we will".
- **The words in the notes are the words in the audio.** The speaker notes, the page's "What to say" text and the voiced audio all come from the same `say` field. Never edit one by hand.
- **Read it out loud once.** If you run out of breath or trip, rewrite the sentence.

## Getting the voice to say it right

Voice engines guess badly at symbols and numbers. Write the `say` text the way it should sound.

- **Numbers say what the slide shows.** A figure on screen is said exactly as shown, never rounded to something else. $835K is "eight hundred thirty-five thousand dollars".
- Under $10,000: said exactly. Only raw full-dollar figures round, and they carry "about". One "about" a sentence at most.
- Dates and ordinals as people say them: "June thirtieth", "July first", "the thirty-first".
- Ratios drop trailing zeros: 1.10 is "one point one times". "A hundred", not "one hundred".
- Letters said one by one get hyphens or spaces: "P-O", "I-D".
- Spell out symbols: "&" is "and", "%" is "percent", "/" is "or" or "per". Dashes become commas.
- Product names the voice mangles: write them how they sound in the `say` text only ("Ed-struments" if needed), keep the real spelling on the slide.

## Voice and timing

- edge-tts, en-US-AndrewNeural at -5% reads calm and clear. Try two or three voices on one paragraph and pick one for the whole series, so every training sounds the same.
- Each slide stays up for its real audio length plus one second. Never a fixed seconds-per-slide.
- Change the script, re-voice with `--fresh`. Never patch the audio by hand.

## Check the audio, not just the text

A correct string does not guarantee a correct recording. The engine sometimes drops a word or splits a number.

- Listen to the first slide and any slide with a number, end to end.
- Better: run a speech-to-text pass over each clip and compare. Trust the number shapes, not every word. A split number ("680-3000"), a dropped "hundred" or a missing year is a real garble: re-voice that slide or reword it.
- The sync check (scripts/sync_check.py) confirms each chapter starts on the right picture.

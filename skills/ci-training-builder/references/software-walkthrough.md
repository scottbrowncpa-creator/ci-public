# Software walkthrough recipe

For a training that shows real screens from a live system (Edstruments, Sage Intacct, Skyward, a payroll portal).

## 1. Pick the steps from the vendor's own guide

- Start from the vendor help guide, not memory. List the articles a new user needs, in the order they will use them: log in, find your way around, read a budget, find a transaction, enter a request, approve, export.
- 10 to 14 steps is the right size. Each step is one screen and one job.
- Save the guide article link for every step. The page shows it under the step and the reviewer checks against it.

## 2. Write each step before you capture

Each step in the script holds:

- id and title ("Approve a purchase order")
- caption: one line that says what the screen is for
- bullets: 2 to 4 short actions ("Open Purchasing, then Pending")
- say: the narration, 2 to 5 sentences, said the way a person would
- shot, crop and boxes: the screenshot, the part of it to show, and the gold callout boxes
- sources: the help guide article slugs

## 3. Capture with masking on

- Use a login that can only read, or be careful to click nothing that saves.
- Run the masking script (scripts/mask.js) in the page before each screenshot. It swaps people, vendors and school names for fakes, scales every dollar amount by one factor, and replaces emails and phone numbers. It keeps running as the page changes.
- Build the name lists first (scrub-and-checks.md). The vendor list comes from the vendor file or AP report, the people list from the staff roster and approvers.
- Crop off any banner, user menu or tenant name at the top. Check the crop, a cut-off row looks sloppy.
- One factor for every amount (pick your own between 0.5 and 0.9, and change it for each build). Totals still add up on screen, and nobody can read the school's real budget from it.

## 4. Check the steps against the guide

- Open each guide article in a real browser and read it next to the step. Fix the wording to match the menu names on screen.
- Statuses, button names and paths change between versions. The screen wins over the guide when they differ. Note it.

## 5. Credit and limits on the page

- "Screens from <vendor>. Steps checked against the <vendor> help guide." with the link.
- "Names and amounts are changed. This is a sample school."
- Where to go next: the help guide home and who to ask inside your team.

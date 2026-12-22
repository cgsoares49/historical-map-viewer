# Linn Atlas India analysis, -231 to -185 (draft plan)

## Goal
- Compare each pair of adjacent yearly maps (year N and N-1) and detect changes.
- Date every change at N.5 (your convention), unless a source gives better.
- Output: K-type cells ready to fold into the actions list, one per change.

## Open questions (need your answers first)
- Where are the yearly Linn maps? I only found `Linn Atlas 200 BC.png` locally.
- Are they images, a web viewer, or PDF pages? One map per year, or per decade?
- Which region counts as India: only the subcontinent, or Bactria/Iran edges too?
- Do you want transient things (armies, raids) or only lasting border/polity changes?

## Step 1: Calibrate (one pair, together)
- Take one pair you already analyzed (e.g. -233/-232 Kasmira, Aria).
- Test whether my detector reproduces your known changes.
- Fix the color-to-polity key for the Atlas legend.

## Step 2: Georeference
- Register one Atlas frame to lon/lat (as done for Histodome, with a few control points).
- Check that all frames share the same frame and projection.
- If they drift, register each frame, and report the residual.

## Step 3: Detect changes per pair
- Classify pixels by legend color for each year.
- Difference year N against N-1, after opening and clean-up to drop JPEG noise.
- Keep blobs above a size threshold, convert to km2 and lon/lat.
- Label each blob: from-polity, to-polity, rough place name.

## Step 4: Triage
- Sort blobs into: real border change, label or text shift, rendering noise.
- Show you an annotated diff image for each year that has changes.
- You rule on doubtful ones; unchanged years get a one-line "no change".

## Step 5: Write the K cells
- Format like your existing cells, e.g. "(-232) Kasmira ind of Maurya Emp (Linn Atlas)."
- Date goes in the K cell as N.5 start; one cell per change.
- Group per year, ready to paste in a TSV.

## Step 6: Review rhythm
- Work in batches of about 5 years, newest batch last.
- You review each batch before I start the next (one question at a time).
- Keep a running log in memory so a restart loses nothing.

## Effort and risks
- Calibration and georeferencing: about 1 to 2 hours once.
- Then about 10 to 20 minutes per year of review, 47 years in all.
- Risk: legend colors shifting between pages cause false changes.
- Risk: the Atlas may show changes only at some years, so many pairs will be identical.
- Not included: drafting POL/PAR files for the changes (separate step, per year).

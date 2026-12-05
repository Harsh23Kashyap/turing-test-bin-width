# Unslop review

Source: Unslop by Damir Sokolovsky, CC BY 4.0, commit 620163e (signs list in references/signs.md and the checklist in SKILL.md). Screenshots viewed: 3 of the QA set (desktop-home, tablet-text-200, phone-text-250).

## Direction
- Product: a study page about one scoring choice in a published chatbot Turing test, with a bench for checking single cases.
- Character: exact, dry, a little warm.
- World: a classroom economics lab session sheet, paper and graphite with a red pencil.
- Moments: the bin comb in the saved card and the bench; the one ladder chart.
- Signature: the bin comb, with the bin holding ChatGPT-4's proposer answer of 50 inked in the accent.

## Signs found and fixed
- Chart: the in-chart series keys "proposer" and "responder dashed" collided with the 100-bin value label at the top right on desktop. Removed; the legend under the chart already names each line.
- Chart: responder value labels sat on the dashed line. Moved to the right of and below each point.
- Enlarged text: the visually hidden "Saved results loaded" status was flagged as text squeezed into a narrow column at 200% and 250%. The status is now hidden after load.
- Layout shift: the page body appeared only after data loaded, giving Lighthouse CLS 0.22 (mobile) and 0.15 (desktop). The static copy now renders at once and the data regions reserve their height.

## Signs checked and absent
- No hue gradients, gradient text, glows, colored shadows or blobs. The wordmark's comb glyph is a single-color tick pattern.
- No emoji, no icons, no badges or pills; controls share an 8px radius, cards 16px.
- Weights 400 and 500 only, sentence case labels, no tracked uppercase, no italic emphasis, tabular figures for numbers.
- One accent (#bc0417, dark #ff7a70), used only for the inked bin and the selected point ring.
- One chart; motion is a user-started, finite step-through, hidden under reduced motion.
- No exclamation marks, hype words or trailing periods on labels.

## Template check
Swapping the study name would not leave a fitting page: the comb, the offer scale and the 10-bin rule all come from this paper's scoring.

## Capture note
- The phone 250% full-page screenshot is 23,137 px tall and repeats the top of the page from y = 16,384 down. A pixel comparison finds the first 600 px band again at exactly 16,384, the Chromium full-page capture limit, so the repeat is a capture artifact, not page content. The rows below 16,384 in that image were not reviewed.

## Copy pass
Humanizer pass in doc register over the site copy: one wording change (the game description no longer says tokens, which the sources do not state). Numbers unchanged.

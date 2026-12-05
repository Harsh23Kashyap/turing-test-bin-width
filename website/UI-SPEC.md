# UI spec: bin comb study site

## Audience and job
Readers are Qiaozhu Mei's group and economists who know the paper's behavioral Turing test. In one visit they should learn what the paper measured, how close our replay of its released outputs came, what changed when we cut the human answers into a different number of bins, and they should be able to pick one role and bin count, read the evidence path behind its score and download a case card that a bundled checker accepts.

## Direction
- Product: a study page about one scoring choice in the paper's Turing test, with a bench for checking single cases.
- Character: exact, dry, a little warm, like a lab session record.
- World: a classroom economics lab session sheet. Players split 100 tokens; the experimenter tallies answers on a printed offer scale and marks the cell that matters in red pencil. Neutrals are warm paper and graphite; the accent is that red pencil.
- Moments: the bin comb on the first screen and in the bench; the one ladder chart.
- Signature: the bin comb. The offer scale is drawn as a comb cut into the selected number of equal bins, and the bin holding ChatGPT-4's proposer answer of 50 is inked in red pencil. It appears only where a bin count is being shown.

## Type pairing
Iowan Old Style for headings and text (a book face that matches the paper-record world), Avenir Next Condensed for labels and controls (compact, legible at 44px controls), SF Mono for figures, bin counts and evidence paths with tabular figures. All system stacks with Georgia, Helvetica and Menlo fallbacks. Weights 400 and 500 only; sentence case labels; no tracked uppercase.

## Palette with contrast
Light: page #f6f4ee, surface #fffdf8, text #1f1d1a (15.29 on page), secondary #4f4a44 (7.97), muted #66615a (5.58), accent #bc0417 (6.03 as text; white on accent 6.63), graphite chart line #3b3833 (10.61), control border #7a736a (4.25, ui pair). Dark: page #161513, surface #211f1c, text #ece8e1 (14.94), secondary #c2bbb1 (9.59), muted #a8a197 (7.13), accent #ff7a70 (7.19; page color on it 7.19), chart line #cfc9bf (11.09), control border #8f887e (5.21). All pairs are listed in palette.json and checked by the QA runner. Hairlines are text color at 10% opacity.

## Spacing
4px grid: 4, 8, 12, 16, 24, 32, 48, 64. Cards pad 20, panels 24, page edges 24 on phones and 32 on desktop. Space inside a group is smaller than space between groups.

## Layout archetype
Session sheet split. First screen: the question, the paper's result and our finding with denominators on the left; the saved bin comb card for the ChatGPT-4 proposer at 10 and 100 bins on the right, with one action ("Open the bin bench"). Then the paper half beside our half, each under a heading that names its own setting. Then the bin bench (role picker, bin count picker, evidence sheet, compare picker, step-through and export) with the one ladder chart beside it. Then closed disclosures: methods, validation, limits, sources and licenses. Everything stacks in reading order below 60rem.

## Signature visualisation
The bin comb, drawn in SVG from the selected bin count: a 0 to 100 scale with one tooth per bin edge. For the proposer, the bin holding 50 is filled with the accent; for the responder there is no single answer to ink, so the comb shows the cut only and says so. The chart: ChatGPT-4 win-minus-loss at 5, 10, 20, 50 and 100 bins, proposer as a solid graphite line and responder as a dashed one, the human control as a hairline at 0.00, the paper's 10-bin setting as a labelled rule, and the selected bin count as the only accent mark. Points carry direct value labels instead of tick numbers.

## Control states
Radio groups for role and bin count drawn as segmented controls: rest (surface, hairline border), hover (one surface step), checked (graphite fill, page-colored text), focus (3px outline in text color, 2px offset), disabled not used. Buttons share an 8px radius. The compare select is a native select at 44px.

## Motion
One user-started step-through over the 5 bin counts, 900 ms per step, finite, pausable, stops when the tab is hidden. Under reduced motion the Play button is hidden and every count stays reachable by the radios. Transitions only on color and background, 120 ms ease-out.

## Copy tone
Plain and specific. Each number carries its denominator or its setting. Headlines name the setting they describe. No exclamation marks, no hype, no trailing periods on labels. Numbers come from claims.json only.

## References used
- MobLab classroom game handouts (the paper's human data comes from MobLab sessions): informed the session-sheet world and the paper-and-graphite neutrals.
- The paper's own Fig. 2 bar layout of win, tie and loss: informed keeping win-minus-loss as the single plotted quantity and the human row as the control line.
- Unslop by Damir Sokolovsky, signs list: informed one accent per chart, no tracked uppercase labels, no pills and direct labels on the chart.
- Printed engineering scales and rulers: informed the comb drawing, teeth at bin edges with a heavier tooth at the ends.

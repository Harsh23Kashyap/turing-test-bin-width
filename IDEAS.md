# Ideas

## Candidates
1. Bin-resolution sensitivity: recompute win, tie and loss for ChatGPT-4, ChatGPT-3 and the human benchmark with 5, 10, 20, 50 and 100 equal-width bins, using an exact sum over bins instead of Monte Carlo draws.
2. Missing-answer handling: score chatbot draws with missing answers as excluded rather than as losses, and report how much of each ChatGPT-3 loss rate comes from missing answers.
3. Public Goods reference fix: rerun the ChatGPT-3 Public Goods row against the human distribution instead of its own (cell 26).
4. Sampling uncertainty: bootstrap the 30 chatbot sessions to put an interval on each win-minus-loss value; the paper reports point values only.

## Novelty check
Not searched (quick depth). The closest paper met in the reading is the source paper itself (arXiv 2312.00798v2), whose footnote 3 names a Bayesian variant of the test but, in the pages read, does not vary the bin count.

## Chosen hypothesis
Candidates 1 and 4 together. Mechanism: ChatGPT-4's answers sit on a single value (50) or a few values, so its score is the human mass in the one bin that contains that value relative to the bins the human draw lands in. Changing bin width changes that mass ratio directly, while a spread-out human-like distribution changes little.

Prediction H1: on the held-out Ultimatum proposer and responder roles, ChatGPT-4's win-minus-loss at 100 bins differs from its value at 10 bins by more than the equivalence margin (5 percentage points), with the bootstrap interval excluding the margin.

Outcomes that can be told apart:
- H1 supported: the difference exceeds 5 points and its 95% bootstrap interval excludes the band from -5 to +5.
- Tie (bin choice does not matter): the 95% interval of the difference lies inside the band from -5 to +5.
- Inconclusive: the interval crosses a band edge.

# Bin width and the behavioral Turing test score

[Study website](https://harsh23kashyap.github.io/turing-test-bin-width/)

This project re-scores the released outputs of Mei, Xie, Yuan and Jackson, "A Turing test of whether AI chatbots are behaviorally similar to humans" (PNAS 2024, arXiv 2312.00798v2, Fig. 2). The paper's test places a chatbot action and a human action on a histogram of human actions with 10 equal-width bins on [0, 100] and counts wins, ties and losses. We changed only the bin count. No chatbot was called; every number comes from the released human CSV and chatbot answer lists at github.com/yutxie/ChatGPT-Behavioral, commit 69ec5575efc373382de5bfc6e457667c2d0b3e60 (MIT).

## Question
Is ChatGPT-4's win-minus-loss score stable when the histogram goes from 10 bins to 100 bins? The measure is D, win-minus-loss at 100 bins minus win-minus-loss at 10 bins, on 2 held-out Ultimatum roles (5,993 human rows per role, 30 ChatGPT-4 answers per role).

## Finding
- Ultimatum proposer: D = +5.84 points, 95% bootstrap interval [5.26, 6.44] (20,000 pairs). The interval lies above the protocol's +5 margin, by 0.26 points at the lower bound. All 30 of 30 ChatGPT-4 proposer answers are 50, so its win rate is the human share in bins lighter than the bin holding 50.
- Ultimatum responder: D = +43.16, interval [19.05, 59.00]. Win-minus-loss is -4.02 at 10 bins and +39.14 at 100 bins, a sign flip. The half-width of about 20 points misses the 5-point precision floor, so the size is reported as inconclusive.
- Control: human versus human gives win-minus-loss 0.00 at 5 of 5 bin counts in both roles. ChatGPT-3 (secondary): proposer D = +28.73 [23.28, 32.83], responder D = +28.56 [12.13, 37.91].
- At 100 bins both ChatGPT-4 roles score higher, so the change does not weaken the paper's conclusion about ChatGPT-4. It changes the size of the score, and for the responder its sign.

## What was reproduced, extended and built
- Reproduced (released-output replay): Dictator, 9 of 9 Fig. 2 cells within 1.0 point (BASELINE_FIDELITY.md). Ultimatum at 10 bins: 18 of 18 cells within 0.31 points of Fig. 2 (c) and (d), paper values read from the rendered figure.
- Extended and measured: the bin-count sweep (5, 10, 20, 50, 100 bins) with bootstrap intervals, under a sealed protocol (PROTOCOL.md, results/freeze.json) and one amendment (AMENDMENT-1.md).
- Site: website/ shows both roles at each bin count, a comparison with the 10-bin setting and a case-card export that a checker script verifies.

## Install and run
From this folder:

```
cd environment && uv sync && cd ..
git clone https://github.com/yutxie/ChatGPT-Behavioral ../../cache/code/ChatGPT-Behavioral
git -C ../../cache/code/ChatGPT-Behavioral checkout 69ec5575efc373382de5bfc6e457667c2d0b3e60
export TURING_UPSTREAM="$PWD/../../cache/code/ChatGPT-Behavioral"
environment/.venv/bin/python -m pytest -q tests
environment/.venv/bin/python validate/validate_amendment1.py results/extension/run-2/eval.json results/extension/run-1/eval.json "$(mktemp -d)/validation.json"
environment/.venv/bin/python -B scripts/run_extension_amend1.py "$(mktemp -d)/run-2"
```

The last command is the clean rerun of the amended run. Each runner refuses to overwrite earlier output.

Site: `cd website && npm ci && npm run build && npm run check && npm run preview`. Set `SITE_BASE` to the serving path before building (default `./`).

## Evidence labels
- results/extension/run-1/ and run-2/: actual local execution.
- results/extension-validation.json (failed 1 of 38 checks, kept unedited) and results/amendment-1-validation.json (passed 39 of 39): separately implemented local validation.
- results/rerun.json: clean rerun of run-1, 197 of 197 fields equal.
- BASELINE_FIDELITY.md: released-output replay.

## Limits
- 2 of 8 Fig. 2 roles tested; Dictator was the development role.
- 30 chatbot answers per role per model, which is why the responder interval is wide.
- Repeat human players are not removed, as in the paper.
- This re-scores released outputs. It is not a new experiment with the chatbots, and it does not claim any bin count is the right one.
- The first validation failed at 2,000 bootstrap pairs (upper bound off by 0.56 against a 0.5 tolerance); AMENDMENT-1 raised the count to 20,000 and changed nothing else.

## Licenses and credits
Our code is MIT (LICENSE). The upstream data and code are MIT, Copyright (c) 2023 Yutong Xie; no upstream file is copied here. See THIRD_PARTY_NOTICES.md and DATA_AND_LICENSES.md.

Written by Harsh Kashyap with help from AI coding assistants. Not affiliated with or endorsed by the paper's authors or the University of Michigan.

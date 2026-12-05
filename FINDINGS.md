# Findings: does the behavioral Turing test score depend on bin width?

Paper: Mei, Xie, Yuan and Jackson, "A Turing test of whether AI chatbots are behaviorally similar to humans", PNAS 2024 (arXiv 2312.00798v2, Fig. 2). Code and data: github.com/yutxie/ChatGPT-Behavioral at commit 69ec557 (MIT). Everything below is computed from the released human CSV and chatbot answer lists. No model was called.

## Primary result
The test compares a chatbot action and a human action on a histogram of human actions. The paper uses 10 equal-width bins on [0, 100]. We changed only the bin count and measured D, ChatGPT-4's win-minus-loss at 100 bins minus its win-minus-loss at 10 bins, on 2 held-out Ultimatum roles (5,993 human rows per role, 30 ChatGPT-4 answers per role).

- Ultimatum proposer: D = +5.84 points, 95% bootstrap interval [5.26, 6.44] (20,000 pairs). Win-minus-loss goes from 65.81 at 10 bins to 71.65 at 100 bins. The interval lies wholly above the +5 margin, so by the protocol rule the score is bin-dependent, but the lower bound clears the margin by only 0.26 points.
- Ultimatum responder: D = +43.16 points, interval [19.05, 59.00]. Win-minus-loss is -4.02 at 10 bins and +39.14 at 100 bins, so the sign flips. The interval half-width is about 20 points, above the 5-point precision floor set in the protocol. We therefore report the responder as inconclusive on size, even though the whole interval lies above +5.

The proposer shift is small and traces to one value: 30 of 30 ChatGPT-4 proposer answers are 50, so its win rate is the human share in bins lighter than the bin holding 50. A direct count agrees with the exact computation within 0.01 points at 5 of 5 bin counts.

Across all 5 bin counts (5, 10, 20, 50, 100), ChatGPT-4 proposer win-minus-loss is 41.63, 65.81, 68.40, 69.45 and 71.65. Responder win-minus-loss is -14.21, -4.02, 28.01, 46.69 and 39.14.

## Control
- Human versus human: win equals loss at every bin count in both roles (win-minus-loss 0.00 at 5 of 5 counts), as the construction requires. So the shifts above come from the chatbot answers, not from the scoring.
- ChatGPT-3 under the same procedure (secondary, 30 answers per role): proposer D = +28.73 [23.28, 32.83], responder D = +28.56 [12.13, 37.91]. Both intervals lie above +5. ChatGPT-3 proposer win-minus-loss is -10.72 at 10 bins and +18.01 at 100 bins, another sign flip.
- At 10 bins our numbers match the paper's Fig. 2 panels (c) and (d) within 0.31 points on 18 of 18 win, tie and loss cells (2 roles, 3 rows each: ChatGPT-4, ChatGPT-3, human). This comparison was not a protocol endpoint; the paper values are read from the rendered figure. Example: ChatGPT-4 responder 38.74 / 18.51 / 42.76 against 38.8 / 18.6 / 42.6 in the paper.

## Scoring of missing answers
The notebook counts a missing chatbot answer as a loss. ChatGPT-3 has 8 of 30 responder answers missing. Its responder win-minus-loss at 10 bins is -39.74 with missing answers scored as losses and -17.83 with them excluded.

## What failed
- The first validation failed 1 of 38 checks. The ChatGPT-4 responder upper bound under the validator's seed was 58.92, against 59.48 from the run at 2,000 bootstrap pairs. The gap of 0.56 points was above the 0.5-point tolerance. The cause was Monte Carlo error at 2,000 pairs on an interval about 40 points wide. Point values and D matched.
- AMENDMENT-1 raised the bootstrap count to 20,000 pairs and changed nothing else. The second validation passed 39 of 39 checks, rejected 8 of 8 planted corruptions, and found 164 of 164 point fields equal to the first run. The largest cross-seed bound gap is now 0.16 points. The intervals in this document are the amended ones.
- The same stage agent that ran the second validation wrote the 16-line wrapper (7 lines of code) that launched the amended run. The wrapper sets one constant and imports the sealed runner; the validator imports no producer code.
- The responder result misses the precision floor (half-width about 20 points against 5), as noted above.

## Limits
- 2 of 8 Fig. 2 roles are tested (Ultimatum proposer and responder). The Dictator role was used for development, and the other 5 roles were not run.
- 30 chatbot answers per role per model. The responder interval is wide for that reason.
- Repeat human players across sessions are not removed, as in the paper; clustering is not modelled.
- This is a test of the scoring choice on released outputs, not a new experiment with the chatbots.
- The 10-bin setting is the paper's; we do not claim another bin count is the right one. At 100 bins both ChatGPT-4 roles score higher, so the change does not weaken the paper's conclusion about ChatGPT-4. The size of the score changes, and in the responder role so does its sign.

## Evidence
- Primary run (actual local execution): results/extension/run-1/ at 2,000 pairs, and results/extension/run-2/ at 20,000 pairs under AMENDMENT-1. Both runs have the same point values.
- Validation (separately implemented local validation): results/extension-validation.json (failed, kept unedited) and results/amendment-1-validation.json (passed); results/validation-disposition.json.
- Clean rerun of run-1: 197 of 197 fields match exactly, eval.json byte-identical (results/rerun.json).
- Baseline (released-output replay, Dictator): 9 of 9 cells within 1.0 point of Fig. 2 (BASELINE_FIDELITY.md).

## Unrun
- Clean rerun of run-2: `cd <workspace>/toolkit && python3 -m prt heavy -- env PYTHONDONTWRITEBYTECODE=1 ./environment/.venv/bin/python -B ./scripts/run_extension_amend1.py ./results/rerun/run-2`
- The other 5 Fig. 2 roles and the Prisoner's Dilemma closed form (loaders not written).
- The ChatGPT-3 Public Goods self-comparison in plot.ipynb cell 26.
- A novelty search of later work.

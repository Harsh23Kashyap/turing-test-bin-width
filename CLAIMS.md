# Claims

Every sentence and number that may appear on the site or in the email. Evidence pointers are relative to the package; JSON pointers follow `#`.

## C1

We changed only the bin count of the paper's Turing test and measured D, ChatGPT-4's win-minus-loss at 100 bins minus its win-minus-loss at 10 bins, on 2 held-out Ultimatum roles (5,993 human rows per role, 30 ChatGPT-4 answers per role).

- Label: actual local execution
- Evidence: `results/extension/run-2/eval.json#/roles/ultimatum_proposer/n_human`, `results/extension/run-2/eval.json#/roles/ultimatum_responder/n_human`, `results/extension/run-2/eval.json#/roles/ultimatum_proposer/models/gpt4/n_candidate`, `PROTOCOL.md`
- Display values: 100, 10, 2, 5,993, 30

## C2

Ultimatum proposer: D = +5.84 points, 95% bootstrap interval [5.26, 6.44] over 20,000 pairs; the interval lies wholly above the +5 margin, so the score is bin-dependent, but the lower bound clears the margin by only 0.26 points.

- Label: actual local execution
- Evidence: `results/extension/run-2/eval.json#/roles/ultimatum_proposer/models/gpt4/diff_100_minus_10`, `results/extension/run-2/eval.json#/roles/ultimatum_proposer/models/gpt4/boot_ci95`, `results/extension/run-2/eval.json#/roles/ultimatum_proposer/models/gpt4/verdict`, `AMENDMENT-1.md`
- Display values: 5.84, 95, 5.26, 6.44, 20,000, 5, 0.26

## C3

ChatGPT-4 proposer win-minus-loss goes from 65.81 at 10 bins to 71.65 at 100 bins.

- Label: actual local execution
- Evidence: `results/extension/run-2/eval.json#/roles/ultimatum_proposer/models/gpt4/by_bins/10/win_minus_loss`, `results/extension/run-2/eval.json#/roles/ultimatum_proposer/models/gpt4/by_bins/100/win_minus_loss`
- Display values: 65.81, 10, 71.65, 100

## C4

Ultimatum responder: D = +43.16 points, interval [19.05, 59.00]; win-minus-loss is -4.02 at 10 bins and +39.14 at 100 bins, so the sign flips.

- Label: actual local execution
- Evidence: `results/extension/run-2/eval.json#/roles/ultimatum_responder/models/gpt4/diff_100_minus_10`, `results/extension/run-2/eval.json#/roles/ultimatum_responder/models/gpt4/boot_ci95`, `results/extension/run-2/eval.json#/roles/ultimatum_responder/models/gpt4/by_bins/10/win_minus_loss`, `results/extension/run-2/eval.json#/roles/ultimatum_responder/models/gpt4/by_bins/100/win_minus_loss`
- Display values: 43.16, 19.05, 59.00, 4.02, 10, 39.14, 100

## C5

The responder interval half-width is about 20 points, above the 5-point precision floor, so we report the responder as inconclusive on size.

- Label: actual local execution
- Evidence: `results/extension/run-2/eval.json#/roles/ultimatum_responder/models/gpt4/boot_ci95`, `PROTOCOL.md`
- Display values: 20, 5

## C6

30 of 30 ChatGPT-4 proposer answers are 50, and a direct count agrees with the exact computation within 0.01 points at 5 of 5 bin counts.

- Label: actual local execution
- Evidence: `results/extension/run-1/eval.json#/roles/ultimatum_proposer/models/gpt4/mechanism_check`, `PROTOCOL.md`
- Display values: 30, 50, 0.01, 5

## C7

ChatGPT-4 win-minus-loss at 5, 10, 20, 50 and 100 bins: proposer 41.63, 65.81, 68.40, 69.45, 71.65; responder -14.21, -4.02, 28.01, 46.69, 39.14.

- Label: actual local execution
- Evidence: `results/extension/run-2/eval.json#/roles/ultimatum_proposer/models/gpt4/by_bins`, `results/extension/run-2/eval.json#/roles/ultimatum_responder/models/gpt4/by_bins`
- Display values: 5, 10, 20, 50, 100, 41.63, 65.81, 68.40, 69.45, 71.65, 14.21, 4.02, 28.01, 46.69, 39.14

## C8

Human versus human: win equals loss at every bin count in both roles (win-minus-loss 0.00 at 5 of 5 counts).

- Label: actual local execution
- Evidence: `results/extension/run-2/eval.json#/roles/ultimatum_proposer/models/human/by_bins`, `results/extension/run-2/eval.json#/roles/ultimatum_responder/models/human/by_bins`
- Display values: 0.00, 5

## C9

ChatGPT-3 under the same procedure: proposer D = +28.73 [23.28, 32.83], responder D = +28.56 [12.13, 37.91]; proposer win-minus-loss is -10.72 at 10 bins and +18.01 at 100 bins.

- Label: actual local execution
- Evidence: `results/extension/run-2/eval.json#/roles/ultimatum_proposer/models/turbo/diff_100_minus_10`, `results/extension/run-2/eval.json#/roles/ultimatum_proposer/models/turbo/boot_ci95`, `results/extension/run-2/eval.json#/roles/ultimatum_responder/models/turbo/diff_100_minus_10`, `results/extension/run-2/eval.json#/roles/ultimatum_responder/models/turbo/boot_ci95`, `results/extension/run-2/eval.json#/roles/ultimatum_proposer/models/turbo/by_bins`
- Display values: 3, 28.73, 23.28, 32.83, 28.56, 12.13, 37.91, 10.72, 10, 18.01, 100

## C10

At 10 bins our numbers match the paper's Fig. 2 panels (c) and (d) within 0.31 points on 18 of 18 win, tie and loss cells; for example ChatGPT-4 responder 38.74 / 18.51 / 42.76 against 38.8 / 18.6 / 42.6 in the paper.

- Label: released-output replay
- Evidence: `results/extension/run-2/eval.json#/roles/ultimatum_proposer/models`, `results/extension/run-2/eval.json#/roles/ultimatum_responder/models`, `SOURCES.md`
- Display values: 10, 2, 0.31, 18, 38.74, 18.51, 42.76, 38.8, 18.6, 42.6

## C11

ChatGPT-3 has 8 of 30 responder answers missing; its responder win-minus-loss at 10 bins is -39.74 with missing answers scored as losses and -17.83 with them excluded.

- Label: actual local execution
- Evidence: `results/extension/run-2/eval.json#/roles/ultimatum_responder/models/turbo/by_bins/10/win_minus_loss`, `results/extension/run-2/eval.json#/roles/ultimatum_responder/models/turbo/by_bins/10/win_minus_loss_missing_excluded`, `PROTOCOL.md`
- Display values: 3, 8, 30, 10, 39.74, 17.83

## C12

The first validation failed 1 of 38 checks: the ChatGPT-4 responder upper bound was 58.92 under the validator's seed against 59.48 at 2,000 bootstrap pairs, a gap of 0.56 points above the 0.5-point tolerance.

- Label: separately implemented local validation
- Evidence: `results/extension-validation.json#/passed`, `results/extension-validation.json#/n_checks_ok`, `AMENDMENT-1.md`
- Display values: 1, 38, 4, 58.92, 59.48, 2,000, 0.56, 0.5

## C13

After AMENDMENT-1 raised the bootstrap count to 20,000 pairs, the second validation passed 39 of 39 checks, rejected 8 of 8 planted corruptions, found 164 of 164 point fields equal to the first run, and the largest cross-seed bound gap was 0.16 points.

- Label: separately implemented local validation
- Evidence: `results/amendment-1-validation.json#/passed`, `results/validation-disposition.json`, `AMENDMENT-1.md`
- Display values: 1, 20,000, 39, 8, 164, 0.16

## C14

The same stage agent that ran the second validation wrote the 16-line wrapper (7 lines of code) that launched the amended run; the wrapper sets one constant and imports the sealed runner.

- Label: actual local execution
- Evidence: `scripts/run_extension_amend1.py`, `AMENDMENT-1.md`
- Display values: 16, 7

## C15

A clean rerun of the first run matched 197 of 197 fields exactly, with a byte-identical eval.json; the amended run has not been rerun.

- Label: clean rerun
- Evidence: `results/rerun.json#/matched`, `results/rerun.json#/n_compared`
- Display values: 197

## C16

The Dictator baseline replay put 9 of 9 cells within 1.0 point of Fig. 2.

- Label: released-output replay
- Evidence: `results/baseline/dictator.json`, `BASELINE_FIDELITY.md`
- Display values: 9, 1.0, 2

## C17

2 of 8 Fig. 2 roles are tested; the other 5 roles, the Prisoner's Dilemma closed form and the ChatGPT-3 Public Goods self-comparison in plot.ipynb cell 26 are unrun.

- Label: unrun
- Evidence: `PROTOCOL.md`
- Display values: 2, 8, 5, 3, 26

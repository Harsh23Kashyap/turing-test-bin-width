# Baseline fidelity

Written 2026-12-02 before the baseline ran. Verdict appended after.

## Reported
Fig. 2 (b), Dictator, arXiv 2312.00798v2 p. 7, win / tie / loss in percent for the row player against the human distribution:
- ChatGPT-4: 45.6 / 20.6 / 33.9
- ChatGPT-3: 14.3 / 10.4 / 75.4
- Human: 39.7 / 20.8 / 39.5

Reported ordering on this panel: ChatGPT-4 wins more than it loses; ChatGPT-3 loses more than it wins; the human row is near even.

## Ours
- Released-output replay, not retraining: the authors release the human CSV and the chatbot answer lists, and we recompute the Fig. 2 numbers from them. No model calls.
- Development slice: the Dictator role only (1 of 8 roles). The Ultimatum roles are held out for the extension.
- Two implementations: (a) a line-for-line replica of `simulate_Turing` from `plot.ipynb` cell 20 (100,000 draws, 10 bins, range 0 to 100, failed draws counted as losses), run with seed 0 because the notebook sets none; (b) an exact computation that sums over bins instead of drawing, which has no Monte Carlo error.
- Human filter copied from cell 31 (Role "first", Round 1, Total 100, gameType "dictator", move in [0, 100]). Chatbot answers copied from cell 33.

## Tolerance
Stated before running: each of the 9 cells within 1.0 percentage point of the reported value for both implementations. Reason: with 100,000 draws the Monte Carlo standard error of a rate near 40% is about 0.15 points, so 1.0 point allows for figure-reading error (values read from a rendered figure) and the unseeded run. The ordering (ChatGPT-4 win > loss, ChatGPT-3 win < loss) must hold exactly.

## Verdict
Run 2026-12-02, released-output replay, 3.8 s wall time; output `results/baseline/dictator.json`, receipt `results/baseline/receipt-dictator.json.gz`. Human pool after the cell 31 filter: 13,232 Dictator offers. Chatbot answers: 30 (ChatGPT-4) and 29 (ChatGPT-3).

| Row | Reported | Replica (seed 0, 100,000 draws) | Exact | Largest gap |
|---|---|---|---|---|
| ChatGPT-4 | 45.6 / 20.6 / 33.9 | 45.16 / 20.87 / 33.97 | 45.34 / 20.73 / 33.93 | 0.44 |
| ChatGPT-3 | 14.3 / 10.4 / 75.4 | 14.28 / 10.41 / 75.31 | 14.30 / 10.35 / 75.35 | 0.09 |
| Human | 39.7 / 20.8 / 39.5 | 39.61 / 20.75 / 39.64 | 39.60 / 20.81 / 39.60 | 0.14 |

Within tolerance: 9 of 9 cells within 1.0 point for both implementations, and the ordering holds (ChatGPT-4 win 45.3 > loss 33.9; ChatGPT-3 win 14.3 < loss 75.4). The exact computation agrees with the replica to within 0.18 points on every cell, so the extension uses the exact computation. Scope: 1 of 8 Fig. 2 roles; the other 7 are not replayed here.

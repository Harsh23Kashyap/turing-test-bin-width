# Protocol: does the behavioral Turing test verdict depend on bin width?

## Status at registration
UNRUN; locally frozen on 2026-12-02 by `prt seal` (results/freeze.json). The baseline replay (Dictator, development slice) ran before the seal and is within tolerance (BASELINE_FIDELITY.md). No evaluation-role score has been computed.

## Question
In the Turing test of Mei et al. (PNAS 2024, Fig. 2), the chatbot's win and loss rates are computed on a 10-bin histogram of human actions. Does ChatGPT-4's win-minus-loss on held-out game roles change by more than 5 percentage points when the histogram uses 100 bins (1-dollar bins) instead of 10?

## Hypothesis
H1: ChatGPT-4's answers concentrate on one or a few values (all 30 Ultimatum proposer answers are 50), so its score is set by the human mass in the one bin that holds that value. Narrowing the bins changes that mass relative to other bins, so win-minus-loss at 100 bins differs from 10 bins by more than 5 points. H0 (tie): the difference lies within 5 points.

## Data
Released outputs only, from github.com/yutxie/ChatGPT-Behavioral at 69ec557 (MIT): `data/ultimatum_strategy.csv` (human MobLab players, filter copied from `plot.ipynb` cell 40: gameType ultimatum_strategy, Role player, Round 1, Total 100, both amounts in [0, 100]) and the chatbot answer lists in cell 43 (30 answers per model per role; ChatGPT-3 responder has 8 missing of 30). Hashes in FEASIBILITY.md. No model calls, no new participants.

## Evaluation cohort
Rule fixed now: the Ultimatum proposer and Ultimatum responder roles, all released human rows that pass the cell 40 filter, and all 30 chatbot answers per model. These 2 roles cover the two answer shapes seen in the paper (a single point mass for the ChatGPT-4 proposer, a spread for the ChatGPT-4 responder). Development slice used before the seal: the Dictator role only (results/exposure-ledger.md). Trust, Public Goods, Bomb Risk and Prisoner's Dilemma are outside the cohort.

## Methods
Exact computation of the notebook test (src/turing.py `exact_turing`): win = sum over bin pairs of P(chatbot bin i) P(human bin j) 1[h(i) > h(j)], where h is the human histogram share; tie uses equality; loss is the remainder. Missing chatbot answers count as losses, as in the notebook. Bin counts: 5, 10, 20, 50 and 100 equal-width bins on [0, 100]. On the Dictator slice the exact values agree with the notebook replica to within 0.18 points on 9 of 9 cells.

## Control
The human-versus-human row at each bin count (exactly even by construction, win equals loss), and ChatGPT-3 scored with the same procedure. The 10-bin result is the paper's own setting and is the reference arm for the primary contrast.

## Primary endpoint
For ChatGPT-4, per evaluation role: D = (win minus loss at 100 bins) minus (win minus loss at 10 bins), in percentage points, with a 95% percentile bootstrap interval. Numerical target for H1: the interval lies wholly above +5 or wholly below -5 in a role. Overall: H1 supported if both roles are bin-dependent; tie if both are ties; mixed otherwise, reported per role.

## Analysis plan
- Independent unit: one chatbot session answer (30 per role per model) and one human player row. Human rows are pseudonymous players; repeat players across sessions are not removed, as in the paper (clustering not modelled; stated as a limit).
- Interval: 2,000 bootstrap pairs, resampling human rows and chatbot answers independently with replacement, seed 20261202, percentile 2.5 and 97.5.
- Equivalence margin for a tie: 5 points. Inconclusive: the interval crosses -5 or +5.
- Minimum detectable effect and precision floor: the interval half-width must be at most 5 points for ChatGPT-4. On the Dictator development slice the half-width was 0.88 points for ChatGPT-4 (30 answers, 13,232 human rows) and 6.83 points for ChatGPT-3 (29 answers), with point differences of +16.9 and +32.1 points (results/power/dictator.json). So the design resolves a 5-point effect for ChatGPT-4 at 30 answers; for ChatGPT-3 it may not, which is why ChatGPT-3 is a secondary measure.
- Discordant-pair floor: not applicable; this is not a paired binary comparison. The analogue is that at least 5 of 30 chatbot answers must be non-missing for a role to be scored; every role meets it (minimum 22 of 30).
- Mechanism check: for the ChatGPT-4 proposer (30 of 30 answers equal 50), win must equal the human share in bins lighter than the bin holding 50, and tie the share in bins of equal mass, at every bin count; verified by direct count within 0.01 points.

## Secondary measures
- ChatGPT-4 and ChatGPT-3 win, tie, loss and win-minus-loss at all 5 bin counts per role, and the sign of win-minus-loss at each count.
- ChatGPT-3 D with its bootstrap interval.
- Win-minus-loss with missing answers excluded instead of scored as losses (matters for ChatGPT-3 responder, 8 of 30 missing).

## Costs
CPU only; estimated under 5 minutes for the run (not yet measured). No paid services. Disk: under 1 MB of output.

## Rerun tolerance
A clean rerun with the same seed must match every point value exactly (the computation is deterministic) and every bootstrap bound within 0.5 points under a different seed.

## Failure handling
If the runner fails, the failed directory and its progress log stay, and a new run goes to results/extension/run-2 with an AMENDMENT-1.md stating the cause. If the seal check fails the run does not start. If the Ultimatum loader yields zero rows, the run stops and the cause is recorded; the protocol is not edited after the seal.

## Validation scope
Validated before the seal: the exact computation against the notebook replica on the Dictator slice (9 of 9 cells within 0.18 points) and on synthetic data (tests/test_turing.py). Not validated: the Ultimatum loader on real rows (written from cell 40, not executed before the seal to keep the cohort held out).

## Unrun
- The extension itself: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_extension.py`
- The remaining 5 Fig. 2 simulated roles and the Prisoner's Dilemma closed form; loaders not written (quick depth).
- The Public Goods self-comparison check in cell 26.
- A novelty search of later work.

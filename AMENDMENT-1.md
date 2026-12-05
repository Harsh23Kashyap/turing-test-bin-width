# AMENDMENT-1: bootstrap count raised from 2,000 to 20,000 pairs

Date: 2026-12-02. Written after the sealed run and after its validation failed. PROTOCOL.md and every sealed file are unchanged.

## Cause
The first validation (results/extension-validation.json) failed 1 of 38 checks. The ChatGPT-4 responder bootstrap interval under the validator's seed 7 was [18.96, 58.92]; the sealed run reported [19.33, 59.48] under seed 20261202. The upper bounds differ by 0.56 points, above the 0.5-point cross-seed tolerance in PROTOCOL.md "Rerun tolerance". Point values and D matched. The responder interval is about 40 points wide, so at 2,000 pairs the Monte Carlo error of a 97.5th percentile is of the same size as the tolerance. The cause is the bootstrap count, not the computation.

## Change
- One new run with the bootstrap count at 20,000 pairs. Seed 20261202, bins, margin, cohort, interval method and point computation are the sealed ones.
- scripts/run_extension_amend1.py imports the sealed scripts/run_extension.py, sets its N_BOOT to 20000 and calls its main(), which checks the seal and refuses to overwrite. Output: results/extension/run-2/ (eval.json, progress.jsonl, receipt-run.json.gz; exit 0, 58.5 s).
- The validator runs again into a new record, results/amendment-1-validation.json, with validate/validate_amendment1.py: the same independent checks at 20,000 pairs, seed 7, tolerance still 0.5 points, plus a check that every point value and count in run-2 equals run-1.
- results/extension/run-1/ and results/extension-validation.json are kept unedited.

## Not changed
The 0.5-point tolerance, the margin, the verdict rule and the primary endpoint. The run-1 point values stay the reported values; run-2 changes only the intervals.

## Outcome
- results/amendment-1-validation.json: passed, 39 of 39 checks; 8 of 8 planted corruptions rejected; 164 of 164 point fields equal run-1.
- Run-2 intervals (seed 20261202) beside the validator's (seed 7), largest gap 0.16 points:
  - ChatGPT-4 proposer D +5.84: [5.26, 6.44] vs [5.26, 6.44]
  - ChatGPT-4 responder D +43.16: [19.05, 59.00] vs [19.00, 59.13]
  - ChatGPT-3 proposer D +28.73: [23.28, 32.83] vs [23.27, 32.79]
  - ChatGPT-3 responder D +28.56: [12.13, 37.91] vs [12.00, 37.75]
- All 4 verdicts stay bin-dependent, the same as run-1. The ChatGPT-4 proposer lower bound is 0.26 above the +5 margin (run-1: 0.27).
- Who wrote this: the validation stage agent wrote the 9-line wrapper, so run-2 was launched by the same agent that validated it. The wrapper changes one constant and imports the sealed runner, and the validator imports no producer module.

## Unrun
A clean rerun of run-2 (results/rerun.json covers run-1 only):
`cd <workspace>/toolkit && python3 -m prt heavy -- env PYTHONDONTWRITEBYTECODE=1 ./environment/.venv/bin/python -B ./scripts/run_extension_amend1.py ./results/rerun/run-2`

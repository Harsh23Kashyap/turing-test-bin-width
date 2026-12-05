# validate

Written apart from the producer code; neither file imports src/turing.py or the runners.

- `validate_extension.py <eval.json> <out.json>`: recomputes the run from the released CSV and the protocol. Its record, results/extension-validation.json, failed 1 of 38 checks and is kept unedited.
- `validate_amendment1.py <run-2 eval.json> <run-1 eval.json> <out.json>`: validation of the AMENDMENT-1 run. Its record, results/amendment-1-validation.json, passed 39 of 39 checks.

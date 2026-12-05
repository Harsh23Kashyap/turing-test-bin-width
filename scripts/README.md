# scripts

- `baseline_dictator.py`: released-output replay of the Dictator cells of Fig. 2.
- `power_check_dev.py`: development power check on Dictator.
- `run_extension.py`: the sealed extension run (2,000 bootstrap pairs), output in results/extension/run-1/.
- `run_extension_amend1.py`: AMENDMENT-1 wrapper that imports the sealed runner and sets 20,000 pairs, output in results/extension/run-2/.

Every runner takes an output folder and refuses to overwrite one that exists.

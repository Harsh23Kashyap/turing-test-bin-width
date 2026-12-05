"""AMENDMENT-1 run: the sealed runner, unchanged, with the bootstrap count raised from 2,000 to 20,000.

The sealed file scripts/run_extension.py is imported, not edited; only its N_BOOT constant is set
before main() runs. Seed, bins, margin, cohort and point computation are the sealed ones.
Usage: python run_extension_amend1.py [out_dir]  (default results/extension/run-2)
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run_extension  # noqa: E402

run_extension.N_BOOT = 20000

if __name__ == "__main__":
    run_extension.main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(run_extension.PKG, "results/extension/run-2"))

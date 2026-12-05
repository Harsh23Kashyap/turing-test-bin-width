# Environment setup

1. Install uv (https://docs.astral.sh/uv/). Tested with uv 0.11.31.
2. `cd environment && uv sync` builds `.venv` from `uv.lock` (Python 3.13, numpy 2.3.5, pandas 2.3.3, pytest 8.4.2).
3. Get the inputs: `git clone https://github.com/yutxie/ChatGPT-Behavioral` and `git checkout 69ec5575efc373382de5bfc6e457667c2d0b3e60`. Check the sha256 values in `FEASIBILITY.md`.
4. Point the code at the clone with `TURING_UPSTREAM=/path/to/ChatGPT-Behavioral` if it is not at the default path in `src/turing.py`.
5. Tests: `environment/.venv/bin/python -m pytest -q tests` from the package root.
6. Baseline: `environment/.venv/bin/python scripts/baseline_dictator.py`. Extension (sealed): `environment/.venv/bin/python scripts/run_extension.py`. Both refuse to overwrite earlier output.
